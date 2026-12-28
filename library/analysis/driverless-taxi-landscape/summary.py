"""Print every count and calculation used in README.md. Needs only Python.

    python library/analysis/driverless-taxi-landscape/summary.py
"""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parents[2] / "datasets"
TAXI = DATA / "robotaxi-companies-and-city-rollouts"


def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def figure(company, item):
    """The one number with this company and item."""
    hits = [float(r["value"]) for r in table(TAXI / "figures.csv") if r["company"] == company and r["item"] == item]
    assert len(hits) == 1, (company, item, hits)
    return hits[0]


cities = table(TAXI / "cities.csv")
driverless = [r for r in cities if r["driver"].startswith("none") and r["who_can_ride"] != "waitlist, free"]
print("Cities with public driverless rides, by company:", dict(Counter(r["company"] for r in driverless)))
print("Metro areas with any:", len({r["city"] for r in driverless}))
print("Vehicle and company pairs, by stage:", dict(Counter(r["us_stage"] for r in table(TAXI / "vehicles.csv"))))

fleet = figure("Waymo", "Vehicles in fleet")
print(f"Waymo rides per vehicle per day: {figure('Waymo', 'Rides in one week') / fleet / 7:.0f}")
print(f"Waymo miles per vehicle per day: {figure('Waymo', 'Miles driven each week') / fleet / 7:.0f}")
print("Waymo vehicles per remote helper on duty:",
      round(figure("Waymo", "Fleet size when the remote-helper count was given") / figure("Waymo", "Remote helpers on duty at any time")))

for label, a, b in [("Bay Area, winter", 19.69, 17.47), ("Bay Area, spring", 23.24, 18.32), ("Phoenix trip", 13.45, 8.80),
                    ("Las Vegas trip, Zoox", 21.07, 18.74), ("Dallas trip, Waymo", 8.18, 13.95), ("Dallas trip, Tesla", 7.84, 13.95)]:
    values = {float(r["value"]) for r in table(TAXI / "figures.csv")}
    assert a in values and b in values, label
    print(f"{label}: {100 * (a / b - 1):+.0f}% against UberX")

ca = [r for r in table(DATA / "waymo-california-monthly-miles" / "monthly.csv") if r["month"] in ("2026-07", "2026-08", "2026-09")]
trips = sum(int(r["trips"]) for r in ca)
rider_miles, miles = sum(int(r["miles_with_passenger"]) for r in ca), sum(int(r["miles_total"]) for r in ca)
print(f"California, July to September 2026: {rider_miles / trips:.1f} miles a trip, {100 * (1 - rider_miles / miles):.0f}% of miles empty")
