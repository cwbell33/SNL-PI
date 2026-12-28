"""Tables from the cases saved by scenarios.py. Started by `scenarios.py report`.

results.csv compares every case with "zero", the same model with no driverless cars. fees.csv compares each case that has a
fee with the same case without it. points.csv lists the 100 charging points. by_income.csv shows who pays the fee. The posted fee is averaged over all commuters' miles,
whether or not their car has to pay it.
"""
import csv

import numpy as np

import scenarios as sc
from scenarios import dv, toll_run

SHOW = ("I-5 Federal Way to Seattle", "I-5 Everett to Seattle", "I-90 Issaquah to Seattle", "I-405 Tukwila to Bellevue")
WITHOUT_FEE = {"owned_fee": "owned", "owned_highway_fee": "owned", "owned_cap30_fee": "owned_cap30", "taxi30_av_fee": "taxi30", "taxi30_highway_fee": "taxi30",
               "taxi5_fee": "taxi5", "taxi5_100_points": "taxi5", "taxi30_main_roads": "taxi30",
               "taxi30_percent_full": "taxi30", "taxi30_seconds_lost": "taxi30", "taxi30_100_points": "taxi30", "taxi30_300_points": "taxi30"}


def write(name, rows):
    with open(sc.HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def measure(net, r):
    traffic, minutes, s = r["traffic"].astype(float), r["min"].astype(float), r["stats"]
    peak = net.corridor_minutes(minutes)
    return {"vehicle_miles": (traffic * net.km).sum() / sc.KM, "driving_hours": (traffic * minutes).sum() / 60, "delay_hours": (traffic * (minutes - net.t0)).sum() / 60,
            "highway_delay_hours": (traffic * (minutes - net.t0))[:, net.free].sum() / 60, "street_delay_hours": (traffic * (minutes - net.t0))[:, ~net.free].sum() / 60, "car_commutes": float(np.sum(s["cars"]) + s["cars_outside"]),
            "transit_change": float(s["transit_change"]), "peak": {n: float(peak[n].max()) for n in net.path}}


def points_table(net, name="taxi30_100_points"):
    """Where the points went, and the price at each in the middle of the rush."""
    r = sc.load(name)
    fee = r["fee"].astype(float)
    for rank, (e, near) in enumerate(zip(r["sites"].astype(int), r["stands_for"]), 1):
        slot = int(fee[:, e].argmax())
        yield {"rank": rank, "road": net.ref[e] or net.name[e], "lat": round(float(net.latlon[e, 0]), 4), "lon": round(float(net.latlon[e, 1]), 4), "highway": bool(net.free[e]),
               "road_miles_it_stands_for": round(float(net.km[near].sum() / sc.KM), 2), "highest_price": round(float(fee[slot, e]), 2), "highest_price_from": f"{dv.SLOT_START[slot] // 60}:{dv.SLOT_START[slot] % 60:02d}",
               "lowest_price": round(float(fee[:, e].min()), 2)}


def delay_per_car(net, names=("zero", "taxi5", "taxi30")):
    """What the delay one car commute causes others is worth, a morning average, before any fee."""
    for name in names:
        r, usual = sc.load(name), sc.settings("zero")
        flow = r["flow"].astype(float)
        cost = sc.delay_cost(net, r["roads"], flow, usual)
        cars = float(np.sum(r["stats"]["cars"]) + r["stats"]["cars_outside"]) * sc.cars_per_trip(sc.settings(name))
        yield {"case": name, "dollars_per_car": round((cost * flow).sum() / cars, 2), "dollars_per_car_capped_at_1_a_mile": round((np.minimum(cost, sc.TOP_FEE / sc.KM * net.km) * flow).sum() / cars, 2)}


def by_income(name):
    """Fees and gains per car commuter, by the median household income of the home tract, in fifths of car commuters."""
    names = np.load(dv.RAW / "commuters.npz")["tracts"].tolist()
    with open(dv.LIB / "datasets" / "puget-sound-tract-household-income-size" / "household_income_size.csv", newline="", encoding="utf-8") as f:
        income = {x["tract"]: float(x["median_household_income"]) for x in csv.DictReader(f) if x["median_household_income"]}
    a, b = sc.load(WITHOUT_FEE[name])["stats"]["tracts"], sc.load(name)["stats"]["tracts"]  # gain, tolls and fees, cars, cars on tolled roads
    k = sorted((i for i, t in enumerate(names) if t in income and a[i, 2] > 0), key=lambda i: income[names[i]])
    share = np.cumsum(a[k, 2]) / a[k, 2].sum()
    whole = (b[k, 1] - a[k, 1]).sum() / a[k, 2].sum()
    for q in range(5):
        g = [i for i, x in zip(k, share) if q / 5 < x <= (q + 1) / 5]
        cars, paid = a[g, 2].sum(), (b[g, 1] - a[g, 1]).sum()
        gain = (b[g, 0] - a[g, 0]).sum() - (1 - toll_run.WEIGHT) * paid
        yield {"case": name, "home_tract_income_fifth": q + 1, "median_income_from": round(income[names[g[0]]]), "to": round(income[names[g[-1]]]), "car_commuters": round(cars),
               "fee_per_car_commuter": round(paid / cars, 2), "gain_before_revenue": round(gain / cars, 2), "gain_with_equal_shares_of_revenue": round(gain / cars + whole, 2)}


def main():
    net = dv.Network()
    zero, nochange, transit = sc.load("zero"), toll_run.load("nochange"), np.load(dv.RAW / "commuters.npz")
    transit = float((transit["workers"] * transit["transit"]).sum())
    base, before = measure(net, zero), measure(net, nochange)
    print("today's transit commuters in the model:", transit)
    print("leftover movement, a run with nothing changed:", {k: f"{100 * (base[k] / before[k] - 1):+.1f}%" for k in ("vehicle_miles", "delay_hours", "car_commutes")})
    rows, fees = [], []
    for name in sc.CASES:
        if not sc.have(name):
            continue
        r, c = sc.load(name), sc.settings(name)
        m = measure(net, r)
        pct = lambda k: round(float(100 * (m[k] / base[k] - 1)), 1)
        rows.append({"case": name, "driverless_share_of_cars": c["share"], "weight_on_time_riding": c["ease"] if c["share"] else "", "cars_on_road_per_trip": round(c["per_trip"], 2) if c["share"] else "",
                     "road_capacity": c["capacity"], "fee": f"driverless cars, {c['points']} points" if c.get("points") else "driverless cars, highways and main streets" if c.get("main") else f"driverless cars, all roads, table by {c['table']}" if c.get("table") else {None: "", "av": "driverless cars, all roads", "highways": "all cars, highways only"}[c["fee"]], "response_to_easier_drive": c["comfort"],
                     "vehicle_miles_pct": pct("vehicle_miles"), "driving_hours_pct": pct("driving_hours"), "delay_hours": round(m["delay_hours"]), "delay_pct": pct("delay_hours"),
                     "highway_delay_pct": pct("highway_delay_hours"), "street_delay_pct": pct("street_delay_hours"), "car_commutes_pct": pct("car_commutes"), "transit_commuters_change": round(m["transit_change"] - base["transit_change"]),
                     **{f"minutes_{n}": round(m["peak"][n], 1) for n in SHOW}, "still_moving_pct": round(100 * r["miss"], 1)})
        if name in WITHOUT_FEE and sc.have(WITHOUT_FEE[name]):
            old = sc.load(WITHOUT_FEE[name])
            o, a, b = measure(net, old), old["stats"], r["stats"]
            paid = float(np.sum(b["toll"]) - np.sum(a["toll"]))
            # time is valued at the usual rate and fees at what was paid, even though drivers act as if fees mattered less
            drivers = float(b["gain"] - a["gain"]) - (1 - toll_run.WEIGHT) * paid
            other = -float((r["roads"].bg * dv.SLOT_HOURS[:, None] * (r["min"] - old["min"])).sum()) / 60 * sc.value_of_time(c)
            charged = r["fee"].astype(float)
            flow = r["flow"].astype(float)
            fees.append({"case": name, "compared_with": WITHOUT_FEE[name], "average_posted_fee_per_mile": round(float((charged * flow).sum() / (flow * net.km).sum() * sc.KM), 2),
                         "share_of_miles_at_top_fee_pct": round(100 * float((flow * net.km)[charged > 0.98 * sc.TOP_FEE / sc.KM * net.km].sum() / (flow * net.km).sum()), 1),
                         "vehicle_miles_pct": round(100 * (m["vehicle_miles"] / o["vehicle_miles"] - 1), 1), "delay_pct": round(100 * (m["delay_hours"] / o["delay_hours"] - 1), 1),
                         "car_commutes_pct": round(100 * (m["car_commutes"] / o["car_commutes"] - 1), 1), "transit_commuters_change": round(m["transit_change"] - o["transit_change"]),
                         "revenue_from_commuters": round(paid), "commuters_gain_before_revenue": round(drivers), "other_traffic_gain": round(other), "net_gain": round(paid + drivers + other),
                         "peak_minutes_federal_way_before": round(o["peak"][SHOW[0]], 1), "after": round(m["peak"][SHOW[0]], 1)})
    write("results.csv", rows)
    if fees:
        write("fees.csv", fees)
        write("by_income.csv", [x for f in fees for x in by_income(f["case"])])
    write("delay_per_car.csv", list(delay_per_car(net)))
    if sc.have("taxi30_100_points"):
        write("points.csv", list(points_table(net)))
    for r in rows + fees:
        print(r, flush=True)
