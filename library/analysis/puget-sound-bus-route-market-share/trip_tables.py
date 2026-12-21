"""Every weekday trip between census tracts, by car or transit, for each part of the day: the pool a bus route could draw from.

Run from the repository folder, after the full-day model's inputs are in place:

    python library/analysis/puget-sound-bus-route-market-share/trip_tables.py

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
RAW = HERE / "raw"


def part(period):
    import core
    import fullday as fd
    names, feat = core.tracts()
    hh, wk = fd.base_groups(names)
    n = len(names)
    b, means, delta = core.nc_params(), core.household_means(), fd.calibration()
    rates = pd.read_csv(fd.HERE / "noncommute_rates.csv")
    dest = fd.read_csv("destination_parameters.csv")
    allowed = core.straight_km(feat) >= core.MIN_KM
    np.fill_diagonal(allowed, False)
    jobs, pop = feat.jobs.to_numpy(), feat.population.to_numpy()
    car = core.car_minutes(names, period)
    lncar = np.log(np.maximum(np.nan_to_num(car, nan=999.0), 1.0))
    tr = core.transit(names, f"_tp_{period}")
    total, transit = np.zeros((n, n)), np.zeros((n, n))
    for k, g in enumerate(core.GROUPS):  # as fullday.noncommute, keeping all trips as well as the transit ones
        for p in core.PURPOSES:
            V0 = core.nc_utility(b, feat, car, tr, period, g, p, means)
            for hb in (True, False):
                r = rates[(rates.group == g) & (rates.home_based == ("yes" if hb else "no")) & (rates.purpose == p) & (rates.period == period)]
                rate = float(r.trips_per_household.sum())
                if rate <= 0:
                    continue
                V = V0 + delta.get(("yes" if hb else "no", period), 0.0)
                pt = np.where(np.isfinite(V), 1 / (1 + np.exp(-np.clip(V, -30, 30))), 0.0)
                L = np.logaddexp(0.0, V)
                home = float(r.to_home_share.iloc[0]) if hb and "to_home_share" in r else 0.0
                c = dest[fd.CLASS_OF[p]] if hb else dest[3]
                gw, th, aw = float(c["driving_weight"]), min(max(float(c["theta_transit"]), 0.0), 1.0), float(c["population_weight"])
                size = np.log(jobs + aw * pop + 1e-9)
                U = np.where(allowed, size[None, :] - gw * lncar + th * L, -np.inf)
                P = np.exp(U - U.max(axis=1, keepdims=True))
                P /= P.sum(axis=1, keepdims=True)
                made = hh[:, k] * rate if hb else hh[:, k].sum() * rate * np.exp(size) / np.exp(size).sum()
                trips = made[:, None] * P
                for out, x in ((total, trips), (transit, trips * pt)):
                    out += x * (1 - home) + (x * home).T
    commute_transit = np.zeros((n, n))
    if period in ("peak", "pm"):  # commutes: to work in the morning peak, home in the PM peak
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
    np.savez_compressed(RAW / f"trips_{period}.npz", tracts=np.array(names), total=total, transit=transit, commute_transit=commute_transit, car_min=car)
    return period, float(total.sum()), float(transit.sum())


def main():
    periods = ["early", "peak", "midday", "pm", "evening", "night"]
    with ProcessPoolExecutor(6) as ex:
        out = list(ex.map(part, periods))
    base = pd.read_csv(HERE.parent / "puget-sound-full-day-model" / "fullday_base.csv")
    base = base[base.purpose != "households"].groupby("period")[["trips", "transit_trips"]].sum()
    for p, a, t in out:
        print(f"{p:8} all trips {a:12,.0f} (model {base.trips[p]:12,.0f})   transit {t:9,.0f} (model {base.transit_trips[p]:9,.0f})")
    print(f"all day  {sum(x[1] for x in out):,.0f} trips, {sum(x[2] for x in out):,.0f} by transit")


if __name__ == "__main__":
    main()
