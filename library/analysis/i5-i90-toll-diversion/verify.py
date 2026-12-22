"""Check Assign.java against a separate calculation in Python (about a minute; after network.py and commuters.py).

    python library/analysis/i5-i90-toll-diversion/verify.py

1. With everyone sharing the same opinion of roads, its trip costs must match scipy's shortest paths.
2. The minutes and tolls added up over roads must equal the minutes and tolls added up over drivers.
3. With no change in costs, nobody may change what they do.
"""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

import diversion as dv

net = dv.Network()
roads, toll = dv.Roads(net), dv.link_toll(net)
s = dv.Solver(net, sigma=0.0, points=1, tag="_verify")
rng = np.random.default_rng(1)
t = roads.minutes(net, rng.uniform(0, 3000, (dv.T, len(net.t0))))
y, stats = s.one_round(roads, t, toll, "costs", weight=0.4)

on_roads, on_drivers = (y * t).sum() + (np.fromfile(dv.RAW / "round_verify.out", "<f8", dv.T * len(net.u)).reshape(dv.T, -1) @ net.fixed_min).sum(), stats["car_minutes"].sum()
print(f"Minutes: {on_roads:,.0f} over roads, {on_drivers:,.0f} over drivers")
print(f"Tolls: {(y * toll).sum():,.0f} over roads, {stats['toll'].sum():,.0f} over drivers")
assert abs(on_roads / on_drivers - 1) < 1e-6 and abs((y * toll).sum() / stats["toll"].sum() - 1) < 1e-6

base = dv.RAW / "round_verify.out.costs"
saved = np.fromfile(base, "<f4")
raw = np.fromfile(dv.RAW / "static_verify.bin", "<i4")
n, m, T, A, homes, pairs, groups, work_n, tracts, _ = raw[:10]
at = 10 + 14 + (n + 1) + 2 * m
home_node, home_tract, first, last = (raw[at + k * homes:at + (k + 1) * homes] for k in range(4))
at += 4 * homes
work, ptr, work_node = raw[at:at + pairs], raw[at + pairs:at + pairs + tracts + 1], raw[at + pairs + tracts + 1:at + pairs + tracts + 1 + work_n]
f = np.frombuffer(raw[at + pairs + tracts + 1 + work_n:].tobytes(), "<f8")
quantile, share = f[m + homes:m + 2 * homes], f[m + 2 * homes:m + 2 * homes + work_n]
start = np.cumsum([0] + list((last - first) * T * 2))
worst = 0
for h in rng.choice(homes, 12, replace=False):
    k = rng.integers(T)
    per_dollar = 0.4 * dv.B_PRICE / (dv.B_TIME * quantile[h])
    cost = net.fixed_min + net.M @ (t[k] + toll[k] * per_dollar)
    d = dijkstra(csr_matrix((np.maximum(cost, 1e-6), (net.u, net.v)), shape=(net.n, net.n)), indices=home_node[h])
    want = [(share[ptr[w]:ptr[w + 1]] * d[work_node[ptr[w]:ptr[w + 1]]]).sum() for w in work[first[h]:last[h]]]
    got = saved[start[h]:start[h + 1]].reshape(-1, T, 2)[:, k, 0]
    worst = max(worst, np.abs(got - want).max())
print(f"Largest difference in trip cost from scipy, 12 homes: {worst:.5f} minutes")
assert worst < 0.001

base.replace(dv.RAW / "base_verify.bin")
_, same = s.one_round(roads, t, toll, "elastic", lam=0.8, base=dv.RAW / "base_verify.bin", weight=0.4)
print({k: round(float(same[k]), 2) for k in ("gain", "transit_change", "other_change")}, "changes with no change in costs")
assert abs(same["cars"].sum() / stats["cars"].sum() - 1) < 1e-4
s.close()
print("All checks pass")
