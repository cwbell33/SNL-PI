"""Draw the transit maps from transit_assign.py's output.

Needs numpy, pandas, matplotlib and pyproj. Run from the repository folder, after
transit_assign.py here and the road map's assign.py (for the grey road background):

    python library/maps/puget-sound-commute-transit-routes/map.py

Writes, next to this file, map-region.png and map-central.png: morning transit commuters
between each pair of consecutive stops, all routes and both directions added together,
drawn as straight lines from stop to stop. Darker and thicker means more riders.
Projection: UTM zone 10N (EPSG:32610), in kilometres.
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import LogNorm
from pyproj import Transformer

HERE = Path(__file__).parent
RAW = HERE / "raw"
ROADS = HERE.parent / "puget-sound-commute-road-volumes" / "raw"
BACKGROUND = {"motorway", "trunk", "primary", "secondary"}
LOW, HIGH = 5, 20_000
VIEWS = {
    "region": ("King, Pierce and Snohomish counties", (-122.85, 46.75, -121.05, 48.30), (11, 12.5), 10),
    "central": ("Seattle and the Eastside", (-122.45, 47.48, -122.05, 47.78), (11, 9.5), 2),
}
SOURCE = ("Riders: observed 2024 home-to-work flows between census tracts (U.S. Census Bureau, LODES 8) times the home "
          "tract's transit share (ACS 2020-2024, B08301), routed on the quickest path\nthrough agency timetables for "
          "a weekday in January 2027 (King County Metro, Sound Transit, Community Transit, Pierce Transit, Everett "
          "Transit, WSF, Seattle Center Monorail). Transit scheduling,\ngeographic, and real-time data provided by "
          "permission of King County. Roads: © OpenStreetMap contributors (ODbL). Projection: UTM zone 10N. "
          "Method: this map's transit_assign.py.")
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


def corridors():
    """Riders between each pair of consecutive stops, all routes and both directions."""
    stops = {r["stop_key"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(RAW / "stops.csv"))}
    load = defaultdict(float)
    for r in csv.DictReader(open(RAW / "ride_loads.csv")):
        a, b = sorted((r["from_stop"], r["to_stop"]))
        load[(a, b)] += float(r["riders"])
    rows = [(stops[a], stops[b], v) for (a, b), v in load.items()]
    with open(RAW / "corridor_loads.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stop_a", "stop_b", "riders"])
        w.writerows([a, b, round(v, 2)] for (a, b), v in load.items())
    return rows


def main():
    rows = sorted(corridors(), key=lambda r: r[2])
    segs = pd.read_csv(ROADS / "segments.csv", usecols=["highway"])
    lines = np.load(ROADS / "segment_lines.npy", allow_pickle=True)  # our own file from the road map's assign.py
    bg_lines = [lines[i] for i in np.flatnonzero(segs.highway.isin(BACKGROUND).to_numpy())]
    cmap, norm = plt.get_cmap("YlGnBu"), LogNorm(LOW, HIGH)
    for view, (place, (w, s, e, n), size, bar) in VIEWS.items():
        x0, y0 = to_m.transform(w, s)
        x1, y1 = to_m.transform(e, n)
        fig, ax = plt.subplots(figsize=size, dpi=200)
        bg = []
        for ln in bg_lines:
            if ln[:, 1].max() < w or ln[:, 1].min() > e or ln[:, 0].max() < s or ln[:, 0].min() > n:
                continue
            x, y = to_m.transform(ln[:, 1], ln[:, 0])
            bg.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
        ax.add_collection(LineCollection(bg, colors="#dddddd", linewidths=0.4))
        tl, vals = [], []
        for (la1, lo1), (la2, lo2), v in rows:
            if max(lo1, lo2) < w or min(lo1, lo2) > e or max(la1, la2) < s or min(la1, la2) > n or v < 1:
                continue
            x, y = to_m.transform([lo1, lo2], [la1, la2])
            tl.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
            vals.append(v)
        vals = np.array(vals)
        t = np.clip(np.log10(np.maximum(vals, 1e-9) / LOW) / np.log10(HIGH / LOW), 0, 1)
        colors = cmap(0.25 + 0.75 * t)
        ax.add_collection(LineCollection(tl, colors=colors, linewidths=0.3 + 3.2 * t, capstyle="round"))
        ax.set_xlim(x0 / 1000, x1 / 1000)
        ax.set_ylim(y0 / 1000, y1 / 1000)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_title(f"Morning transit commuters on each line between stops: {place}\n"
                     "home tract's transit share, quickest path on the timetables, all routes and directions",
                     loc="left", fontsize=13, fontweight="bold")
        sm = plt.cm.ScalarMappable(norm=norm, cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
            "c", cmap(np.linspace(0.25, 1, 64))))
        cb = fig.colorbar(sm, ax=ax, shrink=0.45, pad=0.01)
        cb.set_label("Transit commuters, 6:45-8:45 a.m. service (log scale)")
        cb.set_ticks([10, 100, 1_000, 10_000])
        cb.set_ticklabels(["10", "100", "1,000", "10,000"])
        bx, by = x0 / 1000 + (x1 - x0) / 1000 * 0.04, y0 / 1000 + (y1 - y0) / 1000 * 0.04
        ax.plot([bx, bx + bar], [by, by], color="black", lw=2)
        ax.text(bx + bar / 2, by + (y1 - y0) / 1000 * 0.012, f"{bar} km", ha="center", fontsize=9)
        fig.text(0.02, 0.01, SOURCE, fontsize=6.5, color="#555555", va="bottom")
        fig.savefig(HERE / f"map-{view}.png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print(f"Wrote map-{view}.png ({len(tl):,} stop-to-stop lines)")


if __name__ == "__main__":
    main()
