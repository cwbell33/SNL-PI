"""Downloads 2025 bus costs, driver pay and service by agency from the National Transit Database, and writes bus_costs_2025.csv, driver_jobs_2025.csv and seats_2025.csv. About 10 seconds.

    python library/datasets/ntd-bus-costs-drivers-and-contractors/fetch.py
"""
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
BASE = "https://data.transportation.gov/resource/"
LOCAL = ("00001", "00003", "00005", "00029", "00040")  # Metro, Pierce Transit, Everett Transit, Community Transit, Sound Transit
BUS = ("MB", "CB", "RB", "TB")


def get(table, where):
    q = urllib.parse.urlencode({"$where": where, "$limit": 50000})
    for wait in (3, 9, 0):  # the site is sometimes briefly unavailable
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{BASE}{table}.json?{q}", headers={"User-Agent": "Mozilla/5.0 (compatible; research)"}), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 503 or not wait:
                raise
            time.sleep(wait)


def n(row, key):
    return float(row.get(key) or 0)


if __name__ == "__main__":
    modes = "mode in('MB','CB','RB','TB','LR','SR')"
    cost = {}
    for r in get("4ucy-dac3", modes):
        cost.setdefault((r["ntd_id"], r["mode"], r["tos"]), {})[r["operating_expense_type"]] = r
    out = []
    for s in get("74ek-quhs", modes + " and time_period='Annual Total'"):
        k = (s["ntd_id"], s["mode"], s["tos"])
        c = cost.get(k, {})
        if "Total" not in c or not n(s, "actual_vehicle_passenger_1") or (k[1] not in BUS and k[0] not in LOCAL):
            continue
        v = c.get("Vehicle Operations", {})
        # money another agency reports for the same service is taken out, so nothing is counted twice
        net = {t: n(c.get(t, {}), "total_operating_expenses") - n(c.get(t, {}), "pt_funds_reported_separately") for t in ("Total", "Vehicle Operations", "Vehicle Maintenance")}
        driver, other = (n(v, f"{w}_salaries_and_wages") + n(v, f"{w}_paid_absences") for w in ("operators", "other"))
        benefits = n(v, "fringe_benefits") * driver / (driver + other) if driver else 0
        out.append({
            "ntd_id": k[0], "agency": s["agency_name"], "mode": k[1], "run_by": {"DO": "agency", "PT": "contractor"}.get(k[2], k[2]),
            "operating_cost": round(net["Total"]), "vehicle_operations_cost": round(net["Vehicle Operations"]), "vehicle_maintenance_cost": round(net["Vehicle Maintenance"]),
            "driver_pay": round(driver), "driver_benefits_est": round(benefits),
            "vehicle_hours": round(n(s, "actual_vehicle_passenger_1")), "revenue_hours": round(n(s, "actual_vehicle_passenger_2")),
            "rides": round(n(s, "unlinked_passenger_trips")), "passenger_miles": round(n(s, "passenger_miles")),
            "vehicles_in_peak_service": round(n(s, "vehicles_passenger_cars")), "vehicles_owned": round(n(s, "vehicles_passenger_cars_1")),
        })
    out.sort(key=lambda r: (r["ntd_id"], r["mode"], r["run_by"]))
    with open(HERE / "bus_costs_2025.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    jobs = [{"ntd_id": r["ntd_id"], "agency": r["agency_name"], "mode": r["mode"], "full_time_drivers": round(n(r, "total_full_time_operator_2"), 1), "part_time_drivers": round(n(r, "part_time_operator_vehicle_2"), 1), "all_full_time_employees": round(n(r, "total_full_time_employee"), 1)}
            for r in get("j8v2-2v4r", "ntd_id in(" + ",".join(f"'{i}'" for i in LOCAL) + ")") if r["mode"] in BUS + ("LR", "SR")]
    jobs.sort(key=lambda r: (r["ntd_id"], r["mode"]))
    with open(HERE / "driver_jobs_2025.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, jobs[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(jobs)
    # seats: every mode of the five local agencies. Weighted by the miles each group of vehicles ran in the year
    where = "ntd_id in(" + ",".join(f"'{i}'" for i in LOCAL) + ")"
    money = {(r["ntd_id"], r["mode"], r["tos"]): n(r, "total_operating_expenses") - n(r, "pt_funds_reported_separately") for r in get("4ucy-dac3", where + " and operating_expense_type='Total'")}
    fleet = {}
    for r in get("ifzt-j53d", where):
        if "Locomotive" not in r["vehicle_type"]:
            for m in r["modes"].split(", "):
                fleet.setdefault((r["ntd_id"], *m.split("/")), []).append(r)
    seats = []
    for s in get("74ek-quhs", where + " and time_period='Annual Total'"):
        k = (s["ntd_id"], s["mode"], s["tos"])
        miles = sum(n(r, "total_miles_on_active_vehicles") for r in fleet.get(k, []))
        if not miles or not money.get(k):
            continue
        each = lambda f: round(sum(n(r, f) * n(r, "total_miles_on_active_vehicles") for r in fleet[k]) / miles, 1)
        seats.append({
            "ntd_id": k[0], "agency": s["agency_name"], "mode": k[1], "run_by": {"DO": "agency", "PT": "contractor"}.get(k[2], k[2]), "operating_cost": round(money[k]),
            "vehicle_miles": round(n(s, "actual_vehicles_passenger") or n(s, "actual_vehicles_passenger_1")), "revenue_miles": round(n(s, "actual_vehicles_passenger_1")), "passenger_miles": round(n(s, "passenger_miles")), "rides": round(n(s, "unlinked_passenger_trips")),
            "seats_per_vehicle": each("seating_capacity"), "standing_room_per_vehicle": each("standing_capacity"),
        })
    seats.sort(key=lambda r: (r["ntd_id"], r["mode"], r["run_by"]))
    with open(HERE / "seats_2025.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, seats[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(seats)
    # revenue miles against another federal table
    other = {(r["ntd_id"], r["mode"], r["type_of_service"]): r for r in get("ekg5-frzt", where + " and report_year='2025'")}
    for r in seats:
        o = other.get((r["ntd_id"], r["mode"], {"agency": "DO", "contractor": "PT"}.get(r["run_by"])), {})
        print("ok     " if abs(n(o, "vehicle_revenue_miles") - r["revenue_miles"]) < 2 else "DIFFERS", r["agency"], r["mode"], r["run_by"], "revenue miles")
    print(len(out), "rows,", len({r["ntd_id"] for r in out}), "agencies")
    # checks against the older dataset, built from a different federal table
    old = {(r["ntd_id"], r["mode"], r["type_of_service"]): r for r in csv.DictReader(open(HERE.parent / "ntd-puget-sound-transit-fares-and-costs/fares_and_costs.csv", encoding="utf-8")) if r["year"] == "2025"}
    for r in out:
        o = old.get((r["ntd_id"], r["mode"], {"agency": "DO", "contractor": "PT"}.get(r["run_by"])))
        if o:
            ok = abs(r["operating_cost"] - float(o["total_operating_expenses"])) < 2 and abs(r["rides"] - float(o["unlinked_passenger_trips"])) < 2 and abs(r["revenue_hours"] - float(o["vehicle_revenue_hours"])) < 2
            print("ok     " if ok else "DIFFERS", r["agency"], r["mode"], r["run_by"], "" if ok else (r["operating_cost"], o["total_operating_expenses"], r["revenue_hours"], o["vehicle_revenue_hours"], r["rides"], o["unlinked_passenger_trips"]))
