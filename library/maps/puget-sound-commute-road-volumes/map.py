"""Draw the road heat maps and the departure-time chart from assign.py's output.

Needs numpy, matplotlib and pyproj. Run from the repository folder, after assign.py:

    python library/maps/puget-sound-commute-road-volumes/map.py

Writes, next to this file:
- map-region.png, map-central.png: weekday commute car trips (vehicles), both
  directions, all day;
- map-peak-region.png, map-peak-central.png: morning commute car trips by people who
  leave home between 7:00 and 7:59 a.m., the busiest hour for leaving (ACS B08302);
Car trips weight each commuter by their home tract's vehicles per worker (ACS B08301).
- figure-departures.png: when commuters in the three counties leave home;
- after equilibrium.py: map-congested-region.png, map-congested-central.png (the same
  7:00-7:59 trips routed with congestion) and map-crowding-central.png (that traffic as a
  share of each road's estimated hourly capacity).
Each road segment is coloured and sized by its trips; darker and thicker means more.
Views: King, Pierce and Snohomish counties; and Seattle and the Eastside, closer up.
Projection: UTM zone 10N (EPSG:32610), in kilometres.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LogNorm, Normalize
from pyproj import Transformer

HERE = Path(__file__).parent
RAW = HERE / "raw"
DEPARTURES = HERE.parent.parent / "datasets" / "puget-sound-tract-departure-times" / "departure_times_region.csv"
PEAK = ("7:00 a.m. to 7:29 a.m.", "7:30 a.m. to 7:59 a.m.")
VIEWS = {
    "region": ("King, Pierce and Snohomish counties", (-122.85, 46.75, -121.05, 48.30), (11, 12.5), 10),
    "central": ("Seattle and the Eastside", (-122.45, 47.48, -122.05, 47.78), (11, 9.5), 2),
}
ROADS = "Roads: © OpenStreetMap contributors (ODbL). Projection: UTM zone 10N. Method: this map's assign.py."
SOURCE_DAY = ("Trips: observed 2024 home-to-work flows between census tracts (U.S. Census Bureau, LODES 8, primary "
              "jobs), times the home tract's vehicles per worker (ACS 2020-2024, B08301),\nrouted both ways on the "
              "fastest free-flow driving route; same-tract commutes left out. " + ROADS)
SOURCE_PEAK = ("Trips: observed 2024 home-to-work flows between census tracts (U.S. Census Bureau, LODES 8), times each "
               "home tract's vehicles per worker (ACS B08301) and share leaving home\n7:00-7:59 a.m. (ACS B08302), "
               "both 2020-2024, routed home to work on the fastest free-flow driving route; same-tract commutes left "
               "out. " + ROADS)
SOURCE_CONGESTED = SOURCE_PEAK.replace("routed home to work on the fastest free-flow driving route",
                                       "routed home to work at user equilibrium with BPR congestion (equilibrium.py)")
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


NO_TRAFFIC = "car trips from each home tract's travel modes, fastest route, no traffic"


def draw(filename, values, lines, view, title, unit, low, high, ticks, source, subtitle=NO_TRAFFIC, linear=False,
         cmap_name="magma_r", ticklabels=None):
    place, (w, s, e, n), size, bar = VIEWS[view]
    x0, y0 = to_m.transform(w, s)
    x1, y1 = to_m.transform(e, n)
    segs, vals = [], []
    for i in np.argsort(values):  # draw busy roads last, on top
        ln = lines[i]
        lat, lon = ln[:, 0], ln[:, 1]
        if lon.max() < w or lon.min() > e or lat.max() < s or lat.min() > n:
            continue
        x, y = to_m.transform(lon, lat)
        segs.append(np.column_stack([np.asarray(x) / 1000, np.asarray(y) / 1000]))
        vals.append(values[i])
    vals = np.array(vals)
    cmap = plt.get_cmap(cmap_name)
    norm = Normalize(low, high) if linear else LogNorm(low, high)
    colors = cmap(norm(np.clip(vals, low, high)))
    colors[vals < low] = (0.85, 0.85, 0.85, 1.0)
    if linear:
        widths = 0.15 + 2.2 * np.clip((vals - low) / (high - low), 0, 1)
    else:
        decades = np.log10(high / low)
        widths = 0.15 + 2.2 * np.clip(np.log10(np.maximum(vals, 1e-9) / low), 0, decades) / decades
    fig, ax = plt.subplots(figsize=size, dpi=200)
    ax.add_collection(LineCollection(segs, colors=colors, linewidths=widths, capstyle="round"))
    ax.set_xlim(x0 / 1000, x1 / 1000)
    ax.set_ylim(y0 / 1000, y1 / 1000)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title(f"{title}: {place}\n{subtitle}",
                 loc="left", fontsize=13, fontweight="bold")
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, shrink=0.45, pad=0.01)
    cb.set_label(unit)
    cb.set_ticks(ticks)
    cb.set_ticklabels(ticklabels or [f"{t:,}" for t in ticks])
    bx, by = x0 / 1000 + (x1 - x0) / 1000 * 0.04, y0 / 1000 + (y1 - y0) / 1000 * 0.04
    ax.plot([bx, bx + bar], [by, by], color="black", lw=2)
    ax.text(bx + bar / 2, by + (y1 - y0) / 1000 * 0.012, f"{bar} km", ha="center", fontsize=9)
    fig.text(0.02, 0.01, source, fontsize=7, color="#555555", va="bottom")
    fig.savefig(HERE / filename, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {filename} ({len(segs):,} segments)")


def departures_chart():
    with open(DEPARTURES, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["variable"] != "B08302_001"]
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    for r in rows:
        start, end = int(r["start_min"]) / 60, int(r["end_min"]) / 60
        per_half_hour = int(r["workers"]) / ((end - start) * 2)  # wide bands spread over their length
        peak = r["band"] in PEAK
        ax.bar(start, per_half_hour, width=end - start, align="edge", color="#0072B2" if peak else "#9ecae1",
               edgecolor="white", linewidth=0.8)
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 3))
    ax.set_xticklabels(["midnight", "3 a.m.", "6 a.m.", "9 a.m.", "noon", "3 p.m.", "6 p.m.", "9 p.m.", "midnight"])
    ax.set_ylabel("Workers leaving home, per half hour")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_title("When commuters leave home for work, King, Pierce and Snohomish counties, 2020-2024\n"
                 "Workers 16 and over who don't work from home; dark blue: 7:00-7:59 a.m., the busiest hour",
                 loc="left", fontsize=10)
    ax.grid(axis="y", color="#e5e5e5")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.text(0.01, 0.005, "Source: U.S. Census Bureau, American Community Survey 5-year estimates 2020-2024, table "
             "B08302. Bands longer than half an hour are spread evenly over their length.", fontsize=7,
             color="#555555")
    fig.savefig(HERE / "figure-departures.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Wrote figure-departures.png")


def main():
    with open(RAW / "segments.csv", newline="", encoding="utf-8") as f:
        trips = np.array([float(r["vehicles_total"]) for r in csv.DictReader(f)])
    lines = np.load(RAW / "segment_lines.npy", allow_pickle=True)  # our own file from assign.py
    day_ticks = [10, 100, 1_000, 10_000, 100_000]
    for view in VIEWS:
        draw(f"map-{view}.png", trips, lines, view, "Commute car trips on each road on a weekday, 2024",
             "Commute vehicle trips per weekday, both directions (log scale)", 10, 200_000, day_ticks, SOURCE_DAY)
    by_band = np.load(RAW / "morning_by_departure.npy")  # our own file from assign.py
    bands = (RAW / "departure_bands.txt").read_text(encoding="utf-8").strip().split("\n")
    peak = sum(by_band[bands.index(b)] for b in PEAK)
    for view in VIEWS:
        draw(f"map-peak-{view}.png", peak, lines, view,
             "Morning commute car trips leaving home 7:00-7:59 a.m., on each road",
             "Commute vehicle trips (log scale)", 1, 50_000, [1, 10, 100, 1_000, 10_000], SOURCE_PEAK)
    departures_chart()
    if (RAW / "ue_segments.csv").exists():  # from equilibrium.py
        with open(RAW / "ue_segments.csv", newline="", encoding="utf-8") as f:
            u = list(csv.DictReader(f))
        ue = np.array([float(r["peak_ue"]) for r in u])
        # Local streets are left uncongested in equilibrium.py (they connect tracts to main roads), so they
        # are left off the crowding map.
        vc = np.array([0.0 if r["highway"] in ("residential", "unclassified", "living_street")
                       else float(r["max_volume_capacity_ratio"]) for r in u])
        for view in VIEWS:
            draw(f"map-congested-{view}.png", ue, lines, view,
                 "Morning commute car trips leaving home 7:00-7:59 a.m., with congestion",
                 "Commute vehicle trips (log scale)", 1, 50_000, [1, 10, 100, 1_000, 10_000], SOURCE_CONGESTED,
                 subtitle="user equilibrium: each driver on the fastest route given everyone else's traffic")
        draw("map-crowding-central.png", vc, lines, "central",
             "How full each road is with 7-8 a.m. commuters, at equilibrium",
             "Commute traffic as a share of the road's hourly capacity", 0.2, 1.4, [0.2, 0.6, 1.0, 1.4],
             SOURCE_CONGESTED, subtitle="commute car trips leaving home 7:00-7:59 a.m. only; capacities are our "
             "estimates from lanes and road type", linear=True, cmap_name="YlOrRd",
             ticklabels=["20%", "60%", "100%", "140%"])


if __name__ == "__main__":
    main()
