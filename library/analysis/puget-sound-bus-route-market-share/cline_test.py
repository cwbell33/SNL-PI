"""Test bus lanes and more frequent service on the RapidRide C Line: riders' time saved and new transit trips on a weekday.

    python library/analysis/puget-sound-bus-route-market-share/cline_test.py 

After income_variant.py and trip_tables.py --income, on today's homes and jobs. Needs numba. Each part of the day's trips are sent
over today's network and over one with the C Line changed, by frequency (route_potential.py), which gives every trip's weighted
minutes: riding, plus 1.5 for each minute waiting or walking and 5 for each boarding ("main"), or minutes on the clock.
- Time saved: the fall in those minutes for today's riders, and half of it for new ones.
- New transit trips: from the full-day model's response to riding time (B_RIDE, per 1% of riding time), car trips switching.
  Destinations and cars stay as today.
- The model has more C Line riders than are counted, so results are also scaled by real over modelled riders.
- Speed: riding falls to what is scheduled when traffic is lightest (trips leaving 22:00 to 06:00). Late trips also stop less, so
  this is the most that lanes and signal priority could do. No gain in reliability is counted.
- Money: riders' time at $27.68 an hour and bus time at Metro's cost per hour, 250 weekdays a year, 30 years, as in the Ballard
  Link analysis. New buses, weekends and delay to drivers are not counted. The capital that breaks even is the present value of
  yearly benefits less running costs.
Writes cline_speeds.csv and cline_test.csv.
"""
import csv
import io
import statistics
import sys
import zipfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
LIB = HERE.parents[1]
FD = HERE.parent / "puget-sound-full-day-model"
MAP = LIB / "maps" / "puget-sound-commute-transit-routes"
sys.path[:0] = [str(HERE), str(FD), str(HERE.parent / "ballard-link-alternatives")]
import brt_scenario as brt  # noqa: E402

B_RIDE = 0.735  # income_model_parameters.csv, ln_ride; the commute model's is 0.746
VALUE, DAYS, COST_HOUR = 27.68, 250, 270.983  # roi.py; NTD 2025, directly operated bus
ANNUITY = lambda r: (1 - (1 + r) ** -30) / r
SENECA, AVALON, NORTH = 47.6065, 47.5625, 47.64
LANES, HOT = (AVALON, NORTH), (SENECA, NORTH)
MORE = 1 / 3
SCENARIOS = {"lanes_downtown_slu": (HOT, 0), "lanes_avalon_slu": (LANES, 0), "frequency": (None, MORE), "both": (LANES, MORE)}


def inside(leg, band):
    return band is not None and all(band[0] <= x <= band[1] for x in leg[:2])


def timetable():
    """Every C Line trip on the model's Wednesday: direction, departure, minutes, and (latitude, latitude, minutes, km) between stops."""
    z = zipfile.ZipFile(brt.GTFS)

    def rd(n):
        return csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig"))
    on = {r["service_id"] for r in rd("calendar.txt") if r["wednesday"] == "1" and r["start_date"] <= brt.DAY <= r["end_date"]}
    for r in rd("calendar_dates.txt"):
        if r["date"] == brt.DAY:
            (on.add if r["exception_type"] == "1" else on.discard)(r["service_id"])
    rid = {r["route_id"] for r in rd("routes.txt") if r["route_short_name"] == "C Line"}
    trips = {r["trip_id"]: r["direction_id"] for r in rd("trips.txt") if r["route_id"] in rid and r["service_id"] in on}
    at = {r["stop_id"]: (float(r["stop_lat"]), float(r["stop_lon"])) for r in rd("stops.txt")}
    st = defaultdict(list)
    for r in rd("stop_times.txt"):
        if r["trip_id"] in trips:
            st[r["trip_id"]].append(r)
    out = []
    for t, rows in st.items():
        rows.sort(key=lambda r: int(r["stop_sequence"]))
        legs = [(at[a["stop_id"]][0], at[b["stop_id"]][0], brt.m(b["arrival_time"]) - brt.m(a["departure_time"]), brt.km(at[a["stop_id"]], at[b["stop_id"]]))
                for a, b in zip(rows, rows[1:])]
        start = brt.m(rows[0]["departure_time"])
        out.append((trips[t], start, brt.m(rows[-1]["arrival_time"]) - start, legs))
    return out


def speeds(tt):
    def median(band, a, b, q):
        x = [sum(g[2] for g in legs if inside(g, band)) for d, dep, _, legs in tt if d == q and (a <= dep < b or a <= dep + 1440 < b)]
        return statistics.median(x) if x else np.nan
    rows = []
    for name, band in {"Seneca St to South Lake Union": HOT, "Avalon Way to South Lake Union": LANES}.items():
        free = [median(band, *brt.FREE_FLOW, q) for q in ("0", "1")]
        miles = max(sum(g[3] for g in legs if inside(g, band)) for *_, legs in tt) / 1.609344
        for p, w in brt.PERIODS.items():
            now = [median(band, *w, q) for q in ("0", "1")]
            now = [f if np.isnan(n) else n for n, f in zip(now, free)]
            rows.append([name, *band, p, round(sum(now) / 2, 1), round(sum(free) / 2, 1), round(min(sum(free) / sum(now), 1) - 1, 4), round(miles, 2)])
    d = pd.DataFrame(rows, columns=["stretch", "lat_min", "lat_max", "period", "minutes_one_way", "light_traffic_minutes", "ride_time_change", "miles"])
    d.to_csv(HERE / "cline_speeds.csv", index=False, lineterminator="\n")
    return d


def hours(tt, sp, band, more):
    """Weekday bus hours, running time only."""
    f = sp[sp.lat_min == band[0]].set_index("period").ride_time_change.to_dict() if band else {}
    total = 0.0
    for _, dep, length, legs in tt:
        p = next((k for k, (a, b) in brt.PERIODS.items() if a <= dep < b or a <= dep + 1440 < b), "night")
        total += length + sum(g[2] for g in legs if inside(g, band)) * f.get(p, 0.0)
    return (1 + more) * total / 60


def task(job):
    """One scenario ("base" is today) in one part of the day: riders' weighted minutes between tracts and C Line boardings."""
    import route_potential as rp
    weights, s, p = job
    band, more = SCENARIOS.get(s, (None, 0))
    sp = pd.read_csv(HERE / "cline_speeds.csv")
    f = 1 + float(sp[(sp.lat_min == band[0]) & (sp.period == p)].ride_time_change.iloc[0]) if band else 1.0

    def change(ta, stops, routes, patterns):
        for x in patterns:
            if (routes[x["route"]]["agency"], routes[x["route"]]["route"]) != ("king_county_metro", "C Line"):
                continue
            lat = [stops[k][0] for k in x["stops"]]
            for k in range(len(lat) - 1):
                if inside((lat[k], lat[k + 1]), band):
                    x["ride"][k] *= f
            x["headway"] /= 1 + more
    ta, routes, patterns, t, E, load, _, gen, ride = rp.run(p, weights, "_income", change)
    c = [e for e in np.flatnonzero(E[:, 4] == 1) if routes[patterns[int(E[e, 6])]["route"]]["route"] == "C Line"]
    return job, gen, ride, t["total"], t["transit"], float(load[c, 1].sum())


def main():
    import market_share as ms
    tt = timetable()
    sp = speeds(tt)
    r = pd.read_csv(ms.RIDERS, dtype={"route": str, "period_code": str})
    real = float(r[(r.agency == "kcm") & (r.route == "C Line") & (r.period_code == "261")].avg_weekday_riders.iloc[0])
    W = {"main": (1.5, 1.5, 5.0), "clock": (1.0, 1.0, 0.0)}
    jobs = [(w, s, p) for p in ["peak", "midday", "pm", "evening", "early", "night"] for w in W.values() for s in ["base", *SCENARIOS]]
    with ProcessPoolExecutor(10) as ex:
        res = {j: x for j, *x in ex.map(task, jobs)}
    rows = []
    for label, w in W.items():
        board = sum(res[(w, "base", p)][4] for p in brt.PERIODS)
        scale = real / board  # the model's C Line riders to the real ones
        for s in SCENARIOS:
            hrs = new = 0.0
            for p in brt.PERIODS:
                g0, r0, total, transit, _ = res[(w, "base", p)]
                d = np.maximum(g0 - res[(w, s, p)][0], 0.0)
                assert (res[(w, s, p)][0] <= g0 + 1e-6).all()  # a better line cannot make a trip worse
                more = np.divide(transit * (total - transit), total, out=np.zeros_like(total), where=total > 0) * B_RIDE * d / np.maximum(r0, 5.0)
                hrs += float(((transit + more / 2) * d).sum()) / 60
                new += float(more.sum())
            bus = hours(tt, sp, *SCENARIOS[s]) - hours(tt, sp, None, 0)
            op = bus * COST_HOUR * DAYS / 1e6
            for how, k in (("scaled to real riders", scale), ("as modelled", 1.0)):
                ben = hrs * k * VALUE * DAYS / 1e6
                rows.append([s, label, how, round(k, 2), round(board * k), round(hrs * k, 1), round(new * k), round(sum(res[(w, s, p)][4] for p in brt.PERIODS) * k), round(bus, 1),
                             round(ben, 2), round(op, 2), round(ben / op, 2) if op > 0 else "", *(round((ben - op) * a, 1) for a in (ANNUITY(0.07), ANNUITY(0.031)))])
    out = pd.DataFrame(rows, columns=["scenario", "path_weights", "riders", "scale", "c_line_boardings_today", "rider_hours_saved_per_weekday", "new_transit_trips_per_weekday",
                                      "c_line_boardings_from_todays_trips", "bus_hours_change_per_weekday", "benefit_million_per_year", "operating_million_per_year", "benefit_over_operating",
                                      "capital_that_breaks_even_7pct_million", "capital_that_breaks_even_3.1pct_million"])
    out.to_csv(HERE / "cline_test.csv", index=False, lineterminator="\n")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
