"""Doubly constrained gravity model of home-to-work commuting between census
tracts in King, Pierce and Snohomish counties.

Needs Python 3.8+ and numpy. Run from the repository folder, after the two
datasets' fetch scripts (the model reads the exact flows they leave in raw/):

    python library/datasets/puget-sound-commute-flows-lodes/fetch.py
    python library/analysis/puget-sound-commute-gravity-model/model.py calibrate
    python library/analysis/puget-sound-commute-gravity-model/model.py scenario my_scenario.csv

For travel times, also run the travel-time dataset's fetch.py and compute.py
(see its README); without them the model uses distance only.

The model (Wilson's doubly constrained spatial interaction model, in the form
tested by Lenormand, Bassolas and Ramasco 2016):

    T_ij = A_i O_i B_j D_j f(c_ij)

- O_i: workers living in tract i with a job in another tract of the region;
- D_j: jobs in tract j held by people living in another tract of the region;
- c_ij: the cost of travel between the two tracts' points: straight-line
  distance in km, or weekday-morning car or transit travel time in minutes
  (from the puget-sound-tract-travel-times dataset, if its compute.py has run);
- f: deterrence, either exp(-beta c) or c^(-beta);
- A_i, B_j: balancing factors, found by iterative proportional fitting so that
  every tract sends O_i and receives D_j.
Flows within a tract are left out, as in Lenormand et al.

beta is chosen to maximise the common part of commuters (CPC), the share of
commuters the model puts in the right tract pair:
    CPC = 1 - 0.5 * sum |T_obs - T_model| / N

'calibrate' writes, next to this file:
- parameters.csv: beta, fit and mean trip length for each year, cost and
  deterrence form, plus an out-of-time test (beta from 2019 used on 2024 trip ends);
- county_flows_model.csv: observed and modelled flows between the three counties;
- trip_lengths.csv: observed and modelled share of commuters by 2 km distance band;
- commute_times.csv (with travel times): observed commuters' average car time and
  how many could make the trip by transit within 60 and 180 minutes.

'scenario' takes a CSV with columns tract, added_population, added_jobs (any
other columns are ignored), changes the base year's trip ends, reruns the model
with a calibrated cost and deterrence form (default: car time, exponential;
change with --cost and --form) and writes scenario_result.csv: the change
in commuters between counties and in total straight-line commute distance.
New residents add commuters at their tract's base-year rate of in-region
commuters per resident; new jobs add trip ends one for one, scaled with all
other destinations so that total jobs equal total commuters.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("This model needs numpy: python -m pip install numpy")

HERE = Path(__file__).parent
LIBRARY = HERE.parent.parent
FLOWS = LIBRARY / "datasets" / "puget-sound-commute-flows-lodes"
POP = LIBRARY / "datasets" / "puget-sound-tract-population"
TIMES = LIBRARY / "datasets" / "puget-sound-tract-travel-times" / "raw" / "travel_times.csv"
# Driving times with morning congestion, from the road model (equilibrium.py --skims): see load_delay.
CAR_SKIMS = LIBRARY / "maps" / "puget-sound-commute-road-volumes" / "raw" / "car_skims.npz"
YEARS = (2019, 2024)
BASE_YEAR = 2024
FORMS = ("exponential", "power")
BOUNDS = {"exponential": (0.005, 2.0), "power": (0.05, 6.0)}  # beta search range: per km, and unitless
BAND_KM = 2
MAX_MIN = 180  # transit pairs not reachable within 3 hours are given 180 minutes
MIN_MIN = 1  # travel times under a minute are rounded up, so the power form stays finite
EARTH_RADIUS_KM = 6371.0088


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_zones():
    """Tracts with any trip end in either year, their points and county."""
    rows = [r for r in read_csv(FLOWS / "tracts.csv") if r["year"] == str(BASE_YEAR)]
    zones = [r["tract"] for r in rows]
    lat = np.radians([float(r["lat"]) for r in rows])
    lon = np.radians([float(r["lon"]) for r in rows])
    county = [r["county"] for r in rows]
    return zones, lat, lon, county


def distances(lat, lon):
    dlat = lat[:, None] - lat[None, :]
    dlon = lon[:, None] - lon[None, :]
    a = np.sin(dlat / 2) ** 2 + np.cos(lat)[:, None] * np.cos(lat)[None, :] * np.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def load_costs(zones, d, skims=CAR_SKIMS):
    """Cost matrices: straight-line km always; car and transit minutes when computed."""
    costs = {"distance_km": d}
    if not TIMES.exists():
        print(f"No travel times at {TIMES}; fitting on distance only")
        return costs
    index = {z: i for i, z in enumerate(zones)}
    car = np.full(d.shape, np.nan)
    transit = np.full(d.shape, np.nan)
    for r in read_csv(TIMES):
        i, j = index.get(r["from_id"]), index.get(r["to_id"])
        if i is None or j is None:
            continue
        if r["car_min"]:
            car[i, j] = float(r["car_min"])
        if r["transit_min"]:
            transit[i, j] = float(r["transit_min"])
    # Pairs without a car route: Vashon Island's tracts (R5 doesn't drive onto ferries) take the transit
    # time, which includes the ferry. Where there is no transit time either (tract 53053070100, whose point
    # R5 could not link to a drivable road), car time is estimated from straight-line distance with a
    # line fitted on every pair that has both.
    off = ~np.eye(len(zones), dtype=bool)
    filled = np.isnan(car) & ~np.isnan(transit) & off
    car[filled] = transit[filled]
    known = ~np.isnan(car) & off
    slope, intercept = np.polyfit(d[known], car[known], 1)
    estimated = np.isnan(car) & off & (d > 0)
    car[estimated] = intercept + slope * d[estimated]
    print(f"car_min: {int(filled.sum()):,} pairs take the transit time; {int(estimated.sum()):,} pairs "
          f"estimated as {intercept:.1f} + {slope:.2f} x km")
    np.fill_diagonal(car, 0.0)
    np.fill_diagonal(transit, 0.0)
    for name, m in (("car_min", car), ("transit_min", transit)):
        off = ~np.eye(len(zones), dtype=bool)
        missing = int(np.isnan(m[off]).sum())
        if missing:
            print(f"{name}: {missing:,} pairs unreachable, set to {MAX_MIN} minutes")
        m = np.where(np.isnan(m), MAX_MIN, m)
        m[off] = np.maximum(m[off], MIN_MIN)
        costs[name] = m
    delay = load_delay(zones, skims)
    if delay is not None:
        costs["car_congested_min"] = costs["car_min"] + delay
    return costs


def load_delay(zones, path=CAR_SKIMS):
    """Minutes that 7-8 a.m. congestion adds to the drive between each pair of tracts: the road model's
    congested minus its free-flow time on its own network (equilibrium.py --skims). Added to R5's
    free-flow time, so the two networks' different free-flow speeds don't enter. Pairs the road model
    doesn't route (Vashon Island) get no delay. None if the skims haven't been computed."""
    if path is None or not Path(path).exists():
        return None
    z = np.load(path)
    pos = {t: k for k, t in enumerate(z["tracts"].tolist())}
    idx = np.array([pos.get(t, -1) for t in zones])
    ok = idx >= 0
    delay = np.zeros((len(zones), len(zones)))
    sub = (z["congested_min"] - z["free_flow_min"])[np.ix_(idx[ok], idx[ok])]
    delay[np.ix_(ok, ok)] = np.nan_to_num(np.maximum(sub, 0.0))
    np.fill_diagonal(delay, 0.0)
    return delay


def load_flows(year, index):
    path = FLOWS / "raw" / f"tract_flows_full_{year}.csv"
    if not path.exists():
        sys.exit(f"Missing {path}. Run python {FLOWS.relative_to(LIBRARY.parent) / 'fetch.py'} first.")
    T = np.zeros((len(index), len(index)))
    for r in read_csv(path):
        T[index[r["home_tract"]], index[r["work_tract"]]] += int(r["workers"])
    return T


def deterrence(d, beta, form):
    with np.errstate(divide="ignore", over="ignore"):
        f = np.exp(-beta * d) if form == "exponential" else np.power(d, -beta)
    np.fill_diagonal(f, 0.0)  # flows within a tract are left out
    return f


def balance(O, D, f, tol=1e-7, max_iter=2000):
    """Iterative proportional fitting (Furness): returns modelled flows T with row sums O and column sums D."""
    B = np.ones(len(D))
    for _ in range(max_iter):
        fb = f @ (B * D)
        A = np.divide(1.0, fb, out=np.zeros_like(fb), where=fb > 0)
        fa = f.T @ (A * O)
        B = np.divide(1.0, fa, out=np.zeros_like(fa), where=fa > 0)
        T = (A * O)[:, None] * f * (B * D)[None, :]
        rows = T.sum(axis=1)
        if np.max(np.abs(rows - O)) <= tol * max(O.max(), 1):
            return T
    raise RuntimeError("Balancing did not converge")


def cpc(T_obs, T_mod):
    return 1 - 0.5 * np.abs(T_obs - T_mod).sum() / T_obs.sum()


def mean_km(T, d):
    return float((T * d).sum() / T.sum())


def fit(T_obs, c, form):
    """Golden-section search on log(beta) for the beta that maximises CPC."""
    O, D = T_obs.sum(axis=1), T_obs.sum(axis=0)
    lo, hi = (math.log(b) for b in BOUNDS[form])
    g = (math.sqrt(5) - 1) / 2
    score = {}

    def s(x):
        if x not in score:
            score[x] = cpc(T_obs, balance(O, D, deterrence(c, math.exp(x), form)))
        return score[x]

    a, b = lo, hi
    x1, x2 = b - g * (b - a), a + g * (b - a)
    while b - a > 1e-3:
        if s(x1) > s(x2):
            b, x2 = x2, x1
            x1 = b - g * (b - a)
        else:
            a, x1 = x1, x2
            x2 = a + g * (b - a)
    x = (a + b) / 2
    beta = math.exp(x)
    if min(abs(x - lo), abs(x - hi)) < 1e-2:
        print(f"Warning: {form} beta {beta:.4g} is at the edge of its search range")
    return beta, balance(O, D, deterrence(c, beta, form))


def county_table(T, county):
    names = sorted(set(county))
    idx = {c: [i for i, x in enumerate(county) if x == c] for c in names}
    return {(h, w): float(T[np.ix_(idx[h], idx[w])].sum()) for h in names for w in names}


def calibrate():
    zones, lat, lon, county = load_zones()
    index = {z: i for i, z in enumerate(zones)}
    d = distances(lat, lon)
    costs = load_costs(zones, d)
    T = {y: load_flows(y, index) for y in YEARS}
    for y in YEARS:  # flows within a tract are left out of fitting and of every measure below
        np.fill_diagonal(T[y], 0.0)

    def row(y, cost, form, beta_year, beta, M):
        return {"year": y, "cost": cost, "deterrence": form, "beta_from_year": beta_year, "beta": beta,
                "cpc": f"{cpc(T[y], M):.4f}", "commuters_between_tracts": int(T[y].sum()),
                "mean_km_observed": f"{mean_km(T[y], d):.2f}", "mean_km_model": f"{mean_km(M, d):.2f}"}

    params, models, betas = [], {}, {}
    for y in YEARS:
        # Baseline without cost (beta = 0): each tract's commuters spread in proportion to jobs.
        M = balance(T[y].sum(axis=1), T[y].sum(axis=0), deterrence(d, 0.0, "exponential"))
        params.append(row(y, "none", "none (baseline)", y, "0", M))
        print(f"{y} no cost                  CPC={cpc(T[y], M):.4f}")
        for cost, c in costs.items():
            for form in FORMS:
                beta, M = fit(T[y], c, form)
                betas[(y, cost, form)] = beta
                models[(y, cost, form)] = M
                params.append(row(y, cost, form, y, f"{beta:.5f}", M))
                print(f"{y} {cost:<11} {form:<11} beta={beta:.4f} CPC={cpc(T[y], M):.4f} "
                      f"mean km obs {mean_km(T[y], d):.2f} model {mean_km(M, d):.2f}")
    # Out-of-time test: beta fitted on 2019, applied to 2024 trip ends.
    early, late = YEARS
    O, D = T[late].sum(axis=1), T[late].sum(axis=0)
    for cost, c in costs.items():
        for form in FORMS:
            M = balance(O, D, deterrence(c, betas[(early, cost, form)], form))
            params.append(row(late, cost, form, early, f"{betas[(early, cost, form)]:.5f}", M))
            print(f"{late} {cost:<11} {form:<11} with {early} beta: CPC={cpc(T[late], M):.4f}")
    write(HERE / "parameters.csv", params)

    if "car_min" in costs:  # what observed commuters' trips look like by car and by transit
        rows = []
        car, transit = costs["car_min"], costs["transit_min"]
        for y in YEARS:
            w = T[y]
            reach = transit < MAX_MIN
            ratio = np.divide(transit, car, out=np.zeros_like(car), where=car > 0)[reach & (w > 0)]
            order = np.argsort(ratio)
            cum = np.cumsum(w[reach & (w > 0)][order])
            rows.append({"year": y, "commuters_between_tracts": int(w.sum()),
                         "mean_car_min": f"{(w * car).sum() / w.sum():.1f}",
                         "share_transit_within_60_min": f"{w[transit <= 60].sum() / w.sum():.3f}",
                         "share_transit_within_180_min": f"{w[reach].sum() / w.sum():.3f}",
                         "median_transit_to_car_ratio": f"{ratio[order][np.searchsorted(cum, cum[-1] / 2)]:.2f}"})
        write(HERE / "commute_times.csv", rows)
        print(rows)

    rows = []
    for y in YEARS:
        obs = county_table(T[y], county)
        for cost in costs:
            for form in FORMS:
                mod = county_table(models[(y, cost, form)], county)
                for (h, w), n in obs.items():
                    rows.append({"year": y, "cost": cost, "deterrence": form, "home_county": h, "work_county": w,
                                 "observed": round(n), "model": round(mod[(h, w)])})
    write(HERE / "county_flows_model.csv", rows)

    rows = []
    edges = np.arange(0, d.max() + BAND_KM, BAND_KM)
    for y in YEARS:
        obs, _ = np.histogram(d, bins=edges, weights=T[y])
        mods = {(cost, form): np.histogram(d, bins=edges, weights=models[(y, cost, form)])[0]
                for cost in costs for form in FORMS}
        for k in range(len(edges) - 1):
            rows.append({"year": y, "from_km": int(edges[k]), "to_km": int(edges[k + 1]),
                         "observed_share": f"{obs[k] / obs.sum():.5f}",
                         **{f"{cost}_{form}_share": f"{m[k] / m.sum():.5f}" for (cost, form), m in mods.items()}})
    write(HERE / "trip_lengths.csv", rows)


def scenario(path, cost="car_min", form="exponential"):
    params = read_csv(HERE / "parameters.csv")
    match = [p for p in params if p["year"] == str(BASE_YEAR) and p["beta_from_year"] == str(BASE_YEAR)
             and p["cost"] == cost and p["deterrence"] == form]
    if not match:
        sys.exit(f"No calibration for cost {cost} and form {form}: run calibrate first")
    beta = float(match[0]["beta"])
    zones, lat, lon, county = load_zones()
    index = {z: i for i, z in enumerate(zones)}
    d = distances(lat, lon)
    c = load_costs(zones, d)[cost]
    T = load_flows(BASE_YEAR, index)
    np.fill_diagonal(T, 0.0)
    O, D = T.sum(axis=1), T.sum(axis=0)
    pop = {r["tract"]: int(r["population"]) for r in read_csv(POP / "tract_population.csv")}
    population = np.array([pop.get(z, 0) for z in zones], dtype=float)
    rate = np.divide(O, population, out=np.full_like(O, O.sum() / population.sum()), where=population > 0)

    O2, D2 = O.copy(), D.copy()
    for r in read_csv(path):
        if r["tract"] not in index:
            sys.exit(f"Tract {r['tract']} is not in the model area")
        i = index[r["tract"]]
        O2[i] += float(r.get("added_population") or 0) * rate[i]
        D2[i] += float(r.get("added_jobs") or 0)
    D2 *= O2.sum() / D2.sum()  # total jobs must equal total commuters

    f = deterrence(c, beta, form)
    base, new = balance(O, D, f), balance(O2, D2, f)
    rows = [{"home_county": h, "work_county": w, "base_model": round(b), "scenario_model": round(n),
             "change": round(n - b)}
            for ((h, w), b), n in zip(county_table(base, county).items(), county_table(new, county).values())]
    rows.append({"home_county": "All", "work_county": "All", "base_model": round(base.sum()),
                 "scenario_model": round(new.sum()), "change": round(new.sum() - base.sum())})
    rows.append({"home_county": "Straight-line commute km per day, one way", "work_county": "",
                 "base_model": round((base * d).sum()), "scenario_model": round((new * d).sum()),
                 "change": round((new * d).sum() - (base * d).sum())})
    write(HERE / "scenario_result.csv", rows)
    print(f"Wrote scenario_result.csv ({cost}, {form}, beta {beta:.4f}, base year {BASE_YEAR})")


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("calibrate")
    sc = sub.add_parser("scenario")
    sc.add_argument("csv")
    sc.add_argument("--cost", default="car_min", choices=["distance_km", "car_min", "car_congested_min", "transit_min"])
    sc.add_argument("--form", default="exponential", choices=FORMS)
    args = ap.parse_args()
    calibrate() if args.cmd == "calibrate" else scenario(args.csv, args.cost, args.form)
