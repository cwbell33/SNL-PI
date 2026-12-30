"""Draws figure-cost-per-seat.png from cost_per_seat.csv. Needs matplotlib.

    python library/analysis/cost-per-seat-by-mode/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
data = {r["service"]: r for r in csv.DictReader(open(HERE / "cost_per_seat.csv", encoding="utf-8"))}
SHOW = [("Average car, without buying it", "Average car"), ("Metro vanpool", "Metro vanpool"), ("Driverless express van, 12 seats, 8 riders, at twice the robotaxi's cost per mile", "Driverless express van"),
        ("ST Express bus, driverless", "ST Express, driverless"), ("Robotaxi, 4 seats (Waymo today, our estimate)", "Robotaxi, 4 seats"), ("ST Express bus", "ST Express bus"), ("Sounder train", "Sounder train"),
        ("Link light rail, driverless", "Link, driverless"), ("Metro bus, driverless", "Metro bus, driverless"), ("Link light rail", "Link light rail"), ("Metro bus", "Metro bus"), ("Uber or Lyft, least the driver must be paid", "Uber or Lyft, driver pay")]
fig, axes = plt.subplots(1, 2, figsize=(9.4, 5.4), dpi=200, sharey=True)
for ax, field, title, scale in ((axes[0], "cents_per_seat_mile", "Per seat, per mile", 100), (axes[1], "cost_per_rider_mile", "Per rider, per mile", 1)):
    for i, (key, _) in enumerate(SHOW):
        v = float(data[key][field]) / scale
        guess = data[key]["kind"] in ("what-if", "estimate")
        ax.barh(i, v, height=.62, color="#a9c9e6" if guess else "#1f6fb2")
        ax.text(v + (1.03 if scale == 100 else 3.4) * .015, i, f"{v*100+.01:.0f}¢" if scale == 100 else f"${v:.2f}", va="center", fontsize=9)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_xlim(0, 1.12 if scale == 100 else 3.7)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(left=False, labelsize=9)
for ax in axes:
    ax.xaxis.set_major_formatter(lambda x, _: f"${x:.2f}")
axes[0].set_yticks(range(len(SHOW)), [n for _, n in SHOW], fontsize=9.5)
axes[0].invert_yaxis()
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#1f6fb2"), plt.Rectangle((0, 0), 1, 1, color="#a9c9e6")], labels=["Reported cost or legal rate", "Our estimate or what-if"], loc="upper right", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(.99, .945))
fig.suptitle("Seats are cheapest to run where a rider does the driving", x=.01, y=.985, ha="left", fontsize=13, fontweight="bold")
fig.text(.01, .012, "Operating cost only, 2025 transit figures (National Transit Database). Leaves out buying vehicles, tracks and garages, except that Uber and Lyft drivers' pay\nmust cover their cars. Car and taxi rides carry 1.3 people. The van carries 8 of 12 and returns empty. Other robotaxi estimates reach 86¢ a seat.\nEach panel has its own scale.", fontsize=7.5, color="#56616d")
fig.tight_layout(rect=(0, .075, 1, .93))
fig.savefig(HERE / "figure-cost-per-seat.png")
