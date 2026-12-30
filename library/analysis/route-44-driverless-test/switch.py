"""Start with pods and switch to vans as the line fills up: at what ridership do vans get cheaper? About a minute on four processors.

    python library/analysis/route-44-driverless-test/switch.py

For each level of ridership it finds the fewest vehicles an hour that meet the same standard, then compares the cost.
"""
from concurrent.futures import ProcessPoolExecutor

import route44 as r44
from route44 import pods, vans

# The standard: riding minutes plus twice the waiting minutes. Today's buses score about 25 and driverless buses at today's cost about 20.
GOOD, BETTER = 20, 17
WORST_TENTH = 7  # and one rider in ten waits no longer than this, minutes
RATES = [*range(6, 30), *range(30, 60, 2), *range(60, 140, 4)]


def cheapest(job):
    """The fewest pods or vans an hour that meet the standard, alone or beside some buses."""
    line, crowd, kind, buses, van_cost, pod_cost, goal = job
    q, dem, move = vans.setup(line, {**pods.CHANGE, "crowd": crowd, **(r44.NIGHT if line in r44.LATER else {})})
    stops = vans.every_stop(len(move) + 1, 0)
    aboard = max(sum(v for (a, b), v in dem.items() if a <= i < b) for i in range(len(move)))
    low = 0 if buses else next(i for i, r in enumerate(RATES) if r * q[kind + "_seats"] >= aboard * .9)  # fewer can't carry everyone
    high, best = len(RATES) - 1, None
    while low <= high:  # more vehicles never make trips worse, so halve the range each time
        i = (low + high) // 2
        kinds, rates = (["bus", kind], [buses, RATES[i]]) if buses else ([kind], [RATES[i]])
        m, _ = vans.test(kinds, stops * len(kinds), rates, q, dem, move, range(vans.RUNS))
        if m["ride"] + vans.WAIT * m["wait"] <= goal and m["wait90"] <= WORST_TENTH:
            best, high = (RATES[i], m), i - 1
        else:
            low = i + 1
    if not best:
        raise SystemExit(f"No rate is enough: {job}")
    rate, m = best
    cost = m["hours_" + kind] * {"van": van_cost, "pod": pod_cost}[kind] + m.get("hours_bus", 0) * vans.BUS
    return {"line": line, "standard": goal, "riders_against_today": crowd, "most_aboard_an_hour": round(aboard), "buses_an_hour": buses, "added": {"van": "12-seat vans", "pod": "4-seat pods"}[kind], "van_cost": van_cost, "pod_cost": pod_cost, "added_an_hour": rate, "added_running": round(m["hours_" + kind], 1),
            "added_full_pct": round(m["full_" + kind]), "wait_minutes": round(m["wait"], 1), "wait_worst_tenth": round(m["wait90"], 1), "total_minutes": round(m["wait"] + m["ride"], 1), "cost_an_hour": round(cost)}


def today(line):
    """Today's buses, at today's frequency and ridership."""
    q, dem, move = vans.setup(line, r44.NIGHT if line in r44.LATER else {})
    m, _ = vans.test("bus", vans.every_stop(len(move) + 1, 0), [q["trips"]], q, dem, move, range(vans.RUNS))
    aboard = max(sum(v for (a, b), v in dem.items() if a <= i < b) for i in range(len(move)))
    return {"line": line, "most_aboard_an_hour": round(aboard), "buses_an_hour": q["trips"], "buses_running": round(m["hours"], 1), "wait_minutes": round(m["wait"], 1), "wait_worst_tenth": round(m["wait90"], 1), "total_minutes": round(m["wait"] + m["ride"], 1), "cost_an_hour": round(m["hours"] * vans.BUS)}


if __name__ == "__main__":
    P, V = r44.POD, r44.VAN
    both, levels = ("pod", "van"), (.2, .3, .4, .5, .6, .8, 1, 1.25)
    a = [(r44.RUSH, c, k, 0, V, P, g) for g in (GOOD, BETTER) for c in levels for k in both]
    a += [(line, 1, k, 0, V, P, g) for g in (GOOD, BETTER) for line in (*r44.TIMES, *r44.LATER) if line != r44.RUSH for k in both]
    a += [(r44.RUSH, c, k, 0, v, p, GOOD) for v, p in ((60, 22), (40, 15)) for c in levels for k in both]
    b = [(r44.RUSH, c, k, n, V, P, GOOD) for c, ns in ((1, (6, 4, 3, 2)), (1.5, (6,))) for n in ns for k in both]
    with ProcessPoolExecutor() as pool:
        fa, fb, fc = pool.map(cheapest, a), pool.map(cheapest, b), pool.map(today, (*r44.TIMES, *r44.LATER))
        out = {"switch_point.csv": list(fa), "bus_phase_out.csv": list(fb), "today.csv": list(fc)}
    vans.HERE = r44.HERE
    for name, rows in out.items():
        vans.save(name, rows)
        print(name)
        for r in rows:
            print("  ", *r.values(), sep=" | ")
