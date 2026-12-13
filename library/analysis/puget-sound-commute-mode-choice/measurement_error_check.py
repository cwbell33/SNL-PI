"""Is the within-destination version of the log-time model too small because its times are measured with error?

Run from the repository folder, after log_time_fit.py's inputs exist:

    python library/analysis/puget-sound-commute-mode-choice/measurement_error_check.py [draws]

A baseline for each work tract (as well as each home tract) leaves only differences between pairs that share a work tract, where
the real variation in time is small next to the error in our measurement of it, and error in a regressor pulls its weight toward
zero. This gives the two time terms independent second measures and uses them as instruments in a control function (Wooldridge
2015): each time term is regressed, after removing home- and work-tract means, on the second measures, and the residual enters
the model beside the time term, which then estimates the weight as if the time were measured without that error.
- riding time (ln of riding minutes of our network, with lateness): second measure ln of r5py's timetable-based transit time;
- driving time (ln of free-flow plus congestion delay): second measure ln of the road model's own congested minutes, a separate
  routing of the same trips (r5py's free-flow time is the base of ours, so it would not do).
Waiting, walking and boardings have no independent second measure and are left as they are. The sample is transit on foot only
(the instruments for driving to a lot are not the same objects), pairs where both second measures exist. Standard errors are
from resampling home tracts (each draw redoes both steps). Writes measurement_error_check.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ctpp_fit as cf  # noqa: E402
import log_model as lm  # noqa: E402
import log_time_fit as L  # noqa: E402
import mode_choice as mc  # noqa: E402

FEATS = ["ln_ride_min", "ln_car_min", "wait_min", "wait_offpeak_weakest_min", "walk_min", "boardings"]
DRAWS = next((int(a) for a in sys.argv[1:] if a.isdigit()), 100)


def demean(x, groups, iters=100):
    """Remove the means of each group set in turn (alternating projections), leaving what varies within home and work tract."""
    x = x.astype(float).copy()
    for _ in range(iters):
        before = x.copy()
        for g in groups:
            n = int(g.max()) + 1
            x = x - (np.bincount(g, weights=x, minlength=n) / np.maximum(np.bincount(g, minlength=n), 1))[g]
        if np.abs(x - before).max() < 1e-9:
            break
    return x


def load_instruments(d):
    z = np.load(mc.CAR_SKIMS)
    pos = {t: k for k, t in enumerate(z["tracts"].tolist())}
    k = np.array([pos.get(t, -1) for t in d["names"]])
    a, b = k[d["oi"]], k[d["dj"]]
    ok = (a >= 0) & (b >= 0)
    cong = np.full(len(a), np.nan)
    cong[ok] = z["congested_min"][a[ok], b[ok]]
    t_r5 = np.where(d["ok_r5"], d["minutes_transit_minus_car"] + d["car_min"], np.nan)
    return np.log(np.maximum(t_r5, 1.0)), np.log(np.maximum(cong, 1.0))


def fit(X, y, tot, org, dst, baselines, start=None):
    X3 = np.stack([X, X])
    ok3 = np.stack([np.ones(len(y), bool), np.zeros(len(y), bool)])  # transit on foot only
    pr = cf.Problem(X3, ok3, y, tot, org, dst, baselines)
    th, nll = pr.fit(polish=False)
    return th, -nll


def design_arrays(d, ks, extra=None):
    X, ok = lm.design(d, FEATS)
    Xp = X[0][ks][:, 1:]  # transit on foot, constant dropped
    return Xp


def control_function(Xp, ln_r5, ln_road, org, dst):
    """Add first-stage residuals for the riding and driving terms; returns the extended design and first-stage partial R-squared."""
    groups = [org, dst]
    Z = np.column_stack([demean(ln_r5, groups), demean(ln_road, groups)])
    resid, r2 = [], []
    for col in (0, 1):  # ln_ride_min, ln_car_min
        x = demean(Xp[:, col], groups)
        coef, *_ = np.linalg.lstsq(Z, x, rcond=None)
        e = x - Z @ coef
        resid.append(e)
        r2.append(1 - (e ** 2).sum() / (x ** 2).sum())
    return np.column_stack([Xp] + resid), r2


def main():
    d, ks0, y0, tot0 = L.load()
    ln_r5, ln_road = load_instruments(d)
    X, ok = lm.design(d, FEATS)
    keep = ok[0][ks0] & (tot0 > 0) & np.isfinite(ln_r5[ks0]) & np.isfinite(ln_road[ks0])
    ks, y, tot = ks0[keep], y0[keep], tot0[keep]
    nt = len(d["names"])
    while True:  # home and work tracts with riders
        m = np.ones(len(ks), bool)
        for ids in (d["oi"][ks], d["dj"][ks]):
            r = np.bincount(ids, weights=y, minlength=nt)
            m &= r[ids] >= 1
        if m.all():
            break
        ks, y, tot = ks[m], y[m], tot[m]
    org = np.unique(d["oi"][ks], return_inverse=True)[1]
    dst = np.unique(d["dj"][ks], return_inverse=True)[1]
    Xp = design_arrays(d, ks)
    r5, rd = ln_r5[ks], ln_road[ks]
    print(f"{len(ks)} pairs, {int(org.max()) + 1} home tracts, {int(dst.max()) + 1} work tracts, {int(y.sum())} transit riders", flush=True)
    th_h, ll_h = fit(Xp, y, tot, org, dst, "home")
    th_w, ll_w = fit(Xp, y, tot, org, dst, "home and work")
    Xcf, r2 = control_function(Xp, r5, rd, org, dst)
    th_cf, ll_cf = fit(Xcf, y, tot, org, dst, "home and work")
    print("first-stage partial R-squared (riding, driving):", np.round(r2, 3))
    names = FEATS + ["first-stage residual, riding", "first-stage residual, driving"]
    rows = [{"term": n, "home_baselines": round(th_h[i], 4) if i < len(th_h) else "",
             "home_and_work_baselines": round(th_w[i], 4) if i < len(th_w) else "",
             "home_and_work_with_instruments": round(th_cf[i], 4)} for i, n in enumerate(names)]
    for r in rows:
        print(r)
    # resample home tracts; each copy of a tract gets its own baseline
    rng = np.random.default_rng(2029)
    homes = np.unique(org)
    by_home = {h: np.flatnonzero(org == h) for h in homes}
    boots = []
    for b in range(DRAWS):
        pick = rng.choice(homes, len(homes))
        idx = np.concatenate([by_home[h] for h in pick])
        new_org = np.concatenate([np.full(len(by_home[h]), i) for i, h in enumerate(pick)])
        try:
            Xb, _ = control_function(Xp[idx], r5[idx], rd[idx], new_org, dst[idx])
            tw, _ = fit(Xp[idx], y[idx], tot[idx], new_org, dst[idx], "home and work")
            tc, _ = fit(Xb, y[idx], tot[idx], new_org, dst[idx], "home and work")
        except Exception as e:
            print("draw failed", e)
            continue
        boots.append((tw, tc))
        if (b + 1) % 20 == 0:
            print(f"  draw {b + 1}", flush=True)
    if boots:
        bw = np.array([x[0] for x in boots])
        bc = np.array([x[1] for x in boots])
        for i, r in enumerate(rows):
            if i < bw.shape[1]:
                r["home_and_work_se"] = round(float(bw[:, i].std(ddof=1)), 4)
            r["with_instruments_se"] = round(float(bc[:, i].std(ddof=1)), 4)
    cols = ["term", "home_baselines", "home_and_work_baselines", "home_and_work_se", "home_and_work_with_instruments",
            "with_instruments_se"]
    with open(HERE / "measurement_error_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        w.writerow({"term": "log-likelihood", "home_baselines": round(ll_h, 1), "home_and_work_baselines": round(ll_w, 1),
                    "home_and_work_with_instruments": round(ll_cf, 1)})
        w.writerow({"term": "first-stage partial R-squared, riding / driving", "home_and_work_with_instruments": f"{r2[0]:.3f} / {r2[1]:.3f}"})
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
