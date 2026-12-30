"""What driverless cars could do to weekday-morning traffic (5 to 10 a.m.), and what fees could do about it.

    python library/analysis/autonomous-vehicle-congestion/scenarios.py <case> ...   # any of the cases in CASES, or "all"
    python library/analysis/autonomous-vehicle-congestion/scenarios.py report       # tables from the saved cases

Runs the toll diversion model (../i5-i90-toll-diversion: needs its raw/ files, numpy, scipy and Java 21) with drivers split
into two groups: people driving themselves, and people riding in driverless cars. For the second group:
  ease     how much a minute in the car weighs, against a minute of driving yourself (1 = the same)
  per_trip cars on the road per trip with a rider: 1 / (1 - share of miles driven empty)
  pays     share of a fee the rider pays; per_trip when empty miles are charged too
Every road also gets a capacity factor, for driverless cars that could follow more closely. Other traffic (errands,
deliveries) has the same share of driverless cars and never changes route, time or whether it travels, except for the
growth set here. A fee is the delay one more car causes everyone else on each road and time, in dollars, updated each round.
A round takes about 20 seconds per group with 4 threads; a case takes 5 to 10 minutes and is saved in raw/case_<name>.pickle.
"""
import csv
import os
import pickle
import sys
from pathlib import Path
from time import perf_counter

import numpy as np

HERE = Path(__file__).parent
RAW = HERE / "raw"
sys.path.insert(0, str(HERE.parent / "i5-i90-toll-diversion"))
import diversion as dv  # noqa: E402
import run as toll_run  # noqa: E402

EASE = 0.65          # a minute riding weighs 65% of a minute driving: PSRC's test (Childress et al. 2015)
OTHER_GROWTH = 0.15  # more travel by others when driving is no burden: PSRC, scenario 3 against scenario 1 (94.1 / 81.5 miles)
COMFORT_LAM = 0.125  # how readily an easier drive brings in new car commutes: a quarter of the response to tolls
TAXI = 1 / (1 - 0.45)   # robotaxis with 45% of miles empty: Waymo in California, about 44% over July 2025 to September 2026 and 48% in the last quarter
TAXI_LOW = 1 / (1 - 0.20)  # the same with 20% empty
OWNED = 1.22         # privately owned: empty miles 22% of miles with people aboard (Harb et al. 2022 chauffeur experiment)
KM = 1.609344
TOP_FEE = 1.00       # most a fee can be, dollars a mile: the delay cost on the worst roads runs far higher, but the model is least sure there

# share of cars that are driverless, ease, cars per trip, road capacity factor, fee (None, "av" or "highways"), lam for ease
BASE = {"share": 1.0, "ease": EASE, "per_trip": OWNED, "capacity": 1.0, "fee": None, "comfort": COMFORT_LAM, "start": "zero"}
CASES = {
    "zero": {"share": 0.0},
    "capacity_only": {"share": 0.0, "capacity": 1.30},  # to compare with PSRC's first test
    "taxi5": {"share": 0.05, "per_trip": TAXI},
    "taxi30": {"share": 0.30, "per_trip": TAXI, "start": "taxi5"},
    "taxi30_low_empty": {"share": 0.30, "per_trip": TAXI_LOW, "start": "taxi5"},
    "taxi30_av_fee": {"share": 0.30, "per_trip": TAXI, "fee": "av", "start": "taxi30"},
    "taxi5_fee": {"share": 0.05, "per_trip": TAXI, "fee": "av", "start": "taxi5"},
    "taxi5_100_points": {"share": 0.05, "per_trip": TAXI, "fee": "av", "points": 100, "start": "taxi5"},
    "taxi30_main_roads": {"share": 0.30, "per_trip": TAXI, "fee": "av", "main": True, "start": "taxi30_av_fee"},
    "taxi30_100_points": {"share": 0.30, "per_trip": TAXI, "fee": "av", "points": 100, "start": "taxi30"},
    "taxi30_300_points": {"share": 0.30, "per_trip": TAXI, "fee": "av", "points": 300, "start": "taxi30"},
    "taxi30_percent_full": {"share": 0.30, "per_trip": TAXI, "fee": "av", "table": "percent full", "start": "taxi30_av_fee"},
    "taxi30_seconds_lost": {"share": 0.30, "per_trip": TAXI, "fee": "av", "table": "seconds lost", "start": "taxi30_av_fee"},
    "taxi30_highway_fee": {"share": 0.30, "per_trip": TAXI, "fee": "highways", "start": "taxi30"},
    "owned": {},
    "owned_cap30": {"capacity": 1.30, "start": "owned"},
    "owned_cap50": {"capacity": 1.50, "start": "owned_cap30"},
    "owned_no_empty": {"per_trip": 1.0, "start": "zero"},
    "owned_cap30_no_empty": {"per_trip": 1.0, "capacity": 1.30, "start": "owned_cap30"},  # to compare with PSRC's third test
    "owned_not_easier": {"ease": 1.0, "start": "zero"},
    "owned_no_new_trips": {"comfort": 0.0, "start": "owned"},
    "owned_more_new_trips": {"comfort": 0.25, "start": "owned"},
    "owned_highway_fee": {"fee": "highways", "start": "owned"},
    "owned_fee": {"fee": "av", "start": "owned"},
    "owned_cap30_fee": {"capacity": 1.30, "fee": "av", "start": "owned_cap30"},
}
MAIN_ROADS = ["motorway", "trunk", "primary", "secondary"]
ORDER = ["zero", "owned", "owned_cap30", "taxi5", "taxi30", "owned_fee", "taxi30_av_fee", "owned_highway_fee", "taxi30_highway_fee", "owned_cap30_fee", "owned_cap50",
         "taxi30_low_empty", "owned_no_empty", "owned_not_easier", "owned_more_new_trips", "owned_no_new_trips", "capacity_only", "owned_cap30_no_empty",
         "taxi30_100_points", "taxi5_fee", "taxi5_100_points", "taxi30_300_points", "taxi30_main_roads", "taxi30_percent_full", "taxi30_seconds_lost"]


def settings(name):
    return {**BASE, **CASES[name]}


def case_roads(c, today):
    """Today's fitted roads, with this case's capacity and other traffic."""
    roads = today["roads"].copy()
    roads.cap = roads.cap * c["capacity"]
    growth = OTHER_GROWTH * (1 - c["ease"]) / (1 - EASE)
    roads.bg = roads.bg * (1 + c["share"] * (c["per_trip"] * (1 + growth) - 1))
    return roads


def value_of_time(c):
    """Dollars an hour, averaged over cars on the road: people driving, people riding, and empty cars, whose time is worth nothing."""
    return dv.VALUE_OF_TIME * (1 - c["share"] * (1 - c["ease"])) / cars_per_trip(c)


def cars_per_trip(c):
    return 1 + c["share"] * (c["per_trip"] - 1)


def on_each_road(roads, flow):
    """Cars an hour on each link in each slot, all traffic."""
    rate = flow / dv.SLOT_HOURS[:, None]
    return np.vstack([rate[:1], (rate[1:] + rate[:-1]) / 2]) + roads.bg


# Simple price tables, in dollars a mile: (from this level up, price). Prices are near the average delay cost at each level on streets.
BY_PERCENT_FULL = [(0, 0.00), (50, 0.05), (70, 0.15), (90, 0.30), (100, 0.55), (120, 1.00)]  # traffic as a percent of capacity
BY_SECONDS_LOST = [(0, 0.00), (2, 0.10), (6, 0.25), (15, 0.55), (30, 1.00)]                  # seconds lost a mile, against an empty road


def table_price(net, roads, flow, table):
    """Dollars to drive each link in each slot under one of the simple price tables."""
    if table == "percent full":
        level, steps = 100 * on_each_road(roads, flow) / roads.cap, BY_PERCENT_FULL
    else:
        level, steps = 60 * (roads.minutes(net, flow) - net.t0) / (net.km / KM), BY_SECONDS_LOST
    return np.array([p for _, p in steps])[np.searchsorted([a for a, _ in steps], level, side="right") - 1] * net.km / KM


def delay_cost(net, roads, flow, c):
    """Dollars of delay one more car on each link, in each slot, causes everyone else there."""
    full = on_each_road(roads, flow) / roads.cap
    return net.t0 * 0.15 * roads.scale * roads.power * full ** roads.power * value_of_time(c) / 60


def fee_wanted(net, roads, flow, c):
    """The delay cost, up to TOP_FEE a mile, or the price from a simple table."""
    if c.get("table"):
        return table_price(net, roads, flow, c["table"])
    return np.minimum(delay_cost(net, roads, flow, c), TOP_FEE / KM * net.km)


def charge_points(net, cost, count, reach=0.75):
    """Where to charge if cars pay only on passing certain points. Takes the costliest link, puts a point on it that stands for the
    same road in the same direction within `reach` miles, sets that stretch aside, and repeats. cost: dollars of delay caused on
    each link in a morning. Returns the points' links and, for each, the links it stands for."""
    per_lat, per_lon = 69.05, 69.17 * np.cos(np.radians(47.5))  # miles in a degree
    y, x = net.latlon[:, 0] * per_lat, net.latlon[:, 1] * per_lon
    head = np.arctan2((net.ends[:, 2] - net.ends[:, 0]) * per_lat, (net.ends[:, 3] - net.ends[:, 1]) * per_lon)
    road = np.array([a or b for a, b in zip(net.ref, net.name)])
    left, points, stands_for = np.where(road == "", 0, cost).astype(float), [], []
    for _ in range(count):
        e = int(left.argmax())
        near = np.flatnonzero((np.hypot(x - x[e], y - y[e]) < reach) & (road == road[e]) & (np.cos(head - head[e]) > 0.7) & (left > 0))
        points.append(e)
        stands_for.append(near)
        left[near] = 0
    return np.array(points), stands_for


class Solver(dv.Solver):
    def groups(self, c, fee):
        """The file that tells Assign.java who is driverless and what the fee is."""
        human = [1 - c["share"], 1.0, 1.0, 1.0 if c["fee"] == "highways" else 0.0]
        rider = [c["share"], c["ease"], c["per_trip"], c["per_trip"] if c["fee"] else 0.0]
        kinds = [k for k in (human, rider) if k[0] > 0]
        path = dv.RAW / f"groups{self.tag}.bin"
        with open(path, "wb") as f:
            for x in ([len(kinds), c["comfort"]], *kinds, (self.net.M @ fee.T).T):
                f.write(np.asarray(x, "<f8").tobytes())
        return path

    def case(self, c, today, toll, base, start, rounds=22, tol=0.015):
        net, roads = self.net, case_roads(c, today)
        x, fee = start["flow"] * cars_per_trip(c) / cars_per_trip(start.get("settings", c)), start.get("fee", np.zeros_like(toll)).copy()
        if c.get("points"):  # sites are fixed from the case without a fee, then prices change
            cost = (delay_cost(net, roads, x, c) * roads.traffic(net, x)).sum(axis=0)
            sites, stands_for = charge_points(net, cost, c["points"])
        where = net.free if c["fee"] == "highways" else np.ones(len(net.t0), bool)
        if c.get("main"):  # highways and main streets, by OpenStreetMap road type
            where = np.isin([h.removesuffix("_link") for h in net.hw], MAIN_ROADS)
        size, last, recent = start.get("size", 6.0), None, []  # small steps, starting from another case's settled traffic
        for k in range(1, rounds + 1):
            if c["fee"]:
                want = fee_wanted(net, roads, x, c) * where
                if c.get("points"):
                    stretch = np.stack([want[:, near].sum(axis=1) for near in stands_for], axis=1)
                    want = np.zeros_like(want)
                    want[:, sites] = stretch
                fee = want if k == 1 and not fee.any() else fee + 0.5 * (want - fee)
            else:
                fee = np.zeros_like(toll)
            y, now = self.one_round(roads, roads.minutes(net, x), toll, "elastic", toll_run.LAM, base, toll_run.WEIGHT, self.groups(c, fee))
            miss = float((np.abs(y - x) * net.t0).sum() / (y * net.t0).sum())
            if last is not None:
                size += 1.0 if miss > last else 0.1
            last, step = miss, 1 / (1 + size)
            x = x + step * (y - x)
            recent = [*recent, now][-5:]
            t = roads.traffic(net, x)
            print(f"  {perf_counter():.0f}s round {k}: {100 * miss:.1f}% of traffic still moving, {(t * (roads.minutes(net, x) - net.t0)).sum() / 60:,.0f} hours of delay, "
                  f"{(t * net.km).sum() / KM:,.0f} miles, {np.sum(now['cars']) + now['cars_outside']:,.0f} car commutes", flush=True)
            if miss < tol:
                break
        stats = {n: sum(s[n] for s in recent) / len(recent) for n in now}  # totals from the last five rounds, when traffic has mostly settled
        return {"flow": x, "roads": roads, "min": roads.minutes(net, x), "traffic": roads.traffic(net, x), "stats": stats, "fee": fee, "miss": miss, "settings": c, "size": size, **({"sites": sites, "stands_for": stands_for} if c.get("points") else {})}


def save(name, r):
    with open(RAW / f"case_{name}.pickle", "wb") as f:
        pickle.dump({k: v.astype(np.float32) if isinstance(v, np.ndarray) else v for k, v in r.items()}, f)


def load(name):
    with open(RAW / f"case_{name}.pickle", "rb") as f:  # our own file, written above
        return pickle.load(f)


def have(name):
    return (RAW / f"case_{name}.pickle").exists()


def main(names, rounds=22):
    net, today = dv.Network(), toll_run.load("today")
    toll = today["toll"]
    s = Solver(net, toll_run.SIGMA, points=1, workers=os.cpu_count(), tag="_av")
    base = s.save_base(today, toll, "av", toll_run.WEIGHT)
    for name in ORDER if names == ["all"] else names:
        c = settings(name)
        # a case saved before carries on from where it stopped
        start = load(name) if have(name) else toll_run.load("nochange") if name == "zero" else load(c["start"] if have(c["start"]) else "zero")
        print(name, {k: round(v, 3) if isinstance(v, float) else v for k, v in c.items()}, flush=True)
        save(name, s.case(c, today, toll, base, {**start, **({} if have(name) else {"size": 6.0}), **{k: np.asarray(start[k], float) for k in ("flow", "fee") if k in start}}, rounds))
    s.close()


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    if sys.argv[1:] == ["report"]:
        import tables
        tables.main()
    else:
        main(sys.argv[1:])
