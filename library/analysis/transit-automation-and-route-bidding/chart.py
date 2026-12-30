"""Draws figure-bus-hour.png from driver_share.csv and same_budget.csv. Needs matplotlib.

    python library/analysis/transit-automation-and-route-bidding/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
rows = [r for r in csv.DictReader(open(HERE / "same_budget.csv")) if r["share_of_hours_driverless"] == "1"]
today = int(next(r for r in rows if r["buses_per_remote_worker"] == "1")["cost_per_revenue_hour"])
bars = [("Today, with a driver", today)] + [(f"Driverless, one remote\nworker per {r['buses_per_remote_worker']} buses", int(r["cost_per_revenue_hour"])) for r in rows if r["buses_per_remote_worker"] != "1"]
# the driver's hour, from the same totals: saving at 1 to 10 is nine-tenths of it
driver = (today - bars[-1][1]) / .9
rest = today - driver
fig, ax = plt.subplots(figsize=(8, 3.9), dpi=200)
for i, (name, cost) in enumerate(bars):
    ax.barh(i, rest, color="#8a97a5", height=.58)
    ax.barh(i, cost - rest, left=rest + 1, color="#1f6fb2", height=.58)
    ax.text(cost + 5, i, f"${cost}", va="center", fontsize=11, fontweight="bold")
ax.text(rest / 2, 0, "Everything else", ha="center", va="center", fontsize=10, color="#101418")
ax.text(rest + driver / 2, 0, "Driver", ha="center", va="center", fontsize=10, color="white")
ax.text(rest + 4, 1.42, "Remote staff", va="center", fontsize=9, color="#1f6fb2")
ax.set_yticks(range(len(bars)), [b[0] for b in bars], fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 310)
ax.set_xlabel("Dollars per hour of Metro bus service", fontsize=10)
ax.set_title("Going driverless could cut a bus hour from $271 to about $191", loc="left", fontsize=12, fontweight="bold")
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(left=False)
fig.text(.01, .012, "2025 costs, National Transit Database. Driverless bars are what-ifs. They leave out the driving equipment, software and the buses.", fontsize=7.5, color="#56616d")
fig.tight_layout(rect=(0, .035, 1, 1))
fig.savefig(HERE / "figure-bus-hour.png")
