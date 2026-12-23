"""Scheduled running times by time of day on nine busy Metro routes: how much longer does the same trip take in afternoon traffic?

    python library/analysis/puget-sound-bus-route-market-share/route_speeds.py

For each route and direction, the stop pattern that runs most, in the January 2027 timetables: minutes end to end in the PM peak
(trips starting 16:00 to 18:00), midday (10:00 to 14:00) and late evening (21:30 to 24:00), and speed over straight lines
between stops. Late evening stands in for little traffic; evening trips also stop less, so not all of the difference is traffic.
Writes route_speeds.csv.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
MAP = HERE.parents[1] / "maps" / "puget-sound-commute-transit-routes"
ROUTES = ["C Line", "40", "70", "H Line", "D Line", "E Line", "62", "7", "36"]
WINDOWS = {"pm": (960, 1080), "midday": (600, 840), "late": (1290, 1440)}


def times(w):
    sys.path.insert(0, str(MAP))
    import transit_assign as ta
    ta.WINDOW = WINDOWS[w]
    stops, routes, patterns, _, _ = ta.load_feeds()
    out = []
    for r in ROUTES:
        for d in ("0", "1"):
            c = [p for p in patterns if routes[p["route"]]["agency"] == "king_county_metro" and routes[p["route"]]["route"] == r and p["dir"] == d]
            if not c:
                continue
            p = max(c, key=lambda x: len(x["stops"]) / x["headway"])
            at = [stops[s] for s in p["stops"]]
            km = sum(6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians(47.6))) for a, b in zip(at, at[1:]))
            out.append([r, ta.STOP_NAMES[p["stops"][0]] + " to " + ta.STOP_NAMES[p["stops"][-1]], d, len(at), w, float(p["ride"].sum()), km])
    return out


def main():
    with ProcessPoolExecutor(3) as ex:
        d = pd.DataFrame(sum(ex.map(times, WINDOWS), []), columns=["route", "ends", "direction", "stops", "time", "min", "km"])
    same = d.groupby(["route", "direction"]).stops.transform("nunique") == 1
    print("directions whose main pattern changes over the day:", d[~same][["route", "direction"]].drop_duplicates().values.tolist())
    t = d.pivot_table(index=["route", "direction"], columns="time", values="min").reset_index()
    t["pm_over_late_pct"] = (100 * (t.pm / t.late - 1)).round(0)
    km = d[d.time == "pm"].set_index(["route", "direction"]).km
    t["pm_mph"] = [round(km[(r, x)] / 1.609 / (m / 60), 1) for r, x, m in zip(t.route, t.direction, t.pm)]
    t["ends"] = [d[(d.route == r) & (d.direction == x) & (d.time == "pm")].ends.iloc[0] for r, x in zip(t.route, t.direction)]
    t[["route", "direction", "ends", "late", "midday", "pm", "pm_over_late_pct", "pm_mph"]].round(1).to_csv(HERE / "route_speeds.csv", index=False, lineterminator="\n")
    print(t.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
