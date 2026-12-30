"""Draws figure-switch.png and figure-status-quo.png from switch_point.csv and today.csv. Needs matplotlib.

    python library/analysis/route-44-driverless-test/chart_switch.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
POD, VAN, BUS, INK, MUTED = "#d9772b", "#2b6ca3", "#101418", "#101418", "#56616d"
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
now = [(int(r["most_aboard_an_hour"]), int(r["cost_an_hour"])) for r in csv.DictReader(open(HERE / "today.csv", encoding="utf-8"))]
ax.scatter(*zip(*now), color=BUS, marker="s", s=52, zorder=4, edgecolor="white", linewidth=1)
ax.text(134, 1400, "Today's buses", ha="left", va="center", fontsize=9.5, fontweight="bold", color=INK)
ax.set_xlim(0, 400)
ax.set_ylim(0, 2500)
ax.set_xticks(range(0, 351, 50))
ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
ax.set_xlabel("People aboard an hour at the busiest point, one direction", fontsize=9.5)
ax.set_ylabel("Operating cost an hour", fontsize=9.5)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.suptitle("Route 44: pods suit quiet hours, vans suit busy ones", x=.012, y=.98, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .012, "Simulated. Lines: no buses, at evening driving times. Squares: today's buses, with longer trips. Vans cost \\$40 an hour and pods \\$22 (our guesses).\nRiders by stop: Seattle Transit Blog, August 2025 to March 2026. Timetable: King County Metro, December 2026.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .06, 1, .97))
fig.savefig(HERE / "figure-switch.png")

# today's buses against pods and vans, at each time of day
every = list(csv.DictReader(open(HERE / "switch_point.csv", encoding="utf-8")))
buses = {r["line"]: r for r in csv.DictReader(open(HERE / "today.csv", encoding="utf-8"))}
new = {(r["line"], r["added"]): r for r in every if (r["standard"], r["riders_against_today"], r["van_cost"], r["pod_cost"]) == ("20", "1", "40", "22")}
times = [("Morning rush to the U District", "Morning rush\nto the U District"), ("Midday to the U District", "Midday\nto the U District"), ("Evening rush to Ballard", "Evening rush\nto Ballard"), ("After 7 p.m. to Ballard", "After 7 p.m.\nto Ballard")]
kinds = [("Today's buses", "#8a97a5", lambda t: buses[t]), ("4-seat pods", POD, lambda t: new[t, "4-seat pods"]), ("12-seat vans", VAN, lambda t: new[t, "12-seat vans"])]
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.4), dpi=200, sharey=True)
for ax, field, title, show, top in zip(axes, ("cost_an_hour", "total_minutes"), ("Operating cost an hour", "Average trip, minutes (wait plus ride)"), (lambda v: f"\\${v:,.0f}", lambda v: f"{v:.0f}"), (2200, 24)):
    for j, (name, color, get) in enumerate(kinds):
        for i, (t, _) in enumerate(times):
            v = float(get(t)[field])
            ax.barh(i + (j - 1) * .27, v, height=.24, color=color, label=name if i == 0 else None)
            ax.text(v + top * .012, i + (j - 1) * .27, show(v), va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(len(times)), [n for _, n in times], fontsize=9.5)
    ax.set_title(title, fontsize=10.5, loc="left")
    ax.set_xlim(0, top)
    ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.tick_params(left=False)
axes[0].invert_yaxis()
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper right", ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(.99, .95))
fig.suptitle("Route 44: today's buses against pods or vans alone", x=.012, y=.985, ha="left", fontsize=12.5, fontweight="bold")
fig.text(.012, .012, "Simulated. Pods and vans: the fewest that give trips as good as driverless buses would. Vans cost \\$40 an hour and pods \\$22 (our guesses). Vehicles aren't counted.\nRiders by stop: Seattle Transit Blog, August 2025 to March 2026. Timetable: King County Metro, December 2026.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, .06, 1, .92))
fig.savefig(HERE / "figure-status-quo.png")
