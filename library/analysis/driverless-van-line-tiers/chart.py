"""Draws figure-tiers.png from tiers.csv. Needs matplotlib.

    python library/analysis/driverless-van-line-tiers/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
rows = {r["service"]: r for r in csv.DictReader(open(HERE / "tiers.csv", encoding="utf-8"))}
SHOW = [("Today's buses", "Today's buses"), ("Driverless buses, every stop", "Driverless buses"), ("Vans, every stop", "Vans, 1 tier"), ("Vans, every stop plus 2 downtown expresses", "Vans, 3 tiers"),
        ("Vans, every stop plus 9 downtown expresses", "Vans, 10 tiers"), ("Vans, nonstop between 5 zones", "Vans, 14 nonstop tiers")]
fig, ax = plt.subplots(figsize=(8.4, 4.1), dpi=200)
for i, (key, _) in enumerate(SHOW):
    w, r = float(rows[key]["wait_minutes"]), float(rows[key]["ride_minutes"])
    ax.barh(i, w, height=.6, color="#d9772b")
    ax.barh(i, r, left=w + .06, height=.6, color="#8a97a5")
    ax.text(w / 2, i, f"{w:.1f}", ha="center", va="center", fontsize=9, color="#101418")
    ax.text(w + r / 2, i, f"{r:.1f}", ha="center", va="center", fontsize=9, color="#101418")
    ax.text(w + r + .4, i, f"{w + r:.1f} min", va="center", fontsize=10, fontweight="bold")
ax.set_yticks(range(len(SHOW)), [n for _, n in SHOW], fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 30)
ax.set_xlabel("Average minutes per rider", fontsize=10)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(left=False)
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#d9772b"), plt.Rectangle((0, 0), 1, 1, color="#8a97a5")], labels=["Waiting", "Riding"], loc="upper right", ncol=2, frameon=False, fontsize=9.5, bbox_to_anchor=(.99, .93))
fig.suptitle("Small vans save time. Splitting them into many tiers gives it back", x=.012, y=.98, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .012, "Simulated E Line toward downtown at rush hour, 800 riders an hour, all at today's operating cost. Vans have 12 seats and cost $40 an hour to run (our guess).\nTimetable: King County Metro, December 2026.", fontsize=7, color="#56616d")
fig.tight_layout(rect=(0, .06, 1, .92))
fig.savefig(HERE / "figure-tiers.png")
