"""Car or transit: a binary logit mode-choice model for commutes between census tracts,
fitted to each home tract's observed transit share.

Needs Python 3.9+, numpy and scipy. Run from the repository folder, after the fetch
scripts of the LODES, population and travel-mode datasets and the travel-time dataset's
fetch.py and compute.py (for the car and transit times in its raw/ folder):

    python library/analysis/puget-sound-commute-mode-choice/mode_choice.py

Model. For a commute from home tract i to work tract j, the chance of taking transit
rather than driving is
    P_ij = 1 / (1 + exp(-V_ij)),
    V_ij = asc + b_time * (transit_min_ij - car_min_ij)
               + b_jobs * ln(job density of j) + b_people * ln(population density of i),
and 0 where transit can't make the trip within 3 hours. Job density stands in for
parking cost and difficulty at work, and population density for car ownership at home;
we have no data on either. Times are weekday-morning free-flow driving and median
transit times from r5py.

Fitting. Census commute-mode data are by home tract only, so each tract's predicted
share is the average of P_ij over its observed 2024 commutes to other tracts (LODES),
p_i = sum_j T_ij P_ij / sum_j T_ij, and the parameters maximise the grouped binomial
likelihood of the observed transit share of each tract's car and transit commuters
(ACS 2020-2024, B08301). This is the aggregate calibration of a disaggregate logit.

Checks: a constant-only and a time-only model for comparison; a refit on two-thirds of
the tracts, scored on the other third; and the change in regional transit share if every
transit trip were 10% faster.

Writes next to this file: parameters.csv, fit.csv, sensitivity.csv, tract_fit.csv
(observed and predicted share by tract) and figure-fit.png; and raw/od_transit_riders.csv (not committed: built
from transit times derived from the agencies' feeds), transit commuters for each tract
pair, for transit_assign.py --demand.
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
DATA = HERE.parent.parent / "datasets"
FLOWS = DATA / "puget-sound-commute-flows-lodes" / "raw" / "tract_flows_full_2024.csv"
TRACTS = DATA / "puget-sound-commute-flows-lodes" / "tracts.csv"
POP = DATA / "puget-sound-tract-population" / "tract_population.csv"
MODES = DATA / "puget-sound-tract-commute-modes" / "raw" / "commute_modes_full.csv"
TIMES = DATA / "puget-sound-tract-travel-times" / "raw" / "travel_times.csv"
CAR = ("B08301_002", "B08301_016", "B08301_017")  # car, truck or van; taxi or ride-hailing; motorcycle
TRANSIT = "B08301_010"
SEED = 2026


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load():
    tr = {r["tract"]: r for r in read(TRACTS) if r["year"] == "2024"}
    pop = {r["tract"]: r for r in read(POP)}
    modes = defaultdict(dict)
    for r in read(MODES):
        modes[r["tract"]][r["variable"]] = int(r["workers"])
    times = {}
    for r in read(TIMES):
        times[(r["from_id"], r["to_id"])] = (float(r["car_min"]) if r["car_min"] else None,
                                             float(r["transit_min"]) if r["transit_min"] else None)
    names = sorted(tr)
    idx = {t: k for k, t in enumerate(names)}
    land = np.array([max(float(pop[t]["land_area_sq_km"]), 0.05) if t in pop else 1.0 for t in names])
    people = np.array([float(pop[t]["population"]) if t in pop else 0.0 for t in names])
    jobs = np.array([float(tr[t]["jobs_held_by_any_wa_resident"].replace("<10", "5")) for t in names])
    ln_jobs = np.log(np.maximum(jobs / land, 1.0))
    ln_people = np.log(np.maximum(people / land, 1.0))
    car_n = np.array([sum(modes[t].get(v, 0) for v in CAR) for t in names], float)
    transit_n = np.array([modes[t].get(TRANSIT, 0) for t in names], float)
    workers = np.array([modes[t].get("B08301_001", 0) for t in names], float)
    oi, dj, w, tt, cc, ok = [], [], [], [], [], []
    for r in read(FLOWS):
        h, j = r["home_tract"], r["work_tract"]
        if h == j:
            continue
        c, t = times.get((h, j), (None, None))
        if c is None and t is not None:
            c = t  # no driving route (Vashon Island): treat as no time difference
        oi.append(idx[h]); dj.append(idx[j]); w.append(int(r["workers"]))
        tt.append(t if t is not None else 0.0)
        cc.append(c if c is not None else 0.0)
        ok.append(t is not None and c is not None)
    tt, cc = np.array(tt), np.array(cc)
    return dict(names=names, oi=np.array(oi), dj=np.array(dj), w=np.array(w, float), dt=tt - cc, tt=tt, cc=cc,
                ok=np.array(ok), ln_jobs=ln_jobs, ln_people=ln_people, car_n=car_n, transit_n=transit_n,
                workers=workers)


def pair_prob(theta, d, use):
    asc, b_time, b_jobs, b_people = theta
    v = asc + b_time * d["dt"] + use[0] * b_jobs * d["ln_jobs"][d["dj"]] + use[1] * b_people * d["ln_people"][d["oi"]]
    p = 1 / (1 + np.exp(-np.clip(v, -30, 30)))
    return np.where(d["ok"], p, 0.0)


def tract_share(theta, d, use):
    p = pair_prob(theta, d, use)
    num = np.bincount(d["oi"], weights=d["w"] * p, minlength=len(d["names"]))
    den = np.bincount(d["oi"], weights=d["w"], minlength=len(d["names"]))
    return np.divide(num, den, out=np.zeros_like(num), where=den > 0), den > 0


def negll(theta, d, use, mask):
    p, has = tract_share(theta, d, use)
    m = mask & has & (d["car_n"] + d["transit_n"] > 0)
    p = np.clip(p[m], 1e-9, 1 - 1e-9)
    return -float((d["transit_n"][m] * np.log(p) + d["car_n"][m] * np.log(1 - p)).sum())


def fit(d, use, mask, start=(-1.0, -0.03, 0.3, 0.1)):
    free = [0, 1] + [2 + k for k in range(2) if use[k]]
    x0 = np.array(start, float)

    def f(x):
        th = x0.copy()
        th[free] = x
        return negll(th, d, use, mask)
    res = minimize(f, x0[free], method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-6, "fatol": 1e-6})
    res = minimize(f, res.x, method="BFGS")
    th = x0.copy()
    th[free] = res.x
    if not use[0]:
        th[2] = 0.0
    if not use[1]:
        th[3] = 0.0
    return th, res.fun


def main():
    RAW.mkdir(exist_ok=True)
    d = load()
    n = len(d["names"])
    allm = np.ones(n, bool)
    obs = np.divide(d["transit_n"], d["car_n"] + d["transit_n"], out=np.zeros(n), where=d["car_n"] + d["transit_n"] > 0)
    weight = d["car_n"] + d["transit_n"]
    # Constant-only benchmark: every tract at the regional share.
    p0 = d["transit_n"].sum() / weight.sum()
    ll0 = -float((d["transit_n"] * math.log(p0) + d["car_n"] * math.log(1 - p0)).sum())
    variants = {"time only": (0, 0), "time and densities": (1, 1)}
    params, fits = [], []
    best = None
    for name, use in variants.items():
        th, nll = fit(d, use, allm)
        pred, has = tract_share(th, d, use)
        m = has & (weight > 0)
        r = np.corrcoef(obs[m], pred[m])[0, 1]
        rw = np.sqrt(np.average((obs[m] - pred[m]) ** 2, weights=weight[m]))
        fits.append({"model": name, "log_likelihood": round(-nll, 1), "log_likelihood_constant_only": round(-ll0, 1),
                     "rho_squared": f"{1 - nll / ll0:.3f}", "tract_share_correlation": f"{r:.3f}",
                     "weighted_rmse_share_points": f"{100 * rw:.2f}"})
        for k, label in enumerate(["constant", "minutes_transit_minus_car", "ln_job_density_work_tract",
                                   "ln_population_density_home_tract"]):
            params.append({"model": name, "parameter": label, "value": f"{th[k]:.5f}"})
        best = (name, use, th, pred, m)
    name, use, th, pred, m = best
    # Held-out check: fit on two-thirds of tracts, score the other third.
    rng = np.random.default_rng(SEED)
    test = rng.random(n) < 1 / 3
    th_tr, _ = fit(d, use, ~test)
    pt, has = tract_share(th_tr, d, use)
    mt = test & has & (weight > 0)
    fits.append({"model": f"{name}, fitted on two-thirds, scored on held-out third ({int(mt.sum())} tracts)",
                 "log_likelihood": round(-negll(th_tr, d, use, test), 1), "log_likelihood_constant_only": "",
                 "rho_squared": "", "tract_share_correlation": f"{np.corrcoef(obs[mt], pt[mt])[0, 1]:.3f}",
                 "weighted_rmse_share_points": f"{100 * np.sqrt(np.average((obs[mt] - pt[mt]) ** 2, weights=weight[mt])):.2f}"})
    # Sensitivity: the regional transit share if every transit trip were 10% faster, or driving 10% slower.
    pp = pair_prob(th, d, use)
    share = lambda dd: (dd["w"] * pair_prob(th, dd, use)).sum() / dd["w"].sum()
    sens = [{"case": "as modelled", "transit_share_of_car_and_transit_commutes": f"{share(d):.4f}"},
            {"case": "every transit trip 10% faster", "transit_share_of_car_and_transit_commutes":
             f"{share({**d, 'dt': 0.9 * d['tt'] - d['cc']}):.4f}"},
            {"case": "every drive 10% slower", "transit_share_of_car_and_transit_commutes":
             f"{share({**d, 'dt': d['tt'] - 1.1 * d['cc']}):.4f}"}]
    write(HERE / "sensitivity.csv", sens)
    write(HERE / "parameters.csv", params)
    write(HERE / "fit.csv", fits)
    write(HERE / "tract_fit.csv", [{"tract": d["names"][i], "car_and_transit_commuters_acs": int(weight[i]),
                                    "observed_transit_share": f"{obs[i]:.4f}", "predicted_transit_share": f"{pred[i]:.4f}"}
                                   for i in range(n) if m[i]])
    # Transit commuters per tract pair for the transit assignment: flows x the home tract's share of workers
    # who commute by car or transit x the model's transit probability.
    motor = np.divide(weight, d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    riders = d["w"] * motor[d["oi"]] * pp
    with open(RAW / "od_transit_riders.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["home_tract", "work_tract", "transit_riders"])
        for k in np.flatnonzero(riders > 0.001):
            w.writerow([d["names"][d["oi"][k]], d["names"][d["dj"][k]], f"{riders[k]:.4f}"])
    print(f"Transit commuters between tracts, model: {riders.sum():,.0f}")
    for r in fits:
        print(r)
    for r in params + sens:
        print(r)

    fig, ax = plt.subplots(figsize=(7, 6.5), dpi=150)
    ax.scatter(100 * obs[m], 100 * pred[m], s=np.clip(weight[m] / 60, 4, 60), alpha=0.5, color="#0072B2", linewidths=0)
    ax.plot([0, 80], [0, 80], color="#555555", lw=0.8)
    ax.text(78, 74, "predicted = observed", ha="right", fontsize=8, color="#555555")
    ax.set_xlim(0, 80)
    ax.set_ylim(0, 80)
    ax.set_xlabel("Observed: transit share of car and transit commuters, % (ACS 2020-2024)")
    ax.set_ylabel("Predicted by the mode-choice model, %")
    ax.set_title(f"Transit share by home tract, observed and predicted ({int(m.sum())} tracts)\n"
                 "dot size: car and transit commuters in the tract", loc="left", fontsize=10)
    ax.grid(True, color="#e5e5e5")
    fig.text(0.01, 0.005, "Model: mode_choice.py (binary logit on transit-minus-car minutes, work-tract job density, "
             "home-tract population density); flows LODES 2024; times r5py.", fontsize=6.5, color="#555555")
    fig.savefig(HERE / "figure-fit.png", bbox_inches="tight", facecolor="white")


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
