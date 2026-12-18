"""Predict how a transit change shifts commuters between car and transit with the log-time model (log_model.py,
fitted by log_time_fit.py), without refitting it.

Run from the repository folder, after log_time_fit.py final and, for a scenario, a run of the transit map's
transit_assign.py with --skims and a tag, for example:

    python library/maps/puget-sound-commute-transit-routes/transit_assign.py --skims --tag _alld        # the base trips
    python library/maps/puget-sound-commute-transit-routes/transit_assign.py --speed-up library/maps/puget-sound-commute-transit-routes/scenarios/route48_bus_lanes.csv --skims --tag _route48
    python library/analysis/puget-sound-commute-mode-choice/scenario_log.py _route48 --base=_alld

Options: --base=TAG (the base trips; default the files with no tag), --out=SUFFIX (name the outputs), --params=FILE (coefficients
to use, default log_model_parameters.csv; log_model_within_parameters.csv is the within-destination version), --write-base (also write the
base riders), and
--same-path-only (count only a shorter wait on the trip the pair already had; a floor, since the network's path switches are
noise), --c:NAME=VALUE (repeatable) to set a coefficient by hand (a sensitivity), for example --c:wait_min=-0.02; the constant is then
moved so the base number of transit commuters stays where the fitted model puts it.

For every observed 2024 commute between tracts (LODES), the chance of transit is worked out with the base trips and the
scenario's; driving times, densities and weights stay the same. Transit riders on a pair = commuters x the home tract's
share of workers who drive or take transit (ACS) x that chance. Peak-hour car trips change by each pair's car trips (the road
model's rates) times its change in the chance of driving.

User benefit is the change in the logit's log-sum, ln(1 + e^V) for car against transit, summed over commuters (each pair
floored at zero, the losses dropped being reported). It is turned into minutes of riding at the pair's own trip length:
a minute of riding is worth |b_ride| / R utility, where R is the riding minutes of the way the pair reaches transit in the base,
so the same utility is worth more minutes on a long trip. Writes scenario<tag><suffix>.csv and raw/od_transit_riders<tag><suffix>.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "maps" / "puget-sound-commute-road-volumes"))
import log_model as lm  # noqa: E402
import mode_choice as mc  # noqa: E402
import equilibrium as eq  # noqa: E402

TOP = 15


def read_theta(path="log_model_parameters.csv"):
    rows = list(csv.DictReader(open(HERE / path, newline="", encoding="utf-8")))
    return [r["term"] for r in rows], np.array([float(r["coefficient"]) for r in rows])


def main():
    args = sys.argv[1:]
    tag = args[0] if args and not args[0].startswith("--") else ""
    suffix = next((a.split("=", 1)[1] for a in args if a.startswith("--out=")), "")
    base_tag = next((a.split("=", 1)[1] for a in args if a.startswith("--base=")), "")
    override = {a[4:].split("=")[0]: float(a.split("=")[1]) for a in args if a.startswith("--c:")}
    params = next((a.split("=", 1)[1] for a in args if a.startswith("--params=")), "log_model_parameters.csv")
    names_t, th = read_theta(params)
    features = names_t[1:]
    mc.SKIMS = mc.SKIMS.with_name(f"transit_skims{base_tag}.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name(f"pnr_skims{base_tag}.csv")
    d0 = mc.load()
    if tag:
        mc.SKIMS = mc.SKIMS.with_name(f"transit_skims{tag}.csv")
        mc.PNR_SKIMS = mc.PNR_SKIMS.with_name(f"pnr_skims{tag}.csv")
        d1 = mc.load()
    else:
        d1 = d0
    assert np.array_equal(d0["oi"], d1["oi"]) and np.array_equal(d0["dj"], d1["dj"])
    if "--same-path-only" in args and d1 is not d0:
        # Count only a shorter wait on the trip the pair already had: where the quickest way (on foot, or by car to a lot) changed in
        # riding, walking, boardings or lateness, keep the base's trip. The network chooses paths on a linear cost, the model values
        # riding in logs, so a switch can look like a gain or a loss that is only the mismatch; this leaves it out.
        for pre in ("", "pnr_"):
            moved = np.zeros(len(d0["oi"]), bool)
            for f in ("ride_min", "walk_min", "boardings", "mean_late_min"):
                moved |= ~np.isclose(d0[pre + f], d1[pre + f], atol=1e-6)
            moved |= d0["ok_pnr" if pre else "ok_skim"] != d1["ok_pnr" if pre else "ok_skim"]
            print(f"--same-path-only: {int(moved.sum()):,} of {len(moved):,} pairs change {'the park-and-ride' if pre else 'the walk-access'} trip; kept as in the base")
            for k in list(d1):
                if (k.startswith("pnr_") == bool(pre)) and isinstance(d1[k], np.ndarray) and d1[k].shape == moved.shape \
                        and k in d0 and not k.startswith(("oi", "dj")) and k not in ("w", "car_min", "car_delay_min") \
                        and (k.endswith("_min") or k in ("boardings", "ok_pnr", "ok_skim", "pnr_boardings")):
                    d1[k] = np.where(moved, d0[k], d1[k])
    X0, ok0 = lm.design(d0, features)
    X1, ok1 = lm.design(d1, features)
    lam = 0.0
    n = len(d0["names"])
    weight = d0["car_n"] + d0["transit_n"]
    motor = np.divide(weight, d0["workers"], out=np.zeros(n), where=d0["workers"] > 0)
    people = d0["w"] * motor[d0["oi"]]
    if override:
        th_fit = th.copy()
        target = (people * mc.pair_prob(th_fit, X0, ok0, lam)).sum()
        for f, v in override.items():
            th[names_t.index(f)] = v
        lo, hi = -20.0, 20.0
        for _ in range(60):
            mid = (lo + hi) / 2
            t2 = th.copy()
            t2[0] = th_fit[0] + mid
            if (people * mc.pair_prob(t2, X0, ok0, lam)).sum() > target:
                hi = mid
            else:
                lo = mid
        th[0] = th_fit[0] + (lo + hi) / 2
        print(f"Coefficients set {override}; constant moved by {(lo + hi) / 2:+.3f} to keep {target:,.0f} base transit commuters")
    p0, p1 = mc.pair_prob(th, X0, ok0, lam), mc.pair_prob(th, X1, ok1, lam)
    r0, r1 = people * p0, people * p1
    rate = eq.car_trip_rates(d0["names"])
    rates = np.array([rate[t] for t in d0["names"]])[d0["oi"]]
    car_ratio = np.where(p0 < 1, (1 - p1) / np.maximum(1 - p0, 1e-9), 1.0)
    dcar = d0["w"] * rates * (car_ratio - 1)
    v0, a0 = mc.utility(th, X0, ok0, lam)
    v1, a1 = mc.utility(th, X1, ok1, lam)
    ride_ref = lm.reference_riding_minutes(d0, th, X0, ok0, lam)  # riding minutes of the base way of reaching transit
    b_ride = th[1 + features.index("ln_ride_min")]
    both = a0 & a1
    minutes = np.where(both, np.logaddexp(0, v1) - np.logaddexp(0, v0), 0.0) * ride_ref / -b_ride
    gain = people * minutes / 60
    benefit_h, dropped_h = float(np.maximum(gain, 0).sum()), float(np.minimum(gain, 0).sum())
    newly = a1 & ~a0
    r_foot0, r_car0 = lm.riding_minutes(d0)
    r_foot1, r_car1 = lm.riding_minutes(d1)
    t0 = np.where(ok0[0], r_foot0, np.where(ok0[1], r_car0, 0.0))
    t1 = np.where(ok1[0], r_foot1, np.where(ok1[1], r_car1, 0.0))
    faster = both & (t1 < t0 - 1e-9)
    # Median riding minutes of the base's transit commuters: the trip length at which weights in logs are quoted in minutes.
    order = np.argsort(ride_ref)
    cum = np.cumsum((r0 * (ride_ref > 0))[order])
    median_ride = float(ride_ref[order][np.searchsorted(cum, cum[-1] / 2)])
    rows = [
        {"measure": "commute pairs whose quickest transit trip got faster", "base": "", "scenario": int(faster.sum()), "change": ""},
        {"measure": "commuters on those pairs (car and transit, ACS shares)", "base": "", "scenario": round(people[faster].sum()),
         "change": ""},
        {"measure": "average riding minutes saved on those pairs, weighted by commuters", "base": "",
         "scenario": f"{np.average((t0 - t1)[faster], weights=people[faster]):.2f}" if faster.any() else "", "change": ""},
        {"measure": "transit commuters between tracts", "base": round(r0.sum()), "scenario": round(r1.sum()),
         "change": f"{r1.sum() - r0.sum():+.0f}"},
        {"measure": "transit share of car and transit commuters between tracts", "base": f"{r0.sum() / people.sum():.5f}",
         "scenario": f"{r1.sum() / people.sum():.5f}", "change": f"{(r1.sum() - r0.sum()) / people.sum():+.5f}"},
        {"measure": "peak-hour (7-8 a.m.) car trips, change", "base": "", "scenario": "", "change": f"{dcar.sum():+.1f}"},
        {"measure": "user benefit, hours of riding time saved per weekday commute (log-sum)", "base": "", "scenario": "",
         "change": f"{benefit_h:+.2f}"},
        {"measure": "hours of loss dropped (not counted)", "base": "", "scenario": "", "change": f"{dropped_h:+.2f}"},
        {"measure": "commuters on pairs where a transit trip first appears (not counted in the benefit)", "base": "",
         "scenario": round(people[newly].sum()), "change": int(newly.sum())},
        {"measure": "median riding minutes of the base's transit commuters", "base": f"{median_ride:.1f}", "scenario": "", "change": ""},
    ]
    gain_t = np.bincount(d0["oi"], weights=r1 - r0, minlength=n)
    for i in np.argsort(-gain_t)[:TOP]:
        if gain_t[i] > 0.5:
            rows.append({"measure": f"transit commuters from home tract {d0['names'][i]}",
                         "base": round(np.bincount(d0["oi"], weights=r0, minlength=n)[i]),
                         "scenario": round(np.bincount(d0["oi"], weights=r1, minlength=n)[i]), "change": f"{gain_t[i]:+.1f}"})
    out = HERE / f"scenario{tag}{suffix}.csv"
    mc.write(out, rows)
    for r in rows[:10]:
        print(r)
    if tag:
        mc.write_od(mc.RAW / f"od_transit_riders{tag}{suffix}.csv", d1, people, th, X1, ok1, lam)
    if not tag or override or "--write-base" in args:
        mc.write_od(mc.RAW / f"od_transit_riders_base{suffix or '_log'}.csv", d0, people, th, X0, ok0, lam)
    print(f"Wrote {out.name}")


if __name__ == "__main__":
    main()
