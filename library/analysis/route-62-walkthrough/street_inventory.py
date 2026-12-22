"""What is on the street along Route 62, and how much of its slow running is boarding.

    python library/analysis/route-62-walkthrough/street_inventory.py

After lost_time.py and segments.py in bus-delay-candidates. For each stretch between timetable checkpoints from 3rd Ave & Union St to
Stone Way N & N 45th St: traffic signals and bus-lane length from OpenStreetMap within 15 meters of Metro's route line (raw/osm/ and
raw/shapes.json, downloaded if missing), stops, minutes lost, and minutes of extra boarding against late evening. Boarding assumes 3
seconds for each rider getting on or off and 10 seconds for each stop made (our assumption, for low-floor buses with all-door
boarding). A stop is made if anyone uses it, with riders arriving at random (Poisson). Writes stretches.csv.
"""
import csv
import io
import json
import math
import sys
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
CAND = HERE.parent / "bus-delay-candidates"
sys.path.insert(0, str(CAND))
import lost_time as lt  # noqa: E402

RAW, STEP = HERE / "raw", .008
MARKS = {"0": ["3rd Ave & Union St", "Dexter Ave N & Roy St", "N 35th St & Fremont Ave N", "N 45th St & Stone Way N"],
         "1": ["Stone Way N & N 45th St", "Fremont Ave N & N 34th St", "Dexter Ave N & Republican St", "3rd Ave & Union St"]}
NAMES = {"0": ["Downtown to Mercer St", "Dexter Ave and Fremont Bridge", "Fremont to N 45th St"], "1": ["N 45th St to Fremont", "Fremont Bridge and Dexter Ave", "Mercer St to downtown"]}
SEC_RIDER, SEC_STOP = 3, 10


def xy(a, b):
    return b * 111320 * math.cos(math.radians(47.63)), a * 110574 + 0.0


def load():
    (RAW / "osm").mkdir(parents=True, exist_ok=True)
    trips, at, st = lt.timetable()
    z = zipfile.ZipFile(lt.GTFS)
    rd = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig"))
    if not (RAW / "shapes.json").exists():
        c, pts = defaultdict(Counter), defaultdict(list)
        for r in rd("trips.txt"):
            if trips.get(r["trip_id"], ("",))[0] == "62":
                c[r["direction_id"]][r["shape_id"]] += 1
        pick = {d: x.most_common(1)[0][0] for d, x in c.items()}
        for r in rd("shapes.txt"):
            if r["shape_id"] in pick.values():
                pts[r["shape_id"]].append((int(r["shape_pt_sequence"]), float(r["shape_pt_lat"]), float(r["shape_pt_lon"])))
        (RAW / "shapes.json").write_text(json.dumps({d: [p[1:] for p in sorted(pts[s])] for d, s in pick.items()}))
    shapes = json.loads((RAW / "shapes.json").read_text())
    nodes, ways, tags = {}, {}, {}
    for a, b in {(math.floor(a / STEP), math.floor(b / STEP)) for p in shapes.values() for a, b in p if a < 47.6625}:
        f = RAW / "osm" / f"{a}_{b}.json"
        if not f.exists():
            box = f"{b * STEP:.4f},{a * STEP:.4f},{(b + 1) * STEP:.4f},{(a + 1) * STEP:.4f}"
            f.write_bytes(urllib.request.urlopen(urllib.request.Request("https://api.openstreetmap.org/api/0.6/map.json?bbox=" + box, headers={"User-Agent": "transit-research"}), timeout=90).read())
        for e in json.loads(f.read_text(encoding="utf-8"))["elements"]:
            if e["type"] == "node":
                nodes[e["id"]] = (e["lat"], e["lon"])
                tags[e["id"]] = e.get("tags", {})
            elif e["type"] == "way" and "highway" in e.get("tags", {}):
                ways[e["id"]] = e
    return at, st, trips, shapes, nodes, ways, tags


def main():
    at, st, trips, shapes, nodes, ways, tags = load()
    legs = pd.read_csv(CAND / "raw" / "legs.csv", dtype={"route": str, "direction": str, "from_id": str})
    legs = legs[legs.route == "62"]
    b = pd.read_csv(lt.STOPS / "kcm_62_261.csv", dtype={"stopId": str})
    b = {(r.stopId, r.direction, r.timeOfDay): (r.tripBoardings, r.tripAlightings) for r in b.itertuples()}
    out = []
    for way, marks in MARKS.items():
        seq = Counter(tuple(s[1] for s in sorted(st[t])) for t, r in trips.items() if r == ("62", way)).most_common(1)[0][0]
        line = [xy(*p) for p in shapes[way]]
        along = [0.0]
        for p, q in zip(line, line[1:]):
            along.append(along[-1] + math.dist(p, q))

        def snap(p):
            best = (1e9, 0)
            for i, (u, v) in enumerate(zip(line, line[1:])):
                d2 = math.dist(u, v) ** 2 or 1e-9
                t = min(max(((p[0] - u[0]) * (v[0] - u[0]) + (p[1] - u[1]) * (v[1] - u[1])) / d2, 0), 1)
                best = min(best, (math.dist(p, (u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1]))), along[i] + t * math.sqrt(d2)))
            return best
        pos = {m: next(i for i, s in enumerate(seq) if at[s][0] == m) for m in marks}
        sig = sorted(m for n, g in tags.items() if g.get("highway") == "traffic_signals" or g.get("crossing") == "traffic_signals" for d, m in [snap(xy(*nodes[n]))] if d < 15)
        groups = []
        for m in sig:  # signals within 45 m are one junction
            if not groups or m - groups[-1] > 45:
                groups.append(m)
        lanes = []
        for w in ways.values():
            t = w["tags"]
            text = " ".join(f"{k}={v}" for k, v in t.items() if "bus" in k or "psv" in k)
            if not text or not ("lane" in text or t.get("bus") == "designated" or "designated" in text):
                continue
            g = [snap(xy(*nodes[n])) for n in w["nodes"] if n in nodes]
            for (d1, m1), (d2, m2) in zip(g, g[1:]):
                if d1 < 15 and d2 < 15 and abs(m2 - m1) < 400:
                    lanes.append((min(m1, m2), max(m1, m2), m2 > m1, t.get("name"), text))
        for name, m1, m2 in zip(NAMES[way], marks, marks[1:]):
            i, j = pos[m1], pos[m2]
            a0, a1 = snap(xy(*at[seq[i]][1:]))[1], snap(xy(*at[seq[j]][1:]))[1]
            row = [way, name, m1, m2, (a1 - a0) / 1609.34, j - i, sum(a0 < g < a1 for g in groups)]
            cov = [x for x in lanes if x[0] < a1 and x[1] > a0]
            print(way, name, sorted({(x[3], x[2], x[4][:110]) for x in cov}, key=str), round(sum(min(x[1], a1) - max(x[0], a0) for x in cov)), "m")
            seg = legs[(legs.direction == way) & legs.from_id.isin(seq[i:j])]
            for part in ("AM", "MID", "PM", "XEV"):
                p = seg[seg.part == part]
                row.append(p.groupby("from_id").min_lost.first().sum())

                def board(q):
                    side = "O" if way == "0" else "I"
                    use = [sum(b[(s, side, q)]) for s in seq[i:j] if (s, side, q) in b]
                    return (sum(use) * SEC_RIDER + sum(1 - math.exp(-u) for u in use) * SEC_STOP) / 60
                row.append(board(part) - board("XNT"))
            row += [seg.rider_hours_lost.sum(), seg.bus_hours_lost.sum()]
            out.append(row)
    d = pd.DataFrame(out, columns=["direction", "stretch", "from_stop", "to_stop", "miles", "stops", "signals", "lost_am", "boarding_am", "lost_midday", "boarding_midday", "lost_pm", "boarding_pm", "lost_evening", "boarding_evening", "rider_hours_lost", "bus_hours_lost"])
    d.round(2).to_csv(HERE / "stretches.csv", index=False, lineterminator="\n")
    print(d.drop(columns=["from_stop", "to_stop"]).round(2).to_string())


if __name__ == "__main__":
    main()
