"""Link light rail capacity through downtown Seattle under different service plans.

Run from the repository folder, after the full-day model's base run with its route check (which writes the ride loads) and the
Ballard Link morning runs (run_cases.py):

    python library/analysis/link-capacity-scenarios/capacity.py

For each scenario in scenarios.csv (which services run, how often, between which stations) and each stretch between two Link
stations it counts:
- trains an hour in each direction, from every service that runs over the stretch;
- the most trains an hour the stretch allows, from Sound Transit's limits (the second-tunnel dataset), and whether the scenario
  breaks one;
- passengers an hour the trains can carry, at CAR_CAPACITY a car;
- modelled riders in the busiest hour, on today's homes and jobs;
- the load factor, and the growth in demand at which riders would fill the trains ("growth_to_full").

Riders. Scenarios whose `loads` is `today` use the full-day model on today's network: the busier of the morning peak hour and the
afternoon period's average hour. Scenarios whose `loads` is `second tunnel` use the Ballard Link preferred alternative's morning
run, where trains from the south run into the new tunnel and today's transit commuters are routed on that network (the few new
riders the line draws are left out). On stretches of today's network, today's riders are multiplied by the change that run makes
to the commuters on each stretch; on the new line's own stretches, the run's commuters are scaled to all morning trips by the ratio
of the two models on today's busiest Link stretch. In every scenario the Ballard line's own stretches (Westlake to Ballard) come from that run.

For the core short-turn service it also counts the vehicles it needs, from the scheduled running time in Sound Transit's timetable.

Writes capacity_by_stretch.csv (every scenario and stretch), capacity_summary.csv (each scenario's tightest stretch in each
corridor) and short_turn_fleet.csv.
"""
import csv
import math
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library/maps/puget-sound-commute-transit-routes"
GTFS = ROOT / "library/datasets/puget-sound-tract-travel-times/raw/gtfs_sound_transit.zip"
TUNNEL = ROOT / "library/datasets/sound-transit-second-downtown-tunnel-assessment"
DEPART = ROOT / "library/datasets/puget-sound-tract-departure-times/departure_times_region.csv"

LINK = ["sound_transit:100479", "sound_transit:2LINE"]  # 1 Line and 2 Line in the January 2027 timetable
NEW = "sound_transit:new_line"  # the Ballard line in the Ballard Link runs
BRANCH_RUN = "_ble_preferred"  # the preferred alternative: today's transit commuters routed on its network (the run after
#                                 mode choice uses the model's own commuter totals, on a different scale from today's base run)
CARS = 4  # cars a train, as in the 2026 service (December 2025 deck, slide 6)
CAR_CAPACITY = 194  # passengers a car: TODO source in a Sound Transit document (Wikipedia gives 194; Sound Transit's site
#                     gives 600 to 800 a three- or four-car train)
CRUSH_CAR_CAPACITY = 250  # a crowded car, for a sensitivity: TODO source (a PSRC presentation gives 233 to 254 for newer cars)
RAINIER_VALLEY_TPH = 10  # a train every 6 minutes on Martin Luther King Jr. Way: TODO primary source (secondary sources only)
TURNBACK_MIN = 5.0  # minutes a short-turn train spends reversing at each end: an ASSUMPTION, TODO source
ST_2046_SCALE = 3.5  # Sound Transit's 2046 boardings at the Ballard Link stations against ours (ballard-link-alternatives)
TOLERANCE = 0.05  # trains an hour: three lines every 9 minutes are written 6.67 each

WINDOW_H = {"am": 2.0, "pm": 3.5}  # the full-day model's peak (6:45 to 8:45) and afternoon (3:00 to 6:30) periods
DSTT = {"Int'l Dist/Chinatown", "Pioneer Square", "Symphony", "Westlake"}
NEW_ORDER = ["SODO", "International District/Chinatown (new)", "Midtown (new)", "Westlake (new)", "Denny (new)",
             "South Lake Union (new)", "Seattle Center (new)", "Smith Cove (new)", "Interbay (new)", "Ballard (new)"]
BALLARD_PART = set(NEW_ORDER[3:])  # Westlake to Ballard: the stub, or the line north of where it would interline


def stop_names():
    with zipfile.ZipFile(GTFS) as z:
        st = pd.read_csv(z.open("stops.txt"), dtype=str)
    return {f"sound_transit:{r.stop_id}": r.stop_name for r in st.itertuples()}


def name_of(key, names):
    if key.startswith("new_line:"):
        return key.split(":", 1)[1].split(" (")[0] + " (new)"
    return names[key]


def peak_hour_factor():
    """Busiest hour of morning departures to work against the average hour of the 6:45 to 8:45 window (ACS B08302)."""
    d = pd.read_csv(DEPART)
    n = {int(r.start_min): float(r.workers) for r in d.itertuples() if r.band != "Total"}
    window = 0.5 * n[390] + n[420] + n[450] + n[480] + 0.5 * n[510]
    return max(n[420] + n[450], n[450] + n[480]) / (window / 2.0)


def loads(names, tag, hours, routes):
    """Riders an hour on each directed stretch between two stations, all the given routes together."""
    d = pd.read_csv(TRANSIT / "raw" / f"ride_loads{tag}.csv")
    d = d[d.route_key.isin(routes)].copy()
    d["a"] = d.from_stop.map(lambda k: name_of(k, names))
    d["b"] = d.to_stop.map(lambda k: name_of(k, names))
    d = d[d.a != d.b]
    return (d.groupby(["a", "b"]).riders.sum() / hours).to_dict()


def sequences(names):
    """Station order and departure times on each line, from the timetable's longest trip in each direction."""
    with zipfile.ZipFile(GTFS) as z:
        trips = pd.read_csv(z.open("trips.txt"), dtype=str)
        times = pd.read_csv(z.open("stop_times.txt"), dtype=str)
    out = {}
    for route, label in (("100479", "1 Line"), ("2LINE", "2 Line")):
        t = trips[trips.route_id == route]
        for direction in ("0", "1"):
            st = times[times.trip_id.isin(t[t.direction_id == direction].trip_id)]
            best = st.groupby("trip_id").size().idxmax()
            s = st[st.trip_id == best].assign(seq=lambda x: x.stop_sequence.astype(int)).sort_values("seq")
            out[(label, direction)] = (list(s.stop_id.map(lambda k: names[f"sound_transit:{k}"])), list(s.departure_time))
    return out


def minutes(t):
    h, m, s = (int(x) for x in t.split(":"))
    return 60 * h + m + s / 60


def run_time(seqs, a, b):
    """Scheduled minutes from station a to station b on the 1 Line."""
    for direction in ("0", "1"):
        st, tm = seqs[("1 Line", direction)]
        if a in st and b in st and st.index(a) < st.index(b):
            return minutes(tm[st.index(b)]) - minutes(tm[st.index(a)])
    raise ValueError(f"no 1 Line run from {a} to {b}")


def stretch_kind(a, b):
    pair = {a, b}
    if pair <= DSTT:
        return "existing downtown tunnel"
    if pair == {"Capitol Hill", "Univ of Washington"}:
        return "U-Link ventilation zone"
    if pair == {"Roosevelt", "Northgate"}:
        return "Northgate Link ventilation zone"
    if pair <= {"Mount Baker", "Columbia City", "Othello", "Rainier Beach"}:
        return "Rainier Valley (street level)"
    if pair <= set(NEW_ORDER):
        return "Ballard line" if pair <= BALLARD_PART else "new downtown tunnel"
    return "other"


def corridor(a, b, north):
    if {a, b} <= set(NEW_ORDER) and {a, b} != {"SODO"}:
        return "Westlake to Ballard" if {a, b} <= BALLARD_PART else "new tunnel, SODO to Westlake"
    order = {s: i for i, s in enumerate(north)}
    if a not in order or b not in order:
        return "east (2 Line)"
    lo = min(order[a], order[b])
    for start, label in (("Northgate", "north of Northgate"), ("Westlake", "Westlake to Northgate"),
                         ("Int'l Dist/Chinatown", "existing downtown tunnel"), ("SODO", "SODO to Chinatown-ID")):
        if lo >= order[start]:
            return label
    return "south of SODO"


def limit_tph(kind, upgraded):
    """Most trains an hour each way: 20 in the existing tunnel and the two ventilation zones today, 30 with the upgrades the
    forecast needs (second-tunnel dataset, headway_limits.csv); 10 through Rainier Valley."""
    if kind in ("existing downtown tunnel", "U-Link ventilation zone", "Northgate Link ventilation zone"):
        return 30 if upgraded else 20
    if kind == "Rainier Valley (street level)":
        return RAINIER_VALLEY_TPH
    return None


def main():
    names = stop_names()
    phf = peak_hour_factor()
    seqs = sequences(names)
    north = seqs[("1 Line", "1")][0]
    east = seqs[("2 Line", "1")][0]

    def stations(spec):
        """A service's stations: 'A>B' along today's 1 Line northbound, '2 Line', or 'new:A>B' along the Ballard line."""
        if spec == "2 Line":
            return east
        seq = north
        if spec.startswith("new:"):
            seq, spec = NEW_ORDER, spec[4:]
        a, b = spec.split(">")
        return seq[seq.index(a):seq.index(b) + 1]

    def covers(st, a, b):
        return a in st and b in st and abs(st.index(a) - st.index(b)) == 1

    today_am = loads(names, "_fd_base_peak", WINDOW_H["am"], LINK)
    today_pm = loads(names, "_fd_base_pm", WINDOW_H["pm"], LINK)
    commute = loads(names, "_alld", WINDOW_H["am"], LINK)
    key = max(today_am, key=today_am.get)
    scale = today_am[key] / commute[key]  # commuters every weekday to all morning trips on an average weekday
    today = {k: max(today_am.get(k, 0.0) * phf, today_pm.get(k, 0.0)) for k in set(today_am) | set(today_pm)}
    # With the second tunnel: on stretches of today's network, today's riders times the change the Ballard run makes to the
    # commuters on them; on the new line's own stretches, that run's commuters scaled to all trips.
    run = loads(names, BRANCH_RUN, WINDOW_H["am"], LINK + [NEW])
    branch = {k: (today.get(k, 0.0) * v / commute[k] if commute.get(k) else v * scale * phf) for k, v in run.items()}
    ballard_part = {k: v for k, v in branch.items() if set(k) <= BALLARD_PART}

    with open(TUNNEL / "headway_limits.csv", newline="", encoding="utf-8") as f:
        assert {int(r["max_trains_per_hour"]) for r in csv.DictReader(f)} == {20, 30}, "the tunnel limits have changed"

    sc = pd.read_csv(HERE / "scenarios.csv")
    rows = []
    for name, g in sc.groupby("scenario", sort=False):
        upgraded = bool(g.upgraded.iloc[0])
        riders = dict(branch) if g.loads.iloc[0] == "second tunnel" else {**today, **ballard_part}
        for (a, b), load in sorted(riders.items()):
            tph = sum(r.trains_per_hour for r in g.itertuples() if covers(stations(r.stations), a, b))
            if tph == 0:
                continue
            kind = stretch_kind(a, b)
            lim = limit_tph(kind, upgraded)
            cap = tph * CARS * CAR_CAPACITY
            rows.append({"scenario": name, "from_station": a, "to_station": b, "corridor": corridor(a, b, north), "kind": kind,
                         "trains_per_hour": round(tph, 2), "limit_trains_per_hour": lim,
                         "breaks_limit": bool(lim is not None and tph > lim + TOLERANCE),
                         "capacity_per_hour": round(cap), "riders_busiest_hour": round(load),
                         "load_factor": round(load / cap, 3) if cap else None,
                         "growth_to_full": round(cap / load, 2) if load > 0 else None,
                         "growth_to_crush": round(tph * CARS * CRUSH_CAR_CAPACITY / load, 2) if load > 0 else None,
                         "load_factor_at_st_2046_scale": round(ST_2046_SCALE * load / cap, 2)})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "capacity_by_stretch.csv", index=False, lineterminator="\n")

    summary = []
    for (s, c), g in df.groupby(["scenario", "corridor"], sort=False):
        t = g.sort_values("growth_to_full").iloc[0]
        summary.append({"scenario": s, "corridor": c, "tightest_stretch": f"{t.from_station} to {t.to_station}",
                        "trains_per_hour": t.trains_per_hour, "most_trains_per_hour_allowed": g.limit_trains_per_hour.max(),
                        "breaks_limit": bool(g.breaks_limit.any()), "capacity_per_hour": t.capacity_per_hour,
                        "riders_busiest_hour": t.riders_busiest_hour, "load_factor": t.load_factor,
                        "growth_to_full": t.growth_to_full, "load_factor_at_st_2046_scale": t.load_factor_at_st_2046_scale})
    pd.DataFrame(summary).to_csv(HERE / "capacity_summary.csv", index=False, lineterminator="\n")

    fleet = []
    for r in sc[sc.service.str.contains("short-turn")].itertuples():
        a, b = r.stations.split(">")
        one_way, back = run_time(seqs, a, b), run_time(seqs, b, a)
        cycle = one_way + back + 2 * TURNBACK_MIN
        trains = math.ceil(cycle * r.trains_per_hour / 60)
        fleet.append({"scenario": r.scenario, "service": r.service, "trains_per_hour": r.trains_per_hour,
                      "minutes_one_way": round(one_way, 1), "minutes_back": round(back, 1),
                      "turnback_minutes_each_end": TURNBACK_MIN, "round_trip_minutes": round(cycle, 1),
                      "trains_in_service": trains, "vehicles_in_service": trains * CARS})
    pd.DataFrame(fleet).to_csv(HERE / "short_turn_fleet.csv", index=False, lineterminator="\n")

    with open(HERE / "capacity_inputs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["input", "value", "note"])
        w.writerow(["peak_hour_factor", round(phf, 3), "busiest hour of departures to work over the 6:45-8:45 average (ACS B08302)"])
        w.writerow(["commute_to_all_trips_scale", round(scale, 3), f"full-day morning against commute-only morning, {key[0]} to {key[1]}"])
        w.writerow(["cars_per_train", CARS, "2026 service"])
        w.writerow(["passengers_per_car", CAR_CAPACITY, "TODO source"])
        w.writerow(["crush_passengers_per_car", CRUSH_CAR_CAPACITY, "TODO source"])
        w.writerow(["rainier_valley_trains_per_hour", RAINIER_VALLEY_TPH, "TODO primary source"])
        w.writerow(["turnback_minutes_each_end", TURNBACK_MIN, "assumption"])
    print(f"peak-hour factor {phf:.3f}; commute to all trips {scale:.3f} ({key[0]} to {key[1]})")
    print(pd.DataFrame(summary).to_string(index=False))
    print(pd.DataFrame(fleet).to_string(index=False))


if __name__ == "__main__":
    main()
