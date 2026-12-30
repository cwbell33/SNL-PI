"""Picks the cheapest vehicle for each route and part of the weekday, at a given trip time. Run simulate.py first. A few seconds.

    python library/analysis/driverless-network-plan/plan.py

Writes order.csv (each route, by the van price at which standard buses become cheaper), routes.csv (the choice for each route and
part of the day), summary.csv (totals at several van prices) and stops.csv (vehicles an hour at the busiest stops).
"""
import csv
from collections import Counter, defaultdict

from simulate import HERE, PERIODS, timetable
import vans

BUS, DRIVERLESS, VAN, POD = vans.BUS, vans.BUS_DRIVERLESS, 40, 22  # dollars an hour on the street
GOALS = {"same": "As good as today", "better": "As good as buses twice as often"}
NAMES = {"bus": "Standard bus", "driverless": "Driverless standard bus", "vans": "Vans", "mix": "Vans plus pods"}
CAUTIOUS = 80  # plan as if vans cost twice our guess
f = lambda x: float(x) if x not in ("", None) else None


def options(rows, goal, van, big):
    """Vehicles on the street and dollars an hour in the busiest hour, both directions together."""
    add = lambda col: sum(f(r[col]) for r in rows) if all(r[col] != "" for r in rows) else None
    buses = add("buses_running" if goal == "same" else "twice_running")
    out = {"bus": (buses, 0, 0, buses * BUS)}
    if big:
        out["driverless"] = (buses, 0, 0, buses * DRIVERLESS)
    v = add(f"{goal}_vans_running")
    if v is not None:
        out["vans"] = (0, v, 0, v * van)
    if goal == "better" and add("mix_vans_running") is not None:
        v, p = add("mix_vans_running"), add("mix_pods_running")
        out["mix"] = (0, v, p, v * van + p * van * POD / VAN)
    return out


def plan(groups, goal, van, big):
    rows = []
    for (route, part), rs in groups.items():
        o = options(rs, goal, van, big)
        best = min(o, key=lambda k: o[k][3])
        now = sum(f(r["buses_running"]) for r in rs) * BUS
        hours = sum(int(r["trips"]) * f(r["minutes"]) / 60 for r in rs)  # bus hours on the street in this part of the day
        t = lambda w, d: sum(int(r["riders"]) * (f(r[w]) + f(r[d])) for r in rs)
        col = {"bus": "bus" if goal == "same" else "twice", "driverless": "bus" if goal == "same" else "twice", "vans": goal, "mix": "mix"}[best]
        rows.append({"route": route, "part": part, "goal": goal, "choice": best, "riders": sum(int(r["riders"]) for r in rs), "highway": any(r["highway"] == "True" for r in rs), "bus_hours": hours, "today": hours * BUS, "cost": hours * BUS * o[best][3] / now,
                     "buses": o[best][0], "vans": o[best][1], "pods": o[best][2], "buses_now": sum(f(r["buses_running"]) for r in rs), "minutes_now": t("bus_wait", "bus_ride"), "minutes": t(col + "_wait", col + "_ride"),
                     "aboard_per_bus": max(f(r["aboard_an_hour"]) / f(r["buses_an_hour"]) for r in rs), "break_even": now / o["vans"][1] if goal == "same" and "vans" in o else None, "costs": {k: v[3] for k, v in o.items()}})
    return rows


def total(rows):
    s = lambda k: sum(r[k] for r in rows)
    peak = {k: max(sum(r[k] for r in rows if r["part"] == p) for p in PERIODS) for k in ("buses", "vans", "pods", "buses_now")}
    share = Counter()
    for r in rows:
        share[r["choice"]] += r["bus_hours"]
    return {"cost_a_weekday": round(s("cost"), -3), "today_a_weekday": round(s("today"), -3), "saving_pct": round(100 * (1 - s("cost") / s("today"))), "average_trip_now": round(s("minutes_now") / s("riders"), 1), "average_trip": round(s("minutes") / s("riders"), 1),
            **{f"share_{k}_pct": round(100 * share[k] / s("bus_hours")) for k in NAMES}, "peak_buses_now": round(peak["buses_now"]), "peak_buses": round(peak["buses"]), "peak_vans": round(peak["vans"]), "peak_pods": round(peak["pods"])}


if __name__ == "__main__":
    cases = list(csv.DictReader(open(HERE / "raw/cases.csv", encoding="utf-8")))
    groups = defaultdict(list)
    for r in cases:
        groups[r["route"], r["part"]].append(r)
    runs, _ = timetable()
    all_hours = sum((t[-1][2] - t[0][3]) / 3600 for ts in runs.values() for t in ts)
    covered = sum(int(r["trips"]) * f(r["minutes"]) / 60 for r in cases)
    print(f"{len({r['route'] for r in cases})} routes, {sum(int(r['riders']) for r in cases):,} weekday riders, {covered:,.0f} of {all_hours:,.0f} weekday bus hours in service ({covered / all_hours:.0%})")
    summary = []
    for goal in GOALS:
        for big in (False, True):
            for van in (30, 40, 60, 80, 100, 120):
                rows = plan(groups, goal, van, big)
                summary.append({"goal": GOALS[goal], "standard_buses_can_be_driverless": big, "van_price": van, "pod_price": round(van * POD / VAN), **total(rows)})
    vans.HERE = HERE
    vans.save("summary.csv", summary)
    for r in summary:
        print(*r.values(), sep=" | ")
    out = []
    a, b, c, d = plan(groups, "same", VAN, False), plan(groups, "same", VAN, True), plan(groups, "better", VAN, False), plan(groups, "better", VAN, True)
    for x, y, z, w in zip(a, b, c, d):
        out.append({"route": x["route"], "part_of_day": x["part"], "most_aboard_per_bus": round(x["aboard_per_bus"], 1), "highway": x["highway"], "today_cost": round(x["today"]),
                    "same_trip_choice": NAMES[x["choice"]], "same_trip_cost": round(x["cost"]), "same_trip_choice_if_buses_driverless": NAMES[y["choice"]], "van_price_where_standard_bus_wins": round(x["break_even"]) if x["break_even"] else "",
                    "better_trip_choice": NAMES[z["choice"]], "better_trip_cost": round(z["cost"]), "better_trip_choice_if_buses_driverless": NAMES[w["choice"]]})
    vans.save("routes.csv", out)

    # each route over the whole day, and which group it falls in
    a, cautious = plan(groups, "same", VAN, False), plan(groups, "same", CAUTIOUS, False)
    whole, keep = defaultdict(list), defaultdict(list)
    for r, k in zip(a, cautious):
        whole[r["route"]].append(r)
        if k["choice"] == "bus":
            keep[r["route"]].append(r["part"])
    order = []
    for route, rs in whole.items():
        hours, vans_needed = sum(r["bus_hours"] for r in rs), sum(r["bus_hours"] * r["vans"] / r["buses_now"] for r in rs)
        price = BUS * hours / vans_needed
        order.append({"route": route, "group": "1 switch first" if price >= 120 else "2 switch next" if price >= 90 else "3 switch last", "van_price_where_standard_bus_wins": round(price), "vans_per_bus": round(vans_needed / hours, 1), "riders": sum(r["riders"] for r in rs), "bus_hours": round(hours, 1),
                      "highway": any(r["highway"] for r in rs), "keep_standard_buses_at_80_dollars": " ".join(keep[route]), **{f"price_{p}": next((round(r["break_even"]) for r in rs if r["part"] == p), "") for p in PERIODS}})
    order.sort(key=lambda r: -r["van_price_where_standard_bus_wins"])
    vans.save("order.csv", [{k: v for k, v in r.items() if k != "riders"} for r in order])  # rider counts stay in raw/
    for g in sorted({r["group"] for r in order}):
        rs = [r for r in order if r["group"] == g]
        print(g, len(rs), "routes", f"{sum(r['bus_hours'] for r in rs) / covered:.0%} of hours", f"{sum(r['riders'] for r in rs):,} riders", sum(r["highway"] for r in rs), "on highways")
        print("   ", *(r["route"] for r in sorted(rs, key=lambda r: -r["riders"])))

    # the cautious plan, if vans turn out to cost $40 or $80
    for price in (VAN, CAUTIOUS):
        cost = sum(r["bus_hours"] * BUS * r["costs"]["bus" if k["choice"] == "bus" else "vans"] * (1 if k["choice"] == "bus" else price / VAN) / (r["buses_now"] * BUS) for r, k in zip(a, cautious))
        print(f"cautious plan with vans at ${price}: ${cost:,.0f} against ${sum(r['today'] for r in a):,.0f}, {1 - cost / sum(r['today'] for r in a):.0%} less")

    # vehicles an hour at each stop, 5 to 6 p.m.
    need = {(r["route"], r["direction"]): f(r["same_vans"]) / f(r["buses_an_hour"]) for r in cases if r["part"] == "PM"}
    kept = {route for route, parts in keep.items() if "PM" in parts}
    now, all_vans, mixed = Counter(), Counter(), Counter()
    for k, ts in runs.items():
        for t in ts:
            for x in t:
                if 17 <= x[3] / 3600 < 18:
                    now[x[1]] += 1
                    all_vans[x[1]] += need.get(k, 1)
                    mixed[x[1]] += 1 if k[0] in kept else need.get(k, 1)
    import io
    import zipfile
    from simulate import TIMETABLE
    names = {r["stop_id"]: r["stop_name"] for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(TIMETABLE).open("stops.txt"), encoding="utf-8-sig"))}
    vans.save("stops.csv", [{"stop_id": s, "stop": names[s], "buses_an_hour_now": now[s], "all_vans": round(v), "cautious_plan": round(mixed[s])} for s, v in all_vans.most_common(40)])
    print("stops with over 60 vehicles an hour: now", sum(v > 60 for v in now.values()), "all vans", sum(v > 60 for v in all_vans.values()), "cautious", sum(v > 60 for v in mixed.values()))
    print(*[(names[s], now[s], round(v), round(mixed[s])) for s, v in all_vans.most_common(8)], sep="\n")
