"""Predict how a transit change shifts commuters between car and transit, with the fitted
mode-choice model (the version used, BEST in mode_choice.py), without refitting it.

Run from the repository folder, after mode_choice.py and a scenario run of the transit map's
transit_assign.py with --skims and a tag, for example:

    python library/maps/puget-sound-commute-transit-routes/transit_assign.py --speed-up \
        library/maps/puget-sound-commute-transit-routes/scenarios/route48_bus_lanes.csv --skims --tag _route48
    python library/analysis/puget-sound-commute-mode-choice/scenario.py _route48

For every observed 2024 commute between tracts (LODES), the chance of transit is worked out
with the base transit trips (raw/transit_skims.csv) and with the scenario's
(raw/transit_skims<tag>.csv); driving times, densities and parameters stay the same. Transit
riders on a pair = commuters x the home tract's share of workers who drive or take transit
(ACS) x that chance, as in mode_choice.py. Peak-hour car trips change by each pair's car trips
(equilibrium.py's rates) times its change in the chance of driving, as in feedback.py.

Writes scenario<tag>.csv next to this file (regional totals, and the home tracts that change
most) and raw/od_transit_riders<tag>.csv (not committed), the scenario's transit riders for
transit_assign.py --demand.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "maps" / "puget-sound-commute-road-volumes"))
import mode_choice as mc  # noqa: E402
import equilibrium as eq  # noqa: E402

TOP = 15


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else sys.exit("Give the scenario's tag, for example _route48")
    skims = mc.SKIMS.with_name(f"transit_skims{tag}.csv")
    pnr = mc.PNR_SKIMS.with_name(f"pnr_skims{tag}.csv")
    if not skims.exists() or (mc.BEST in mc.PNR_VERSIONS and not pnr.exists()):
        sys.exit(f"No scenario skims at {skims} (and {pnr}): run transit_assign.py --skims --tag {tag} first")
    theta = {p["parameter"]: float(p["value"]) for p in mc.read(HERE / "parameters.csv") if p["version"] == mc.BEST}
    th = np.array([theta[f] for f in ["constant"] + mc.VERSIONS[mc.BEST]])
    d0 = mc.load()
    base = mc.SKIMS, mc.PNR_SKIMS
    mc.SKIMS, mc.PNR_SKIMS = skims, pnr
    d1 = mc.load()
    mc.SKIMS, mc.PNR_SKIMS = base
    assert np.array_equal(d0["oi"], d1["oi"]) and np.array_equal(d0["dj"], d1["dj"])
    X0, ok0 = mc.design(d0, mc.BEST)
    X1, ok1 = mc.design(d1, mc.BEST)
    lam = mc.NEST.get(mc.BEST, 1.0)
    p0, p1 = mc.pair_prob(th, X0, ok0, lam), mc.pair_prob(th, X1, ok1, lam)
    names, n = d0["names"], len(d0["names"])
    weight = d0["car_n"] + d0["transit_n"]
    motor = np.divide(weight, d0["workers"], out=np.zeros(n), where=d0["workers"] > 0)
    people = d0["w"] * motor[d0["oi"]]
    r0, r1 = people * p0, people * p1
    rate = eq.car_trip_rates(names)
    rates = np.array([rate[t] for t in names])[d0["oi"]]
    car_ratio = np.where(p0 < 1, (1 - p1) / np.maximum(1 - p0, 1e-9), 1.0)
    dcar = d0["w"] * rates * (car_ratio - 1)
    changed = np.abs(p1 - p0) > 1e-9
    # The time difference column (riding minus driving), for transit on foot or, where it isn't possible, by car.
    if X0.ndim == 3:
        t0 = np.where(ok0[0], X0[0, :, 1], np.where(ok0[1], X0[1, :, 1], 0.0))
        t1 = np.where(ok1[0], X1[0, :, 1], np.where(ok1[1], X1[1, :, 1], 0.0))
    else:
        t0, t1 = X0[:, 1], X1[:, 1]
    faster = t1 < t0 - 1e-9

    rows = [
        {"measure": "commute pairs whose quickest transit trip got faster", "base": "", "scenario": int(faster.sum()),
         "change": ""},
        {"measure": "commuters on those pairs (car and transit, ACS shares)", "base": "",
         "scenario": round(people[faster].sum()), "change": ""},
        {"measure": "average riding minutes saved on those pairs, weighted by commuters", "base": "",
         "scenario": f"{np.average((t0 - t1)[faster], weights=people[faster]):.2f}" if faster.any() else "",
         "change": ""},
        {"measure": "transit commuters between tracts", "base": round(r0.sum()), "scenario": round(r1.sum()),
         "change": f"{r1.sum() - r0.sum():+.0f}"},
        {"measure": "transit share of car and transit commuters between tracts", "base": f"{r0.sum() / people.sum():.5f}",
         "scenario": f"{r1.sum() / people.sum():.5f}", "change": f"{(r1.sum() - r0.sum()) / people.sum():+.5f}"},
        {"measure": "peak-hour (7-8 a.m.) car trips, change", "base": "", "scenario": "", "change": f"{dcar.sum():+.1f}"},
    ]
    gain = np.bincount(d0["oi"], weights=r1 - r0, minlength=n)
    for i in np.argsort(-gain)[:TOP]:
        if gain[i] > 0.5:
            rows.append({"measure": f"transit commuters from home tract {names[i]}", "base": round(np.bincount(
                d0["oi"], weights=r0, minlength=n)[i]), "scenario": round(np.bincount(d0["oi"], weights=r1, minlength=n)[i]),
                "change": f"{gain[i]:+.1f}"})
    mc.write(HERE / f"scenario{tag}.csv", rows)
    for r in rows:
        print(r)
    mc.write_od(mc.RAW / f"od_transit_riders{tag}.csv", d1, people, th, X1, ok1, lam)
    print(f"Wrote scenario{tag}.csv and raw/od_transit_riders{tag}.csv; pairs changed: {int(changed.sum()):,}")


if __name__ == "__main__":
    main()
