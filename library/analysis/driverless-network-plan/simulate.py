"""Runs the Route 44 test on every King County Metro route with stop counts, by direction and part of the weekday. About 2 minutes on four processors.

    python library/analysis/driverless-network-plan/simulate.py

For each case it finds the fewest vans, or vans plus 4-seat pods, that give trips as good as
(1) today's buses, and (2) buses twice as often. Writes raw/cases.csv, which isn't committed because it holds
rider counts that the source states no terms for sharing. plan.py turns it into a plan.
"""
import csv
import io
import math
import re
import sys
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
sys.path.insert(0, str(HERE.parent / "driverless-van-line-tiers"))
import vans  # noqa: E402

COUNTS = DATA / "puget-sound-bus-route-ridership-stb/raw"  # not committed: the site states no terms for sharing the data
TIMETABLE = DATA / "king-county-metro-stops-and-schedules/raw/google_transit.zip"
LETTERS = {str(671 + i): f"{c} Line" for i, c in enumerate("ABCDEFGH")}
PERIODS = {"AM": (5, 9), "MID": (9, 15), "PM": (15, 19), "XEV": (19, 22)}
RUNS, SLACK = 12, .3  # simulated runs a test; minutes of leeway, since the runs are noisy
PODS = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 22, 27, 33, 40, 50, 60, 75, 90, 110, 130]


def timetable():
    z = zipfile.ZipFile(TIMETABLE)
    table = lambda name: csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))
    secs = lambda t: sum(int(x) * m for x, m in zip(t.split(":"), (3600, 60, 1)))
    routes = {r["route_id"]: r["route_short_name"] for r in table("routes.txt") if r["agency_id"] == "1"}
    weekday = {r["service_id"] for r in table("calendar.txt") if all(r[d] == "1" for d in ("tuesday", "wednesday", "thursday"))}
    trips = {r["trip_id"]: (routes[r["route_id"]], r["direction_id"]) for r in table("trips.txt") if r["route_id"] in routes and r["service_id"] in weekday}
    where = {r["stop_id"]: (float(r["stop_lat"]), float(r["stop_lon"])) for r in table("stops.txt")}
    times = defaultdict(list)
    for r in table("stop_times.txt"):
        if r["trip_id"] in trips:
            times[r["trip_id"]].append((int(r["stop_sequence"]), r["stop_id"], secs(r["arrival_time"]), secs(r["departure_time"]), float(r["shape_dist_traveled"] or 0)))
    runs = defaultdict(list)
    for t, rows in times.items():
        rows.sort()
        runs[trips[t]].append(rows)
    return runs, where


def cases():
    """One entry per route, direction and part of the day: what the simulator needs, and notes."""
    runs, where = timetable()
    far = lambda a, b: math.hypot((where[a][0] - where[b][0]) * 69, (where[a][1] - where[b][1]) * 46.7) if a in where and b in where else 99  # miles
    riders = {(r["route"], r["period_code"]): float(r["avg_weekday_riders"]) for r in csv.DictReader(open(COUNTS / "route_weekday_riders.csv", encoding="utf-8")) if r["agency"] == "kcm"}
    files = defaultdict(list)
    for f in (COUNTS / "stops").glob("kcm_*.csv"):
        _, route, period = f.stem.split("_")
        files[LETTERS.get(route, route)].append((period, f))
    out, left = [], []
    current = sorted({r for r, _ in runs})
    for route in current:
        got = [x for x in files.get(route, []) if x[0] in ("253", "261")]
        if not got:
            left.append((route, "no recent counts"))
            continue
        period, f = max(got)
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        season = max(1, min(1.5, riders.get((route, "253"), 0) / max(1, riders.get((route, period), 0))))  # the newest counts include summer, so use the school-year level where it's higher
        for side in sorted({r["direction"] for r in rows}):
            on_all = Counter()
            for r in rows:
                if r["direction"] == side:
                    on_all[r["stopId"]] += float(r["dailyBoardings"] or 0)
            match = lambda d: sum(v for s, v in on_all.items() if any(s == x[1] for t in runs.get((route, d), []) for x in t)) / max(1e-9, sum(on_all.values()))
            d = max("01", key=match)
            if match(d) < .5:
                left.append((f"{route} {side}", f"stops changed: {match(d):.0%} of boardings match"))
                continue
            for part, (a, b) in PERIODS.items():
                trips = [t for t in runs[route, d] if a * 3600 <= t[0][3] < b * 3600]
                mine = [r for r in rows if r["direction"] == side and r["timeOfDay"] == part]
                boardings = sum(float(r["dailyBoardings"] or 0) for r in mine) * season
                if len(trips) < 2 or boardings < 10:
                    continue
                path = Counter(tuple(x[1] for x in t) for t in trips).most_common(1)[0][0]
                same = sorted((t for t in trips if tuple(x[1] for x in t) == path), key=lambda t: t[-1][2] - t[0][3])
                trip = same[len(same) // 2]
                by_hour = Counter(t[0][3] // 3600 for t in trips)
                often = max(max(by_hour.values()), len(trips) / (b - a))
                # riders in the busiest hour: 22% over the average in the rush, and no less than its share of trips
                share = max((vans.BUSY if part in ("AM", "PM") else 1) / (b - a), often / len(trips)) * season
                n = len(path)
                on, off = [0] * n, [0] * n
                spot = {s: i for i, s in reversed(list(enumerate(path)))}
                for r in mine:
                    s = r["stopId"]
                    i = spot.get(s)
                    if i is None:  # a stop on another version of the route: use the nearest stop within half a mile
                        i = min(range(n), key=lambda j: far(s, path[j]))
                        if far(s, path[i]) > .5:
                            continue
                    on[i] += float(r["dailyBoardings"] or 0) * share
                    off[i] += float(r["dailyAlightings"] or 0) * share
                first = min(mine, key=lambda r: int(r["stopOrderNum"]))  # riders who stayed on when the bus changed route number
                before = float(first["departingLoad"] or 0) - float(first["tripBoardings"] or 0)
                if before > .5:
                    on[0] += before * often
                on[-1] = 0
                od = {k: v for k, v in vans.spread(on, off).items() if v > .001}
                move = []
                for i in range(n - 1):
                    busy = sum(v for k, v in od.items() if i in k) / often
                    move.append(max(10, trip[i + 1][2] - trip[i][2] - (1 - math.exp(-busy)) * vans.BASE["stop_loss"] - vans.BASE["bus_rider"] * busy / 2))
                fast = any(y[4] - x[4] > 5280 and (y[4] - x[4]) / 5280 / max(30, y[2] - x[3]) * 3600 > 30 for x, y in zip(trip, trip[1:]))
                aboard = max(sum(v for (i, j), v in od.items() if i <= k < j) for k in range(n - 1))
                out.append(dict(route=route, direction=d, part=part, path=path, counts=period, trips=len(trips), minutes=sum(t[-1][2] - t[0][3] for t in trips) / len(trips) / 60, often=often, riders=boardings, aboard=aboard, highway=fast, od=od, move=move))
    return out, left


def solve(c):
    q = {**vans.BASE, "pod_seats": 4, "middle": len(c["move"]) // 2}
    od, move, often = c["od"], c["move"], c["often"]
    stops = vans.every_stop(len(move) + 1, 0)

    def go(kinds, rates):
        m, _ = vans.test(kinds, stops * len(kinds), rates, q, od, move, range(RUNS))
        return m

    street = lambda m, kind, rate: rate * m["hours_" + kind] / 2 / max(.01, m["trips_" + kind])  # vehicles on the road, this direction only
    score = lambda m: m["ride"] + vans.WAIT * m["wait"]
    now, twice = go(["bus"], [often]), go(["bus"], [2 * often])
    row = {k: c[k] for k in ("route", "direction", "part", "counts", "trips", "highway")}
    row |= {"minutes": round(c["minutes"], 1), "riders": round(c["riders"]), "buses_an_hour": round(often, 2), "aboard_an_hour": round(c["aboard"], 1), "bus_wait": round(now["wait"], 1), "bus_ride": round(now["ride"], 1), "twice_wait": round(twice["wait"], 1), "twice_ride": round(twice["ride"], 1),
            "buses_running": round(street(now, "bus", often), 2), "twice_running": round(street(twice, "bus", 2 * often), 2)}
    rates = [often * 1.09 ** i for i in range(45)]

    def fewest(options, test, goal):
        low, high, best = 0, len(options) - 1, None
        while low <= high:
            i = (low + high) // 2
            m = test(options[i])
            if score(m) <= score(goal) + SLACK and m["wait90"] <= goal["wait90"] + 2 * SLACK:
                best, high = (options[i], m), i - 1
            else:
                low = i + 1
        return best

    floor = [r for r in rates if r * q["van_seats"] >= .85 * c["aboard"]] or rates[-1:]
    for name, goal in (("same", now), ("better", twice)):
        got = fewest(floor, lambda r: go(["van"], [r]), goal)
        rate, m = got or (None, None)
        row |= {f"{name}_vans": round(rate, 2) if got else "", f"{name}_vans_running": round(street(m, "van", rate), 2) if got else "", f"{name}_wait": round(m["wait"], 1) if got else "", f"{name}_ride": round(m["ride"], 1) if got else ""}
    # vans as often as today's buses, and pods for the rest
    options = [p for p in PODS if (p * 4 + often * q["van_seats"]) >= .85 * c["aboard"]]
    got = fewest(options, lambda p: go(["van", "pod"], [often, p]) if p else go(["van"], [often]), twice)
    pods, m = got or (None, None)
    row |= {"mix_pods": pods if got else "", "mix_vans_running": round(street(m, "van", often), 2) if got else "", "mix_pods_running": (round(street(m, "pod", pods), 2) if pods else 0) if got else "", "mix_wait": round(m["wait"], 1) if got else "", "mix_ride": round(m["ride"], 1) if got else ""}
    return row


if __name__ == "__main__":
    todo, left = cases()
    print(len(todo), "cases on", len({c["route"] for c in todo}), "routes; left out:", *left, sep="\n  ")
    if "--list" in sys.argv:
        raise SystemExit
    todo.sort(key=lambda c: -c["often"] * len(c["move"]) - sum(c["od"].values()) / 5)
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(solve, todo))
    key = lambda r: (int(re.sub(r"\D", "", r["route"]) or 0), r["route"], r["direction"], list(PERIODS).index(r["part"]))
    vans.HERE = HERE / "raw"
    vans.HERE.mkdir(exist_ok=True)
    vans.save("cases.csv", sorted(rows, key=key))
