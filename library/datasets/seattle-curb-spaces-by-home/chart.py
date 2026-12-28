"""Draw curb_and_cars.svg: legal curb spaces against cars owned, per home. Needs matplotlib; run measure.py first.

    python library/datasets/seattle-curb-spaces-by-home/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
curb = {r["home"]: r for r in read(HERE / "by_home.csv")}
cars = {r["home"]: float(r["cars_per_home"]) for r in read(HERE.parent / "seattle-homes-and-cars" / "cars_per_home.csv")}
ROWS = [("House", "House", "House"), ("Townhouse", "Townhouse", "Townhouse"), ("Duplex, triplex\nor fourplex", "Duplex, triplex or fourplex", "Building with 2 to 4 homes"), ("Building with 5\nor more homes", "Building with 5 or more homes", "Building with 5 or more homes")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "svg.hashsalt": "curb"})
fig, ax = plt.subplots(figsize=(8, 4.9))
for i, (label, a, b) in enumerate(ROWS):
    low, high = float(curb[a]["spaces_per_home"]), float(curb[a]["spaces_per_home_if_people_park_closer"])
    ax.barh(i - 0.19, low, 0.34, color="#257de0", label="Legal curb spaces in front\n(line: if people park closer)" if not i else None)
    ax.plot([low, high], [i - 0.19] * 2, color="#191919", lw=1.4)
    ax.text(high + 0.04, i - 0.19, f"{low:.1f} to {high:.1f}" if f"{low:.1f}" != f"{high:.1f}" else f"{low:.1f}", va="center", color="#191919")
    ax.barh(i + 0.19, cars[b], 0.34, color="#f47230", label="Cars owned" if not i else None)
    ax.text(cars[b] + 0.04, i + 0.19, f"{cars[b]:.1f}", va="center", color="#191919")
ax.set_yticks(range(4), [r[0] for r in ROWS])
ax.invert_yaxis()
ax.set_xlim(0, 2.8)
ax.set_xlabel("Per home")
ax.tick_params(length=0, colors="#191919")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.xaxis.grid(True, color="#e6e6e6")
ax.set_axisbelow(True)
ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.07), frameon=False, fontsize=10)
fig.text(0.012, 0.955, "Seattle houses have about one curb space per car. Denser homes don't.", fontsize=13, weight="bold", color="#191919")
fig.text(0.012, 0.012, "Curb: our count from City of Seattle maps, December 2026, by the city's parking study rules.\nCars: Census Bureau household sample, 2020-2024.", fontsize=8.5, color="#666666")
fig.subplots_adjust(left=0.19, right=0.98, top=0.91, bottom=0.21)
fig.savefig(HERE / "curb_and_cars.svg", metadata={"Date": None})
fig.savefig(HERE / "raw" / "chart.png", dpi=110)
