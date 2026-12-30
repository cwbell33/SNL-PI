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
INK, BLUE, ORANGE, GREEN = "#101418", "#1f6fb2", "#c2410c", "#0f8a5f"
fig, ax = plt.subplots(figsize=(8.4, 5.2), dpi=160)
lines = [("own_new_car", INK, "-", 1.4, "Own a new car", (12900, 11300), "left"), ("own_cybercab", INK, "--", 1.4, "Own a Tesla\nCybercab", (150, 11400), "left"), ("own_average_car", INK, "-", 2.4, "Own the average car", (14900, 7950), "right"),
         ("ride_uber_lyft", ORANGE, "-", 2.4, "Uber or Lyft\nin Seattle", (2650, 14300), "right"),
         ("ride_fare_today", BLUE, "-", 2.4, "Robotaxi at Waymo's\npublished fare", (5250, 14300), "left"), ("ride_cost_today", BLUE, "-", 1.4, "Robotaxi at cost,\ntoday", (9350, 15700), "right"),
         ("ride_cost_2035_middle", BLUE, "--", 1.4, "Robotaxi at cost,\n2035 middle path", (13500, 16200), "right"),
         ("ride_transit_fare", GREEN, "-", 2.4, "Bus or train, \\$3 a ride", (14900, 3950), "right")]
for col, color, style, width, label, at, side in lines:
    ax.plot(miles, [int(r[col]) for r in rows], color=color, ls=style, lw=width)
    ax.annotate(label, at, color=color, fontsize=9, ha=side, va="center")
fare, year_pass = int(rows[-1]["ride_transit_fare"]) / miles[-1], int(rows[-1]["ride_transit_pass"])
ax.plot([year_pass / fare, miles[-1]], [year_pass] * 2, color=GREEN, ls="--", lw=1.4)
ax.annotate(f"Bus or train with a \\${year_pass / 12:.0f} monthly pass", (14900, year_pass - 550), color=GREEN, fontsize=9, ha="right", va="center")
own = [int(r["own_average_car"]) for r in rows]
for name in ("Uber or Lyft in Seattle", "Waymo's published fare", "Cost today", "Cost in 2035 middle path"):
    m = even[name]
    y = own[0] + (own[-1] - own[0]) * m / miles[-1]
    ax.plot(m, y, "o", ms=9, mfc="#ffd84a", mec=INK, zorder=5)
    ax.annotate(f"{round(m, -2):,.0f}", (m, y), xytext=(-4, -16) if name.startswith("Uber") else (2, 11), textcoords="offset points", fontsize=9, weight="bold", ha="center",
                bbox={"fc": "white", "ec": "none", "pad": 1}, zorder=6)
ax.set(xlim=(0, 15000), ylim=(0, 17000), xlabel="Miles a year", ylabel="Dollars a year")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}"); ax.yaxis.set_major_formatter(lambda v, _: f"\\${v:,.0f}")
ax.grid(axis="y", color="#dde1e6"); ax.set_axisbelow(True)
for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
ax.set_title("For one person, transit costs least. Paid rides beat owning only at low mileage", loc="left", weight="bold")
fig.text(.01, .01, "Yellow dots: miles a year where riding costs the same as owning the average car. Car and taxi trips of 11.5 miles, the US average by car;\n"
         "transit trips of 7.3 miles, the local average. One transit rider. Parking and tips not counted. Cybercab: middle estimate.\n"
         "Sources: AAA 2026, Tesla's December 2026 price, Bureau of Labor Statistics 2024, Waymo's Las Vegas rate, December 2026; Washington 2027 driver pay and\n"
         "Uber's 2024 share of fares (Drivers Union); our cost calculator and forecast; adult transit fares from September 2025; PSRC travel survey 2023 and 2025.", fontsize=7.2, color="#56616d")
fig.tight_layout(rect=(0, .095, 1, 1)); fig.savefig(HERE / "own_or_ride.png")
