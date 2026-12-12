"""Why does a boarding come out as a bonus in the CTPP refit? Tests of three explanations on the same pairs.

Run from the repository folder, after ctpp_fit.py's inputs exist and `transit_assign.py --skims --tag _alld` has run:

    python library/analysis/puget-sound-commute-mode-choice/boarding_diagnostics.py

Every fit is the CTPP pair model of ctpp_fit.py (each home tract its own baseline; transit on foot only, so no
park-and-ride term; pairs where both our network and r5py find a transit trip), with different features:
- A: the features of the CTPP refit (riding minus driving plus lateness, waiting, walking, boardings, ln job density);
- r5py time (B): our network's riding, waiting and walking replaced by r5py's timetable-based transit time minus its driving time;
- r5py wait (F, G): our waiting replaced by (or added to) the waiting implied by r5py's total time (its time less our riding and walking);
- shape of the time effect (C, D): squares of times (C), or logs of the riding and driving times (D);
- rail (H, I): rail minutes and an any-rail indicator added.
A "0" variant drops the boardings term. Also prints how our modelled waiting compares with r5py's implied waiting by number of boardings.
Writes boarding_diagnostics.csv: log-likelihood and each coefficient, and its ratio to the first (time) coefficient.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ctpp_fit as cf  # noqa: E402
import mode_choice as mc  # noqa: E402

mc.SKIMS = mc.SKIMS.with_name("transit_skims_alld.csv")
mc.PNR_SKIMS = mc.PNR_SKIMS.with_name("pnr_skims_alld.csv")
d = mc.load()
ks0, y0, tot0 = cf.read_pairs(d)
R = "ride_minus_congested_car_plus_late_min"
d["car_min2"] = d["car_min"] ** 2 / 100
d["ride_min2"] = d["ride_min"] ** 2 / 100
d["ln_car_min"] = np.log(np.maximum(d["car_min"], 1))
d["ln_ride_min"] = np.log(np.maximum(d["ride_min"], 1))
d["r5_diff"] = d["minutes_transit_minus_car"]
d["transit_r5"] = d["minutes_transit_minus_car"] + d["car_min"]
d["wait_r5_cap"] = np.minimum(np.maximum(d["transit_r5"] - d["ride_min"] - d["walk_min"], 0.0), 120)
d["any_rail"] = (d["rail_min"] > 0).astype(float)
ok_pairs = d["ok_skim"] & d["ok_r5"]

print("Modelled waiting against the waiting implied by r5py, by number of boardings (pairs with both):")
b = d["boardings"][ok_pairs]
for lo, hi in [(1, 1), (2, 2), (3, 3), (4, 9)]:
    m = (b >= lo) & (b <= hi)
    print(f"  boardings {lo}-{hi}: pairs {m.sum():6d}, modelled wait {d['wait_min'][ok_pairs][m].mean():5.1f}, "
          f"r5py-implied wait {np.maximum(d['transit_r5'] - d['ride_min'] - d['walk_min'], 0)[ok_pairs][m].mean():5.1f}")

rows = []


def run(name, feats):
    X = np.column_stack([d[f] for f in feats])
    ks, y, tot = ks0, y0, tot0
    keep = ok_pairs[ks] & (tot > 0)
    ks, y, tot = ks[keep], y[keep], tot[keep]
    riders = np.bincount(d["oi"][ks], weights=y, minlength=len(d["names"]))
    use = riders[d["oi"][ks]] >= 1
    ks, y, tot = ks[use], y[use], tot[use]
    org = np.unique(d["oi"][ks], return_inverse=True)[1]
    dst = np.unique(d["dj"][ks], return_inverse=True)[1]
    X3 = np.stack([X[ks], X[ks]])
    ok3 = np.stack([np.ones(len(ks), bool), np.zeros(len(ks), bool)])  # transit on foot only
    th, nll = cf.Problem(X3, ok3, y, tot, org, dst, "home").fit()
    print(f"{name:52s} log-likelihood {-nll:10.1f}  " + ", ".join(f"{f}={t:.4f}" for f, t in zip(feats, th)), flush=True)
    rows.append({"version": name, "pairs": len(y), "log_likelihood": round(-nll, 1),
                 **{f"{f}": round(t, 5) for f, t in zip(feats, th)},
                 **{f"{f} / {feats[0]}": round(t / th[0], 3) for f, t in zip(feats[1:], th[1:])}})


JOB = "ln_job_density_work"
run("A time, waiting, walking, boardings", [R, "wait_min", "walk_min", "boardings", JOB])
run("A0 without boardings", [R, "wait_min", "walk_min", JOB])
run("B r5py time difference, boardings", ["r5_diff", "boardings", JOB])
run("B0 r5py time difference only", ["r5_diff", JOB])
run("F r5py-implied waiting, boardings", [R, "wait_r5_cap", "walk_min", "boardings", JOB])
run("F0 r5py-implied waiting, no boardings", [R, "wait_r5_cap", "walk_min", JOB])
run("G our waiting and r5py-implied waiting, boardings", [R, "wait_min", "wait_r5_cap", "walk_min", "boardings", JOB])
run("C squares of times, boardings", [R, "wait_min", "walk_min", "car_min", "car_min2", "ride_min2", "boardings", JOB])
run("C0 squares of times, no boardings", [R, "wait_min", "walk_min", "car_min", "car_min2", "ride_min2", JOB])
run("D logs of riding and driving times, boardings", ["ln_ride_min", "ln_car_min", "wait_min", "walk_min", "boardings", JOB])
run("D0 logs, no boardings", ["ln_ride_min", "ln_car_min", "wait_min", "walk_min", JOB])
run("H rail minutes and any rail, boardings", [R, "wait_min", "walk_min", "boardings", "rail_min", "any_rail", JOB])
run("I logs plus rail, boardings", ["ln_ride_min", "ln_car_min", "wait_min", "walk_min", "boardings", "rail_min", "any_rail", JOB])

cols = []
for r in rows:
    for k in r:
        if k not in cols:
            cols.append(k)
with open(HERE / "boarding_diagnostics.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
