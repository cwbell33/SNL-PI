"""Lay every weekday-morning bus trip on the road model's links (step 1 of the transit estimate; transit.py is step 2).

Needs the travel-time dataset's timetables (13 January 2027) and the road model's files. About a minute. Run from the
repository folder:

    python library/analysis/autonomous-vehicle-congestion/buses.py

For every bus trip under way between 4 and 11 a.m., each stretch between two stops is matched to road links: a point every
STEP_KM along the route's drawn shape takes the nearest link within REACH_KM that runs the same way. Points with no such link
(local streets, bus-only roads, transit centers) are left unmatched, so they feel no traffic in the model.
Writes raw/buses.pickle (not committed: it is built from the agencies' feeds).
"""
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
LIB = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(LIB / "maps" / "puget-sound-commute-transit-routes"))
import scenarios as sc  # noqa: E402
import transit_assign as ta  # noqa: E402

GRAPH = LIB / "maps" / "puget-sound-commute-road-volumes" / "raw" / "graph.pickle"
STEP_KM = 0.02
REACH_KM = 0.025
SAME_WAY = np.cos(np.radians(40))
MORNING = (4 * 60, 11 * 60)


def along(xy, at):
    """Points, and the direction of travel, at distances `at` along a line."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    keep = np.r_[True, np.diff(d) > 1e-9]
    xy, d = xy[keep], d[keep]
    if len(d) < 2:
        return np.repeat(xy[:1], len(at), 0), np.zeros((len(at), 2))
    k = np.clip(np.searchsorted(d, at, "right") - 1, 0, len(d) - 2)
    way = np.diff(xy, axis=0)[k] / np.diff(d)[k][:, None]
    return xy[k] + way * (np.clip(at, 0, d[-1]) - d[k])[:, None], way


def length(xy):
    return float(np.hypot(*np.diff(xy, axis=0).T).sum())


def km_xy(lat, lon):
    x, y = ta.to_m.transform(np.asarray(lon, float), np.asarray(lat, float))
    return np.column_stack([x, y]) / 1000


def link_points(net):
    with open(GRAPH, "rb") as f:  # our own file, written by the road map's assign.py
        lines = pickle.load(f)[1]
    seg = np.asarray(net.seg)
    size = np.array([len(lines[s]) for s in seg])
    flat = np.vstack([lines[s] for s in seg])
    xy = km_xy(flat[:, 0], flat[:, 1])
    start = np.r_[0, np.cumsum(size)]
    a, b = km_xy(net.ends[:, 0], net.ends[:, 1]), km_xy(net.ends[:, 2], net.ends[:, 3])
    pts, ways, ids = [], [], []
    for k in range(len(seg)):
        line = xy[start[k]:start[k + 1]]
        if np.hypot(*(line[0] - a[k])) + np.hypot(*(line[-1] - b[k])) > np.hypot(*(line[-1] - a[k])) + np.hypot(*(line[0] - b[k])):
            line = line[::-1]
        n = max(int(length(line) / 0.01), 1)
        p, w = along(line, (np.arange(n) + 0.5) * length(line) / n)
        pts.append(p); ways.append(w); ids.append(np.full(n, k))
    return np.vstack(pts), np.vstack(ways), np.concatenate(ids)


def stop_places(line, stops, dist, scale_end):
    """How far along the shape each stop is, in km: from the feed's own distances where given, else the nearest point going forward."""
    total = length(line)
    if dist is not None and scale_end > 0:
        return np.clip(dist / scale_end * total, 0, total)
    at = np.arange(0, total + 0.01, 0.01)
    p, _ = along(line, at)
    out, low = [], 0
    for k, s in enumerate(stops):
        gap = np.hypot(*(p[low:] - s).T)
        near = np.flatnonzero(gap <= gap.min() + 0.03) if k else np.array([gap.argmin()])
        low += int(near[0])
        out.append(at[low])
    return np.array(out)


def main():
    net = sc.dv.Network()
    pts, ways, ids = link_points(net)
    tree = cKDTree(pts)
    feeds = pd.read_csv(ta.FEEDS / "feeds.csv")
    legs, trips = {}, []  # (feed, shape, stops) -> first leg's row; trips
    rows, cols, vals, leg_km, matched = [], [], [], [], []
    n_legs = 0
    for f in feeds[feeds.source != "osm"].itertuples():
        z = ta.FEEDS / "raw" / f.file
        routes = ta.read(z, "routes.txt").set_index("route_id")
        buses = set(routes.index[routes.route_type.astype(int) == 3])
        t = ta.read(z, "trips.txt")
        t = t[t.service_id.isin(ta.active_services(z)) & t.route_id.isin(buses)]
        if not len(t):
            continue
        stops = ta.read(z, "stops.txt").set_index("stop_id")
        st = ta.read(z, "stop_times.txt")
        st = st[st.trip_id.isin(set(t.trip_id))].copy()
        st["dep"], st["arr"], st["seq"] = st.departure_time.map(ta.minutes), st.arrival_time.map(ta.minutes), st.stop_sequence.astype(int)
        st = st.sort_values(["trip_id", "seq"])
        sh = ta.read(z, "shapes.txt")
        sh["seq"] = sh.shape_pt_sequence.astype(int)
        shapes = {k: g for k, g in sh.sort_values(["shape_id", "seq"]).groupby("shape_id")}
        given = "shape_dist_traveled" in st and "shape_dist_traveled" in sh
        info = t.set_index("trip_id")
        for trip, g in st.groupby("trip_id", sort=False):
            if len(g) < 2 or g.arr.iloc[-1] <= MORNING[0] or g.dep.iloc[0] >= MORNING[1]:
                continue
            r = info.loc[trip]
            key = (f.source, r.shape_id, tuple(g.stop_id))
            if key not in legs:
                s = shapes[r.shape_id]
                line = km_xy(s.shape_pt_lat, s.shape_pt_lon)
                where = km_xy(stops.loc[list(g.stop_id), "stop_lat"], stops.loc[list(g.stop_id), "stop_lon"])
                place = stop_places(line, where, g.shape_dist_traveled.astype(float).to_numpy() if given else None,
                                    float(s.shape_dist_traveled.astype(float).max()) if given else 0)
                legs[key] = n_legs
                for a, b in zip(place[:-1], place[1:]):
                    n = max(int(np.ceil((b - a) / STEP_KM)), 1)
                    p, w = along(line, a + (np.arange(n) + 0.5) * (b - a) / n)
                    d, i = tree.query(p, k=16, distance_upper_bound=REACH_KM)
                    ok = np.isfinite(d)
                    i = np.where(ok, i, 0)
                    ok &= (ways[i] * w[:, None, :]).sum(2) >= SAME_WAY
                    first = ok.argmax(1)
                    has = ok.any(1)
                    got = ids[i[np.arange(n), first]][has]
                    rows += [n_legs] * len(got); cols += got.tolist(); vals += [(b - a) / n] * len(got)
                    leg_km.append(b - a); matched.append(has.mean())
                    n_legs += 1
            name = routes.loc[r.route_id, "route_short_name"]
            timed = (g.timepoint == "1").to_numpy() if "timepoint" in g else np.ones(len(g), bool)
            trips.append({"feed": f.source, "route_id": f"{f.source}:{r.route_id}", "route": str(name), "dir": str(r.get("direction_id", "0")),
                          "first_leg": legs[key], "stops": tuple(f"{f.source}:{x}" for x in g.stop_id),
                          "dep": g.dep.to_numpy(), "arr": g.arr.to_numpy(), "timed": timed})
        print(f.source, len(trips), "trips so far,", n_legs, "stretches")
    legs_on = csr_matrix((vals, (rows, cols)), shape=(n_legs, len(net.km)))  # km of each link on each stretch
    leg_km, matched = np.array(leg_km), np.array(matched)
    print(f"{len(trips):,} bus trips; {(leg_km * matched).sum() / leg_km.sum():.1%} of route-km matched to a road in the model")
    with open(sc.RAW / "buses.pickle", "wb") as f:
        pickle.dump({"trips": trips, "legs": legs_on, "leg_km": leg_km, "matched": matched}, f)


if __name__ == "__main__":
    main()
