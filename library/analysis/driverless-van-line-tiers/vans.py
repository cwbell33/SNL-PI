"""Simulates the RapidRide E Line toward downtown with today's buses, driverless buses and driverless vans, with riders sorted into more and more tiers. About a minute on four processors.

    python library/analysis/driverless-van-line-tiers/vans.py
"""
import csv
import heapq
import math
import random
import statistics as st
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
STOPS = [r for r in csv.DictReader(open(DATA / "king-county-metro-e-line-stops/stops.csv", encoding="utf-8")) if r["direction"] == "southbound"]
N = len(STOPS)
DOWNTOWN = 8  # the last 8 stops, from 7th & Thomas to the end

# costs per vehicle hour on the street, from the 2025 federal figures (transit-automation-and-route-bidding)
BUS, BUS_DRIVERLESS = 174, 102
WAIT = 2  # a minute of waiting counts as two minutes of riding (federal guidance: $38.80 against $19.40 an hour)
RUNS = 24
BASE = dict(
    riders=800, trips=10,  # riders and buses an hour toward downtown at rush hour
    downtown=.5,  # share of riders going downtown. The rest get off along the way
    van_cost=40, van_seats=12, bus_places=75,  # a 60-foot bus: 50 seats and 25 standing. Vans: seats only
    stop_loss=20,  # seconds to slow down, open and close doors and speed up, for both
    bus_rider=2, van_rider=3,  # seconds for one rider to get on and off
    van_berths=3,  # vans that can load at once where one long bus does
    noise=.2,  # how much each stretch's driving time varies from trip to trip
    drive=1,  # driving time between stops, against the timetable
    passing=True,  # can a vehicle pass one stopped ahead of it?
)

sched = [float(r["scheduled_minutes"]) * 60 for r in STOPS]
OUTER = N - DOWNTOWN


def demand(q):
    """Riders an hour from each stop to each later stop. Boardings are even over the stops before downtown."""
    d = {}
    for a in range(OUTER):
        near = range(a + 1, OUTER)
        share = q["downtown"] if near else 1
        for b in range(OUTER, N):
            d[a, b] = q["riders"] / OUTER * share / DOWNTOWN
        for b in near:
            d[a, b] = q["riders"] / OUTER * (1 - share) / len(near)
    return d


def moving(q):
    """Driving seconds between stops: the timetable less the time an average bus spends at stops."""
    dwell = BASE["stop_loss"] + BASE["bus_rider"] * BASE["riders"] / BASE["trips"] / N
    # if stopping costs more than we think, driving must cost less, because the timetable is fixed
    dwell += q["stop_loss"] - BASE["stop_loss"]
    return [q["drive"] * max(15, sched[i + 1] - sched[i] - dwell) for i in range(N - 1)]


# A tier is (stops where it picks up, stops where it drops off).
ALL = frozenset(range(N))
CORE = frozenset(range(OUTER, N))


def split(k):
    cut = [round(i * OUTER / k) for i in range(k + 1)]
    return [frozenset(range(cut[i], cut[i + 1])) for i in range(k)]


def local_and_limited(k):
    """One tier stops everywhere. Each other tier skips more stops."""
    return [(ALL, ALL)] + [(t, t) for t in (frozenset(i for i in ALL if i % n == 0 or i >= OUTER) for n in (3, 6)[:k])]


def downtown_express(k):
    """One tier stops everywhere. k others each pick up in one stretch, then run nonstop to downtown."""
    return [(ALL, ALL)] + [(z, CORE) for z in split(k)]


def zone_to_zone(k):
    """Every pair of zones has its own nonstop tier. No tier stops everywhere."""
    z = split(k) + [CORE]
    return [(z[a], z[b]) for a in range(k) for b in range(a, k + 1)]


def run(kind, tiers, rates, q, dem, move, seed, hours=2.5):
    rng = random.Random(seed)
    end = hours * 3600
    places = q["van_seats"] if kind == "van" else q["bus_places"]
    each_rider = q["van_rider"] if kind == "van" else q["bus_rider"]
    arrivals = []
    for (a, b), rate in dem.items():
        t = rng.expovariate(rate / 3600)
        while t < end:
            arrivals.append((t, a, b))
            t += rng.expovariate(rate / 3600)
    arrivals.sort()
    heap, onboard, info = [], [], []
    for (up, down), rate in zip(tiers, rates):
        gap = 3600 / rate
        t = rng.random() * gap
        while t < end + 5400:
            heap.append((t + rng.gauss(0, 30), len(info), 0))
            info.append((up, down, sorted(up | down), t))
            onboard.append([])
            t += gap
    heapq.heapify(heap)
    waiting, last_out = [[] for _ in range(N)], [0] * N
    berths = [[0] * (q["van_berths"] if kind == "van" else 1) for _ in range(N)]
    done, nxt, spent, ran, made, passed_mid = [], 0, 0, 0, 0, []
    while heap:
        t, u, k = heapq.heappop(heap)
        while nxt < len(arrivals) and arrivals[nxt][0] <= t:
            waiting[arrivals[nxt][1]].append(arrivals[nxt])
            nxt += 1
        up, down, stops, t0 = info[u]
        here = stops[k]
        counted = 1800 < t0 < end
        stay = [r for r in onboard[u] if r[2] != here]
        off = len(onboard[u]) - len(stay)
        on = []
        if here in up and waiting[here] and len(stay) < places:
            left = []
            for r in waiting[here]:
                (on if len(on) + len(stay) < places and r[2] in down else left).append(r)
            waiting[here] = left
        leave = t
        if off or on:
            i = min(range(len(berths[here])), key=berths[here].__getitem__)
            begin = max(t, berths[here][i])
            leave = berths[here][i] = begin + q["stop_loss"] + each_rider * (len(on) + off) / 2
            made += counted
            done += [(r[0], r[3], begin + q["stop_loss"] / 2) for r in onboard[u] if r[2] == here]
            stay += [(*r, begin + q["stop_loss"] / 2) for r in on]
        if not q["passing"]:
            leave = max(leave, last_out[here])
        last_out[here] = max(last_out[here], leave)
        onboard[u] = stay
        if here == 15 and 2700 < t < end:
            passed_mid.append(t)
        if k + 1 < len(stops):
            heapq.heappush(heap, (leave + sum(move[here:stops[k + 1]]) * math.exp(rng.gauss(-q["noise"] ** 2 / 2, q["noise"])), u, k + 1))
        elif counted:
            spent += leave - t0
            ran += 1
    good = [r for r in done if 2700 < r[0] < end - 1800]
    wait = [(r[1] - r[0]) / 60 for r in good]
    ride = [(r[2] - r[1]) / 60 for r in good]
    window = (end - 1800) / 3600
    passed_mid.sort()
    gaps = [b - a for a, b in zip(passed_mid, passed_mid[1:])] or [1]
    return dict(wait=st.mean(wait), ride=st.mean(ride), wait90=st.quantiles(wait, n=10)[8], long=100 * sum(w > 10 for w in wait) / len(wait), hours=2 * spent / 3600 / window, trips=ran / window,
                stops=made / max(1, ran), bunched=100 * sum(g < st.mean(gaps) / 4 for g in gaps) / len(gaps))


def test(kind, tiers, rates, q, dem, move, seeds):
    r = [run(kind, tiers, rates, q, dem, move, s) for s in seeds]
    return {k: st.mean(x[k] for x in r) for k in r[0]}, [x["ride"] + WAIT * x["wait"] for x in r]


def one(job):
    """Finds the mix of tiers with the least weighted time for the same cost, then measures it on fresh random days."""
    scenario, service, kind, tiers, rate, change = job
    q = {**BASE, **change}
    dem, move = demand(q), moving(q)
    every = [(ALL, ALL)]
    budget = test("bus", every, [q["trips"]], q, dem, move, range(500, 506))[0]["hours"] * BUS
    if rate == BUS:
        rates = [q["trips"]]
    else:
        def fit(r):  # scale all tiers together until the cost meets the budget
            for _ in range(3):
                got, feel = test(kind, tiers, r, q, dem, move, range(500, 504))
                r = [x * budget / (got["hours"] * rate) for x in r]
            return r, st.mean(feel)
        load = []
        for up, down in tiers:
            riders = sum(d / sum(a in u and b in v for u, v in tiers) for (a, b), d in dem.items() if a in up and b in down)
            load.append(max(1, riders))
        best, score = fit([x / 10 for x in load])
        other, s2 = fit([math.sqrt(x) for x in load])
        if s2 < score:
            best, score = other, s2
        step = 1.5
        for _ in range(3):
            for i in range(len(tiers)) if len(tiers) > 1 else ():
                for m in (step, 1 / step):
                    trial, s = fit([x * m if j == i else x for j, x in enumerate(best)])
                    if s < score - .02:
                        best, score = trial, s
                        break
            step = 1 + (step - 1) / 2
        rates = best
    m, feel = test(kind, tiers, rates, q, dem, move, range(RUNS))
    return {"scenario": scenario, "service": service, "tiers": len(tiers), "vehicles_an_hour": round(m["trips"], 1), "wait_minutes": round(m["wait"], 1), "wait_worst_tenth": round(m["wait90"], 1), "waits_over_10_min_pct": round(m["long"], 1), "ride_minutes": round(m["ride"], 1),
            "door_to_door_minutes": round(m["wait"] + m["ride"], 1), "weighted_minutes": round(st.mean(feel), 1), "plus_or_minus": round(1.96 * st.stdev(feel) / math.sqrt(RUNS), 1), "stops_per_trip": round(m["stops"], 1), "bunched_pct": round(m["bunched"]), "cost_an_hour": round(m["hours"] * rate)}


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


EVERY = [(ALL, ALL)]
SCENARIOS = {
    "Midday, 350 riders and 7 buses an hour": dict(riders=350, trips=7), "Twice the riders and buses": dict(riders=1600, trips=20), "A quarter go downtown": dict(downtown=.25), "Three quarters go downtown": dict(downtown=.75),
    "Each stop costs 40 seconds": dict(stop_loss=40), "Vans cost $25 an hour": dict(van_cost=25), "Vans cost $50 an hour": dict(van_cost=50), "Vans have 20 seats, $50 an hour": dict(van_seats=20, van_cost=50),
    "Nobody can pass": dict(passing=False), "Room for one van at each stop": dict(van_berths=1), "Traffic is much less predictable": dict(noise=.6), "Bus lanes and signals cut driving time 20%": dict(drive=.8), "Twice the riders, each stop costs 40 seconds": dict(riders=1600, trips=20, stop_loss=40),
}

if __name__ == "__main__":
    jobs = [("Base", "Today's buses", "bus", EVERY, BUS, {}), ("Base", "Driverless buses, every stop", "bus", EVERY, BUS_DRIVERLESS, {}), ("Base", "Driverless buses, 2 downtown expresses", "bus", downtown_express(2), BUS_DRIVERLESS, {}),
            ("Base", "Vans, every stop", "van", EVERY, BASE["van_cost"], {})]
    jobs += [("Base", f"Vans, every stop plus {k} faster", "van", local_and_limited(k), BASE["van_cost"], {}) for k in (1, 2)]
    jobs += [("Base", f"Vans, every stop plus {k} downtown express{'es' if k > 1 else ''}", "van", downtown_express(k), BASE["van_cost"], {}) for k in (1, 2, 3, 4, 6, 9)]
    jobs += [("Base", f"Vans, nonstop between {k + 1} zones", "van", zone_to_zone(k), BASE["van_cost"], {}) for k in (1, 2, 3, 4)]
    n = len(jobs)
    for name, change in SCENARIOS.items():
        cost = change.get("van_cost", BASE["van_cost"])
        jobs += [(name, "Today's buses", "bus", EVERY, BUS, change), (name, "Driverless buses, every stop", "bus", EVERY, BUS_DRIVERLESS, change), (name, "Vans, every stop", "van", EVERY, cost, change)]
        jobs += [(name, f"Vans, every stop plus {k} downtown expresses", "van", downtown_express(k), cost, change) for k in (2, 4)]
    m = len(jobs)
    # how much can a van cost per hour before driverless buses do better?
    prices = [(r, t, c) for r, t in ((350, 7), (800, 10)) for c in (25, 30, 35, 40, 45, 50, 60, 70, 80)]
    jobs += [(f"{r} riders an hour, vans at ${c}", "Vans, every stop", "van", EVERY, c, dict(riders=r, trips=t, van_cost=c)) for r, t, c in prices]
    with ProcessPoolExecutor() as pool:
        out = list(pool.map(one, jobs))
    save("tiers.csv", out[:n])
    save("what_ifs.csv", out[n:m])
    save("van_price.csv", out[m:])
    for r in out:
        print(f"{r['scenario'][:32]:32} {r['service']:40} {r['tiers']:3}t {r['vehicles_an_hour']:6}/h wait {r['wait_minutes']:5} p90 {r['wait_worst_tenth']:5} >10m {r['waits_over_10_min_pct']:5}% ride {r['ride_minutes']:5} wtd {r['weighted_minutes']:5} ±{r['plus_or_minus']} stops {r['stops_per_trip']} bunch {r['bunched_pct']}% ${r['cost_an_hour']}")
