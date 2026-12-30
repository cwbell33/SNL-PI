"""Operating cost per seat-mile and per mile a rider travels, for every way of getting around we have studied. Writes cost_per_seat.csv. Under a second.

    python library/analysis/cost-per-seat-by-mode/seats.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
rows = lambda p: list(csv.DictReader(open(DATA / p, encoding="utf-8")))
transit = {(r["ntd_id"], r["mode"], r["run_by"]): r for r in rows("ntd-bus-costs-drivers-and-contractors/seats_2025.csv")}
drivers = {(r["ntd_id"], r["mode"], r["run_by"]): float(r["driver_pay"]) + float(r["driver_benefits_est"]) for r in rows("ntd-bus-costs-drivers-and-contractors/bus_costs_2025.csv")}
facts = {r["key"]: r["value"] for r in rows("car-ownership-facts/facts.csv")}

PEOPLE = 1.3  # people per car or taxi ride: trips inside Seattle, regional travel survey
WATCH = 5  # buses or trains per remote worker, who is paid as a driver is. What-if
CAR_MILES, CAR_SEATS = 11300, 5  # miles a year for the average car; seats are our assumption
CAR_FIXED, CAR_MILE = 4210, .276  # the average car at Seattle prices, from the household analysis
VAN_SEATS = 12  # what-if
out = []


def add(name, kind, cost, seat_miles, rider_miles, standing=0, note=""):
    out.append({"service": name, "kind": kind, "seats": round(seat_miles[1], 1), "cost_per_vehicle_mile": round(cost / seat_miles[0], 2), "cents_per_seat_mile": round(100 * cost / (seat_miles[0] * seat_miles[1]), 1),
                "cents_per_place_mile": round(100 * cost / (seat_miles[0] * (seat_miles[1] + standing)), 1), "riders_as_share_of_seats_pct": round(100 * rider_miles / (seat_miles[0] * seat_miles[1])) if rider_miles else "",
                "cost_per_rider_mile": round(cost / rider_miles, 2) if rider_miles else "", "note": note})


LOCAL = [("Link light rail", "00040", "LR", "agency"), ("Sounder train", "00040", "CR", "contractor"), ("ST Express bus", "00040", "CB", "agency"), ("Community Transit bus", "00029", "MB", "agency"), ("Metro bus", "00001", "MB", "agency"),
         ("Pierce Transit bus", "00003", "MB", "agency"), ("Everett Transit bus", "00005", "MB", "agency"), ("Metro trolleybus", "00001", "TB", "agency"), ("Metro dial-a-ride bus", "00001", "MB", "contractor"), ("Metro vanpool", "00001", "VP", "agency"),
         ("Seattle streetcar", "00001", "SR", "agency"), ("Tacoma streetcar (T Line)", "00040", "SR", "agency"), ("Metro Access and other on-demand vans", "00001", "DR", "contractor")]
for name, *key in LOCAL:
    r = transit[tuple(key)]
    cost, miles, seats, ridden, stand = (float(r[k]) for k in ("operating_cost", "revenue_miles", "seats_per_vehicle", "passenger_miles", "standing_room_per_vehicle"))
    add(name, "today", cost, (miles, seats), ridden, stand)
    if name in ("Metro bus", "ST Express bus", "Link light rail"):
        add(name + ", driverless", "what-if", cost - drivers[tuple(key)] * (1 - 1 / WATCH), (miles, seats), ridden, stand, f"One remote worker per {WATCH}. Same riders. Driving equipment and software left out")

# robotaxis, from the cost calculator's starting points (app/model.js), without the car itself
def robotaxi(rides_a_day, insurance, cars_per_worker, other):
    rides = rides_a_day * 365
    ridden = rides * 4.3
    driven = ridden / (1 - .48)
    return insurance + 211662 / cars_per_worker + .15 * driven + rides / 40 * 19 + other, ridden, driven


no_car, ridden, driven = robotaxi(19, 14900, 43, 9700)
add("Robotaxi, 4 seats (Waymo today, our estimate)", "estimate", no_car, (ridden, 4), ridden * PEOPLE, note="Without buying the car. Empty miles are paid for but offer no seats")
for name, given in (("Morgan Stanley, 2025", (8, 14900, 26, 15150)), ("Morgan Stanley, 2035", (16, 4700, 38, 21600))):
    c, m, _ = robotaxi(*given)
    add(f"Robotaxi, 4 seats ({name})", "estimate", c, (m, 4), m * PEOPLE, note="Matched to its yearly cost per car, without buying the car")
add("Robotaxi, 4 seats, all seats full", "what-if", no_car, (ridden, 4), ridden * 4)
add("Robotaxi, 2 seats, same cost per mile", "what-if", no_car, (ridden, 2), ridden * PEOPLE, note="A Cybercab may cost less to run. No published figure")
for times, label in ((1, "at the robotaxi's cost per mile"), (2, "at twice the robotaxi's cost per mile")):
    add(f"Driverless express van, 12 seats, 8 riders, {label}", "what-if", no_car * times / driven * 2, (1, VAN_SEATS), 8, note="Full one way, empty back")
add("Uber or Lyft, least the driver must be paid", "price", 16.55, (4.3, 4), 4.3 * PEOPLE, note="4.3-mile, 13-minute trip in Seattle, 2027 rates. The driver pays for the car. The app's share is extra")
purchase = float(facts["bls_purchase"]) / float(facts["bls_vehicles"])
add("Average car, without buying it", "estimate", CAR_FIXED + CAR_MILE * CAR_MILES - purchase, (CAR_MILES, CAR_SEATS), CAR_MILES * PEOPLE, note="Gas, repairs, insurance, tabs, loan interest. No parking. The driver's time is free")
with open(HERE / "cost_per_seat.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for r in out:
    print(f"{r['service'][:62]:62} {r['seats']:6} seats  ${r['cost_per_vehicle_mile']:6}/mi  {r['cents_per_seat_mile']:6}c/seat-mi {r['cents_per_place_mile']:6}c/place  {r['riders_as_share_of_seats_pct']!s:>4}%  ${r['cost_per_rider_mile']}/rider-mi")
print(f"robotaxi with the car: {100*(no_car+25000)/ridden/4:.0f} cents a seat-mile; per driven mile without car {no_car/driven:.2f}; average car with purchase {100*(CAR_FIXED+CAR_MILE*CAR_MILES)/CAR_MILES/5:.1f}")
