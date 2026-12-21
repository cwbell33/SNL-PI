"""Write the 2046 Sound Transit network without Ballard Link, for the transit map's transit_assign.py --add-lines.

Run from the repository folder, after the 2046 network dataset's locate_stations.py:

    python library/analysis/ballard-link-alternatives/network_2046.py

Writes lines/network_2046_base.csv (every Link and Stride line, station by station, with ride times and headways), one file per
Ballard Link case on that network (lines/network_2046_ballard*.csv; see CASES_2046) and lines/network_2046_removed.csv (today's
routes they replace, for --more-service). Prints each line's end-to-end minutes.

Ballard Link cases use the preferred alternative's stations and running times (build_lines.py's lines/preferred.csv): from SODO
the 1 Line takes the new tunnel through the International District/Chinatown, Midtown, Westlake and on to Ballard, while the 2
and 3 Lines keep today's tunnel.

Lines (2046 network dataset; second-tunnel dataset for the line structure):
- 1 Line: Tacoma Dome to Northgate, adding Graham Street. Without the new tunnel it turns at the Northgate pocket track (the
  second-tunnel report's Alternative 2 terminus).
- 2 Line: Downtown Redmond to Mariner.
- 3 Line: Alaska Junction to Everett Station by the new SODO station, without Avalon and without the provisional SR 99/Airport
  Road station.
- Stride S1, S2 and S3.
Sounder's N Line is taken off (the plan assumes it ends in 2033). Buses, the S Line and the T Line are left as they are today:
which buses the new lines would replace isn't in these documents, and the T Line's extension to Tacoma Community College has no
named stations yet.

Headways. Without the second tunnel three lines share the ventilation zones north of Westlake, limited to 20 trains an hour
without upgrades, so each line runs every 9 minutes at peak (the second-tunnel report's limit for three lines), every 10
minutes off-peak (the 2039 plan's off-peak headway), and at night as often as the 1 Line does today. Stride: every 10 minutes at
peak and 15 off-peak (the folios: "as often as 10" for S1 and S2, every 10 to 15 for S3), no service at night (S3 runs "17+
hours a day": assumed 5:00 to 22:00; the same assumed for S1 and S2).

Ride times. Between stations Link serves today: today's scheduled times (morning trips, median, averaged over the two directions).
New track, split between its stations by straight-line distance:
- Federal Way Downtown to Fife 14 minutes and Fife to Tacoma Dome 6 (Sound Transit: Federal Way to Tacoma Dome 20, Fife to Tacoma
  Dome 6);
- Lynnwood City Center to Everett Station 33 minutes (Sound Transit);
- SODO to Alaska Junction: 3.9 miles at Tacoma Dome Link's 8.5 miles in 20 minutes (no West Seattle time is published);
- Columbia City to Othello: today's time, now with Graham Street between. This leaves out the extra stop's dwell: from Graham
  Street we get 17 minutes to Westlake and 15 to the airport, against Sound Transit's 18 to downtown and 18 to the airport.
Stride: S3 takes the folio's 34.5 minutes from Shoreline South/148th to downtown Bothell (taken as UW Bothell/Cascadia College),
and on to the Bothell/Woodinville Transit Center at the same speed. S1 and S2 have no published times, so they take today's
ST Express times on the same corridors: the 560 for S1 (Kennydale freeway station for NE 44th, SeaTac Station for Tukwila
International Blvd) and the 535 for S2. The 535 detours to UW Bothell, so S2 is probably a few minutes faster than this.
Stations not yet placed (S3's 104th Ave NE and Beardslee Blvd) are left out; their time stays in the line's total.
"""
import csv
import datetime as dt
import io
import math
import re
import statistics
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
LIB = HERE.parents[1]
NET = LIB / "datasets" / "sound-transit-2046-network"
GTFS = LIB / "datasets" / "puget-sound-tract-travel-times" / "raw"
LINK_ROUTES = {"100479": "1 Line", "2LINE": "2 Line"}
DATE = dt.date(2027, 1, 13)  # transit_assign.py's DATE
MORNING = (6 * 60 + 45, 8 * 60 + 45)
NIGHT = (22 * 60, 29 * 60)
LINK_HW = {"peak": 9.0, "offpeak": 10.0}
STRIDE_HW = {"peak": 10.0, "offpeak": 15.0}
TDLE = {"to_fife": 14.0, "fife_to_tacoma_dome": 6.0}
EVERETT_MIN = 33.0
WEST_SEATTLE_MIN = 3.9 * 20.0 / 8.5
S3_MIN = 34.5

ONE = ["Tacoma Dome", "East Tacoma/Portland Avenue", "Fife", "South Federal Way", "Federal Way Downtown", "Star Lake",
       "Kent Des Moines", "Angle Lake", "SeaTac/Airport", "Tukwila Int'l Blvd", "Rainier Beach", "Othello", "Graham Street",
       "Columbia City", "Mount Baker", "Beacon Hill", "SODO", "Stadium", "Int'l Dist/Chinatown", "Pioneer Square", "Symphony",
       "Westlake", "Capitol Hill", "Univ of Washington", "U District", "Roosevelt", "Northgate"]
NORTH = ["Northgate", "Pinehurst", "Shoreline South/148th", "Shoreline North/185th", "Mountlake Terrace", "Lynnwood City Center"]
TRUNK = ONE[ONE.index("Int'l Dist/Chinatown"):]
TWO = (["Downtown Redmond", "Marymoor Village", "Redmond Technology", "Overlake Village", "BelRed", "Spring District",
        "Wilburton", "Bellevue Downtown", "East Main", "South Bellevue", "Mercer Island", "Judkins Park"] + TRUNK + NORTH[1:]
       + ["West Alderwood", "Ash Way", "Mariner"])
THREE = (["Alaska Junction", "Delridge"] + ONE[ONE.index("SODO"):] + NORTH[1:]
         + ["West Alderwood", "Ash Way", "Mariner", "SW Everett Industrial Center", "SR 526/Evergreen", "Everett Station"])
REMOVED = [("sound_transit", "1 Line"), ("sound_transit", "2 Line"), ("sound_transit", "N Line"), ("sound_transit", "Shuttle")]
BALLARD_CASE = "preferred.csv"
# Networks written: the base without Ballard Link, and Ballard Link cases on it (the preferred alternative's stations).
CASES_2046 = {
    "base": {"peak": 9.0},
    # Sound Transit's plan with the second tunnel: the 1 Line runs through it to Ballard, and with two lines left in today's tunnel
    # each line can run every 6 minutes (the August 2025 deck's 2039 plan).
    "ballard": {"peak": 6.0, "ballard_to": "Ballard (IBB-2b)"},
    # The same lines every 9 minutes, as in the base: what the line adds without the extra trains the tunnel allows.
    "ballard_9min": {"peak": 9.0, "ballard_to": "Ballard (IBB-2b)"},
    # The funded first segment, to Seattle Center, every 6 minutes.
    "ballard_seattle_center": {"peak": 6.0, "ballard_to": "Seattle Center (DT-3a)"},
    # A stub from a new Westlake station to Ballard every 6 minutes, without the second tunnel downtown (the second-tunnel
    # report's Alternative 2): the other three lines stay at every 9 minutes and the 1 Line turns at Northgate.
    "ballard_stub": {"peak": 9.0, "stub_from": "Westlake (DT-3a)", "stub_peak": 6.0},
    # No Ballard Link, with the 20 trains an hour north of Westlake split by demand: the 1 Line every 6 minutes (the most Rainier
    # Valley allows), the 2 and 3 Lines every 12 (the second-tunnel analysis's plan G2). The even split above overfills the 1
    # Line south of SODO.
    "base_split": {"peak": 9.0, "line_peak": {"1 Line": 6.0, "2 Line": 12.0, "3 Line": 12.0}},
    # Bus rapid transit instead of Ballard Link: the base with trains split by demand, plus a faster and twice as frequent
    # RapidRide D Line (brt_scenario.py writes its --speed-up and --more-service files).
    "brt": {"peak": 9.0, "line_peak": {"1 Line": 6.0, "2 Line": 12.0, "3 Line": 12.0}},
    # The stub with the same split (plan G2).
    "ballard_stub_split": {"peak": 9.0, "line_peak": {"1 Line": 6.0, "2 Line": 12.0, "3 Line": 12.0},
                           "stub_from": "Westlake (DT-3a)", "stub_peak": 6.0},
    # The lowest-cost whole line in the Draft EIS: Denny and South Lake Union merged into one station (DT-4, build_lines.py's
    # lines/DT-4.csv), otherwise as "ballard".
    "ballard_dt4": {"peak": 6.0, "ballard_to": "Ballard (IBB-2b)", "ble": "DT-4.csv"},
}


def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])))


def minutes(t):
    h, m, s = (int(x) for x in t.split(":"))
    return h * 60 + m + s / 60


def gtfs(feed):
    z = zipfile.ZipFile(GTFS / f"gtfs_{feed}.zip")
    return lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig")))


def active(rd):
    """Service ids running on DATE (the Wednesday transit_assign.py builds its network for)."""
    day, ids = DATE.strftime("%Y%m%d"), set()
    try:
        for r in rd("calendar.txt"):
            if r["wednesday"] == "1" and r["start_date"] <= day <= r["end_date"]:
                ids.add(r["service_id"])
    except KeyError:
        pass
    try:
        for r in rd("calendar_dates.txt"):
            if r["date"] == day:
                (ids.add if r["exception_type"] == "1" else ids.discard)(r["service_id"])
    except KeyError:
        pass
    return ids


def trips_of(rd, route_ids):
    """Stop names and arrival and departure minutes of each trip of these routes running on DATE, in order, with the route id
    and direction."""
    stops = {r["stop_id"]: r for r in rd("stops.txt")}
    on = active(rd)
    trips = {r["trip_id"]: (r["route_id"], r["direction_id"]) for r in rd("trips.txt")
             if r["route_id"] in route_ids and r["service_id"] in on}
    st = defaultdict(list)
    for r in rd("stop_times.txt"):
        if r["trip_id"] in trips:
            st[r["trip_id"]].append(r)
    out = []
    for t, rs in st.items():
        rs.sort(key=lambda r: int(r["stop_sequence"]))
        out.append((trips[t], [stops[r["stop_id"]]["stop_name"] for r in rs],
                    [minutes(r["arrival_time"] or r["departure_time"]) for r in rs],
                    [minutes(r["departure_time"] or r["arrival_time"]) for r in rs]))
    return out, stops


def between(trips, a, b):
    """Median morning minutes from a stop matching a to the next matching b, in each direction, averaged over the two."""
    by_dir = defaultdict(list)
    for (_, d), names, arr, dep in trips:
        if not MORNING[0] <= dep[0] < MORNING[1]:
            continue
        ia = [i for i, n in enumerate(names) if re.search(a, n)]
        ib = [i for i, n in enumerate(names) if re.search(b, n)]
        if ia and ib:
            i, j = ia[0], ib[0]
            by_dir[d].append(arr[j] - dep[i] if i < j else arr[i] - dep[j])
    if len(by_dir) < 2:
        raise SystemExit(f"no trips both ways between {a} and {b}")
    return statistics.mean(statistics.median(v) for v in by_dir.values())


def split(total, pts):
    """Spread total minutes over the legs between pts by straight-line distance."""
    d = [km(p, q) for p, q in zip(pts[:-1], pts[1:])]
    return [total * x / sum(d) for x in d]


def main():
    link, st_stops = trips_of(gtfs("sound_transit"), set(LINK_ROUTES))
    where = {}  # station -> (lat, lon)
    for name in {n for _, ns, _, _ in link for n in ns}:
        pts = [(float(s["stop_lat"]), float(s["stop_lon"])) for s in st_stops.values() if s["stop_name"] == name]
        where[name] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    pair = defaultdict(lambda: defaultdict(list))  # (a, b) as an unordered pair -> direction -> rides
    for (_, d), names, arr, dep in link:
        if MORNING[0] <= dep[0] < MORNING[1]:
            for i in range(len(names) - 1):
                pair[frozenset(names[i:i + 2])][d].append(arr[i + 1] - dep[i])
    ride_today = {k: statistics.mean(statistics.median(v) for v in dd.values()) for k, dd in pair.items()}
    # Night headway: the 1 Line's trips starting 22:00 to 05:00 today, per direction.
    night = defaultdict(int)
    for (rid, d), names, arr, dep in link:
        if rid == "100479" and NIGHT[0] <= dep[0] < NIGHT[1]:
            night[d] += 1
    link_night = (NIGHT[1] - NIGHT[0]) / statistics.mean(night.values())

    with open(NET / "stations_located.csv", newline="", encoding="utf-8") as f:
        located = list(csv.DictReader(f))
    for r in located:
        if r["lat"] and not r["project"].startswith("Stride"):
            where.setdefault(r["station"], (float(r["lat"]), float(r["lon"])))  # today's stations keep their timetable position
    stride = defaultdict(list)
    for r in located:
        if r["project"].startswith("Stride") and r["lat"]:
            stride[r["project"].split()[-1]].append((int(r["order"]), r["station"], (float(r["lat"]), float(r["lon"]))))

    def link_line(names):
        """Ride time for each leg: today's where Link runs now, else the leg's share of its new segment's minutes."""
        rides = [None]
        for a, b in zip(names[:-1], names[1:]):
            if frozenset((a, b)) in ride_today:
                rides.append(ride_today[frozenset((a, b))])
                continue
            for seg, total in segments.items():
                if a in seg and b in seg and abs(seg.index(a) - seg.index(b)) == 1:
                    rides.append(split(total, [where[n] for n in seg])[min(seg.index(a), seg.index(b))])
                    break
            else:
                raise SystemExit(f"no ride time for {a} to {b}")
        return rides

    segments = {
        ("Federal Way Downtown", "South Federal Way", "Fife"): TDLE["to_fife"],
        ("Fife", "East Tacoma/Portland Avenue", "Tacoma Dome"): TDLE["fife_to_tacoma_dome"],
        ("Lynnwood City Center", "West Alderwood", "Ash Way", "Mariner", "SW Everett Industrial Center", "SR 526/Evergreen",
         "Everett Station"): EVERETT_MIN,
        ("SODO", "Delridge", "Alaska Junction"): WEST_SEATTLE_MIN,
        ("Columbia City", "Graham Street", "Othello"): ride_today[frozenset(("Columbia City", "Othello"))],
    }
    def emit(target, line, agency, rtype, names, pts, rides, hw, extras=None):
        for k, (n, p, t) in enumerate(zip(names, pts, rides)):
            x = (extras or {}).get(n, {})
            target.append({"line": line, "agency": agency, "route_type": rtype, "order": k + 1, "station": n,
                           "lat": f"{p[0]:.6f}", "lon": f"{p[1]:.6f}", "ride_from_prev_min": "" if t is None else f"{t:.2f}",
                           "peak_headway_min": hw["peak"], "offpeak_headway_min": hw["offpeak"],
                           "night_headway_min": "" if hw.get("night") is None else f"{hw['night']:.1f}",
                           "extra_access_min": x.get("extra_access_min", ""), "transfer_to": x.get("transfer_to", ""),
                           "transfer_extra_min": x.get("transfer_extra_min", "")})

    # Stride: today's ST Express times on the same corridors.
    stride_rows = []
    ct, _ = trips_of(gtfs("community_transit"), {r["route_id"] for r in gtfs("community_transit")("routes.txt")
                                                  if r["route_short_name"] == "535"})
    pt, _ = trips_of(gtfs("pierce_transit"), {r["route_id"] for r in gtfs("pierce_transit")("routes.txt")
                                               if r["route_short_name"] == "560"})
    s1 = sorted(stride["S1"])
    p1 = [p for _, _, p in s1]
    t1 = [None, between(pt, "^Bellevue TC", "^Kennydale"), between(pt, "^Kennydale", "^Renton TC"),
          between(pt, "^Renton TC", "^SeaTac Station"), between(pt, "^SeaTac Station", "^Burien TC")]
    emit(stride_rows, "Stride S1", "sound_transit", 3, [n for _, n, _ in s1], p1, t1, STRIDE_HW)
    s2 = sorted(stride["S2"])
    p2 = [p for _, _, p in s2]
    t2 = ([None, between(ct, "^Lynnwood City Center", "^Canyon Park")]
          + split(between(ct, "^Canyon Park", "^Brickyard"), p2[1:4])
          + [between(ct, "^Brickyard", "^Totem Lake")]
          + split(between(ct, "^Totem Lake", "^Bellevue Transit Center"), p2[4:7]))
    emit(stride_rows, "Stride S2", "sound_transit", 3, [n for _, n, _ in s2], p2, t2, STRIDE_HW)
    s3 = sorted(stride["S3"])
    p3 = [p for _, _, p in s3]
    names3 = [n for _, n, _ in s3]
    u = names3.index("UW Bothell/Cascadia College")
    legs = split(S3_MIN, p3[:u + 1])
    speed = sum(km(p, q) for p, q in zip(p3[:u], p3[1:u + 1])) / S3_MIN
    t3 = [None] + legs + [km(p, q) / speed for p, q in zip(p3[u:-1], p3[u + 1:])]
    emit(stride_rows, "Stride S3", "sound_transit", 3, names3, p3, t3, STRIDE_HW)

    # Ballard Link: the preferred alternative's new stations and running times (build_lines.py), from SODO, unless the case
    # names another alternative's file ("ble").
    def ballard_line(name):
        with open(HERE / "lines" / name, newline="", encoding="utf-8") as f:
            ble = list(csv.DictReader(f))
        return (ble, [r["station"] for r in ble], {r["station"]: (float(r["lat"]), float(r["lon"])) for r in ble},
                {r["station"]: r for r in ble})

    def network(case):
        """Rows for one network: the no-Ballard base, or a Ballard case (CASES_2046)."""
        c = CASES_2046[case]
        ble, ble_names, ble_pts, ble_extra = ballard_line(c.get("ble", BALLARD_CASE))
        hw = dict(LINK_HW, peak=c["peak"], night=link_night)
        hw_of = lambda line: dict(hw, peak=c.get("line_peak", {}).get(line, c["peak"]))
        rows = []
        one = ONE
        if c.get("ballard_to"):  # the 1 Line leaves the old route at SODO for the new tunnel
            new = ble_names[:ble_names.index(c["ballard_to"]) + 1]
            one = ONE[:ONE.index("SODO") + 1]
            rides = link_line(one) + [float(r["ride_from_prev_min"]) for r in ble[:len(new)]]
            pts = [where[n] for n in one] + [ble_pts[n] for n in new]
            emit(rows, "1 Line", "sound_transit", 0, one + new, pts, rides, hw_of("1 Line"), ble_extra)
        else:
            emit(rows, "1 Line", "sound_transit", 0, one, [where[n] for n in one], link_line(one), hw_of("1 Line"))
        for line, names in (("2 Line", TWO), ("3 Line", THREE)):
            emit(rows, line, "sound_transit", 0, names, [where[n] for n in names], link_line(names), hw_of(line))
        if c.get("stub_from"):  # a line on its own between a new Westlake station and Ballard
            new = ble_names[ble_names.index(c["stub_from"]):]
            rides = [None] + [float(r["ride_from_prev_min"]) for r in ble[ble_names.index(c["stub_from"]) + 1:]]
            emit(rows, "5 Line", "sound_transit", 0, new, [ble_pts[n] for n in new], rides,
                 dict(LINK_HW, peak=c["stub_peak"], night=link_night), ble_extra)
        return rows + stride_rows

    out = HERE / "lines"
    for case in CASES_2046:
        rows = network(case)
        with open(out / f"network_2046_{case}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(case)
        for line in dict.fromkeys(r["line"] for r in rows):
            rs = [r for r in rows if r["line"] == line]
            tot = sum(float(r["ride_from_prev_min"]) for r in rs[1:])
            print(f"  {line:10s} {rs[0]['station']} to {rs[-1]['station']}: {len(rs)} stations, {tot:.1f} min, every "
                  f"{rs[0]['peak_headway_min']} at peak, night {rs[0]['night_headway_min'] or 'none'}")
    with open(out / "network_2046_removed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["agency", "route", "trips_change"])
        w.writerows([a, r, -1] for a, r in REMOVED)


if __name__ == "__main__":
    main()
