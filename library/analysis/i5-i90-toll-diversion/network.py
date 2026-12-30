"""Shrink the regional road network so that it can be solved many times (step 1 of 2; then diversion.py).

Needs Python 3.9+, numpy, scipy and pyproj, and the road model's inputs (see
../../maps/puget-sound-commute-road-volumes/README.md: raw/graph.pickle, LODES flows and block files). Run from the
repository folder (about two minutes):

    python library/analysis/i5-i90-toll-diversion/network.py

Local streets keep fixed times in the road model, so a junction that touches only local streets can be replaced by direct
links between its neighbours without changing any fastest route. A junction in the middle of a road with no turns can be
dropped too. Both steps are exact. Writes raw/network.pickle.
"""
import heapq
import math
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
ROAD = HERE.parent.parent / "maps" / "puget-sound-commute-road-volumes"
sys.path.insert(0, str(ROAD))
import equilibrium as eq  # noqa: E402

MAX_DEGREE = 12  # junctions with more neighbours than this are kept


def main():
    with open(ROAD / "raw" / "graph.pickle", "rb") as f:  # our own file, written by assign.py
        segs, _, coords = pickle.load(f)
    n = len(coords)
    best = {}
    for i, s in enumerate(segs):
        minutes = max(s["km"] / s["kmh"] * 60, 1e-4)
        for d in ((1,) if s["oneway"] in ("yes", "true", "1") else (-1,) if s["oneway"] == "-1" else (1, -1)):
            a, b = (s["u"], s["v"]) if d == 1 else (s["v"], s["u"])
            if a != b and (minutes < best.get((a, b), (1e9,))[0]):
                best[a, b] = (minutes, i, d)
    # links: one entry per road direction, in this order everywhere below
    ends = list(best)
    t0 = np.array([best[e][0] for e in ends])
    seg = np.array([best[e][1] for e in ends])
    lanes = np.array([eq.direction_lanes(segs[best[e][1]], best[e][2]) for e in ends], float)
    hw = np.array([segs[i]["hw"] for i in seg])
    cap = lanes * np.array([eq.CAPACITY_PER_LANE[h] for h in hw])
    local = np.isin(hw, list(eq.UNCONGESTED))

    G = csr_matrix((t0, tuple(np.array(ends).T)), shape=(n, n))
    _, label = connected_components(G, directed=True, connection="strong")
    main_part = np.flatnonzero(label == np.bincount(label).argmax())
    x, y = eq.to_m.transform(coords[main_part, 1], coords[main_part, 0])
    tree = cKDTree(np.column_stack([x, y]))
    tr = {r["tract"]: r for r in eq.read(eq.TRACTS) if r["year"] == "2024"}
    names = sorted(tr)
    tx, ty = eq.to_m.transform([float(tr[t]["lon"]) for t in names], [float(tr[t]["lat"]) for t in names])
    snap_m, snap_i = tree.query(np.column_stack([tx, ty]))
    node_of = {t: int(main_part[k]) for t, k in zip(names, snap_i)}
    left_out = {t for t, m in zip(names, snap_m) if m > eq.MAX_SNAP_M}
    work, home = eq.spread_points(names, tree, main_part, node_of)
    keep = {node for pts in (work, home) for t in names for node, _ in pts[t]}

    # Graph as dictionaries: edge (a, b) -> (minutes on local streets, km on local streets, tuple of road links)
    inside = set(main_part.tolist())
    out, into = defaultdict(dict), defaultdict(dict)
    for k, (a, b) in enumerate(ends):
        if a in inside and b in inside:
            e = (t0[k], segs[seg[k]]["km"], ()) if local[k] else (0.0, 0.0, (k,))
            out[a][b] = into[b][a] = e

    def removable(v):
        ins, outs = into[v], out[v]
        near = set(ins) | set(outs)
        edges = list(ins.values()) + list(outs.values())
        if all(not e[2] for e in edges):
            pairs = sum(1 for a in ins for b in outs if a != b)
            return pairs - len(edges) if len(near) <= MAX_DEGREE else None
        if len(near) <= 2 and all(len([b for b in outs if b != a]) <= 1 for a in ins):  # nowhere to turn
            for a in ins:  # must not clash with a different link between the same two junctions
                for b in outs:
                    if a != b and b in out[a]:
                        return None
            return -1
        return None

    heap = [(r, v) for v in inside - keep if (r := removable(v)) is not None and r <= 6]
    heapq.heapify(heap)
    gone = 0
    while heap:
        r, v = heapq.heappop(heap)
        if v not in out and v not in into:
            continue
        now = removable(v)
        if now is None or now > 6:
            continue
        if now > r:
            heapq.heappush(heap, (now, v))
            continue
        ins, outs = into.pop(v, {}), out.pop(v, {})
        for a in ins:
            del out[a][v]
        for b in outs:
            del into[b][v]
        for a, e in ins.items():
            for b, f in outs.items():
                if a == b:
                    continue
                new = (e[0] + f[0], e[1] + f[1], e[2] + f[2])
                old = out[a].get(b)
                if old is not None and (old[2] or old[0] <= new[0]) and not new[2]:
                    # a road link beats nothing here: a local detour beside a real road is dropped only if it is slower
                    if old[2] and new[0] < sum(t0[k] for k in old[2]) + old[0]:
                        dummy = ("x", len(best), a, b)
                        best[dummy] = None
                        out[a][dummy] = into[dummy][a] = new
                        out[dummy][b] = into[b][dummy] = (1e-4, 0.0, ())
                        keep.add(dummy)
                    continue
                out[a][b] = into[b][a] = new
        gone += 1
        for u in set(ins) | set(outs):
            if u not in keep and (r := removable(u)) is not None and r <= 6:
                heapq.heappush(heap, (r, u))

    def place(v):
        """Position along a curve that keeps neighbours together (Morton order): nearby junctions sit together in memory."""
        la, lo = coords[v[2] if isinstance(v, tuple) else v]
        a, b, z = int((la - 46) * 20000), int((lo + 124) * 20000), 0
        for bit in range(17):
            z |= (a >> bit & 1) << (2 * bit + 1) | (b >> bit & 1) << (2 * bit)
        return z, str(v)

    nodes = sorted({a for a in out if out[a]} | {b for b in into if into[b]}, key=place)
    idx = {v: k for k, v in enumerate(nodes)}
    edges = sorted((idx[a], idx[b], e) for a in out for b, e in out[a].items())
    print(f"{len(inside):,} junctions and {len(ends):,} road directions become {len(nodes):,} and {len(edges):,}")
    mrow = [r for r, e in enumerate(edges) for _ in e[2][2]]
    mcol = [k for e in edges for k in e[2][2]]
    used = np.unique(mcol)
    pos = np.full(len(ends), -1)
    pos[used] = np.arange(len(used))
    latlon = np.array([[(coords[a][0] + coords[b][0]) / 2, (coords[a][1] + coords[b][1]) / 2] for a, b in ends])[used]
    ab = np.array([[*coords[a], *coords[b]] for a, b in ends])[used]
    net = {
        "n": len(nodes), "u": np.array([e[0] for e in edges]), "v": np.array([e[1] for e in edges]),
        "fixed_min": np.array([e[2][0] for e in edges]), "fixed_km": np.array([e[2][1] for e in edges]),
        "members": csr_matrix((np.ones(len(mcol)), (mrow, pos[mcol])), shape=(len(edges), len(used))),
        "t0": t0[used], "cap": cap[used], "lanes": lanes[used], "hw": hw[used], "seg": seg[used], "ends": ab, "latlon": latlon,
        "km": np.array([segs[i]["km"] for i in seg[used]]), "ref": [segs[i]["ref"] or "" for i in seg[used]],
        "name": [segs[i]["name"] or "" for i in seg[used]],
        "tracts": names, "left_out": left_out,
        "home": {t: [(idx[v], s) for v, s in home[t]] for t in names}, "work": {t: [(idx[v], s) for v, s in work[t]] for t in names},
    }
    with open(HERE / "raw" / "network.pickle", "wb") as f:
        pickle.dump(net, f)
    # Check: free-flow times between some pairs must equal the full network's
    from scipy.sparse.csgraph import dijkstra
    small = csr_matrix((net["fixed_min"] + net["members"] @ net["t0"], (net["u"], net["v"])), shape=(net["n"],) * 2)
    some = names[::97]
    a = dijkstra(G, indices=[home[t][0][0] for t in some])[:, [work[t][0][0] for t in names]]
    b = dijkstra(small, indices=[idx[home[t][0][0]] for t in some])[:, [idx[work[t][0][0]] for t in names]]
    print(f"Largest free-flow difference over {a.size:,} trips: {np.abs(a - b).max():.4f} minutes")


if __name__ == "__main__":
    main()
