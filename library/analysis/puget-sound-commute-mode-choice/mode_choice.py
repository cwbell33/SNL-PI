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
  LATE_MULTIPLIER minutes a minute. This is the version used for predictions (BEST).

All versions are fitted and scored on the same tracts: those where both r5py and the transit
map's network find a transit trip to at least one of their work tracts.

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
# 7-8 a.m. driving times with congestion, from the road model (equilibrium.py --skims)
CAR_SKIMS = LIB / "maps" / "puget-sound-commute-road-volumes" / "raw" / "car_skims.npz"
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
USES_SKIMS = {"trip parts", "trip parts and rail", "time difference and trip parts", "route characteristics",
              "time difference with congestion", "time difference with congestion and lateness"}
# Mean lateness (expected minutes late on arrival) counts as this many minutes of riding: the value British
# rail forecasting uses (PDFH), as reviewed by Wardman and Batley (2014). Transferred, not fitted: fitted
# lateness terms here come out backwards (busy routes are both late and popular).
LATE_MULTIPLIER = 3.0
# Used for predictions: the full route-characteristics version gets lateness and crowding backwards
# (see the README), so they are left out; driving includes the road model's congestion delay.
BEST = "time difference with congestion and lateness"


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
    skims = {}
    if SKIMS.exists():
        for r in read(SKIMS):
            skims[(r["from_id"], r["to_id"])] = r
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
    d = {k: np.array(v) for k, v in rows.items()}
    d["ride_minus_car_min"] = np.where(d["ok_skim"], d["ride_min"] - d["car_min"], 0.0)
    d["car_delay_min"] = car_delay(names, d["oi"], d["dj"])
    d["ride_minus_congested_car_min"] = np.where(d["ok_skim"], d["ride_min"] - d["car_min"] - d["car_delay_min"], 0.0)
    d["ride_minus_congested_car_plus_late_min"] = d["ride_minus_congested_car_min"] + LATE_MULTIPLIER * d["mean_late_min"]
    d["ln_job_density_work"] = np.log(np.maximum(jobs / land, 1.0))[d["dj"]]
    d["ln_population_density_home"] = np.log(np.maximum(people / land, 1.0))[d["oi"]]
    d["names"] = names
    d["car_n"] = np.array([sum(modes[t].get(v, 0) for v in CAR) for t in names], float)
    d["transit_n"] = np.array([modes[t].get(TRANSIT, 0) for t in names], float)
    d["workers"] = np.array([modes[t].get("B08301_001", 0) for t in names], float)
    d["has_skims"] = bool(skims)
    return d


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
    X = np.column_stack([np.ones(len(d["w"]))] + [d[f] for f in VERSIONS[version]])
    ok = d["ok_skim"] if version in USES_SKIMS else d["ok_r5"]
    return X, ok


def pair_prob(theta, X, ok):
    v = X @ theta
    return np.where(ok, 1 / (1 + np.exp(-np.clip(v, -30, 30))), 0.0)


def tract_share(theta, X, ok, d):
    p = pair_prob(theta, X, ok)
    n = len(d["names"])
    num = np.bincount(d["oi"], weights=d["w"] * p, minlength=n)
    den = np.bincount(d["oi"], weights=d["w"], minlength=n)
    return np.divide(num, den, out=np.zeros(n), where=den > 0), den > 0


def negll(theta, X, ok, d, mask):
    p, has = tract_share(theta, X, ok, d)
    m = mask & has & (d["car_n"] + d["transit_n"] > 0)
    p = np.clip(p[m], 1e-9, 1 - 1e-9)
    return -float((d["transit_n"][m] * np.log(p) + d["car_n"][m] * np.log(1 - p)).sum())


def fit(X, ok, d, mask):
    scale = np.maximum(np.abs(X).max(axis=0), 1e-9)  # fit on scaled features for a well-behaved search
    Xs = X / scale
    t0 = np.zeros(X.shape[1])
    t0[0] = -2.5
    res = minimize(lambda t: negll(t, Xs, ok, d, mask), t0, method="BFGS", options={"maxiter": 2000, "gtol": 1e-6})
    res = minimize(lambda t: negll(t, Xs, ok, d, mask), res.x, method="Nelder-Mead",
                   options={"maxiter": 20000, "xatol": 1e-8, "fatol": 1e-8})
    res = minimize(lambda t: negll(t, Xs, ok, d, mask), res.x, method="BFGS")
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
    common = np.bincount(d["oi"], weights=d["w"] * d["ok_r5"], minlength=n) > 0
    if d["has_skims"]:
        common &= np.bincount(d["oi"], weights=d["w"] * d["ok_skim"], minlength=n) > 0
    left = (den > 0) & (weight > 0) & ~common
    print(f"Left out: {left.sum()} tracts with no transit trip on one of the networks "
          f"({d['transit_n'][left].sum():,.0f} transit and {d['car_n'][left].sum():,.0f} car commuters)")
    p0 = d["transit_n"][common].sum() / weight[common].sum()
    ll0 = -float((d["transit_n"][common] * math.log(p0) + d["car_n"][common] * math.log(1 - p0)).sum())
    params, fits, results = [], [], {}
    for version, feats in VERSIONS.items():
        if version in USES_SKIMS and not d["has_skims"]:
            print(f"Skipping {version}: no transit skims at {SKIMS}")
            continue
        X, ok = design(d, version)
        th, nll = fit(X, ok, d, common)
        pred, has = tract_share(th, X, ok, d)
        m = has & (weight > 0) & common
        th_tr, _ = fit(X, ok, d, common & ~test)
        pt, _ = tract_share(th_tr, X, ok, d)
        mt = test & m
        fits.append({"version": version, "parameters": len(th), "log_likelihood": round(-nll, 1),
                     "rho_squared_vs_one_share": f"{1 - nll / ll0:.3f}",
                     "tract_share_correlation": f"{np.corrcoef(obs[m], pred[m])[0, 1]:.3f}",
                     "weighted_rmse_points": f"{100 * np.sqrt(np.average((obs[m] - pred[m]) ** 2, weights=weight[m])):.2f}",
                     "held_out_correlation": f"{np.corrcoef(obs[mt], pt[mt])[0, 1]:.3f}",
                     "held_out_weighted_rmse_points":
                         f"{100 * np.sqrt(np.average((obs[mt] - pt[mt]) ** 2, weights=weight[mt])):.2f}",
                     "held_out_tracts": int(mt.sum())})
        for name, val in zip(["constant"] + feats, th):
            params.append({"version": version, "parameter": name, "value": f"{val:.5f}"})
        results[version] = (th, X, ok, pred, m)
        print(fits[-1])
    write(HERE / "parameters.csv", params)
    write(HERE / "fit.csv", fits)

    if "route characteristics" in results:
        ratios = []
        for version in ("trip parts and rail", "time difference and trip parts", "time difference with congestion",
                        "time difference with congestion and lateness", "route characteristics"):
            coef = dict(zip(["constant"] + VERSIONS[version], results[version][0]))
            for x in ratio_rows(coef):
                ratios.append({"version": version, **x})
        write(HERE / "ratios.csv", ratios)
        for x in ratios:
            print(x)

    best = BEST if BEST in results else "time and densities"
    th, X, ok, pred, m = results[best]
    feats = ["constant"] + VERSIONS[best]
    col = {f: k for k, f in enumerate(feats)}

    def share(Xv):
        p = pair_prob(th, Xv, ok)
        return (d["w"] * p).sum() / d["w"].sum()
    sens = [{"case": "as modelled", "transit_share": f"{share(X):.4f}"}]
    if best == BEST:
        on = d["ok_skim"]
        tf = VERSIONS[best][0]
        cases = {"riding 10% faster on every transit trip": [(tf, -0.1 * d["ride_min"] * on)],
                 "waits halved (frequency doubled), walking unchanged": [("wait_and_walk_min", -0.5 * read_waits(d))],
                 "every drive 10% slower": [(tf, -0.1 * (d["car_min"] + d["car_delay_min"]) * on)],
                 "every Metro route's share of trips late halved": [(tf, -0.5 * LATE_MULTIPLIER * d["mean_late_min"])]}
        for name, changes in cases.items():
            Xv = X.copy()
            for f, delta in changes:
                Xv[:, col[f]] += delta
            sens.append({"case": name, "transit_share": f"{share(Xv):.4f}"})
    write(HERE / "sensitivity.csv", sens)
    for x in sens:
        print(x)
    write_rest(d, th, X, ok, pred, m, best, weight, obs, n)


def ratio_rows(coef):
    r = next(coef[f] for f in ("ride_min", "ride_minus_car_min", "ride_minus_congested_car_min",
                               "ride_minus_congested_car_plus_late_min") if f in coef)
    rows = [
        {"measure": "a minute waiting or walking, in minutes of riding", "value": f"{coef['wait_and_walk_min'] / r:.2f}"},
        {"measure": "a boarding, in minutes of riding", "value": f"{coef['boardings'] / r:.1f}"}]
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


def write_rest(d, th, X, ok, pred, m, best, weight, obs, n):
    write(HERE / "tract_fit.csv", [{"tract": d["names"][i], "car_and_transit_commuters_acs": int(weight[i]),
                                    "observed_transit_share": f"{obs[i]:.4f}",
                                    "predicted_transit_share": f"{pred[i]:.4f}"} for i in range(n) if m[i]])
    motor = np.divide(weight, d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    riders = d["w"] * motor[d["oi"]] * pair_prob(th, X, ok)
    with open(RAW / "od_transit_riders.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["home_tract", "work_tract", "transit_riders"])
        for k in np.flatnonzero(riders > 0.001):
            w.writerow([d["names"][d["oi"][k]], d["names"][d["dj"][k]], f"{riders[k]:.4f}"])
    print(f"Transit commuters between tracts, {best}: {riders.sum():,.0f}")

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


def read_waits(d):
    """Waiting minutes per pair, aligned with the pair arrays (for the frequency case)."""
    skims = {(r["from_id"], r["to_id"]): float(r["wait_min"]) for r in read(SKIMS)}
    names = d["names"]
    return np.array([skims.get((names[i], names[j]), 0.0) if ok else 0.0
                     for i, j, ok in zip(d["oi"], d["dj"], d["ok_skim"])])


if __name__ == "__main__":
    main()
