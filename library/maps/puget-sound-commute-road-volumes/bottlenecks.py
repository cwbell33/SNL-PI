"""Find the morning peak-hour bottlenecks: continuous stretches of road where the 7-8 a.m.
car traffic at equilibrium (commuters plus background traffic, see background.py) exceeds the
road's capacity, ranked by the delay they cause.

Needs numpy, matplotlib and pyproj. Run from the repository folder, after assign.py and
equilibrium.py here:

    python library/maps/puget-sound-commute-road-volumes/bottlenecks.py

A bottleneck is a chain of road directions, joined end to start, on the same road (route
number or name) and all at or above MIN_RATIO of capacity. Local streets are left out
(equilibrium.py doesn't congest them). For each one:
- delay: vehicle-hours lost on the stretch, (congested time - free-flow time) x volume,
  commuters and background traffic together;
- peak volume and capacity where the ratio is highest (on pieces at least MIN_KM_FOR_PEAK long), and
  how many cars an hour exceed capacity there;
- direction of travel, and the nearest of a list of city centres to where it starts and ends
  (approximate; only to say roughly where it is).

Each stretch is flagged as a possible loading artifact when it is shorter than LOADING_KM and
starts or ends within LOADING_M of a point where tract trips enter the network (home tract
points and the job-weighted work points equilibrium.py uses).

Writes next to this file: bottlenecks.csv and map-bottlenecks.png (the 20 worst, numbered);
bottlenecks_arterial.csv and map-bottlenecks-arterial.png (arterials and collectors only).
"""
import csv
import math
import pickle
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from pyproj import Transformer

HERE = Path(__file__).parent
RAW = HERE / "raw"
MIN_RATIO = 1.0
MIN_KM_FOR_PEAK = 0.2  # the worst ratio is read from pieces at least this long, to skip very short pieces
UNCONGESTED = {"residential", "unclassified", "living_street"}
TOP = 20
ARTERIAL = {"primary", "primary_link", "secondary", "secondary_link", "tertiary", "tertiary_link"}
# A short stretch starting or ending this close to where a tract's trips enter the network may be an artifact
# of that single loading point rather than a real bottleneck.
LOADING_M, LOADING_KM = 400, 1.0
# City centres, approximate, only to say roughly where a bottleneck is (as in the app's export.py).
PLACES = [("Seattle", 47.6062, -122.3321), ("Bellevue", 47.6101, -122.2015), ("Redmond", 47.6740, -122.1215),
          ("Kirkland", 47.6815, -122.2087), ("Bothell", 47.7601, -122.2054), ("Lynnwood", 47.8209, -122.3151),
          ("Everett", 47.9790, -122.2021), ("Marysville", 48.0518, -122.1771), ("Renton", 47.4829, -122.2171),
          ("Kent", 47.3809, -122.2348), ("Federal Way", 47.3223, -122.3126), ("Auburn", 47.3073, -122.2285),
          ("Tacoma", 47.2529, -122.4443), ("Puyallup", 47.1854, -122.2929), ("Issaquah", 47.5301, -122.0326),
          ("Shoreline", 47.7557, -122.3415), ("Lakewood", 47.1718, -122.5185), ("Sammamish", 47.6163, -122.0356),
          ("Mill Creek", 47.8601, -122.2043), ("Tukwila", 47.4740, -122.2610)]
COMPASS = ["northbound", "eastbound", "southbound", "westbound"]
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


def main():
    with open(RAW / "graph.pickle", "rb") as f:  # our own file, written by assign.py
        segs, lines, coords = pickle.load(f)
    rows = list(csv.DictReader(open(RAW / "ue_directions.csv", newline="", encoding="utf-8")))
    hot = []
    for r in rows:
        s = segs[int(r["segment"])]
        bgv = float(r.get("background_volume") or 0)
        v, c = float(r["volume_equilibrium"]) + bgv, float(r["capacity_per_hour"])
        if s["hw"] in UNCONGESTED or c <= 0 or v / c < MIN_RATIO:
            continue
        d = int(r["direction"])
        a, b = (s["u"], s["v"]) if d == 1 else (s["v"], s["u"])
        hot.append({"seg": int(r["segment"]), "dir": d, "a": a, "b": b, "road": s["ref"] or s["name"] or "(unnamed)",
                    "hw": s["hw"], "km": float(r["km"]), "v": v, "c": c, "bg": bgv,
                    "delay": (float(r["equilibrium_min"]) - float(r["free_flow_min"])) * v / 60})
    # Join pieces of the same road that meet end to start (union-find).
    parent = list(range(len(hot)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    starts = defaultdict(list)
    for i, h in enumerate(hot):
        starts[(h["road"], h["a"])].append(i)
    for i, h in enumerate(hot):
        for j in starts.get((h["road"], h["b"]), []):
            parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i in range(len(hot)):
        groups[find(i)].append(hot[i])

    out = []
    for members in groups.values():
        delay = sum(m["delay"] for m in members)
        long_ = [m for m in members if m["km"] >= MIN_KM_FOR_PEAK] or members
        worst = max(long_, key=lambda m: m["v"] / m["c"])
        heads = {m["a"] for m in members} - {m["b"] for m in members}
        tails = {m["b"] for m in members} - {m["a"] for m in members}
        a = next(iter(heads)) if heads else members[0]["a"]
        b = next(iter(tails)) if tails else members[-1]["b"]
        (la1, lo1), (la2, lo2) = coords[a], coords[b]
        x1, y1 = to_m.transform(lo1, la1)
        x2, y2 = to_m.transform(lo2, la2)
        bearing = math.degrees(math.atan2(x2 - x1, y2 - y1)) % 360
        near = lambda la, lo: min(PLACES, key=lambda p: (p[1] - la) ** 2 + ((p[2] - lo) * 0.67) ** 2)[0]
        start, end = near(la1, lo1), near(la2, lo2)
        out.append({"road": worst["road"], "road_type": worst["hw"],
                    "direction": COMPASS[int(((bearing + 45) % 360) // 90)],
                    "where": start if start == end else f"{start} to {end}", "km": round(sum(m["km"] for m in members), 2),
                    "delay_vehicle_hours": round(delay, 1),
                    "peak_volume": round(worst["v"]), "of_which_background": round(worst["bg"]),
                    "capacity_per_hour": round(worst["c"]),
                    "volume_capacity_ratio": round(worst["v"] / worst["c"], 2),
                    "cars_over_capacity": round(worst["v"] - worst["c"]),
                    "start_lat": round(la1, 5), "start_lon": round(lo1, 5), "end_lat": round(la2, 5),
                    "end_lon": round(lo2, 5), "_segs": [m["seg"] for m in members]})
    near = loading_points(segs, coords)
    for r in out:
        ends = np.array(to_m.transform([r["start_lon"], r["end_lon"]], [r["start_lat"], r["end_lat"]])).T
        d, _ = near.query(ends)
        r["possible_loading_artifact"] = int(r["km"] < LOADING_KM and d.min() < LOADING_M)
    out.sort(key=lambda r: -r["delay_vehicle_hours"])
    for k, r in enumerate(out, 1):
        r["rank"] = k
    fields = ["rank", "road", "road_type", "direction", "where", "km", "delay_vehicle_hours", "peak_volume",
              "of_which_background",
              "capacity_per_hour", "volume_capacity_ratio", "cars_over_capacity",
              "start_lat", "start_lon", "end_lat", "end_lon", "possible_loading_artifact"]
    with open(HERE / "bottlenecks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    total = sum(r["delay_vehicle_hours"] for r in out)
    all_delay = sum((float(r["equilibrium_min"]) - float(r["free_flow_min"])) *
                    (float(r["volume_equilibrium"]) + float(r.get("background_volume") or 0)) / 60 for r in rows)
    print(f"{len(out)} bottlenecks; their delay {total:,.0f} vehicle-hours of {all_delay:,.0f} in all; "
          f"top {TOP} {sum(r['delay_vehicle_hours'] for r in out[:TOP]):,.0f}")
    for r in out[:TOP]:
        print(f"{r['rank']:>2} {r['road']:<24} {r['direction']:<11} {r['where']:<24} {r['km']:>5} km "
              f"delay {r['delay_vehicle_hours']:>7,.0f} vh  {r['peak_volume']:>6,}/{r['capacity_per_hour']:,} "
              f"= {r['volume_capacity_ratio']}")

    arterial = [r for r in out if r["road_type"] in ARTERIAL]
    for k, r in enumerate(arterial, 1):
        r["arterial_rank"] = k
    with open(HERE / "bottlenecks_arterial.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["arterial_rank"] + fields, lineterminator=chr(10), extrasaction="ignore")
        w.writeheader()
        w.writerows(arterial)
    print(f"{len(arterial)} arterial and collector bottlenecks; delay {sum(r['delay_vehicle_hours'] for r in arterial):,.0f}")
    for r in arterial[:TOP]:
        print(f"{r['arterial_rank']:>2} ({r['rank']:>3}) {r['road']:<28} {r['direction']:<11} {r['where']:<26} "
              f"{r['km']:>5} km delay {r['delay_vehicle_hours']:>5,.0f}  {r['peak_volume']:>5,}/{r['capacity_per_hour']:,}"
              f" = {r['volume_capacity_ratio']}  {'LOADING?' if r['possible_loading_artifact'] else ''}")
    draw(out[:TOP], "rank", segs, lines, "map-bottlenecks.png",
         "The 20 worst morning commute bottlenecks, 7-8 a.m., at equilibrium",
         "stretches where car traffic exceeds capacity, numbered by delay; thicker = more delay")
    draw(arterial[:TOP], "arterial_rank", segs, lines, "map-bottlenecks-arterial.png",
         "The 20 worst arterial and collector bottlenecks, 7-8 a.m., at equilibrium",
         "freeways and ramps left out; numbered by delay; hollow labels: next to a tract's loading point, may be an artifact")
    print("Wrote bottlenecks.csv, bottlenecks_arterial.csv, map-bottlenecks.png and map-bottlenecks-arterial.png")


def loading_points(segs, coords):
    """Network nodes where tract trips enter and leave, rebuilt as equilibrium.py builds them."""
    import equilibrium as eq  # same folder
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    u, v = [], []
    for s in segs:
        dirs = (1,) if s["oneway"] in ("yes", "true", "1") else (-1,) if s["oneway"] == "-1" else (1, -1)
        for d in dirs:
            a, b = (s["u"], s["v"]) if d == 1 else (s["v"], s["u"])
            if a != b:
                u.append(a); v.append(b)
    n = len(coords)
    G = csr_matrix((np.ones(len(u)), (u, v)), shape=(n, n))
    _, label = connected_components(G, directed=True, connection="strong")
    main_part = np.flatnonzero(label == np.bincount(label).argmax())
    nx_, ny_ = to_m.transform(coords[main_part, 1], coords[main_part, 0])
    tree = cKDTree(np.column_stack([nx_, ny_]))
    tr = {r["tract"]: r for r in csv.DictReader(open(eq.TRACTS, newline="", encoding="utf-8")) if r["year"] == "2024"}
    names = sorted(tr)
    tx, ty = to_m.transform([float(tr[t]["lon"]) for t in names], [float(tr[t]["lat"]) for t in names])
    _, snap = tree.query(np.column_stack([tx, ty]))
    node_of = {t: int(main_part[k]) for t, k in zip(names, snap)}
    nodes = set(node_of.values())
    for pts in eq.spread_work_points(names, tree, main_part, node_of).values():
        nodes.update(node for node, _ in pts)
    xy = np.array(to_m.transform(coords[list(nodes), 1], coords[list(nodes), 0])).T
    return cKDTree(xy)


def draw(items, rank_key, segs, lines, filename, title, subtitle):
    x0, y0 = to_m.transform(-122.75, 46.95)
    x1, y1 = to_m.transform(-121.85, 48.10)
    fig, ax = plt.subplots(figsize=(10, 12.5), dpi=200)
    bg = []
    for i, s in enumerate(segs):
        if s["hw"] in ("motorway", "trunk", "primary", "secondary", "motorway_link"):
            ln = lines[i]
            x, y = to_m.transform(ln[:, 1], ln[:, 0])
            bg.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
    ax.add_collection(LineCollection(bg, colors="#cfcfcf", linewidths=0.5))
    top = max(r["delay_vehicle_hours"] for r in items)
    for r in items[::-1]:
        ls = []
        for i in r["_segs"]:
            ln = lines[i]
            x, y = to_m.transform(ln[:, 1], ln[:, 0])
            ls.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
        ax.add_collection(LineCollection(ls, colors="#c0151a", linewidths=1.2 + 4 * r["delay_vehicle_hours"] / top,
                                         capstyle="round"))
        mx, my = to_m.transform((r["start_lon"] + r["end_lon"]) / 2, (r["start_lat"] + r["end_lat"]) / 2)
        flag = r["possible_loading_artifact"]
        ax.annotate(str(r[rank_key]), (mx / 1000, my / 1000), xytext=(6, 4), textcoords="offset points", fontsize=9,
                    fontweight="bold", color="#999999" if flag else "#111111",
                    bbox={"boxstyle": "circle,pad=0.2", "fc": "white", "ec": "#999999" if flag else "#c0151a",
                          "lw": 0.8, "ls": "--" if flag else "-"})
    ax.set_xlim(x0 / 1000, x1 / 1000)
    ax.set_ylim(y0 / 1000, y1 / 1000)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title(f"{title}\n{subtitle}", loc="left", fontsize=12, fontweight="bold")
    bx, by = x0 / 1000 + 4, y0 / 1000 + 4
    ax.plot([bx, bx + 10], [by, by], color="black", lw=2)
    ax.text(bx + 5, by + 1.2, "10 km", ha="center", fontsize=9)
    fig.text(0.02, 0.01, "Commute car trips leaving home 7:00-7:59 a.m. (LODES 2024 x ACS 2020-2024 B08301, B08302) plus background traffic from SDOT and WSDOT counts, "
             "routed at user equilibrium (equilibrium.py);\ncapacities estimated from OpenStreetMap lanes and road type. "
             "Roads: \u00a9 OpenStreetMap contributors (ODbL). Projection: UTM zone 10N. Method: bottlenecks.py.",
             fontsize=7, color="#555555", va="bottom")
    fig.savefig(HERE / filename, bbox_inches="tight", facecolor="white")
    plt.close(fig)

if __name__ == "__main__":
    main()
