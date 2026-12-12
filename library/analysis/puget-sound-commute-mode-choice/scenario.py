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
    # Optional --wait=W: a minute of waiting weighs W minutes of riding instead of the fitted weight (a sensitivity; the
    # other parameters are not refitted). Outputs get a _w<W> suffix, and the base riders are written too.
    wait = next((float(a.split("=")[1]) for a in sys.argv[2:] if a.startswith("--wait=")), None)
    # Optional --w:NAME=W (repeatable): the weight on feature NAME, in minutes of riding (for example --w:wait_midday_min=0.4
    # adds the midday waiting along the trip, which the fitted version doesn't have). --wait=W is --w:wait_min=W.
    extra = {a[4:].split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:] if a.startswith("--w:")}
    if wait is not None:
        extra["wait_min"] = wait
    suffix = "" if wait is None else f"_w{wait:g}"
    if extra and wait is None:
        suffix = "_w" + "_".join(f"{k.replace('wait_', '').replace('_min', '')}{v:g}" for k, v in sorted(extra.items()))
    out_suffix = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--out=")), None)
    if out_suffix is not None:  # name the outputs yourself, for example --out=_mid
        suffix = out_suffix
    # Optional --base=TAG: the base trips are those of an earlier run with that tag (for example one that chose paths with
    # --path-weights, so the scenario's paths are chosen the same way) instead of the default network's.
    base_tag = next((a.split("=")[1] for a in sys.argv[2:] if a.startswith("--base=")), "")
    skims = mc.SKIMS.with_name(f"transit_skims{tag}.csv")
    pnr = mc.PNR_SKIMS.with_name(f"pnr_skims{tag}.csv")
    if not skims.exists() or (mc.BEST in mc.PNR_VERSIONS and not pnr.exists()):
        sys.exit(f"No scenario skims at {skims} (and {pnr}): run transit_assign.py --skims --tag {tag} first")
    theta = {p["parameter"]: float(p["value"]) for p in mc.read(HERE / "parameters.csv") if p["version"] == mc.BEST}
    th = np.array([theta[f] for f in ["constant"] + mc.VERSIONS[mc.BEST]])
    version = mc.BEST
    if extra:
        version = "scenario with set weights"
        new = [f for f in extra if f not in mc.VERSIONS[mc.BEST]]
        mc.VERSIONS[version] = mc.VERSIONS[mc.BEST] + new
        mc.PNR_VERSIONS.add(version)
        mc.NEST[version] = mc.NEST[mc.BEST]
        th = np.append(th, np.zeros(len(new)))
        for f, w in extra.items():
            th[1 + mc.VERSIONS[version].index(f)] = w * th[1]
    base = mc.SKIMS, mc.PNR_SKIMS
    if base_tag:
        mc.SKIMS, mc.PNR_SKIMS = base[0].with_name(f"transit_skims{base_tag}.csv"), base[1].with_name(f"pnr_skims{base_tag}.csv")
    d0 = mc.load()
    mc.SKIMS, mc.PNR_SKIMS = skims, pnr
    d1 = mc.load()
    mc.SKIMS, mc.PNR_SKIMS = base
    assert np.array_equal(d0["oi"], d1["oi"]) and np.array_equal(d0["dj"], d1["dj"])
    X0, ok0 = mc.design(d0, version)
    X1, ok1 = mc.design(d1, version)
    lam = mc.NEST.get(version, 1.0)
    names, n = d0["names"], len(d0["names"])
    weight = d0["car_n"] + d0["transit_n"]
    motor = np.divide(weight, d0["workers"], out=np.zeros(n), where=d0["workers"] > 0)
    people = d0["w"] * motor[d0["oi"]]
    if extra:
        # Keep the base transit commuters where the fitted weights put them, by moving the constant, so the
        # comparison is of responses and not of a different mode share.
        th_fit = np.append(np.array([theta[f] for f in ["constant"] + mc.VERSIONS[mc.BEST]]), np.zeros(len(th) - 1 - len(mc.VERSIONS[mc.BEST])))
        target = (people * mc.pair_prob(th_fit, X0, ok0, lam)).sum()
        lo, hi = -20.0, 20.0
        for _ in range(60):
            mid = (lo + hi) / 2
            t2 = th.copy(); t2[0] = th_fit[0] + mid
            if (people * mc.pair_prob(t2, X0, ok0, lam)).sum() > target:
                hi = mid
            else:
                lo = mid
        th[0] = th_fit[0] + (lo + hi) / 2
        print(f"Weights set (minutes of riding per minute) {extra}; constant moved by {(lo + hi) / 2:+.3f} to keep {target:,.0f} base transit commuters")
    p0, p1 = mc.pair_prob(th, X0, ok0, lam), mc.pair_prob(th, X1, ok1, lam)
    r0, r1 = people * p0, people * p1
    rate = eq.car_trip_rates(names)
    rates = np.array([rate[t] for t in names])[d0["oi"]]
    car_ratio = np.where(p0 < 1, (1 - p1) / np.maximum(1 - p0, 1e-9), 1.0)
    dcar = d0["w"] * rates * (car_ratio - 1)
    changed = np.abs(p1 - p0) > 1e-9
    # User benefit: the change in the logit's log-sum, ln(1 + e^V) for car against transit, in minutes of riding
    # (divided by the weight on a minute of riding minus driving). It counts the time saved by those who already
    # ride, and half the gain of those who switch (the rule of half, exactly, for a logit).
    v0, a0 = mc.utility(th, X0, ok0, lam)
    v1, a1 = mc.utility(th, X1, ok1, lam)
    # Clock time saved by those who ride in the base: the scheduled minutes of a transit trip (riding, waiting, walking
    # and any drive to the lot), before and after, on the way each pair reaches transit in the base (weights held fixed,
    # so a change of access doesn't pass for a time saving).
    _, _, w0 = mc.access(th, X0, ok0, lam) if X0.ndim == 3 else (None, None, None)

    def transit_clock_min(d):
        t = np.stack([d["ride_min"] + d["wait_and_walk_min"],
                      d["pnr_ride_min"] + d["pnr_drive_min"] + d["pnr_wait_and_walk_min"]])
        return (w0 * t).sum(axis=0)
    clock_h = float((people * p0 * np.where(a0 & a1, transit_clock_min(d0) - transit_clock_min(d1), 0.0)).sum() / 60) \
        if X0.ndim == 3 else float("nan")
    # Only pairs with a transit trip both before and after count. Where a trip first appears (usually because a bus
    # now beats walking the whole way) the log-sum would book the whole value of the option, though those commuters
    # could already get there; those pairs are counted separately.
    # Pairs are also never worse off: more service leaves the old path available, and a pair's log-sum can only fall
    # because the network picks paths by clock time, ignoring the weight on a boarding (a quicker trip with a transfer
    # replaces the old path). So a pair's gain is floored at zero, and the losses dropped are reported.
    both = a0 & a1
    gain = people * np.where(both, np.logaddexp(0, v1) - np.logaddexp(0, v0), 0.0) / -th[1] / 60
    benefit_h = float(np.maximum(gain, 0.0).sum())
    dropped_h = float(np.minimum(gain, 0.0).sum())
    newly = a1 & ~a0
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
        {"measure": "clock hours saved per morning commute by those who ride in the base (scheduled minutes)", "base": "",
         "scenario": "", "change": f"{clock_h:+.2f}"},
        {"measure": "user benefit, hours of riding time saved per morning commute (log-sum)", "base": "", "scenario": "",
         "change": f"{benefit_h:+.2f}"},
        {"measure": "hours of loss dropped where the network's quickest path adds a boarding (not counted)", "base": "",
         "scenario": "", "change": f"{dropped_h:+.2f}"},
        {"measure": "commuters on pairs where a transit trip first appears (not counted in the benefit)", "base": "",
         "scenario": round(people[newly].sum()), "change": int(newly.sum())},
    ]
    gain = np.bincount(d0["oi"], weights=r1 - r0, minlength=n)
    for i in np.argsort(-gain)[:TOP]:
        if gain[i] > 0.5:
            rows.append({"measure": f"transit commuters from home tract {names[i]}", "base": round(np.bincount(
                d0["oi"], weights=r0, minlength=n)[i]), "scenario": round(np.bincount(d0["oi"], weights=r1, minlength=n)[i]),
                "change": f"{gain[i]:+.1f}"})
    mc.write(HERE / f"scenario{tag}{suffix}.csv", rows)
    for r in rows:
        print(r)
    mc.write_od(mc.RAW / f"od_transit_riders{tag}{suffix}.csv", d1, people, th, X1, ok1, lam)
    if extra:
        mc.write_od(mc.RAW / f"od_transit_riders_base{suffix}.csv", d0, people, th, X0, ok0, lam)
    print(f"Wrote scenario{tag}{suffix}.csv and raw/od_transit_riders{tag}{suffix}.csv; pairs changed: {int(changed.sum()):,}")


if __name__ == "__main__":
    main()
