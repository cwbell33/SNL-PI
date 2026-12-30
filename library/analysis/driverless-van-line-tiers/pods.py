"""Goes smaller than vans: 4-seat pods, such as Zoox's, on the same two lines. Alone, and added to a base of vans or buses at rush hour. About a minute on four processors.

    python library/analysis/driverless-van-line-tiers/pods.py
"""
import csv
import math
import statistics as st
from concurrent.futures import ProcessPoolExecutor

from vans import BUS, BUS_DRIVERLESS, DATA, LINES, RUNS, WAIT, every_stop, expresses, nonstop, save, setup, test

CHANGE = {"pod_seats": 4}
COST = {"bus": BUS, "driverless bus": BUS_DRIVERLESS, "van": 40}
# What an hour of a pod on the line costs the transit agency. See README.md, Method.
POD = {"what it costs to run": 12, "what it would earn on private rides": 22, "one remote worker per 5 pods": 30}


def one(job):
    """Runs a base service at a set number of vehicles an hour, then spends the rest of today's budget on pods."""
    line, service, base, base_rate, make, k, rate = job
    q, dem, move = setup(line, CHANGE)
    n = len(move) + 1
    stops = every_stop(n, q["core"])
    budget = test("bus", stops, [q["trips"]], q, dem, move, range(500, 510))[0]["hours"] * BUS
    tiers = [t for t in make(n, q["core"], k) if any(a in t[0] and b in t[1] for a, b in dem)]
    load = [max(1, sum(d / sum(a in u and b in v for u, v in tiers) for (a, b), d in dem.items() if a in up and b in down)) for up, down in tiers]
    kinds = (["bus" if "bus" in base else base] if base else []) + ["pod"] * len(tiers)
    all_tiers = (stops if base else []) + tiers

    def cost(m):
        return sum(m["hours_" + kind] * (COST[base] if kind != "pod" else rate) for kind in set(kinds))

    def fit(r):
        for _ in range(4):
            got, feel = test(kinds, all_tiers, ([base_rate] if base else []) + r, q, dem, move, range(500, 506))
            left = budget - got.get("hours_" + kinds[0], 0) * COST[base] if base else budget
            r = [max(.5, x * left / (got["hours_pod"] * rate)) for x in r]
        return r, st.mean(feel)

    best, score = min((fit([x / 4 for x in load]), fit([math.sqrt(x) for x in load])), key=lambda x: x[1])
    for step in (1.5, 1.25):
        for i in range(len(tiers)) if len(tiers) > 1 else ():
            for m in (step, 1 / step):
                trial, s = fit([x * m if j == i else x for j, x in enumerate(best)])
                if s < score - .02:
                    best, score = trial, s
                    break
    m, feel = test(kinds, all_tiers, ([base_rate] if base else []) + best, q, dem, move, range(RUNS))
    return {"line": line, "service": service, "tiers": len(tiers), "pod_cost_an_hour": rate, "pods_an_hour": round(sum(best), 1), "base_an_hour": round(base_rate or 0, 1), "wait_minutes": round(m["wait"], 1), "wait_worst_tenth": round(m["wait90"], 1), "ride_minutes": round(m["ride"], 1),
            "total_minutes": round(m["wait"] + m["ride"], 1), "weighted_minutes": round(st.mean(feel), 1), "plus_or_minus": round(1.96 * st.stdev(feel) / math.sqrt(RUNS), 1), "stops_per_trip": round(m["stops"], 1),
            "pods_running": round(m["hours_pod"], 1), "base_running": round(m.get("hours_" + kinds[0], 0) if base else 0, 1), "cost_an_hour": round(cost(m))}


def private_hour(charge, rides_lost, passed_on, hour=17):
    """What an hour of private rides earns a pod, plus the running cost of an hour on the line instead: the least it would take to hire one."""
    hours = [0] * 24
    for r in csv.DictReader(open(DATA / "chicago-pooled-rides/by_hour.csv", encoding="utf-8")):
        if r["day"] not in ("Saturday", "Sunday"):
            hours[int(r["hour"])] += float(r["rides"])
    rides = 19 / 24 * hours[hour] / (sum(hours) / 24)  # 19 rides a day per car
    miles = 4.3 / (1 - .48)  # driven for each ride, with the empty miles
    earns = rides * (19.79 - .15 * miles - 19 / 40)  # fare, less energy and wear, less cleaning
    earns = earns * (1 - rides_lost) if passed_on else earns - rides * miles * charge
    return earns + .15 * 17


if __name__ == "__main__":
    print("To hire a pod at 8 a.m. and 5 p.m.:")
    for name, charge, lost in (("no charge", 0, 0), ("25 cents", .25, .21), ("$1", 1, .33)):
        print(f"  {name}: " + "; ".join(f"${private_hour(charge, lost, False, h):.1f} if companies absorb it, ${private_hour(charge, lost, True, h):.1f} if riders pay" for h in (8, 17)))
    jobs = []
    for line in LINES:
        busy = "E Line" in line
        for rate in POD.values():
            jobs.append((line, "Pods only", None, None, every_stop, 0, rate))
            jobs.append((line, "Vans at half today's cost, plus pods", "van", 23 if busy else 9.2, every_stop, 0, rate))
            jobs.append((line, "Driverless buses at today's frequency, plus pods", "driverless bus", LINES[line][5], every_stop, 0, rate))
        jobs.append((line, "Pods only, nonstop between 3 zones", None, None, nonstop, 2, 12))
        jobs.append((line, "Pods only, plus 2 expresses", None, None, expresses, 2, 12))
    n = len(jobs)
    for line in LINES:  # how cheap must pods be? A congestion charge on private rides lowers what they'd earn elsewhere
        if "midday" not in line:
            for rate in (14, 16, 18, 20):
                jobs += [(line, "Pods only", None, None, every_stop, 0, rate), (line, "Vans at half today's cost, plus pods", "van", 23 if "E Line" in line else 9.2, every_stop, 0, rate)]
    with ProcessPoolExecutor() as pool:
        out = list(pool.map(one, jobs))
    save("pods.csv", out[:n])
    save("pod_price.csv", out[n:])
    for r in out:
        print(f"{r['line'][:34]:34} {r['service'][:48]:48} ${r['pod_cost_an_hour']} pods {r['pods_an_hour']:5}/h base {r['base_an_hour']:4} wait {r['wait_minutes']:5} p90 {r['wait_worst_tenth']:5} ride {r['ride_minutes']} tot {r['total_minutes']} wtd {r['weighted_minutes']} ±{r['plus_or_minus']} stops {r['stops_per_trip']} running {r['pods_running']}+{r['base_running']} ${r['cost_an_hour']}")
