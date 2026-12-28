"""Pack what the app needs (step 2, after sample.py). About a minute.

    python library/visualizations/driverless-car-scenario-app/export.py

Writes app/model.json (sampled commutes, their routes, road speeds and today's traffic) and app/roads.json (road shapes for the map).
Roads where delay never matters in any saved case are folded into each route's fixed minutes, which keeps the files small.
"""
import base64
import csv
import gzip
import json
import pickle
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix

HERE = Path(__file__).parent
OUT = HERE / "app"
sys.path.insert(0, str(HERE))
from sample import AV, LEARN, PLACES, RAW, sc  # noqa: E402

dv, toll_run = sc.dv, sc.toll_run
GRAPH = dv.LIB / "maps" / "puget-sound-commute-road-volumes" / "raw" / "graph.pickle"
MAX_ROUTES = 8     # per commute, the ones used most often
MATTERS = 0.004    # minutes: roads that never lose more than this in any saved case are treated as always free
SPREAD = 0.5       # minutes: see app/model.js; set by comparing with the full model (verify.mjs)
EVEN = 40          # cars: on roads with fewer sampled cars than this, the app leans on the sample's own numbers

CHECK = ["taxi30", "taxi30_low_empty", "owned", "owned_cap30", "owned_not_easier"]


def pack(a, kind, scale=None):
    """Numbers as gzipped base64 text; with a scale, rounded to whole multiples of it."""
    a = np.asarray(a)
    if scale:
        a = np.rint(a / scale)
    if kind[0] in "iu":
        lo, hi = np.iinfo(kind).min, np.iinfo(kind).max
        assert a.min() >= lo and a.max() <= hi, (a.min(), a.max(), kind)
    out = {"t": {"f4": "f4", "u4": "u4", "u2": "u2", "i2": "i2", "u1": "u1"}[kind], "b": base64.b64encode(gzip.compress(a.astype("<" + kind).tobytes(), 9, mtime=0)).decode()}
    if scale:
        out["scale"] = scale
    return out


def routes(count):
    """raw/routes.bin: for each commute, its routes as (times used, dislike in minutes, edges)."""
    b, at, out = open(RAW / "routes.bin", "rb").read(), 0, []
    for _ in range(count):
        k, = struct.unpack_from("<i", b, at); at += 4
        mine = []
        for _ in range(k):
            used, odd, n = struct.unpack_from("<idi", b, at); at += 16
            mine.append((used, odd, np.frombuffer(b, "<i4", n, at))); at += 4 * n
        out.append(sorted(mine, key=lambda r: -r[0])[:MAX_ROUTES])
    assert at == len(b)
    return out


def main():
    global MAX_ROUTES, MATTERS
    if len(sys.argv) > 2:  # to try other sizes
        MAX_ROUTES, MATTERS = int(sys.argv[1]), float(sys.argv[2])
    OUT.mkdir(exist_ok=True)
    net, zero, today = dv.Network(), sc.load("zero"), toll_run.load("today")
    with open(RAW / "sample.pickle", "rb") as f:  # our own file, written by sample.py
        s = pickle.load(f)
    all_routes = routes(len(s["rows"]))
    ok = np.array([len(r) > 0 for r in all_routes])
    print(f"{ok.sum():,} commutes with routes, {sum(map(len, all_routes)):,} routes")
    roads = zero["roads"]
    late = np.zeros(len(net.t0))
    for name in ["zero"] + LEARN + ["owned_more_new_trips"]:
        late = np.maximum(late, (sc.load(name)["min"] - net.t0).max(0))
    kind = np.where(net.free, 0, np.where(np.isin([h.removesuffix("_link") for h in net.hw], sc.MAIN_ROADS), 1, 2))

    # routes by road: rows are routes, columns the full model's roads
    rows = [i for i in np.argsort(s["pair"] >= 0, kind="stable") if ok[i]]  # the traffic sample first, then the table's
    path = [(i, r) for i in rows for r in all_routes[i]]
    edges = csr_matrix((np.ones(sum(len(r[2]) for _, r in path)), np.concatenate([r[2] for _, r in path]), np.r_[0, np.cumsum([len(r[2]) for _, r in path])]), shape=(len(path), net.M.shape[0]))
    links = (edges @ net.M).tocsr()
    links.data[:] = 1
    used = np.asarray(links.sum(0)).ravel() > 0
    keep = np.flatnonzero(used & (late > MATTERS))
    drop = np.ones(len(net.t0), bool); drop[keep] = False
    fixed = edges @ net.fixed_min + links @ (net.t0 * drop)
    rest_km = np.column_stack([links @ (net.km * drop * (kind == k)) for k in range(3)])
    today_toll = today["toll"]
    per520, per99 = today_toll * net.sr520, today_toll * net.tunnel
    t520, t99 = (links @ per520[3]) / dv.SR520_TODAY[3], (links @ per99[3]) / dv.SR99_TODAY[3]
    print(f"{used.sum():,} roads on some route, {len(keep):,} kept; share of today's delay on them "
          f"{(zero['traffic'] * (zero['min'] - net.t0))[:, keep].sum() / (zero['traffic'] * (zero['min'] - net.t0)).sum():.3f}")

    # roads always driven together become one step of a route
    by = links[:, keep].tocsc()
    groups, member_of = {}, np.zeros(len(keep), int)
    for j in range(len(keep)):
        member_of[j] = groups.setdefault(by.indices[by.indptr[j]:by.indptr[j + 1]].tobytes(), len(groups))
    order = np.argsort(member_of, kind="stable")
    keep, member_of = keep[order], member_of[order]  # each group's roads now sit side by side
    G = len(groups)
    super_ptr = np.searchsorted(member_of, np.arange(G + 1))
    first = links[:, keep[super_ptr[:-1]]].tocsr(); first.sort_indices()
    print(f"{G:,} groups of roads; {first.nnz / len(path):.0f} steps a route")
    sample_ptr = np.r_[0, np.cumsum([len(all_routes[i]) for i in rows])]

    # chance of each ideal departure time and slot: a home term, a shared table and a home-by-slot correction
    z = np.load(dv.RAW / "commuters.npz")
    sys.path.insert(0, str(dv.HERE))
    import commuters
    S, _ = commuters.penalties()
    like = np.exp(-S); like /= like.sum(1, keepdims=True)
    joint = z["joint"][s["home_tract"]].astype(float)
    mix, fix = joint.sum(2), np.ones((len(joint), 10))
    for _ in range(200):
        fix = joint.sum(1) / np.maximum(np.einsum("ha,at->ht", mix, like), 1e-15)
        mix = joint.sum(2) / np.maximum(np.einsum("at,ht->ha", like, fix), 1e-15)
    worst = np.abs(mix[:, :, None] * like[None] * fix[:, None] - joint).max()
    print(f"departure times: largest miss {worst:.1e}")
    assert worst < 1e-3

    rows = np.array(rows)
    region = s["pair"][rows] < 0
    share = np.where(region, s["share"][rows], 0)
    total = np.array([c + r for _, _, c, r in s["table"]])
    car, riders, other = s["car"][rows], s["transit"][rows], s["other"][rows]
    cars = np.where(region, share, s["share"][rows] * total[np.maximum(s["pair"][rows], 0)] * car / (car + riders))
    share_lost = 1 - region.sum() / (s["pair"] < 0).sum()
    cars[region] *= s["cars_all"] / cars[region].sum()
    print(f"commutes in the traffic sample without a route: {share_lost:.2%}")

    # everything on the roads left out, as the numbers a formula needs
    out = np.ones(len(net.t0), bool); out[keep] = False
    k = net.t0 * 0.15 * roads.scale / roads.cap ** 4
    F = zero["flow"].astype(float)
    rate = F / dv.SLOT_HOURS[:, None]
    on = np.vstack([rate[:1], (rate[1:] + rate[:-1]) / 2])
    bg, bgt = roads.bg, roads.bg * dv.SLOT_HOURS[:, None]
    from math import comb
    rest = [[[float((comb(4, i) * on ** (4 - i) * bg ** i * (bgt if j else F) * k)[:, out & (net.free if g == 0 else ~net.free)].sum() / 60) for j in range(2)] for i in range(5)] for g in range(2)]
    rest_miles = [float((F * net.km)[:, out].sum() / sc.KM), float((bgt * net.km)[:, out].sum() / sc.KM)]

    index = np.full(len(net.t0), -1); index[keep] = np.arange(len(keep))
    points = sc.load("taxi30_300_points")
    near = [index[np.asarray(n, int)] for n in points["stands_for"]]
    site = index[points["sites"].astype(int)]
    good = [i for i in range(len(site)) if site[i] >= 0]
    print(f"{len(good)} of {len(site)} charging points kept")
    near = [near[i][near[i] >= 0] for i in good]
    model = {
        "spread": SPREAD, "even": EVEN, "bPrice": dv.B_PRICE, "bTime": dv.B_TIME, "bEarly": dv.B_EARLY, "bLate": dv.B_LATE, "transitPower": dv.TRANSIT_BY_LN_CAR_MIN, "lam": toll_run.LAM,
        "weight": toll_run.WEIGHT, "sr520": dv.SR520_TODAY.tolist(), "sr99": dv.SR99_TODAY.tolist(), "A": int(joint.shape[1]),
        "t0": pack(net.t0[keep], "f4"), "km": pack(net.km[keep], "f4"), "k": pack(k[keep], "f4"), "bg": pack(roads.bg[3, keep], "f4"), "road": pack(roads.cap[keep], "f4"), "kind": pack(kind[keep], "u1"),
        "flow0": pack(F[:, keep].T.ravel(), "u2"), "superPtr": pack(super_ptr, "u4"), 
        "samplePtr": pack(sample_ptr, "u4"), "pathPtr": pack(first.indptr, "u4"), 
        "fixedMin": pack(fixed, "u2", .005), "odd": pack([r[1] for _, r in path], "i2", .005), "toll": pack(np.column_stack([t520, t99]).ravel(), "f4"), "restKm": pack(rest_km.ravel(), "u2", .01),
        "homeRow": pack(s["home"][rows], "u2"), "income": pack(s["income"][s["home"][rows]] if len(s["income"]) != len(s["rows"]) else s["income"][rows], "f4"),
        "cars": pack(cars, "f4"), "transit": pack(riders / car, "f4"), "other": pack(other / car, "f4"), "region": pack(region, "u1"),
        "pairOf": pack(np.where(region, 65535, s["pair"][rows]), "u2"),
        "mix": pack(mix.ravel(), "f4"), "like": pack(like.ravel(), "f4"), "fix": pack(fix.ravel(), "f4"), "late": pack(z["late"].ravel(), "f4"),
        "rest": rest, "restMiles": rest_miles, "site": site[good].tolist(), "nearPtr": np.r_[0, np.cumsum([len(n) for n in near])].tolist(), "near": np.concatenate(near).tolist(),
        "places": [p[0] for p in PLACES], "placeAt": [[p[1], p[2]] for p in PLACES],
        "pairs": [{"from": a, "to": b, "cars": round(c), "transit": round(r)} for a, b, c, r in s["table"]],
    }
    model["bus"] = buses()
    assert G < 65536
    write("model.json", model)
    write("routes.json", {"step": pack(first.indices, "u2")})
    np.save(RAW / "keep.npy", keep)
    for name in CHECK:  # the full model's road speeds, for verify.mjs
        sc.load(name)["min"][:, keep].T.astype("<f4").tofile(RAW / f"minutes_{name}.f4")

    with open(GRAPH, "rb") as f:  # our own file, written by the road map's assign.py
        lines = pickle.load(f)[1]
    names, name_id, shape = {}, [], []
    flip = 1e5
    for e in keep:
        line = np.asarray(lines[net.seg[e]], float)
        a, b = net.ends[e, :2], net.ends[e, 2:]
        if np.abs(line[0] - a).sum() > np.abs(line[-1] - a).sum():
            line = line[::-1]
        q = np.rint(simple(line) * flip).astype(int)
        shape.append([*q[0].tolist(), *np.diff(q, axis=0).ravel().tolist()])
        label = net.ref[e] or net.name[e] or ""
        if net.ref[e] and net.name[e] and net.name[e] not in label:
            label = f"{net.name[e]} ({net.ref[e]})"
        name_id.append(names.setdefault(label, len(names)))
    write("roads.json", {"names": list(names), "name": name_id, "shape": shape})


def write(name, what):
    (OUT / name).write_text(json.dumps(what, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    size = (OUT / name).stat().st_size / 1e6
    print(name, f"{size:.1f} MB")
    assert size < 5, "the library takes files under 5 MB"


def buses():
    """Straight-line summary of ../../analysis/autonomous-vehicle-congestion/transit.csv, so the app can estimate bus effects it doesn't
    model: percent more bus time per percent more highway and street delay, and riders gained per percent more bus time."""
    def table(name):
        with open(AV / name, newline="", encoding="utf-8") as f:
            return {r["case"]: r for r in csv.DictReader(f)}
    bus, full = table("transit.csv"), table("results.csv")
    num = lambda x: float(str(x).strip("%+"))
    late = np.array([[num(full[c]["highway_delay_pct"]), num(full[c]["street_delay_pct"])] for c in bus])
    time = np.array([num(bus[c]["bus_time_change"]) for c in bus])
    riders = np.array([num(bus[c]["change_from_bus_times"]) for c in bus])
    a = np.linalg.lstsq(late, time, rcond=None)[0]
    b = float(time @ riders / (time @ time))
    off_time, off_riders = late @ a - time, late @ a * b - riders
    print(f"buses: {a[0]:.4f}% per 1% highway delay, {a[1]:.4f}% per 1% street delay, {b:.0f} riders per 1%; average miss {np.abs(off_time).mean():.2f} points and {np.abs(off_riders).mean():.0f} riders, worst {np.abs(off_time).max():.2f} and {np.abs(off_riders).max():.0f}")
    return {"highway": round(float(a[0]), 5), "street": round(float(a[1]), 5), "riders": round(b, 1), "today": int(num(bus["taxi30"]["transit_commuters_today"]))}


def simple(line, tol=1e-4):
    """Fewer points on a line, none moved more than about 10 meters (Douglas-Peucker)."""
    if len(line) < 3:
        return line
    way = line[-1] - line[0]
    off = np.abs(way[0] * (line[:, 1] - line[0, 1]) - way[1] * (line[:, 0] - line[0, 0])) / max(np.hypot(*way), 1e-12)
    far = int(off.argmax())
    return line[[0, -1]] if off[far] <= tol else np.vstack([simple(line[:far + 1], tol)[:-1], simple(line[far:], tol)])


if __name__ == "__main__":
    main()
