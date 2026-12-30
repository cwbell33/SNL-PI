"""What each scenario does to today's transit: bus times, riders, the cost of running the same service, and fares.

Needs buses.py's output, the saved cases (scenarios.py), and the transit map's and mode-choice model's raw files. From the
repository folder:

    python library/analysis/autonomous-vehicle-congestion/transit.py              # every case, three at a time (about ten minutes), then the tables
    python library/analysis/autonomous-vehicle-congestion/transit.py report       # only the tables, from saved work

1. Bus times. Every bus stretch gets the extra minutes a car would need on the same roads in that half hour, times FELT.
   FELT comes from today's timetables: how many minutes schedules add for each minute of car delay (timetable_check). The low
   case halves it. The high case blames traffic for all the time timetables add after 5:15 a.m., boarding included.
   A bus is never made faster than a car on an empty road.
2. Riders. On the transit map's network each commuter keeps today's quickest trip, retimed with those bus minutes (trains, ferries
   and streetcars unchanged), and the commute mode-choice model gives each pair of tracts its new share by transit. (Letting
   everyone jump to a new quickest path makes tiny time changes look like big ones.) Added to the change scenarios.py already has, from
   driving getting slower, dearer or easier.
3. Money. Extra bus hours to run the same trips, at each agency's cost an hour, and fares at the region's average per ride, both
   from the National Transit Database.
Writes transit.csv, transit_range.csv, transit_by_agency.csv, transit_routes.csv and timetable_check.csv; working files go to raw/transit/.
"""
import csv
import pickle
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
LIB = HERE.parent.parent
for p in (HERE, LIB / "maps" / "puget-sound-commute-transit-routes", LIB / "analysis" / "puget-sound-commute-mode-choice"):
    sys.path.insert(0, str(p))
import scenarios as sc  # noqa: E402

WORK = sc.RAW / "transit"
MAP_RAW = LIB / "maps" / "puget-sound-commute-transit-routes" / "raw"
NTD = LIB / "datasets" / "ntd-puget-sound-transit-fares-and-costs" / "fares_and_costs.csv"
FELT = 1.0      # minutes a bus loses for each minute a car loses: today's timetables, 0.98 (timetable_check.csv)
LOW, HIGH = 0.5, 3.1  # half; and the last row of timetable_check.csv
DAYS = 250      # workdays a year, mornings only
WINDOW = (6 * 60 + 45, 8 * 60 + 45)
YEAR = "2024"   # the road model counts money in 2024 dollars
CASES = ["taxi5", "taxi5_100_points", "taxi5_fee", "taxi30", "taxi30_low_empty", "taxi30_100_points", "taxi30_300_points", "taxi30_main_roads",
         "taxi30_percent_full", "taxi30_seconds_lost", "taxi30_av_fee", "taxi30_highway_fee", "owned", "owned_highway_fee", "owned_fee"]
RANGE = ["taxi5", "taxi5_fee", "taxi30", "taxi30_100_points", "taxi30_av_fee", "owned", "owned_fee"]
FEED = {"king_county_metro": "King County Metro", "community_transit": "Community Transit", "pierce_transit": "Pierce Transit",
        "everett_transit": "Everett Transit"}


def load_buses():
    with open(sc.RAW / "buses.pickle", "rb") as f:  # our own file, written by buses.py
        return pickle.load(f)


def slot_of(minute):
    """The model's half hour for each time of day; the last column (8) stands for outside 5 to 10 a.m., with no change."""
    m = np.asarray(minute)
    return np.where((m < 300) | (m >= 600), 8, np.searchsorted(sc.dv.SLOT_START, m, "right") - 1)


def by_stretch(legs, km, minutes):
    """Minutes added on every bus stretch in each slot, given minutes added on every road link."""
    return np.vstack([legs @ (m / km) for m in minutes] + [np.zeros(legs.shape[0])])


def felt_minutes(trips, added, empty, felt):
    """Minutes added to every stretch of every trip. Savings stop at the time a car takes on an empty road."""
    out = []
    for t, a in zip(trips, per_trip(trips, added)):
        k = np.arange(t["first_leg"], t["first_leg"] + len(a))
        most = np.maximum(t["arr"][1:] - t["dep"][:-1] - empty[k], 0)
        out.append(np.maximum(felt * a, -most))
    return out


def per_trip(trips, added):
    out = []
    for t in trips:
        k = np.arange(t["first_leg"], t["first_leg"] + len(t["stops"]) - 1)
        out.append(added[slot_of(t["dep"][:-1]), k])
    return out


def timetable_check(net, b):
    """Regress scheduled running time on the car delay the model has today, comparing trips on the same stops at different times."""
    zero, free = sc.load("zero"), np.asarray(net.free)
    delay = zero["min"] - net.t0
    E = [by_stretch(b["legs"], net.km, delay * w) for w in (free, ~free)]
    use = [t for t in b["trips"] if t["dep"][0] >= 285 and t["arr"][-1] < 615]
    X = np.array([[a.sum() for a in pair] for pair in zip(*(per_trip(use, e) for e in E))])
    y = np.array([t["arr"][-1] - t["dep"][0] for t in use])
    same = np.array([t["first_leg"] for t in use])
    route = np.array([t["route_id"] for t in use])
    start = np.array([t["dep"][0] for t in use])
    feed = np.array([t["feed"] for t in use])

    def fit(mask, A, y=y):
        g = np.unique(same[mask], return_inverse=True)[1]
        n = np.bincount(g)
        off = lambda v: v - (np.bincount(g, v) / n)[g]
        A, Y = np.column_stack([off(a[mask]) for a in A.T]), off(y[mask])
        beta = np.linalg.lstsq(A, Y, rcond=None)[0]
        r = np.unique(route[mask], return_inverse=True)[1]
        G = np.zeros((r.max() + 1, A.shape[1]))
        np.add.at(G, r, A * (Y - A @ beta)[:, None])  # errors grouped by route
        inv = np.linalg.inv(A.T @ A)
        return beta, np.sqrt(np.diag(inv @ G.T @ G @ inv)), int(mask.sum())
    everything = np.ones(len(y), bool)
    rows = []
    for label, mask, A, names in [
            ("All bus trips", everything, X.sum(1, keepdims=True), ["all roads"]), ("All bus trips, by kind of road", everything, X, ["highways", "streets"]),
            *[(FEED[f], feed == f, X.sum(1, keepdims=True), ["all roads"]) for f in FEED],
            ("Trips starting before 8 a.m.", start < 480, X.sum(1, keepdims=True), ["all roads"]),
            ("Trips starting after 7 a.m.", start >= 420, X.sum(1, keepdims=True), ["all roads"])]:
        beta, se, n = fit(mask, A)
        rows += [{"trips_compared": label, "road": r, "trips": n, "timetable_minutes_per_minute_of_car_delay": f"{x:.2f}",
                  "ci95_low": f"{x - 1.96 * s:.2f}", "ci95_high": f"{x + 1.96 * s:.2f}"} for r, x, s in zip(names, beta, se)]
    # Upper bound: all the scheduled time added since before 5:15, on the same stops, against the delay the model adds
    half_hour = np.minimum((start - 285) // 30, 10).astype(int)
    A = np.column_stack([half_hour == k for k in range(1, half_hour.max() + 1)]).astype(float)
    peak = (start >= WINDOW[0]) & (start < WINDOW[1])
    grow = [(A[peak] @ fit(everything, A, v)[0]).mean() for v in (y, X.sum(1))]
    print(f"Since before 5:15, peak timetables add {grow[0]:.1f} minutes a trip; the model's traffic adds {grow[1]:.1f}")
    rows.append({"trips_compared": "All time added since before 5:15 a.m. (upper bound)", "road": "all roads", "trips": int(peak.sum()),
                 "timetable_minutes_per_minute_of_car_delay": f"{grow[0] / grow[1]:.2f}", "ci95_low": "", "ci95_high": ""})
    return rows


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def network_run(name, felt):
    """The transit map's network with this case's bus times: skims to raw/transit/. Run in its own process."""
    import transit_assign as ta
    net, b = sc.dv.Network(), load_buses()
    change = sc.load(name)["min"] - sc.load("zero")["min"] if name != "zero" else np.zeros((8, len(net.km)))
    added = by_stretch(b["legs"], net.km, change)
    trips = [t for t in b["trips"] if WINDOW[0] <= t["dep"][0] < WINDOW[1]]
    more = defaultdict(list)
    for t, a in zip(trips, felt_minutes(trips, added, b["legs"] @ (net.t0 / net.km), felt)):
        more[t["route_id"], t["dir"], t["stops"]].append(a)
    tag, original = f"_{name}_{felt:g}", ta.skim_attributes

    def skim_attributes(kind, ew, pat_of, pos_of, patterns, *rest):
        a = original(kind, ew, pat_of, pos_of, patterns, *rest)
        extra = {i: np.mean(more[k], axis=0) for i, p in enumerate(patterns) if (k := (p["route"], str(p["dir"]), p["stops"])) in more}
        assert len(extra) == len(more), "some bus patterns were not found"
        for e in np.flatnonzero(kind == 4):  # riding; paths were already chosen on today's times
            if pat_of[e] in extra:
                a[0, e] = max(a[0, e] + extra[pat_of[e]][pos_of[e]], 0.0)
        return a
    ta.skim_attributes = skim_attributes
    ta.HERE, ta.RAW = WORK, WORK
    (WORK / "crowded_stretches.csv").write_bytes((MAP_RAW / "crowded_stretches.csv").read_bytes())
    (WORK / "none.csv").write_text("agency,route,stretch,lat_min,lat_max,ride_time_change\n")
    sys.argv = ["transit_assign.py", "--skims", "--tag", tag, "--speed-up", str(WORK / "none.csv")]  # a scenario: leaves the base files alone
    ta.main()
    riders(tag)


def riders(tag):
    """Commuters on every pair of tracts, and each pair's chance of transit, with this run's transit times (driving as today)."""
    import log_model as lm
    import mode_choice as mc
    mc.SKIMS, mc.PNR_SKIMS = WORK / f"transit_skims{tag}.csv", WORK / f"pnr_skims{tag}.csv"
    d = mc.load()
    rows = list(csv.DictReader(open(mc.HERE / "log_model_parameters.csv", newline="", encoding="utf-8")))
    th = np.array([float(r["coefficient"]) for r in rows])
    X, ok = lm.design(d, [r["term"] for r in rows][1:])
    p = mc.pair_prob(th, X, ok, 0.0)
    n = len(d["names"])
    motor = np.divide(d["car_n"] + d["transit_n"], d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    clock = np.stack([d["ride_min"] + d["wait_and_walk_min"], d["pnr_ride_min"] + d["pnr_drive_min"] + d["pnr_wait_and_walk_min"]])
    _, _, w = mc.access(th, X, ok, 0.0)
    np.savez_compressed(WORK / f"riders{tag}.npz", people=d["w"] * motor[d["oi"]], p=p, clock=clock, way=w, ok=ok,
                        ride=np.stack([d["ride_min"], d["pnr_ride_min"]]), boardings=np.stack([d["boardings"], d["pnr_boardings"]]))
    for f in (mc.SKIMS, mc.PNR_SKIMS, WORK / f"ride_loads{tag}.csv"):  # large, and made again by this script
        f.unlink()


def money():
    rows = list(csv.DictReader(open(NTD, newline="", encoding="utf-8")))
    add = lambda k, keep: sum(float(r[k] or 0) for r in rows if r["year"] == YEAR and keep(r))
    fixed = lambda r: r["mode"] in ("MB", "CB", "RB", "TB", "LR", "SR", "CR")
    bus = lambda a: lambda r: r["agency"] == a and r["mode"] in ("MB", "CB", "RB", "TB")
    fare = add("fare_revenues_earned", fixed) / add("unlinked_passenger_trips", fixed)
    return fare, {a: add("total_operating_expenses", bus(a)) / add("vehicle_revenue_hours", bus(a)) for a in FEED.values()}


def rider_change(name, felt, today):
    new = np.load(WORK / f"riders_{name}_{felt:g}.npz")
    return float((today["people"] * (new["p"] - today["p"])).sum()), new


def report():
    from tables import WITHOUT_FEE
    net, b = sc.dv.Network(), load_buses()
    write(HERE / "timetable_check.csv", timetable_check(net, b))
    fare, cost = money()
    print(f"Average fare a ride ${fare:.2f}; cost a bus hour", {k: round(v) for k, v in cost.items()})
    trips = [t for t in b["trips"] if 300 <= t["dep"][0] < 600]
    feed = np.array([FEED[t["feed"]] for t in trips])
    route = [(FEED[t["feed"]], t["route"]) for t in trips]
    hours = np.array([t["arr"][-1] - t["dep"][0] for t in trips]) / 60
    empty = b["legs"] @ (net.t0 / net.km)
    zero_min, today = sc.load("zero"), np.load(WORK / "riders_zero_1.npz")
    base = today["people"] * today["p"]
    per_rider = (base * np.where(today["ok"], today["way"] * today["boardings"], 0).sum(0)).sum() / base.sum()
    print(f"{len(trips):,} bus trips, {hours.sum():,.0f} bus hours a morning; {base.sum():,.0f} transit commuters, {per_rider:.2f} rides each")
    out, agencies, routes, spread = [], [], [], []
    for name in CASES:
        r = sc.load(name)
        change = by_stretch(b["legs"], net.km, r["min"] - zero_min["min"])
        hours_added = lambda felt: np.array([a.sum() for a in felt_minutes(trips, change, empty, felt)]) / 60
        added = hours_added(FELT)
        extra = {a: added[feed == a].sum() for a in cost}
        bill = sum(extra[a] * cost[a] for a in cost)
        bus, new = rider_change(name, FELT, today)
        both = today["ok"] & new["ok"]
        slower = (base * np.where(both, today["way"] * (new["clock"] - today["clock"]), 0).sum(0)).sum() / base.sum()
        switch = float(r["stats"]["transit_change"] - zero_min["stats"]["transit_change"])
        total = switch + bus
        # what the new charge brings in: tolls already paid today (SR 520, SR 99) are left out
        toll = float(np.sum(r["stats"]["toll"]) - np.sum(sc.load(WITHOUT_FEE[name])["stats"]["toll"])) if name in WITHOUT_FEE else 0.0
        fares = total * per_rider * fare
        out.append({"case": name, "bus_time_change": f"{added.sum() / hours.sum():+.2%}", "worst_tenth_of_trips_minutes": f"{np.percentile(added * 60, 90):+.1f}",
                    "transit_commuters_today": round(base.sum()), "change_from_driving": round(switch), "change_from_bus_times": round(bus), "transit_commuters_change": round(total),
                    "transit_commuters_change_share": f"{total / base.sum():+.2%}", "minutes_a_trip_change": f"{slower:+.2f}",
                    "extra_bus_hours_a_morning": round(sum(extra.values()), 1), "extra_bus_cost_a_morning": round(bill), "fares_change_a_morning": round(fares),
                    "charge_paid_a_morning": round(toll), "charge_less_transit_losses_a_morning": round(toll - bill + fares),
                    "charge_a_year_millions": f"{toll * DAYS / 1e6:.1f}", "extra_bus_cost_a_year_millions": f"{bill * DAYS / 1e6:.1f}", "fares_change_a_year_millions": f"{fares * DAYS / 1e6:.1f}"})
        if name in RANGE:
            for felt in (LOW, FELT, HIGH):
                b_, h_ = rider_change(name, felt, today)[0], hours_added(felt)
                spread.append({"case": name, "minutes_felt_per_minute_of_car_delay": felt, "bus_time_change": f"{h_.sum() / hours.sum():+.2%}", "change_from_bus_times": round(b_),
                               "transit_commuters_change": round(switch + b_), "extra_bus_cost_a_morning": round(sum(h_[feed == a].sum() * cost[a] for a in cost)), "fares_change_a_morning": round((switch + b_) * per_rider * fare)})
        agencies += [{"case": name, "agency": a, "bus_hours_a_morning": round(hours[feed == a].sum()), "bus_time_change": f"{extra[a] / hours[feed == a].sum():+.2%}",
                      "extra_bus_cost_a_morning": round(extra[a] * cost[a])} for a in cost]
        tot = defaultdict(lambda: [0, 0.0, 0.0])
        for k, h, x in zip(route, hours, added):
            t = tot[k]; t[0] += 1; t[1] += h; t[2] += x
        routes += [{"case": name, "agency": a, "route": n, "trips_5_to_10": c, "scheduled_minutes_a_trip": f"{h / c * 60:.1f}", "added_minutes_a_trip": f"{x / c * 60:+.1f}"}
                   for (a, n), (c, h, x) in sorted(tot.items()) if name in ("taxi30", "taxi30_100_points", "taxi30_av_fee", "taxi30_highway_fee")]
        print({k: out[-1][k] for k in ("case", "bus_time_change", "change_from_driving", "change_from_bus_times", "extra_bus_cost_a_morning", "fares_change_a_morning", "charge_paid_a_morning")})
    write(HERE / "transit.csv", out)
    write(HERE / "transit_range.csv", spread)
    write(HERE / "transit_by_agency.csv", agencies)
    write(HERE / "transit_routes.csv", routes)


def main():
    WORK.mkdir(exist_ok=True)
    if len(sys.argv) > 2:
        return network_run(sys.argv[1], float(sys.argv[2]))
    if "report" not in sys.argv:
        def one(job):
            name, felt = job
            if not (WORK / f"riders_{name}_{felt:g}.npz").exists():
                with open(WORK / f"{name}_{felt:g}.log", "w") as log:
                    subprocess.run([sys.executable, str(HERE / "transit.py"), name, str(felt)], check=True, stdout=log, stderr=subprocess.STDOUT)
            print("done", name, felt, flush=True)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(one, [(c, FELT) for c in ["zero"] + CASES] + [(c, f) for c in RANGE for f in (LOW, HIGH)]))
    report()


if __name__ == "__main__":
    main()
