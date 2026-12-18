"""Fit the transit-or-car choice to CTPP tract-to-tract commutes, with each home tract as its own
baseline.

Needs Python 3.9+, numpy and scipy, the CTPP dataset's raw/tract_flows_modes.csv (see
library/datasets/ctpp-tract-to-tract-commute-modes/fetch.py) and everything mode_choice.py needs.
Run from the repository folder:

    python library/analysis/puget-sound-commute-mode-choice/ctpp_fit.py [draws]

Why. mode_choice.py fits one observed transit share per home tract, so a tract's weights on waiting,
walking and transfers are identified only from differences between tracts, which also differ in
everything else. Here the data are workers for each pair of home and work tract, by mode, so the
weights come from differences between work tracts for the same home tract (Ben-Akiva and Lerman 1985
for the logit; the home-tract baselines are the origin fixed effects of a doubly constrained or
origin-specific model, as in the usual gravity-model practice).

Model. Each pair's workers choose transit or a car (drove alone, carpooled, taxi or motorcycle; walking,
cycling and working at home are left out, as in mode_choice.py). The chance of transit is
P_ij = 1 / (1 + exp(-(a_i + V_ij))), where V_ij is mode_choice.py's utility of the pair's transit option
(the better of reaching transit on foot or by car, nested logit parameter 0) and a_i is a constant for
home tract i. a_i absorbs everything about the home tract, so its population density and the intercept
drop out. Binomial likelihood over pairs, a_i found for every set of weights (a concentrated
likelihood), pairs with no transit option on the network left out. A second estimate conditions on each
home tract's transit riders, so the a_i never enter (a multinomial logit over work tracts with the
pair's car and transit workers as offset); it is exact when transit shares are small.

Intervals. Resampling home tracts with replacement (draws, default 0).
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import mode_choice as mc

HERE = Path(__file__).parent
CTPP = mc.DATA / "ctpp-tract-to-tract-commute-modes" / "raw" / "tract_flows_modes.csv"
CAR_COLS = [2, 3, 4, 5, 6, 7, 15, 16]   # B302103 estimates: drove alone, carpools, taxi, motorcycle
TRANSIT_COLS = [8, 9, 10, 11, 12]       # bus, subway, commuter rail, light rail, ferry (as ACS B08301_010)

# Versions: mode_choice.py feature lists with the home-tract terms (intercept, population density) removed.
SEPARATE = ["ride_minus_congested_car_plus_late_min", "wait_min", "walk_min", "boardings",
            "ln_job_density_work", "park_and_ride_constant"]
TOGETHER = ["ride_minus_congested_car_plus_late_min", "wait_and_walk_min", "boardings",
            "ln_job_density_work", "park_and_ride_constant"]
NO_BOARDINGS = [f for f in SEPARATE if f != "boardings"]
TRANSFER = [f if f != "boardings" else "transfer" for f in SEPARATE]   # transfer: two or more boardings
NO_JOB = [f for f in SEPARATE if f != "ln_job_density_work"]
FITS = {  # name: (features, baselines: none, home, or home and work)
    "waiting and walking apart": (SEPARATE, "home"),
    "waiting and walking apart, no transfer term": (NO_BOARDINGS, "home"),
    "waiting and walking apart, transfer dummy": (TRANSFER, "home"),
    "waiting and walking together": (TOGETHER, "home"),
    "waiting and walking apart, no home-tract baselines": (SEPARATE + ["ln_population_density_home"], "none"),
    "waiting and walking apart, home and work tract baselines": (NO_JOB, "home and work"),
    "waiting and walking apart, no transfer term, home and work tract baselines": (
        [f for f in NO_JOB if f != "boardings"], "home and work"),
    "waiting and walking apart, transfer dummy, home and work tract baselines": (
        [f if f != "boardings" else "transfer" for f in NO_JOB], "home and work"),
}
# Waiting at the first boarding and at transfers apart (needs skims with wait_first_min and wait_transfer_min).
SPLIT = ["ride_minus_congested_car_plus_late_min", "wait_first_min", "wait_transfer_min", "walk_min", "boardings",
         "ln_job_density_work", "park_and_ride_constant"]
# Waiting at other times of the day on the same trip (midday, evening, night), alongside the morning's: does
# consistent service through the day raise transit use?
ALL_DAY = {
    "waiting and walking apart": (SEPARATE, "home"),
    "with midday waiting": (SEPARATE + ["wait_midday_min"], "home"),
    "with PM peak waiting": (SEPARATE + ["wait_pm_min"], "home"),
    "with evening waiting": (SEPARATE + ["wait_evening_min"], "home"),
    "with night waiting": (SEPARATE + ["wait_night_min"], "home"),
    "with midday, PM peak, evening and night waiting": (
        SEPARATE + ["wait_midday_min", "wait_pm_min", "wait_evening_min", "wait_night_min"], "home"),
    "with the average of the four": (SEPARATE + ["wait_offpeak_mean_min"], "home"),
    "with the average of the four, no transfer term": (NO_BOARDINGS + ["wait_offpeak_mean_min"], "home"),
    "with the average of the four, home and work tract baselines": (NO_JOB + ["wait_offpeak_mean_min"], "home and work"),
}
FITS_SPLIT = {
    "first and transfer waiting, walking and boardings apart": (SPLIT, "home"),
    "first and transfer waiting and walking apart, no boardings term": (
        [f for f in SPLIT if f != "boardings"], "home"),
    "waiting and walking apart": (SEPARATE, "home"),
    "waiting and walking apart, no transfer term": (NO_BOARDINGS, "home"),
    "first and transfer waiting, walking and boardings apart, home and work tract baselines": (
        [f for f in SPLIT if f != "ln_job_density_work"], "home and work"),
    "first and transfer waiting and walking apart, no boardings term, home and work tract baselines": (
        [f for f in SPLIT if f not in ("boardings", "ln_job_density_work")], "home and work"),
}
MIN_RIDERS = 1


def num(x):
    try:
        return int(float(str(x).replace(",", "")))
    except ValueError:
        return 0


def read_pairs(d):
    """CTPP pairs matched to the model's pairs: model pair index, transit workers, car and transit workers."""
    n = len(d["names"])
    index = {int(a) * n + int(b): k for k, (a, b) in enumerate(zip(d["oi"], d["dj"]))}
    pos = {t: k for k, t in enumerate(d["names"])}
    ks, y, tot = [], [], []
    with open(CTPP, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            o, w = r["origin_tract"], r["destination_tract"]
            if o == w or o not in pos or w not in pos:
                continue
            k = index.get(pos[o] * n + pos[w])
            if k is None:
                continue
            t = sum(num(r[f"b302103_e{i}"]) for i in TRANSIT_COLS)
            c = sum(num(r[f"b302103_e{i}"]) for i in CAR_COLS)
            ks.append(k); y.append(t); tot.append(t + c)
    return np.array(ks), np.array(y, float), np.array(tot, float)


def design(d, features, name):
    """The mode_choice.py design for these features: 2 x pairs x (intercept + features), minus the intercept."""
    mc.VERSIONS[name] = [f for f in features if f != "park_and_ride_constant"] + ["park_and_ride_constant"]
    mc.PNR_VERSIONS.add(name)
    X, ok = mc.design(d, name)
    return X, ok


def solve_effects(v, y, n, factors, steps=60):
    """The home-tract (and work-tract) constants that make each one's predicted transit workers equal its
    observed, given the weights: Newton steps on each set in turn. factors is a list of (ids, count)."""
    eff = [np.zeros(c) for _, c in factors]
    ty0, tn0 = y.sum(), n.sum()
    for ids, c in factors[:1]:
        share = np.clip(np.bincount(ids, weights=y, minlength=c) / np.maximum(np.bincount(ids, weights=n, minlength=c), 1), 1e-4, 1 - 1e-4)
        eff[0] = np.log(share / (1 - share))
    for _ in range(steps):
        worst = 0.0
        for k, (ids, c) in enumerate(factors):
            eta = v + sum(e[i] for e, (i, _) in zip(eff, factors))
            p = 1 / (1 + np.exp(-np.clip(eta, -30, 30)))
            f = np.bincount(ids, weights=y - n * p, minlength=c)
            h = np.bincount(ids, weights=n * p * (1 - p), minlength=c)
            step = np.clip(f / np.maximum(h, 1e-9), -3, 3)
            eff[k] = eff[k] + step
            worst = max(worst, float(np.abs(step).max()))
        if worst < 1e-8 or len(factors) == 1 and worst < 1e-9:
            break
    return sum(e[i] for e, (i, _) in zip(eff, factors))


class Problem:
    """Pairs with a transit option: design, observed transit workers y, car and transit workers n, home-tract id."""

    def __init__(self, X, ok, y, n, org, dst, baselines):
        self.baselines = baselines   # "none", "home" or "home and work"
        self.X, self.ok, self.y, self.n, self.org, self.dst = X, ok, y, n, org, dst
        self.groups = int(org.max()) + 1
        self.factors = [(org, self.groups)] + ([(dst, int(dst.max()) + 1)] if baselines == "home and work" else [])
        self.scale = np.maximum(np.abs(X).reshape(-1, X.shape[-1]).max(axis=0), 1e-9)
        self.Xs = X / self.scale

    def nll(self, theta, wt=None):
        """Negative log-likelihood and its gradient (the concentrated a_i drop out of the gradient)."""
        v, avail, w = mc.access(theta, self.Xs, self.ok, 0.0)
        wt = np.ones(len(self.y)) if wt is None else wt
        eta = v + solve_effects(v, self.y, self.n, self.factors) if self.baselines != "none" else v
        eta = np.clip(eta, -30, 30)
        p = np.clip(1 / (1 + np.exp(-eta)), 1e-12, 1 - 1e-12)
        ll = (wt * (self.y * np.log(p) + (self.n - self.y) * np.log(1 - p))).sum()
        feats = np.einsum("op,opf->pf", w, self.Xs)   # features of the option each pair's transit uses
        grad = -(wt * (self.y - self.n * p))[:, None] * feats
        return -ll, grad.sum(axis=0)

    def fit(self, start=None, wt=None, polish=True):
        k = self.Xs.shape[-1]
        t0 = np.zeros(k) if start is None else start * self.scale
        f = lambda t: self.nll(t, wt)[0]
        g = lambda t: self.nll(t, wt)[1]
        res = minimize(f, t0, jac=g, method="BFGS", options={"maxiter": 500, "gtol": 1e-7})
        if polish:  # the better-of-two utility has kinks, so the point estimate gets a derivative-free pass too
            res = minimize(f, res.x, method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-7, "fatol": 1e-7})
            res = minimize(f, res.x, jac=g, method="BFGS", options={"maxiter": 500, "gtol": 1e-7})
        return res.x / self.scale, res.fun

    def conditional_fit(self, theta0):
        """Home tract i's transit workers spread over its work tracts in proportion to n * exp(V): a
        multinomial logit with offset ln n, which does not involve the a_i."""
        logn = np.log(np.maximum(self.n, 1e-9))
        ty = np.bincount(self.org, weights=self.y, minlength=self.groups)

        def f(theta):
            v, _, _ = mc.access(theta, self.Xs, self.ok, 0.0)
            u = v + logn
            m = np.full(self.groups, -np.inf)
            np.maximum.at(m, self.org, u)
            den = np.bincount(self.org, weights=np.exp(u - m[self.org]), minlength=self.groups)
            return -float((self.y * (u - m[self.org])).sum() - (ty * np.log(np.maximum(den, 1e-300))).sum())
        res = minimize(f, theta0 * self.scale, method="Nelder-Mead",
                       options={"maxiter": 6000, "xatol": 1e-7, "fatol": 1e-7})
        res = minimize(f, res.x, method="BFGS")
        return res.x / self.scale, res.fun


def prepare(d, ks, y, tot, features, name, baselines):
    X, ok = design(d, features, name)
    keep = ok[:, ks].any(axis=0) & (tot > 0)
    ks, y, tot = ks[keep], y[keep], tot[keep]
    if baselines != "none":  # tracts with no transit riders on the network's pairs have no baseline to estimate
        nt = len(d["names"])
        while True:
            m = np.ones(len(ks), bool)
            for ids in ([d["oi"][ks]] + ([d["dj"][ks]] if baselines == "home and work" else [])):
                riders = np.bincount(ids, weights=y, minlength=nt)
                m &= riders[ids] >= MIN_RIDERS
            if m.all():
                break
            ks, y, tot = ks[m], y[m], tot[m]
    org = np.unique(d["oi"][ks], return_inverse=True)[1]
    dst = np.unique(d["dj"][ks], return_inverse=True)[1]
    Xk = X[:, ks, :]
    names = ["intercept"] + [f for f in mc.VERSIONS[name]]
    if baselines != "none":  # the intercept is absorbed by the baselines
        Xk = Xk[:, :, 1:]
        names = names[1:]
    return Problem(Xk, ok[:, ks], y, tot, org, dst, baselines), names, ks


def ratios(theta, names):
    ride = theta[names.index("ride_minus_congested_car_plus_late_min")]
    out = {}
    for f in ("wait_min", "wait_first_min", "wait_transfer_min", "walk_min", "wait_and_walk_min", "boardings", "transfer",
              "wait_midday_min", "wait_pm_min", "wait_evening_min", "wait_night_min", "wait_offpeak_mean_min",
              "park_and_ride_constant"):
        if f in names:
            out[f] = theta[names.index(f)] / ride
    return out


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    args = sys.argv[1:]
    draws = next((int(a) for a in args if a.isdigit()), 0)
    tag = next((a.split("=", 1)[1] for a in args if a.startswith("--skims=")), "")  # e.g. --skims=_p2
    fits = ALL_DAY if "--allday" in args else FITS_SPLIT if "--split" in args else FITS
    only = next((a.split("=", 1)[1] for a in args if a.startswith("--only=")), None)
    if only:  # a few variants, for a fuller bootstrap; outputs get a _review suffix
        fits = {k: v for k, v in fits.items() if k in only.split("|")}
    if tag:
        mc.SKIMS = mc.SKIMS.with_name(f"transit_skims{tag}.csv")
        mc.PNR_SKIMS = mc.PNR_SKIMS.with_name(f"pnr_skims{tag}.csv")
    d = mc.load()
    d["transfer"] = (d["boardings"] >= 2).astype(float)          # two or more boardings
    d["pnr_transfer"] = (d["pnr_boardings"] >= 2).astype(float)
    mc.PNR_TRIP.add("transfer")
    ks0, y0, tot0 = read_pairs(d)
    print(f"CTPP pairs matched to the model's: {len(ks0)}; transit workers {int(y0.sum())}, "
          f"car and transit workers {int(tot0.sum())}")
    params, fit_rows, rat = [], [], []
    rng = np.random.default_rng(mc.SEED)
    for name, (features, baselines) in fits.items():
        pr, names, ks = prepare(d, ks0, y0, tot0, features, "ctpp " + name, baselines)
        theta, nll = pr.fit()
        # fit with the weights only (no baselines): the log-likelihood of the weights-at-zero model
        zero_nll = pr.nll(np.zeros(len(theta)))[0]
        print(f"\n{name}: {len(pr.y)} pairs, {pr.groups} home tracts, {int(pr.y.sum())} transit workers; "
              f"log-likelihood {-nll:.1f} (weights at zero {-zero_nll:.1f})")
        for nme, t in zip(names, theta):
            print(f"  {nme:45s} {t: .5f}")
        rr = ratios(theta, names)
        for k_, v_ in rr.items():
            print(f"  ratio to riding {k_:35s} {v_: .3f}")
        cond = None
        if baselines == "home" and name in ("waiting and walking apart", "first and transfer waiting, walking and boardings apart"):
            ct, cn = pr.conditional_fit(theta)
            cond = dict(zip(names, ct))
            print("  conditional (no baselines to estimate):")
            for nme, t in zip(names, ct):
                print(f"  {nme:45s} {t: .5f}")
            print("  ratios:", {k_: round(v_, 3) for k_, v_ in ratios(ct, names).items()})
        fit_rows.append({"version": name, "pairs": len(pr.y), "home_tracts": pr.groups,
                     "transit_workers": int(pr.y.sum()), "car_and_transit_workers": int(pr.n.sum()),
                     "log_likelihood": round(-nll, 1), "log_likelihood_weights_at_zero": round(-zero_nll, 1)})
        boots = []
        if draws and baselines != "none":
            g = pr.groups
            for b in range(draws):
                c = np.bincount(rng.integers(0, g, g), minlength=g).astype(float)
                try:
                    tb, _ = pr.fit(start=theta, wt=c[pr.org], polish=False)
                except Exception:
                    continue
                boots.append((tb, ratios(tb, names)))
                if (b + 1) % 20 == 0:
                    print(f"  draw {b + 1}", flush=True)
        for j, nme in enumerate(names):
            row = {"version": name, "term": nme, "estimate": round(theta[j], 6)}
            if boots:
                v = np.array([t[j] for t, _ in boots])
                row["bootstrap_low"], row["bootstrap_high"] = (round(float(x), 6) for x in np.percentile(v, [2.5, 97.5]))
                row["bootstrap_se"] = round(float(v.std(ddof=1)), 6)
            if cond and nme in cond:
                row["conditional_estimate"] = round(cond[nme], 6)
            params.append(row)
        for k_, v_ in rr.items():
            row = {"version": name, "term": k_ + " in minutes of riding", "estimate": round(v_, 3)}
            if boots:
                v = np.array([r_[k_] for _, r_ in boots])
                row["bootstrap_low"], row["bootstrap_high"] = (round(float(x), 3) for x in np.percentile(v, [2.5, 97.5]))
                row["bootstrap_se"] = round(float(v.std(ddof=1)), 3)
            if cond:
                row["conditional_estimate"] = round(ratios(np.array([cond[n_] for n_ in names]), names)[k_], 3)
            rat.append(row)
    keys = ["version", "term", "estimate", "bootstrap_se", "bootstrap_low", "bootstrap_high", "conditional_estimate"]
    for rows in (params, rat):
        for r in rows:
            for k_ in keys:
                r.setdefault(k_, "")
    out = tag + ("_review" if only else "")
    write(HERE / f"ctpp_parameters{out}.csv", params + rat)
    write(HERE / f"ctpp_fit{out}.csv", fit_rows)


if __name__ == "__main__":
    main()
