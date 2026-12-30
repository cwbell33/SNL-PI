"""Tests driverless buses, vans and 4-seat pods on King County Metro's Route 44, Ballard to the University District. About a minute on four processors.

    python library/analysis/route-44-driverless-test/route44.py

The simulator is in ../driverless-van-line-tiers. This script gives it Route 44's stops, riders and times.
"""
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "driverless-van-line-tiers"))
import pods  # noqa: E402
import vans  # noqa: E402

# Trips an hour come from trips_by_hour.csv. The last number is the first stop of the main destination area.
TIMES = {
    "Morning rush to the U District": ("44", "to the U District", 8, "AM", 4 / vans.BUSY, 6, 20),
    "Midday to the U District": ("44", "to the U District", 12, "MID", 6, 5, 20),
    "Evening rush to Ballard": ("44", "to Ballard", 17, "PM", 4 / vans.BUSY, 6, 21),
}
vans.LINES.update(TIMES)
RUSH = "Evening rush to Ballard"
ALL = (vans.every_stop, 0)
POD, VAN = 22, vans.BASE["van_cost"]


def same_budget(job):
    return vans.one(job)


def mixed(job):
    r = pods.one(job)
    return {"line": r["line"], "service": r["service"], "pod_cost_an_hour": r["pod_cost_an_hour"], **{k: r[k] for k in ("base_an_hour", "pods_an_hour", "wait_minutes", "wait_worst_tenth", "ride_minutes", "total_minutes", "weighted_minutes", "plus_or_minus", "base_running", "pods_running", "cost_an_hour")}}


def added(job):
    """A trial: today's buses keep running and driverless vehicles are added on top."""
    line, kind, rate = job
    q, dem, move = vans.setup(line, pods.CHANGE)
    stops = vans.every_stop(len(move) + 1, 0)
    kinds, rates = (["bus", kind], [q["trips"], rate]) if rate else (["bus"], [q["trips"]])
    m, feel = vans.test(kinds, stops * len(kinds), rates, q, dem, move, range(vans.RUNS))
    price = {"van": VAN, "pod": POD}.get(kind, 0)
    return {"line": line, "added": {"van": "12-seat vans", "pod": "4-seat pods"}.get(kind, "nothing"), "added_an_hour": rate, "wait_minutes": round(m["wait"], 1), "wait_worst_tenth": round(m["wait90"], 1), "ride_minutes": round(m["ride"], 1),
            "total_minutes": round(m["wait"] + m["ride"], 1), "weighted_minutes": round(st.mean(feel), 1), "added_running": round(m.get(f"hours_{kind}", 0), 1), "buses_running": round(m["hours_bus"], 1), "extra_cost_an_hour": round(m.get(f"hours_{kind}", 0) * price)}


def load(line):
    q, dem, move = vans.setup(line, {})
    aboard = [sum(v for (a, b), v in dem.items() if a <= i < b) for i in range(len(move))]
    return {"line": line, "riders_an_hour": round(sum(dem.values())), "buses_an_hour": q["trips"], "most_aboard_an_hour": round(max(aboard)), "most_aboard_per_bus": round(max(aboard) / q["trips"], 1), "fullest_after_stop": aboard.index(max(aboard)) + 1}


if __name__ == "__main__":
    a, b, c = [], [], []
    for line in TIMES:
        a += [(line, "Base", "Today's buses", "bus", ALL, vans.BUS, {}, 1), (line, "Base", "Driverless buses", "bus", ALL, vans.BUS_DRIVERLESS, {}, 1), (line, "Base", "Vans, 1 tier", "van", ALL, VAN, {}, 1),
              (line, "Base", "Vans, 3 tiers", "van", (vans.expresses, 2), VAN, {}, 1), (line, "Base", "Vans at half the cost", "van", ALL, VAN, {}, .5)]
        b += [(line, "Driverless buses at today's frequency, plus pods", "driverless bus", vans.LINES[line][5], *ALL, POD), (line, "Pods only", None, None, *ALL, POD), (line, "Half the vans, plus pods", "van", 14, *ALL, POD)]
    a += [(RUSH, f"Vans cost ${x} an hour", "Vans, 1 tier", "van", ALL, x, {"van_cost": x}, 1) for x in (30, 50, 60, 70)]
    for case, change in {"40% fewer riders": dict(crowd=.6), "Half again as many riders": dict(crowd=1.5), "Vans can't pass each other": dict(passing=False), "Each stop costs 40 seconds": dict(stop_loss=40), "Bus lanes and signals cut driving time 20%": dict(drive=.8)}.items():
        a += [(RUSH, case, name, kind, ALL, cost, change, 1) for name, kind, cost in (("Today's buses", "bus", vans.BUS), ("Driverless buses", "bus", vans.BUS_DRIVERLESS), ("Vans, 1 tier", "van", VAN))]
    c = [(RUSH, "", 0)] + [(RUSH, k, n) for k, ns in (("van", (4, 8, 12)), ("pod", (8, 16, 24))) for n in ns]
    with ProcessPoolExecutor() as pool:
        fa, fb, fc = pool.map(same_budget, a), pool.map(mixed, b), pool.map(added, c)
        out = {"same_budget.csv": list(fa), "with_pods.csv": list(fb), "trial.csv": list(fc), "riders.csv": [load(x) for x in TIMES]}
    vans.HERE = HERE
    for name, rows in out.items():
        vans.save(name, rows)
        print(name)
        for r in rows:
            print("  ", *(f"{k}={v}" for k, v in r.items() if k not in ("tiers", "waits_over_10_min_pct", "bunched_pct")))
