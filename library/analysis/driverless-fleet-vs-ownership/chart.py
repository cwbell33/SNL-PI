"""Draw own_or_ride.png from yearly_cost.csv and break_even.csv. Needs matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
rows = list(csv.DictReader(open(HERE / "yearly_cost.csv", encoding="utf-8")))
even = {r["riding"]: float(r["break_even_miles"]) for r in csv.DictReader(open(HERE / "break_even.csv", encoding="utf-8")) if r["instead_of"] == "average car"}
miles = [int(r["miles"]) for r in rows]
INK, BLUE = "#101418", "#1f6fb2"
fig, ax = plt.subplots(figsize=(8.4, 5.2), dpi=160)
lines = [("own_new_car", INK, "-", 1.4, "Own a new car", (12900, 11500), "left"), ("own_average_car", INK, "-", 2.4, "Own the average car", (11700, 5500), "left"),
         ("ride_fare_today", BLUE, "-", 2.4, "Robotaxi at Waymo's\npublished fare", (4350, 14000), "right"), ("ride_cost_today", BLUE, "-", 1.4, "Robotaxi at cost,\ntoday", (8700, 14700), "right"),
         ("ride_cost_2035_middle", BLUE, "--", 1.4, "Robotaxi at cost,\n2035 middle path", (13500, 16200), "right")]
for col, color, style, width, label, at, side in lines:
    ax.plot(miles, [int(r[col]) for r in rows], color=color, ls=style, lw=width)
    ax.annotate(label, at, color=color, fontsize=9, ha=side, va="center")
own = [int(r["own_average_car"]) for r in rows]
for name in ("Waymo's published fare", "Cost today", "Cost in 2035 middle path"):
    m = even[name]
    y = own[0] + (own[-1] - own[0]) * m / miles[-1]
    ax.plot(m, y, "o", ms=9, mfc="#ffd84a", mec=INK, zorder=5)
    ax.annotate(f"{round(m, -2):,.0f}", (m, y), xytext=(0, 11), textcoords="offset points", fontsize=9, weight="bold", ha="center",
                bbox={"fc": "white", "ec": "none", "pad": 1}, zorder=6)
ax.set(xlim=(0, 15000), ylim=(0, 17000), xlabel="Miles a household uses the car in a year", ylabel="Dollars a year")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}"); ax.yaxis.set_major_formatter(lambda v, _: f"\\${v:,.0f}")
ax.grid(axis="y", color="#dde1e6"); ax.set_axisbelow(True)
for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
ax.set_title("Riding beats owning only for cars driven a few thousand miles a year", loc="left", weight="bold")
fig.text(.01, .01, "Yellow dots: miles a year where riding costs the same as owning the average car. Trips of 11.5 miles, the US average by car. Parking not counted.\n"
         "Sources: AAA 2026, Bureau of Labor Statistics 2024, Waymo's Las Vegas rate read December 2026, our cost calculator and forecast.", fontsize=7.2, color="#56616d")
fig.tight_layout(rect=(0, .055, 1, 1)); fig.savefig(HERE / "own_or_ride.png")
