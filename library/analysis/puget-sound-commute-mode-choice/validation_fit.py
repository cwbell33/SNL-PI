"""How closely does the current model's predicted transit share match the ACS share, tract by tract, on tracts it was not fitted to?

Run from the repository folder, after log_time_fit.py final:

    python library/analysis/puget-sound-commute-mode-choice/validation_fit.py

Stage 1 is held at the published fit (log_model_parameters.csv). Stage 2 is refitted on four of five folds of home tracts, and the
fifth fold is predicted: so every tract's prediction here comes from a fit that never saw it. (Stage 1, the pair weights, did see
every tract; household_fit.py's screen does the same.) Writes:
- validation_by_group.csv: observed and predicted transit share (car and transit commuters, weighted by commuters) for each county and for the region;
- validation_by_decile.csv: tracts grouped by their predicted share (ten groups with equal commuters): observed and predicted share in each;
- validation_by_tract.csv: each tract's observed and predicted share and commuters (ACS 2020-2024 estimates).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import log_time_fit as lt  # noqa: E402

FOLDS = 5
COUNTY = {"53033": "King", "53053": "Pierce", "53061": "Snohomish"}


def main():
    d, ks, y, tot = lt.load()
    with open(HERE / "log_model_parameters.csv", newline="", encoding="utf-8") as f:
        published = {r["term"]: float(r["coefficient"]) for r in csv.DictReader(f)}
    t1 = np.array([published[k] for k in lt.PAIR])
    X, ok = lt.lm.design(d, lt.PAIR + lt.HOME + ["park_and_ride_constant"])
    n = len(d["names"])
    _, usable = lt.mc.fit_tracts(d)
    folds = np.random.default_rng(0).integers(0, FOLDS, n)
    pred = np.full(n, np.nan)
    for k in range(FOLDS):
        th, _ = lt.stage2(d, X, ok, t1, usable & (folds != k))
        p, has = lt.mc.tract_share(th, X, ok, d, 0.0)
        pred[(folds == k) & has] = p[(folds == k) & has]
    T, C = d["transit_n"], d["car_n"]
    w = T + C
    keep = usable & ~np.isnan(pred) & (w > 0)
    obs = np.divide(T, w, out=np.zeros(n), where=w > 0)
    names = [str(t) for t in d["names"]]
    county = np.array([COUNTY.get(t[:5], "other") for t in names])

    def line(label, m):
        wt = w[m]
        return {"group": label, "tracts": int(m.sum()), "car_and_transit_commuters": int(wt.sum()),
                "observed_transit_share_pct": round(100 * float(T[m].sum() / wt.sum()), 2),
                "predicted_transit_share_pct": round(100 * float((pred[m] * wt).sum() / wt.sum()), 2),
                "mean_absolute_error_points": round(100 * float(np.average(np.abs(obs[m] - pred[m]), weights=wt)), 2),
                "correlation": round(float(np.corrcoef(obs[m], pred[m])[0, 1]), 3)}

    rows = [line("All tracts", keep)] + [line(c + " County", keep & (county == c)) for c in COUNTY.values()]
    lt.write(HERE / "validation_by_group.csv", rows)
    order = np.flatnonzero(keep)[np.argsort(pred[keep])]
    cum = np.cumsum(w[order]) / w[order].sum()
    band = np.minimum((cum * 10).astype(int), 9)
    dec = []
    for b in range(10):
        m = np.zeros(n, bool)
        m[order[band == b]] = True
        r = line(f"Decile {b + 1} of predicted share", m)
        r["lowest_predicted_pct"] = round(100 * float(pred[m].min()), 1)
        r["highest_predicted_pct"] = round(100 * float(pred[m].max()), 1)
        dec.append(r)
    lt.write(HERE / "validation_by_decile.csv", dec)
    tracts = [{"tract": names[i], "county": county[i], "car_and_transit_commuters": int(w[i]),
               "observed_transit_share_pct": round(100 * float(obs[i]), 1), "predicted_transit_share_pct": round(100 * float(pred[i]), 1)}
              for i in np.flatnonzero(keep)]
    lt.write(HERE / "validation_by_tract.csv", tracts)
    for r in rows + dec:
        print(r)


if __name__ == "__main__":
    main()
