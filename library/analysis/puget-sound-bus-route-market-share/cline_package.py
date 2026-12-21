"""Test a realistic package of C Line fixes, stretch by stretch: what if each recovers part of the time lost to daytime delay?

    python library/analysis/puget-sound-bus-route-market-share/cline_package.py

After cline_test.py; same trips, router, values and scaling (see there). Needs numba. "Lost" time is the scheduled time between two
stops in each part of the day beyond the same two stops' time on trips leaving 22:00 to 06:00. Five stretches from Avalon Way to
Valley St each get a share of it back: 25%, 50% or 75%. Those shares are our assumptions, not engineering estimates; 100% is run
only to check against cline_test.py. Two versions:
- "C Line only";
- "all buses there": other Metro routes that run between the same two stops, or cross from West Seattle to the Alaskan Way S &
  S Jackson St stops, save the same minutes as the C Line.
Riders' hours on the C Line are scaled by real over modelled C Line riders; the extra hours on other routes by the same ratio for
all Metro routes together. Writes cline_stretches.csv (minutes lost) and cline_package.csv.
"""
import contextlib
import copy
import io
import statistics
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import cline_test as ct
import market_share as ms

brt, HERE = ct.brt, ct.HERE
KCM = "king_county_metro"
JACKSON = "Alaskan Way S & S Jackson St"
STRETCHES = ["bridge_sr99", "south_lake_union", "denny_to_3rd", "third_ave", "waterfront_avalon"]
CASES = {"base": ((), 0, False)}
CASES |= {f"{s}|C Line only": ((s,), .5, False) for s in STRETCHES}
CASES |= {f"package|C Line only|{int(100 * f)}": (tuple(STRETCHES), f, False) for f in (.25, .5, .75, 1)}
CASES |= {f"{s}|all buses there": ((s,), .5, True) for s in STRETCHES}
CASES |= {f"package|all buses there|{int(100 * f)}": (tuple(STRETCHES), f, True) for f in (.25, .5, .75)}


def stretch(a, b):
    """Which stretch a leg between two stops (name, lat, lon) is in, or None outside Avalon Way to Valley St."""
    lo, hi = sorted((a[1], b[1]))
    if lo < ct.AVALON or hi > ct.NORTH:
        return None
    if JACKSON in (a[0], b[0]) and lo < 47.59:
        return "bridge_sr99"
    if lo > 47.6175:
        return "south_lake_union"
    if hi > 47.6175 or "Blanchard" in a[0] + b[0]:
        return "denny_to_3rd"
    if all("3rd Ave &" in x[0] for x in (a, b)):
        return "third_ave"
    return "waterfront_avalon"


def lost_time():
    """Minutes lost on each C Line leg, by part of the day: {(from stop, to stop): (stretch, {period: minutes})}."""
    import csv
    import zipfile
    z = zipfile.ZipFile(brt.GTFS)

    def rd(n):
        return csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig"))
    on = {r["service_id"] for r in rd("calendar.txt") if r["wednesday"] == "1" and r["start_date"] <= brt.DAY <= r["end_date"]}
    for r in rd("calendar_dates.txt"):
        if r["date"] == brt.DAY:
            (on.add if r["exception_type"] == "1" else on.discard)(r["service_id"])
    rid = {r["route_id"] for r in rd("routes.txt") if r["route_short_name"] == "C Line"}
    trips = {r["trip_id"]: r["direction_id"] for r in rd("trips.txt") if r["route_id"] in rid and r["service_id"] in on}
    at = {r["stop_id"]: (r["stop_name"], float(r["stop_lat"]), float(r["stop_lon"])) for r in rd("stops.txt")}
    st, legs, way = defaultdict(list), defaultdict(lambda: defaultdict(list)), {}
    for r in rd("stop_times.txt"):
        if r["trip_id"] in trips:
            st[r["trip_id"]].append(r)
    for t, rows in st.items():
        rows.sort(key=lambda r: int(r["stop_sequence"]))
        dep = brt.m(rows[0]["departure_time"])
        for a, b in zip(rows, rows[1:]):
            k = (a["stop_id"], b["stop_id"])
            way[k] = trips[t]
            for p, (lo, hi) in [*brt.PERIODS.items(), ("free", brt.FREE_FLOW)]:
                if lo <= dep < hi or lo <= dep + 1440 < hi:
                    legs[k][p].append(brt.m(b["arrival_time"]) - brt.m(a["departure_time"]))
    out, rows = {}, []
    for k, v in legs.items():
        s = stretch(at[k[0]], at[k[1]])
        if s and v["free"]:
            free = statistics.median(v["free"])
            out[k] = (s, {p: max(statistics.mean(v[p]) - free, 0.0) if v[p] else 0.0 for p in brt.PERIODS})
            rows += [[s, "north" if way[k] == "1" else "south", p, m] for p, m in out[k][1].items()]
    d = pd.DataFrame(rows, columns=["stretch", "direction", "period", "minutes_lost"]).pivot_table(index=["stretch", "direction"], columns="period", values="minutes_lost", aggfunc="sum")
    d.loc[STRETCHES, list(brt.PERIODS)].round(1).to_csv(HERE / "cline_stretches.csv", lineterminator="\n")
    return out


def tasks(job):
    """Several cases in one part of the day, on one reading of the timetables."""
    import route_potential as rp
    import transit_assign as ta
    period, cases, lost = job
    ta.WINDOW = rp.WINDOWS[period]
    with contextlib.redirect_stdout(io.StringIO()):
        feeds = ta.load_feeds()
    ta.load_feeds = lambda: (feeds[0], feeds[1], copy.deepcopy(feeds[2]), *feeds[3:])
    span = ta.WINDOW[1] - ta.WINDOW[0]
    res = []
    for c in cases:
        where, frac, shared = CASES[c]
        bus = defaultdict(float)
        bridge = {}
        for (a, b), (s, m) in lost.items():
            if s == "bridge_sr99":
                bridge["to" if ta.STOP_NAMES[f"{KCM}:{b}"] == JACKSON else "from"] = m[period]

        def change(ta, stops, routes, patterns):
            for x in patterns:
                r = routes[x["route"]]
                if r["agency"] != KCM or (r["route"] != "C Line" and not shared):
                    continue
                for k, (a, b) in enumerate(zip(x["stops"], x["stops"][1:])):
                    s, m = lost.get((a.split(":")[1], b.split(":")[1]), (None, None))
                    save = m[period] if s in where else 0.0
                    if s is None and "bridge_sr99" in where:
                        for end, far, way in ((b, a, "to"), (a, b, "from")):
                            if ta.STOP_NAMES.get(end) == JACKSON and stops[far][1] < -122.355 and stops[far][0] < 47.59:
                                save = bridge[way]
                    save = min(frac * save, 0.5 * x["ride"][k])
                    x["ride"][k] -= save
                    if save:
                        bus[r["route"]] += span / x["headway"] * save / 60
        _, routes, patterns, t, E, load, _, gen, ride = rp.run(period, (1.5, 1.5, 5.0), "_income", change)
        board = {"C Line": 0.0, "kcm": 0.0}
        for e in np.flatnonzero(E[:, 4] == 1):
            r = routes[patterns[int(E[e, 6])]["route"]]
            if r["agency"] == KCM:
                board["kcm"] += load[e, 1]
                board["C Line"] += load[e, 1] * (r["route"] == "C Line")
        res.append((c, period, gen, ride, t["total"], t["transit"], board, dict(bus)))
    return res


def main():
    lost = lost_time()
    print(pd.read_csv(HERE / "cline_stretches.csv").to_string(index=False))
    names = list(CASES)
    with ProcessPoolExecutor(12) as ex:
        res = {(c, p): x for r in ex.map(tasks, [(p, names[i::2], lost) for p in brt.PERIODS for i in range(2)]) for c, p, *x in r}
    r = pd.read_csv(ms.RIDERS, dtype={"route": str, "period_code": str})
    r = r[(r.agency == "kcm") & (r.period_code == "261")].set_index("route").avg_weekday_riders
    m = ms.potential("_weighted_income")
    m = m[m.a == "kcm"].groupby("route").model_riders.sum()
    both = m.index.intersection(r.index)
    k_c = r["C Line"] / sum(res[("base", p)][4]["C Line"] for p in brt.PERIODS)
    k_all = r[both].sum() / m[both].sum()
    raw = {}
    for c in names[1:]:
        hrs = new = 0.0
        bus = defaultdict(float)
        for p in brt.PERIODS:
            g0, r0, total, transit, _, _ = res[("base", p)]
            assert (res[(c, p)][0] <= g0 + 1e-6).all()  # a faster line cannot make a trip worse
            d = np.maximum(g0 - res[(c, p)][0], 0.0)
            more = np.divide(transit * (total - transit), total, out=np.zeros_like(total), where=total > 0) * ct.B_RIDE * d / np.maximum(r0, 5.0)
            hrs += float(((transit + more / 2) * d).sum()) / 60
            new += float(more.sum())
            for route, h in res[(c, p)][5].items():
                bus[route] += h
        raw[c] = hrs, new, bus
    rows = []
    for c in names[1:]:
        what, who = c.split("|")[:2]
        hrs, new, bus = raw[c]
        h, n = hrs * k_c, new * k_c
        if who != "C Line only":
            a = raw[c.replace(who, "C Line only")]
            h, n = a[0] * k_c + (hrs - a[0]) * k_all, a[1] * k_c + (new - a[1]) * k_all
        ben, op = h * ct.VALUE * ct.DAYS / 1e6, sum(bus.values()) * ct.COST_HOUR * ct.DAYS / 1e6
        rows.append([what, who, int(100 * CASES[c][1]), round(h), round(n), round(sum(bus.values()), 1), len(bus), round(ben, 2), round(op, 2),
                     *(round((ben + op) * ct.ANNUITY(x), 1) for x in (.07, .031))])
    d = pd.DataFrame(rows, columns=["fix", "who_gains", "lost_time_recovered_pct", "rider_hours_saved_per_weekday", "new_transit_trips_per_weekday", "bus_hours_saved_per_weekday",
                                    "routes_faster", "benefit_million_per_year", "bus_savings_million_per_year", "breaks_even_7pct_million", "breaks_even_3.1pct_million"])
    d.to_csv(HERE / "cline_package.csv", index=False, lineterminator="\n")
    print(f"scale: C Line {k_c:.2f}, all Metro {k_all:.2f}")
    print(d.to_string(index=False))
    for c in ("bridge_sr99", "south_lake_union", "denny_to_3rd", "third_ave", "waterfront_avalon"):
        print(c, {k: round(v, 1) for k, v in raw[f"{c}|all buses there"][2].items()})


if __name__ == "__main__":
    main()
