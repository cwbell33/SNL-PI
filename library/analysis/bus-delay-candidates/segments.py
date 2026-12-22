"""Where candidate routes lose riders' time, between timetable checkpoints.

    python library/analysis/bus-delay-candidates/segments.py

After lost_time.py. Metro sets times only at some stops (timepoints) and spreads the rest evenly, so losses are added up between
timepoints. For each route and direction: the minutes lost per trip by part of the day, rider hours lost, and (all_routes) the rider
hours that every Metro route loses on the same stop-to-stop legs. Writes segments.csv.
"""
import csv
import io
import sys
import zipfile
from collections import Counter, defaultdict

import pandas as pd

import lost_time as lt

ROUTES = ["40", "62", "106", "60", "36", "160", "E Line", "D Line", "H Line", "5", "45", "150", "75", "65", "132"]


def main():
    trips, at, st = lt.timetable()
    z = zipfile.ZipFile(lt.GTFS)
    tp = {(r["trip_id"], r["stop_id"]) for r in csv.DictReader(io.TextIOWrapper(z.open("stop_times.txt"), "utf-8-sig")) if r["timepoint"] == "1" and r["trip_id"] in trips}
    seqs = defaultdict(Counter)
    for t, rows in st.items():
        rows.sort()
        if trips[t][0] in ROUTES:
            seqs[trips[t]][tuple((s[1], (t, s[1]) in tp) for s in rows)] += 1
    d = pd.read_csv(lt.HERE / "raw" / "legs.csv", dtype={"route": str, "direction": str, "from_id": str, "to_id": str})
    every = d.groupby(["from_id", "to_id"]).rider_hours_lost.sum()
    mine = d.groupby(["route", "direction", "from_id", "to_id"]).rider_hours_lost.sum()
    mins = d.set_index(["route", "direction", "from_id", "to_id", "part"]).min_lost
    miles = d.drop_duplicates(["from_id", "to_id"]).set_index(["from_id", "to_id"]).miles
    out = []
    for (route, way), c in seqs.items():
        seq = c.most_common(1)[0][0]
        marks = [i for i, (_, m) in enumerate(seq) if m]
        for i, j in zip(marks, marks[1:]):
            legs = [(seq[k][0], seq[k + 1][0]) for k in range(i, j)]
            m = {p: sum(mins.get((route, way, *g, p), 0) for g in legs) for p in ("AM", "MID", "PM")}
            out.append([route, way, i, at[seq[i][0]][0], at[seq[j][0]][0], sum(miles.get(g, 0) for g in legs), m["AM"], m["MID"], m["PM"],
                        sum(mine.get((route, way, *g), 0) for g in legs), sum(every.get(g, 0) for g in legs)])
    o = pd.DataFrame(out, columns=["route", "direction", "order", "from_stop", "to_stop", "miles", "min_lost_am", "min_lost_midday", "min_lost_pm", "rider_hours_lost", "all_routes_rider_hours_lost"])
    tot = d.groupby("route").rider_hours_lost.sum()
    o["share_of_route_pct"] = 100 * o.rider_hours_lost / o.route.map(tot)
    o.round(1).to_csv(lt.HERE / "segments.csv", index=False, lineterminator="\n")
    for r in ROUTES:
        x = o[o.route == r]
        print(f"\n{r}: main pattern covers {x.share_of_route_pct.sum():.0f}% of the route's {tot[r]:.0f} hours")
        print(x.sort_values("rider_hours_lost", ascending=False).head(6 if r in ROUTES[:6] else 3)[["direction", "from_stop", "to_stop", "miles", "min_lost_am", "min_lost_midday", "min_lost_pm", "rider_hours_lost", "all_routes_rider_hours_lost"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
