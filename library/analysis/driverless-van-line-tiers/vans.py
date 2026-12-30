"""Simulates two King County Metro lines with today's buses, driverless buses and driverless vans, with riders sorted into more and more tiers. About a minute on four processors.

    python library/analysis/driverless-van-line-tiers/vans.py

Riders by stop come from Seattle Transit Blog's ridership tool. Its terms for the data are unstated, so the files stay in an ignored raw/ folder and only results are saved.
"""
import csv
import heapq
import math
import random
import statistics as st
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
COUNTS = DATA / "puget-sound-bus-route-ridership-stb" / "raw" / "stops"  # same folder as the dataset in review #45

# costs per vehicle hour on the street, from the 2025 federal figures (transit-automation-and-route-bidding)
BUS, BUS_DRIVERLESS = 174, 102
WAIT = 2  # a minute of waiting counts as two minutes of riding (federal guidance: $38.80 against $19.40 an hour)
RUNS = 40
BUSY = 1.22  # the busiest hour against the average of 5 to 9 a.m. or 3 to 7 p.m. E Line: 10 buses an hour against 8.2
BASE = dict(
    crowd=1,  # riders, against today's counts
    van_cost=40, van_seats=12, bus_places=60,  # vans: seats only
    stop_loss=20,  # seconds to slow down, open and close doors and speed up, for both
    bus_rider=2, van_rider=3,  # seconds for one rider to get on and off
    van_berths=3,  # vans that can load at once where one long bus does
    noise=.2,  # how much each stretch's driving time varies from trip to trip
    drive=1,  # driving time between stops, against the timetable
    passing=True,  # can a vehicle pass one stopped ahead of it?
)
# line: route, direction, hour of the timetable, part of the day in the counts, its hours, buses an hour, first stop of the main destination area
LINES = {
    "E Line, morning rush to downtown": ("E Line", "to downtown Seattle", 8, "AM", 4 / BUSY, 10, 27),
    "E Line, midday to downtown": ("E Line", "to downtown Seattle", 12, "MID", 6, 8, 27),
    "Route 270, morning rush to Bellevue": ("270", "to Bellevue", 8, "AM", 4 / BUSY, 4, 13),
    "Route 270, evening rush to the U District": ("270", "to the U District", 17, "PM", 4 / BUSY, 4, 12),
    "Route 270, midday to Bellevue": ("270", "to Bellevue", 12, "MID", 6, 4, 13),
}


def counts(route, period, direction, part, hours):
    """[(stop, riders on an hour, riders off an hour, riders on board an hour)] in order along the line."""
    path = COUNTS / f"kcm_{route}_{period}.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://seattletransitridership.com/api/ridershipData/kcm/{route}/{period}"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "transit-research-script"}), timeout=60) as r:
            path.write_bytes(r.read())
    out = []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["direction"] == direction and r["timeOfDay"] == part:
            on, off, each = float(r["dailyBoardings"] or 0), float(r["dailyAlightings"] or 0), float(r["tripBoardings"] or 0) + float(r["tripAlightings"] or 0)
            trips = (on + off) / each if each else 0
            out.append((int(r["stopOrderNum"]), r["stopName"], on / hours, off / hours, trips * float(r["departingLoad"] or 0) / hours))
    return [x[1:] for x in sorted(out)]


def spread(on, off):
    """Trips from stop to stop. At each stop, everyone on board is equally likely to get off, a standard assumption when only counts are known."""
    n, board, od = len(on), {}, {}
    for i in range(n):
        load = sum(board.values())
        leave = 1 if i == n - 1 else min(1, off[i] / load) if load else 0
        for a in board:
            if board[a] * leave > 0:
                od[a, i] = board[a] * leave
            board[a] *= 1 - leave
        board[i] = on[i]
    return od


def e_line(part, hours, names):
    c = counts("675", "253", "I", part, hours)
    on, off = [0] * len(names), [0] * len(names)
    for i, (_, up, down, _) in enumerate(c):
        j = min(i, len(names) - 1)  # the last few stops are different ends of the line
        on[j] += up
        off[j] += down
    on[-1] = 0
    return spread(on, off)


def route_44(direction, part, hours, names):
    """The counts and the timetable list the same 27 stops each way. Used by route-44-driverless-test."""
    c = counts("44", "253", "O" if direction == "to Ballard" else "I", part, hours)
    if len(c) != len(names):
        raise SystemExit("Route 44's stops changed. Match them again")
    return spread([x[1] for x in c[:-1]] + [0], [x[2] for x in c])


def route_270(direction, part, hours, names):
    """Route 270 opened August 29, 2026 and has no counts yet. This uses Route 271 between the U District and Bellevue, which it replaced, and Route 249 on Bellevue Way."""
    out = direction == "to Bellevue"
    c = counts("271", "253", "O" if out else "I", part, hours)
    n, on, off = len(names), [0] * len(names), [0] * len(names)
    where = {k: i for i, k in enumerate(names)}
    way = [i for i, k in enumerate(names) if k.startswith("Bellevue Way") and "10th" not in k]
    centre = "NE 8th St & 106th Ave NE" if out else "Bellevue Way NE & NE 10th St"
    seen = out
    for k, up, down, load in c:
        if k.startswith("Bellevue Transit Center"):
            if out:
                break  # everyone still aboard gets off here, including people who would now change buses
            on[0], seen = load, True
        elif seen and k in where:
            on[where[k]] += up
            off[where[k]] += down
        elif seen and "102nd" in k:
            on[where[centre]] += up
            off[where[centre]] += down
        elif seen:  # Medina's few riders stand in for people going between Bellevue Way and the U District
            for i in way:
                on[i] += up / len(way)
                off[i] += down / len(way)
    on[-1] = 0
    od = spread(on, off)
    ends = [n - 2, n - 1] if out else [0, 1]
    for k, up, down, _ in counts("249", "251", "I" if out else "O", part, hours):  # Bellevue Way to and from downtown Bellevue
        if k in where and where[k] in way:
            for e in ends:
                pair = (where[k], e) if out else (e, where[k])
                od[pair] = od.get(pair, 0) + (up if out else down) / 2
    return od


def setup(line, change):
    """Everything about a line: settings, riders an hour between each pair of stops, and driving seconds between stops."""
    route, direction, hour, part, hours, trips, core = LINES[line]
    rows = [r for r in csv.DictReader(open(DATA / "king-county-metro-stops-and-schedules/stops.csv", encoding="utf-8")) if (r["route"], r["direction"], r["starting_hour"]) == (route, direction, str(hour))]
    names, sched = [r["stop"] for r in rows], [float(r["scheduled_minutes"]) * 60 for r in rows]
    q = {**BASE, **change, "trips": trips, "core": core, "middle": 6 if route == "270" else len(rows) // 2}
    od = e_line(part, hours, names) if route == "E Line" else (route_44 if route == "44" else route_270)(direction, part, hours, names)
    n = len(rows)
    move = []
    for i in range(n - 1):  # driving time: the timetable less the time an average bus spends at the stop
        busy = sum(v for k, v in od.items() if i in k) / trips
        dwell = (1 - math.exp(-busy)) * q["stop_loss"] + BASE["bus_rider"] * busy / 2
        move.append(q["drive"] * max(10, sched[i + 1] - sched[i] - dwell))
    return q, {k: v * q["crowd"] for k, v in od.items() if v > 0}, move


# A tier is (stops where it picks up, stops where it drops off).
def split(core, k):
    cut = [round(i * core / k) for i in range(k + 1)]
    return [frozenset(range(cut[i], cut[i + 1])) for i in range(k)]


def every_stop(n, core, k=0):
    return [(frozenset(range(n)),) * 2]


def expresses(n, core, k):
    """One tier stops everywhere. k others each pick up in one stretch, then run nonstop to the main destination area."""
    return every_stop(n, core) + [(z, frozenset(range(core, n))) for z in split(core, k)]


def nonstop(n, core, k):
    """Every pair of zones has its own nonstop tier. No tier stops everywhere."""
    z = split(core, k) + [frozenset(range(core, n))]
    return [(z[a], z[b]) for a in range(k + 1) for b in range(a, k + 1)]


def run(kind, tiers, rates, q, dem, move, seed, hours=2.5):
    n, middle = len(move) + 1, q["middle"]
    rng = random.Random(seed)
    end = hours * 3600
    kinds = [kind] * len(tiers) if isinstance(kind, str) else kind  # pods.py gives each tier its own vehicle
    arrivals = []
    for (a, b), rate in dem.items():
        t = rng.expovariate(rate / 3600)
        while t < end:
            arrivals.append((t, a, b))
            t += rng.expovariate(rate / 3600)
    arrivals.sort()
    heap, onboard, info, filled = [], [], [], {}
    for of, (up, down), rate in zip(kinds, tiers, rates):
        gap = 3600 / rate
        t = rng.random() * gap
        while t < end + 5400:
            heap.append((t + rng.gauss(0, 30), len(info), 0))
            info.append((up, down, sorted(up | down), t, of, q["bus_places"] if of == "bus" else q[of + "_seats"], q["bus_rider"] if of == "bus" else q["van_rider"]))
            onboard.append([])
            t += gap
    heapq.heapify(heap)
    waiting, last_out = [[] for _ in range(n)], [0] * n
    berths = [[0] * (1 if kind == "bus" else q["van_berths"]) for _ in range(n)]
    full = {k: [0, 0] for k in kinds}  # trips with no room left at some point, and all trips
    done, nxt, spent, ran, made, passed_mid = [], 0, dict.fromkeys(kinds, 0), 0, 0, []
    while heap:
        t, u, k = heapq.heappop(heap)
        while nxt < len(arrivals) and arrivals[nxt][0] <= t:
            waiting[arrivals[nxt][1]].append(arrivals[nxt])
            nxt += 1
        up, down, stops, t0, of, places, each_rider = info[u]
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
        filled[u] = filled.get(u, 0) or len(stay) >= places
        if here == middle and 2700 < t < end:
            passed_mid.append(t)
        if k + 1 < len(stops):
            heapq.heappush(heap, (leave + sum(move[here:stops[k + 1]]) * math.exp(rng.gauss(-q["noise"] ** 2 / 2, q["noise"])), u, k + 1))
        elif counted:
            spent[of] += leave - t0
            full[of][0] += filled[u]
            full[of][1] += 1
            ran += 1
    good = [r for r in done if 2700 < r[0] < end - 1800]
    wait = [(r[1] - r[0]) / 60 for r in good]
    ride = [(r[2] - r[1]) / 60 for r in good]
    window = (end - 1800) / 3600
    passed_mid.sort()
    gaps = [b - a for a, b in zip(passed_mid, passed_mid[1:])] or [1]
    return dict(wait=st.mean(wait), ride=st.mean(ride), wait90=st.quantiles(wait, n=10)[8], long=100 * sum(w > 10 for w in wait) / len(wait), hours=2 * sum(spent.values()) / 3600 / window, **{"hours_" + k: 2 * v / 3600 / window for k, v in spent.items()}, **{"full_" + k: 100 * a / max(1, b) for k, (a, b) in full.items()}, **{"trips_" + k: b / window for k, (a, b) in full.items()}, trips=ran / window,
                stops=made / max(1, ran), bunched=100 * sum(g < st.mean(gaps) / 4 for g in gaps) / len(gaps))


def test(kind, tiers, rates, q, dem, move, seeds):
    r = [run(kind, tiers, rates, q, dem, move, s) for s in seeds]
    return {k: st.mean(x[k] for x in r) for k in r[0]}, [x["ride"] + WAIT * x["wait"] for x in r]


def one(job):
    """Finds the mix of tiers with the least weighted time for the money, then measures it on fresh random days."""
    line, case, service, kind, (make, k), rate, change, money = job
    q, dem, move = setup(line, change)
    n = len(move) + 1
    all_stops = every_stop(n, q["core"])
    tiers = [t for t in make(n, q["core"], k) if any(a in t[0] and b in t[1] for a, b in dem)]
    budget = money * test("bus", all_stops, [q["trips"]], q, dem, move, range(500, 510))[0]["hours"] * BUS
    if rate == BUS:
        rates = [q["trips"]]
    else:
        def fit(r):  # scale all tiers together until the cost meets the budget
            for _ in range(3):
                got, feel = test(kind, tiers, r, q, dem, move, range(500, 506))
                r = [x * budget / (got["hours"] * rate) for x in r]
            return r, st.mean(feel)
        load = [max(1, sum(d / sum(a in u and b in v for u, v in tiers) for (a, b), d in dem.items() if a in up and b in down)) for up, down in tiers]
        best, score = min((fit([x / 10 for x in load]), fit([math.sqrt(x) for x in load])), key=lambda x: x[1])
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
    return {"line": line, "case": case, "service": service, "tiers": len(tiers), "riders_an_hour": round(sum(dem.values())), "vehicles_an_hour": round(m["trips"], 1), "minutes_between": round(60 / m["trips"], 1), "riders_per_vehicle": round(sum(dem.values()) / m["trips"], 1),
            "wait_minutes": round(m["wait"], 1), "wait_worst_tenth": round(m["wait90"], 1), "waits_over_10_min_pct": round(m["long"], 1), "ride_minutes": round(m["ride"], 1), "total_minutes": round(m["wait"] + m["ride"], 1), "weighted_minutes": round(st.mean(feel), 1),
            "plus_or_minus": round(1.96 * st.stdev(feel) / math.sqrt(RUNS), 1), "stops_per_trip": round(m["stops"], 1), "bunched_pct": round(m["bunched"]), "vehicles_running": round(m["hours"], 1), "cost_an_hour": round(m["hours"] * rate)}


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


CASES = {
    "Half again as many riders": dict(crowd=1.5), "40% fewer riders": dict(crowd=.6), "Each stop costs 40 seconds": dict(stop_loss=40), "Traffic is much less predictable": dict(noise=.6), "Vans can't pass each other": dict(passing=False),
    "Bus lanes and signals cut driving time 20%": dict(drive=.8), "Vans cost $25 an hour": dict(van_cost=25), "Vans cost $60 an hour": dict(van_cost=60), "Vans have 20 seats, $50 an hour": dict(van_seats=20, van_cost=50),
}
V = BASE["van_cost"]

if __name__ == "__main__":
    jobs = []
    for line in LINES:
        jobs += [(line, "Base", "Today's buses", "bus", (every_stop, 0), BUS, {}, 1), (line, "Base", "Driverless buses", "bus", (every_stop, 0), BUS_DRIVERLESS, {}, 1), (line, "Base", "Vans, 1 tier", "van", (every_stop, 0), V, {}, 1)]
        jobs += [(line, "Base", f"Vans, {k + 1} tiers", "van", (expresses, k), V, {}, 1) for k in (1, 2, 4)] + [(line, "Base", f"Vans, nonstop between {k + 1} zones", "van", (nonstop, k), V, {}, 1) for k in (1, 2, 4)]
        jobs += [(line, "Base", "Vans, 1 tier, half the cost", "van", (every_stop, 0), V, {}, .5)]
    n = len(jobs)
    for line in ("E Line, morning rush to downtown", "Route 270, morning rush to Bellevue"):
        for case, change in CASES.items():
            c = change.get("van_cost", V)
            jobs += [(line, case, "Today's buses", "bus", (every_stop, 0), BUS, change, 1), (line, case, "Driverless buses", "bus", (every_stop, 0), BUS_DRIVERLESS, change, 1), (line, case, "Vans, 1 tier", "van", (every_stop, 0), c, change, 1), (line, case, "Vans, 3 tiers", "van", (expresses, 2), c, change, 1)]
    m = len(jobs)
    jobs += [(line, f"Vans cost ${c} an hour", "Vans, 1 tier", "van", (every_stop, 0), c, {"van_cost": c}, 1) for line in LINES if "midday" not in line for c in range(50, 121, 10)]
    with ProcessPoolExecutor() as pool:
        out = list(pool.map(one, jobs))
    save("tiers.csv", out[:n])
    save("what_ifs.csv", out[n:m])
    save("van_price.csv", out[m:])
    for r in out:
        print(f"{r['line'][:32]:32} {r['case'][:26]:26} {r['service']:30} {r['tiers']:2}t {r['riders_an_hour']:4}r/h {r['vehicles_an_hour']:5}/h load {r['riders_per_vehicle']:4} wait {r['wait_minutes']:4} p90 {r['wait_worst_tenth']:4} ride {r['ride_minutes']:4} tot {r['total_minutes']:4} wtd {r['weighted_minutes']:4} ±{r['plus_or_minus']} stops {r['stops_per_trip']:4} bunch {r['bunched_pct']} run {r['vehicles_running']} ${r['cost_an_hour']}")
