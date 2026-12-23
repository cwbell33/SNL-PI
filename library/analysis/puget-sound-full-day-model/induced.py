"""Do people with better transit access make more trips in all? The trip-frequency check behind "trips that did not happen before".

Run from the repository folder, after accessibility.py:

    python library/analysis/puget-sound-full-day-model/induced.py

A Poisson regression of the number of trips (any mode: car, transit, walking, cycling, ride-hailing) a person makes on a weekday
on which they travel, on their home tract's transit, car and walking access (accessibility.py) and density, with the
household's vehicle group, income group, people and workers, whether the person is employed, and the survey wave, from the
PSRC household travel survey (2017 to 2025 waves; person-days in the model's tracts). Standard errors are cluster-robust by
household. Days with no trips are not in the public survey file, so this measures trips on travel days, not whether people go
out at all.

The coefficient on transit access is the induced-trip response the social-return calculation uses: a change dA in a tract's
transit access multiplies its residents' trips by exp(b dA). Self-selection applies here too (people who like to get around
without a car choose places with good transit), so it is an upper bound for a change in service. Also writes the survey's
weekday trips per resident and the average duration of a weekday transit trip (2023, weighted), which value those trips.
Writes induced_trip_parameters.csv and induced_trip_inputs.csv.
"""
import csv
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import car_ownership as co  # noqa: E402

SURVEY = co.SURVEY
X = ["const", "access_transit", "no_transit", "access_car", "access_walk", "ln_pop_density", "no_vehicle", "one_vehicle",
     "income_group", "income_missing", "people", "workers", "employed", "w2017", "w2021", "w2023", "w2025"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def person_days():
    t = pd.read_csv(SURVEY / "trips.csv", usecols=["survey_year", "person_id", "household_id", "daynum", "travel_dow"], low_memory=False)
    t = t[t.travel_dow.isin(WEEKDAYS)]
    d = t.groupby(["survey_year", "household_id", "person_id", "daynum"]).size().rename("trips").reset_index()
    p = pd.read_csv(SURVEY / "persons.csv", usecols=["person_id", "survey_year", "employment"])
    d = d.merge(p, on=["person_id", "survey_year"], how="left")
    d["employed"] = d.employment.astype(str).str.contains("Employed", case=False, na=False).astype(float)
    h = co.households()
    h["no_vehicle"] = (h.choice == 0).astype(float)
    h["one_vehicle"] = (h.choice == 1).astype(float)
    keep = ["household_id", "survey_year", "access_transit", "no_transit", "access_car", "access_walk", "ln_pop_density", "no_vehicle",
            "one_vehicle", "income_group", "income_missing", "people", "workers", "w2017", "w2021", "w2023", "w2025"]
    d = d.merge(h[keep], on=["household_id", "survey_year"], how="inner")
    d["const"] = 1.0
    return d.dropna(subset=X)


def poisson(d):
    Xm, y = d[X].to_numpy(float), d.trips.to_numpy(float)

    def f(b):
        eta = np.clip(Xm @ b, -20, 20)
        mu = np.exp(eta)
        return -(y * eta - mu).sum(), -(Xm.T @ (y - mu))
    b0 = np.zeros(len(X)); b0[0] = np.log(y.mean())
    r = minimize(f, b0, jac=True, method="BFGS", options={"maxiter": 5000, "gtol": 1e-6})
    mu = np.exp(Xm @ r.x)
    A = Xm.T @ (Xm * mu[:, None])
    s = Xm * (y - mu)[:, None]
    codes = pd.factorize(d.household_id.astype(str) + "_" + d.survey_year.astype(str))[0]
    C = np.zeros((codes.max() + 1, len(X)))
    np.add.at(C, codes, s)
    Ai = np.linalg.inv(A)
    se = np.sqrt(np.diag(Ai @ (C.T @ C) @ Ai))
    return r.x, se


def inputs():
    """Weekday trips per resident (all modes, 2023, weighted trips over weighted people) and the mean weekday transit trip duration."""
    t = pd.read_csv(SURVEY / "trips.csv", usecols=["survey_year", "travel_dow", "mode_class", "trip_weight", "duration_minutes"], low_memory=False)
    t = t[(t.survey_year == 2023) & t.travel_dow.isin(WEEKDAYS) & t.trip_weight.notna()]
    p = pd.read_csv(SURVEY / "persons.csv", usecols=["survey_year", "person_weight"])
    people = float(p[p.survey_year == 2023].person_weight.sum())
    tr = t[(t.mode_class == "Transit") & t.duration_minutes.between(1, 240)]
    # the survey's trip weights expand to an average weekday (the weighted total over five weekdays is not taken here)
    return {"weekday_trips_per_resident_2023": float(t.trip_weight.sum()) / people,
            "mean_weekday_transit_trip_minutes_2023": float((tr.duration_minutes * tr.trip_weight).sum() / tr.trip_weight.sum())}


def pvalue(z):
    return 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))


def main():
    d = person_days()
    b, se = poisson(d)
    rows = [{"term": x, "coefficient": round(float(c), 5), "robust_se": round(float(e), 5), "z": round(float(c / e), 2),
             "p_value": f"{pvalue(c / e):.4f}", "person_days": len(d)} for x, c, e in zip(X, b, se)]
    with open(HERE / "induced_trip_parameters.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    for r in rows[:9]:
        print(r)
    inp = inputs()
    with open(HERE / "induced_trip_inputs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["measure", "value"]); w.writerows([[k, round(v, 3)] for k, v in inp.items()])
    print(inp, f"{len(d):,} person-days, mean trips {d.trips.mean():.2f}")


if __name__ == "__main__":
    main()
