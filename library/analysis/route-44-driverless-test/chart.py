"""Draws figure-route-44.png from same_budget.csv and with_pods.csv. Needs matplotlib.

    python library/analysis/route-44-driverless-test/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
WAIT, RIDE, INK, MUTED = "#d9772b", "#8a97a5", "#101418", "#56616d"
rows = {(r["line"], r["service"]): r for f in ("with_pods.csv", "same_budget.csv") for r in csv.DictReader(open(HERE / f, encoding="utf-8")) if r.get("case", "Base") == "Base"}
SHOW = [("Today's buses", "Today's buses"), ("Driverless buses", "Driverless buses"), ("Vans, 1 tier", "12-seat vans"), ("Half the vans, plus pods", "Half the vans, plus 4-seat pods"), ("Pods only", "4-seat pods only")]
fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.5), dpi=200, sharey=True)
for ax, line in zip(axes, ("Evening rush to Ballard", "Morning rush to the U District")):
    for i, (key, _) in enumerate(SHOW):
        w, r = float(rows[line, key]["wait_minutes"]), float(rows[line, key]["ride_minutes"])
        ax.barh(i, w, height=.6, color=WAIT)
        ax.barh(i, r, left=w + .06, height=.6, color=RIDE)
        if w >= 2:
            ax.text(w / 2, i, f"{w:.1f}", ha="center", va="center", fontsize=9, color=INK)
        ax.text(w + r / 2, i, f"{r:.1f}", ha="center", va="center", fontsize=9, color=INK)
        ax.text(w + r + .4, i, f"{float(rows[line, key]['total_minutes']):.0f} min", va="center", fontsize=10, fontweight="bold")
    ax.set_yticks(range(len(SHOW)), [n for _, n in SHOW], fontsize=10)
    ax.set_title(line, fontsize=10.5, loc="left")
    ax.set_xlim(0, 30)
    ax.set_xlabel("Average minutes per rider", fontsize=9.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(left=False)
axes[0].invert_yaxis()
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=WAIT), plt.Rectangle((0, 0), 1, 1, color=RIDE)], labels=["Waiting", "Riding"], loc="upper right", ncol=2, frameon=False, fontsize=9.5, bbox_to_anchor=(.99, .99))
fig.suptitle("Route 44: vans save time, but pods alone fail in the evening rush", x=.012, y=.98, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .012, "Simulated at today's operating cost. Vans cost \\$40 an hour and pods \\$22 (our guesses).\nRiders by stop: Seattle Transit Blog, August 2025 to March 2026. Timetable: King County Metro, December 2026.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .07, 1, .93))
fig.savefig(HERE / "figure-route-44.png")
