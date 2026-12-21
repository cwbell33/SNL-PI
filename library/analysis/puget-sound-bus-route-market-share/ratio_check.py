"""How much longer than driving do real transit trips take? Sets the cutoff for a "competitive" trip in route_potential.py.

    python library/analysis/puget-sound-bus-route-market-share/ratio_check.py

For each trip in the non-commute survey sample (PSRC household travel survey, 2017 to 2025, trips over 1.5 miles by car or
transit; not committed), the model's door-to-door transit minutes over its driving minutes for that pair of tracts and part of
the day. Writes ratio_check.csv: trips and share by transit in each band, and percentiles of the ratio for transit trips.
Driving minutes have no parking or walking to the car in them, which is why the ratios look high.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "puget-sound-full-day-model"))
import core  # noqa: E402

BANDS = [0, 2, 3, 3.7, 5, 6, 8, np.inf]


def main():
    names, _ = core.tracts()
    pos = {t: i for i, t in enumerate(names)}
    s = pd.read_csv(core.NC / "raw" / "trips_estimation.csv")
    for c in ("origin", "dest"):
        s[c] = s[f"{c}_tract_2020"].astype(str).str.replace(r"\.0$", "", regex=True).map(pos)
    s = s.dropna(subset=["origin", "dest"])
    s["ratio"] = np.nan
    for p in core.PERIODS:
        t, car, k = core.transit(names, f"_tp_{p}"), core.car_minutes(names, p), s.period == p
        o, d = s.origin[k].astype(int), s.dest[k].astype(int)
        s.loc[k, "ratio"] = np.where(t["ok"][o, d], (t["ride_min"] + t["wait_min"] + t["walk_min"])[o, d] / car[o, d], np.nan)
    s = s[s.ratio.notna()]
    b = s.groupby(pd.cut(s.ratio, BANDS), observed=False).transit.agg(["size", "sum", "mean"]).reset_index()
    rows = [["share by transit", str(r.ratio), r["size"], r["sum"], round(r["mean"], 3)] for _, r in b.iterrows()]
    q = s[s.transit == 1].ratio.quantile([.05, .25, .5, .75, .95])
    rows += [["percentile of transit trips", f"{int(k * 100)}th", "", "", round(v, 2)] for k, v in q.items()]
    out = pd.DataFrame(rows, columns=["measure", "band", "survey_trips", "transit_trips", "value"])
    out.to_csv(HERE / "ratio_check.csv", index=False, lineterminator="\n")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
