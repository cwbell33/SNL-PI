"""Draw figure-points.png from results.csv: how much delay is left when robotaxis pay at points, on main roads or on every road.

Needs Python 3.9+ and matplotlib. Run from the repository folder, after scenarios.py report:

    python library/analysis/autonomous-vehicle-congestion/chart_points.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
HIGHWAY, STREET = "#0072B2", "#E69F00"  # colorblind-safe
CASES = [("taxi30", "No charge"), ("taxi30_100_points", "100 points"), ("taxi30_300_points", "300 points"),
         ("taxi30_main_roads", "Every mile of highways\nand main streets"), ("taxi30_av_fee", "Every mile of every road")]

with open(HERE / "results.csv", newline="", encoding="utf-8") as f:
    rows = {r["case"]: r for r in csv.DictReader(f)}

fig, ax = plt.subplots(figsize=(8.6, 4.6))
for y, (case, label) in enumerate(CASES):
    for shift, key, color in ((-0.19, "highway_delay_pct", HIGHWAY), (0.19, "street_delay_pct", STREET)):
        x = float(rows[case][key])
        ax.barh(y + shift, x, 0.36, color=color)
        ax.annotate(f"{x:+.0f}%" if round(x) else "0", (x, y + shift), xytext=(4 if x >= 0 else -4, 0), textcoords="offset points", va="center", ha="left" if x >= 0 else "right", fontsize=9.5)
ax.set_yticks(range(len(CASES)), [label for _, label in CASES])
ax.invert_yaxis()
ax.axvline(0, color="#444444", lw=1)
ax.set_xlim(-20, 85)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0")
ax.grid(axis="x", color="#E3E3E3", lw=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_xlabel("Change in hours lost to traffic, weekday mornings, against today")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=HIGHWAY), plt.Rectangle((0, 0), 1, 1, color=STREET)], labels=["Highways", "Streets"], loc="lower right", frameon=False)
fig.suptitle("Charging at points sends robotaxis around them, onto streets", x=0.01, ha="left", fontsize=12.5, fontweight="bold")
fig.text(0.01, 0.005, "What-if case: robotaxis are 30% of cars, and only they pay. King, Pierce and Snohomish counties, 5 to 10 a.m.", fontsize=8.5, color="#555555")
fig.tight_layout(rect=(0, 0.025, 1, 0.97))
fig.savefig(HERE / "figure-points.png", dpi=170)
