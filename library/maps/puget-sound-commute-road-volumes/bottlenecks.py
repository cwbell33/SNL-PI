"""Find the morning peak-hour bottlenecks: continuous stretches of road where the 7-8 a.m.
commute car traffic at equilibrium exceeds the road's capacity, ranked by the delay they cause.

Needs numpy, matplotlib and pyproj. Run from the repository folder, after assign.py and
equilibrium.py here:

    python library/maps/puget-sound-commute-road-volumes/bottlenecks.py

A bottleneck is a chain of road directions, joined end to start, on the same road (route
number or name) and all at or above MIN_RATIO of capacity. Local streets are left out
(equilibrium.py doesn't congest them). For each one:
- delay: vehicle-hours lost on the stretch, (congested time - free-flow time) x volume;
- peak volume and capacity where the ratio is highest (on pieces at least MIN_KM_FOR_PEAK long), and
  how many cars an hour exceed capacity there;
- direction of travel, and the nearest of a list of city centres to where it starts and ends
  (approximate; only to say roughly where it is).

Writes bottlenecks.csv and map-bottlenecks.png (the 20 worst, numbered) next to this file.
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
        v, c = float(r["volume_equilibrium"]), float(r["capacity_per_hour"])
        if s["hw"] in UNCONGESTED or c <= 0 or v / c < MIN_RATIO:
            continue
        d = int(r["direction"])
        a, b = (s["u"], s["v"]) if d == 1 else (s["v"], s["u"])
        hot.append({"seg": int(r["segment"]), "dir": d, "a": a, "b": b, "road": s["ref"] or s["name"] or "(unnamed)",
                    "hw": s["hw"], "km": float(r["km"]), "v": v, "c": c,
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
                    "peak_volume": round(worst["v"]), "capacity_per_hour": round(worst["c"]),
                    "volume_capacity_ratio": round(worst["v"] / worst["c"], 2),
                    "cars_over_capacity": round(worst["v"] - worst["c"]),
                    "start_lat": round(la1, 5), "start_lon": round(lo1, 5), "end_lat": round(la2, 5),
                    "end_lon": round(lo2, 5), "_segs": [m["seg"] for m in members]})
    out.sort(key=lambda r: -r["delay_vehicle_hours"])
    for k, r in enumerate(out, 1):
        r["rank"] = k
    fields = ["rank", "road", "road_type", "direction", "where", "km", "delay_vehicle_hours", "peak_volume",
              "capacity_per_hour", "volume_capacity_ratio", "cars_over_capacity",
              "start_lat", "start_lon", "end_lat", "end_lon"]
    with open(HERE / "bottlenecks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    total = sum(r["delay_vehicle_hours"] for r in out)
    all_delay = sum((float(r["equilibrium_min"]) - float(r["free_flow_min"])) * float(r["volume_equilibrium"]) / 60
                    for r in rows)
    print(f"{len(out)} bottlenecks; their delay {total:,.0f} vehicle-hours of {all_delay:,.0f} in all; "
          f"top {TOP} {sum(r['delay_vehicle_hours'] for r in out[:TOP]):,.0f}")
    for r in out[:TOP]:
        print(f"{r['rank']:>2} {r['road']:<24} {r['direction']:<11} {r['where']:<24} {r['km']:>5} km "
              f"delay {r['delay_vehicle_hours']:>7,.0f} vh  {r['peak_volume']:>6,}/{r['capacity_per_hour']:,} "
              f"= {r['volume_capacity_ratio']}")

    # Map: all main roads faint, the 20 worst bottlenecks in red, numbered.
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
    for r in out[:TOP][::-1]:
        ls = []
        for i in r["_segs"]:
            ln = lines[i]
            x, y = to_m.transform(ln[:, 1], ln[:, 0])
            ls.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
        ax.add_collection(LineCollection(ls, colors="#c0151a", linewidths=1.2 + 4 * r["delay_vehicle_hours"] /
                                         out[0]["delay_vehicle_hours"], capstyle="round"))
        mx, my = to_m.transform((r["start_lon"] + r["end_lon"]) / 2, (r["start_lat"] + r["end_lat"]) / 2)
        ax.annotate(str(r["rank"]), (mx / 1000, my / 1000), xytext=(6, 4), textcoords="offset points", fontsize=9,
                    fontweight="bold", color="#111111",
                    bbox={"boxstyle": "circle,pad=0.2", "fc": "white", "ec": "#c0151a", "lw": 0.8})
    ax.set_xlim(x0 / 1000, x1 / 1000)
    ax.set_ylim(y0 / 1000, y1 / 1000)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("The 20 worst morning commute bottlenecks, 7-8 a.m., at equilibrium\n"
                 "stretches where commute car traffic exceeds capacity, numbered by delay; thicker = more delay",
                 loc="left", fontsize=12, fontweight="bold")
    bx, by = x0 / 1000 + 4, y0 / 1000 + 4
    ax.plot([bx, bx + 10], [by, by], color="black", lw=2)
    ax.text(bx + 5, by + 1.2, "10 km", ha="center", fontsize=9)
    fig.text(0.02, 0.01, "Commute car trips leaving home 7:00-7:59 a.m. (LODES 2024 x ACS 2020-2024 B08301, B08302), "
             "routed at user equilibrium (equilibrium.py);\ncapacities estimated from OpenStreetMap lanes and road type. "
             "Roads: © OpenStreetMap contributors (ODbL). Projection: UTM zone 10N. Method: bottlenecks.py.",
             fontsize=7, color="#555555", va="bottom")
    fig.savefig(HERE / "map-bottlenecks.png", bbox_inches="tight", facecolor="white")
    print("Wrote bottlenecks.csv and map-bottlenecks.png")


if __name__ == "__main__":
    main()
