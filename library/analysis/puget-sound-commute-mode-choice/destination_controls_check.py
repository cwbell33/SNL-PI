"""How much of the destination difference do the model's destination controls capture?

Run from the repository folder, after log_time_fit.py's inputs exist:

    python library/analysis/puget-sound-commute-mode-choice/destination_controls_check.py

Stage 1 of the log-time model (CTPP pairs, a baseline for each home tract) refitted four ways, differing only in how the work end of the
pair is controlled:
- none: no destination control at all;
- job density: ln(jobs per land area at the work tract), the model's control;
- job density and more: that, plus ln(distance from the work tract to downtown Seattle, taken as Westlake station) and ln(jobs in the
  work tract), a size measure;
- work-tract baselines: a constant for every work tract, which absorbs everything about it that does not change between pairs.
If the destination controls captured what makes downtown different, the weights would not move much between the last two columns.
Writes destination_controls_check.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import log_model as lm  # noqa: E402
import log_time_fit as L  # noqa: E402
import mode_choice as mc  # noqa: E402

BASE = ["ln_ride_min", "ln_car_min", "wait_min", "wait_offpeak_weakest_min", "walk_min", "boardings"]
WESTLAKE = (47.6113, -122.3376)


def main():
    d, ks0, y0, tot0 = L.load()
    tr = {r["tract"]: r for r in csv.DictReader(open(mc.TRACTS, newline="", encoding="utf-8")) if r["year"] == "2024"}
    lat = np.array([float(tr[t]["lat"]) for t in d["names"]])
    lon = np.array([float(tr[t]["lon"]) for t in d["names"]])
    jobs = np.array([float(tr[t]["jobs_held_by_any_wa_resident"].replace("<10", "5")) for t in d["names"]])
    km = 111.0 * np.hypot(lat - WESTLAKE[0], (lon - WESTLAKE[1]) * np.cos(np.radians(WESTLAKE[0])))
    for pre in ("", "pnr_"):  # destination features, the same for both ways of reaching transit
        d[pre + "ln_dist_downtown"] = np.log(np.maximum(km[d["dj"]], 0.2))
        d[pre + "ln_jobs_in_tract"] = np.log(np.maximum(jobs[d["dj"]], 1.0))
    variants = {
        "none": (BASE, "home"),
        "job density": (BASE + ["ln_job_density_work"], "home"),
        "job density and more": (BASE + ["ln_job_density_work", "ln_dist_downtown", "ln_jobs_in_tract"], "home"),
        "work-tract baselines": (BASE, "home and work"),
    }
    out = []
    for name, (feats, base) in variants.items():
        X, ok = lm.design(d, feats + ["park_and_ride_constant"])
        ks, y, tot = L.pair_data(d, ks0, y0, tot0, X, ok)
        if base == "home and work":
            nt = len(d["names"])
            while True:
                m = np.ones(len(ks), bool)
                for ids in (d["oi"][ks], d["dj"][ks]):
                    r = np.bincount(ids, weights=y, minlength=nt)
                    m &= r[ids] >= 1
                if m.all():
                    break
                ks, y, tot = ks[m], y[m], tot[m]
        pr = L.problem(d, ks, y, tot, X, ok, base)
        th, nll = pr.fit(polish=False)
        row = {"destination controls": name, "pairs": len(y), "log_likelihood": round(-nll, 1)}
        row.update({f: round(float(t), 4) for f, t in zip(feats + ["park_and_ride_constant"], th)})
        out.append(row)
        print(row, flush=True)
    cols = ["destination controls", "pairs", "log_likelihood"] + BASE + ["ln_job_density_work", "ln_dist_downtown", "ln_jobs_in_tract",
                                                                          "park_and_ride_constant"]
    with open(HERE / "destination_controls_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
