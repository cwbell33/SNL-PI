"""Export the commute model's data for the interactive map (app/index.html).

Needs numpy and pyproj. Run from the repository folder, after the scripts it reads from:
the fetch scripts of the LODES, population, travel-mode, departure-time and travel-time
datasets, the travel-time dataset's compute.py, the gravity model's `model.py calibrate`,
and the road map's assign.py.

    python library/visualizations/puget-sound-commute-model-app/export.py

Writes into app/ next to this file:
- tracts.json: one record per census tract, with its point, people, jobs, travel modes,
  share leaving home 7:00-7:59 a.m., and the model's trip ends;
- flows.json: observed 2024 commute flows between tracts with 10 or more workers
  (the committed LODES tract_flows.csv; smaller pairs are left out, as there);
- times.json: driving minutes between every pair of tracts, as base64 bytes, and the
  calibrated gravity-model parameter;
- roads.json: road segments with at least MIN_VEHICLES commute car trips a day, and
  other main roads as a faint background, simplified and in kilometres (UTM 10N);
- raw/transit.json (not committed): morning transit commuters between consecutive stops,
  from the transit map, for the app's transit layer.

Data rules followed here:
- Tract totals of 1 to 9 workers are replaced by 5 before publishing (data policy:
  counts under 10 are not shown). It changes the model's inputs negligibly.
- Missing driving times (Vashon Island, one rural tract) are estimated from straight-line
  distance with the line model.py fits, not from transit times, so the app publishes no
  data derived from the transit agencies' feeds.
"""
import base64
import csv
import json
import math
from pathlib import Path

import numpy as np
from pyproj import Transformer

HERE = Path(__file__).parent
OUT = HERE / "app"
LIB = HERE.parent.parent
DS = LIB / "datasets"
LODES = DS / "puget-sound-commute-flows-lodes"
MAP = LIB / "maps" / "puget-sound-commute-road-volumes"
MODEL = LIB / "analysis" / "puget-sound-commute-gravity-model"
YEAR = "2024"
MIN_VEHICLES = 10
BACKGROUND = {"motorway", "trunk", "primary", "secondary", "tertiary", "motorway_link", "trunk_link"}
SIMPLIFY_KM = 0.012
GRID_KM = 0.01  # coordinates are stored as whole multiples of 10 m
# City centres, approximate, for labels on the map and quick picks (the nearest tract to each point).
PLACES = [("Seattle", 47.6062, -122.3321), ("Bellevue", 47.6101, -122.2015), ("Redmond", 47.6740, -122.1215),
          ("Kirkland", 47.6815, -122.2087), ("Bothell", 47.7601, -122.2054), ("Lynnwood", 47.8209, -122.3151),
          ("Everett", 47.9790, -122.2021), ("Marysville", 48.0518, -122.1771), ("Renton", 47.4829, -122.2171),
          ("Kent", 47.3809, -122.2348), ("Federal Way", 47.3223, -122.3126), ("Auburn", 47.3073, -122.2285),
          ("Tacoma", 47.2529, -122.4443), ("Puyallup", 47.1854, -122.2929), ("Issaquah", 47.5301, -122.0326)]
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def small(n):
    return 5 if 0 < n < 10 else n


def simplify(pts, tol):
    """Douglas-Peucker on an (n, 2) array."""
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    ab = b - a
    L = math.hypot(*ab) or 1e-12
    rel = pts[1:-1] - a
    d = np.abs(ab[0] * rel[:, 1] - ab[1] * rel[:, 0]) / L
    k = int(np.argmax(d))
    if d[k] > tol:
        left = simplify(pts[:k + 2], tol)
        right = simplify(pts[k + 1:], tol)
        return np.vstack([left[:-1], right])
    return np.vstack([a, b])


def route_names(feeds_dir):
    """route key (feed:route_id) -> short name, from each feed's routes.txt."""
    import io
    import zipfile
    out = {}
    for f in read(feeds_dir / "feeds.csv"):
        if f["source"] == "osm":
            continue
        with zipfile.ZipFile(feeds_dir / "raw" / f["file"]) as z:
            for r in csv.DictReader(io.TextIOWrapper(z.open("routes.txt"), encoding="utf-8-sig")):
                out[f"{f['source']}:{r['route_id']}"] = r.get("route_short_name") or r.get("route_long_name") or ""
    return out


def main():
    OUT.mkdir(exist_ok=True)
    rows = [r for r in read(LODES / "tracts.csv") if r["year"] == YEAR]
    names = [r["tract"] for r in rows]
    index = {t: i for i, t in enumerate(names)}
    lon = np.array([float(r["lon"]) for r in rows])
    lat = np.array([float(r["lat"]) for r in rows])
    x, y = to_m.transform(lon, lat)
    x, y = np.asarray(x) / 1000, np.asarray(y) / 1000
    x0, y0 = float(np.floor(x.min() - 20)), float(np.floor(y.min() - 20))

    # Trip ends between different tracts, as in the gravity model (same-tract workers left out).
    O, D = np.zeros(len(names)), np.zeros(len(names))
    with open(LODES / "raw" / f"tract_flows_full_{YEAR}.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["home_tract"] != r["work_tract"]:
                O[index[r["home_tract"]]] += int(r["workers"])
                D[index[r["work_tract"]]] += int(r["workers"])
    pop = {r["tract"]: r for r in read(DS / "puget-sound-tract-population" / "tract_population.csv")}
    modes = {}
    for r in read(DS / "puget-sound-tract-commute-modes" / "raw" / "commute_modes_full.csv"):
        modes.setdefault(r["tract"], {})[r["variable"]] = int(r["workers"])
    dep = {}
    for r in read(DS / "puget-sound-tract-departure-times" / "raw" / "departure_times_full.csv"):
        dep.setdefault(r["tract"], {})[r["variable"]] = int(r["workers"])
    veh_w = {"B08301_003": 1, "B08301_005": 1 / 2, "B08301_006": 1 / 3, "B08301_007": 1 / 4,
             "B08301_008": 1 / 5.5, "B08301_009": 1 / 7, "B08301_016": 1, "B08301_017": 1}
    tracts = []
    for i, r in enumerate(rows):
        t = r["tract"]
        m, d, p = modes.get(t, {}), dep.get(t, {}), pop.get(t, {})
        tot = m.get("B08301_001", 0)
        pct = lambda v: round(100 * m.get(v, 0) / tot) if tot else None
        vpw = sum(m.get(v, 0) * k for v, k in veh_w.items()) / tot if tot else None
        dtot = d.get("B08302_001", 0)
        tracts.append({
            "id": t, "county": r["county"], "x": round(x[i] - x0, 2), "y": round(y[i] - y0, 2),
            "pop": int(p.get("population", 0) or 0), "o": small(int(O[i])), "d": small(int(D[i])),
            "alone": pct("B08301_003"), "pool": pct("B08301_004"), "transit": pct("B08301_010"),
            "walk": pct("B08301_019"), "bike": pct("B08301_018"), "wfh": pct("B08301_021"),
            "vpw": round(vpw, 3) if vpw is not None else None,
            "peak": round(100 * (d.get("B08302_007", 0) + d.get("B08302_008", 0)) / dtot) if dtot else None})
    places = []
    for name, la, lo in PLACES:
        px, py = to_m.transform(lo, la)
        places.append({"name": name, "x": round(px / 1000 - x0, 2), "y": round(py / 1000 - y0, 2),
                       "tract": names[int(np.argmin((x - px / 1000) ** 2 + (y - py / 1000) ** 2))]})
    (OUT / "tracts.json").write_text(json.dumps({"x0_km": x0, "y0_km": y0, "crs": "EPSG:32610",
                                                 "places": places, "tracts": tracts}, separators=(",", ":")),
                                     encoding="utf-8")

    flows = [[index[r["home_tract"]], index[r["work_tract"]], int(r["workers"])]
             for r in read(LODES / "tract_flows.csv") if r["year"] == YEAR]
    (OUT / "flows.json").write_text(json.dumps(flows, separators=(",", ":")), encoding="utf-8")

    # Driving minutes: r5py car times; gaps estimated from straight-line distance (see docstring).
    n = len(names)
    car = np.full((n, n), np.nan)
    for r in read(DS / "puget-sound-tract-travel-times" / "raw" / "travel_times.csv"):
        i, j = index.get(r["from_id"]), index.get(r["to_id"])
        if i is not None and j is not None and r["car_min"]:
            car[i, j] = float(r["car_min"])
    dist = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :])
    off = ~np.eye(n, dtype=bool)
    known = ~np.isnan(car) & off
    slope, intercept = np.polyfit(dist[known], car[known], 1)
    gap = np.isnan(car) & off
    car[gap] = intercept + slope * dist[gap]
    np.fill_diagonal(car, 0)
    minutes = np.clip(np.rint(car), 0, 255).astype(np.uint8)
    params = {r["cost"] + "/" + r["deterrence"]: float(r["beta"]) for r in read(MODEL / "parameters.csv")
              if r["year"] == YEAR and r["beta_from_year"] == YEAR}
    (OUT / "times.json").write_text(json.dumps({
        "n": n, "beta_per_min": params["car_min/exponential"], "min_minutes": 1,
        "estimated_pairs": int(gap.sum()), "gap_fit": [round(intercept, 2), round(slope, 3)],
        "car_minutes_b64": base64.b64encode(minutes.tobytes()).decode("ascii")}, separators=(",", ":")),
        encoding="utf-8")

    segs = read(MAP / "raw" / "segments.csv")
    lines = np.load(MAP / "raw" / "segment_lines.npy", allow_pickle=True)  # our own file from assign.py
    by_band = np.load(MAP / "raw" / "morning_by_departure.npy")
    bands = (MAP / "raw" / "departure_bands.txt").read_text(encoding="utf-8").strip().split("\n")
    peak = by_band[bands.index("7:00 a.m. to 7:29 a.m.")] + by_band[bands.index("7:30 a.m. to 7:59 a.m.")]
    busy, faint = [], []
    for i, s in enumerate(segs):
        v = float(s["vehicles_total"])
        if v < MIN_VEHICLES and s["highway"] not in BACKGROUND:
            continue
        ln = lines[i]
        sx, sy = to_m.transform(ln[:, 1], ln[:, 0])
        pts = simplify(np.column_stack([np.asarray(sx) / 1000 - x0, np.asarray(sy) / 1000 - y0]), SIMPLIFY_KM)
        q = np.rint(pts / GRID_KM).astype(int).ravel().tolist()
        if v >= MIN_VEHICLES:
            busy.append([round(v), round(float(peak[i])), round(float(s["trips_total"])), s["ref"] or s["name"]] + q)
        else:
            faint.append(q)
    busy.sort(key=lambda r: r[0])
    (OUT / "roads.json").write_text(json.dumps({"grid_km": GRID_KM, "busy": busy, "faint": faint},
                                               separators=(",", ":")), encoding="utf-8")
    # Transit layer, from the transit map's raw output. It is derived from the transit agencies' feeds,
    # whose terms on republishing aren't confirmed, so it goes to raw/ (not committed) and is published
    # only with the private app. The page works without it.
    tdir = LIB / "maps" / "puget-sound-commute-transit-routes"
    if (tdir / "raw" / "ride_loads.csv").exists():
        stops = {r["stop_key"]: (float(r["lat"]), float(r["lon"])) for r in read(tdir / "raw" / "stops.csv")}
        load, rnames = {}, {}
        route_label = route_names(DS / "puget-sound-tract-travel-times")
        for r in read(tdir / "raw" / "ride_loads.csv"):
            k = tuple(sorted((r["from_stop"], r["to_stop"])))
            load[k] = load.get(k, 0.0) + float(r["riders"])
            if float(r["riders"]) >= 1:
                rnames.setdefault(k, {})[route_label.get(r["route_key"], r["route_key"])] =                     rnames.get(k, {}).get(route_label.get(r["route_key"], r["route_key"]), 0) + float(r["riders"])
        out = []
        for (a, b), v in load.items():
            if v < 1:
                continue
            (la1, lo1), (la2, lo2) = stops[a], stops[b]
            px, py = to_m.transform([lo1, lo2], [la1, la2])
            q = np.rint((np.column_stack([np.asarray(px) / 1000 - x0, np.asarray(py) / 1000 - y0])) / GRID_KM)
            top = sorted(rnames.get((a, b), {}).items(), key=lambda kv: -kv[1])[:3]
            out.append([round(v), ", ".join(n for n, _ in top)] + q.astype(int).ravel().tolist())
        out.sort(key=lambda r: r[0])
        raw = HERE / "raw"
        raw.mkdir(exist_ok=True)
        (raw / "transit.json").write_text(json.dumps({"grid_km": GRID_KM, "segs": out}, separators=(",", ":")),
                                          encoding="utf-8")
        print(f"raw/transit.json: {len(out)} stop-to-stop lines (publish with the private app only)")
    for f in sorted(OUT.glob("*.json")):
        print(f"{f.name}: {f.stat().st_size / 1e6:.2f} MB")
    print(f"{len(tracts)} tracts, {len(flows)} flows, {len(busy)} busy and {len(faint)} faint road segments; "
          f"{int(gap.sum())} driving times estimated")


if __name__ == "__main__":
    main()
