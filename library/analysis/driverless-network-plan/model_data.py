"""Prepares the data for the 3D model in model/. Run simulate.py and plan.py first. About 15 seconds.

    python library/analysis/driverless-network-plan/model_data.py

Writes model/routes.json (paths, stops and trips), plan.json (van needs by route and part of the day), map.json (terrain, water)
and raw/buildings.json (not committed: the City layer doesn't state terms for sharing copies).
Positions are meters east and north of the map's southwest corner.
"""
import csv
import io
import json
import math
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict

import plan as P
from simulate import DATA, HERE, PERIODS, TIMETABLE, cases

WEST, SOUTH, EAST, NORTH = -122.46, 47.27, -121.94, 47.80
MX, MY = 111320 * math.cos(math.radians(47.535)), 111200
OUT = HERE / "model"
STEPS = (0, 50, 150, 300, 500, 800)
LAYERS = DATA / "king-county-3d-map-layers"
xy = lambda lon, lat: (round((lon - WEST) * MX), round((lat - SOUTH) * MY))


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n")
    print(name, len(rows), "records", (OUT / name).stat().st_size // 1024, "KB")


def simplify(p, gap):
    """Douglas-Peucker: keeps the points that matter for the shape."""
    keep, stack = {0, len(p) - 1}, [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = p[a], p[b]
        long = math.hypot(x2 - x1, y2 - y1)
        far, at = 0, None
        for i in range(a + 1, b):
            x, y = p[i]
            d = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / long if long else math.hypot(x - x1, y - y1)
            if d > far:
                far, at = d, i
        if far > gap:
            keep.add(at)
            stack += [(a, at), (at, b)]
    return [p[i] for i in sorted(keep)]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    order = {r["route"]: r for r in csv.DictReader(open(HERE / "order.csv", encoding="utf-8"))}
    z = zipfile.ZipFile(TIMETABLE)
    table = lambda name: csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))
    secs = lambda t: sum(int(x) * m for x, m in zip(t.split(":"), (3600, 60, 1)))
    names = {r["route_id"]: r["route_short_name"] for r in table("routes.txt") if r["agency_id"] == "1"}
    weekday = {r["service_id"] for r in table("calendar.txt") if all(r[d] == "1" for d in ("tuesday", "wednesday", "thursday"))}
    trips = {r["trip_id"]: (names[r["route_id"]], int(r["direction_id"]), r["shape_id"]) for r in table("trips.txt") if names.get(r["route_id"]) in order and r["service_id"] in weekday}
    times = defaultdict(list)
    for r in table("stop_times.txt"):
        if r["trip_id"] in trips:
            times[r["trip_id"]].append((int(r["stop_sequence"]), secs(r["departure_time"]), float(r["shape_dist_traveled"] or 0), r["stop_id"]))
    groups = defaultdict(list)
    for t, rows in times.items():
        rows.sort()
        if 4 * 3600 <= rows[0][1] < 22 * 3600:
            groups[trips[t]].append(rows)
    shapes, need = defaultdict(list), {k[2] for k in groups}
    for r in table("shapes.txt"):
        if r["shape_id"] in need:
            shapes[r["shape_id"]].append((int(r["shape_pt_sequence"]), float(r["shape_pt_lon"]), float(r["shape_pt_lat"])))

    # riders aboard, on the main version of each route and direction
    aboard = defaultdict(dict)
    for c in cases()[0]:
        aboard[c["route"], int(c["direction"])][c["part"]] = (c["path"], [sum(v for (i, j), v in c["od"].items() if i <= k < j) for k in range(len(c["path"]) - 1)])

    out = []
    for (route, d, shape), runs in sorted(groups.items()):
        middle = sorted(runs, key=lambda t: t[-1][1] - t[0][1])[len(runs) // 2]
        end, took = middle[-1][2] - middle[0][2] or 1, middle[-1][1] - middle[0][1] or 1
        line = simplify([xy(x, y) for _, x, y in sorted(shapes[shape])], 12)
        flat = [line[0][0], line[0][1]]
        for a, b in zip(line, line[1:]):
            flat += [b[0] - a[0], b[1] - a[1]]
        stops = []
        for _, t, far, _ in middle:
            now = (round(1000 * (far - middle[0][2]) / end), round(1000 * (t - middle[0][1]) / took))
            if not stops or (now[0] > stops[-1][0] and now[1] > stops[-1][1]):
                stops.append(now)
        stops[-1] = (1000, 1000)
        out.append({"r": route, "d": d, "line": flat, "stops": [x for s in stops for x in s], "trips": [x for t in sorted(runs, key=lambda t: t[0][1]) for x in (round(t[0][1] / 60), max(1, round((t[-1][1] - t[0][1]) / 60)))], "_path": tuple(x[3] for x in middle), "_far": [round(1000 * (x[2] - middle[0][2]) / end) for x in middle]})
    # walls: people aboard an hour, in rough steps only (the counts are not ours to republish), on the version of the route whose stops match the counts best
    for key, parts in aboard.items():
        mine = [o for o in out if (o["r"], o["d"]) == key]
        if not mine:
            continue
        for part, (path, load) in parts.items():
            best = max(mine, key=lambda o: (len(set(path) & set(o["_path"])), len(o["trips"])))
            where = dict(zip(best["_path"], best["_far"]))
            wall = [(where[s], min(STEPS, key=lambda x: abs(x - v))) for s, v in zip(path, load) if s in where]
            slim = [w for i, w in enumerate(wall) if i == 0 or w[1] != wall[i - 1][1]]
            best.setdefault("wall", {})[part] = [int(x) for w in slim for x in w]
    write("routes.json", [{k: v for k, v in o.items() if k[0] != "_"} for o in out])

    # how many vans each route needs, by part of the day
    rows = list(csv.DictReader(open(HERE / "raw/cases.csv", encoding="utf-8")))
    by = defaultdict(list)
    for r in rows:
        by[r["route"], r["part"]].append(r)
    price = {(r["route"], r["part_of_day"]): r["van_price_where_standard_bus_wins"] for r in csv.DictReader(open(HERE / "routes.csv", encoding="utf-8"))}
    f = float
    plan = []
    for (route, part), rs in by.items():
        vans, mix = sum(f(r["better_vans_running"]) for r in rs), sum(f(r["mix_vans_running"]) + f(r["mix_pods_running"]) * P.POD / P.VAN for r in rs)
        plan.append({"r": route, "p": part, "price": int(price[route, part]), "van": {r["direction"]: round(f(r["same_vans"]) / f(r["buses_an_hour"]), 2) for r in rs},
                     "more": {r["direction"]: [round(f(r["better_vans"]) / f(r["buses_an_hour"]), 2), 0] if vans <= mix else [1, round(f(r["mix_pods"]) / f(r["buses_an_hour"]), 2)] for r in rs}})
    # average trip minutes, for each part of the day and van price
    trip = []
    for part in PERIODS:
        mine = {k: v for k, v in by.items() if k[1] == part}
        riders = sum(f(r["riders"]) for v in mine.values() for r in v)
        mean = lambda pick: round(sum(f(r["riders"]) * (f(r[pick(k, "wait")]) + f(r[pick(k, "ride")])) for k, v in mine.items() for r in v) / riders, 1)
        better = {(x["r"], x["p"]): "mix" if any(m[1] for m in x["more"].values()) else "better" for x in plan}
        trip.append({"p": part, "today": mean(lambda k, w: f"bus_{w}"), "vans": mean(lambda k, w: f"same_{w}"), "more": mean(lambda k, w: f"{better[k]}_{w}"),
                     "plan": [mean(lambda k, w: f"{'bus' if int(price[k]) < v else 'same'}_{w}") for v in range(30, 181, 5)]})
    write("plan.json", [{"kind": "route", "r": r, "group": int(o["group"][0]), "price": int(o["van_price_where_standard_bus_wins"]), "per": float(o["vans_per_bus"]), "highway": o["highway"] == "True"} for r, o in order.items()] + [{"kind": "part", **x} for x in plan] + [{"kind": "trip", **x} for x in trip])

    # terrain, water and buildings
    ground = [[int(v) for k, v in r.items() if k != "row"] for r in csv.DictReader(open(LAYERS / "terrain.csv", encoding="utf-8"))]
    land = [{"kind": "row", "h": row} for row in ground]
    rings = defaultdict(list)
    for r in csv.DictReader(open(LAYERS / "water.csv", encoding="utf-8")):
        rings[r["shape"]].append([v for p in r["points"].split() for v in xy(*map(float, p.split(",")))])
    towers = []
    for r in csv.DictReader(open(LAYERS / "raw/buildings.csv", encoding="utf-8")):
        if int(r["height_m"]) >= 18:
            p = [xy(*map(float, q.split(","))) for q in r["points"].split()]
            towers.append({"kind": "tower", "h": int(r["height_m"]), "p": [v for q in p for v in q]})
    write("map.json", [{"kind": "size", "east": round((EAST - WEST) * MX), "north": round((NORTH - SOUTH) * MY)}] + land + [{"kind": "water", "rings": v} for v in rings.values()])
    (OUT / "raw").mkdir(exist_ok=True)
    write("raw/buildings.json", towers)
