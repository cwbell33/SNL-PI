"""Check the value of the fixes to every bus with counted riders instead of the travel model.

    python library/analysis/c-line-bus-priority/counted_riders_check.py

Needs numba (imported by the scripts it reuses) and the ridership dataset's raw stop files. For each Metro route that runs between the
same two stops as the C Line on a stretch, or crosses from West Seattle to Alaskan Way S & S Jackson St: counted riders on board at
the first stop times half the minutes the C Line loses there. Riders per trip and trips are by part of the day. Writes
counted_riders_check.csv, next to the model's hours.

Also estimates how much of the lost time is only riders getting on and off, which bus lanes and signals cannot give back. For each
route and stop: the time a trip spends boarding, less the same at late evening (the yardstick for lost time; the C Line's, if the
route has no late trips). We assume 3 seconds a rider and 10 seconds a stop made, with riders arriving at random (Poisson), and try
1.5 seconds a rider for quicker boarding through all doors. The share is held between 0 and 100% for each route, stretch and direction.
Shares weighted by riders and by trips go in boarding_share.csv. For the bridge, northbound only, like its fix.
"""
import contextlib
import glob
import io
import math
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SHARE = HERE.parent / "puget-sound-bus-route-market-share"
sys.path[:0] = [str(SHARE)]
import cline_load_check as lc  # noqa: E402
import cline_package as cp  # noqa: E402
import diagnose  # noqa: E402

sys.path.insert(0, str(cp.ct.MAP))


SECONDS = {"main": (3, 10), "quicker boarding": (1.5, 10)}  # a rider getting on or off; a stop made


def dwell(use, sec):
    """Minutes a trip spends at a stop where this many riders get on or off, on average."""
    return (use * sec[0] + (1 - math.exp(-use)) * sec[1]) / 60


def boarding_shares(files, legs, lost, bridge):
    use = {(route, str(r.stopId), r.direction, r.timeOfDay): r.tripBoardings + r.tripAlightings for route, d in files.items() for r in d.itertuples()}
    late = [v for (route, s, _, p), v in use.items() if route == "C Line" and p == "XNT" and ("C Line", s) in legs]
    late = sum(late) / len(late)
    rows = []
    for name, sec in SECONDS.items():
        tot = defaultdict(lambda: [0.0] * 4)  # (route, stretch, direction): riders' and trips' minutes lost, and spent boarding
        for route, d in files.items():
            t = d.groupby(["timeOfDay", "direction"])[["dailyBoardings", "tripBoardings"]].sum()
            trips = (t.dailyBoardings / t.tripBoardings.where(t.tripBoardings > 0)).fillna(0)
            for r in d.itertuples():
                found = legs.get((route, str(r.stopId)), ())
                for s, k in found:
                    north = k == "to" if isinstance(k, str) else k in lost and lost[k][2]
                    if s == "bridge_sr99" and not north:
                        continue
                    n = trips[(r.timeOfDay, r.direction)] / len(found)
                    m = (bridge[k] if isinstance(k, str) else lost[k][1])[lc.PARTS[r.timeOfDay][-1]]
                    extra = dwell(r.tripBoardings + r.tripAlightings, sec) - dwell(use.get((route, str(r.stopId), r.direction, "XNT"), late), sec)
                    x = tot[(route, s, r.direction)]
                    for i, v in enumerate((n * r.departingLoad * m, n * m, n * r.departingLoad * extra, n * extra)):
                        x[i] += v
        for s in cp.STRETCHES:
            for who in ("C Line only", "all buses there"):
                x = [v for (route, q, _), v in tot.items() if q == s and (route == "C Line" or who != "C Line only")]
                cut = [sum(min(max(v[i + 2], 0), v[i]) for v in x) / sum(v[i] for v in x) for i in (0, 1)]
                rows.append([name, s, who, *(100 * c for c in cut)])
    b = pd.DataFrame(rows, columns=["boarding", "stretch", "who_gains", "rider_time_pct", "bus_time_pct"])
    b.round(1).to_csv(HERE / "boarding_share.csv", index=False, lineterminator="\n")
    print(b.round(0).to_string())


def main():
    import transit_assign as ta
    lost = cp.lost_time()
    legs = defaultdict(set)  # (route, from stop) -> {(stretch, stop pair, or direction on the bridge)}
    for window in ((405, 525), (525, 900), (900, 1110), (1110, 1320), (1320, 1740)):
        ta.WINDOW = window
        with contextlib.redirect_stdout(io.StringIO()):
            stops, routes, patterns, _, _ = ta.load_feeds()
        for p in patterns:
            r = routes[p["route"]]
            if r["agency"] != cp.KCM:
                continue
            for a, b in zip(p["stops"], p["stops"][1:]):
                k = (a.split(":")[1], b.split(":")[1])
                if k in lost:
                    legs[(r["route"], k[0])].add((lost[k][0], k))
                    continue
                for end, far, way in ((b, a, "to"), (a, b, "from")):
                    if ta.STOP_NAMES.get(end) == cp.JACKSON and stops[far][1] < -122.355 and stops[far][0] < 47.59:
                        legs[(r["route"], k[0])].add(("bridge_sr99", way))
    bridge = {("to" if ta.STOP_NAMES[f"{cp.KCM}:{k[1]}"] == cp.JACKSON else "from"): m for k, (s, m) in lost.items() if s == "bridge_sr99"}
    out, seen, files = defaultdict(float), set(), {}
    for f in glob.glob(str(cp.ms.RIDERS.parent / "stops" / "kcm_*_261.csv")):
        code = Path(f).stem.split("_")[1]
        route = diagnose.RAPID.get(code, code)
        d = pd.read_csv(f)
        seen.add(route)
        files[route] = d
        t = d.groupby(["timeOfDay", "direction"])[["dailyBoardings", "tripBoardings"]].sum()
        trips = (t.dailyBoardings / t.tripBoardings.where(t.tripBoardings > 0)).fillna(0)
        for r in d.itertuples():
            on = r.departingLoad * trips[(r.timeOfDay, r.direction)]
            found = legs.get((route, str(r.stopId)), ())
            for s, k in found:  # a stop with two possible next stops splits its riders evenly
                m = bridge[k] if isinstance(k, str) else lost[k][1]
                out[(route, s)] += on / len(found) * m[lc.PARTS[r.timeOfDay][-1]] * .5 / 60
    north = {k: ta.STOP_NAMES[f"{cp.KCM}:{k[1]}"] == cp.JACKSON for k in lost}
    boarding_shares(files, legs, {k: (*v, north[k]) for k, v in lost.items()}, bridge)
    x = pd.Series(out).unstack(fill_value=0)[list(cp.STRETCHES)]
    print(x[x.sum(axis=1) > .5].round(1).sort_values("third_ave", ascending=False).to_string())
    print("no stop counts:", sorted({r for r, _ in legs} - seen))
    v = pd.read_csv(SHARE / "cline_package.csv")
    v = v[v.lost_time_recovered_pct == 50].set_index(["fix", "who_gains"]).rider_hours_saved_per_weekday
    res = pd.DataFrame({"counted_c_line_hours": x.loc["C Line"], "model_c_line_hours": [v[(s, "C Line only")] for s in x],
                        "counted_all_buses_hours": x.sum(), "model_all_buses_hours": [v[(s, "all buses there")] for s in x]})
    res.loc["all five"] = res.sum()
    res["counted_over_model_all_buses"] = res.counted_all_buses_hours / res.model_all_buses_hours
    res.round(2).rename_axis("stretch").to_csv(HERE / "counted_riders_check.csv", lineterminator="\n")
    print(res.round(2).to_string())


if __name__ == "__main__":
    main()
