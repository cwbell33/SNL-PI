"""Check the value of the fixes to every bus with counted riders instead of the travel model.

    python library/analysis/c-line-bus-priority/counted_riders_check.py

Needs numba (imported by the scripts it reuses) and the ridership dataset's raw stop files. For each Metro route that runs between the
same two stops as the C Line on a stretch, or crosses from West Seattle to Alaskan Way S & S Jackson St: counted riders on board at
the first stop times half the minutes the C Line loses there. Riders per trip and trips are by part of the day. Writes
counted_riders_check.csv, next to the model's hours.
"""
import contextlib
import glob
import io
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
    out, seen = defaultdict(float), set()
    for f in glob.glob(str(cp.ms.RIDERS.parent / "stops" / "kcm_*_261.csv")):
        code = Path(f).stem.split("_")[1]
        route = diagnose.RAPID.get(code, code)
        d = pd.read_csv(f)
        seen.add(route)
        t = d.groupby(["timeOfDay", "direction"])[["dailyBoardings", "tripBoardings"]].sum()
        trips = (t.dailyBoardings / t.tripBoardings.where(t.tripBoardings > 0)).fillna(0)
        for r in d.itertuples():
            on = r.departingLoad * trips[(r.timeOfDay, r.direction)]
            found = legs.get((route, str(r.stopId)), ())
            for s, k in found:  # a stop with two possible next stops splits its riders evenly
                m = bridge[k] if isinstance(k, str) else lost[k][1]
                out[(route, s)] += on / len(found) * m[lc.PARTS[r.timeOfDay][-1]] * .5 / 60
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
