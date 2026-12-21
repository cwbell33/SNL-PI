"""Sketch map of a buses-first signal where the West Seattle Bridge splits for northbound SR 99.

    python library/analysis/puget-sound-bus-route-market-share/ramp_sketch.py

Lanes come from OpenStreetMap (downloaded to raw/osm/ if missing). The end of the bridge's bus lane, at the split, is read from
aerial photos dated 5 May 2025 (Esri World Imagery, Vantor), which show it running farther than OpenStreetMap does. Equirectangular
projection at 47.57 N. Writes ramp_sketch.png.
"""
import json
import math
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
RAW = HERE / "raw" / "osm"
TILES = ["-122.364,47.566,-122.352,47.576", "-122.352,47.566,-122.343,47.576", "-122.343,47.566,-122.333,47.576", "-122.343,47.576,-122.334,47.588", "-122.343,47.588,-122.332,47.599"]
SPLIT = -122.3434
LINK = [1166044759, 4744040, 185509443, 370819957, 32217295, 435897815]
BLUE, ORANGE, GREY = "#0072B2", "#D55E00", "#b8b8b8"


def load():
    RAW.mkdir(parents=True, exist_ok=True)
    nodes, ways = {}, {}
    for i, b in enumerate(TILES, 1):
        f = RAW / f"t{i}.json"
        if not f.exists():
            r = urllib.request.Request(f"https://api.openstreetmap.org/api/0.6/map.json?bbox={b}", headers={"User-Agent": "transit-research"})
            f.write_bytes(urllib.request.urlopen(r, timeout=60).read())
        for e in json.loads(f.read_text(encoding="utf-8"))["elements"]:
            if e["type"] == "node":
                nodes[e["id"]] = (e["lon"], e["lat"])
            elif e["type"] == "way" and e.get("tags", {}).get("highway", "").startswith(("motorway", "trunk")):
                ways[e["id"]] = e
    return {k: ([nodes[n] for n in w["nodes"] if n in nodes], w["tags"]) for k, w in ways.items()}


def main():
    w = load()
    feet = lambda g: sum(math.hypot((b[0] - a[0]) * math.cos(math.radians(47.571)), b[1] - a[1]) * 111195 for a, b in zip(g, g[1:])) * 3.28084
    link = [p for k in LINK for p in w[k][0]]
    ramp = [p for p in link if p[0] > SPLIT or p[1] > 47.5712 and p[0] > -122.3420]
    print(f"split to SR 99: {feet(ramp):,.0f} feet; exit lane beside the bus lane: {feet([p for p in link if p[0] <= SPLIT]):,.0f} feet")
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=150)
    for g, _ in w.values():
        ax.plot(*zip(*g), color=GREY, lw=2.2, solid_capstyle="round", zorder=1)
    ax.plot(*zip(*link), color=ORANGE, lw=4, zorder=3)
    bus = [370819950, 513402621, 370819956]
    ax.plot(*zip(*[(x, y + .00006) for k in bus for x, y in w[k][0] if x <= SPLIT + .0003]), color=BLUE, lw=4, zorder=4)
    for g, t in w.values():
        if "designated" in t.get("bus:lanes", "") and t.get("ref") == "SR 99":
            ax.plot(*zip(*g), color=BLUE, lw=4, zorder=4)
    y = min(link, key=lambda p: abs(p[0] - SPLIT))[1]
    ax.scatter([SPLIT], [y], s=170, color="black", zorder=6)
    note = dict(fontsize=10, arrowprops=dict(arrowstyle="-", color="black", lw=.8), zorder=7)
    ax.annotate("Buses-first signal at the split:\nholds cars, so buses move from\nthe bus lane onto a clear ramp", (SPLIT, y), (-122.3505, 47.5744), fontweight="bold", **note)
    ax.annotate("Bus lane beside the exit lane\n(red markings in photos)", (-122.3500, 47.5711), (-122.3535, 47.5689), color=BLUE, **note)
    ax.annotate(f"One-lane ramp, about {round(feet(ramp), -2):,.0f} feet;\ndeck about 23 to 28 feet wide,\ntoo narrow to add a bus lane", (-122.3383, 47.57025), (-122.3452, 47.5682), color=ORANGE, **note)
    ax.annotate("SR 99 bus lane starts here", (-122.3394, 47.5735), (-122.3388, 47.5749), color=BLUE, **note)
    ax.text(-122.3529, 47.5721, "West Seattle Bridge", fontsize=9, color="#555555")
    x0 = -122.3535
    ax.plot([x0, x0 + 1000 / 3.28084 / 111195 / math.cos(math.radians(47.571))], [47.5674] * 2, color="black", lw=2)
    ax.text(x0, 47.5675, "1,000 feet", fontsize=9)
    ax.set(xlim=(-122.3540, -122.3355), ylim=(47.5670, 47.5757), aspect=1 / math.cos(math.radians(47.571)), xticks=[], yticks=[])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Where West Seattle buses could skip the queue for northbound SR 99", loc="left", fontsize=13, fontweight="bold")
    fig.text(.02, .02, "Concept sketch, not an engineering design. North is up. Lanes: © OpenStreetMap contributors (ODbL), December 2026; bus lane end and widths read from\n"
             "Esri World Imagery (Vantor), 5 May 2025, so approximate. Equirectangular projection at 47.57° N.", fontsize=7.5, color="#444444")
    fig.subplots_adjust(left=.02, right=.98, top=.93, bottom=.08)
    fig.savefig(HERE / "ramp_sketch.png")


if __name__ == "__main__":
    main()
