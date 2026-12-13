"""Fit the mode-choice model with time in logs, in two stages, and compare it with the linear form on pairs held out.

Run from the repository folder, after `transit_assign.py --skims --tag _alld` and ctpp_fit.py's inputs:

    python library/analysis/puget-sound-commute-mode-choice/log_time_fit.py cv          # held-out comparison of forms
    python library/analysis/puget-sound-commute-mode-choice/log_time_fit.py final 300   # the two stages, with 300 resamples

cv: five folds of home tracts. For each form, the pair model of ctpp_fit.py (each home tract its own baseline) is fitted
on four folds; on the fifth, where the baselines are not known, it is scored on how well it spreads each home tract's
transit riders over its work tracts (the conditional log-likelihood, which does not involve the baselines), per rider.
Higher is better. Forms: linear (the CTPP refit's), logs of riding and driving time, each with and without a boardings term.

final: stage 1 fits the log form to the CTPP pairs (pair-level terms: riding, driving, waiting in the morning and at other
times of day, walking, boardings, job density). Stage 2 holds those fixed and fits the terms that only vary between home
tracts, or that the pairs identify poorly (the constant, population density at home, driving to a park-and-ride lot), to
each home tract's transit share (ACS), by the grouped binomial likelihood of mode_choice.py. The resamples redraw CTPP home
tracts for stage 1 and ACS tracts for stage 2, so the standard errors carry both. Writes log_model_parameters.csv,
log_model_fit.csv and log_model_cv.csv.
"""
import csv
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ctpp_fit as cf  # noqa: E402
import log_model as lm  # noqa: E402
import mode_choice as mc  # noqa: E402

DESTINATION = ["ln_job_density_work", "ln_dist_downtown_work", "ln_jobs_in_tract_work"]
PAIR = ["ln_ride_min", "ln_car_min", "wait_min", "wait_offpeak_weakest_min", "walk_min", "boardings"] + DESTINATION
STAGE2 = ["constant", "ln_population_density_home", "park_and_ride_constant"]
SEED = 2028


def load():
    mc.SKIMS = mc.SKIMS.with_name("transit_skims_alld.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name("pnr_skims_alld.csv")
    d = mc.load()
    ks, y, tot = cf.read_pairs(d)
    return d, ks, y, tot


def pair_data(d, ks0, y0, tot0, X, ok):
    """The pairs with a transit option and a home tract with riders, as arrays for ctpp_fit.Problem (constant dropped)."""
    keep = ok[:, ks0].any(axis=0) & (tot0 > 0)
    ks, y, tot = ks0[keep], y0[keep], tot0[keep]
    riders = np.bincount(d["oi"][ks], weights=y, minlength=len(d["names"]))
    use = riders[d["oi"][ks]] >= 1
    ks, y, tot = ks[use], y[use], tot[use]
    return ks, y, tot


def problem(d, ks, y, tot, X, ok, baselines="home"):
    org = np.unique(d["oi"][ks], return_inverse=True)[1]
    dst = np.unique(d["dj"][ks], return_inverse=True)[1]
    return cf.Problem(X[:, ks, 1:], ok[:, ks], y, tot, org, dst, baselines)


def problem_with_offset(d, ks, y, tot, X1, ok, offset):
    """Stage 1 with the park-and-ride constant held at `offset` (the stage-2 value) instead of estimated: the constant column of the
    car option becomes a last feature whose coefficient is fixed at 1."""
    n = len(X1[0])
    col = np.stack([np.zeros(n), np.full(n, offset)])[:, :, None]
    return problem(d, ks, y, tot, np.concatenate([X1[:, :, :-1], col], axis=2), ok)


def fit_offset(pr, start=None, wt=None, polish=True):
    sc = pr.scale
    f = lambda t: pr.nll(np.append(t, sc[-1]), wt)[0]
    g = lambda t: pr.nll(np.append(t, sc[-1]), wt)[1][:-1]
    t0 = np.zeros(len(sc) - 1) if start is None else start * sc[:-1]
    res = minimize(f, t0, jac=g, method="BFGS", options={"maxiter": 500, "gtol": 1e-7})
    if polish:
        res = minimize(f, res.x, method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-7, "fatol": 1e-7})
        res = minimize(f, res.x, jac=g, method="BFGS", options={"maxiter": 500, "gtol": 1e-7})
    return res.x / sc[:-1], res.fun


def conditional_ll(theta, X, ok, y, n, org):
    """Log-likelihood of each home tract's transit riders over its work tracts, given the weights: a multinomial logit
    with the pair's car and transit workers as offset (the home-tract baselines drop out)."""
    v, _, _ = mc.access(theta, X, ok, 0.0)
    u = v + np.log(np.maximum(n, 1e-9))
    g = int(org.max()) + 1
    m = np.full(g, -np.inf)
    np.maximum.at(m, org, u)
    den = np.bincount(org, weights=np.exp(u - m[org]), minlength=g)
    ty = np.bincount(org, weights=y, minlength=g)
    return float((y * (u - m[org])).sum() - (ty * np.log(np.maximum(den, 1e-300))).sum())


FORMS = {
    "linear time, off-peak waiting summed over legs (the CTPP refit)": (
        ["ride_minus_congested_car_plus_late_min", "wait_min", "wait_offpeak_mean_min", "walk_min", "boardings",
         "ln_job_density_work"], "linear"),
    "linear time, off-peak waiting at the weakest leg": (
        ["ride_minus_congested_car_plus_late_min", "wait_min", "wait_offpeak_weakest_min", "walk_min", "boardings",
         "ln_job_density_work"], "linear"),
    "logs of riding and driving time, off-peak waiting summed over legs": (
        ["ln_ride_min", "ln_car_min", "wait_min", "wait_offpeak_mean_min", "walk_min", "boardings", "ln_job_density_work"], "log"),
    "logs of riding and driving time, off-peak waiting at the weakest leg": (PAIR, "log"),
    "logs, weakest leg, no boardings": ([f for f in PAIR if f != "boardings"], "log"),
    "logs, no off-peak waiting": ([f for f in PAIR if f != "wait_offpeak_weakest_min"], "log"),
}


def design_for(d, feats, kind):
    if kind == "log":
        return lm.design(d, feats + ["park_and_ride_constant"])
    mc.VERSIONS["cv linear"] = feats + ["park_and_ride_constant"]
    mc.PNR_VERSIONS.add("cv linear")
    return mc.design(d, "cv linear")


def cv(d, ks0, y0, tot0):
    rng = np.random.default_rng(SEED)
    fold = rng.integers(0, 5, len(d["names"]))
    rows = []
    for name, (feats, kind) in FORMS.items():
        X, ok = design_for(d, feats, kind)
        ks, y, tot = pair_data(d, ks0, y0, tot0, X, ok)
        f_of = fold[d["oi"][ks]]
        ll = riders = 0.0
        for k in range(5):
            tr, te = f_of != k, f_of == k
            pr = problem(d, ks[tr], y[tr], tot[tr], X, ok)
            th, _ = pr.fit(polish=False)
            org_te = np.unique(d["oi"][ks[te]], return_inverse=True)[1]
            ll += conditional_ll(th, X[:, ks[te], 1:], ok[:, ks[te]], y[te], tot[te], org_te)
            riders += y[te].sum()
        rows.append({"form": name, "pairs": len(ks), "transit_riders": int(riders),
                     "held_out_conditional_log_likelihood": round(ll, 1),
                     "per_rider": round(ll / riders, 4)})
        print(rows[-1], flush=True)
    write(HERE / "log_model_cv.csv", rows)


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def pvalue(z):
    return 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))


def stage2(d, X, ok, theta1, samples, tw=None, start=None):
    """Fit the constant, home population density and park-and-ride constant, holding the stage-1 weights fixed, to each
    tract's transit share (grouped binomial, nested logit at 0). theta1: stage-1 weights for PAIR (without constant)."""
    n = len(d["names"])
    col = {f: k + 1 for k, f in enumerate(PAIR + ["ln_population_density_home", "park_and_ride_constant"])}
    free = [0, col["ln_population_density_home"], col["park_and_ride_constant"]]
    base = np.zeros(X.shape[-1])
    for k, f in enumerate(PAIR):
        base[col[f]] = theta1[k]
    wt = np.ones(n) if tw is None else tw
    T, C = d["transit_n"], d["car_n"]

    def nll(t):
        th = base.copy()
        th[free] = t
        p, has = mc.tract_share(th, X, ok, d, 0.0)
        m = samples & has & (C + T > 0)
        p = np.clip(p[m], 1e-9, 1 - 1e-9)
        return -float((wt[m] * (T[m] * np.log(p) + C[m] * np.log(1 - p))).sum())
    t0 = np.array([-7.0, 0.5, -1.5]) if start is None else start
    res = minimize(nll, t0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-6, "maxiter": 2000})
    res = minimize(nll, res.x, method="BFGS")
    th = base.copy()
    th[free] = res.x
    return th, res.fun


def final(d, ks0, y0, tot0, draws):
    X, ok = lm.design(d, PAIR + ["ln_population_density_home", "park_and_ride_constant"])
    # stage 1 on the pair features only (the home-density and park-and-ride columns are not in the pair model's design)
    cols = [0] + [1 + k for k in range(len(PAIR))] + [1 + len(PAIR) + 1]  # constant, PAIR, park-and-ride
    names1 = PAIR + ["park_and_ride_constant"]
    X1 = X[:, :, cols]
    ks, y, tot = pair_data(d, ks0, y0, tot0, X1, ok)
    pr = problem(d, ks, y, tot, X1, ok)
    th1, nll1 = pr.fit()
    print("stage 1:", dict(zip(names1, np.round(th1, 4))), "log-likelihood", round(-nll1, 1), flush=True)
    common, all_tracts = mc.fit_tracts(d)
    th2, nll2 = stage2(d, X, ok, th1[:len(PAIR)], all_tracts)
    # The two stages must agree on the park-and-ride constant: hold stage 1 at stage 2's value and refit both until it settles.
    for it in range(8):
        c_old = th2[-1]
        pr = problem_with_offset(d, ks, y, tot, X1, ok, c_old)
        t1, nll1 = fit_offset(pr, start=th1[:len(PAIR)])
        th1 = np.append(t1, c_old)
        th2, nll2 = stage2(d, X, ok, t1, all_tracts, start=th2[[0, 1 + len(PAIR), 2 + len(PAIR)]])
        print(f"  iteration {it + 1}: park-and-ride constant {c_old:.4f} -> {th2[-1]:.4f}", flush=True)
        if abs(th2[-1] - c_old) < 0.003:
            break
    pnr_const = th2[-1]
    pr = problem_with_offset(d, ks, y, tot, X1, ok, pnr_const)
    names = ["constant"] + PAIR + ["ln_population_density_home", "park_and_ride_constant"]
    print("stage 2:", dict(zip(names, np.round(th2, 4))), "log-likelihood", round(-nll2, 1), flush=True)
    # fit statistics
    n = len(d["names"])
    weight = d["car_n"] + d["transit_n"]
    obs = np.divide(d["transit_n"], weight, out=np.zeros(n), where=weight > 0)
    pred, has = mc.tract_share(th2, X, ok, d, 0.0)
    m = has & (weight > 0) & all_tracts
    test = np.random.default_rng(mc.SEED).random(n) < 1 / 3
    th_tr, _ = stage2(d, X, ok, th1[:len(PAIR)], all_tracts & ~test)
    pt, _ = mc.tract_share(th_tr, X, ok, d, 0.0)
    mt = test & m
    fit = {"log_likelihood": round(-nll2, 1),
           "tract_share_correlation": round(float(np.corrcoef(obs[m], pred[m])[0, 1]), 3),
           "weighted_rmse_points": round(100 * float(np.sqrt(np.average((obs[m] - pred[m]) ** 2, weights=weight[m]))), 2),
           "held_out_correlation": round(float(np.corrcoef(obs[mt], pt[mt])[0, 1]), 3),
           "held_out_weighted_rmse_points": round(100 * float(np.sqrt(np.average((obs[mt] - pt[mt]) ** 2, weights=weight[mt]))), 2),
           "tracts": int(m.sum()), "held_out_tracts": int(mt.sum()),
           "pair_model_log_likelihood": round(-nll1, 1), "pairs": len(y)}
    print(fit, flush=True)
    write(HERE / "log_model_fit.csv", [fit])
    # resamples: CTPP home tracts for stage 1, ACS tracts for stage 2
    rng = np.random.default_rng(SEED)
    g = pr.groups
    tracts = np.flatnonzero(all_tracts)
    boots = []
    for b in range(draws):
        c = np.bincount(rng.integers(0, g, g), minlength=g).astype(float)
        try:
            t1b, _ = fit_offset(pr, start=th1[:len(PAIR)], wt=c[pr.org], polish=False)
            tw = np.bincount(rng.choice(tracts, len(tracts)), minlength=n).astype(float)
            t2b, _ = stage2(d, X, ok, t1b[:len(PAIR)], all_tracts, tw, start=th2[[0, 1 + len(PAIR), 2 + len(PAIR)]])
        except Exception as e:  # a failed draw is skipped
            print("draw failed:", e)
            continue
        boots.append(t2b)
        if (b + 1) % 25 == 0:
            print(f"  draw {b + 1}", flush=True)
    boots = np.array(boots)
    if len(boots) < 2:  # no resamples asked for: coefficients only
        write(HERE / "log_model_parameters.csv", [{"term": nm, "coefficient": round(v, 5), "stage": 1 if nm in PAIR else 2}
                                                   for nm, v in zip(names, th2)])
        return
    rows = []
    for k, name in enumerate(names):
        se = float(boots[:, k].std(ddof=1)) if len(boots) > 1 else float("nan")
        z = th2[k] / se if se > 0 else float("nan")
        lo, hi = np.percentile(boots[:, k], [2.5, 97.5])
        rows.append({"term": name, "coefficient": round(th2[k], 5), "bootstrap_se": round(se, 5), "z": round(z, 2),
                     "p_value": f"{pvalue(z):.4f}", "ci95_low": round(float(lo), 5), "ci95_high": round(float(hi), 5),
                     "stage": 1 if name in PAIR else 2})
    write(HERE / "log_model_parameters.csv", rows)
    for r in rows:
        print(r)
    np.save(HERE / "raw" / "log_model_boot.npy", boots)


if __name__ == "__main__":
    args = sys.argv[1:]
    d, ks0, y0, tot0 = load()
    if "cv" in args:
        cv(d, ks0, y0, tot0)
    if "final" in args:
        final(d, ks0, y0, tot0, next((int(a) for a in args if a.isdigit()), 0))
