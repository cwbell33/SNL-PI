"""Draws figure-map.png: each route by when it should switch. Run plan.py first. Needs matplotlib. About 10 seconds.

    python library/analysis/driverless-network-plan/map.py
"""
import csv
import io
import math
import zipfile
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt

from simulate import HERE, TIMETABLE

GROUPS = {"1 switch first": ("#5aa7d6", 1.3, "Switch first: 59 routes"), "2 switch next": ("#1f5f99", 1.6, "Switch next: 25 routes"), "3 switch last": ("#d9772b", 2.6, "Switch last, busy: 14 routes")}
order = {r["route"]: r for r in csv.DictReader(open(HERE / "order.csv", encoding="utf-8"))}
z = zipfile.ZipFile(TIMETABLE)
table = lambda name: csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))
names = {r["route_id"]: r["route_short_name"] for r in table("routes.txt") if r["agency_id"] == "1"}
used = defaultdict(Counter)
for r in table("trips.txt"):
    if names.get(r["route_id"]) in order:
        used[names[r["route_id"]], r["direction_id"]][r["shape_id"]] += 1
want = {c.most_common(1)[0][0]: k[0] for k, c in used.items()}
points = defaultdict(list)
for r in table("shapes.txt"):
    if r["shape_id"] in want:
        points[r["shape_id"]].append((int(r["shape_pt_sequence"]), float(r["shape_pt_lon"]), float(r["shape_pt_lat"])))
fig, axes = plt.subplots(1, 2, figsize=(10, 7.6), dpi=200, width_ratios=(1, 1))
for ax, box, title in ((axes[0], (-122.43, -122.02, 47.27, 47.79), "King County"), (axes[1], (-122.42, -122.27, 47.545, 47.735), "Seattle")):
    for group, (color, width, _) in GROUPS.items():
        for shape, route in want.items():
            if order[route]["group"] == group:
                xy = sorted(points[shape])
                ax.plot([p[1] for p in xy], [p[2] for p in xy], color=color, lw=width, solid_capstyle="round", zorder=int(group[0]))
    ax.set_xlim(*box[:2])
    ax.set_ylim(*box[2:])
    ax.set_aspect(1 / math.cos(math.radians(47.6)))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=10.5, loc="left")
    for s in ax.spines.values():
        s.set_color("#d5dae0")
label = {"E Line": (-122.3447, 47.705), "D Line": (-122.3765, 47.683), "40": (-122.3665, 47.7015), "44": (-122.349, 47.6612), "62": (-122.305, 47.6757), "8": (-122.2965, 47.612), "7": (-122.2865, 47.562), "C Line": (-122.3865, 47.561), "H Line": (-122.3625, 47.553)}
for name, (x, y) in label.items():
    axes[1].text(x, y, name, fontsize=8.5, fontweight="bold", color="#101418", ha="center", va="center", zorder=9, path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])
fig.legend(handles=[plt.Line2D([], [], color=c, lw=w + 1) for c, w, _ in GROUPS.values()], labels=[n for *_, n in GROUPS.values()], loc="upper left", ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(.005, .955))
fig.suptitle("Metro routes, by when to switch from standard buses to driverless vans", x=.012, y=.985, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .01, "Boundaries are the edges of each panel. Simple latitude and longitude projection, scaled for 47.6° north. Routes without recent stop counts aren't shown.\nRoutes: King County Metro timetable, December 2026. Riders: Seattle Transit Blog, 2025 to August 2026.", fontsize=7, color="#56616d")
fig.tight_layout(rect=(0, .04, 1, .94))
fig.savefig(HERE / "figure-map.png")
