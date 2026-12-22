"""Morning peak-hour commute traffic with congestion: user-equilibrium assignment.

Needs Python 3.9+, numpy, scipy and pyproj. Run from the repository folder, after
assign.py here (it reuses assign.py's road network in raw/graph.pickle) and the fetch
scripts of the LODES, travel-mode and departure-time datasets:

    python library/maps/puget-sound-commute-road-volumes/equilibrium.py [--scale 1.0]

Demand: commute car trips leaving home 7:00-7:59 a.m., as on the peak-hour maps (each work
tract's arrivals spread over up to WORK_POINTS job-weighted points, and each home tract's departures
over up to HOME_POINTS points weighted by where its workers live): observed
2024 flows between tracts (LODES) times the home tract's vehicles per worker (ACS B08301)
and share leaving home 7:00-7:59 (ACS B08302). --scale multiplies it, for example to see
what other traffic would add if it followed the same pattern.

Method (Wardrop's user equilibrium, solved with the Frank-Wolfe algorithm; Sheffi 1985):
- each road direction has a free-flow time (assign.py's speeds) and an hourly capacity
  (local streets in UNCONGESTED excepted, which keep free-flow times):
  lanes in that direction (OpenStreetMap `lanes`, or DEFAULT_LANES) times CAPACITY_PER_LANE;
- travel time grows with traffic by the Bureau of Public Roads (BPR) curve,
  t = t0 * (1 + 0.15 * (volume / capacity) ** 4);
- drivers are moved to faster routes until no one can save time by switching; the run
  stops when the relative gap is below GAP or after MAX_ITER rounds.
Lane defaults and capacities per lane are our planning-level assumptions (see the README).

Background traffic: trips other than commutes between tracts in the region (errands, school,
deliveries, through traffic) are not routed but loaded onto every road before commuters, as
vehicles per lane per hour by road type from background_by_road_type.csv (background.py, from
traffic counts). They take up capacity, so commuters see slower roads, and their own delay is
counted. --no-background leaves them out (use it, with --out _commute_only, before
background.py).

Writes, into raw/ (not committed): ue_segments.csv, peak-hour volumes on each segment
with free-flow routing (all-or-nothing) and at equilibrium, and the highest volume-to-
capacity ratio of its directions; ue_directions.csv, the same for each road direction with
lanes, capacity and free-flow and congested times. And (committed): congestion_summary.csv,
congestion_iterations.csv, capacity_by_road_type.csv (peak traffic against capacity by
road type) and roads_over_capacity.csv (named roads with the most kilometres over capacity).
With --skims, also raw/car_skims<suffix>.npz (tract to tract) and, if the park-and-ride dataset
has been fetched, raw/lot_skims<suffix>.npz: driving minutes from each home tract to each
park-and-ride lot (for driving to transit, in the transit map's transit_assign.py).
"""
import argparse
import csv
import gzip
import math
import pickle
import re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE.parent.parent / "datasets"
FLOWS = DATA / "puget-sound-commute-flows-lodes" / "raw" / "tract_flows_full_2024.csv"
TRACTS = DATA / "puget-sound-commute-flows-lodes" / "tracts.csv"
MODES = DATA / "puget-sound-tract-commute-modes" / "raw" / "commute_modes_full.csv"
DEPARTURES = DATA / "puget-sound-tract-departure-times" / "raw" / "departure_times_full.csv"
OD_BLOCKS = DATA / "puget-sound-commute-flows-lodes" / "raw" / "wa_od_main_JT01_2024.csv.gz"
XWALK = DATA / "puget-sound-commute-flows-lodes" / "raw" / "wa_xwalk.csv.gz"
LOTS = DATA / "psrc-park-and-ride-lots" / "raw" / "park_and_ride_lots.csv"
LOT_YEAR = "2025"  # PSRC count year used for the lots (the latest)
# Arrivals at each work tract are spread over up to this many points, placed where its jobs are
# (job-weighted clusters of its census blocks), so one street doesn't take a whole job centre's traffic.
WORK_POINTS = 4
# Departures from each home tract are spread the same way, over points placed where its workers live
# (clusters of its blocks weighted by resident workers), so one street doesn't take a whole tract's trips.
HOME_POINTS = 4
MAX_SNAP_M = 4000  # as in assign.py: leaves out Vashon Island
VEHICLES_PER_WORKER = {"B08301_003": 1, "B08301_005": 1 / 2, "B08301_006": 1 / 3, "B08301_007": 1 / 4,
                       "B08301_008": 1 / 5.5, "B08301_009": 1 / 7, "B08301_016": 1, "B08301_017": 1}
PEAK_VARS = ("B08302_007", "B08302_008")  # leaving home 7:00-7:29 and 7:30-7:59
# Assumptions: vehicles per lane per hour, and lanes per direction where OpenStreetMap has none.
CAPACITY_PER_LANE = {"motorway": 1900, "trunk": 1700, "motorway_link": 1400, "trunk_link": 1200,
                     "primary": 800, "primary_link": 800, "secondary": 700, "secondary_link": 700,
                     "tertiary": 600, "tertiary_link": 600, "unclassified": 500, "residential": 400,
                     "living_street": 300}
DEFAULT_LANES = {"motorway": 2, "trunk": 2}  # per direction; everything else 1
MIN_FREEWAY_LANES = 2
# Local streets work as the links between each tract's single loading point and the main roads, so
# they are not congested here, as connectors aren't in regional models; otherwise one street would
# carry a whole tract's commute and dominate the delay.
UNCONGESTED = {"residential", "unclassified", "living_street"}
ALPHA, BETA = 0.15, 4.0  # BPR curve
GAP, MAX_ITER = 0.005, 40
BACKGROUND = HERE / "background_by_road_type.csv"
FREEWAYS = {"motorway", "motorway_link", "trunk", "trunk_link"}
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


def lanes(text):
    m = re.match(r"\s*(\d+)", text or "")
    return int(m.group(1)) if m else None


def direction_lanes(s, d):
    """Lanes in one direction (d = +1 along the way, -1 against)."""
    total = lanes(s["lanes"])
    if s["oneway"] in ("yes", "true", "1", "-1"):
        n = total
    else:
        n = lanes(s["lanes_fwd"] if d == 1 else s["lanes_back"])
        if n is None and total:
            n = max(1, total // 2)
    n = n or DEFAULT_LANES.get(s["hw"], 1)
    # Freeway main lines are at least two lanes each way here: one-lane tags on short pieces (lane drops,
    # mis-tags) otherwise become false bottlenecks.
    return max(n, MIN_FREEWAY_LANES) if s["hw"] in ("motorway", "trunk") else n


def spread_points(names, tree, main_part, node_of):
    """For each tract, where its trips enter the network: [(network node, share)] for arrivals at work
    (job-weighted clusters of its census blocks) and for departures from home (clusters weighted by the
    workers living in each block), both from the LODES block-to-block flows. Clusters that snap to the
    same node are merged."""
    block = {}
    with gzip.open(XWALK, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            block[r["tabblk2020"]] = (r["trct"], float(r["blklatdd"]), float(r["blklondd"]))
    jobs, workers = defaultdict(float), defaultdict(float)
    tracts = set(names)
    with gzip.open(OD_BLOCKS, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if block[r["h_geocode"]][0] in tracts and block[r["w_geocode"]][0] in tracts:
                jobs[r["w_geocode"]] += int(r["S000"])
                workers[r["h_geocode"]] += int(r["S000"])

    def cluster(weights, k_max):
        by_tract = defaultdict(list)
        for b, n in weights.items():
            t, lat, lon = block[b]
            by_tract[t].append((lat, lon, n))
        out = {}
        for t in names:
            pts = by_tract.get(t)
            if not pts or len(pts) < 2:
                out[t] = [(node_of[t], 1.0)]
                continue
            lat, lon, w = (np.array(c) for c in zip(*pts))
            x, y = to_m.transform(lon, lat)
            xy = np.column_stack([x, y])
            k = min(k_max, len(pts))
            reps = np.repeat(xy, np.maximum(1, np.round(w / w.sum() * 200).astype(int)), axis=0)  # by weight
            centres, _ = kmeans2(reps, k, minit="++", seed=1)
            lab = np.argmin(((xy[:, None, :] - centres[None, :, :]) ** 2).sum(-1), axis=1)
            share = defaultdict(float)
            for c in range(k):
                m = lab == c
                if m.any():
                    cx, cy = np.average(xy[m], axis=0, weights=w[m])
                    share[int(main_part[tree.query([cx, cy])[1]])] += w[m].sum() / w.sum()
            out[t] = list(share.items())
        return out

    work = cluster(jobs, WORK_POINTS)
    home = cluster(workers, HOME_POINTS) if HOME_POINTS > 1 else {t: [(node_of[t], 1.0)] for t in names}
    return work, home


def spread_work_points(names, tree, main_part, node_of):
    """Arrival points only (kept for bottlenecks.py)."""
    return spread_points(names, tree, main_part, node_of)[0]


def car_trip_rates(names, scale=1.0):
    """Peak-hour car trips per commuter, by home tract: vehicles per worker (ACS B08301, carpools
    divided by their size) times the share leaving home 7:00-7:59 (ACS B08302); the region's figures
    where a tract has no data."""
    modes, dep = defaultdict(dict), defaultdict(dict)
    for r in read(MODES):
        modes[r["tract"]][r["variable"]] = int(r["workers"])
    for r in read(DEPARTURES):
        dep[r["tract"]][r["variable"]] = int(r["workers"])
    veh_num = {t: sum(modes[t].get(v, 0) * k for v, k in VEHICLES_PER_WORKER.items()) for t in modes}
    region_vpw = sum(veh_num.values()) / sum(modes[t].get("B08301_001", 0) for t in modes)
    region_peak = sum(sum(dep[t].get(v, 0) for v in PEAK_VARS) for t in dep) / sum(dep[t].get("B08302_001", 0)
                                                                                     for t in dep)
    rate = {}
    for t in names:
        tot, dtot = modes[t].get("B08301_001", 0), dep[t].get("B08302_001", 0)
        vpw = veh_num.get(t, 0) / tot if tot else region_vpw
        pk = sum(dep[t].get(v, 0) for v in PEAK_VARS) / dtot if dtot else region_peak
        rate[t] = vpw * pk * scale
    return rate


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


_shared = {}


def _start_worker(ev, indptr, n, keys):
    _shared.update(ev=ev, indptr=indptr, n=n, keys=keys)


def _load_part(job):
    """All-or-nothing volumes for some of the home points, in a worker process (--workers)."""
    cost, demand = job
    n, keys = _shared["n"], _shared["keys"]
    G = csr_matrix((cost, _shared["ev"], _shared["indptr"]), shape=(n, n))
    return load_paths(G, demand, keys, n)


def load_paths(G, demand, keys, n):
    """Every trip on its fastest route at the costs in G. Returns volumes by road direction."""
    load = np.zeros(len(keys))
    for src, dests in demand.items():
        dist, pred = dijkstra(G, indices=src, return_predecessors=True)
        cur = np.array(list(dests.keys()))
        w = np.array(list(dests.values()))
        ok = np.isfinite(dist[cur]) & (cur != src)
        cur, w = cur[ok], w[ok]
        sf, st, sw = [], [], []
        while len(cur):
            p = pred[cur]
            sf.append(p); st.append(cur); sw.append(w)
            more = p != src
            cur, w = p[more], w[more]
        if sf:
            f_, t_ = np.concatenate(sf), np.concatenate(st)
            np.add.at(load, np.searchsorted(keys, f_.astype(np.int64) * n + t_), np.concatenate(sw))
    return load


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scale", type=float, default=1.0, help="multiply demand (default 1)")
    ap.add_argument("--max-iter", type=int, default=MAX_ITER, help=f"most rounds (default {MAX_ITER})")
    ap.add_argument("--no-background", action="store_true", help="leave out background traffic")
    ap.add_argument("--single-home-point", action="store_true", help="load each home tract at one point, "
                    "as before HOME_POINTS (for comparison)")
    ap.add_argument("--out", default="", help="suffix for output files, for test runs")
    ap.add_argument("--demand", help="CSV of home_tract, work_tract, car_trips (peak-hour vehicles) to route "
                    "instead of the observed commute (feedback.py writes these)")
    ap.add_argument("--skims", action="store_true", help="also write tract-to-tract driving times, free-flow and "
                    "congested, to raw/car_skims<suffix>.npz")
    ap.add_argument("--skims-only", action="store_true", help="don't route: read the congested times of an "
                    "earlier run from raw/ue_directions<suffix>.csv and write its skims")
    ap.add_argument("--lots-only", action="store_true", help="with --skims-only: write only the park-and-ride "
                    "lot skims")
    ap.add_argument("--external", action="store_true", help="with --skims-only: write raw/external_delay<suffix>.npz, "
                    "for each tract pair the minutes of delay one more vehicle on its fastest route adds for all the "
                    "other vehicles (commuters and background) at that run's equilibrium")
    ap.add_argument("--toll-refs", default="", help="freeways to toll, comma-separated, for example \"I 5,I 90\" "
                    "(needs --toll-min-per-km and --out)")
    ap.add_argument("--toll-min-per-km", type=float, default=0.0, help="toll on their main lanes, as the minutes per "
                    "km a driver would trade for it (toll divided by value of time). It changes the routes drivers "
                    "choose, and is not counted as driving time in any output")
    ap.add_argument("--workers", type=int, default=1, help="processes to share the routing between (default 1)")
    args = ap.parse_args()
    if args.toll_min_per_km and not (args.toll_refs and args.out):
        ap.error("--toll-min-per-km needs --toll-refs, and --out so the untolled results aren't overwritten")
    args.skims = args.skims or args.skims_only
    with open(RAW / "graph.pickle", "rb") as f:  # our own file, written by assign.py
        segs, lines_, coords = pickle.load(f)
    n = len(coords)

    eu, ev, t0, cap, eseg, edir = [], [], [], [], [], []
    for i, s in enumerate(segs):
        minutes = max(s["km"] / s["kmh"] * 60, 1e-4)
        dirs = (1,) if s["oneway"] in ("yes", "true", "1") else (-1,) if s["oneway"] == "-1" else (1, -1)
        for d in dirs:
            a, b = (s["u"], s["v"]) if d == 1 else (s["v"], s["u"])
            if a != b:
                eu.append(a); ev.append(b); t0.append(minutes); eseg.append(i); edir.append(d)
                cap.append(direction_lanes(s, d) * CAPACITY_PER_LANE[s["hw"]])
    eu, ev, t0, cap, eseg, edir = map(np.array, (eu, ev, t0, cap, eseg, edir))
    order = np.lexsort((t0, ev, eu))
    first = np.ones(len(order), bool)
    first[1:] = (eu[order][1:] != eu[order][:-1]) | (ev[order][1:] != ev[order][:-1])
    keep = order[first]
    eu, ev, t0, cap, eseg, edir = eu[keep], ev[keep], t0[keep], cap[keep].astype(float), eseg[keep], edir[keep]
    G = csr_matrix((t0, (eu, ev)), shape=(n, n))
    assert np.array_equal(G.indices, ev) and np.allclose(G.data, t0), "edge order must match the matrix"
    keys = eu.astype(np.int64) * n + ev

    # Tracts snapped to the largest strongly connected part of the network, as in assign.py.
    _, label = connected_components(G, directed=True, connection="strong")
    main_part = np.flatnonzero(label == np.bincount(label).argmax())
    nx_, ny_ = to_m.transform(coords[main_part, 1], coords[main_part, 0])
    tree = cKDTree(np.column_stack([nx_, ny_]))
    tr = {r["tract"]: r for r in read(TRACTS) if r["year"] == "2024"}
    names = sorted(tr)
    tx, ty = to_m.transform([float(tr[t]["lon"]) for t in names], [float(tr[t]["lat"]) for t in names])
    snap_m, snap_i = tree.query(np.column_stack([tx, ty]))
    node_of = {t: int(main_part[k]) for t, k in zip(names, snap_i)}
    left_out = {t for t, m in zip(names, snap_m) if m > MAX_SNAP_M}

    rate = car_trip_rates(names, args.scale)
    work_points, home_points = spread_points(names, tree, main_part, node_of)
    if args.single_home_point:
        home_points = {t: [(node_of[t], 1.0)] for t in names}
    demand = defaultdict(dict)
    if args.demand:  # car trips already worked out (feedback.py), not observed workers
        od = ((r["home_tract"], r["work_tract"], float(r["car_trips"])) for r in read(args.demand))
    else:
        od = ((r["home_tract"], r["work_tract"], int(r["workers"]) * rate[r["home_tract"]]) for r in read(FLOWS))
    for h, w, trips in od:
        if h != w and h not in left_out and w not in left_out and trips > 0:
            for hnode, hshare in home_points[h]:
                o = demand[hnode]
                for node, share in work_points[w]:
                    o[node] = o.get(node, 0) + trips * hshare * share
    print(f"Loading points: {len(demand):,} home points for {len(names)} tracts")
    total = sum(sum(d.values()) for d in demand.values())
    print(f"{len(eu):,} road directions; peak-hour commute car trips {total:,.0f}")

    pool, homes = None, list(demand.items())
    if args.workers > 1:
        parts = [dict(homes[i::args.workers]) for i in range(args.workers)]
        pool = ProcessPoolExecutor(args.workers, initializer=_start_worker, initargs=(ev, G.indptr, n, keys))

    def aon(cost):
        """All-or-nothing: every trip on its fastest route at these times. Returns edge volumes."""
        if pool is None:
            G.data = cost
            return load_paths(G, demand, keys, n)
        return sum(pool.map(_load_part, [(cost, part) for part in parts]))

    congests = np.array([segs[i]["hw"] not in UNCONGESTED for i in eseg])
    lanes_e = np.array([cap[e] / CAPACITY_PER_LANE[segs[eseg[e]]["hw"]] for e in range(len(eseg))])
    bg = np.zeros(len(eseg))  # background vehicles per hour on each road direction
    if BACKGROUND.exists() and not args.no_background:
        per_lane = {r["highway"]: float(r["background_vehicles_per_lane_hour"]) for r in read(BACKGROUND)}
        bg = np.array([per_lane.get(segs[i]["hw"], 0.0) for i in eseg]) * lanes_e * congests
        print(f"Background traffic: {bg @ np.array([segs[i]['km'] for i in eseg]):,.0f} vehicle-km in the hour")

    def time(x):
        return t0 * (1 + ALPHA * np.where(congests, (x + bg) / cap, 0.0) ** BETA)

    suffix = ("" if args.scale == 1 else f"_scale{args.scale:g}") + args.out
    if args.skims_only:
        r_ = read(RAW / f"ue_directions{suffix}.csv")
        assert len(r_) == len(eu) and all(int(a["segment"]) == eseg[e] and int(a["direction"]) == edir[e]
                                          for e, a in enumerate(r_)), "that run's road directions don't match"
        # times were written to 3 decimals; congested is never below free-flow, so the max restores tiny ones
        t_eq = np.maximum(t0, [float(a["equilibrium_min"]) for a in r_])
        if args.external:
            vol = np.array([float(a["volume_equilibrium"]) + float(a["background_volume"]) for a in r_])
            # a vehicle added on a road direction slows every vehicle there: marginal external delay = volume x dt/dvolume
            # (BPR: t = t0 (1 + alpha (v/cap)^beta), so dt/dv = t0 alpha beta (v/cap)^(beta-1) / cap), in minutes per vehicle
            ext = np.where(congests, vol * t0 * ALPHA * BETA * (vol / cap) ** (BETA - 1) / cap, 0.0)
            write_external(G, t_eq, ext, keys, n, names, left_out, home_points, work_points, suffix)
            return
        if not args.lots_only:
            write_skims(G, t0, t_eq, names, left_out, home_points, work_points, suffix)
        write_lot_skims(G, t0, t_eq, names, left_out, home_points, tree, main_part, suffix)
        return

    tolled = {r_.strip() for r_ in args.toll_refs.split(",") if r_.strip()}
    toll = np.array([args.toll_min_per_km * segs[i]["km"] if segs[i]["hw"] == "motorway"
                     and tolled & set((segs[i]["ref"] or "").split(";")) else 0.0 for i in eseg])
    if args.toll_min_per_km:
        print(f"Tolling {sum(segs[i]['km'] for i, c in zip(eseg, toll) if c):,.0f} direction-km of {sorted(tolled)}")

    x = aon(t0 + toll)
    x_aon = x.copy()
    hist = []
    for it in range(1, args.max_iter + 1):
        t = time(x) + toll  # what drivers weigh up: minutes, plus any toll in minutes
        y = aon(t.copy())
        gap = float((x @ t - y @ t) / (x @ t))
        hist.append({"iteration": it, "relative_gap": f"{gap:.5f}", "vehicle_hours": f"{x @ (t - toll) / 60:.0f}"})
        print(f"  round {it}: relative gap {gap:.4f}, vehicle-hours {x @ (t - toll) / 60:,.0f}")
        if gap < GAP:
            break
        d = y - x
        lo, hi = 0.0, 1.0  # line search on the Beckmann objective: find where its slope is zero
        for _ in range(25):
            mid = (lo + hi) / 2
            if d @ (time(x + mid * d) + toll) > 0:
                hi = mid
            else:
                lo = mid
        x = x + (lo + hi) / 2 * d
    t = time(x)

    def per_segment(v):
        out = np.zeros(len(segs))
        np.add.at(out, eseg, v)
        return out

    vc = (x + bg) / cap
    vc_aon = (x_aon + bg) / cap
    km = np.array([segs[i]["km"] for i in eseg])
    seg_aon, seg_ue = per_segment(x_aon), per_segment(x)
    seg_vc = np.zeros(len(segs))
    np.maximum.at(seg_vc, eseg, vc)
    seg_vc_aon = np.zeros(len(segs))
    np.maximum.at(seg_vc_aon, eseg, vc_aon)
    seg_bg = per_segment(bg)
    with open(RAW / f"ue_directions{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["segment", "direction", "highway", "ref", "name", "km", "lanes", "capacity_per_hour",
                    "free_flow_min", "equilibrium_min", "volume_free_flow_routes", "volume_equilibrium",
                    "background_volume"])
        for e in range(len(eu)):
            s = segs[eseg[e]]
            w.writerow([eseg[e], edir[e], s["hw"], s["ref"], s["name"], f"{s['km']:.4f}", int(cap[e] /
                        CAPACITY_PER_LANE[s["hw"]]), int(cap[e]), f"{t0[e]:.3f}", f"{t[e]:.3f}",
                        round(x_aon[e], 1), round(x[e], 1), round(bg[e], 1)])
    groups = {"Freeways": {"motorway", "trunk"}, "Freeway ramps": {"motorway_link", "trunk_link"},
              "Primary arterials": {"primary", "primary_link"}, "Secondary arterials": {"secondary", "secondary_link"},
              "Collectors": {"tertiary", "tertiary_link"},
              "Local streets": {"unclassified", "residential", "living_street"}}
    hw = np.array([segs[i]["hw"] for i in eseg])
    rows = []
    for name, kinds in groups.items():
        m = np.isin(hw, list(kinds))
        row = {"road_type": name, "direction_km": round(km[m].sum()),
               "capacity_vehicle_km_per_hour": round((cap * km)[m].sum())}
        row["background_vehicle_km"] = round((bg * km)[m].sum())
        for label, v in (("free_flow_routes", x_aon + bg), ("equilibrium", x + bg)):
            r_ = v[m] / cap[m]
            row[f"vehicle_km_{label}"] = round((v * km)[m].sum())
            row[f"share_of_capacity_used_{label}"] = f"{(v * km)[m].sum() / (cap * km)[m].sum():.3f}"
            row[f"km_over_80pct_{label}"] = round(km[m][r_ > 0.8].sum())
            row[f"km_over_capacity_{label}"] = round(km[m][r_ > 1].sum())
        rows.append(row)
    with open(HERE / f"capacity_by_road_type{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    worst = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])  # road -> km over capacity (ue, aon), max ratio (ue, aon)
    for e in range(len(eu)):
        s = segs[eseg[e]]
        label = s["ref"] or s["name"]
        if not label:
            continue
        acc = worst[label]
        if vc[e] > 1:
            acc[0] += km[e]
        if vc_aon[e] > 1:
            acc[1] += km[e]
        acc[2] = max(acc[2], vc[e])
        acc[3] = max(acc[3], vc_aon[e])
    with open(HERE / f"roads_over_capacity{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["road", "direction_km_over_capacity_equilibrium", "direction_km_over_capacity_free_flow_routes",
                    "max_volume_capacity_ratio_equilibrium", "max_volume_capacity_ratio_free_flow_routes"])
        for label, (a1, a2, m1, m2) in sorted(worst.items(), key=lambda kv: -kv[1][0])[:40]:
            if a1 > 0 or a2 > 0:
                w.writerow([label, f"{a1:.1f}", f"{a2:.1f}", f"{m1:.2f}", f"{m2:.2f}"])
    with open(RAW / f"ue_segments{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["segment", "highway", "ref", "name", "peak_aon", "peak_ue", "max_volume_capacity_ratio",
                    "max_volume_capacity_ratio_free_flow_routes", "peak_background"])
        for i, s in enumerate(segs):
            w.writerow([i, s["hw"], s["ref"], s["name"], round(seg_aon[i], 1), round(seg_ue[i], 1), f"{seg_vc[i]:.3f}",
                        f"{seg_vc_aon[i]:.3f}", round(seg_bg[i], 1)])
    km = np.array([segs[i]["km"] for i in eseg])
    fw = np.array([segs[i]["hw"] in FREEWAYS for i in eseg])
    summary = {
        "demand_scale": args.scale, "peak_hour_car_trips": round(total), "rounds": len(hist),
        "final_relative_gap": hist[-1]["relative_gap"],
        "vehicle_km_free_flow_routes": round(x_aon @ km), "vehicle_km_equilibrium": round(x @ km),
        "freeway_share_of_vehicle_km_free_flow": f"{(x_aon * km)[fw].sum() / (x_aon @ km):.3f}",
        "freeway_share_of_vehicle_km_equilibrium": f"{(x * km)[fw].sum() / (x @ km):.3f}",
        "vehicle_hours_if_no_congestion_free_flow_routes": round(x_aon @ t0 / 60),
        "vehicle_hours_equilibrium": round(x @ t / 60),
        "background_vehicle_km": round(bg @ km),
        "background_vehicle_hours_equilibrium": round(bg @ t / 60),
        "background_vehicle_hours_if_no_congestion": round(bg @ t0 / 60),
        "average_trip_minutes_equilibrium": f"{x @ t / total:.1f}",
        "average_trip_minutes_no_congestion": f"{x_aon @ t0 / total:.1f}",
        "road_directions_over_capacity_equilibrium": int((vc > 1).sum()),
        "freeway_km_over_capacity_equilibrium": round(km[(vc > 1) & fw].sum()),
        "max_volume_capacity_ratio_free_flow_routes": f"{vc_aon.max():.2f}",
        "max_volume_capacity_ratio_equilibrium": f"{vc.max():.2f}"}
    with open(HERE / f"congestion_summary{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["measure", "value"])
        w.writerows(summary.items())
    with open(HERE / f"congestion_iterations{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(hist[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(hist)
    for k, v in summary.items():
        print(f"{k}: {v}")
    if args.skims:
        write_skims(G, t0, t, names, left_out, home_points, work_points, suffix)
        write_lot_skims(G, t0, t, names, left_out, home_points, tree, main_part, suffix)


def write_skims(G, t0, t, names, left_out, home_points, work_points, suffix):
    """Driving minutes between every pair of tracts on this network, with free-flow and with congested
    times: the average over the tract's home points (weighted by their workers) and work points (by
    their jobs) of the fastest route's time. Tracts left out of routing get no times (NaN)."""
    T = len(names)
    col = {}
    for j, w in enumerate(names):
        if w not in left_out:
            for node, share in work_points[w]:
                col.setdefault(node, []).append((j, share))
    nodes = np.array(sorted(col))
    W = np.zeros((len(nodes), T))
    for k, node in enumerate(nodes):
        for j, share in col[node]:
            W[k, j] += share
    out = {}
    for label, cost in (("free_flow_min", t0), ("congested_min", t)):
        G.data = cost.copy()
        M = np.full((T, T), np.nan)
        for i, h in enumerate(names):
            if h in left_out:
                continue
            pts = home_points[h]
            dist = dijkstra(G, indices=[p for p, _ in pts])
            dist = np.atleast_2d(dist)[:, nodes]
            row = np.zeros(T)
            for k, (_, share) in enumerate(pts):
                d = dist[k]
                ok = np.isfinite(d)
                row += share * np.where(W.sum(axis=0) > 0, (np.where(ok, d, 0)[:, None] * W).sum(axis=0) /
                                        np.maximum((ok[:, None] * W).sum(axis=0), 1e-12), np.nan)
            M[i] = row
        np.fill_diagonal(M, np.nan)
        out[label] = M
        print(f"Skims, {label}: done")
    np.savez_compressed(RAW / f"car_skims{suffix}.npz", tracts=np.array(names), **out)
    print(f"Wrote raw/car_skims{suffix}.npz")


def write_external(G, t, ext, keys, n, names, left_out, home_points, work_points, suffix):
    """For each pair of tracts, the external delay (minutes, summed over all other vehicles) of one more vehicle on the
    fastest congested route: the route's roads' marginal external delays added up, averaged over the home tract's
    points (by their workers) and the work tract's points (by their jobs) as write_skims does."""
    T = len(names)
    col = {}
    for j, w in enumerate(names):
        if w not in left_out:
            for node, share in work_points[w]:
                col.setdefault(node, []).append((j, share))
    nodes = np.array(sorted(col))
    W = np.zeros((len(nodes), T))
    for k, node in enumerate(nodes):
        for j, share in col[node]:
            W[k, j] += share
    G.data = t.copy()
    M = np.full((T, T), np.nan)
    for i, h in enumerate(names):
        if h in left_out:
            continue
        pts = home_points[h]
        row = np.zeros(T)
        for src, share in pts:
            dist, pred = dijkstra(G, indices=src, return_predecessors=True)
            cum = np.zeros(len(nodes))
            cur = nodes.copy()
            pos = np.arange(len(nodes))
            alive = np.isfinite(dist[cur]) & (cur != src)
            cur, pos = cur[alive], pos[alive]
            while len(cur):  # walk every work point back to the home point, adding each road direction's external delay
                p = pred[cur]
                cum[pos] += ext[np.searchsorted(keys, p.astype(np.int64) * n + cur)]
                more = p != src
                cur, pos = p[more], pos[more]
            ok = np.isfinite(dist[nodes])
            row += share * np.where(W.sum(axis=0) > 0, (np.where(ok, cum, 0)[:, None] * W).sum(axis=0) /
                                    np.maximum((ok[:, None] * W).sum(axis=0), 1e-12), np.nan)
        M[i] = row
        if (i + 1) % 100 == 0:
            print(f"External delay: {i + 1} of {T} home tracts", flush=True)
    np.fill_diagonal(M, np.nan)
    np.savez_compressed(RAW / f"external_delay{suffix}.npz", tracts=np.array(names), external_min=M)
    print(f"Wrote raw/external_delay{suffix}.npz")


def write_lot_skims(G, t0, t, names, left_out, home_points, tree, main_part, suffix):
    """Driving minutes, free-flow and congested, from each home tract (the average over its home
    points, weighted by their workers) to each park-and-ride lot in PSRC's LOT_YEAR count (snapped to
    the nearest node of the network). Skipped if the park-and-ride dataset hasn't been fetched."""
    if not LOTS.exists():
        print(f"No park-and-ride lots at {LOTS}: lot skims skipped")
        return
    lots = [r for r in read(LOTS) if r["data_year"] == LOT_YEAR and r["lat"] and int(r["capacity"] or 0) > 0]
    lx, ly = to_m.transform([float(r["lon"]) for r in lots], [float(r["lat"]) for r in lots])
    snap_m, snap_i = tree.query(np.column_stack([lx, ly]))
    keep = snap_m <= MAX_SNAP_M
    lots = [r for r, k in zip(lots, keep) if k]
    nodes = main_part[snap_i[keep]]
    out = {}
    for label, cost in (("free_flow_min", t0), ("congested_min", t)):
        G.data = cost.copy()
        M = np.full((len(names), len(lots)), np.nan)
        for i, h in enumerate(names):
            if h in left_out:
                continue
            pts = home_points[h]
            dist = np.atleast_2d(dijkstra(G, indices=[p for p, _ in pts]))[:, nodes]
            share = np.array([s for _, s in pts])
            ok = np.isfinite(dist)
            M[i] = np.where(ok.any(axis=0), (np.where(ok, dist, 0) * share[:, None]).sum(axis=0) /
                            np.maximum((ok * share[:, None]).sum(axis=0), 1e-12), np.nan)
        out[label] = M
        print(f"Lot skims, {label}: done")
    np.savez_compressed(RAW / f"lot_skims{suffix}.npz", tracts=np.array(names),
                        lots=np.array([r["prasset_id"] for r in lots]), **out)
    print(f"Wrote raw/lot_skims{suffix}.npz: {len(names)} tracts to {len(lots)} park-and-ride lots "
          f"({(~keep).sum()} lots too far from the network left out)")


if __name__ == "__main__":
    main()
