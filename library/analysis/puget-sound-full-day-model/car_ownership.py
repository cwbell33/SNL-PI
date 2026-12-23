"""How many vehicles a household owns (none, one, two or more), and how that depends on transit, car and walking access.

Run from the repository folder, after accessibility.py and the PSRC survey's fetch.py:

    python library/analysis/puget-sound-full-day-model/car_ownership.py

A multinomial logit on PSRC household travel survey households (2017 to 2025) living in the model's tracts. Each of "no
vehicle" and "one vehicle" has its own constant and coefficients, against "two or more": household income group (1 under
$25,000 ... 5 $100,000 or more; a flag where not answered), people, adults, workers, the home tract's population density, its
transit, car and walking access (accessibility.py; a flag for tracts with no transit trip), and survey wave. This is the
car-ownership step of PSRC's SoundCast and of Train (1980): car ownership is an outcome of access, not an input.

Checks: (1) fitted on 2017 to 2021 and scored on 2023 and 2025; (2) the same access terms in an aggregate logit of the ACS share
of households with no vehicle by tract (2020-2024), with the tract's income mix and household size as controls, to see whether
the survey's access effects agree with the census's. Neither separates the effect of access from people who do not want a car
choosing to live where access is good (self-selection), so the access effects are an upper bound for what a change in service
would do. Writes car_ownership_parameters.csv, car_ownership_fit.csv and car_ownership_acs_check.csv.
"""
import csv
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
LIB = HERE.parents[1]
SURVEY = LIB / "datasets" / "psrc-household-travel-survey" / "raw"
POP = LIB / "datasets" / "puget-sound-tract-population" / "tract_population.csv"
VEH = LIB / "datasets" / "puget-sound-tract-vehicles-available" / "raw" / "vehicles_available_full.csv"
INC = LIB / "datasets" / "puget-sound-tract-household-income-size" / "household_income_size.csv"
INCOME = {"Under $25,000": 1, "$25,000-$49,999": 2, "$50,000-$74,999": 3, "$75,000-$99,999": 4, "$100,000-$199,999": 5,
          "$100,000 or more": 5, "$200,000 or more": 5}
ALTS = ["no_vehicle", "one_vehicle"]  # against two or more
X = ["const", "income_group", "income_missing", "people", "adults", "workers", "ln_pop_density", "access_transit", "no_transit",
     "access_car", "access_walk", "w2017", "w2021", "w2023", "w2025"]
ACCESS = ["access_transit", "no_transit", "access_car", "access_walk"]


def first_number(s):
    s = str(s)
    return int(s.split()[0]) if s.split() and s.split()[0].isdigit() else 0


def tract_features():
    a = pd.read_csv(HERE / "accessibility.csv", dtype={"tract": str})
    p = pd.read_csv(POP, dtype={"tract": str})
    p["ln_pop_density"] = np.log(np.maximum(p.population / p.land_area_sq_km, 1.0))
    a = a.merge(p[["tract", "ln_pop_density"]], on="tract", how="left")
    a["no_transit"] = (a.access_transit == 0).astype(float)
    return a


def households():
    h = pd.read_csv(SURVEY / "households.csv", dtype={"home_tract_2020": str})
    h["vehicles"] = h.vehicle_count.map(first_number)
    h["choice"] = np.where(h.vehicles == 0, 0, np.where(h.vehicles == 1, 1, 2))
    h["income_group"] = h.hhincome_broad.map(INCOME)
    h["income_missing"] = h.income_group.isna().astype(float)
    h["income_group"] = h.income_group.fillna(3)
    h["people"] = h.hhsize.map(first_number).clip(1, 6)
    h["adults"] = h.numadults.map(first_number).clip(1, 4)
    h["workers"] = h.numworkers.map(first_number).clip(0, 3)
    for y in (2017, 2021, 2023, 2025):
        h[f"w{y}"] = (h.survey_year == y).astype(float)
    h["const"] = 1.0
    h = h.merge(tract_features(), left_on="home_tract_2020", right_on="tract", how="inner")
    return h


def nll(beta, Xm, y, K):
    b = beta.reshape(len(ALTS), K)
    v = np.column_stack([Xm @ b[0], Xm @ b[1], np.zeros(len(y))])
    m = v.max(axis=1, keepdims=True)
    lse = m[:, 0] + np.log(np.exp(v - m).sum(axis=1))
    ll = v[np.arange(len(y)), y] - lse
    p = np.exp(v - lse[:, None])
    g = np.concatenate([Xm.T @ ((y == k).astype(float) - p[:, k]) for k in range(len(ALTS))])
    return -ll.sum(), -g


def fit(h, cols):
    Xm, y = h[cols].to_numpy(float), h.choice.to_numpy()
    K = len(cols)
    r = minimize(nll, np.zeros(len(ALTS) * K), args=(Xm, y, K), jac=True, method="BFGS", options={"maxiter": 2000, "gtol": 1e-6})
    # Hessian by differencing the analytic gradient
    eps, n = 1e-5, len(r.x)
    H = np.zeros((n, n))
    for i in range(n):
        e = np.zeros(n); e[i] = eps
        H[:, i] = (nll(r.x + e, Xm, y, K)[1] - nll(r.x - e, Xm, y, K)[1]) / (2 * eps)
    se = np.sqrt(np.diag(np.linalg.inv((H + H.T) / 2)))
    return r.x.reshape(len(ALTS), K), se.reshape(len(ALTS), K), -r.fun


def predict(b, Xm):
    v = np.column_stack([Xm @ b[0], Xm @ b[1], np.zeros(len(Xm))])
    e = np.exp(v - v.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def pvalue(z):
    return 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))


def acs_check():
    """Aggregate logit of the tract share of households with no vehicle: grouped binomial on ACS counts."""
    v = pd.read_csv(VEH, dtype={"tract": str})
    inc = pd.read_csv(INC, dtype={"tract": str})
    t = tract_features().merge(v[["tract", "households", "households_0_vehicles"]], on="tract").merge(
        inc[["tract", "pct_households_under_50k", "pct_households_150k_or_more", "average_household_size"]], on="tract")
    t = t.dropna()
    t = t[t.households > 0]
    t["const"] = 1.0
    cols = ["const", "pct_households_under_50k", "pct_households_150k_or_more", "average_household_size", "ln_pop_density"] + ACCESS
    Xm = t[cols].to_numpy(float)
    n, k = t.households.to_numpy(float), t.households_0_vehicles.to_numpy(float)

    def f(b):
        z = Xm @ b
        p = 1 / (1 + np.exp(-z))
        ll = (k * np.log(np.clip(p, 1e-12, 1)) + (n - k) * np.log(np.clip(1 - p, 1e-12, 1))).sum()
        return -ll, -(Xm.T @ (k - n * p))
    r = minimize(f, np.zeros(len(cols)), jac=True, method="BFGS", options={"maxiter": 5000})
    p = 1 / (1 + np.exp(-(Xm @ r.x)))
    # overdispersion-robust SEs (tract-level sandwich)
    W = n * p * (1 - p)
    A = Xm.T @ (Xm * W[:, None])
    s = Xm * (k - n * p)[:, None]
    V = np.linalg.inv(A) @ (s.T @ s) @ np.linalg.inv(A)
    obs = k / n
    return [{"term": c, "coefficient": round(float(b), 4), "robust_se": round(float(e), 4)} for c, b, e in zip(cols, r.x, np.sqrt(np.diag(V)))], \
        float(np.corrcoef(obs, p)[0, 1]), len(t)


def main():
    h = households()
    print(f"{len(h):,} survey households in the model's tracts; choices: " + str(h.choice.value_counts().sort_index().to_dict()))
    b, se, ll = fit(h, X)
    rows = []
    for a, alt in enumerate(ALTS):
        for c, x, e in zip(X, b[a], se[a]):
            rows.append({"alternative": alt, "term": c, "coefficient": round(float(x), 5), "se": round(float(e), 5),
                         "z": round(float(x / e), 2), "p_value": f"{pvalue(x / e):.4f}"})
    with open(HERE / "car_ownership_parameters.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    for r in rows:
        if r["term"] in ACCESS + ["income_group", "ln_pop_density", "adults", "workers"]:
            print(r)
    # held-out waves
    tr, te = h[h.survey_year <= 2021], h[h.survey_year >= 2023]
    cols = [c for c in X if c not in ("w2023", "w2025")]
    b2, _, _ = fit(tr, cols)
    P = predict(b2, te[cols].to_numpy(float))
    y = te.choice.to_numpy()
    ll_te = float(np.log(P[np.arange(len(y)), y]).sum() / len(y))
    base = np.bincount(tr.choice, minlength=3) / len(tr)
    ll_naive = float(np.log(base[y]).sum() / len(y))
    null = np.log(np.bincount(h.choice, minlength=3)[h.choice] / len(h)).sum()
    fitrow = [{"model": "all waves", "households": len(h), "log_likelihood": round(ll, 1), "null_log_likelihood": round(float(null), 1),
               "mcfadden_r2_vs_shares": round(1 - ll / float(null), 3), "held_out_ll_per_household": "", "naive_held_out_ll_per_household": "",
               "held_out_predicted_shares": "", "held_out_observed_shares": ""},
              {"model": "fitted 2017-2021, scored 2023-2025", "households": len(te), "log_likelihood": "", "null_log_likelihood": "",
               "mcfadden_r2_vs_shares": "", "held_out_ll_per_household": round(ll_te, 4), "naive_held_out_ll_per_household": round(ll_naive, 4),
               "held_out_predicted_shares": " ".join(f"{x:.3f}" for x in P.mean(axis=0)),
               "held_out_observed_shares": " ".join(f"{x:.3f}" for x in np.bincount(y, minlength=3) / len(y))}]
    with open(HERE / "car_ownership_fit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fitrow[0]), lineterminator="\n"); w.writeheader(); w.writerows(fitrow)
    print(fitrow)
    acs, corr, n = acs_check()
    for r in acs:
        r["tracts"], r["fitted_vs_observed_correlation"] = n, round(corr, 3)
    with open(HERE / "car_ownership_acs_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(acs[0]), lineterminator="\n"); w.writeheader(); w.writerows(acs)
    for r in acs:
        print(r)


if __name__ == "__main__":
    main()
