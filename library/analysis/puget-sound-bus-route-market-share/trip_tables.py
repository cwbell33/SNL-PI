"""Every weekday trip between census tracts, by car or transit, for each part of the day: the pool a bus route could draw from.

Run from the repository folder, after the full-day model's inputs are in place:

    python library/analysis/puget-sound-bus-route-market-share/trip_tables.py
    python library/analysis/puget-sound-bus-route-market-share/trip_tables.py --income   # neighborhood income (income_variant.py)

The full-day model (../puget-sound-full-day-model) already works out every trip and then keeps only the transit ones for
routing. This keeps both: raw/trips_<part>.npz holds, for each pair of tracts in the direction travelled, all car and transit
trips ("total") and the model's transit trips today ("transit"), those of them that are commutes
("commute_transit"), and driving minutes ("car_min"). The same functions, rates,
constants and commute attendance factors are used, and the transit totals are checked against fullday_base.csv.
Not in it, as in the model: trips under 1.5 miles, trips inside a tract, trips on foot or by bike, working from home, and trips
that start or end outside King, Pierce and Snohomish counties. The six parts of the day run side by side.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "puget-sound-full-day-model"))
sys.path.insert(0, str(HERE))
RAW = HERE / "raw"


def noncommute(period, income=False, delta=None, tag=None, pull=None):
    """All trips other than commutes in one part of the day, and the transit ones, as fullday.noncommute works them out. With
    income, home-based trips use the home tract's income (income_variant.py). tag names a scenario's transit times: trips and
    destinations stay today's, only the choice of transit changes, and the hours saved are worked out as in benefits.py."""
    import core
    import fullday as fd
    names, feat = core.tracts()
    hh, wk = fd.base_groups(names)
    n = len(names)
    b, means = core.nc_params(), core.household_means()
    home_term = np.zeros((n, 3))
    if income:
        import income_variant as iv
        b = iv.params()
        delta = iv.calibration() if delta is None else delta
        home_term = iv.home_terms(names, b, means)
        pull = iv.pulls(feat) if pull is None else pull
    delta = fd.calibration() if delta is None else delta
    rates = pd.read_csv(fd.HERE / "noncommute_rates.csv")
    dest = fd.read_csv("destination_parameters.csv")
    allowed = core.straight_km(feat) >= core.MIN_KM
    np.fill_diagonal(allowed, False)
    pull = np.zeros(n) if pull is None else pull  # extra attraction of each tract (income_variant.py)
    ends = np.zeros(n)  # trip ends other than the traveller's home
    jobs, pop = feat.jobs.to_numpy(), feat.population.to_numpy()
    car = core.car_minutes(names, period)
    lncar = np.log(np.maximum(np.nan_to_num(car, nan=999.0), 1.0))
    tr = core.transit(names, f"_tp_{period}")
    new = core.transit(names, tag) if tag else None
    total, transit, by_home = np.zeros((n, n)), np.zeros((n, n)), {"yes": 0.0, "no": 0.0}
    changed, saved = np.zeros((n, n)), np.zeros((n, n))
    if tag:
        minutes = np.maximum(np.where(tr["ok"], tr["ride_min"] + core.LATE * tr["mean_late_min"], new["ride_min"] + core.LATE * new["mean_late_min"]), 1.0)
    for k, g in enumerate(core.GROUPS):
        for p in core.PURPOSES:
            V0 = core.nc_utility(b, feat, car, tr, period, g, p, means)
            V1 = core.nc_utility(b, feat, car, new, period, g, p, means) if tag else None
            for hb in ("yes", "no"):
                r = rates[(rates.group == g) & (rates.home_based == hb) & (rates.purpose == p) & (rates.period == period)]
                rate = float(r.trips_per_household.sum())
                if rate <= 0:
                    continue
                add = delta.get((hb, period), 0.0) + (home_term[:, k][:, None] if hb == "yes" else 0.0)
                share = lambda V: np.where(np.isfinite(V), 1 / (1 + np.exp(-np.clip(V, -30, 30))), 0.0)
                V = V0 + add
                L = np.logaddexp(0.0, V)
                home = float(r.to_home_share.iloc[0]) if hb == "yes" and "to_home_share" in r else 0.0
                c = dest[fd.CLASS_OF[p]] if hb == "yes" else dest[3]
                gw, th, aw = float(c["driving_weight"]), min(max(float(c["theta_transit"]), 0.0), 1.0), float(c["population_weight"])
                size = np.log(jobs + aw * pop + 1e-9) + pull
                U = np.where(allowed, size[None, :] - gw * lncar + th * L, -np.inf)
                P = np.exp(U - U.max(axis=1, keepdims=True))
                P /= P.sum(axis=1, keepdims=True)
                made = hh[:, k] * rate if hb == "yes" else hh[:, k].sum() * rate * np.exp(size) / np.exp(size).sum()
                trips = made[:, None] * P
                ends += trips.sum(axis=0) + (made if hb == "no" else 0.0)
                riders = trips * share(V)
                by_home[hb] += float(riders.sum())
                parts = [(total, trips), (transit, riders)]
                if tag:
                    W = V1 + add
                    parts += [(changed, trips * share(W)), (saved, trips * (np.logaddexp(0.0, W) - L) * minutes / abs(b["ln_ride"]) / 60)]
                for out, x in parts:
                    out += x * (1 - home) + (x * home).T
    return total, transit, by_home, car, changed, saved, ends


def part(job):
    period, income = job
    import core
    import fullday as fd
    names, _ = core.tracts()
    n = len(names)
    total, transit, _, car, _, _, _ = noncommute(period, income)
    commute_transit = np.zeros((n, n))
    if period in ("peak", "pm"):  # commutes: to work in the morning peak, home in the PM peak
        _, wk = fd.base_groups(names)
        d, walk, pnr, _ = fd.commute(names, "_alld", wk)
        att = fd.attendance()
        acs = np.divide(d["car_n"] + d["transit_n"], d["workers"], out=np.zeros(n), where=d["workers"] > 0)
        share = wk / np.maximum(wk.sum(axis=1, keepdims=True), 1e-9)
        people = d["w"] * acs[d["oi"]] * share.sum(axis=1)[d["oi"]]
        riders = (walk + pnr) * att["transit"]
        everyone = (people - walk - pnr) * att["car"] + riders
        C, R = np.zeros((n, n)), np.zeros((n, n))
        np.add.at(C, (d["oi"], d["dj"]), everyone)
        np.add.at(R, (d["oi"], d["dj"]), riders)
        total += C if period == "peak" else C.T
        commute_transit = R if period == "peak" else R.T
        transit += commute_transit
    RAW.mkdir(exist_ok=True)
    np.savez_compressed(RAW / f"trips{'_income' if income else ''}_{period}.npz", tracts=np.array(names), total=total, transit=transit, commute_transit=commute_transit, car_min=car)
    return period, float(total.sum()), float(transit.sum())


def main():
    periods = ["early", "peak", "midday", "pm", "evening", "night"]
    with ProcessPoolExecutor(6) as ex:
        out = list(ex.map(part, [(p, "--income" in sys.argv) for p in periods]))
    base = pd.read_csv(HERE.parent / "puget-sound-full-day-model" / "fullday_base.csv")
    base = base[base.purpose != "households"].groupby("period")[["trips", "transit_trips"]].sum()
    for p, a, t in out:
        print(f"{p:8} all trips {a:12,.0f} (model {base.trips[p]:12,.0f})   transit {t:9,.0f} (model {base.transit_trips[p]:9,.0f})")
    print(f"all day  {sum(x[1] for x in out):,.0f} trips, {sum(x[2] for x in out):,.0f} by transit")


if __name__ == "__main__":
    main()
