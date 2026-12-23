"""Riders' time saved by a change to the transit network, for commutes and other trips over the whole weekday.

Imported by scenario scripts (for example ballard-link-alternatives/fullday_benefits.py); not run on its own.

For every trip the full-day model has today (fixed: today's trips, destinations and car ownership), the change in the log-sum of
car and transit, ln(1 + e^V), between today's network and the scenario's is turned into minutes of riding at that trip's own
length: a minute of riding is worth |b_ride| / R utility, R the trip's riding minutes (with 3 times the expected minutes late)
on today's network, or the scenario's where today has no transit trip. This is the log-sum measure of user benefit
(Small and Rosen 1981): time saved by people who already ride, half the gain of people who switch, and time lost where a trip
gets worse, all counted (net). It is the same measure as the commute model's scenario script, for all trips.
- Commutes: the commute model by vehicle group (b_ride -0.746), on the morning network; both trips of the day count, at the
  survey's 2023 attendance (home-to-work trips by car and transit against what every-weekday commuting would give).
- Other trips: the non-commute model (b_ride -0.721, with the calibration constants), on each part of the day's network.
Not counted: time saved by drivers on less crowded roads, the gain to households that give up a car, trips under 1.5 miles,
and weekends.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import fullday as fd  # noqa: E402

lt = fd.lt


def _load(tag):
    mc = lt.mc
    mc.SKIMS = mc.SKIMS.with_name(f"transit_skims{tag}.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name(f"pnr_skims{tag}.csv")
    d = mc.load()
    if core.LAND_USE:
        import landuse
        landuse.apply_commute(d)
    return d


def commute_hours(names, peak_tag, workers, base_peak="_alld"):
    d0, d1 = _load(base_peak), _load(peak_tag)
    assert np.array_equal(d0["oi"], d1["oi"]) and np.array_equal(d0["dj"], d1["dj"])
    pub = {r["term"]: float(r["coefficient"]) for r in lt.csv.DictReader(open(core.MODE / "log_model_parameters.csv", encoding="utf-8"))}
    st2 = {r["term"]: float(r["coefficient"]) for r in fd.read_csv(f"commute_by_vehicles_parameters{fd.core.SUFFIX}.csv")}
    jt = [k for k in st2 if k.startswith("j_")]
    core.add_commute_jurisdictions(d0, jt)
    core.add_commute_jurisdictions(d1, jt)
    cols = lt.PAIR + lt.HOME + jt + ["park_and_ride_constant"]
    X0, ok0 = lt.lm.design(d0, cols)
    X1, ok1 = lt.lm.design(d1, cols)
    theta = np.array([st2.get("constant", pub["constant"])] + [st2[c] if c in st2 else pub[c] for c in cols])
    gamma = {"none": st2["no_vehicle"], "one": st2["one_vehicle"], "two_or_more": 0.0}
    b_ride = abs(theta[1 + cols.index("ln_ride_min")])
    n, oi = len(names), d0["oi"]
    motor = workers.sum(axis=1)
    acs_motor = np.divide(d0["car_n"] + d0["transit_n"], d0["workers"], out=np.zeros(n), where=d0["workers"] > 0)
    gain = loss = 0.0
    for k, g in enumerate(core.GROUPS):
        th = theta.copy(); th[0] += gamma[g]
        o0, o1 = ok0.copy(), ok1.copy()
        if g == "none":
            o0[1] = False; o1[1] = False
        v0, a0 = lt.mc.utility(th, X0, o0, 0.0)
        v1, a1 = lt.mc.utility(th, X1, o1, 0.0)
        ls0 = np.where(a0, np.logaddexp(0, v0), 0.0)
        ls1 = np.where(a1, np.logaddexp(0, v1), 0.0)
        r = np.where(a0, lt.lm.reference_riding_minutes(d0, th, X0, o0, 0.0), lt.lm.reference_riding_minutes(d1, th, X1, o1, 0.0))
        share_g = np.divide(workers[:, k], motor, out=np.zeros(n), where=motor > 0)
        people = d0["w"] * acs_motor[oi] * share_g[oi]
        h = people * (ls1 - ls0) * r / b_ride / 60
        gain += float(h[h > 0].sum()); loss += float(h[h < 0].sum())
    hw = pd.read_csv(HERE / f"fullday_commute_attendance{fd.core.SUFFIX}.csv").set_index("mode")
    overall = float(hw.survey_2023_home_work_trips.sum() / hw.model_trips_if_every_weekday.sum())  # attendance of all car and transit commuters
    return 2 * overall * gain, 2 * overall * loss


def noncommute_hours(names, feat, period_tags, households, base_period_tags=None):
    base_period_tags = base_period_tags or {p: f"_tp_{p}" for p in core.PERIODS}
    b, hh = core.nc_params(), core.household_means()
    delta = fd.calibration()
    rates = pd.read_csv(HERE / "noncommute_rates.csv")
    dest = fd.read_csv("destination_parameters.csv")
    km = core.straight_km(feat)
    allowed = km >= core.MIN_KM
    np.fill_diagonal(allowed, False)
    jobs, pop = feat.jobs.to_numpy(), feat.population.to_numpy()
    b_ride = abs(b["ln_ride"])
    gain = loss = 0.0
    by_period = {}
    for period in core.PERIODS:
        car = core.car_minutes(names, period)
        lncar = np.log(np.maximum(np.nan_to_num(car, nan=999.0), 1.0))
        tr0, tr1 = core.transit(names, base_period_tags[period]), core.transit(names, period_tags[period])
        R = np.where(tr0["ok"], tr0["ride_min"] + core.LATE * tr0["mean_late_min"], tr1["ride_min"] + core.LATE * tr1["mean_late_min"])
        R = np.maximum(R, 1.0)
        hp = 0.0
        for k, g in enumerate(core.GROUPS):
            for p in core.PURPOSES:
                W0 = core.nc_utility(b, feat, car, tr0, period, g, p, hh)
                W1 = core.nc_utility(b, feat, car, tr1, period, g, p, hh)
                for hb in (True, False):
                    r = rates[(rates.group == g) & (rates.home_based == ("yes" if hb else "no")) & (rates.purpose == p) & (rates.period == period)]
                    rate = float(r.trips_per_household.sum())
                    if rate <= 0:
                        continue
                    dc = delta.get(("yes" if hb else "no", period), 0.0)
                    V0, V1 = W0 + dc, W1 + dc
                    L0 = np.logaddexp(0.0, V0)
                    c = dest[fd.CLASS_OF[p]] if hb else dest[3]
                    gw, th, aw = float(c["driving_weight"]), min(max(float(c["theta_transit"]), 0.0), 1.0), float(c["population_weight"])
                    size = np.log(jobs + aw * pop + 1e-9)
                    U = np.where(allowed, size[None, :] - gw * lncar + th * L0, -np.inf)
                    P = np.exp(U - U.max(axis=1, keepdims=True))
                    P /= P.sum(axis=1, keepdims=True)
                    total = households[:, k].sum() * rate
                    origins = households[:, k] * rate if hb else total * np.exp(size) / np.exp(size).sum()
                    trips = origins[:, None] * P
                    h = trips * (np.logaddexp(0.0, V1) - L0) * R / b_ride / 60
                    gain += float(h[h > 0].sum()); loss += float(h[h < 0].sum()); hp += float(h.sum())
        by_period[period] = hp
    return gain, loss, by_period


def time_savings(peak_tag, period_tags, base_peak="_alld", base_period_tags=None):
    """Net weekday hours saved by transit riders: commutes and other trips, with the gains and losses apart. The base network is
    today's unless base_peak and base_period_tags name another (such as the 2046 network without Ballard Link)."""
    names, feat = core.tracts()
    hh0, wk0 = fd.base_groups(names)
    cg, cl = commute_hours(names, peak_tag, wk0, base_peak)
    ng, nl, byp = noncommute_hours(names, feat, period_tags, hh0, base_period_tags)
    return {"commute_hours_gained": cg, "commute_hours_lost": cl, "commute_net_hours": cg + cl,
            "other_trip_hours_gained": ng, "other_trip_hours_lost": nl, "other_trip_net_hours": ng + nl,
            "net_hours": cg + cl + ng + nl, **{f"other_trip_net_hours_{p}": v for p, v in byp.items()}}
