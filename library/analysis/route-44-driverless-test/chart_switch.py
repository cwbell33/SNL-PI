"""Draws figure-switch.png from switch_point.csv. Needs matplotlib.

    python library/analysis/route-44-driverless-test/chart_switch.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
POD, VAN, INK, MUTED = "#d9772b", "#2b6ca3", "#101418", "#56616d"
rows = [r for r in csv.DictReader(open(HERE / "switch_point.csv", encoding="utf-8")) if r["line"] == "Evening rush to Ballard" and (r["van_cost"], r["pod_cost"]) == ("40", "22")]
line = lambda kind, goal: zip(*[(int(r["most_aboard_an_hour"]), int(r["cost_an_hour"])) for r in rows if r["added"] == kind and r["standard"] == goal])
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)
for x, name in ((79, "After\n7 p.m."), (111, "Midday"), (130, "Morning\nrush"), (260, "Evening\nrush")):
    ax.axvline(x, color="#d5dae0", lw=1, zorder=0)
    ax.text(x + (-3 if x < 120 else 3), 2480, name, ha="right" if x < 120 else "left", va="top", fontsize=8.5, color=MUTED)
for kind, goal, color, style, name, dy in (("4-seat pods", "20", POD, "-", "Pods", 0), ("12-seat vans", "17", VAN, "--", "Vans, shorter waits", 45), ("12-seat vans", "20", VAN, "-", "Vans, basic waits", -45)):
    x, y = line(kind, goal)
    ax.plot(x, y, color=color, ls=style, lw=2, marker="o", ms=4.5)
    ax.text(x[-1] + 5, y[-1] + dy, name, va="center", fontsize=9.5, color=INK)
ax.set_xlim(0, 400)
ax.set_ylim(0, 2500)
ax.set_xticks(range(0, 351, 50))
ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
ax.set_xlabel("People aboard an hour at the busiest point, one direction", fontsize=9.5)
ax.set_ylabel("Operating cost an hour", fontsize=9.5)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.suptitle("Route 44: pods suit quiet hours, vans suit busy ones", x=.012, y=.98, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .012, "Simulated, with no buses running. Vans cost \\$40 an hour and pods \\$22 (our guesses). Gray lines: Route 44's riders today.\nRiders by stop: Seattle Transit Blog, August 2025 to March 2026. Timetable: King County Metro, December 2026.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .06, 1, .97))
fig.savefig(HERE / "figure-switch.png")
