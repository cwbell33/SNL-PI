"""Draw figure-delay.png from results.csv: change in morning delay, by case.

Needs Python 3.9+ and matplotlib. Run from the repository folder, after scenarios.py report:

    python library/analysis/autonomous-vehicle-congestion/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
NO_FEE, FEE = "#D55E00", "#0072B2"  # colorblind-safe
GROUPS = [
    ("Robotaxis", [("taxi5", "5% of cars", 0), ("taxi30", "30% of cars", 0), ("taxi30_low_empty", "30%, with 20% of miles empty, not 45%", 0),
                   ("taxi30_av_fee", "30%, robotaxis pay for delay", 1), ("taxi30_highway_fee", "30%, every car pays on highways", 1)]),
    ("Every car is driverless", [("owned", "Roads carry what they do today", 0), ("owned_cap30", "Roads carry 30% more", 0), ("owned_cap50", "Roads carry 50% more", 0),
                                 ("owned_fee", "Every car pays for delay", 1), ("owned_cap30_fee", "Roads carry 30% more, and every car pays", 1)]),
]

with open(HERE / "results.csv", newline="", encoding="utf-8") as f:
    delay = {r["case"]: float(r["delay_pct"]) for r in csv.DictReader(f)}

fig, ax = plt.subplots(figsize=(9, 5.4))
y, ticks, labels = 0, [], []
for title, cases in GROUPS:
    ax.text(0, y - 0.15, title, transform=ax.get_yaxis_transform(), ha="right", va="center", fontweight="bold", fontsize=10.5)
    for case, label, fee in cases:
        y += 1
        x = delay[case]
        ax.barh(y, x, 0.66, color=FEE if fee else NO_FEE)
        ax.annotate(f"{x:+.0f}%", (x, y), xytext=(4 if x >= 0 else -4, 0), textcoords="offset points", va="center", ha="left" if x >= 0 else "right", fontsize=9.5)
        ticks.append(y)
        labels.append(label)
    y += 1.4
ax.set_yticks(ticks, labels)
ax.invert_yaxis()
ax.axvline(0, color="#444444", lw=1)
shown = [delay[c] for _, cases in GROUPS for c, _, _ in cases]
lo, hi = min(shown), max(shown)
ax.set_xlim(min(lo, 0) * 1.25 - 4, hi * 1.35)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0")
ax.grid(axis="x", color="#E3E3E3", lw=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_xlabel("Change in hours lost to traffic, weekday mornings, against today")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=NO_FEE), plt.Rectangle((0, 0), 1, 1, color=FEE)], labels=["No fee", "With a fee for the delay caused"], loc="lower right", frameon=False)
fig.suptitle("In our model, driverless cars add delay unless driving is priced", x=0.01, ha="left", fontsize=12.5, fontweight="bold")
fig.text(0.01, 0.005, "What-if cases, not forecasts: how many cars are driverless is assumed. King, Pierce and Snohomish counties, 5 to 10 a.m.", fontsize=8.5, color="#555555")
fig.tight_layout(rect=(0, 0.025, 1, 0.97))
fig.savefig(HERE / "figure-delay.png", dpi=170)
