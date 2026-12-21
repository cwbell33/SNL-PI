"""A bus rapid transit alternative to Ballard Link: the RapidRide D Line upgraded with dedicated lanes and twice the trips.

Run from the repository folder, after the tract travel-time dataset's fetch.py (King County Metro's timetable feed):

    python library/analysis/ballard-link-alternatives/brt_scenario.py

The D Line already runs from Crown Hill through Ballard (15th Ave NW and NW Market St), Interbay (15th Ave W), Elliott Ave W,
Uptown and downtown on 3rd Ave. The scenario:
- Speed: between Market St and downtown, buses run all day at the speed they are scheduled at when traffic is lightest
  (trips leaving between 22:00 and 06:00), as dedicated lanes and signal priority would allow. For each part of the weekday,
  the change in riding time is that light-traffic time over the period's own (both directions together), from today's
  timetable (King County Metro, the Wednesday transit_assign.py uses). Written as transit_assign.py --speed-up files,
  lines/speed_brt_<period>.csv.
- Frequency: twice today's trips at every time of day (--more-service, trips_change 1.0), added to the 2046 network's own
  removals in lines/network_2046_removed_brt.csv.
- Network: everything else as the 2046 base with trains split by demand (network_2046.py's "brt" case).
Costs (brt_costs.csv):
- Capital: the length of the D Line from Market St to downtown, at the RapidRide G Line's cost per mile ($133.4 million for 2.3
  miles, FTA, 2021), as the high case, and half that as the low case (the D Line already has RapidRide stations and some
  lanes). New buses are left out, as Ballard Link's capital leaves out trains.
- Operating: the change in weekday bus hours (twice the trips, each shorter by the time saved) at King County Metro's cost per
  hour for directly operated bus in the latest year of the NTD cost-per-hour dataset (2025), over 250 weekdays.
"""
import csv
import io
import math
import statistics
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
LIB = HERE.parents[1]
GTFS = LIB / "datasets" / "puget-sound-tract-travel-times" / "raw" / "gtfs_king_county_metro.zip"
COST = LIB / "datasets" / "ntd-king-county-metro-cost-per-hour" / "cost_per_hour.csv"
DAY = "20270113"
PERIODS = {"early": (300, 405), "peak": (405, 525), "midday": (525, 900), "pm": (900, 1110), "evening": (1110, 1320), "night": (1320, 1740)}
FREE_FLOW = (22 * 60, 30 * 60)  # trips leaving 22:00 to 06:00
LAT = (47.59, 47.669)  # stretches between downtown and NW Market St
G_LINE = (133.4e6, 2.3)
TRIPS_CHANGE = 1.0


def m(t):
    h, mi, s = (int(x) for x in t.split(":"))
    return h * 60 + mi + s / 60


def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])))


def main():
    z = zipfile.ZipFile(GTFS)
    rd = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig"))
    on = {r["service_id"] for r in rd("calendar.txt") if r["wednesday"] == "1" and r["start_date"] <= DAY <= r["end_date"]}
    for r in rd("calendar_dates.txt"):
        if r["date"] == DAY:
            (on.add if r["exception_type"] == "1" else on.discard)(r["service_id"])
    rid = {r["route_id"] for r in rd("routes.txt") if r["route_short_name"] == "D Line"}
    trips = {r["trip_id"]: r["direction_id"] for r in rd("trips.txt") if r["route_id"] in rid and r["service_id"] in on}
    stops = {r["stop_id"]: (float(r["stop_lat"]), float(r["stop_lon"])) for r in rd("stops.txt")}
    st = defaultdict(list)
    for r in rd("stop_times.txt"):
        if r["trip_id"] in trips:
            st[r["trip_id"]].append(r)
    inside, total, length = [], [], {}
    for t, rows in st.items():
        rows.sort(key=lambda r: int(r["stop_sequence"]))
        dep0 = m(rows[0]["departure_time"])
        corridor = sum(m(b["arrival_time"]) - m(a["departure_time"]) for a, b in zip(rows[:-1], rows[1:])
                       if all(LAT[0] <= stops[x["stop_id"]][0] <= LAT[1] for x in (a, b)))
        dist = sum(km(stops[a["stop_id"]], stops[b["stop_id"]]) for a, b in zip(rows[:-1], rows[1:])
                   if all(LAT[0] <= stops[x["stop_id"]][0] <= LAT[1] for x in (a, b)))
        inside.append((trips[t], dep0, corridor))
        total.append((dep0, m(rows[-1]["arrival_time"]) - dep0, corridor))
        length[trips[t]] = max(length.get(trips[t], 0), dist)
    in_window = lambda d, lo, hi: lo <= d < hi or lo <= d + 1440 < hi
    ref = {d: statistics.median(c for dd, dep, c in inside if dd == d and in_window(dep, *FREE_FLOW)) for d in ("0", "1")}
    rows_out = []
    factor = {}
    for p, (lo, hi) in PERIODS.items():
        med = {d: statistics.median([c for dd, dep, c in inside if dd == d and in_window(dep, lo, hi)] or [ref[d]]) for d in ("0", "1")}
        f = (ref["0"] + ref["1"]) / (med["0"] + med["1"])
        factor[p] = min(f, 1.0)
        with open(HERE / "lines" / f"speed_brt_{p}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["agency", "route", "stretch", "lat_min", "lat_max", "ride_time_change"])
            w.writerow(["king_county_metro", "D Line", "NW Market St to downtown", LAT[0], LAT[1], round(factor[p] - 1, 4)])
        rows_out.append((p, round(med["0"], 1), round(med["1"], 1), round(ref["0"], 1), round(ref["1"], 1), round(factor[p] - 1, 4)))
    removed = list(csv.reader(open(HERE / "lines" / "network_2046_removed.csv", encoding="utf-8")))
    with open(HERE / "lines" / "network_2046_removed_brt.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerows(removed + [["king_county_metro", "D Line", TRIPS_CHANGE]])
    # weekday bus hours, today and with the scenario (each trip shortened by its period's saving on the corridor)
    def period_of(dep):
        return next((p for p, (lo, hi) in PERIODS.items() if in_window(dep, lo, hi)), "night")
    today = sum(d for _, d, _ in total) / 60
    brt = (1 + TRIPS_CHANGE) * sum(d - c * (1 - factor[period_of(dep)]) for dep, d, c in total) / 60
    cost = {r["mode"] + r["type_of_service"]: float(r["cost_per_hour"]) for r in csv.DictReader(open(COST, encoding="utf-8"))
            if r["year"] == max(x["year"] for x in csv.DictReader(open(COST, encoding="utf-8")))}
    per_hour = cost["MBDO"]
    miles = max(length.values()) / 1.609344
    per_mile = G_LINE[0] / G_LINE[1]
    with open(HERE / "brt_costs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["item", "value", "note"])
        w.writerow(["corridor_miles", round(miles, 2), "D Line, NW Market St to downtown, along its stops"])
        w.writerow(["capital_high_million", round(miles * per_mile / 1e6, 1), "RapidRide G Line cost per mile (FTA: $133.4 million, 2.3 miles)"])
        w.writerow(["capital_low_million", round(miles * per_mile / 2e6, 1), "half the G Line's cost per mile"])
        w.writerow(["weekday_bus_hours_today", round(today, 1), "D Line, whole route, Wednesday timetable"])
        w.writerow(["weekday_bus_hours_brt", round(brt, 1), "twice the trips, each shorter by the time saved on the corridor"])
        w.writerow(["cost_per_bus_hour", per_hour, "King County Metro, directly operated bus, NTD"])
        w.writerow(["operating_change_per_year_million", round((brt - today) * per_hour * 250 / 1e6, 2), "250 weekdays"])
    print("period, median minutes on the corridor each way, light-traffic minutes each way, ride time change")
    for r in rows_out:
        print(*r)
    print(f"corridor {miles:.2f} miles; weekday bus hours {today:.0f} -> {brt:.0f}; ${per_hour}/hour")
    print(open(HERE / "brt_costs.csv", encoding="utf-8").read())


if __name__ == "__main__":
    main()
