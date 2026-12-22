"""Rider hours lost to slow running on every King County Metro route, leg by leg.

    python library/analysis/bus-delay-candidates/lost_time.py

Same measure as the C Line work (cline_package.py): minutes lost on a leg between two stops are the mean scheduled minutes in a
part of the day beyond the median for trips leaving 22:00 to 06:00, never below zero. Riders on board are counted riders (raw stop
files of the ridership dataset, 28 March to 28 August 2026) on trips in that part of the day. If a route has no late trips on a leg,
another Metro route's late trips on the same leg are used, else the leg's fastest part of the day (then the loss is understated;
share_no_late_trips_pct says how much of the route). Timetable for Wednesday 13 January 2027. Writes legs.csv in raw/ (not
committed: it holds rider counts by stop) and routes_lost_time.csv.
"""
import csv
import glob
import io
import math
import statistics
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
LIB = HERE.parents[1]
sys.path.insert(0, str(LIB / "analysis" / "ballard-link-alternatives"))
GTFS = LIB / "datasets" / "puget-sound-tract-travel-times" / "raw" / "gtfs_king_county_metro.zip"
STOPS = LIB / "datasets" / "puget-sound-bus-route-ridership-stb" / "raw" / "stops"
DAY, FREE = "20270113", (1320, 1800)
PERIODS = {"early": (300, 405), "peak": (405, 525), "midday": (525, 900), "pm": (900, 1110), "evening": (1110, 1320), "night": (1320, 1740)}
PARTS = {"AM": ["early", "peak"], "MID": ["midday"], "PM": ["pm"], "XEV": ["evening"], "XNT": ["night"]}
RAPID = {str(671 + i): f"{c} Line" for i, c in enumerate("ABCDEFGH")}


def minutes(t):
    h, m, s = map(int, t.split(":"))
    return h * 60 + m + s / 60


def timetable():
    z = zipfile.ZipFile(GTFS)
    rd = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig"))
    on = {r["service_id"] for r in rd("calendar.txt") if r["wednesday"] == "1" and r["start_date"] <= DAY <= r["end_date"]}
    for r in rd("calendar_dates.txt"):
        if r["date"] == DAY:
            (on.add if r["exception_type"] == "1" else on.discard)(r["service_id"])
    names = {r["route_id"]: r["route_short_name"] for r in rd("routes.txt")}
    trips = {r["trip_id"]: (names[r["route_id"]], r["direction_id"]) for r in rd("trips.txt") if r["service_id"] in on}
    at = {r["stop_id"]: (r["stop_name"], float(r["stop_lat"]), float(r["stop_lon"])) for r in rd("stops.txt")}
    st = defaultdict(list)
    for r in rd("stop_times.txt"):
        if r["trip_id"] in trips:
            st[r["trip_id"]].append((int(r["stop_sequence"]), r["stop_id"], minutes(r["arrival_time"]), minutes(r["departure_time"])))
    return trips, at, st


def main():
    trips, at, st = timetable()
    legs, free, shared, n = defaultdict(lambda: defaultdict(list)), defaultdict(list), defaultdict(list), defaultdict(int)
    for t, rows in st.items():
        rows.sort()
        route, way = trips[t]
        dep = rows[0][3]
        for a, b in zip(rows, rows[1:]):
            k, m = (a[1], b[1]), b[2] - a[3]
            n[(route, k)] += 1
            for p, (lo, hi) in PERIODS.items():
                if lo <= dep < hi:
                    legs[(route, way, k)][p].append(m)
            if FREE[0] <= dep < FREE[1] or dep < 360:
                free[(route, k)].append(m)
                shared[k].append(m)
    load = defaultdict(float)
    board = defaultdict(float)
    for f in glob.glob(str(STOPS / "kcm_*_261.csv")):
        code = Path(f).stem.split("_")[1]
        route = RAPID.get(code, code)
        d = pd.read_csv(f, dtype={"stopId": str})
        t = d.groupby(["timeOfDay", "direction"])[["dailyBoardings", "tripBoardings"]].sum()
        k = (t.dailyBoardings / t.tripBoardings.where(t.tripBoardings > 0)).fillna(0)
        for r in d.itertuples():
            load[(route, r.stopId, r.timeOfDay)] += r.departingLoad * k[(r.timeOfDay, r.direction)]
        board[route] += d.dailyBoardings.sum()
    nexts = defaultdict(float)
    for (route, way, (a, b)), v in legs.items():
        for p, x in v.items():
            nexts[(route, a, p)] += len(x)
    out = []
    for (route, way, k), v in legs.items():
        own = free.get((route, k)) or shared.get(k)
        base = statistics.median(own) if own else min(statistics.median(x) for x in v.values())
        (na, la, oa), (nb, lb, ob) = at[k[0]], at[k[1]]
        mi = 3958.8 * math.hypot(math.radians(lb - la), math.radians(ob - oa) * math.cos(math.radians(47.6)))
        for part, ps in PARTS.items():
            x = [m for p in ps for m in v.get(p, [])]
            if not x:
                continue
            share = len(x) / sum(nexts[(route, k[0], p)] for p in ps)
            lost = max(statistics.mean(x) - base, 0)
            out.append([route, way, k[0], k[1], na, nb, la, oa, lb, ob, mi, part, len(x), base, lost, load[(route, k[0], part)] * share, bool(own)])
    d = pd.DataFrame(out, columns=["route", "direction", "from_id", "to_id", "from_stop", "to_stop", "lat1", "lon1", "lat2", "lon2", "miles", "part", "trips", "light_traffic_min", "min_lost", "riders", "has_late_trips"])
    d["rider_hours_lost"] = d.riders * d.min_lost / 60
    d["bus_hours_lost"] = d.trips * d.min_lost / 60
    d["ride_hours"] = d.riders * (d.light_traffic_min + d.min_lost) / 60
    d["trip_miles"] = d.trips * d.miles
    d["bus_hours"] = d.trips * (d.light_traffic_min + d.min_lost) / 60
    d["no_late"] = (~d.has_late_trips) * d.ride_hours
    (HERE / "raw").mkdir(exist_ok=True)
    d.to_csv(HERE / "raw" / "legs.csv", index=False, lineterminator="\n")
    g = d.groupby("route")
    r = g[["rider_hours_lost", "bus_hours_lost", "ride_hours", "bus_hours", "trip_miles", "no_late"]].sum()
    r.insert(0, "weekday_riders", pd.Series(board))
    r["lost_share_of_ride_pct"] = 100 * r.rider_hours_lost / r.ride_hours
    r["mph"] = r.trip_miles / r.bus_hours
    r["share_no_late_trips_pct"] = 100 * r.no_late / r.ride_hours
    pm = d[d.part == "PM"].groupby(["route", "direction"]).apply(lambda x: (x.min_lost * x.trips).sum() / x.groupby("from_id").trips.sum().max(), include_groups=False)
    r["pm_minutes_lost_per_trip"] = pm.groupby("route").max()
    r = r.drop(columns=["no_late", "ride_hours", "trip_miles"]).round(1).sort_values("rider_hours_lost", ascending=False)
    r.to_csv(HERE / "routes_lost_time.csv", lineterminator="\n")
    print(r.head(45).to_string())
    print("total rider hours lost", r.rider_hours_lost.sum(), "routes", len(r))


if __name__ == "__main__":
    main()
