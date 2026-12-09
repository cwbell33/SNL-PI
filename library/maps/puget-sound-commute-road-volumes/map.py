"""Draw the road heat maps from assign.py's output.

Needs numpy, matplotlib and pyproj. Run from the repository folder, after assign.py:

    python library/maps/puget-sound-commute-road-volumes/map.py

Writes, next to this file:
- map-region.png: King, Pierce and Snohomish counties;
- map-central.png: Seattle and the Eastside, closer up.
Each road segment is coloured and sized by the weekday commute trips assigned to
it, both directions together; darker and thicker means more trips.
Projection: UTM zone 10N (EPSG:32610), in kilometres.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LogNorm
from pyproj import Transformer

HERE = Path(__file__).parent
RAW = HERE / "raw"
LOW, HIGH = 10, 200_000  # colour scale, trips per weekday
VIEWS = {
    "map-region.png": ("King, Pierce and Snohomish counties", (-122.85, 46.75, -121.05, 48.30), (11, 12.5)),
    "map-central.png": ("Seattle and the Eastside", (-122.45, 47.48, -122.05, 47.78), (11, 9.5)),
}
SOURCE = ("Trips: observed 2024 home-to-work flows between census tracts (U.S. Census Bureau, LODES 8, primary "
          "jobs), each commuter routed both ways\non the fastest free-flow driving route; same-tract commutes "
          "left out. Roads: © OpenStreetMap contributors (ODbL). "
          "Projection: UTM zone 10N. Method: this map's assign.py.")


def main():
    with open(RAW / "segments.csv", newline="", encoding="utf-8") as f:
        trips = np.array([float(r["trips_total"]) for r in csv.DictReader(f)])
    lines = np.load(RAW / "segment_lines.npy", allow_pickle=True)  # our own file from assign.py
    to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    order = np.argsort(trips)  # draw busy roads last, on top
    cmap = plt.get_cmap("magma_r")
    norm = LogNorm(LOW, HIGH)
    for filename, (title, (w, s, e, n), size) in VIEWS.items():
        x0, y0 = to_m.transform(w, s)
        x1, y1 = to_m.transform(e, n)
        segs, vals = [], []
        for i in order:
            ln = lines[i]
            lat, lon = ln[:, 0], ln[:, 1]
            if lon.max() < w or lon.min() > e or lat.max() < s or lat.min() > n:
                continue
            x, y = to_m.transform(lon, lat)
            segs.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
            vals.append(trips[i])
        vals = np.array(vals)
        colors = cmap(norm(np.clip(vals, LOW, HIGH)))
        colors[vals < LOW] = (0.85, 0.85, 0.85, 1.0)
        widths = 0.15 + 2.2 * np.clip(np.log10(np.maximum(vals, 1)) - 1, 0, 4) / 4
        fig, ax = plt.subplots(figsize=size, dpi=200)
        ax.add_collection(LineCollection(segs, colors=colors, linewidths=widths, capstyle="round"))
        ax.set_xlim(x0 / 1000, x1 / 1000)
        ax.set_ylim(y0 / 1000, y1 / 1000)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_title(f"Commute trips on each road on a weekday, 2024: {title}\n"
                     "if every commuter drove the fastest route with no traffic",
                     loc="left", fontsize=13, fontweight="bold")
        sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = fig.colorbar(sm, ax=ax, shrink=0.45, pad=0.01)
        cb.set_label("Commute trips per weekday, both directions (log scale)")
        cb.set_ticks([10, 100, 1_000, 10_000, 100_000])
        cb.set_ticklabels(["10", "100", "1,000", "10,000", "100,000"])
        bar = 10 if filename == "map-region.png" else 2
        bx, by = x0 / 1000 + (x1 - x0) / 1000 * 0.04, y0 / 1000 + (y1 - y0) / 1000 * 0.04
        ax.plot([bx, bx + bar], [by, by], color="black", lw=2)
        ax.text(bx + bar / 2, by + (y1 - y0) / 1000 * 0.012, f"{bar} km", ha="center", fontsize=9)
        fig.text(0.02, 0.01, SOURCE, fontsize=7, color="#555555", va="bottom")
        fig.savefig(HERE / filename, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print(f"Wrote {filename} ({len(segs):,} segments)")


if __name__ == "__main__":
    main()
