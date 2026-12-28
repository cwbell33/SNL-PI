"""Print every calculation used in README.md and draw estimates.png. Needs matplotlib.

    python library/analysis/driverless-taxi-cost-outlook/costs.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"


def table(path):
    with open(DATA / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


estimates = {r["estimate_id"]: r for r in table("robotaxi-cost-estimates/estimates.csv")}
compare = {r["what"]: float(r["value"]) for r in table("robotaxi-cost-estimates/comparisons.csv")}
assume = {(r["assumption"], r["who"]): r for r in table("robotaxi-cost-estimates/assumptions.csv")}


def ms(name, when):
    return float(assume[name, "Morgan Stanley"][f"value_{when}"])


def low(key):
    return float(estimates[key]["dollars_per_mile_low"])


# 1. Morgan Stanley's yearly figures for one car, turned into dollars per ride
print("1. MORGAN STANLEY, PER RIDE")
rides = {w: ms("Rides per car per day", w) * 365 for w in ("now", "later")}
fare = {w: ms("Yearly fares per car", w) / rides[w] for w in rides}
cost = {w: ms("Yearly cost per car", w) / rides[w] for w in rides}
for w in rides:
    print(f"  {assume['Rides per car per day', 'Morgan Stanley']['year_' + w]}: fare ${fare[w]:.2f}, cost ${cost[w]:.2f}, left over ${fare[w] - cost[w]:.2f}")
print(f"  change: fare {100 * (fare['later'] / fare['now'] - 1):.0f}%, cost {100 * (cost['later'] / cost['now'] - 1):.0f}%")
print(f"  only the cheaper car and insurance, still 8 rides a day: ${ms('Yearly cost per car', 'later') / rides['now']:.2f}")
print(f"  only 16 rides a day, at today's yearly cost: ${ms('Yearly cost per car', 'now') / rides['later']:.2f}")

# 2. The same trip under each cost per mile, counting the empty miles behind it
print("2. ONE AVERAGE CALIFORNIA WAYMO RIDE")
ca = table("waymo-california-monthly-miles/monthly.csv")
quarter = [r for r in ca if r["month"] in ("2026-07", "2026-08", "2026-09")]
trips, ridden, driven = (sum(int(r[c]) for r in quarter) for c in ("trips", "miles_with_passenger", "miles_total"))
trip, empty = ridden / trips, 1 - ridden / driven
print(f"  {trip:.2f} miles with a rider, {100 * empty:.0f}% of all miles empty")
for month in ca:
    share = 1 - int(month["miles_with_passenger"]) / int(month["miles_total"])
    if month["month"] in ("2025-07", "2026-04", "2026-09"):
        print(f"  empty share {month['month']}: {100 * share:.0f}%")
for name, key in [("Waymo, December 2025", "ms-waymo-now"), ("Waymo, April 2026", "ms-waymo-a"), ("Waymo in 2028", "ms-waymo-2028"),
                  ("Tesla, April 2026", "ms-tesla-a"), ("BCG 2035", "bcg-2035"), ("ARK at scale", "ark-scale")]:
    c = low(key)
    print(f"  {name}, ${c:.2f} a mile: ${c * trip:.2f} if empty miles are already counted, ${c * trip / (1 - empty):.2f} if not, "
          f"${c * trip / 0.7:.2f} if not and only 30% are empty")

print(f"  a fee of 15 cents on every mile driven, empty ones too, would add ${0.15 * driven / trips:.2f}")

# 3. A 5-mile, 15-minute ride
print("3. A 5-MILE, 15-MINUTE RIDE")
waymo = compare["Waymo published rate: starting charge"] + 5 * compare["Waymo published rate: per mile"] + 15 * compare["Waymo published rate: per minute"]
floor = "Least a rideshare driver can be paid on a Seattle trip: per "
driver = 5 * compare[floor + "mile"] + 15 * compare[floor + "minute"]
tesla = [float(r["value"]) for r in table("robotaxi-companies-and-city-rollouts/figures.csv") if r["company"] == "Tesla" and r["place"] == "Austin" and r["topic"] == "fare"]
print(f"  Waymo, Las Vegas rate: ${waymo:.2f}. Tesla, reported Austin rate: ${tesla[0] + 5 * tesla[1]:.2f}. Seattle driver's minimum pay, 2027: ${driver:.2f}")
own = compare["Owning and driving a new car, per year"] / 15000
print(f"  owning a new car: ${own:.2f} a mile, ${5 * own:.2f} for 5 miles")

# 4. Rides per day needed to cover a year's cost, at the Bay Area average fare
print("4. BREAK-EVEN")
bay = [float(r["value"]) for r in table("robotaxi-companies-and-city-rollouts/figures.csv") if r["company"] == "Waymo" and r["item"] == "Average quoted fare"][-1]
print(f"  ${ms('Yearly cost per car', 'now'):,.0f} a year / ${bay} a ride = {ms('Yearly cost per car', 'now') / bay / 365:.1f} rides a day; "
      f"at Morgan Stanley's own fare, {ms('Yearly cost per car', 'now') / fare['now'] / 365:.1f}")

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

GROUPS = [
    ("Now", [("mck-now", "McKinsey, for 2024"), ("bcg-now", "BCG, first years in a city"), ("gs24-now", "Goldman Sachs, 2024"),
             ("ms-waymo-now", "Morgan Stanley: Waymo, late 2025"), ("ms-waymo-a", "Morgan Stanley: Waymo, 2026"), ("ms-tesla-a", "Morgan Stanley: Tesla, 2026")]),
    ("Forecast for 2028 to 2030", [("gs24-2030", "Goldman Sachs in 2024: 2030"), ("ms-waymo-2028", "Morgan Stanley: Waymo, 2028"), ("ark-scale", "ARK Invest: at scale, a price")]),
    ("Forecast for 2035 to 2040", [("mck-2035", "McKinsey: 2035"), ("bcg-2035", "BCG: 2035"), ("gs26-2035", "Goldman Sachs in 2026: 2035"), ("gs24-2040", "Goldman Sachs in 2024: 2040")]),
    ("Academic studies, no fixed year", [("nunes19", "MIT, San Francisco: a fare"), ("nunes21", "Nunes and others: a fare"),
                                         ("becker-sf", "ETH Zurich, San Francisco: per person"), ("lbnl", "Berkeley Lab, Manhattan")]),
]
INK, MUTED, BLUE = "#1f2328", "#59636e", "#2a78d6"
fig, ax = plt.subplots(figsize=(9, 8), dpi=200)
y, ticks = 0, []
for title, rows in GROUPS:
    ax.text(0.195, y, title, fontsize=10, fontweight="bold", color=INK, ha="right", va="center")
    y += 1
    for key, label in rows:
        a, b = low(key), float(estimates[key]["dollars_per_mile_high"])
        ax.plot([a, b], [y, y], color=BLUE, lw=2.5, solid_capstyle="round", zorder=3)
        ax.plot([a, b], [y, y], "o", color=BLUE, ms=8, zorder=4)
        ax.text(b * 1.09, y, ("under " if estimates[key]["limit"] == "less than" else "") + (f"\\${a:.2f}" if a == b else f"\\${a:.2f} to \\${b:.2f}"), fontsize=9, color=INK, va="center", zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
        ticks.append((y, label))
        y += 1
    y += 0.5
for value, label in [(own, f"Owning a new car\n${own:.2f}"), (compare["Human-driven app ride, price per mile"], "Human-driven app ride\n$2.80, a price")]:
    ax.axvline(value, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(value, -1.0, label, fontsize=8.5, color=MUTED, ha="center", va="bottom")
ax.set_xscale("log")
ax.set_xlim(0.2, 42)
ax.set_ylim(y - 0.3, -0.8)
ax.set_xticks([0.25, 0.5, 1, 2, 4, 8, 16], ["$0.25", "$0.50", "$1", "$2", "$4", "$8", "$16"])
ax.minorticks_off()
ax.set_yticks([t for t, _ in ticks], [t for _, t in ticks], fontsize=9, color=INK)
ax.tick_params(length=0, labelcolor=INK)
ax.grid(axis="x", color="#e4e7eb", lw=0.8)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#c9ced4")
ax.set_xlabel("Dollars per mile (each step on the scale doubles). Not adjusted for inflation.", fontsize=9, color=MUTED)
fig.suptitle("Published estimates of a driverless taxi's cost or price per mile", x=0.02, y=0.985, ha="left", fontsize=13, fontweight="bold", color=INK)
fig.text(0.02, 0.012, "The estimates count different things, so compare the spread rather than single dots. Sources: estimates.csv and comparisons.csv in\n"
         "library/datasets/robotaxi-cost-estimates, read December 28, 2026.", fontsize=8, color=MUTED)
fig.subplots_adjust(left=0.36, right=0.97, top=0.885, bottom=0.115)
fig.savefig(HERE / "estimates.png")
