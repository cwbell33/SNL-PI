"""What driverless buses and contracted routes could each change about Puget Sound bus costs, and whether private express buses could pay their way. About a second.

    python library/analysis/transit-automation-and-route-bidding/options.py
"""
import csv
import statistics as st
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
NAMES = {"00001": "King County Metro", "00003": "Pierce Transit", "00005": "Everett Transit", "00029": "Community Transit", "00040": "Sound Transit"}
MODES = {"MB": "bus", "CB": "express bus", "TB": "trolleybus", "LR": "light rail", "SR": "streetcar"}
WATCH = [1, 3, 5, 10]  # buses watched by one remote worker, who is paid the same as a driver. Our what-if values
KEY = 5  # the case quoted in the write-up
ROUND_TRIP = 1.5  # hours of bus time for one rush-hour express run, with the empty trip back. Our guess
MILES = 28  # the same run in miles: 14 out, the average ST Express ride, and 14 back empty


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


costs = rows(DATA / "ntd-bus-costs-drivers-and-contractors/bus_costs_2025.csv")
for r in costs:
    for k in r:
        if k not in ("ntd_id", "agency", "mode", "run_by"):
            r[k] = float(r[k])
    r["driver"] = r["driver_pay"] + r["driver_benefits_est"]
find = lambda i, m, by="agency": next(r for r in costs if (r["ntd_id"], r["mode"], r["run_by"]) == (i, m, by))

# 1. the driver's share of what service costs, by agency
save("driver_share.csv", [{
    "agency": NAMES[r["ntd_id"]], "service": MODES[r["mode"]], "cost_per_vehicle_hour": round(r["operating_cost"] / r["vehicle_hours"]), "cost_per_revenue_hour": round(r["operating_cost"] / r["revenue_hours"]),
    "driver_per_vehicle_hour": round(r["driver"] / r["vehicle_hours"]), "driver_per_revenue_hour": round(r["driver"] / r["revenue_hours"]), "driver_share_pct": round(100 * r["driver"] / r["operating_cost"], 1),
    "driver_million_a_year": round(r["driver"] / 1e6, 1), "driver_per_vehicle_owned": round(r["driver"] / r["vehicles_owned"], -3),
} for r in costs if r["ntd_id"] in NAMES and r["run_by"] == "agency"])

# 2. agencies that run some buses themselves and hire a contractor for others, at least 20,000 vehicle hours each
pairs = []
for a in costs:
    for b in costs:
        if a["run_by"] == "agency" and b["run_by"] == "contractor" and (a["ntd_id"], a["mode"]) == (b["ntd_id"], b["mode"]) and min(a["vehicle_hours"], b["vehicle_hours"]) >= 20000 and b["operating_cost"] > 0:
            x, y = a["operating_cost"] / a["vehicle_hours"], b["operating_cost"] / b["vehicle_hours"]
            pairs.append({"agency": a["agency"], "mode": a["mode"], "agency_cost_per_vehicle_hour": round(x), "contractor_cost_per_vehicle_hour": round(y), "difference_pct": round(100 * (y / x - 1)), "agency_vehicle_hours": round(a["vehicle_hours"]), "contractor_vehicle_hours": round(b["vehicle_hours"])})
pairs.sort(key=lambda p: p["difference_pct"])
save("same_agency.csv", pairs)
diff = [p["difference_pct"] for p in pairs]
quart = st.quantiles(diff, n=4)
print(f"contractor against agency: {len(diff)} pairs, median {st.median(diff):.0f}%, middle half {quart[0]:.0f}% to {quart[2]:.0f}%, contractor cheaper in {sum(d < 0 for d in diff)}")

# 3. the same Metro bus budget with some of its buses driverless
mb, tb = find("00001", "MB"), find("00001", "TB")
total, hours, driver = (mb[k] + tb[k] for k in ("operating_cost", "revenue_hours", "driver"))
out = []
for watch in WATCH:
    for share in (.1, .5, 1):
        saved = share * driver * (1 - 1 / watch)
        out.append({"buses_per_remote_worker": watch, "share_of_hours_driverless": share, "saved_million": round(saved / 1e6, 1), "cost_per_revenue_hour": round((total - saved) / hours), "more_service_same_budget_pct": round(100 * saved / (total - saved), 1), "more_revenue_hours": round(saved / ((total - saved) / hours), -3)})
save("same_budget.csv", out)
fleet = mb["vehicles_owned"] + tb["vehicles_owned"]
print(f"Metro buses: ${total/1e6:.0f}M, drivers ${driver/1e6:.0f}M ({100*driver/total:.0f}%), per bus owned a year ${driver/fleet:,.0f}, less remote staff at 1 to {KEY} ${driver*(1-1/KEY)/fleet:,.0f}")

# 4. Metro routes: fares against cost, fall 2024 weekday rides and hours at 2025 costs
full, drv = mb["operating_cost"] / mb["vehicle_hours"], mb["driver"] / mb["vehicle_hours"]
street = (mb["vehicle_operations_cost"] + mb["vehicle_maintenance_cost"]) / mb["vehicle_hours"]  # without buildings and administration
without = drv * (1 - 1 / KEY)
fare = next(float(r["fare_revenues_per_unlinked"]) for r in rows(DATA / "ntd-puget-sound-transit-fares-and-costs/fares_and_costs.csv") if (r["ntd_id"], r["year"], r["mode"], r["type_of_service"]) == ("00001", "2025", "MB", "DO"))
routes = [{"route": r["route"], "rides_per_hour": float(r["rides_fall_2024"].replace(",", "")) / float(r["platform_hours_fall_2024"].replace(",", ""))} for r in rows(DATA / "king-county-metro-route-ridership/metro_route_ridership.csv") if r["rides_fall_2024"] and float(r["platform_hours_fall_2024"] or 0) > 0]
cases = [("agency, all costs", full), ("agency, driverless, all costs", full - without), ("agency, on-street costs only", street), ("agency, driverless, on-street costs only", street - without)]
prof = [{"cost_basis": name, "cost_per_vehicle_hour": round(c), "average_revenue_per_ride": f, "routes": len(routes), "routes_covering_cost": sum(r["rides_per_hour"] * f >= c for r in routes), "rides_per_hour_needed": round(c / f)} for name, c in cases for f in (round(fare, 2), 3.0)]
save("route_break_even.csv", prof)
for r in routes:
    r["rides_per_hour"] = round(r["rides_per_hour"], 1)
    r["revenue_per_hour_at_average_fare"] = round(r["rides_per_hour"] * fare, 1)
routes.sort(key=lambda r: -r["rides_per_hour"])
save("routes.csv", routes)

# 5. express service: what each rider would have to pay
ex = find("00040", "CB")
c, d = ex["operating_cost"] / ex["vehicle_hours"], ex["driver"] / ex["vehicle_hours"]
low = c - d * (1 - 1 / KEY)
ride = ex["rides"] / ex["vehicle_hours"]
print(f"ST Express: {ride:.1f} rides a vehicle hour, {ex['passenger_miles']/ex['rides']:.1f} miles a ride, cost ${c:.0f} an hour, driver ${d:.0f}")
express = [{"service": "ST Express as it runs now", "riders_per_run": "", "with_driver": round(c / ride, 2), "driverless": round(low / ride, 2)}]
for n in (20, 40, 55):
    express.append({"service": "Rush-hour bus, one full direction, empty back", "riders_per_run": n, "with_driver": round(c * ROUND_TRIP / n, 2), "driverless": round(low * ROUND_TRIP / n, 2)})
for label, mile in (("Driverless van at Waymo's estimated cost per mile, $1.16", 1.16), ("Driverless van at twice that", 2.32)):
    for n in (4, 8, 12):
        express.append({"service": label, "riders_per_run": n, "with_driver": "", "driverless": round(mile * MILES / n, 2)})
save("express_break_even_fare.csv", express)

# 6. contracted dial-a-ride hours against the 5% limit in Metro's 2022-2025 union contract
dart = find("00001", "MB", "contractor")["vehicle_hours"]
own = mb["vehicle_hours"] + tb["vehicle_hours"] + ex["vehicle_hours"] * 69 / 139  # Metro runs 69 of the 139 ST Express buses that agencies run
print(f"dial-a-ride: {dart:,.0f} vehicle hours, {100*dart/(own+dart):.1f}% of Metro-operated hours; 5% would be {.05*(own+dart):,.0f}")
for f in ("driver_share", "same_budget", "route_break_even", "express_break_even_fare"):
    print("\n" + (HERE / f"{f}.csv").read_text())
print((HERE / "routes.csv").read_text()[:260])
