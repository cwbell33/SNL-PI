"""Route every transit commute between census tracts over the region's bus, rail and ferry
network, and count morning commuters on each line between stops.

Needs Python 3.9+, numpy, pandas, scipy and pyproj. Run from the repository folder,
after the fetch scripts of the LODES, travel-mode and travel-time datasets:

    python library/maps/puget-sound-commute-transit-routes/transit_assign.py

Demand: observed 2024 home-to-work flows between different tracts (LODES), times the
home tract's share of workers who take public transportation (ACS 2020-2024, B08301).

Network (frequency-based, built from the agencies' timetables in the travel-time
dataset's raw/ folder, for Wednesday 13 January 2027):
- each route pattern (route, direction, sequence of stops) with trips leaving its first
  stop between 6:45 and 8:45 a.m.; headway = 120 minutes / those trips;
- riding: the median scheduled time between consecutive stops;
- boarding: waiting half the headway (capped at WAIT_CAP minutes);
- walking: from each tract's point to stops within ACCESS_KM, from stops to the work
  tract's point, and between stops within TRANSFER_KM, at WALK_KMH along a path
  DETOUR times the straight line.
Each commuter takes the quickest path (all-or-nothing). This is the shortest-path form
of frequency-based transit assignment; the "optimal strategies" model of Spiess and
Florian (1989) is the standard fuller version, which splits riders among routes with
common stops.

Writes into raw/ next to this file (not committed, because it is derived from the
agencies' feeds; see the README):
- ride_loads.csv: riders on each route pattern between consecutive stops;
- stop_boardings.csv: riders boarding each route at each stop, split by how they reached it (walking from the start,
  from a park-and-ride lot, or off a bus, a train or another route), for checks against agencies' station counts;
- stops.csv: stop locations;
- graph_times.csv: quickest transit time between every pair of tracts on this network.
And (committed): route_totals.csv, riders boarding and passenger-km by route;
(with --demand and --tag, the demand comes from a file and these outputs get the tag);
time_check.csv, this network's times against the r5py transit times; and
demand_summary.csv, how many transit commuters were routed. With --skims, also
raw/transit_skims<tag>.csv (see SKIM_FIELDS). --speed-up FILE makes chosen stretches of a route faster
(a scenario, such as scenarios/route48_bus_lanes.csv); --more-service FILE adds a share of trips to routes (agency, route,
trips_change), so shorter waits, and prints the revenue hours added in the morning window.
--new-line FILE adds a rail line as a branch of an existing one (new_line; used for the Ballard Link alternatives) and
writes new_line_stations<tag>.csv, morning commuters boarding and leaving at each of its stations. --add-lines FILE adds whole
lines run both ways, for a future network (add_lines; used for the 2046 Sound Transit network).

Driving to transit (park-and-ride): if the road map's raw/lot_skims.npz exists (equilibrium.py
--skims, after the park-and-ride dataset's fetch.py), each of PSRC's park-and-ride lots joins the
network, with a walk to stops within LOT_WALK_KM. A trip by car to transit drives from the home
tract to a lot (7-8 a.m. congested minutes from lot_skims.npz) and takes the quickest transit trip
from there, with at least one boarding. Each pair of tracts uses its quickest such trip among the
lots whose drive is at most DRIVE_SHARE_MAX of the congested drive to work (car_skims.npz), so no
one drives most of the way and parks beside work. With --skims, these trips go to
raw/pnr_skims<tag>.csv (SKIM_FIELDS, with drive_min, and the lot used). With --demand, a pnr_riders
column is routed through them, and the riders parking at each lot go to pnr_lot_use<tag>.csv,
next to PSRC's 2025 counts of cars parked there.
"""
import csv
import datetime as dt
import io
import math
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE.parent.parent / "datasets"
FEEDS = DATA / "puget-sound-tract-travel-times"
FLOWS = DATA / "puget-sound-commute-flows-lodes" / "raw" / "tract_flows_full_2024.csv"
TRACTS = DATA / "puget-sound-commute-flows-lodes" / "tracts.csv"
MODES = DATA / "puget-sound-tract-commute-modes" / "raw" / "commute_modes_full.csv"
R5 = FEEDS / "raw" / "travel_times.csv"
DATE = dt.date(2027, 1, 13)  # a Wednesday inside every feed's service dates (feeds.csv)
WINDOW = (6 * 60 + 45, 8 * 60 + 45)  # first-stop departures counted, minutes after midnight
WAIT_CAP = 30.0
STOP_NAMES = {}  # stop key -> stop_name, filled by load_feeds (for --keep-stops)
# Other times of day, in minutes after midnight of the service day (GTFS times run past 24:00 for late trips): the trips
# at each stop in these periods give the off-peak and night frequencies. Night is 22:00 to 05:00 (late trips of this
# service day, plus the early ones before 05:00).
# Bands for the route table (route_headways.csv) that PERIODS does not cover; counted after PERIODS in each stop's list.
EXTRA_BANDS = {"early": (5 * 60, 6 * 60 + 45), "peak": WINDOW, "midday_full": (8 * 60 + 45, 15 * 60)}
PERIODS = {"midday": (9 * 60, 15 * 60), "pm": (15 * 60, 18 * 60 + 30), "evening": (18 * 60 + 30, 22 * 60),
           "night": (22 * 60, 29 * 60)}
WALK_KMH, DETOUR = 3.6, 1.25  # r5py's default walking speed; the detour factor is our assumption
ACCESS_KM, TRANSFER_KM = 1.2, 0.3
LOT_WALK_KM = 0.4  # assumption (TODO source): longest walk from a park-and-ride lot to a stop
LOTS = DATA / "psrc-park-and-ride-lots" / "raw" / "park_and_ride_lots.csv"
LOT_SKIMS = HERE.parent / "puget-sound-commute-road-volumes" / "raw" / "lot_skims.npz"
CAR_SKIMS = HERE.parent / "puget-sound-commute-road-volumes" / "raw" / "car_skims.npz"
DRIVE_SHARE_MAX = 0.5  # assumption (TODO source): the drive to the lot is at most this share of the drive to work
LOT_YEAR = "2025"
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


def walk_min(km):
    return km * DETOUR / WALK_KMH * 60


def minutes(t):
    h, m, s = (int(x) for x in t.split(":"))
    return h * 60 + m + s / 60


def read(z, name):
    with zipfile.ZipFile(z) as f:
        if name not in f.namelist():
            return pd.DataFrame()
        return pd.read_csv(io.TextIOWrapper(f.open(name), encoding="utf-8-sig"), dtype=str)


def active_services(z, date=None):
    date = date or DATE
    on = set()
    cal = read(z, "calendar.txt")
    day = date.strftime("%A").lower()
    ymd = date.strftime("%Y%m%d")
    for r in cal.itertuples():
        if getattr(r, day) == "1" and r.start_date <= ymd <= r.end_date:
            on.add(r.service_id)
    for r in read(z, "calendar_dates.txt").itertuples():
        if r.date == ymd:
            (on.add if r.exception_type == "1" else on.discard)(r.service_id)
    return on


def load_feeds():
    """Route patterns with headway and ride times; stop coordinates; route names."""
    feeds = pd.read_csv(FEEDS / "feeds.csv")
    stops, routes, patterns = {}, {}, []
    service = defaultdict(lambda: [0.0] * (len(PERIODS) + len(EXTRA_BANDS)))  # (route, direction, stop) -> departures in each period
    route_hours = defaultdict(float)  # route -> scheduled revenue hours over the whole weekday (first departure to last arrival)
    for f in feeds[feeds.source != "osm"].itertuples():
        z = FEEDS / "raw" / f.file
        key = f.source
        for r in read(z, "stops.txt").itertuples():
            if pd.notna(r.stop_lat):
                stops[f"{key}:{r.stop_id}"] = (float(r.stop_lat), float(r.stop_lon))
                STOP_NAMES[f"{key}:{r.stop_id}"] = str(r.stop_name)
        for r in read(z, "routes.txt").itertuples():
            name = r.route_short_name if isinstance(r.route_short_name, str) else r.route_long_name
            routes[f"{key}:{r.route_id}"] = {"agency": key, "route": str(name), "type": int(r.route_type)}
        trips = read(z, "trips.txt")
        # An archive may start later for some agencies: a service_date column in feeds.csv sets that feed's own Wednesday.
        sd = getattr(f, "service_date", None)
        feed_date = dt.date.fromisoformat(sd) if isinstance(sd, str) and sd else None
        trips = trips[trips.service_id.isin(active_services(z, feed_date))]
        if "direction_id" not in trips:
            trips["direction_id"] = "0"
        st = read(z, "stop_times.txt")[["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"]]
        st = st[st.trip_id.isin(set(trips.trip_id))].dropna(subset=["departure_time"])
        st["seq"] = st.stop_sequence.astype(int)
        st["arr"] = st.arrival_time.fillna(st.departure_time).map(minutes)
        st["dep"] = st.departure_time.map(minutes)
        st = st.sort_values(["trip_id", "seq"])
        info = trips.set_index("trip_id")[["route_id", "direction_id"]]
        # Departures by route, direction and stop in each period of the whole service day.
        m = st.dep.to_numpy()
        for j, (lo, hi) in enumerate(list(PERIODS.values()) + list(EXTRA_BANDS.values())):
            inside = ((m >= lo) & (m < hi)) | ((m < 5 * 60) if lo == 22 * 60 else False)
            cnt = (st[inside].assign(route=lambda x: x.trip_id.map(info.route_id), dr=lambda x: x.trip_id.map(info.direction_id))
                   .groupby(["route", "dr", "stop_id"]).size())
            for (route_id, dr, stop_id), n in cnt.items():
                service[(f"{key}:{route_id}", dr, f"{key}:{stop_id}")][j] += n
        span = st.groupby("trip_id").agg(d0=("dep", "min"), a1=("arr", "max"))
        for route_id, h in ((span.a1 - span.d0) / 60).groupby(span.index.map(info.route_id)).sum().items():
            route_hours[f"{key}:{route_id}"] += float(h)
        groups = defaultdict(list)  # (route, direction, stop sequence) -> [(arr, dep) arrays]
        for trip, g in st.groupby("trip_id", sort=False):
            if len(g) < 2 or not WINDOW[0] <= g.dep.iloc[0] < WINDOW[1]:
                continue
            route, direction = info.loc[trip]
            pat = (f"{key}:{route}", direction, tuple(f"{key}:{s}" for s in g.stop_id))
            groups[pat].append((g.arr.to_numpy(), g.dep.to_numpy()))
        for (route, direction, seq), runs in groups.items():
            arr = np.array([r[0] for r in runs])
            dep = np.array([r[1] for r in runs])
            ride = np.maximum(np.median(arr[:, 1:] - dep[:, :-1], axis=0), 0.2)
            patterns.append({"route": route, "dir": direction, "stops": seq, "ride": ride,
                             "headway": (WINDOW[1] - WINDOW[0]) / len(runs)})
        print(f"{key}: {len(groups)} patterns")
    return stops, routes, patterns, dict(service), dict(route_hours)


SKIM_FIELDS = ["ride_min", "wait_min", "walk_min", "boardings", "rail_min", "late_min", "crowded_min", "mean_late_min",
               "drive_min", "wait_first_min", "wait_transfer_min", "wait_midday_min", "wait_pm_min",
               "wait_evening_min", "wait_night_min", "wait_offpeak_weakest_min"]  # wait_first/transfer split wait_min (first boarding, later ones); the last four are
# the waiting the same trip would have at midday, in the PM peak, in the evening and at night (wait_offpeak_weakest_min: the
# mean of those four at the boarding where it is longest, the trip's weakest link): half the headway at each boarding (WAIT_CAP where there is no service)
# Assumption (TODO source): a Metro trip counted late (more than 5 minutes behind schedule) is on average this
# many minutes late. Expected lateness of a leg = the route's share of trips late x this.
LATE_WHEN_LATE_MIN = 8.0
RAIL_TYPES = {0, 1, 2, 12}
METRO_RELIABILITY = (HERE.parent.parent / "datasets" / "king-county-metro-route-ridership" /
                     "metro_route_reliability.csv")


def skim_attributes(kind, ew, pat_of, pos_of, patterns, routes, late_change=None, service=None):
    """Per edge: minutes riding, waiting, walking; boardings; rail minutes; expected minutes late
    (riding minutes x Metro's weekday share of trips late, Metro routes only); crowded minutes; and
    mean lateness, the expected minutes late on arrival of each Metro leg (added at boarding: the
    route's share of weekday trips late x LATE_WHEN_LATE_MIN; RapidRide's share is of trips off their
    headway). late_change scales a route's share late (scenarios)."""
    late_change = late_change or {}
    late = {}
    if METRO_RELIABILITY.exists():
        for r in csv.DictReader(open(METRO_RELIABILITY, newline="", encoding="utf-8")):
            if r["weekday_pct_late"]:
                late[r["route"]] = float(r["weekday_pct_late"]) / 100
    crowded = set()
    cpath = RAW / "crowded_stretches.csv"
    if cpath.exists():
        crowded = {(r["from_stop"], r["to_stop"]) for r in csv.DictReader(open(cpath, newline="", encoding="utf-8"))}
    n = len(kind)
    a = np.zeros((len(SKIM_FIELDS), n))
    ride = kind == 4
    a[0, ride] = ew[ride]
    a[1, kind == 3] = ew[kind == 3]
    walk = (kind == 0) | (kind == 1) | (kind == 2) | (kind == 7)  # 7: lot to stop
    a[2, walk] = ew[walk]
    a[3, kind == 3] = 1
    service = service or {}
    for e in np.flatnonzero(kind == 3):
        p = patterns[pat_of[e]]
        counts = service.get((p["route"], p["dir"], p["stops"][pos_of[e]]), [0.0] * (len(PERIODS) + len(EXTRA_BANDS)))
        for j, (lo, hi) in enumerate(PERIODS.values()):
            n = counts[j]
            a[11 + j, e] = min((hi - lo) / n / 2, WAIT_CAP) if n > 0 else WAIT_CAP
        a[15, e] = a[11:15, e].mean()
        info = routes.get(patterns[pat_of[e]]["route"], {"agency": "", "route": ""})
        if info["agency"] == "king_county_metro" and info["route"] in late:
            share = late[info["route"]] * (1 + late_change.get(info["route"], 0.0))
            a[7, e] = share * LATE_WHEN_LATE_MIN
    for e in np.flatnonzero(ride):
        p = patterns[pat_of[e]]
        info = routes.get(p["route"], {"agency": "", "route": "", "type": 3})
        if info["type"] in RAIL_TYPES:
            a[4, e] = ew[e]
        if info["agency"] == "king_county_metro" and info["route"] in late:
            a[5, e] = ew[e] * late[info["route"]]
        k = pos_of[e]
        if (p["stops"][k], p["stops"][k + 1]) in crowded:
            a[6, e] = ew[e]
    return a


def skim_origin(src, o, dist, pred, DN, T, nxt, keys, attrs):
    """Walk back from every reachable work tract at once (from start node src, home tract o), adding up
    each trip's parts. Returns each trip's clock minutes (riding, waiting and walking), not the path cost
    used to choose it, and splits waiting into the first boarding's and the later ones' (transfers)."""
    dests = np.flatnonzero(np.isfinite(dist[DN:DN + T]))
    dests = dests[dests != o]
    sums = np.zeros((attrs.shape[0], T))
    first_wait = np.zeros(T)
    weakest = np.zeros(T)
    cur, who = DN + dests, dests.copy()
    while len(cur):
        p = pred[cur]
        e = np.searchsorted(keys, p.astype(np.int64) * nxt + cur)
        for k in range(attrs.shape[0]):
            np.add.at(sums[k], who, attrs[k, e])
        board = attrs[3, e] == 1
        first_wait[who[board]] = attrs[1, e[board]]  # walking back from the end, the last boarding seen is the first
        np.maximum.at(weakest, who[board], attrs[15, e[board]])
        more = p != src
        cur, who = p[more], who[more]
    sums[9], sums[10], sums[15] = first_wait, sums[1] - first_wait, weakest
    return [(int(d), float(sums[0, d] + sums[1, d] + sums[2, d]), sums[:, d]) for d in dests]


def speed_up(path, stops, routes, patterns):
    """Scenario: faster scheduled riding on stretches of a route (for example a new bus lane)."""
    rules = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    # Optional: relative change in a route's share of trips late (same on every row of the route).
    late_change = {r["route"]: float(r["late_share_change"]) for r in rules if r.get("late_share_change")}
    for p in patterns:
        info = routes[p["route"]]
        lat = [stops[s][0] for s in p["stops"]]
        before = float(p["ride"].sum())
        for r in rules:
            if info["agency"] != r["agency"] or info["route"] != r["route"]:
                continue
            lo, hi, f = float(r["lat_min"]), float(r["lat_max"]), 1 + float(r["ride_time_change"])
            for k in range(len(p["stops"]) - 1):
                if lo <= lat[k] <= hi and lo <= lat[k + 1] <= hi:
                    p["ride"][k] *= f
        if p["ride"].sum() < before:
            print(f"Speed-up: {info['route']} direction {p['dir']}, {len(p['stops'])} stops: {before:.1f} -> "
                  f"{p['ride'].sum():.1f} scheduled minutes riding end to end")
    for route, c in late_change.items():
        print(f"Speed-up: route {route}'s share of trips late changed by {c:+.0%}")
    return late_change


def more_service(path, routes, patterns, service=None, route_hours=None):
    """Scenario: more trips on a route, so shorter headways (waits). File: agency, route, then either
    - trips_change (0.25 is a quarter more trips on every pattern of the route, in both directions, at every time of day), or
    - added_trips (leave trips_change blank): that many extra trips in each direction, in the morning window only, spread over
      the direction's patterns in proportion to their trips there. Only the morning wait changes; service at other times of day
      is left as it is."""
    rules = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    hours, added = {}, {}
    span = WINDOW[1] - WINDOW[0]
    for p in patterns:
        info = routes[p["route"]]
        for r in rules:
            if info["agency"] == r["agency"] and info["route"] == r["route"]:
                if (r.get("added_trips") or "").strip():
                    # trips starting in the window on all of this route's patterns in this direction, before the change
                    total = sum(span / q["headway"] for q in patterns
                                if q["route"] == p["route"] and q["dir"] == p["dir"])
                    change = float(r["added_trips"]) / total if total > 0 else 0.0
                    added[r["route"]] = added.get(r["route"], 0.0) + change * span / p["headway"]
                else:
                    change = float(r["trips_change"])
                if change <= -0.999:  # the route did not exist: drop its patterns
                    p["removed"] = True
                    continue
                trips = span / p["headway"]  # trips starting in the window, before the change
                # Added revenue hours: the added trips times the scheduled time between a pattern's first and last stop.
                hours[r["route"]] = hours.get(r["route"], 0.0) + change * trips * float(p["ride"].sum()) / 60
                p["headway"] /= 1 + change
    for r in rules:  # every period of the day gets the same share of trips
        if (r.get("added_trips") or "").strip():
            continue
        for k in service or {}:
            info = routes.get(k[0])
            if info and info["agency"] == r["agency"] and info["route"] == r["route"]:
                service[k] = [n * (1 + float(r["trips_change"])) for n in service[k]]
    for r in rules:
        if (r.get("added_trips") or "").strip():
            print(f"More service: {r['agency']} route {r['route']}, {r['added_trips']} extra trip(s) per direction in the morning "
                  f"window ({added.get(r['route'], 0.0):.2f} trips over all patterns); added revenue hours {hours.get(r['route'], 0.0):.2f}")
            continue
        day = sum(h for k, h in (route_hours or {}).items()
                  if routes.get(k, {}).get("agency") == r["agency"] and routes[k]["route"] == r["route"]) * float(r["trips_change"])
        print(f"More service: {r['agency']} route {r['route']}, trips {float(r['trips_change']):+.0%}; "
              f"added revenue hours in the morning window {hours.get(r['route'], 0.0):.2f}; "
              f"over the whole weekday {day:.2f}")


def keep_stops(path, routes, patterns):
    """Scenario: on the listed routes, only the listed stops (by stop name) exist: a station that had not opened yet. File: agency,
    route,stop_name. A pattern is cut down to those stops (the ride time between two kept stops is the sum of the times between);
    one left with fewer than two stops is dropped."""
    keep = defaultdict(set)
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
        keep[(r["agency"], r["route"])].add(r["stop_name"])
    cut = 0
    for p in patterns:
        info = routes[p["route"]]
        names = keep.get((info["agency"], info["route"]))
        if names is None:
            continue
        idx = [k for k, st in enumerate(p["stops"]) if STOP_NAMES.get(st) in names]
        if len(idx) < 2:
            p["removed"] = True
            continue
        if len(idx) < len(p["stops"]):
            ride = [float(p["ride"][a:b].sum()) for a, b in zip(idx[:-1], idx[1:])]
            p["stops"] = tuple(p["stops"][k] for k in idx)
            p["ride"] = np.array(ride)
            cut += 1
    print(f"Keep-stops: {cut} patterns cut down to the listed stops")


def new_line(path, through, stops, routes, patterns, service):
    """Scenario: a new rail line, run as a branch of an existing one. File (one row per new station, in order going away from the
    junction): station, lat, lon, ride_from_prev_min (from the junction for the first row), extra_access_min (added to every walk
    to or from the platform: depth, long passages), and optionally transfer_to and transfer_extra_min (extra minutes on transfers
    between this station and stops of that name), line_name. through = AGENCY,ROUTE,JUNCTION_STOP_NAME: every pattern of that route
    that passes the junction is split there. Its trains from beyond the junction continue onto the new line (same headway, same
    times up to the junction); the rest of the old route keeps running from the junction on with its own headway, so service on
    it is unchanged. Returns (extra access minutes by stop, (stop name, minutes) extra on transfers by stop, the new route's key)."""
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    agency, route_name, junction = (x.strip() for x in through.split(","))
    key = f"{agency}:new_line"
    routes[key] = {"agency": agency, "route": rows[0].get("line_name") or "New line", "type": 0}
    new_keys, extra, transfer_extra = [], {}, {}
    for r in rows:
        k = f"new_line:{r['station']}"
        stops[k] = (float(r["lat"]), float(r["lon"]))
        STOP_NAMES[k] = r["station"]
        extra[k] = float(r.get("extra_access_min") or 0)
        if (r.get("transfer_to") or "").strip():
            transfer_extra[k] = (r["transfer_to"].strip(), float(r.get("transfer_extra_min") or 0))
        new_keys.append(k)
    t = np.array([float(r["ride_from_prev_min"]) for r in rows])  # junction -> first station, then station to station
    added, split = [], 0
    for p in patterns:
        info = routes[p["route"]]
        if info["agency"] != agency or info["route"] != route_name:
            continue
        names_ = [STOP_NAMES.get(s) for s in p["stops"]]
        if junction not in names_:
            continue
        k = names_.index(junction)
        j, orig = p["stops"][k], set(p["stops"])
        lat = [stops[s][0] for s in p["stops"]]
        if lat[-1] > lat[0]:  # heading north: trains from the south go onto the new line
            q = {"route": key, "dir": p["dir"], "stops": p["stops"][:k + 1] + tuple(new_keys),
                 "ride": np.concatenate([p["ride"][:k], t]), "headway": p["headway"]}
            p["stops"], p["ride"] = p["stops"][k:], p["ride"][k:]
        else:  # heading south: trains from the new line continue south past the junction
            q = {"route": key, "dir": p["dir"], "stops": tuple(reversed(new_keys)) + p["stops"][k:],
                 "ride": np.concatenate([t[::-1], p["ride"][k:]]), "headway": p["headway"]}
            p["stops"], p["ride"] = p["stops"][:k + 1], p["ride"][:k]
        if len(p["stops"]) < 2:
            p["removed"] = True
        added.append(q)
        split += 1
        if service is not None:  # the new line's departures at other times of day: the old route's at the junction, and at its own stops
            for s in q["stops"]:
                src = (p["route"], p["dir"], s if s in orig else j)
                if src not in service:
                    src = (p["route"], p["dir"], j)
                if src in service:
                    service[(key, q["dir"], s)] = list(service[src])
    patterns.extend(added)
    print(f"New line: {len(new_keys)} stations from {junction}; {split} patterns of {route_name} split there; "
          f"{t.sum():.1f} minutes from {junction} to {rows[-1]['station']}")
    return extra, transfer_extra, key


def add_lines(path, stops, routes, patterns, service):
    """Scenario: whole lines, run both ways (a future network). They replace nothing by themselves: take routes off with
    --more-service (trips_change -1). File, one row per station in order along each line: line, agency, route_type (0 light rail,
    3 bus), order, station, lat, lon, ride_from_prev_min (blank on a line's first row; the same both ways), peak_headway_min (the
    morning and PM peaks), offpeak_headway_min (early, midday and evening), night_headway_min (22:00 to 05:00: the period's length
    over its trips; blank for no night service), and optionally extra_access_min, transfer_to and transfer_extra_min as in
    new_line. A station is one stop shared by every line that names it, so changing lines there costs only the wait; other stops
    within the transfer walk are reached on foot as usual. The window's headway is the peak one if the window's midpoint falls in
    the morning or PM peak, the night one if it falls between 22:00 and 05:00, and otherwise the off-peak one.
    Shared track: where added light rail lines run from the same station to the same next station, a rider takes whichever train
    comes first, so the wait there (and the departures counted for other times of day) pools all of them. Without this, three
    lines every 9 minutes would each be waited for as if alone, though together they run every 3.
    Returns (added route keys, extra access minutes by stop, (stop name, minutes) extra on transfers by stop)."""
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    lines = defaultdict(list)
    for r in rows:
        lines[r["line"]].append(r)
    mid = (WINDOW[0] + WINDOW[1]) / 2 % (24 * 60)
    kind = ("peak" if EXTRA_BANDS["peak"][0] <= mid < EXTRA_BANDS["peak"][1] or PERIODS["pm"][0] <= mid < PERIODS["pm"][1]
            else "night" if mid >= PERIODS["night"][0] or mid < 5 * 60 else "offpeak")
    band_kind = {"midday": "offpeak", "pm": "peak", "evening": "offpeak", "night": "night",
                 "early": "offpeak", "peak": "peak", "midday_full": "offpeak"}
    bands = list(PERIODS.items()) + list(EXTRA_BANDS.items())
    keys, extra, transfer_extra, entries = [], {}, {}, []
    for name, rs in lines.items():
        rs.sort(key=lambda r: int(r["order"]))
        first = rs[0]
        key = f"{first['agency']}:add:{name}"
        rail = int(first["route_type"]) == 0
        routes[key] = {"agency": first["agency"], "route": name, "type": int(first["route_type"])}
        keys.append(key)
        hw = {k: float(first[f"{k}_headway_min"]) if (first.get(f"{k}_headway_min") or "").strip() else None
              for k in ("peak", "offpeak", "night")}
        seq = []
        for r in rs:
            k = f"add:{r['station']}"
            if k not in stops:
                stops[k] = (float(r["lat"]), float(r["lon"]))
                STOP_NAMES[k] = r["station"]
            if float(r.get("extra_access_min") or 0):
                extra[k] = float(r["extra_access_min"])
            if (r.get("transfer_to") or "").strip():
                transfer_extra[k] = (r["transfer_to"].strip(), float(r.get("transfer_extra_min") or 0))
            seq.append(k)
        ride = np.array([float(r["ride_from_prev_min"]) for r in rs[1:]])
        for d, (s, t) in enumerate(((tuple(seq), ride), (tuple(reversed(seq)), ride[::-1]))):
            if hw[kind]:
                patterns.append({"route": key, "dir": str(d), "stops": s, "ride": np.maximum(t, 0.2), "headway": hw[kind],
                                 "pool": rail})
            for a, b in zip(s[:-1], s[1:]):
                entries.append((key, str(d), a, b, rail,
                                [(hi - lo) / hw[band_kind[x]] if hw[band_kind[x]] else 0.0 for x, (lo, hi) in bands]))
        print(f"Added line: {name}, {len(seq)} stations, {ride.sum():.1f} minutes end to end, every "
              f"{hw[kind] if hw[kind] else '-'} minutes in this window")
    pooled = defaultdict(lambda: np.zeros(len(bands)))
    for key, d, a, b, rail, dep in entries:
        if rail:
            pooled[(a, b)] += dep
    if service is not None:
        for key, d, a, b, rail, dep in entries:
            service[(key, d, a)] = list(pooled[(a, b)]) if rail else dep
    shared = sum(1 for (a, b) in pooled if sum(1 for e in entries if e[4] and e[2] == a and e[3] == b) > 1)
    print(f"Added lines: {shared} station-to-station stretches shared by more than one light rail line (waits pooled)")
    return keys, extra, transfer_extra


def write_route_headways(path, routes, service):
    """Per route, the typical headway in minutes in each part of the weekday (blank: no service): for each direction the
    median over the route's stops of the departures in the band, and the band's length over that, averaged over directions."""
    bands = dict(PERIODS, **EXTRA_BANDS)
    names = list(bands)
    by = defaultdict(lambda: defaultdict(list))  # (route, direction) -> band index -> counts per stop
    for (route, direction, stop), counts in service.items():
        for j in range(len(names)):
            by[(route, direction)][j].append(counts[j])
    rows = defaultdict(lambda: defaultdict(list))
    for (route, direction), per in by.items():
        for j, name in enumerate(names):
            lo, hi = bands[name]
            n = float(np.median(per[j]))
            rows[route][name].append((hi - lo) / n if n > 0 else float("inf"))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["agency_feed", "route"] + [f"headway_{n}_min" for n in ("early", "peak", "midday_full", "pm", "evening", "night")])
        for route in sorted(rows, key=lambda r: (routes[r]["agency"], routes[r]["route"]) if r in routes else ("", r)):
            if route not in routes:
                continue
            out = []
            for n in ("early", "peak", "midday_full", "pm", "evening", "night"):
                v = rows[route][n]
                out.append("" if all(np.isinf(x) for x in v) else f"{np.mean([x for x in v if np.isfinite(x)]):.1f}")
            w.writerow([routes[route]["agency"], routes[route]["route"]] + out)


def load_lots(names):
    """Park-and-ride lots with driving minutes from each home tract (congested), or None."""
    if not (LOT_SKIMS.exists() and LOTS.exists()):
        print("No park-and-ride lot skims: driving to transit left out")
        return None
    z, c = np.load(LOT_SKIMS), np.load(CAR_SKIMS)
    assert z["tracts"].tolist() == names and c["tracts"].tolist() == names, "skims are for different tracts"
    info = {r["prasset_id"]: r for r in csv.DictReader(open(LOTS, newline="", encoding="utf-8"))
            if r["data_year"] == LOT_YEAR}
    ids = z["lots"].tolist()
    return {"ids": ids, "info": [info[i] for i in ids], "drive": z["congested_min"], "car": c["congested_min"]}


def lot_trips(lots, G, LN, DN, T, nxt, keys, attrs):
    """From every lot, the quickest transit trip to every work tract (needing a boarding): total minutes,
    the trip's parts (rows of attrs), and the shortest-path distances and predecessors, for routing."""
    L = len(lots["ids"])
    tot = np.full((L, T), np.inf)
    parts = np.zeros((L, attrs.shape[0], T))
    dists, preds = [], []
    for l in range(L):
        dist, pred = dijkstra(G, indices=LN + l, return_predecessors=True)
        dists.append(dist); preds.append(pred)
        for d, _, vals in skim_origin(LN + l, -1, dist, pred, DN, T, nxt, keys, attrs):
            if vals[3] >= 1:  # boardings
                tot[l, d], parts[l, :, d] = dist[DN + d], vals  # the path cost, which picks the lot
    return tot, parts, dists, preds


def choose_lots(lots, tot, o):
    """For home tract o: the lot used to reach each work tract (-1 if none) and the trip's total minutes,
    the quickest among lots whose drive is at most DRIVE_SHARE_MAX of the drive to work."""
    drive = lots["drive"][o]
    allowed = np.isfinite(drive)[:, None] & (drive[:, None] <= DRIVE_SHARE_MAX * np.nan_to_num(lots["car"][o], nan=-1)[None, :])
    total = np.where(allowed, np.nan_to_num(drive, nan=0)[:, None] + tot, np.inf)
    best = total.argmin(axis=0)
    t = total[best, np.arange(total.shape[1])]
    best = np.where(np.isfinite(t), best, -1)
    best[o] = -1
    return best, t


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--demand", help="CSV of home_tract, work_tract, transit_riders and optionally pnr_riders (for "
                    "example from the mode-choice model) in place of the home-tract transit shares; transit_riders walk "
                    "to transit, pnr_riders drive to a park-and-ride")
    ap.add_argument("--skims", action="store_true", help="also write raw/transit_skims.csv: the quickest trip "
                    "between every pair of tracts broken into riding, waiting, walking, boardings, rail, late and "
                    "crowded minutes (needs route_characteristics.py's raw/crowded_stretches.csv and the Metro "
                    "reliability table for the last two)")
    ap.add_argument("--tag", default="", help="suffix for output files, for example _mode_choice")
    ap.add_argument("--speed-up", help="CSV of agency, route, stretch, lat_min, lat_max, ride_time_change (and optionally late_share_change): scheduled "
                    "riding time between consecutive stops of that route that both lie between the two latitudes is "
                    "multiplied by 1 + ride_time_change (for example -0.28), in every direction")
    ap.add_argument("--more-service", help="CSV of agency, route, trips_change: the trips a route runs in the morning "
                    "window (and so its headway) change by that fraction, for example 0.25 for a quarter more trips")
    ap.add_argument("--path-weights", default="1,1,0", help="WAIT,WALK,BOARDING: how paths are chosen. A minute "
                    "waiting counts WAIT minutes of riding, a minute walking WALK, and each boarding adds BOARDING "
                    "minutes (so a transfer costs its wait times WAIT plus BOARDING). The default 1,1,0 is the quickest "
                    "path on the clock. Trips are still reported in clock minutes.")
    ap.add_argument("--date", help="service date to build the network for, YYYY-MM-DD (default the Wednesday in the current feeds, "
                    "13 January 2027); use with --feeds-dir to build an older period's network")
    ap.add_argument("--feeds-dir", help="folder with feeds.csv (columns source, file, and service dates) and the GTFS zips under raw/, "
                    "in place of the travel-time dataset's: for example archived feeds from an earlier year")
    ap.add_argument("--keep-stops", help="CSV of agency, route, stop_name: on those routes only the listed stops exist (a station "
                    "that had not opened yet; Link in an earlier period). Combine with --more-service rows of change -1 to drop whole routes")
    ap.add_argument("--window", help="START,END as H:MM,H:MM (24-hour clock; after 24:00 for the night): build the network from the trips that "
                    "start their route in this part of the day, in place of the morning window 6:45 to 8:45, so waits and paths are those of that time "
                    "(headway = window length over trips). A scenario: the base files are left alone, so give a --tag.")
    ap.add_argument("--pool-variants", action="store_true", help="wait for any variant of the route that goes on to the same next stop: the headway "
                    "at a boarding counts all of them (by default each variant, or stop pattern, is waited for on its own). A scenario: give a --tag.")
    ap.add_argument("--new-line", help="CSV of a new rail line's stations (see new_line); give --new-line-through too. A scenario: give "
                    "a --tag. Also writes new_line_stations<tag>.csv, morning commuters boarding and leaving the train at each station")
    ap.add_argument("--new-line-through", default="sound_transit,1 Line,SODO", help="AGENCY,ROUTE,JUNCTION: the existing route whose "
                    "trains run onto the new line, and the stop where they leave it")
    ap.add_argument("--add-lines", help="CSV of whole lines to add, run both ways, with their stations, ride times and headways (see "
                    "add_lines). A scenario: give a --tag. Take replaced routes off with --more-service (trips_change -1)")
    ap.add_argument("--access-points", help="CSV of tract, point_id, lat, lon, share_of_tract (access_points.py): start and end "
                    "each tract's trips at these points, split by share, instead of at the tract's single point")
    ap.add_argument("--station-minutes", help="CSV of stop_name, minutes: minutes added to (or, if negative, taken off) each "
                    "boarding of a light rail train at the stops with that name, in how paths are chosen only. A boarding's cost "
                    "never goes below zero. Used to test station-type terms against station counts (full-day model, "
                    "link_station_fit.py)")
    ap.add_argument("--offpeak-weight", type=float, default=0.0, help="also count, at each boarding, the waiting the trip would "
                    "have at midday, in the PM peak, in the evening and at night (the mean of the four, half the headway "
                    "each) at this many minutes of riding per minute, so paths avoid routes that stop running")
    args = ap.parse_args()
    global DATE, FEEDS, WINDOW
    if args.date:
        DATE = dt.date.fromisoformat(args.date)
    if args.feeds_dir:
        FEEDS = Path(args.feeds_dir)
    if args.window:
        a, b = (x.split(":") for x in args.window.split(","))
        WINDOW = (int(a[0]) * 60 + int(a[1]), int(b[0]) * 60 + int(b[1]))
    tag = args.tag
    w_wait, w_walk, w_board = (float(x) for x in args.path_weights.split(","))
    default_paths = (w_wait, w_walk, w_board) == (1.0, 1.0, 0.0) and not args.offpeak_weight
    RAW.mkdir(exist_ok=True)
    stops, routes, patterns, service, route_hours = load_feeds()
    late_change = speed_up(args.speed_up, stops, routes, patterns) if args.speed_up else {}
    if args.more_service:
        more_service(args.more_service, routes, patterns, service, route_hours)
    if args.keep_stops:
        keep_stops(args.keep_stops, routes, patterns)
    extra, transfer_extra, new_key = {}, {}, None
    if args.new_line:
        extra, transfer_extra, new_key = new_line(args.new_line, args.new_line_through, stops, routes, patterns, service)
    if args.add_lines:
        _, more_extra, more_transfer = add_lines(args.add_lines, stops, routes, patterns, service)
        extra.update(more_extra)
        transfer_extra.update(more_transfer)
    patterns = [p for p in patterns if not p.get("removed")]
    used = sorted({s for p in patterns for s in p["stops"] if s in stops})
    patterns = [p for p in patterns if all(s in stops for s in p["stops"])]
    sidx = {s: i for i, s in enumerate(used)}
    slat = np.array([stops[s][0] for s in used])
    slon = np.array([stops[s][1] for s in used])
    sx, sy = to_m.transform(slon, slat)
    sxy = np.column_stack([np.asarray(sx), np.asarray(sy)]) / 1000

    tr = [r for r in csv.DictReader(open(TRACTS, newline="", encoding="utf-8")) if r["year"] == "2024"]
    names = [r["tract"] for r in tr]
    tx, ty = to_m.transform([float(r["lon"]) for r in tr], [float(r["lat"]) for r in tr])
    txy = np.column_stack([np.asarray(tx), np.asarray(ty)]) / 1000
    T, S = len(names), len(used)
    # Zones where trips start and end: each tract's point, or with --access-points the tract's access points, each taking its
    # share of the tract's trips at both ends.
    if args.access_points:
        if args.skims:
            raise SystemExit("--access-points does not write skims yet")
        ti = {t: i for i, t in enumerate(names)}
        pts = [r for r in csv.DictReader(open(args.access_points, newline="", encoding="utf-8")) if r["tract"] in ti]
        have = {r["tract"] for r in pts}
        zone_tract = np.array([ti[r["tract"]] for r in pts] + [i for i, t in enumerate(names) if t not in have])
        zshare = np.array([float(r["share_of_tract"]) for r in pts] + [1.0] * (T - len(have)))
        zx, zy = to_m.transform([float(r["lon"]) for r in pts], [float(r["lat"]) for r in pts])
        zxy = np.vstack([np.column_stack([np.asarray(zx), np.asarray(zy)]) / 1000] +
                        [txy[[i for i, t in enumerate(names) if t not in have]]])
        print(f"Access points: {len(zone_tract):,} in {T} tracts")
    else:
        zone_tract, zshare, zxy = np.arange(T), np.ones(T), txy
    Z = len(zone_tract)
    zones_of = [np.flatnonzero(zone_tract == t) for t in range(T)]
    to_tract = np.zeros((Z, T))
    to_tract[np.arange(Z), zone_tract] = zshare

    def tract_mean(v):
        """Zone values to each tract's share-weighted mean over its zones that have one (inf where none do)."""
        ok = np.isfinite(v)
        num, den = np.where(ok, v, 0.0) @ to_tract, ok.astype(float) @ to_tract
        return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.inf)

    # Node numbers: start zones, end zones, stops, then one node per pattern stop (on board).
    ON, DN, SN = 0, Z, 2 * Z
    nxt = SN + S
    eu, ev, ew, kind, pat_of, pos_of = [], [], [], [], [], []

    def edge(a, b, w, k, p=-1, pos=-1):
        eu.append(a); ev.append(b); ew.append(max(w, 1e-6)); kind.append(k); pat_of.append(p); pos_of.append(pos)

    stree = cKDTree(sxy)
    for t, near in enumerate(stree.query_ball_point(zxy, ACCESS_KM)):
        for s in near:
            w = walk_min(math.dist(zxy[t], sxy[s])) + extra.get(used[s], 0.0)
            edge(ON + t, SN + s, w, 0)
            edge(SN + s, DN + t, w, 1)

    def transfer_more(a, b):  # a new station's extra minutes on transfers to stops of a given name
        n, m = transfer_extra.get(used[a], (None, 0.0))
        return m if n is not None and STOP_NAMES.get(used[b]) == n else 0.0
    for a, b in stree.query_pairs(TRANSFER_KM):
        w = walk_min(math.dist(sxy[a], sxy[b])) + extra.get(used[a], 0.0) + extra.get(used[b], 0.0) + transfer_more(a, b) + transfer_more(b, a)
        edge(SN + a, SN + b, w, 2)
        edge(SN + b, SN + a, w, 2)
    pnode = []
    pair_trips = defaultdict(float)  # (route, direction, stop, next stop) -> trips in the window on any variant
    pool_trips = defaultdict(float)  # (stop, next stop) -> trips in the window on added light rail lines (shared track)
    for p in patterns:
        for pair in set(zip(p["stops"][:-1], p["stops"][1:])):
            pair_trips[(p["route"], p["dir"]) + pair] += (WINDOW[1] - WINDOW[0]) / p["headway"]
            if p.get("pool"):
                pool_trips[pair] += (WINDOW[1] - WINDOW[0]) / p["headway"]
    for p_i, p in enumerate(patterns):
        base = nxt
        nxt += len(p["stops"])
        pnode.append(base)
        wait = min(p["headway"] / 2, WAIT_CAP)
        for k, s in enumerate(p["stops"]):
            s_node = SN + sidx[s]
            if k < len(p["stops"]) - 1:
                if p.get("pool"):  # added light rail on shared track: whichever line comes first to the next station
                    wait = min((WINDOW[1] - WINDOW[0]) / pool_trips[(s, p["stops"][k + 1])] / 2, WAIT_CAP)
                elif args.pool_variants:
                    wait = min((WINDOW[1] - WINDOW[0]) / pair_trips[(p["route"], p["dir"], s, p["stops"][k + 1])] / 2, WAIT_CAP)
                edge(s_node, base + k, wait, 3, p_i, k)
                edge(base + k, base + k + 1, float(p["ride"][k]), 4, p_i, k)
            if k > 0:
                edge(base + k, s_node, 0.0, 5, p_i, k)
    lots = load_lots(names)
    LN = None
    if lots:  # one node per lot, with walks to nearby stops (driving to it is added per trip, not in the graph)
        L = len(lots["ids"])
        LN = nxt
        nxt += L
        lxy = np.column_stack(to_m.transform([float(r["lon"]) for r in lots["info"]],
                                             [float(r["lat"]) for r in lots["info"]])) / 1000
        linked = 0
        for l, near in enumerate(stree.query_ball_point(lxy, LOT_WALK_KM)):
            linked += bool(near)
            for s in near:
                edge(LN + l, SN + s, walk_min(math.dist(lxy[l], sxy[s])), 7)
        print(f"Park-and-ride: {L} lots, {linked} with a stop within {LOT_WALK_KM} km")
    eu, ev, ew = np.array(eu), np.array(ev), np.array(ew)
    kind, pat_of, pos_of = np.array(kind), np.array(pat_of), np.array(pos_of)
    order = np.lexsort((ew, ev, eu))
    first = np.ones(len(order), bool)
    first[1:] = (eu[order][1:] != eu[order][:-1]) | (ev[order][1:] != ev[order][:-1])
    keep = order[first]
    eu, ev, ew, kind, pat_of, pos_of = eu[keep], ev[keep], ew[keep], kind[keep], pat_of[keep], pos_of[keep]
    # Path cost: riding counts as it is; waiting, walking and each boarding as set by --path-weights.
    cost = ew.copy()
    cost[kind == 3] = ew[kind == 3] * w_wait + w_board
    cost[np.isin(kind, (0, 1, 2, 7))] *= w_walk
    attrs = None
    if args.skims or LN is not None or args.offpeak_weight:
        attrs = skim_attributes(kind, ew, pat_of, pos_of, patterns, routes, late_change, service)
        skim_rows = []
    if args.offpeak_weight:  # the waiting at other times of day along the way, averaged over the four periods
        cost[kind == 3] += args.offpeak_weight * attrs[11:15, kind == 3].mean(axis=0)
    if args.station_minutes:  # station-type terms: extra (or fewer) minutes at each light rail boarding at the named stops
        extra = {r["stop_name"]: float(r["minutes"]) for r in csv.DictReader(open(args.station_minutes, newline="", encoding="utf-8"))}
        for e in np.flatnonzero(kind == 3):
            q = patterns[pat_of[e]]
            if routes[q["route"]]["type"] == 0:
                add = extra.get(STOP_NAMES.get(q["stops"][pos_of[e]]), 0.0)
                if add:
                    cost[e] = max(cost[e] + add, 0.0)
    G = csr_matrix((cost, (eu, ev)), shape=(nxt, nxt))
    keys = eu.astype(np.int64) * nxt + ev
    print(f"{len(patterns)} patterns, {S} stops, {nxt:,} nodes, {len(eu):,} edges")

    m = defaultdict(dict)
    for r in csv.DictReader(open(MODES, newline="", encoding="utf-8")):
        m[r["tract"]][r["variable"]] = int(r["workers"])
    share = {t: (m[t].get("B08301_010", 0) / m[t]["B08301_001"]) if m[t].get("B08301_001") else 0.0 for t in names}
    tidx = {t: i for i, t in enumerate(names)}
    demand, demand_p = defaultdict(dict), defaultdict(dict)
    if args.demand:
        for r in csv.DictReader(open(args.demand, newline="", encoding="utf-8")):
            if r["home_tract"] in tidx and r["work_tract"] in tidx:
                demand[tidx[r["home_tract"]]][tidx[r["work_tract"]]] = float(r["transit_riders"])
                if LN is not None and float(r.get("pnr_riders") or 0) > 0:
                    demand_p[tidx[r["home_tract"]]][tidx[r["work_tract"]]] = float(r["pnr_riders"])
    for r in ([] if args.demand else csv.DictReader(open(FLOWS, newline="", encoding="utf-8"))):
        h, w = r["home_tract"], r["work_tract"]
        if h != w and share.get(h, 0) > 0:
            demand[tidx[h]][tidx[w]] = int(r["workers"]) * share[h]

    load = np.zeros(len(eu))
    ACCESS = ["walk", "park_and_ride", "from_bus", "from_rail", "from_other"]  # how riders reached each boarding
    access = np.zeros((len(eu), len(ACCESS)))
    times = np.full((T, T), np.inf)
    times_sum, times_w = np.zeros((T, T)), np.zeros((T, T))

    def split(dests):
        """Tract destinations to zone destinations, by each zone's share."""
        return {int(j): v * zshare[j] for d, v in dests.items() for j in zones_of[d]}

    def access_of(s, pred):
        """How the path from this origin reached stop node s: walking from the start, from a park-and-ride lot, or off another
        route (bus, rail or other), looking back past walks between stops."""
        node = s
        while True:
            p = pred[node]
            if p < 0:
                return 0
            e = np.searchsorted(keys, np.int64(p) * nxt + node)
            k = kind[e]
            if k == 2:
                node = p
                continue
            if k == 0:
                return 0
            if k == 7:
                return 1
            if k == 5:
                t_ = routes[patterns[pat_of[e]]["route"]]["type"]
                return 3 if t_ in (0, 1, 2) else 2 if t_ == 3 else 4
            return 4
    total = routed = total_p = routed_p = 0.0

    def route(src, dests, dist, pred):
        """Load riders from start node src onto their quickest paths; returns (riders, routed)."""
        cur = np.array([DN + d for d in dests])
        w = np.array(list(dests.values()))
        ok = np.isfinite(dist[cur])
        all_, cur, w = w.sum(), cur[ok], w[ok]
        got = w.sum()
        steps_f, steps_t, steps_w = [], [], []
        while len(cur):
            p = pred[cur]
            steps_f.append(p); steps_t.append(cur); steps_w.append(w)
            more = p != src
            cur, w = p[more], w[more]
        if steps_f:
            f_, t_ = np.concatenate(steps_f), np.concatenate(steps_t)
            e_, w_ = np.searchsorted(keys, f_.astype(np.int64) * nxt + t_), np.concatenate(steps_w)
            np.add.at(load, e_, w_)
            b = kind[e_] == 3
            if b.any():
                cats = {sn: access_of(sn, pred) for sn in np.unique(f_[b])}
                np.add.at(access, (e_[b], np.array([cats[sn] for sn in f_[b]])), w_[b])
        return all_, got

    for count, i in enumerate(range(Z)):
        o, h = zone_tract[i], zshare[i]
        dist, pred = dijkstra(G, indices=ON + i, return_predecessors=True)
        tm = tract_mean(dist[DN:DN + Z])
        ok = np.isfinite(tm)
        times_sum[o] += h * np.where(ok, tm, 0.0)
        times_w[o] += h * ok
        if args.skims:
            skim_rows.append(skim_origin(ON + i, o, dist, pred, DN, T, nxt, keys, attrs))
        if demand.get(o):
            a, b = route(ON + i, split({d: v * h for d, v in demand[o].items()}), dist, pred)
            total += a; routed += b
        if count % 300 == 0:
            print(f"  {count} of {Z} zones")
    times = np.where(times_w > 0, times_sum / np.where(times_w > 0, times_w, 1.0), np.inf)

    if LN is not None:  # driving to transit
        tot, parts, dists, preds = lot_trips(lots, G, LN, DN, Z, nxt, keys, attrs)
        if Z != T:  # each tract's share-weighted mean over its zones, for choosing lots
            tot = np.array([tract_mean(row) for row in tot])
        by_lot = defaultdict(dict)
        use = np.zeros(len(lots["ids"]))
        if args.skims:
            fp = open(RAW / f"pnr_skims{tag}.csv", "w", newline="", encoding="utf-8")
            wp = csv.writer(fp, lineterminator="\n")
            wp.writerow(["from_id", "to_id", "total_min"] + SKIM_FIELDS + ["lot_id"])
        for o in range(T):
            best, t = choose_lots(lots, tot, o)
            if args.skims:
                for d in np.flatnonzero(best >= 0):
                    vals = parts[best[d], :, d].copy()
                    vals[8] = lots["drive"][o, best[d]]
                    clock = vals[8] + vals[0] + vals[1] + vals[2]
                    wp.writerow([names[o], names[d], f"{clock:.1f}"] + [f"{v:.2f}" for v in vals] + [lots["ids"][best[d]]])
            for d, riders in demand_p.get(o, {}).items():
                total_p += riders
                if best[d] >= 0:
                    routed_p += riders
                    by_lot[best[d]][d] = by_lot[best[d]].get(d, 0.0) + riders
                    use[best[d]] += riders
        if args.skims:
            fp.close()
            print(f"Wrote raw/pnr_skims{tag}.csv")
        for l, dests in by_lot.items():
            route(LN + l, split(dests), dists[l], preds[l])

    if args.skims:
        names_ = names
        with open(RAW / f"transit_skims{tag}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["from_id", "to_id", "total_min"] + SKIM_FIELDS)
            for o, block in enumerate(skim_rows):
                for d, total_, vals in block:
                    w.writerow([names_[o], names_[d], f"{total_:.1f}"] + [f"{v:.2f}" for v in vals])
        print(f"Wrote raw/transit_skims{tag}.csv")

    # Ride loads per pattern stop pair, and route totals.
    rows, board, pkm = [], defaultdict(float), defaultdict(float)
    for e in np.flatnonzero(kind == 4):
        p = patterns[pat_of[e]]
        k = pos_of[e]
        a, b = sidx[p["stops"][k]], sidx[p["stops"][k + 1]]
        km = math.dist(sxy[a], sxy[b])
        rows.append([p["route"], p["dir"], k, used[a], used[b], round(load[e], 2), round(km, 3)])
        pkm[p["route"]] += load[e] * km
    stop_board = defaultdict(lambda: np.zeros(1 + len(ACCESS)))  # boardings at each stop by route, and how riders got there
    for e in np.flatnonzero(kind == 3):
        q = patterns[pat_of[e]]
        board[q["route"]] += load[e]
        stop_board[(q["route"], q["stops"][pos_of[e]])] += np.concatenate([[load[e]], access[e]])
    with open(RAW / f"stop_boardings{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["route_key", "stop_key", "stop_name", "boardings"] + [f"boardings_{a}" for a in ACCESS])
        w.writerows([r, s, STOP_NAMES.get(s, s)] + [round(x, 2) for x in v] for (r, s), v in sorted(stop_board.items()) if v[0] > 0)
    with open(RAW / f"ride_loads{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["route_key", "direction", "position", "from_stop", "to_stop", "riders", "km"])
        w.writerows(rows)
    if new_key is not None:  # boardings and alightings at each station of the new line (its trains, any station they stop at)
        on_, off_ = defaultdict(float), defaultdict(float)
        for e in np.flatnonzero(np.isin(kind, (3, 5))):
            q = patterns[pat_of[e]]
            if q["route"] == new_key:
                st_ = q["stops"][pos_of[e]]
                (on_ if kind[e] == 3 else off_)[st_] += load[e]
        with open(HERE / f"new_line_stations{tag}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["stop_key", "station", "new_station", "morning_boardings", "morning_alightings"])
            for st_ in sorted(set(on_) | set(off_), key=lambda x: -stops[x][0]):
                w.writerow([st_, STOP_NAMES.get(st_, st_), st_.startswith("new_line:"), round(on_[st_], 1), round(off_[st_], 1)])
    scenario = bool(args.new_line or args.add_lines or args.access_points or args.station_minutes or args.speed_up or args.more_service or args.keep_stops or not default_paths or args.date or args.feeds_dir or args.window or args.pool_variants)  # a scenario leaves the base network's shared files alone
    if not scenario:
        write_route_headways(HERE / "route_headways.csv", routes, service)
    if not scenario:
        with open(RAW / "stops.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["stop_key", "lat", "lon"])
            w.writerows([s, f"{stops[s][0]:.6f}", f"{stops[s][1]:.6f}"] for s in used)
    with open(HERE / f"route_totals{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["agency_feed", "route", "route_type", "morning_boardings", "morning_passenger_km"])
        for r in sorted(board, key=lambda r: -board[r]):
            if board[r] >= 0.5:
                info = routes.get(r, {"agency": r.split(":")[0], "route": r, "type": -1})
                w.writerow([info["agency"], info["route"], info["type"], round(board[r]), round(pkm[r])])
    with open(HERE / f"demand_summary{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["transit_commuters_between_tracts", "routed", "share_routed", "boardings", "boardings_per_rider",
                    "of_which_park_and_ride", "park_and_ride_routed"])
        b = sum(board.values())
        tt, rr = total + total_p, routed + routed_p
        w.writerow([round(tt), round(rr), f"{rr / tt:.3f}", round(b), f"{b / rr:.2f}", round(total_p), round(routed_p)])
    if demand_p:
        with open(HERE / f"pnr_lot_use{tag}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["prasset_id", "lot_name", "city", "modelled_park_and_ride_commuters"])
            for l in np.argsort(-use):
                r = lots["info"][l]
                w.writerow([r["prasset_id"], r["lot_name"], r["city"], round(use[l], 1)])
    if not scenario:
        with open(RAW / "graph_times.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["from_id", "to_id", "graph_min"])
            for o in range(T):
                for d in range(T):
                    if o != d and np.isfinite(times[o, d]):
                        w.writerow([names[o], names[d], f"{times[o, d]:.1f}"])
    if R5.exists() and not scenario:  # the check is of the base network
        r5 = pd.read_csv(R5, dtype={"from_id": str, "to_id": str}).dropna(subset=["transit_min"])
        g = times[r5.from_id.map(tidx).to_numpy(), r5.to_id.map(tidx).to_numpy()]
        ok = np.isfinite(g)
        a, b = g[ok], r5.transit_min.to_numpy()[ok]
        with open(HERE / "time_check.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["tract_pairs", "correlation", "median_ratio_this_network_to_r5py", "median_abs_diff_min",
                        "r5py_pairs_unreachable_here"])
            w.writerow([len(a), f"{np.corrcoef(a, b)[0, 1]:.3f}", f"{np.median(a / b):.3f}",
                        f"{np.median(np.abs(a - b)):.1f}", int((~ok).sum())])
    print(f"Transit commuters {total + total_p:,.0f} ({total_p:,.0f} driving to transit); routed "
          f"{routed + routed_p:,.0f}; boardings {sum(board.values()):,.0f}")


if __name__ == "__main__":
    main()
