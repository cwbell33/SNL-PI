"""Draws both figures from tiers.csv and the timetable. Needs matplotlib.

    python library/analysis/driverless-van-line-tiers/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
WAIT, RIDE, INK, MUTED = "#d9772b", "#8a97a5", "#101418", "#56616d"
rows = {(r["line"], r["service"]): r for r in csv.DictReader(open(HERE / "tiers.csv", encoding="utf-8"))}
SHOW = [("Today's buses", "Today's buses"), ("Driverless buses", "Driverless buses"), ("Vans, 1 tier", "Vans, 1 tier"), ("Vans, 3 tiers", "Vans, 3 tiers"), ("Vans, nonstop between 5 zones", "Vans, 15 nonstop tiers")]
PANELS = [("Route 270, morning rush to Bellevue", "Route 270 to Bellevue"), ("E Line, morning rush to downtown", "E Line to downtown Seattle")]

fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.5), dpi=200, sharey=True)
for ax, (line, title) in zip(axes, PANELS):
    for i, (key, _) in enumerate(SHOW):
        w, r = float(rows[line, key]["wait_minutes"]), float(rows[line, key]["ride_minutes"])
        ax.barh(i, w, height=.6, color=WAIT)
        ax.barh(i, r, left=w + .08, height=.6, color=RIDE)
        if w >= 2:
            ax.text(w / 2, i, f"{w:.1f}", ha="center", va="center", fontsize=9, color=INK)
        ax.text(w + r / 2, i, f"{r:.1f}", ha="center", va="center", fontsize=9, color=INK)
        ax.text(w + r + .5, i, f"{w + r:.0f} min", va="center", fontsize=10, fontweight="bold")
    ax.set_yticks(range(len(SHOW)), [n for _, n in SHOW], fontsize=10)
    ax.set_title(title, fontsize=10.5, loc="left")
    ax.set_xlim(0, 37)
    ax.set_xlabel("Average minutes per rider", fontsize=9.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(left=False)
axes[0].invert_yaxis()
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=WAIT), plt.Rectangle((0, 0), 1, 1, color=RIDE)], labels=["Waiting", "Riding"], loc="upper right", ncol=2, frameon=False, fontsize=9.5, bbox_to_anchor=(.99, .99))
fig.suptitle("Small vans save riders time. Extra tiers don't add to it", x=.012, y=.98, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .012, "Simulated morning rush hour at today's operating cost. Vans have 12 seats and cost $40 an hour to run (our guess).\nRiders by stop: Seattle Transit Blog, fall 2025 to spring 2026 (Route 270 uses the routes it replaced). Timetable: King County Metro, December 2026.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .07, 1, .93))
fig.savefig(HERE / "figure-tiers.png")

# Route 270 at one moment: where the vehicles are, today and with vans
LINE = "Route 270, morning rush to Bellevue"
stops = [r for r in csv.DictReader(open(HERE.parents[1] / "datasets/king-county-metro-stops-and-schedules/stops.csv", encoding="utf-8")) if (r["route"], r["direction"], r["starting_hour"]) == ("270", "to Bellevue", "8")]
at = [float(r["scheduled_minutes"]) for r in stops]
fig, ax = plt.subplots(figsize=(9.6, 3.3), dpi=200)
for y, service, name in ((1, "Today's buses", "Today"), (0, "Vans, 1 tier", "Vans")):
    r = rows[LINE, service]
    gap = float(r["minutes_between"])
    ax.plot([at[0], at[-1]], [y, y], color="#c9d0d7", lw=5, solid_capstyle="round", zorder=1)
    ax.plot(at, [y] * len(at), "o", ms=5, mfc="white", mec=MUTED, mew=1, zorder=2)
    x = gap / 2
    while x < at[-1]:
        half, tall = (.75, .13) if y else (.32, .1)
        ax.add_patch(plt.Rectangle((x - half, y + .08), 2 * half, tall, color="#2a6fb0" if y else WAIT, zorder=3))
        x += gap
    ax.text(-1.2, y, name, ha="right", va="center", fontsize=11, fontweight="bold")
    ax.text(0, y + .33, f"One every {gap:.0f} minutes. Average wait {float(r['wait_minutes']):.0f} minutes, ride {float(r['ride_minutes']):.0f} minutes.", fontsize=9.5, color=INK)
for m, text in ((at[1], "University\nDistrict"), (at[4], "UW Medical\nCenter, Link"), (at[6], "Evergreen Point\n(SR 520)"), ((at[7] + at[13]) / 2, "Bellevue Way,\n7 stops"), (at[15], "Bellevue\nTransit Center")):
    ax.text(m, -.14, text, ha="center", va="top", fontsize=8.5, color=MUTED)
ax.set_xlim(-4, 32)
ax.set_ylim(-.6, 1.55)
ax.axis("off")
fig.suptitle("Route 270 toward Bellevue at one moment in the morning rush", x=.012, y=.97, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .02, "Spaced by scheduled minutes, not miles. Vehicles are drawn evenly spaced; circles are stops. Same operating cost for both. Vans have 12 seats and cost $40 an hour to run (our guess).\nSimulated waits and rides. Timetable: King County Metro, December 2026.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .06, 1, .95))
fig.savefig(HERE / "figure-route-270.png")
