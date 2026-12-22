"""Check the simulated Route 62 against real buses and the timetable, stretch by stretch.

    python library/analysis/route-62-simulation/compare.py

After simulate.py test, and fetch.py in route-62-live-bus-positions. Buses report their place about every 30 seconds, so the moment
a bus passes a point is interpolated between reports. Writes check.csv.
"""
import csv
import datetime
import json
import math
import statistics
import sys
import warnings
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

warnings.filterwarnings("ignore")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import sumolib  # noqa: E402

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "bus-delay-candidates"))
LIVE = HERE.parents[1] / "datasets" / "route-62-live-bus-positions" / "raw" / "positions.csv"
POINTS = {"Harrison St": (47.6221, -122.3423), "Aloha St": (47.6271, -122.3423), "Fremont Bridge, south end": (47.6459, -122.3496), "Fremont Bridge, north end": (47.6485, -122.3498),
          "Stone Way at 35th": (47.6500, -122.3424), "Stone Way at 45th": (47.6610, -122.3421)}
HOURS = {"AM": (7, 9.5), "MID": (10.5, 14.5), "PM": (16, 18.5)}  # wider than the simulated hour, for enough real buses


def main():
    net = sumolib.net.readNet(str(HERE / "raw" / "corridor.net.xml"))
    lines = {}
    for b in json.loads((HERE / "raw" / "buses.json").read_text()):
        if b["route"] == "62":
            pts, start, at = [], {}, 0
            for e in b["edges"]:
                start[e] = at
                g = net.getEdge(e).getShape()
                pts += [(at + net.getEdge(e).getLength() * k / 20, *sumolib.geomhelper.positionAtShapeOffset(g, sumolib.geomhelper.polyLength(g) * min(k / 20, .999))) for k in range(20)]
                at += net.getEdge(e).getLength()
            pts = np.array(pts)
            marks = {}
            for n, (a, o) in POINTS.items():
                x, y = net.convertLonLat2XY(o, a)
                marks[n] = pts[np.hypot(pts[:, 1] - x, pts[:, 2] - y).argmin(), 0]
            lines[b["direction"]] = (pts, start, dict(sorted(marks.items(), key=lambda q: q[1])), b)
    got = defaultdict(lambda: defaultdict(list))  # (direction, part, stretch) -> source -> minutes

    def split(track, d, part, source):
        t, s = zip(*track)
        s = np.maximum.accumulate(s)
        m = list(lines[d][2].items())
        for (a, p), (b, q) in zip(m, m[1:]):
            if s[0] <= p and s[-1] >= q:
                got[d, part, f"{a} to {b}"][source].append((np.interp(q, s + np.arange(len(s)) * 1e-6, t) - np.interp(p, s + np.arange(len(s)) * 1e-6, t)) / 60)

    runs = [r for f in (HERE / "raw" / "results").glob("*_today.json") for r in json.loads(f.read_text())[0]]
    runs = pd.DataFrame(runs, columns=["part", "seed", "option", "route", "direction", "due", "enter", "red", "finished", "dwell", "stops_made"])
    for r in runs[runs.route == "62"].itertuples():
        _, start, _, _ = lines[r.direction]
        split([(t, start[e]) for e, t in json.loads(r.enter).items()], r.direction, r.part, "simulated")
    live = pd.read_csv(LIVE, dtype=str)
    live = live[live.route == "62"].drop_duplicates(["vehicle", "trip", "time"])
    for (v, trip, d, day), g in live.groupby(["vehicle", "trip", "direction", "start_date"]):
        pts = lines[d][0]
        track, was = [], -1
        for t, a, o in sorted(zip(g.time.astype(float), g.lat.astype(float), g.lon.astype(float))):
            x, y = net.convertLonLat2XY(o, a)
            h = np.hypot(pts[:, 1] - x, pts[:, 2] - y)
            if h.min() < 40 and (not track or t > track[-1][0]):
                track.append((t, pts[h.argmin(), 0]))
        if len(track) > 5:
            hour = datetime.datetime.fromtimestamp(statistics.median(t for t, _ in track), ZoneInfo("America/Los_Angeles"))
            for part, (a, b) in HOURS.items():
                if a <= hour.hour + hour.minute / 60 < b:
                    split(track, d, part, "real")
    import lost_time as lt
    trips, _, st = lt.timetable()
    for t, (r, d) in trips.items():
        if r == "62":
            b = lines[d][3]
            place = {s[0]: lines[d][1][s[2]] + s[3] for s in b["stops"]}
            track = [(s[2] * 60, place[s[1]]) for s in sorted(st[t]) if s[1] in place]
            if len(track) > 5:
                for part, (a, c) in HOURS.items():
                    if a <= track[0][0] / 3600 < c:
                        track = [(track[0][0], track[0][1] - 60)] + track + [(track[-1][0], track[-1][1] + 60)]
                        split(track, d, part, "timetable")
    with open(HERE / "check.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["direction", "part", "stretch", "real_buses", "real_minutes", "real_slowest_tenth", "timetable_minutes", "simulated_minutes", "simulated_slowest_tenth", "simulated_buses"])
        for (d, part, n), x in sorted(got.items(), key=lambda q: (q[0][0], q[0][1])):
            m = lambda k: round(statistics.mean(x[k]), 2) if x[k] else ""
            hi = lambda k: round(float(np.quantile(x[k], .9)), 2) if x[k] else ""
            w.writerow([{"0": "north", "1": "south"}[d], part, n, len(x["real"]), m("real"), hi("real"), m("timetable"), m("simulated"), hi("simulated"), len(x["simulated"])])
    print(pd.read_csv(HERE / "check.csv").to_string())


if __name__ == "__main__":
    main()
