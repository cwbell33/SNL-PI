"""Tables from the cases saved by run.py. Started by `run.py report`.

Every case is compared with a run whose extra tolls are zero and whose other settings match, so that leftover
movement in the model isn't counted as an effect of tolls.
"""
import csv

import numpy as np

import diversion as dv
from run import ALL, load, settings

CASES = [c for c in ALL if "today" not in c and "nochange" not in c]


def write(name, rows):
    with open(dv.HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def have(name):
    return (dv.RAW / f"case_{name}.pickle").exists()


def by_income(names, zero, r, weight):
    """New tolls and drivers' gains by the median household income of the home tract, in fifths of car commuters."""
    with open(dv.LIB / "datasets" / "puget-sound-tract-household-income-size" / "household_income_size.csv", newline="", encoding="utf-8") as f:
        income = {x["tract"]: float(x["median_household_income"]) for x in csv.DictReader(f) if x["median_household_income"]}
    a, b = zero["stats"]["tracts"], r["stats"]["tracts"]  # gain, tolls, cars, cars on the tolled roads
    k = sorted((i for i, t in enumerate(names) if t in income and a[i, 2] > 0), key=lambda i: income[names[i]])
    share = np.cumsum(a[k, 2]) / a[k, 2].sum()
    rows = []
    for q in range(5):
        g = [i for i, x in zip(k, share) if q / 5 < x <= (q + 1) / 5]
        cars, users, tolls = a[g, 2].sum(), a[g, 3].sum(), (b[g, 1] - a[g, 1]).sum()
        gain = (b[g, 0] - a[g, 0]).sum() - (1 - weight) * tolls
        rows.append({"home_tract_income_fifth": q + 1, "median_income_from": round(income[names[g[0]]]), "to": round(income[names[g[-1]]]), "car_commuters": round(cars),
                     "pct_using_tolled_roads_before": round(100 * users / cars, 1), "new_tolls_per_car_commuter": round(tolls / cars, 2),
                     "drivers_gain_per_car_commuter_before_revenue": round(gain / cars, 2)})
    return rows


def main():
    net = dv.Network()
    names = np.load(dv.RAW / "commuters.npz")["tracts"].tolist()
    incomes = []
    hours = dv.SLOT_HOURS[:, None]
    today = load("today")
    m, every = net.corridor_minutes(today["min"]), today["traffic"]
    fit = [{"what": n, "unit": "minutes in the slowest half hour", "wsdot": round(w, 1), "model": round(float(m[n].max()), 1)} for n, w in dv.wsdot_peaks(net).items()]
    fit += [{"what": n, "unit": "vehicles, 5 to 10 a.m., both ways", "wsdot": round(c[4]), "model": round(float(sum(x.sum() for x in dv.across(net, every, *c[:3]))))}
            for n, c in dv.COUNTS.items()]
    slow = {}  # not fitted: how long each commute runs under 36 mph
    with open(dv.TIMES.parent / "severe_congestion.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["year"] == "2024" and "05:00" <= r["time"] < "10:00":
                slow.setdefault(r["commute"], []).append(float(r["pct_of_weekdays_under_36mph"]) / 100)
    for n in dv.wsdot_peaks(net):
        mph = net.km[net.path[n]].sum() / 1.609344 / (m[n] / 60)
        fit.append({"what": n, "unit": "hours under 36 mph, 5 to 10 a.m. (not fitted)", "wsdot": round(5 * float(np.mean(slow[n])), 1), "model": round(float(dv.SLOT_HOURS[mph < 36].sum()), 1)})
    write("today_fit.csv", fit)
    results, roads, slots, streets = [], [], [], []
    main_road = np.isin(net.hw, ["motorway", "motorway_link", "trunk", "trunk_link"])
    for name in [c for c in CASES if have(c)]:
        r = load(name)
        c = settings(name)
        if not have(c["zero"]):
            continue
        zero = load(c["zero"])
        a, b = zero["stats"], r["stats"]
        d = {k: float(np.sum(b[k]) - np.sum(a[k])) for k in b}
        # Time is valued at the usual rate and tolls at what was paid, even where drivers act as if tolls mattered less
        d["gain"] -= (1 - c["weight"]) * d["toll"]
        users0, users1 = float(a["users"].sum()), float(b["users"].sum())
        slower = (r["roads"].bg * hours * (r["min"] - zero["min"])).sum() / 60  # hours, traffic that never reroutes
        drive0, drive1 = (float((x["traffic"] * x["min"]).sum() / 60) for x in (zero, r))
        off = ~(net.zone[dv.TOLLED[0]] | net.zone[dv.TOLLED[1]] | net.zone[dv.TOLLED[2]])
        off &= ~(r["toll"] - today["toll"] > 1e-9).any(axis=0)  # I-405 too, where it is tolled
        only = lambda x, w: float((x["traffic"] * x["min"])[:, w].sum() / 60)
        km = lambda x, w: float((x["traffic"] * net.km)[:, w].sum())
        out = {"case": name, "still_moving_pct": round(100 * r["miss"], 1),
               "drivers_using_tolled_roads_before": round(users0), "after": round(users1), "change_pct": round(100 * (users1 / users0 - 1), 1),
               "moved_to_transit": round(d["transit_change"]), "stopped_driving_otherwise": round(d["other_change"]), "left_outside_5_to_10": round(d["cars_outside"]),
               "moved_to_other_roads": round(users0 - users1 - d["transit_change"] - d["other_change"] - d["cars_outside"]),
               "toll_revenue": round(d["toll"]), "drivers_gain_before_revenue": round(d["gain"]), "other_traffic_gain": round(-slower * dv.VALUE_OF_TIME),
               "net_gain": round(d["toll"] + d["gain"] - slower * dv.VALUE_OF_TIME),
               "net_gain_per_user": round((d["toll"] + d["gain"] - slower * dv.VALUE_OF_TIME) / users0, 2),
               "average_toll_paid_per_user": round(d["toll"] / users1, 2),
               "driving_hours_change": round(drive1 - drive0), "driving_hours_change_off_tolled_roads": round(only(r, off) - only(zero, off)),
               "street_vehicle_km_change_pct": round(100 * (km(r, ~main_road) / km(zero, ~main_road) - 1), 1)}
        if name == "with405":  # "users" are I-5 and I-90 drivers, but these figures would also include I-405's
            out.update({k: "" for k in ("moved_to_other_roads", "net_gain_per_user", "average_toll_paid_per_user")})
        results.append(out)
        for n, line in dv.COUNTS.items():
            x0, x1 = dv.across(net, zero["traffic"], *line[:3]), dv.across(net, r["traffic"], *line[:3])
            for k, way in enumerate(("eastbound", "westbound") if line[1] else ("northbound", "southbound")):
                roads.append({"case": name, "road": n, "direction": way, "before": round(x0[k].sum()), "change": round(x1[k].sum() - x0[k].sum()), "change_pct": round(100 * (x1[k].sum() / x0[k].sum() - 1), 1)})
        m0, m1 = net.corridor_minutes(zero["min"]), net.corridor_minutes(r["min"])
        tolls = net.corridor_minutes(r["toll"] - today["toll"])
        for n in net.path:
            for t in range(dv.T):
                slots.append({"case": name, "commute": n, "departure": dv.NAMES[t], "minutes_before": round(float(m0[n][t]), 1), "minutes_after": round(float(m1[n][t]), 1), "added_toll": round(float(tolls[n][t]), 2)})
        by = {}
        for e in np.flatnonzero(~main_road & (net.name != "") if isinstance(net.name, np.ndarray) else np.array([bool(x) for x in net.name]) & ~main_road):
            key = (net.name[e], net.ref[e])
            v = by.setdefault(key, np.zeros(2))
            v += (zero["traffic"][:, e].sum() * net.km[e], r["traffic"][:, e].sum() * net.km[e])
        for (street, ref), (k0, k1) in sorted(by.items(), key=lambda x: x[1][0] - x[1][1])[:20]:
            streets.append({"case": name, "street": street, "route": ref, "vehicle_km_before": round(k0), "change": round(k1 - k0), "change_pct": round(100 * (k1 / max(k0, 1) - 1))})
        incomes += [{"case": name, **x} for x in by_income(names, zero, r, c["weight"])]
        print(out, flush=True)
    for n, rows in (("results.csv", results), ("roads.csv", roads), ("by_slot.csv", slots), ("streets.csv", streets), ("by_income.csv", incomes)):
        write(n, rows)
