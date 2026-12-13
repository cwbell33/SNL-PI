"""Checks behind MODEL_REVIEW.md on the log-time model: how much of its estimated effects is a difference between destinations?

Run from the repository folder, after log_time_fit.py final:

    python library/analysis/puget-sound-commute-mode-choice/model_review_checks.py

Writes model_review_checks.csv. Two versions of the pair-level weights, each followed by stage 2 (the constant, home-tract
density and driving-to-a-lot terms fitted to the ACS tract shares, as in log_time_fit.py):
- main: the weights of log_time_fit.py, from pairs with a baseline for each home tract. Differences between work tracts,
  such as downtown against a suburb, can raise or lower them.
- within-destination: the same pair model with a baseline for each work tract too, so a weight can only come from differences
  between pairs that share a work tract. Estimated with noisier data (the measurement error in times hurts more), so it is
  probably too small; the truth is somewhere between. Its job-density weight is fitted in stage 2, since the work-tract
  baselines absorb it in stage 1.
For each, the table gives the weights and the change in the overall transit share when riding time falls 10%, driving gets
10% slower, morning waits and off-peak waits are halved, walking is halved, or there is no park-and-ride.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ctpp_fit as cf  # noqa: E402
import log_model as lm  # noqa: E402
import log_time_fit as L  # noqa: E402
import mode_choice as mc  # noqa: E402

d, ks0, y0, tot0 = L.load()
common, all_tracts = mc.fit_tracts(d)
T, C = d["transit_n"], d["car_n"]
nt = len(d["names"])


def responses(th, X, ok, col):
    def share(Xv, okv=ok):
        p = mc.pair_prob(th, Xv, okv, 0.0)
        return float((d["w"] * p).sum() / d["w"].sum())
    base = share(X)
    out = {"base_transit_share_pct": round(100 * base, 2)}

    def case(name, fn, okv=None):
        Xv = X.copy()
        fn(Xv)
        out[name] = round(100 * (share(Xv, ok if okv is None else okv) / base - 1), 1)

    def add_log(f, delta, nonzero_only=False):
        def fn(Xv):
            m = (Xv[:, :, col[f]] != 0) if nonzero_only else 1
            Xv[:, :, col[f]] += delta * m
        return fn

    def scale(*fs, k):
        def fn(Xv):
            for f in fs:
                Xv[:, :, col[f]] *= k
        return fn
    case("riding 10% faster, % change in transit share", add_log("ln_ride_min", np.log(0.9), True))
    case("driving 10% slower, % change", add_log("ln_car_min", np.log(1.1)))
    case("morning waits halved, % change", scale("wait_min", k=0.5))
    case("off-peak waits at the weakest leg halved, % change", scale("wait_offpeak_weakest_min", k=0.5))
    case("morning and off-peak waits halved, % change", scale("wait_min", "wait_offpeak_weakest_min", k=0.5))
    case("walking halved, % change", scale("walk_min", k=0.5))
    case("no park-and-ride, % change", lambda Xv: None, np.stack([ok[0], np.zeros_like(ok[1])]))
    return out


def stage2_free(X, ok, base, free, start):
    def nll(t):
        th = base.copy()
        th[free] = t
        p, has = mc.tract_share(th, X, ok, d, 0.0)
        m = all_tracts & has & (C + T > 0)
        p = np.clip(p[m], 1e-9, 1 - 1e-9)
        return -float((T[m] * np.log(p) + C[m] * np.log(1 - p)).sum())
    res = minimize(nll, start, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-6, "maxiter": 3000})
    res = minimize(nll, res.x, method="BFGS")
    th = base.copy()
    th[free] = res.x
    return th


def fit_version(name, pair_feats, baselines):
    allf = pair_feats + [f for f in ["ln_job_density_work"] if f not in pair_feats] + ["ln_population_density_home", "park_and_ride_constant"]
    X, ok = lm.design(d, allf)
    col = {f: k + 1 for k, f in enumerate(allf)}
    cols1 = [0] + [col[f] for f in pair_feats] + [col["park_and_ride_constant"]]
    X1 = X[:, :, cols1]
    ks, y, tot = L.pair_data(d, ks0, y0, tot0, X1, ok)
    if baselines == "home and work":
        while True:  # drop work and home tracts with no riders
            m = np.ones(len(ks), bool)
            for ids in (d["oi"][ks], d["dj"][ks]):
                r = np.bincount(ids, weights=y, minlength=nt)
                m &= r[ids] >= 1
            if m.all():
                break
            ks, y, tot = ks[m], y[m], tot[m]
    org = np.unique(d["oi"][ks], return_inverse=True)[1]
    dst = np.unique(d["dj"][ks], return_inverse=True)[1]
    free = [0, col["ln_population_density_home"], col["park_and_ride_constant"]]
    if "ln_job_density_work" not in pair_feats:
        free.insert(1, col["ln_job_density_work"])
    c = -0.7
    start = np.array([-9.0, 0.5, 0.6, c] if len(free) == 4 else [-9.0, 0.6, c])
    th = None
    for it in range(8):  # the two stages must agree on the park-and-ride constant
        n = len(X1[0])
        Xc = np.concatenate([X1[:, :, :-1], np.stack([np.zeros(n), np.full(n, c)])[:, :, None]], axis=2)
        pr = cf.Problem(Xc[:, ks, 1:], ok[:, ks], y, tot, org, dst, baselines)
        sc = pr.scale
        res = minimize(lambda t: pr.nll(np.append(t, sc[-1]))[0], np.zeros(len(sc) - 1),
                       jac=lambda t: pr.nll(np.append(t, sc[-1]))[1][:-1], method="BFGS", options={"maxiter": 500})
        t1 = res.x / sc[:-1]
        base = np.zeros(X.shape[-1])
        for k, f in enumerate(pair_feats):
            base[col[f]] = t1[k]
        th = stage2_free(X, ok, base, free, start)
        start = th[free]
        new_c = th[col["park_and_ride_constant"]]
        print(f"  {name}: iteration {it + 1}, park-and-ride constant {c:.3f} -> {new_c:.3f}", flush=True)
        if abs(new_c - c) < 0.02:
            break
        c = new_c
    pred, has = mc.tract_share(th, X, ok, d, 0.0)
    weight = C + T
    obs = np.divide(T, weight, out=np.zeros(nt), where=weight > 0)
    m = has & (weight > 0) & all_tracts
    row = {"version": name, "tract_share_correlation": round(float(np.corrcoef(obs[m], pred[m])[0, 1]), 3),
           "weighted_rmse_points": round(100 * float(np.sqrt(np.average((obs[m] - pred[m]) ** 2, weights=weight[m]))), 2)}
    for f in ["constant"] + allf:
        row[f] = round(float(th[0 if f == "constant" else col[f]]), 4)
    row.update(responses(th, X, ok, col))
    return row


rows = [fit_version("main (baselines for each home tract)", L.PAIR, "home"),
        fit_version("within-destination (baselines for each home and work tract)",
                    [f for f in L.PAIR if f != "ln_job_density_work"], "home and work")]
cols = []
for r in rows:
    for k in r:
        if k not in cols:
            cols.append(k)
with open(HERE / "model_review_checks.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)
