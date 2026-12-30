"""Checks on the transit estimate (transit.py). About 20 seconds, after transit.py.

    python library/analysis/autonomous-vehicle-congestion/verify_transit.py
"""
import csv

import numpy as np

import scenarios as sc
import transit as tr
from verify import check


def main():
    net, b = sc.dv.Network(), tr.load_buses()
    empty = b["legs"] @ (net.t0 / net.km)
    zero, taxi = sc.load("zero"), sc.load("taxi30")

    # The matching: a bus's road links should add up to the length of the route it was matched on
    on = np.asarray(b["legs"].sum(1)).ravel()
    gap = abs(on.sum() / (b["leg_km"] * b["matched"]).sum() - 1)
    check("matched road length equals matched route length", gap < 1e-6 and (b["leg_km"] * b["matched"]).sum() / b["leg_km"].sum() > 0.9,
          f"{(b['leg_km'] * b['matched']).sum() / b['leg_km'].sum():.0%} of route length is on a road in the model")

    # One line by hand: the E Line on Aurora, against every southbound Aurora link between the same two latitudes
    slot = 4  # 7:00 to 7:30 a.m.
    south = (net.ends[:, 2] < net.ends[:, 0]) & np.array(["Aurora Avenue North" in n for n in net.name])
    south &= (net.latlon[:, 0] > 47.67) & (net.latlon[:, 0] < 47.73) & ~np.array(["link" in h for h in net.hw])
    by_hand = ((taxi["min"] - zero["min"])[slot] * south).sum() / net.km[south].sum()
    leg = {t["first_leg"]: t for t in b["trips"] if t["route"] == "E Line"}
    runs = [k for k, t in leg.items() if (b["legs"][k:k + len(t["stops"]) - 1] @ south.astype(float)).sum() > 0.8 * net.km[south].sum()]
    L = b["legs"][runs[0]:runs[0] + len(leg[runs[0]]["stops"]) - 1].multiply(south).tocsr()
    model = (L @ ((taxi["min"] - zero["min"])[slot] / net.km)).sum() / L.sum()
    check("E Line on Aurora gets the delay added to Aurora", abs(model - by_hand) < 0.1 * abs(by_hand), f"{model:.3f} against {by_hand:.3f} minutes a km")

    # Same roads, same buses, same riders
    trips = [t for t in b["trips"] if 300 <= t["dep"][0] < 600]
    none = tr.felt_minutes(trips, tr.by_stretch(b["legs"], net.km, np.zeros((8, len(net.km)))), empty, 1.0)
    today, commuters = np.load(tr.WORK / "riders_zero_1.npz"), np.load(sc.dv.RAW / "commuters.npz")
    riders, before = (today["people"] * today["p"]).sum(), (commuters["workers"] * commuters["transit"]).sum()
    check("no change in traffic changes no bus", max(np.abs(a).max() for a in none) == 0)
    check("today's riders match the traffic model's", abs(riders / before - 1) < 0.005, f"{riders:,.0f} against {before:,.0f}")

    # A pair of tracts whose only transit trips get slower must lose riders, never gain them
    slow = np.load(tr.WORK / "riders_taxi30_1.npz")
    worse = today["ok"].any(0) & np.where(today["ok"], slow["ride"] >= today["ride"], True).all(0)
    check("slower buses never gain riders", (slow["p"] <= today["p"] + 1e-9)[worse].all(), f"{int(worse.sum()):,} pairs of tracts")

    # How strongly riders react: 1% more riding time
    share = lambda x: (today["people"] * x).sum()
    p = today["p"]
    odds = p / np.maximum(1 - p, 1e-12) * 1.01 ** -0.74612
    e = (share(odds / (1 + odds)) / share(p) - 1) * 100
    check("response to riding time is moderate", -0.8 < e < -0.3, f"1% more riding time, all trips: {e:+.2f}% riders")

    rows = {r["case"]: r for r in csv.DictReader(open(tr.HERE / "transit.csv", newline="", encoding="utf-8"))}
    fees = {r["case"]: r for r in csv.DictReader(open(tr.HERE / "fees.csv", newline="", encoding="utf-8"))}
    key = "revenue_from_commuters"
    check("charges match fees.csv", all(abs(float(fees[c][key]) - float(rows[c]["charge_paid_a_morning"])) < 2 for c in fees if c in rows), key)


if __name__ == "__main__":
    main()
