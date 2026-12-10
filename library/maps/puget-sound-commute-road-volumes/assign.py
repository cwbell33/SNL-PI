"""Route every commute between census tracts over the road network and count
how many commute trips use each road segment on a weekday.

Needs Python 3.9+, numpy, scipy, pyproj and pyosmium (python -m pip install osmium).
Run from the repository folder, after the fetch scripts of the LODES dataset and
the travel-time dataset (for the OpenStreetMap file):

    python library/datasets/puget-sound-commute-flows-lodes/fetch.py
    python library/datasets/puget-sound-tract-travel-times/fetch.py
    python library/maps/puget-sound-commute-road-volumes/assign.py

Method: all-or-nothing assignment. Each commuter drives the fastest route at
free-flow speeds; traffic doesn't slow anyone down or push anyone onto another
route. Morning trips go from the home tract's point to the work tract's point and
evening trips come back, each on its own fastest route (one-way streets differ).

Inputs:
- Observed 2024 commute flows between different tracts (LODES primary jobs), from
  ../../datasets/puget-sound-commute-flows-lodes/raw/tract_flows_full_2024.csv;
- tract points from that dataset's tracts.csv;
- OpenStreetMap roads from ../../datasets/puget-sound-tract-travel-times/raw/.

Road speeds: the OpenStreetMap maxspeed tag where present, otherwise the default
for the road's class in DEFAULT_MPH below. Those defaults are this script's
assumptions, not from a source; time_check.csv compares the result with r5py.

Writes into raw/ next to this file (not committed; about 100 MB):
- segments.csv: one row per road segment between intersections, with its
  OpenStreetMap way, class, name, length, speed, and weekday commute trips in each
  direction: commuters as if all drove (trips_*), and vehicles (vehicles_*), which
  weight each commuter by their home tract's vehicles per worker (ACS B08301;
  ../../datasets/puget-sound-tract-commute-modes);
- segment_lines.npy: each segment's coordinates, for map.py;
- graph_times.csv: fastest driving time between every pair of tracts on this
  network, to compare with the r5py car times;
- morning_by_departure.npy and departure_bands.txt: morning (home-to-work) vehicles
  on each segment, split by the time commuters leave home, using each home tract's
  mix of departure times from the ACS (../../datasets/puget-sound-tract-departure-times).
It also writes (committed) top_roads.csv: vehicle-kilometres of commute travel
by road name or route number (and commuter-kilometres if all drove); and time_check.csv: how this network's fastest
times compare with the r5py car times in the travel-time dataset.
"""
import csv
import math
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import osmium
from pyproj import Transformer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE.parent.parent / "datasets"
OSM = DATA / "puget-sound-tract-travel-times" / "raw" / "washington-latest.osm.pbf"
FLOWS = DATA / "puget-sound-commute-flows-lodes" / "raw" / "tract_flows_full_2024.csv"
TRACTS = DATA / "puget-sound-commute-flows-lodes" / "tracts.csv"
DEPARTURES = DATA / "puget-sound-tract-departure-times" / "raw" / "departure_times_full.csv"
MODES = DATA / "puget-sound-tract-commute-modes" / "raw" / "commute_modes_full.csv"
# Vehicles per commuter in each kind of car trip (ACS B08301). Carpools of 5-6 and 7 or more are
# our assumptions (5.5 and 7 people); taxis and ride-hailing count one vehicle per rider.
VEHICLES_PER_WORKER = {"B08301_003": 1, "B08301_005": 1 / 2, "B08301_006": 1 / 3, "B08301_007": 1 / 4,
                       "B08301_008": 1 / 5.5, "B08301_009": 1 / 7, "B08301_016": 1, "B08301_017": 1}
# A box around King, Pierce and Snohomish counties with some margin (lon, lat).
BBOX = (-123.0, 46.6, -120.8, 48.35)
DEFAULT_MPH = {  # assumptions where OpenStreetMap has no maxspeed tag
    "motorway": 60, "trunk": 55, "primary": 40, "secondary": 35, "tertiary": 30,
    "motorway_link": 40, "trunk_link": 35, "primary_link": 30, "secondary_link": 30, "tertiary_link": 25,
    "unclassified": 30, "residential": 25, "living_street": 15,
}
NO_ACCESS = {"no", "private"}
KM_PER_MILE = 1.609344
# Tracts whose point is farther than this from the road network are left out: Vashon Island's two tracts,
# which have no road link to the mainland without the ferry.
MAX_SNAP_M = 4000


def parse_speed(tag, highway):
    """km/h from a maxspeed tag like '35 mph' or '50'; the class default otherwise."""
    if tag:
        parts = tag.replace("mph", " mph").split()
        try:
            v = float(parts[0])
            return v * KM_PER_MILE if "mph" in parts else v
        except (ValueError, IndexError):
            pass
    return DEFAULT_MPH[highway] * KM_PER_MILE


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(a))


def read_ways():
    """Drivable OpenStreetMap ways with any node inside BBOX: tags and node coordinates."""
    ways = []
    lo_lon, lo_lat, hi_lon, hi_lat = BBOX
    fp = osmium.FileProcessor(str(OSM)).with_locations().with_filter(osmium.filter.KeyFilter("highway"))
    for obj in fp:
        if not obj.is_way():
            continue
        tags = obj.tags
        hw = tags.get("highway")
        if hw not in DEFAULT_MPH:
            continue
        if tags.get("access") in NO_ACCESS or tags.get("motor_vehicle") in NO_ACCESS \
                or tags.get("motorcar") in NO_ACCESS or tags.get("area") == "yes":
            continue
        try:
            pts = [(n.ref, n.lat, n.lon) for n in obj.nodes]
        except osmium.InvalidLocationError:
            continue
        if not any(lo_lat <= lat <= hi_lat and lo_lon <= lon <= hi_lon for _, lat, lon in pts):
            continue
        oneway = tags.get("oneway", "")
        if hw == "motorway" and oneway == "":
            oneway = "yes"
        if tags.get("junction") == "roundabout" and oneway == "":
            oneway = "yes"
        ways.append({"id": obj.id, "hw": hw, "name": tags.get("name", ""), "ref": tags.get("ref", ""),
                     "kmh": parse_speed(tags.get("maxspeed", ""), hw), "tagged": bool(tags.get("maxspeed")),
                     "oneway": oneway, "lanes": tags.get("lanes", ""), "lanes_fwd": tags.get("lanes:forward", ""),
                     "lanes_back": tags.get("lanes:backward", ""), "pts": pts})
    return ways


def build_graph(ways):
    """Split ways at shared nodes into segments; return segments and directed edges."""
    use = defaultdict(int)
    for w in ways:
        for k, (ref, _, _) in enumerate(w["pts"]):
            use[ref] += 2 if k in (0, len(w["pts"]) - 1) else 1
    node_id, coords = {}, []

    def nid(ref, lat, lon):
        if ref not in node_id:
            node_id[ref] = len(coords)
            coords.append((lat, lon))
        return node_id[ref]

    segs, lines = [], []
    for w in ways:
        pts = w["pts"]
        start = 0
        for k in range(1, len(pts)):
            if use[pts[k][0]] >= 2 or k == len(pts) - 1:
                piece = pts[start:k + 1]
                km = sum(haversine_km(a[1], a[2], b[1], b[2]) for a, b in zip(piece, piece[1:]))
                segs.append({"way": w["id"], "hw": w["hw"], "name": w["name"], "ref": w["ref"],
                             "kmh": w["kmh"], "tagged": w["tagged"], "oneway": w["oneway"], "km": km,
                             "lanes": w["lanes"], "lanes_fwd": w["lanes_fwd"], "lanes_back": w["lanes_back"],
                             "u": nid(*piece[0]), "v": nid(*piece[-1])})
                lines.append(np.array([(lat, lon) for _, lat, lon in piece], dtype=np.float32))
                start = k
    return segs, lines, np.array(coords)


def main():
    if not OSM.exists() or not FLOWS.exists():
        sys.exit("Run the fetch scripts of the LODES and travel-time datasets first")
    RAW.mkdir(exist_ok=True)
    cache = RAW / "graph.pickle"  # our own file, written below; delete it after changing the road rules
    if cache.exists():
        with open(cache, "rb") as f:
            segs, lines, coords = pickle.load(f)
    else:
        print("Reading OpenStreetMap roads (a few minutes)")
        segs, lines, coords = build_graph(read_ways())
        with open(cache, "wb") as f:
            pickle.dump((segs, lines, coords), f)
    n = len(coords)
    print(f"{len(segs):,} segments, {n:,} nodes; "
          f"{sum(s['tagged'] for s in segs) / len(segs):.0%} of segments have a maxspeed tag")

    # Directed edges: (from node, to node, minutes, segment index, direction +1 along the way / -1 against)
    eu, ev, ew, eseg, edir = [], [], [], [], []
    for i, s in enumerate(segs):
        minutes = s["km"] / s["kmh"] * 60
        if s["oneway"] in ("yes", "true", "1"):
            dirs = (1,)
        elif s["oneway"] == "-1":
            dirs = (-1,)
        else:
            dirs = (1, -1)
        for d in dirs:
            a, b = (s["u"], s["v"]) if d == 1 else (s["v"], s["u"])
            if a != b:
                eu.append(a); ev.append(b); ew.append(max(minutes, 1e-6)); eseg.append(i); edir.append(d)
    eu, ev, ew, eseg, edir = map(np.array, (eu, ev, ew, eseg, edir))
    # Keep the cheapest of parallel edges between the same two nodes.
    order = np.lexsort((ew, ev, eu))
    first = np.ones(len(order), bool)
    first[1:] = (eu[order][1:] != eu[order][:-1]) | (ev[order][1:] != ev[order][:-1])
    keep = order[first]
    eu, ev, ew, eseg, edir = eu[keep], ev[keep], ew[keep], eseg[keep], edir[keep]
    G = csr_matrix((ew, (eu, ev)), shape=(n, n))

    # Snap tract points to the nearest node of the largest strongly connected part of the network.
    _, label = connected_components(G, directed=True, connection="strong")
    main_part = np.flatnonzero(label == np.bincount(label).argmax())
    to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    nx, ny = to_m.transform(coords[main_part, 1], coords[main_part, 0])
    tree = cKDTree(np.column_stack([nx, ny]))
    tracts = {}
    with open(TRACTS, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tracts[r["tract"]] = (float(r["lat"]), float(r["lon"]))
    names = sorted(tracts)
    tx, ty = to_m.transform([tracts[t][1] for t in names], [tracts[t][0] for t in names])
    snap_m, snap_idx = tree.query(np.column_stack([tx, ty]))
    node_of = {t: int(main_part[k]) for t, k in zip(names, snap_idx)}
    far = [(t, round(m)) for t, m in zip(names, snap_m) if m > 1000]
    print(f"Tract points more than 1 km from the main road network: {far}")
    left_out = {t for t, m in zip(names, snap_m) if m > MAX_SNAP_M}

    flows = defaultdict(dict)  # origin tract -> {destination tract: workers}
    skipped = 0
    with open(FLOWS, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["home_tract"] != r["work_tract"]:
                if r["home_tract"] in left_out or r["work_tract"] in left_out:
                    skipped += int(r["workers"])
                    continue
                flows[r["home_tract"]][r["work_tract"]] = int(r["workers"])
    back = defaultdict(dict)
    for h, dests in flows.items():
        for w, k in dests.items():
            back[w][h] = k

    load = np.zeros(len(eu))  # commuters, as if all drove
    vload = np.zeros(len(eu))  # vehicles: commuters times their home tract's vehicles per worker
    graph_minutes = {}

    # Vehicles per worker in each home tract (ACS B08301): car trips, counting carpools, divided by all
    # workers, including those who work from home or go by transit, foot or bike.
    vehicles = {t: 1.0 for t in names}
    if MODES.exists():
        m = defaultdict(dict)
        with open(MODES, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                m[r["tract"]][r["variable"]] = int(r["workers"])
        num = {t: sum(m[t].get(v, 0) * k for v, k in VEHICLES_PER_WORKER.items()) for t in m}
        region_rate = sum(num.values()) / sum(m[t].get("B08301_001", 0) for t in m)
        for t in names:
            tot = m.get(t, {}).get("B08301_001", 0)
            vehicles[t] = num[t] / tot if tot > 0 else region_rate  # no workers estimated: region's rate
        print(f"Vehicles per worker: region {region_rate:.3f}")
    else:
        print(f"No commute modes at {MODES}; counting every commuter as a car")
    keys = eu.astype(np.int64) * n + ev  # edges are sorted by (from, to), so keys are sorted
    tract_nodes = np.array([node_of[t] for t in names])

    # Morning trips by the time they leave home: each home tract's mix of departure times (ACS B08302).
    band_names, shares = [], {}
    if DEPARTURES.exists():
        counts = defaultdict(dict)
        with open(DEPARTURES, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["variable"] != "B08302_001":
                    counts[r["tract"]][r["band"]] = int(r["workers"])
                    if r["band"] not in band_names:
                        band_names.append(r["band"])
        region = np.array([sum(c.get(b, 0) for c in counts.values()) for b in band_names], float)
        for t in names:
            v = np.array([counts.get(t, {}).get(b, 0) for b in band_names], float)
            shares[t] = v / v.sum() if v.sum() > 0 else region / region.sum()  # no estimate: region's mix
    else:
        print(f"No departure times at {DEPARTURES}; skipping time of day")
    band_load = np.zeros((len(band_names), len(eu)))

    def assign(od, record_times):  # record_times: morning trips, from home (od keys are home tracts)
        for count, (o, dests) in enumerate(sorted(od.items())):
            src = node_of[o]
            dist, pred = dijkstra(G, indices=src, return_predecessors=True)
            if record_times:
                for d, m in zip(names, dist[tract_nodes]):
                    graph_minutes[(o, d)] = m
            # Walk every destination's route back to the origin at once, one step per loop.
            cur = np.array([node_of[d] for d in dests])
            w = np.array(list(dests.values()), dtype=float)
            # Vehicles: the home tract's rate; home is the origin in the morning, the destination at night.
            rate = np.array([vehicles[o] if record_times else vehicles[d] for d in dests])
            wv = w * rate
            ok = np.isfinite(dist[cur]) & (cur != src)
            cur, w, wv = cur[ok], w[ok], wv[ok]
            steps_from, steps_to, steps_w, steps_v = [], [], [], []
            while len(cur):
                p = pred[cur]
                steps_from.append(p)
                steps_to.append(cur)
                steps_w.append(w)
                steps_v.append(wv)
                more = p != src
                cur, w, wv = p[more], w[more], wv[more]
            if steps_from:
                f, t = np.concatenate(steps_from), np.concatenate(steps_to)
                ww, vv = np.concatenate(steps_w), np.concatenate(steps_v)
                idx = np.searchsorted(keys, f.astype(np.int64) * n + t)
                np.add.at(load, idx, ww)
                np.add.at(vload, idx, vv)
                if record_times and band_names:  # morning vehicles: split by the home tract's departure mix
                    used, inverse = np.unique(idx, return_inverse=True)
                    per_edge = np.bincount(inverse, weights=vv)
                    band_load[:, used] += shares[o][:, None] * per_edge[None, :]
            if count % 100 == 0:
                print(f"  {count} of {len(od)} tracts routed")

    print("Morning trips, home to work")
    assign(flows, True)
    print("Evening trips, work to home")
    assign(back, False)

    seg_fwd, seg_back = np.zeros(len(segs)), np.zeros(len(segs))
    np.add.at(seg_fwd, eseg[edir == 1], load[edir == 1])
    np.add.at(seg_back, eseg[edir == -1], load[edir == -1])
    veh_fwd, veh_back = np.zeros(len(segs)), np.zeros(len(segs))
    np.add.at(veh_fwd, eseg[edir == 1], vload[edir == 1])
    np.add.at(veh_back, eseg[edir == -1], vload[edir == -1])
    with open(RAW / "segments.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["segment", "osm_way", "highway", "name", "ref", "oneway", "km", "kmh", "speed_tagged",
                    "trips_along_way", "trips_against_way", "trips_total",
                    "vehicles_along_way", "vehicles_against_way", "vehicles_total"])
        for i, s in enumerate(segs):
            w.writerow([i, s["way"], s["hw"], s["name"], s["ref"], s["oneway"], f"{s['km']:.4f}", f"{s['kmh']:.1f}",
                        int(s["tagged"]), round(seg_fwd[i]), round(seg_back[i]), round(seg_fwd[i] + seg_back[i]),
                        round(veh_fwd[i]), round(veh_back[i]), round(veh_fwd[i] + veh_back[i])])
    np.save(RAW / "segment_lines.npy", np.array(lines, dtype=object), allow_pickle=True)
    if band_names:  # morning vehicles on each segment (both directions together), by departure band
        seg_band = np.zeros((len(band_names), len(segs)))
        for b in range(len(band_names)):
            np.add.at(seg_band[b], eseg, band_load[b])
        np.save(RAW / "morning_by_departure.npy", seg_band)
        with open(RAW / "departure_bands.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(band_names) + "\n")
    with open(RAW / "graph_times.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["from_id", "to_id", "graph_min"])
        for (o, d), m in graph_minutes.items():
            if o != d:
                w.writerow([o, d, f"{m:.1f}"])

    vkm, pkm = defaultdict(float), defaultdict(float)
    for i, s in enumerate(segs):
        label_ = s["ref"] or s["name"] or f"(unnamed {s['hw']})"
        vkm[label_] += (veh_fwd[i] + veh_back[i]) * s["km"]
        pkm[label_] += (seg_fwd[i] + seg_back[i]) * s["km"]
    total, ptotal = sum(vkm.values()), sum(pkm.values())
    with open(HERE / "top_roads.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["road", "commute_vehicle_km_per_weekday", "share_of_all", "commuter_km_if_all_drove"])
        for name, v in sorted(vkm.items(), key=lambda x: -x[1])[:50]:
            w.writerow([name, round(v), f"{v / total:.4f}", round(pkm[name])])
    # Check: fastest times on this network against r5py's car times (same roads, R5's own speed rules).
    r5 = DATA / "puget-sound-tract-travel-times" / "raw" / "travel_times.csv"
    if r5.exists():
        a, b = [], []
        with open(r5, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                g = graph_minutes.get((r["from_id"], r["to_id"]))
                if r["car_min"] and g is not None and np.isfinite(g) and r["from_id"] not in left_out \
                        and r["to_id"] not in left_out:
                    a.append(g)
                    b.append(float(r["car_min"]))
        a, b = np.array(a), np.array(b)
        with open(HERE / "time_check.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["tract_pairs", "correlation", "median_ratio_this_network_to_r5py", "median_abs_diff_min"])
            w.writerow([len(a), f"{np.corrcoef(a, b)[0, 1]:.3f}", f"{np.median(a / b):.3f}",
                        f"{np.median(np.abs(a - b)):.1f}"])
    trips = sum(sum(d.values()) for d in flows.values())
    print(f"Assigned {trips:,} commuters, {2 * trips:,} trips; {ptotal:,.0f} commuter-km if all drove, "
          f"{total:,.0f} vehicle-km; "
          f"left out {skipped:,} commuters to or from {sorted(left_out)}")


if __name__ == "__main__":
    main()
