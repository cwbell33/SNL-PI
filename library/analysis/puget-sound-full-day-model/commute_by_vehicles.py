"""The commute mode-choice model, split by how many vehicles the worker's household has (none, one, two or more).

Run from the repository folder, after the commute model's log_time_fit.py final and the vehicles-available dataset's fetch.py:

    python library/analysis/puget-sound-full-day-model/commute_by_vehicles.py

The pair weights (riding, driving, waiting, walking, boardings, destination terms) stay at the published commute model's
(log_model_parameters.csv). What is refitted is its stage 2, now to each tract's transit share among car and transit commuters
in each vehicle group (ACS 2020-2024 table B08141: car = drove alone + carpooled), all groups at once by grouped binomial
likelihood: the constant, the home-tract terms (population density, income mix, household size), the park-and-ride constant,
and a constant for workers in households with no vehicle and for those with one (against two or more). Workers with no vehicle
cannot drive to a park-and-ride lot. Every group in a tract is given the tract's commute destinations (LODES), which is an
assumption: workers without a car may well work closer in.

Writes commute_by_vehicles_parameters.csv (coefficients, standard errors from the curvature of the likelihood, the published
values beside them) and commute_by_vehicles_fit.csv (observed against predicted transit shares by group).
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
LIB = HERE.parents[1]
MODE = LIB / "analysis" / "puget-sound-commute-mode-choice"
VEH = LIB / "datasets" / "puget-sound-tract-vehicles-available" / "raw" / "vehicles_available_full.csv"
sys.path.insert(0, str(MODE))
import log_time_fit as lt  # noqa: E402
sys.path.insert(0, str(HERE))
import core  # noqa: E402

JUR = core.kept_jurisdictions("commute")  # home-tract jurisdiction dummies (jurisdiction_fit.py; adopted 2026-12-18)

GROUPS = {"none": ["0"], "one": ["1"], "two_or_more": ["2", "3plus"]}
SUFFIX = ""  # output files of a model variant (jurisdiction_variant.py sets "_j")


def counts(names):
    v = pd.read_csv(VEH, dtype={"tract": str}).set_index("tract")
    out = {}
    for g, cols in GROUPS.items():
        car = sum(v[f"drove_alone_{c}_vehicles"].fillna(0) + v[f"carpooled_{c}_vehicles"].fillna(0) for c in cols)
        tr = sum(v[f"transit_{c}_vehicles"].fillna(0) for c in cols)
        out[g] = (np.array([car.get(t, 0.0) for t in names], float), np.array([tr.get(t, 0.0) for t in names], float))
    return out


def setup():
    d, *_ = lt.load()
    names = [str(t) for t in d["names"]]
    core.add_commute_jurisdictions(d, JUR)
    cols = lt.PAIR + lt.HOME + JUR + ["park_and_ride_constant"]
    X, ok = lt.lm.design(d, cols)
    with open(MODE / "log_model_parameters.csv", newline="", encoding="utf-8") as f:
        pub = {r["term"]: float(r["coefficient"]) for r in csv.DictReader(f)}
    theta = np.array([pub["constant"]] + [pub.get(c, 0.0) for c in cols])  # a variant's extra home terms start at 0
    return d, names, cols, X, ok, theta, pub


def shares(theta, gamma, X, ok, d):
    """Tract transit share in each group: the group's constant added; no park-and-ride without a vehicle."""
    out = {}
    for g, gm in gamma.items():
        th = theta.copy()
        th[0] += gm
        okg = ok.copy()
        if g == "none":
            okg[1] = False
        out[g] = lt.mc.tract_share(th, X, okg, d, 0.0)[0]
    return out


def main():
    d, names, cols, X, ok, theta0, pub = setup()
    obs = counts(names)
    _, usable = lt.mc.fit_tracts(d)
    col = {c: k + 1 for k, c in enumerate(cols)}
    free_names = ["constant"] + lt.HOME + JUR + ["park_and_ride_constant", "no_vehicle", "one_vehicle"]
    free_idx = [0] + [col[c] for c in lt.HOME + JUR + ["park_and_ride_constant"]]

    def unpack(t):
        th = theta0.copy()
        th[free_idx] = t[:-2]
        return th, {"none": t[-2], "one": t[-1], "two_or_more": 0.0}

    def nll(t):
        th, gm = unpack(t)
        s = shares(th, gm, X, ok, d)
        tot = 0.0
        for g, (C, T) in obs.items():
            m = usable & (C + T > 0)
            p = np.clip(s[g][m], 1e-9, 1 - 1e-9)
            tot += float((T[m] * np.log(p) + C[m] * np.log(1 - p)).sum())
        return -tot

    t0 = np.array([theta0[i] for i in free_idx] + [1.5, 0.5])
    r = minimize(nll, t0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-6, "maxiter": 6000})
    r = minimize(nll, r.x, method="BFGS")
    # standard errors from a numerical Hessian (no resampling; these understate the uncertainty in the fixed pair weights)
    n, eps = len(r.x), 1e-3
    H = np.zeros((n, n))
    f0 = r.fun
    for i in range(n):
        for j in range(i, n):
            e_i, e_j = np.eye(n)[i] * eps, np.eye(n)[j] * eps
            H[i, j] = H[j, i] = (nll(r.x + e_i + e_j) - nll(r.x + e_i - e_j) - nll(r.x - e_i + e_j) + nll(r.x - e_i - e_j)) / (4 * eps * eps)
    se = np.sqrt(np.clip(np.diag(np.linalg.pinv(H)), 0, None))
    rows = [{"term": nm, "coefficient": round(float(x), 5), "se": round(float(e), 5),
             "published_model": round(pub[nm], 5) if nm in pub else ""} for nm, x, e in zip(free_names, r.x, se)]
    rows.append({"term": "log_likelihood", "coefficient": round(-f0, 1), "se": "", "published_model": ""})
    with open(HERE / f"commute_by_vehicles_parameters{SUFFIX}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    for x in rows:
        print(x)
    th, gm = unpack(r.x)
    s = shares(th, gm, X, ok, d)
    fit = []
    allT = allC = allP = 0.0
    for g, (C, T) in obs.items():
        m = usable & (C + T > 0)
        w_ = C[m] + T[m]
        o, p = T[m] / w_, s[g][m]
        fit.append({"group": g, "tracts": int(m.sum()), "car_and_transit_commuters": int(w_.sum()),
                    "observed_transit_share_pct": round(100 * float(T[m].sum() / w_.sum()), 2),
                    "predicted_transit_share_pct": round(100 * float((p * w_).sum() / w_.sum()), 2),
                    "correlation_by_tract": round(float(np.corrcoef(o, p)[0, 1]), 3)})
        allT += T[m].sum(); allC += C[m].sum(); allP += (p * w_).sum()
    tot_T = sum(obs[g][1] for g in obs); tot_C = sum(obs[g][0] for g in obs)
    pred = sum(s[g] * (obs[g][0] + obs[g][1]) for g in obs)
    m = usable & (tot_T + tot_C > 0)
    fit.append({"group": "all groups combined", "tracts": int(m.sum()), "car_and_transit_commuters": int((tot_T + tot_C)[m].sum()),
                "observed_transit_share_pct": round(100 * float(tot_T[m].sum() / (tot_T + tot_C)[m].sum()), 2),
                "predicted_transit_share_pct": round(100 * float(pred[m].sum() / (tot_T + tot_C)[m].sum()), 2),
                "correlation_by_tract": round(float(np.corrcoef(tot_T[m] / (tot_T + tot_C)[m], pred[m] / (tot_T + tot_C)[m])[0, 1]), 3)})
    with open(HERE / f"commute_by_vehicles_fit{SUFFIX}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fit[0]), lineterminator="\n"); w.writeheader(); w.writerows(fit)
    for x in fit:
        print(x)


if __name__ == "__main__":
    main()
