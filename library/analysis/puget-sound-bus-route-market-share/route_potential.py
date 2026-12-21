"""If everyone who travels by car or transit took transit, how many would ride each route? And how many does the model say do?

Needs numba (python -m pip install numba) as well as numpy, pandas, scipy and pyproj. Run from the repository folder, after
trip_tables.py and the transit map's access_points.py:

    python library/analysis/puget-sound-bus-route-market-share/route_potential.py                 # quickest on the clock
    python library/analysis/puget-sound-bus-route-market-share/route_potential.py 1.5,1.5,5       # waits and walks weighted

Method: frequency-based transit assignment with optimal strategies (Spiess and Florian 1989). Where several lines at a stop
get a rider there, the rider takes whichever comes first, so riders split among lines by frequency. The transit map's
transit_assign.py sends them all to one line instead; its README names this method as the fix. The network is otherwise the
same: agency timetables for 13 January 2027 (transit_assign.load_feeds), half the headway as the wait (at most 30 minutes),
walks up to 1.2 km to a stop and 0.3 km between stops at 3.6 km/h. Trips start and end at block-group points
(access_points.csv). Path weights WAIT,WALK,BOARDING mean the same as in transit_assign.py.

Every trip in raw/trips_<part>.npz is sent over that part of the day's network, whatever mode it uses now. A route's
potential riders are the trips whose transit path boards it (split where lines share). Alongside, the same paths carry the
model's transit trips today, the potential trips for which transit takes at most 3, 3.7 and 5 times as long as driving door
to door, and the minutes behind each (driving, transit, waiting, walking).
Writes raw/potential<tag>.csv (agency, route, stop, direction, part of the day) and raw/unrouted<tag>.csv.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
MAP = HERE.parents[1] / "maps" / "puget-sound-commute-transit-routes"
sys.path.insert(0, str(MAP))
RAW = HERE / "raw"
WINDOWS = {"early": (300, 405), "peak": (405, 525), "midday": (525, 900), "pm": (900, 1110), "evening": (1110, 1320), "night": (1320, 1740)}
RATIOS = (3.0, 3.7, 5.0)  # 3.7: the median for real transit trips in the PSRC survey (ratio_check.py)
COLS = ["potential", "model_riders", "potential_3x", "potential_3.7x", "potential_5x", "x_car_min", "x_transit_min", "x_wait_min", "x_walk_min",
        "commute_riders", "potential_first", "model_first"]  # the last two: boardings that start a trip, not transfers


@njit(cache=True)
def push(hk, hn, size, key, node):
    i = size
    while i > 0:
        p = (i - 1) >> 1
        if hk[p] <= key:
            break
        hk[i], hn[i] = hk[p], hn[p]
        i = p
    hk[i], hn[i] = key, node
    return size + 1


@njit(cache=True)
def pop(hk, hn, size):
    key, node = hk[0], hn[0]
    size -= 1
    k, n = hk[size], hn[size]
    i = 0
    while True:
        c = 2 * i + 1
        if c >= size:
            break
        if c + 1 < size and hk[c + 1] < hk[c]:
            c += 1
        if hk[c] >= k:
            break
        hk[i], hn[i] = hk[c], hn[c]
        i = c
    hk[i], hn[i] = k, n
    return key, node, size


@njit(cache=True)
def assign(n, rptr, tail, eid, cost, wait, isboard, walk, wwait, wboard, zones, tz, zshare, total, transit, commute, car, ratios, ne):
    """For each destination zone: the best strategy from every node, then all trips to it loaded onto their strategies."""
    Z, K = len(zones), 9 + len(ratios)
    first = K - 2  # columns from here on empty at the first boarding
    load = np.zeros((ne, K))
    lost = np.zeros(2)
    nt = total.shape[0]
    gen, ride = np.zeros((nt, nt)), np.zeros((nt, nt))  # a trip's weighted minutes, and riding minutes, between tracts
    W, B, F = np.empty(n), np.empty(n), np.empty(n)
    We, clk, wt, wk = np.empty(n, np.int64), np.empty(n), np.empty(n), np.empty(n)
    done, order = np.empty(n, np.bool_), np.empty(n, np.int64)
    hk, hn = np.empty(4 * ne + n), np.empty(4 * ne + n, np.int64)
    sum_c, sum_w, sum_k = np.empty(n), np.empty(n), np.empty(n)
    nextl, head = np.empty(ne, np.int64), np.empty(n, np.int64)  # the lines waited for at each stop
    hd = np.empty(ne, np.int64)
    flow = np.zeros((n, K))
    for v in range(n):
        for a in range(rptr[v], rptr[v + 1]):
            hd[eid[a]] = v
    for z in range(Z):
        W[:] = np.inf; B[:] = np.inf; F[:] = 0.0; We[:] = -1; done[:] = False; head[:] = -1
        sum_c[:] = 0.0; sum_w[:] = 0.0; sum_k[:] = 0.0
        dest = Z + z
        W[dest] = 0.0
        size, m = push(hk, hn, 0, 0.0, dest), 0
        while size:
            key, j, size = pop(hk, hn, size)
            if done[j]:
                continue
            done[j] = True
            order[m] = j; m += 1
            u = min(W[j], B[j])
            if j == dest:
                clk[j] = wt[j] = wk[j] = 0.0
            elif W[j] <= B[j]:
                e = We[j]; h = hd[e]
                clk[j] = clk[h] + (cost[e])
                wt[j], wk[j] = wt[h], wk[h] + (cost[e] if walk[e] else 0.0)
            else:
                clk[j] = (1.0 + sum_c[j]) / F[j]
                wt[j], wk[j] = (1.0 + sum_w[j]) / F[j], sum_k[j] / F[j]
            for a in range(rptr[j], rptr[j + 1]):
                i, e = tail[a], eid[a]
                if done[i]:
                    continue
                if isboard[e]:
                    c = u + wboard
                    if c < B[i]:  # worth waiting for this line too
                        f = 1.0 / wait[e]
                        B[i] = (wwait + c * f) / f if F[i] == 0 else (F[i] * B[i] + f * c) / (F[i] + f)
                        F[i] += f
                        sum_c[i] += f * clk[j]; sum_w[i] += f * wt[j]; sum_k[i] += f * wk[j]
                        nextl[e] = head[i]; head[i] = e
                        size = push(hk, hn, size, min(B[i], W[i]), i)
                else:
                    c = u + cost[e] * (walk[e] if walk[e] else 1.0)
                    if c < W[i]:
                        W[i] = c; We[i] = e
                        size = push(hk, hn, size, min(B[i], W[i]), i)
        flow[:] = 0.0
        d = tz[z]
        for o in range(Z):
            if tz[o] == d:
                continue
            s = zshare[o] * zshare[z]
            t = total[tz[o], d] * s
            if t <= 0:
                continue
            if not done[o]:
                lost[0] += t; lost[1] += transit[tz[o], d] * s
                continue
            gen[tz[o], d] += s * min(W[o], B[o])
            ride[tz[o], d] += s * (clk[o] - wt[o] - wk[o])
            cm = car[tz[o], d]
            flow[o, 0], flow[o, 1] = t, transit[tz[o], d] * s
            for r in range(len(ratios)):
                if clk[o] <= ratios[r] * cm:
                    flow[o, 2 + r] = t
            q = 2 + len(ratios)
            flow[o, q], flow[o, q + 1], flow[o, q + 2], flow[o, q + 3] = t * cm, t * clk[o], t * wt[o], t * wk[o]
            flow[o, q + 4], flow[o, q + 5], flow[o, q + 6] = commute[tz[o], d] * s, t, flow[o, 1]
        for x in range(m - 1, 0, -1):
            i = order[x]
            if flow[i, 0] <= 0:
                continue
            if W[i] <= B[i]:
                e = We[i]
                for k in range(K):
                    load[e, k] += flow[i, k]; flow[hd[e], k] += flow[i, k]
            else:
                e = head[i]
                while e >= 0:
                    p = 1.0 / wait[e] / F[i]
                    for k in range(K):
                        load[e, k] += flow[i, k] * p
                        if k < first:
                            flow[hd[e], k] += flow[i, k] * p
                    e = nextl[e]
    return load, lost, gen, ride


def network(period, change=None):
    import transit_assign as ta
    ta.WINDOW = WINDOWS[period]
    stops, routes, patterns, _, _ = ta.load_feeds()
    if change:  # a scenario (cline_test.py)
        change(ta, stops, routes, patterns)
    patterns = [p for p in patterns if all(s in stops for s in p["stops"])]
    used = sorted({s for p in patterns for s in p["stops"]})
    sidx = {s: i for i, s in enumerate(used)}
    x, y = ta.to_m.transform([stops[s][1] for s in used], [stops[s][0] for s in used])
    sxy = np.column_stack([x, y]) / 1000
    pts = pd.read_csv(MAP / "access_points.csv", dtype={"tract": str})
    x, y = ta.to_m.transform(pts.lon.to_numpy(), pts.lat.to_numpy())
    zxy = np.column_stack([x, y]) / 1000
    Z, S = len(pts), len(used)
    E = []  # tail, head, minutes, wait, board?, walk?, pattern, position
    tree = cKDTree(sxy)
    for z, near in enumerate(tree.query_ball_point(zxy, ta.ACCESS_KM)):
        for s in near:
            w = ta.walk_min(math.dist(zxy[z], sxy[s]))
            E += [(z, 2 * Z + s, w, 0, 0, 1, -1, -1), (2 * Z + s, Z + z, w, 0, 0, 1, -1, -1)]
    for a, b in tree.query_pairs(ta.TRANSFER_KM):
        w = ta.walk_min(math.dist(sxy[a], sxy[b]))
        E += [(2 * Z + a, 2 * Z + b, w, 0, 0, 1, -1, -1), (2 * Z + b, 2 * Z + a, w, 0, 0, 1, -1, -1)]
    n = 2 * Z + S
    for k, p in enumerate(patterns):
        for i, s in enumerate(p["stops"]):
            if i < len(p["stops"]) - 1:
                E.append((2 * Z + sidx[s], n + i, 0.0, min(p["headway"] / 2, ta.WAIT_CAP), 1, 0, k, i))
                E.append((n + i, n + i + 1, float(p["ride"][i]), 0, 0, 0, k, i))
            if i:
                E.append((n + i, 2 * Z + sidx[s], 0.0, 0, 0, 0, k, i))
        n += len(p["stops"])
    return ta, routes, patterns, pts, np.array(E, float), n


def run(period, weights, trips, change=None):
    ta, routes, patterns, pts, E, n = network(period, change)
    wwait, wwalk, wboard = weights
    t = np.load(RAW / f"trips{trips}_{period}.npz")
    pos = {x: i for i, x in enumerate(t["tracts"])}
    keep = pts.tract.isin(pos).to_numpy()
    assert keep.all() and len(set(pts.tract)) == len(pos)
    tail, head = E[:, 0].astype(np.int64), E[:, 1].astype(np.int64)
    order = np.argsort(head, kind="stable")
    rptr = np.searchsorted(head[order], np.arange(n + 1))
    load, lost, gen, ride = assign(n, rptr, tail[order], order, np.maximum(E[:, 2], 1e-6), np.maximum(E[:, 3], 1e-6), E[:, 4] == 1, E[:, 5] * wwalk, wwait,
                        wboard, np.arange(len(pts)), pts.tract.map(pos).to_numpy(), pts.share_of_tract.to_numpy(), t["total"], t["transit"], t["commute_transit"],
                        np.nan_to_num(t["car_min"], nan=999.0), np.array(RATIOS), len(E))
    return ta, routes, patterns, t, E, load, lost, gen, ride


def part(job):
    period, weights, trips = job
    ta, routes, patterns, t, E, load, lost, _, _ = run(period, weights, trips)
    rows = []
    for e in np.flatnonzero((E[:, 4] == 1) & (load[:, 0] > 0)):
        p = patterns[int(E[e, 6])]
        r, s = routes[p["route"]], p["stops"][int(E[e, 7])]
        rows.append([r["agency"], r["route"], r["type"], p["dir"], s, ta.STOP_NAMES.get(s, s), period, *load[e]])
    out = pd.DataFrame(rows, columns=["agency", "route", "type", "direction", "stop", "stop_name", "period", *COLS])
    out = out.groupby(["agency", "route", "type", "direction", "stop", "stop_name", "period"], as_index=False)[COLS].sum()
    return out, [period, t["total"].sum(), lost[0], t["transit"].sum(), lost[1], out.potential.sum(), out.model_riders.sum()]


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    w = a[0] if a else "1,1,0"
    trips = "_income" if "--income" in sys.argv else ""  # trip_tables.py --income
    tag = ("" if w == "1,1,0" else "_weighted") + trips
    with ProcessPoolExecutor(6) as ex:
        res = list(ex.map(part, [(p, tuple(float(x) for x in w.split(",")), trips) for p in WINDOWS]))
    pd.concat([r[0] for r in res]).round(3).to_csv(RAW / f"potential{tag}.csv", index=False, lineterminator="\n")
    s = pd.DataFrame([r[1] for r in res], columns=["period", "trips", "trips_no_path", "transit", "transit_no_path", "boardings_potential", "boardings_model"])
    s.round(0).to_csv(RAW / f"unrouted{tag}.csv", index=False, lineterminator="\n")
    print(s.round(0).to_string(index=False))


if __name__ == "__main__":
    main()
