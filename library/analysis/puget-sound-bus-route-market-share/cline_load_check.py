"""Check cline_package.py without the travel model: C Line riders counted on board each stretch, times half the minutes lost there.

    python library/analysis/puget-sound-bus-route-market-share/cline_load_check.py

Riders on board come from counted boardings less alightings, stop by stop, spring and summer 2026. Writes cline_load_check.csv.
"""
import pandas as pd

import cline_package as cp

PARTS = {"AM": ["early", "peak"], "MID": ["midday"], "PM": ["pm"], "XEV": ["evening"], "XNT": ["night"]}


def main():
    d = pd.read_csv(cp.ms.RIDERS.parent / "stops" / "kcm_673_261.csv")
    print(sorted(d.timeOfDay.unique()), sorted(d.direction.unique()))
    trips = d.dailyBoardings.groupby([d.timeOfDay, d.direction]).sum() / d.tripBoardings.groupby([d.timeOfDay, d.direction]).sum()
    print(trips.round(1).to_string())
    n = {}
    for r in d.itertuples():
        n[(str(r.stopId), r.timeOfDay)] = r.departingLoad * trips[(r.timeOfDay, r.direction)]
    lost = cp.lost_time()
    out, legs, found = dict.fromkeys(cp.STRETCHES, 0.0), 0, 0
    for (a, b), (s, m) in lost.items():
        for t in d.timeOfDay.unique():
            ps = PARTS[t]
            legs += 1
            found += (a, t) in n
            w = m[ps[-1]]  # the morning counts are nearly all in the morning peak
            out[s] += n.get((a, t), 0.0) * w * 0.5 / 60
    model = pd.read_csv(cp.HERE / "cline_package.csv")
    model = model[(model.who_gains == "C Line only") & (model.lost_time_recovered_pct == 50)].set_index("fix").rider_hours_saved_per_weekday
    f = pd.DataFrame({"hours_from_counted_riders": pd.Series(out).round(1), "hours_from_model": model.reindex(cp.STRETCHES)})
    f.loc["package"] = [round(sum(out.values()), 1), model["package"]]
    f.rename_axis("stretch").to_csv(cp.HERE / "cline_load_check.csv", lineterminator="\n")
    print(f"{found} of {legs} leg-times have counts"); print(f.to_string())


if __name__ == "__main__":
    main()
