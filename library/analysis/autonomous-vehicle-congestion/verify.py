"""Checks on the driverless-car additions to the toll diversion model. Takes about three minutes, after scenarios.py zero.

    python library/analysis/autonomous-vehicle-congestion/verify.py
"""
import os

import numpy as np

import scenarios as sc
from scenarios import dv, toll_run


def check(what, ok, detail=""):
    print("PASS" if ok else "FAIL", what, detail, flush=True)
    assert ok, what


def main():
    net, today = dv.Network(), toll_run.load("today")
    toll, roads, flow = today["toll"], today["roads"], today["flow"].astype(float)
    c = sc.settings("zero")

    # The fee is the delay one more car causes others: compare with adding 1% to traffic and measuring it
    rate = flow / dv.SLOT_HOURS[:, None]
    cars = np.vstack([rate[:1], (rate[1:] + rate[:-1]) / 2]) + roads.bg
    minutes = lambda x: net.t0 * (1 + 0.15 * roads.scale * (x / roads.cap) ** roads.power)
    numeric = cars * (minutes(cars * 1.01) - minutes(cars * 0.99)) / (0.02 * cars) * sc.value_of_time(c) / 60
    fee = sc.delay_cost(net, roads, flow, c)
    check("the fee equals the measured delay on others", np.allclose(fee, numeric, rtol=0.002, atol=1e-9))

    # Price tables: priced by seconds lost, the table should land near the capped delay cost, mile for mile
    miles = net.km / sc.KM
    gap = lambda table: float((np.abs(sc.table_price(net, roads, flow, table) - np.minimum(fee, sc.TOP_FEE * miles)) * flow).sum() / (flow * miles).sum())
    lost, full = gap("seconds lost"), gap("percent full")
    check("a price table by seconds lost stays near the delay caused", lost < 0.06, f"average miss {100 * lost:.0f} cents a mile, against {100 * full:.0f} by percent of capacity")

    # Charging points: no road is counted twice, and a point stands for its own road in one direction
    cost = (fee * flow).sum(axis=0)
    sites, stands_for = sc.charge_points(net, cost, 100)
    links = np.concatenate(stands_for)
    road = [a or b for a, b in zip(net.ref, net.name)]
    check("100 charging points never charge for the same road twice", len(links) == len(set(links.tolist())) and all(road[k] == road[e] for e, near in zip(sites, stands_for) for k in near)
          and sites[0] == cost.argmax(), f"{100 * cost[links].sum() / cost.sum():.0f}% of the delay caused")

    s = sc.Solver(net, toll_run.SIGMA, points=1, workers=os.cpu_count(), tag="_avverify")
    base = s.save_base(today, toll, "avverify", toll_run.WEIGHT)
    none = np.zeros_like(toll)

    def go(charge=none, **change):
        c = {**sc.settings("zero"), **change}
        args = (roads, roads.minutes(net, flow), toll, "elastic", toll_run.LAM, base, toll_run.WEIGHT)
        return s.one_round(*args, *([s.groups(c, charge)] if change else []))

    y0, s0 = go()
    y1, s1 = go(share=0.4, ease=1.0, per_trip=1.0)
    check("splitting identical drivers into two groups changes nothing", np.abs(y1 - y0).max() < 1e-6 and abs(np.sum(s1["cars"]) - np.sum(s0["cars"])) < 1e-3)
    y2, s2 = go(share=1.0, ease=1.0, per_trip=1.5)
    check("empty miles add the cars they should", np.allclose(y2, 1.5 * y0) and np.allclose(s2["cars"], s0["cars"]))
    y3, s3 = go(share=1.0, ease=0.65, per_trip=1.0)
    more = [np.sum(x["cars"]) + x["cars_outside"] for x in (s0, s3)]
    check("an easier drive brings more car trips and fewer transit riders", more[1] > more[0] and s3["transit_change"] < 0, f"{100 * (more[1] / more[0] - 1):+.1f}% car commutes, {s3['transit_change']:+,.0f} transit")
    flat = np.broadcast_to(0.10 / sc.KM * net.km, toll.shape)
    y4, s4 = go(flat, share=1.0, ease=1.0, per_trip=1.5, fee="av")
    paid = np.sum(s4["toll"]) - (toll * y4).sum() / 1.5
    check("riders pay the fee on every mile the car drives, empty ones too", abs(paid / (flat * y4).sum() - 1) < 0.01, f"{paid:,.0f} dollars")
    s.close()
    zero, nochange = sc.load("zero"), toll_run.load("nochange")
    delay = [((x["min"].astype(float) - net.t0) * x["traffic"]).sum() for x in (nochange, zero)]
    check("a run with no driverless cars matches the toll model's own", abs(delay[1] / delay[0] - 1) < 0.01, f"{100 * (delay[1] / delay[0] - 1):+.2f}% delay")
    for f in dv.RAW.glob("*_avverify*"):
        f.unlink()
    print("All checks pass")


if __name__ == "__main__":
    main()
