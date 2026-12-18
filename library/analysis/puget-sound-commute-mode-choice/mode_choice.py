"""Car or transit: a binary logit mode-choice model for commutes between census tracts,
fitted to each home tract's observed transit share.

Needs Python 3.9+, numpy, scipy and matplotlib. Run from the repository folder, after the
fetch scripts of the LODES, population and travel-mode datasets, the travel-time dataset's
fetch.py and compute.py, and, for the route-characteristics versions, the transit map's
route_characteristics.py and `transit_assign.py --skims`:

    python library/analysis/puget-sound-commute-mode-choice/mode_choice.py

Model. For a commute from home tract i to work tract j, the chance of taking transit
rather than driving is P_ij = 1 / (1 + exp(-V_ij)), with V_ij linear in the features of
each version below, and P_ij = 0 where transit can't make the trip. Versions:
- time only: transit minus driving minutes (r5py times);
- time and densities: plus ln(job density at work) and ln(population density at home),
  stand-ins for parking cost and car ownership, which we have no data on;
- trip parts: instead of one transit time, the quickest transit trip on the transit map's
  network split into minutes riding, minutes waiting plus walking, and boardings; driving
  minutes; and the two densities. Trips that are walking only count as no transit;
- route characteristics: trip parts plus minutes on rail, expected minutes late (riding
  minutes times King County Metro's weekday share of trips late, Metro routes only) and
  minutes on crowded stretches (from route_characteristics.py);
- trip parts and rail: trip parts plus minutes on rail, without lateness and crowding;
- time difference and trip parts: trip parts, but with one weight on riding minus driving
  minutes, so a minute in the car and a minute on board count alike, and without rail
  minutes, whose effect could not be told apart from zero;
- time difference with congestion: the same, with the road model's 7-8 a.m. delay added to
  each drive (equilibrium.py --skims). It fits very slightly worse than free-flow times, but keeps
  scenarios responsive to congestion;
- time difference with congestion and lateness: the same, with each trip's mean lateness (expected
  minutes late on arrival on Metro legs, transit_assign.py's mean_late_min) added to riding at
  LATE_MULTIPLIER minutes a minute;
- park-and-ride: the same, with a second way to reach transit, driving to a park-and-ride lot
  (transit_assign.py's raw/pnr_skims.csv). Each commuter chooses among driving, transit reached on
  foot and transit reached by car (a multinomial logit; Ben-Akiva and Lerman 1985): the two transit
  options share every weight, the drive to the lot counts as riding minutes, and a park-and-ride
  constant, fitted, carries everything else about it (parking, needing a car). P_ij is the chance
  of either transit option;
- park-and-ride, all tracts: the park-and-ride version fitted on every tract where transit can
  make at least one trip on foot or by car;
- park-and-ride, nested: the same, with the two ways of reaching transit in a nest (nested logit;
  Ben-Akiva and Lerman 1985) whose parameter is set at its limit, 0, where the fit is best
  (nest_profile.csv): each commuter reaches transit whichever way is better;
- park-and-ride, nested, waiting and walking apart: the same, with waiting and walking given their own
  weights instead of one for both. Adding service changes waiting only, so this is the version that
  values it. It is the version used for predictions (BEST);
- park-and-ride, drive minutes weighted separately: park-and-ride, all tracts, with an extra weight
  on minutes driving to the lot, to test counting them as riding.

The park-and-ride versions after the first are fitted and scored on the tracts where transit can make
at least one trip on foot or by car; every other version on the tracts where both r5py and the
transit map's network find a transit trip on foot to at least one of their work tracts.

Fitting. Census commute-mode data are by home tract only, so each tract's predicted share is
the average of P_ij over its observed 2024 commutes to other tracts (LODES), and the
parameters maximise the grouped binomial likelihood of the observed transit share of each
tract's car and transit commuters (ACS 2020-2024, B08301): the aggregate calibration of a
disaggregate logit. Each version is also refitted on two-thirds of the tracts and scored on
the other third.

Writes next to this file: parameters.csv, fit.csv, ratios.csv (route-characteristics terms
in minutes of riding), sensitivity.csv, tract_fit.csv and figure-fit.png (best version); and
raw/od_transit_riders.csv (not committed: built from times derived from the agencies' feeds),
transit commuters for each tract pair from the last version, for transit_assign.py --demand.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).parent
RAW = HERE / "raw"
LIB = HERE.parent.parent
DATA = LIB / "datasets"
FLOWS = DATA / "puget-sound-commute-flows-lodes" / "raw" / "tract_flows_full_2024.csv"
TRACTS = DATA / "puget-sound-commute-flows-lodes" / "tracts.csv"
POP = DATA / "puget-sound-tract-population" / "tract_population.csv"
MODES = DATA / "puget-sound-tract-commute-modes" / "raw" / "commute_modes_full.csv"
TIMES = DATA / "puget-sound-tract-travel-times" / "raw" / "travel_times.csv"
SKIMS = LIB / "maps" / "puget-sound-commute-transit-routes" / "raw" / "transit_skims.csv"
PNR_SKIMS = LIB / "maps" / "puget-sound-commute-transit-routes" / "raw" / "pnr_skims.csv"  # driving to transit
# 7-8 a.m. driving times with congestion, from the road model (equilibrium.py --skims)
CAR_SKIMS = LIB / "maps" / "puget-sound-commute-road-volumes" / "raw" / "car_skims.npz"
HOUSEHOLD = DATA / "puget-sound-tract-household-income-size" / "household_income_size.csv"
CAR = ("B08301_002", "B08301_016", "B08301_017")  # car, truck or van; taxi or ride-hailing; motorcycle
TRANSIT = "B08301_010"
SEED = 2026
VERSIONS = {
    "time only": ["minutes_transit_minus_car"],
    "time and densities": ["minutes_transit_minus_car", "ln_job_density_work", "ln_population_density_home"],
    "trip parts": ["ride_min", "wait_and_walk_min", "boardings", "car_min", "ln_job_density_work",
                   "ln_population_density_home"],
    "trip parts and rail": ["ride_min", "wait_and_walk_min", "boardings", "car_min", "rail_min",
                            "ln_job_density_work", "ln_population_density_home"],
    "time difference and trip parts": ["ride_minus_car_min", "wait_and_walk_min", "boardings",
                                       "ln_job_density_work", "ln_population_density_home"],
    "time difference with congestion": ["ride_minus_congested_car_min", "wait_and_walk_min", "boardings",
                                        "ln_job_density_work", "ln_population_density_home"],
    "time difference with congestion and lateness": ["ride_minus_congested_car_plus_late_min", "wait_and_walk_min",
                                                     "boardings", "ln_job_density_work", "ln_population_density_home"],
    "route characteristics": ["ride_min", "wait_and_walk_min", "boardings", "car_min", "rail_min", "late_min",
                              "crowded_min", "ln_job_density_work", "ln_population_density_home"],
}
_LATE = VERSIONS["time difference with congestion and lateness"]
VERSIONS["park-and-ride"] = _LATE + ["park_and_ride_constant"]
VERSIONS["park-and-ride, drive minutes weighted separately"] = _LATE + ["park_and_ride_constant", "drive_access_min"]
VERSIONS["park-and-ride, all tracts"] = _LATE + ["park_and_ride_constant"]
VERSIONS["park-and-ride, nested"] = _LATE + ["park_and_ride_constant"]
# The nested version with waiting and walking given their own weights (frequency changes waiting only).
VERSIONS["park-and-ride, nested, waiting and walking apart"] = [
    "ride_minus_congested_car_plus_late_min", "wait_min", "walk_min", "boardings", "ln_job_density_work",
    "ln_population_density_home", "park_and_ride_constant"]
# Versions with transit reached by car too; their design is two utilities per pair (on foot, by car).
PNR_VERSIONS = {"park-and-ride", "park-and-ride, drive minutes weighted separately", "park-and-ride, all tracts",
                "park-and-ride, nested", "park-and-ride, nested, waiting and walking apart"}
# Fitted on every tract with any transit trip, on foot or by car, rather than the common tracts.
ALL_TRACTS = {"park-and-ride, all tracts", "park-and-ride, drive minutes weighted separately", "park-and-ride, nested",
              "park-and-ride, nested, waiting and walking apart"}
# Nest parameter of the two ways to reach transit (see access()); other versions are plain logits (1). The
# likelihood rises all the way to 0 (nest_profile.csv), so the nested version uses that limit: each
# commuter reaches transit whichever way is better.
NEST = {"park-and-ride, nested": 0.0, "park-and-ride, nested, waiting and walking apart": 0.0}
NEST_PROFILE = [1.0, 0.8, 0.6, 0.4, 0.2, 0.1, 0.05, 0.0]
# Not resampled in bootstrap.py: fitted on the common tracts, the park-and-ride constant runs to its
# lower bound (park-and-ride switched off), so its interval would mean nothing.
NO_BOOTSTRAP = {"park-and-ride"}
# Trip features that differ between transit on foot and transit by car (d["pnr_" + name] for the latter).
PNR_TRIP = {"ride_minus_congested_car_plus_late_min", "wait_and_walk_min", "boardings", "wait_min", "walk_min",
            "wait_first_min", "wait_transfer_min", "wait_midday_min", "wait_pm_min", "wait_evening_min",
            "wait_night_min", "wait_offpeak_mean_min", "wait_offpeak_weakest_min"}
USES_SKIMS = {"trip parts", "trip parts and rail", "time difference and trip parts", "route characteristics",
              "time difference with congestion", "time difference with congestion and lateness"} | PNR_VERSIONS
# Mean lateness (expected minutes late on arrival) counts as this many minutes of riding: the value British
# rail forecasting uses (PDFH), as reviewed by Wardman and Batley (2014). Transferred, not fitted: fitted
# lateness terms here come out backwards (busy routes are both late and popular).
LATE_MULTIPLIER = 3.0
DOWNTOWN = (47.6113, -122.3376)  # Westlake station: latitude, longitude
# Used for predictions: the full route-characteristics version gets lateness and crowding backwards
# (see the README), so they are left out; driving includes the road model's congestion delay.
BEST = "park-and-ride, nested, waiting and walking apart"


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load():
    tr = {r["tract"]: r for r in read(TRACTS) if r["year"] == "2024"}
    pop = {r["tract"]: r for r in read(POP)}
    modes = defaultdict(dict)
    for r in read(MODES):
        modes[r["tract"]][r["variable"]] = int(r["workers"])
    times = {(r["from_id"], r["to_id"]): (float(r["car_min"]) if r["car_min"] else None,
                                          float(r["transit_min"]) if r["transit_min"] else None) for r in read(TIMES)}
    skims, pnr = {}, {}
    if SKIMS.exists():
        for r in read(SKIMS):
            skims[(r["from_id"], r["to_id"])] = r
    if PNR_SKIMS.exists():
        for r in read(PNR_SKIMS):
            pnr[(r["from_id"], r["to_id"])] = r
    names = sorted(tr)
    idx = {t: k for k, t in enumerate(names)}
    land = np.array([max(float(pop[t]["land_area_sq_km"]), 0.05) if t in pop else 1.0 for t in names])
    people = np.array([float(pop[t]["population"]) if t in pop else 0.0 for t in names])
    jobs = np.array([float(tr[t]["jobs_held_by_any_wa_resident"].replace("<10", "5")) for t in names])
    rows = defaultdict(list)
    for r in read(FLOWS):
        h, j = r["home_tract"], r["work_tract"]
        if h == j:
            continue
        c, t = times.get((h, j), (None, None))
        if c is None and t is not None:
            c = t  # no driving route (Vashon Island): treat as no time difference
        s = skims.get((h, j))
        rows["oi"].append(idx[h]); rows["dj"].append(idx[j]); rows["w"].append(int(r["workers"]))
        rows["car_min"].append(c if c is not None else 0.0)
        rows["minutes_transit_minus_car"].append((t - c) if (t is not None and c is not None) else 0.0)
        rows["ok_r5"].append(t is not None and c is not None)
        ok_s = s is not None and float(s["boardings"]) >= 1 and c is not None
        rows["ok_skim"].append(ok_s)
        for f in ("ride_min", "boardings", "rail_min", "late_min", "crowded_min", "mean_late_min"):
            rows[f].append(float(s.get(f) or 0) if ok_s else 0.0)
        rows["wait_and_walk_min"].append(float(s["wait_min"]) + float(s["walk_min"]) if ok_s else 0.0)
        for f in ("wait_min", "walk_min", "wait_first_min", "wait_transfer_min", "wait_midday_min", "wait_pm_min",
                  "wait_evening_min", "wait_night_min", "wait_offpeak_weakest_min"):
            rows[f].append(float(s.get(f) or 0) if ok_s else 0.0)
        q = pnr.get((h, j))
        ok_p = q is not None and float(q["boardings"]) >= 1 and c is not None
        rows["ok_pnr"].append(ok_p)
        for f in ("ride_min", "boardings", "mean_late_min", "drive_min"):
            rows["pnr_" + f].append(float(q.get(f) or 0) if ok_p else 0.0)
        rows["pnr_wait_and_walk_min"].append(float(q["wait_min"]) + float(q["walk_min"]) if ok_p else 0.0)
        for f in ("wait_min", "walk_min", "wait_first_min", "wait_transfer_min", "wait_midday_min", "wait_pm_min",
                  "wait_evening_min", "wait_night_min", "wait_offpeak_weakest_min"):
            rows["pnr_" + f].append(float(q.get(f) or 0) if ok_p else 0.0)
    d = {k: np.array(v) for k, v in rows.items()}
    for pre in ("", "pnr_"):  # the waiting at the other times of day, averaged
        d[pre + "wait_offpeak_mean_min"] = (d[pre + "wait_midday_min"] + d[pre + "wait_pm_min"] + d[pre + "wait_evening_min"]
                                           + d[pre + "wait_night_min"]) / 4
    d["ride_minus_car_min"] = np.where(d["ok_skim"], d["ride_min"] - d["car_min"], 0.0)
    d["car_delay_min"] = car_delay(names, d["oi"], d["dj"])
    d["ride_minus_congested_car_min"] = np.where(d["ok_skim"], d["ride_min"] - d["car_min"] - d["car_delay_min"], 0.0)
    d["ride_minus_congested_car_plus_late_min"] = d["ride_minus_congested_car_min"] + LATE_MULTIPLIER * d["mean_late_min"]
    # Transit reached by car: the drive to the lot counts as riding.
    d["pnr_ride_minus_congested_car_plus_late_min"] = np.where(
        d["ok_pnr"], d["pnr_ride_min"] + d["pnr_drive_min"] - d["car_min"] - d["car_delay_min"]
        + LATE_MULTIPLIER * d["pnr_mean_late_min"], 0.0)
    d["ln_job_density_work"] = np.log(np.maximum(jobs / land, 1.0))[d["dj"]]
    d["ln_population_density_home"] = np.log(np.maximum(people / land, 1.0))[d["oi"]]
    # Two more things about the work tract that the density does not say: how far it is from downtown Seattle (Westlake station)
    # and how many jobs it holds (destination_controls_check.py shows they move the weights).
    lat = np.array([float(tr[t]["lat"]) for t in names])
    lon = np.array([float(tr[t]["lon"]) for t in names])
    km = 111.0 * np.hypot(lat - DOWNTOWN[0], (lon - DOWNTOWN[1]) * np.cos(np.radians(DOWNTOWN[0])))
    d["ln_dist_downtown_work"] = np.log(np.maximum(km, 0.2))[d["dj"]]
    d["ln_jobs_in_tract_work"] = np.log(np.maximum(jobs, 1.0))[d["dj"]]
    add_household_terms(d, names)
    d["names"] = names
    d["car_n"] = np.array([sum(modes[t].get(v, 0) for v in CAR) for t in names], float)
    d["transit_n"] = np.array([modes[t].get(TRANSIT, 0) for t in names], float)
    d["workers"] = np.array([modes[t].get("B08301_001", 0) for t in names], float)
    d["has_skims"] = bool(skims)
    d["has_pnr"] = bool(pnr)
    return d


def add_household_terms(d, names):
    """The home tract's household income mix and size (ACS 2020-2024, the puget-sound-tract-household-income-size dataset), centred
    to keep the optimiser well behaved: ln(median income / $100,000); the shares of households under $50,000 and at $150,000 or
    more, per 10 percentage points from the regional figures (20.0 and 37.6); average household size in people from 2.5. A tract
    with no estimate takes the median of its county's tracts. The car options get the same values under a pnr_ name."""
    with open(HOUSEHOLD, newline="", encoding="utf-8") as f:
        rows = {r["tract"]: r for r in csv.DictReader(f)}
    terms = {
        "ln_median_income": ("median_household_income", lambda x: np.log(x / 100_000)),
        "under_50k": ("pct_households_under_50k", lambda x: (x - 20.0) / 10),
        "from_150k": ("pct_households_150k_or_more", lambda x: (x - 37.6) / 10),
        "household_size": ("average_household_size", lambda x: x - 2.5),
    }
    names = [str(t) for t in names]
    county = np.array([t[:5] for t in names])
    for term, (column, transform) in terms.items():
        v = np.array([float(rows[t][column]) if t in rows and rows[t][column] else np.nan for t in names])
        for c in np.unique(county):
            v[(county == c) & np.isnan(v)] = np.nanmedian(v[county == c])
        x = transform(v)[d["oi"]]
        d[term], d["pnr_" + term] = x, x


def car_delay(names, oi, dj, path=CAR_SKIMS):
    """Minutes 7-8 a.m. congestion adds to each commute's drive: the road model's congested minus
    free-flow time on its own network, added to r5py's free-flow time (as in the gravity model's
    load_delay). Zero where the road model has no time, or if its skims haven't been computed."""
    if not Path(path).exists():
        return np.zeros(len(oi))
    z = np.load(path)
    pos = {t: k for k, t in enumerate(z["tracts"].tolist())}
    k = np.array([pos.get(t, -1) for t in names])
    delay = np.nan_to_num(np.maximum(z["congested_min"] - z["free_flow_min"], 0.0))
    a, b = k[oi], k[dj]
    return np.where((a >= 0) & (b >= 0), delay[a, b], 0.0)


def design(d, version):
    """Features of each pair's transit option (constant first) and where transit can make the trip. For
    park-and-ride versions, X is 2 x pairs x features and ok 2 x pairs: transit on foot, then by car."""
    one = np.ones(len(d["w"]))
    if version in PNR_VERSIONS:
        zero = np.zeros(len(d["w"]))
        foot = {"park_and_ride_constant": zero, "drive_access_min": zero}
        car = {"park_and_ride_constant": one, "drive_access_min": d["pnr_drive_min"]}
        Xw = np.column_stack([one] + [foot[f] if f in foot else d[f] for f in VERSIONS[version]])
        Xp = np.column_stack([one] + [car[f] if f in car else d["pnr_" + f] if f in PNR_TRIP else d[f]
                                      for f in VERSIONS[version]])
        return np.stack([Xw, Xp]), np.stack([d["ok_skim"], d["ok_pnr"]])
    X = np.column_stack([one] + [d[f] for f in VERSIONS[version]])
    ok = d["ok_skim"] if version in USES_SKIMS else d["ok_r5"]
    return X, ok


def access(theta, X, ok, lam=1.0):
    """For park-and-ride designs: transit's utility against driving, whether transit is possible, and
    the shares of transit riders reaching it on foot and by car. The two ways of reaching transit form a
    nest with parameter lam (Ben-Akiva and Lerman 1985): utility lam * ln(sum exp(V_a / lam)). lam 1 is
    a plain multinomial logit over the three options; lam 0, its limit, is the better of the two."""
    v = np.clip(X @ theta, -30, 30)
    avail = ok.any(axis=0)
    m = np.where(avail, np.where(ok, v, -np.inf).max(axis=0), 0.0)
    if lam == 0:
        best = ok & (v == m) & (np.cumsum(ok & (v == m), axis=0) == 1)  # the better one; on foot on a tie
        return m, avail, best.astype(float)
    e = ok * np.exp((v - m) / lam)
    s = np.maximum(e.sum(axis=0), 1e-300)
    return m + lam * np.log(s), avail, e / s


def utility(theta, X, ok, lam=1.0):
    """Each pair's utility of transit against driving, and whether transit is possible. With two ways to
    reach transit it is the nested log-sum over the possible ones (access), so the chance of either
    transit option is 1 / (1 + exp(-utility))."""
    if X.ndim == 2:
        return np.clip(X @ theta, -30, 30), ok
    v, avail, _ = access(theta, X, ok, lam)
    return v, avail


def option_shares(theta, X, ok, lam=1.0):
    """For park-and-ride designs: the chance of transit on foot and by car, each, per pair."""
    v, avail, w = access(theta, X, ok, lam)
    return w * np.where(avail, 1 / (1 + np.exp(-v)), 0.0)


def pair_prob(theta, X, ok, lam=1.0):
    v, avail = utility(theta, X, ok, lam)
    return np.where(avail, 1 / (1 + np.exp(-v)), 0.0)


def fit_tracts(d):
    """Tracts fitted: the common set (a transit trip on foot on both networks) and, for ALL_TRACTS
    versions, every tract with a transit trip on foot or by car. Both need car and transit commuters."""
    n = len(d["names"])
    weight = d["car_n"] + d["transit_n"]
    den = np.bincount(d["oi"], weights=d["w"], minlength=n)
    common = np.bincount(d["oi"], weights=d["w"] * d["ok_r5"], minlength=n) > 0
    if d["has_skims"]:
        common &= np.bincount(d["oi"], weights=d["w"] * d["ok_skim"], minlength=n) > 0
    any_ = np.bincount(d["oi"], weights=d["w"] * (d["ok_skim"] | d["ok_pnr"]), minlength=n) > 0
    base = (den > 0) & (weight > 0)
    return common & base, any_ & base


def tract_share(theta, X, ok, d, lam=1.0):
    p = pair_prob(theta, X, ok, lam)
    n = len(d["names"])
    num = np.bincount(d["oi"], weights=d["w"] * p, minlength=n)
    den = np.bincount(d["oi"], weights=d["w"], minlength=n)
    return np.divide(num, den, out=np.zeros(n), where=den > 0), den > 0


def negll(theta, X, ok, d, mask, lam=1.0):
    p, has = tract_share(theta, X, ok, d, lam)
    m = mask & has & (d["car_n"] + d["transit_n"] > 0)
    p = np.clip(p[m], 1e-9, 1 - 1e-9)
    return -float((d["transit_n"][m] * np.log(p) + d["car_n"][m] * np.log(1 - p)).sum())


def fit(X, ok, d, mask, lam=1.0):
    scale = np.maximum(np.abs(X).reshape(-1, X.shape[-1]).max(axis=0), 1e-9)  # scaled, for a well-behaved search
    Xs = X / scale
    t0 = np.zeros(X.shape[-1])
    t0[0] = -2.5
    res = minimize(lambda t: negll(t, Xs, ok, d, mask, lam), t0, method="BFGS", options={"maxiter": 2000, "gtol": 1e-6})
    res = minimize(lambda t: negll(t, Xs, ok, d, mask, lam), res.x, method="Nelder-Mead",
                   options={"maxiter": 20000, "xatol": 1e-8, "fatol": 1e-8})
    res = minimize(lambda t: negll(t, Xs, ok, d, mask, lam), res.x, method="BFGS")
    return res.x / scale, res.fun


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    RAW.mkdir(exist_ok=True)
    d = load()
    n = len(d["names"])
    weight = d["car_n"] + d["transit_n"]
    obs = np.divide(d["transit_n"], weight, out=np.zeros(n), where=weight > 0)
    p0 = d["transit_n"].sum() / weight.sum()
    ll0 = -float((d["transit_n"] * math.log(p0) + d["car_n"] * math.log(1 - p0)).sum())
    test = np.random.default_rng(SEED).random(n) < 1 / 3
    den = np.bincount(d["oi"], weights=d["w"], minlength=n)
    common, all_tracts = fit_tracts(d)
    for label, kept in (("on foot on both networks", common), ("on foot or by car", all_tracts)):
        left = (den > 0) & (weight > 0) & ~kept
        print(f"Left out, needing a transit trip {label}: {left.sum()} tracts ({d['transit_n'][left].sum():,.0f} "
              f"transit and {d['car_n'][left].sum():,.0f} car commuters)")

    def null_ll(mask):
        q = d["transit_n"][mask].sum() / weight[mask].sum()
        return -float((d["transit_n"][mask] * math.log(q) + d["car_n"][mask] * math.log(1 - q)).sum())
    params, fits, results = [], [], {}
    for version, feats in VERSIONS.items():
        if version in USES_SKIMS and not d["has_skims"] or version in PNR_VERSIONS and not d["has_pnr"]:
            print(f"Skipping {version}: no transit skims at {SKIMS} or {PNR_SKIMS}")
            continue
        sample = all_tracts if version in ALL_TRACTS else common
        ll0 = null_ll(sample)
        X, ok = design(d, version)
        lam = NEST.get(version, 1.0)
        th, nll = fit(X, ok, d, sample, lam)
        pred, has = tract_share(th, X, ok, d, lam)
        m = has & (weight > 0) & sample
        th_tr, _ = fit(X, ok, d, sample & ~test, lam)
        pt, _ = tract_share(th_tr, X, ok, d, lam)
        mt = test & m
        fits.append({"version": version, "parameters": len(th), "log_likelihood": round(-nll, 1),
                     "rho_squared_vs_one_share": f"{1 - nll / ll0:.3f}",
                     "tract_share_correlation": f"{np.corrcoef(obs[m], pred[m])[0, 1]:.3f}",
                     "weighted_rmse_points": f"{100 * np.sqrt(np.average((obs[m] - pred[m]) ** 2, weights=weight[m])):.2f}",
                     "held_out_correlation": f"{np.corrcoef(obs[mt], pt[mt])[0, 1]:.3f}",
                     "held_out_weighted_rmse_points":
                         f"{100 * np.sqrt(np.average((obs[mt] - pt[mt]) ** 2, weights=weight[mt])):.2f}",
                     "held_out_tracts": int(mt.sum()), "tracts": int(m.sum()),
                     "log_likelihood_on_common_tracts": round(-negll(th, X, ok, d, common, lam), 1)})
        for name, val in zip(["constant"] + feats, th):
            params.append({"version": version, "parameter": name, "value": f"{val:.5f}"})
        results[version] = (th, X, ok, pred, m, lam)
        print(fits[-1])
    write(HERE / "parameters.csv", params)
    write(HERE / "fit.csv", fits)

    if "route characteristics" in results:
        ratios = []
        for version in ("trip parts and rail", "time difference and trip parts", "time difference with congestion",
                        "time difference with congestion and lateness", "route characteristics", "park-and-ride",
                        "park-and-ride, drive minutes weighted separately", "park-and-ride, all tracts",
                        "park-and-ride, nested", "park-and-ride, nested, waiting and walking apart"):
            if version not in results:
                continue
            coef = dict(zip(["constant"] + VERSIONS[version], results[version][0]))
            for x in ratio_rows(coef):
                ratios.append({"version": version, **x})
        write(HERE / "ratios.csv", ratios)
        for x in ratios:
            print(x)

    if BEST in results:  # how the fit changes with the nest parameter, refitting the other weights at each
        X, ok = design(d, BEST)
        prof, th = [], None
        for lam in NEST_PROFILE:
            th, nll = fit(X, ok, d, all_tracts, lam)
            sh = option_shares(th, X, ok, lam)
            prof.append({"nest_parameter": lam, "log_likelihood": round(-nll, 1),
                         "on_common_tracts": round(-negll(th, X, ok, d, common, lam), 1),
                         "on_other_tracts": round(-negll(th, X, ok, d, all_tracts & ~common, lam), 1),
                         "share_of_transit_by_car": f"{(d['w'] * sh[1]).sum() / (d['w'] * sh.sum(axis=0)).sum():.3f}",
                         **{f: f"{v:.5f}" for f, v in zip(["constant"] + VERSIONS[BEST], th)}})
            print(prof[-1])
        write(HERE / "nest_profile.csv", prof)

    best = BEST if BEST in results else "time and densities"
    th, X, ok, pred, m, lam = results[best]
    feats = ["constant"] + VERSIONS[best]
    col = {f: k for k, f in enumerate(feats)}

    def share(Xv, okv=ok):
        p = pair_prob(th, Xv, okv, lam)
        return (d["w"] * p).sum() / d["w"].sum()
    sens = [{"case": "as modelled", "transit_share": f"{share(X):.4f}"}]
    if best == BEST:
        on, onp = d["ok_skim"], d["ok_pnr"]
        tf = VERSIONS[best][0]
        drive = d["car_min"] + d["car_delay_min"]
        wait_w, wait_p = read_waits(d)
        # (feature, change for transit on foot, change for transit by car)
        cases = {"riding 10% faster on every transit trip": [(tf, -0.1 * d["ride_min"] * on, -0.1 * d["pnr_ride_min"] * onp)],
                 "waits halved (frequency doubled), walking unchanged": [
                     ("wait_min" if "wait_min" in col else "wait_and_walk_min", -0.5 * wait_w, -0.5 * wait_p)],
                 "every drive 10% slower (to work and to the lot)": [(tf, -0.1 * drive * on, -0.1 * (drive - d["pnr_drive_min"]) * onp)],
                 "every Metro route's share of trips late halved": [(tf, -0.5 * LATE_MULTIPLIER * d["mean_late_min"],
                                                                     -0.5 * LATE_MULTIPLIER * d["pnr_mean_late_min"])]}
        for name, changes in cases.items():
            Xv = X.copy()
            for f, dw, dp in changes:
                Xv[0, :, col[f]] += dw
                Xv[1, :, col[f]] += dp
            sens.append({"case": name, "transit_share": f"{share(Xv):.4f}"})
        sens.append({"case": "no park-and-ride (transit on foot only)",
                     "transit_share": f"{share(X, np.stack([ok[0], np.zeros_like(ok[1])])):.4f}"})
        sh = option_shares(th, X, ok, lam)
        sens.append({"case": "as modelled: share reaching transit by car",
                     "transit_share": f"{(d['w'] * sh[1]).sum() / d['w'].sum():.4f}"})
    write(HERE / "sensitivity.csv", sens)
    for x in sens:
        print(x)
    write_rest(d, th, X, ok, pred, m, best, weight, obs, n, lam)


def ratio_rows(coef):
    r = next(coef[f] for f in ("ride_min", "ride_minus_car_min", "ride_minus_congested_car_min",
                               "ride_minus_congested_car_plus_late_min") if f in coef)
    rows = [{"measure": "a boarding, in minutes of riding", "value": f"{coef['boardings'] / r:.1f}"}]
    if "wait_and_walk_min" in coef:
        rows.insert(0, {"measure": "a minute waiting or walking, in minutes of riding",
                        "value": f"{coef['wait_and_walk_min'] / r:.2f}"})
    if "wait_min" in coef:
        rows[:0] = [{"measure": "a minute waiting, in minutes of riding", "value": f"{coef['wait_min'] / r:.2f}"},
                    {"measure": "a minute walking, in minutes of riding", "value": f"{coef['walk_min'] / r:.2f}"}]
    if "park_and_ride_constant" in coef:
        rows.append({"measure": "driving to a park-and-ride rather than walking to transit, beyond its minutes, in "
                                "minutes of riding", "value": f"{coef['park_and_ride_constant'] / r:.1f}"})
    if "drive_access_min" in coef:
        rows.append({"measure": "a minute driving to a park-and-ride, in minutes of riding",
                     "value": f"{(r + coef['drive_access_min']) / r:.2f}"})
    if "car_min" in coef:
        rows.append({"measure": "a minute of driving, in minutes of transit riding (sign flipped: driving time "
                                "raises transit use)", "value": f"{-coef['car_min'] / r:.2f}"})
    if "rail_min" in coef:
        rows.append({"measure": "a minute riding rail, in minutes of riding a bus",
                     "value": f"{(r + coef['rail_min']) / r:.2f}"})
    if "late_min" in coef:
        rows.append({"measure": "an expected minute late, in minutes of riding", "value": f"{coef['late_min'] / r:.1f}"})
    if "crowded_min" in coef:
        rows.append({"measure": "a minute on a crowded stretch, in minutes of riding an uncrowded one",
                     "value": f"{(r + coef['crowded_min']) / r:.2f}"})
    return rows


def write_rest(d, th, X, ok, pred, m, best, weight, obs, n, lam=1.0):
    write(HERE / "tract_fit.csv", [{"tract": d["names"][i], "car_and_transit_commuters_acs": int(weight[i]),
                                    "observed_transit_share": f"{obs[i]:.4f}",
                                    "predicted_transit_share": f"{pred[i]:.4f}"} for i in range(n) if m[i]])
    motor = np.divide(weight, d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    write_od(RAW / "od_transit_riders.csv", d, d["w"] * motor[d["oi"]], th, X, ok, lam)
    print(f"Transit commuters between tracts, {best}: {(d['w'] * motor[d['oi']] * pair_prob(th, X, ok, lam)).sum():,.0f}")

    fig, ax = plt.subplots(figsize=(7, 6.5), dpi=150)
    ax.scatter(100 * obs[m], 100 * pred[m], s=np.clip(weight[m] / 60, 4, 60), alpha=0.5, color="#0072B2", linewidths=0)
    ax.plot([0, 80], [0, 80], color="#555555", lw=0.8)
    ax.text(78, 74, "predicted = observed", ha="right", fontsize=8, color="#555555")
    ax.set_xlim(0, 80)
    ax.set_ylim(0, 80)
    ax.set_xlabel("Observed: transit share of car and transit commuters, % (ACS 2020-2024)")
    ax.set_ylabel(f"Predicted by the mode-choice model ({best}), %")
    ax.set_title(f"Transit share by home tract, observed and predicted ({int(m.sum())} tracts)\n"
                 "dot size: car and transit commuters in the tract", loc="left", fontsize=10)
    ax.grid(True, color="#e5e5e5")
    fig.text(0.01, 0.005, f"Model: mode_choice.py, version '{best}'; flows LODES 2024; times r5py and the transit map's "
             "network; congestion delay from the road map.", fontsize=6.5, color="#555555")
    fig.savefig(HERE / "figure-fit.png", bbox_inches="tight", facecolor="white")


def write_od(path, d, people, th, X, ok, lam=1.0):
    """Transit commuters for each tract pair, for transit_assign.py --demand: transit_riders reach transit on
    foot, pnr_riders by car."""
    if X.ndim == 3:
        sh = option_shares(th, X, ok, lam)
        walk, car = people * sh[0], people * sh[1]
    else:
        walk, car = people * pair_prob(th, X, ok, lam), np.zeros(len(people))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["home_tract", "work_tract", "transit_riders", "pnr_riders"])
        for k in np.flatnonzero(walk + car > 0.001):
            w.writerow([d["names"][d["oi"][k]], d["names"][d["dj"][k]], f"{walk[k]:.4f}", f"{car[k]:.4f}"])


def read_waits(d):
    """Waiting minutes per pair, on foot and by car, aligned with the pair arrays (for the frequency case)."""
    names = d["names"]
    out = []
    for path, okk in ((SKIMS, d["ok_skim"]), (PNR_SKIMS, d["ok_pnr"])):
        skims = {(r["from_id"], r["to_id"]): float(r["wait_min"]) for r in read(path)} if path.exists() else {}
        out.append(np.array([skims.get((names[i], names[j]), 0.0) if ok else 0.0
                             for i, j, ok in zip(d["oi"], d["dj"], okk)]))
    return out


if __name__ == "__main__":
    main()
