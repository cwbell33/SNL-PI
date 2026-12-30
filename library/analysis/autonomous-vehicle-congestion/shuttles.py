"""How big a subsidy for shared commuter rides could the delay they save justify, and what do shared rides cost here?

    python library/analysis/autonomous-vehicle-congestion/shuttles.py

A car left at home saves other drivers the delay it would have caused. A van adds some back. So the most a van trip can earn is
    (riders x share who would have driven alone - van's own size in cars) x delay one car causes.
Reads committed files only (delay_per_car.csv comes from scenarios.py report), and writes shuttles.csv.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
LIB = HERE.parents[1]
with open(HERE / "delay_per_car.csv", newline="", encoding="utf-8") as f:
    TODAY = next(r for r in csv.DictReader(f) if r["case"] == "zero")
DELAY = {"average morning car commute, up to $1 a mile": float(TODAY["dollars_per_car_capped_at_1_a_mile"]),
         "average morning car commute, no cap": float(TODAY["dollars_per_car"]),
         "Federal Way to Seattle at the height of the rush, 22 miles at $1": 22.0}
SHARE = {"King County vanpool riders who said they would drive alone": 0.49, "one rider in five": 0.20}
RIDERS = (4, 8, 12)
VAN = 1.0  # a van takes the road space of one car


def main():
    rows = []
    for where, d in DELAY.items():
        for who, s in SHARE.items():
            for n in RIDERS:
                rows.append({"delay_one_car_causes": where, "dollars": round(d, 2), "share_who_would_have_driven_alone": s, "based_on": who, "riders": n,
                             "most_subsidy_per_rider": round(max(0, (n * s - VAN) * d / n), 2)})
    with open(HERE / "shuttles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["delay_one_car_causes"], r["share_who_would_have_driven_alone"], r["riders"], r["most_subsidy_per_rider"])
    with open(LIB / "datasets" / "ntd-king-county-metro-cost-per-hour" / "cost_per_hour.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["year"] == "2025" and r["unlinked_passenger_trips"]:
                hour, riders = float(r["cost_per_hour"]), float(r["passengers_per_hour"])
                print(f"{r['mode_name']} ({r['type_of_service']}), 2025: ${hour:,.0f} an hour, {riders:.1f} riders an hour, ${float(r['total_operating_expenses']) / float(r['unlinked_passenger_trips']):.2f} a ride")


if __name__ == "__main__":
    main()
