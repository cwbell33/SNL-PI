"""Fit the mode choice of trips other than commuting: car or transit, for each survey trip, on the transit trip its tracts have at its time of day.

Run from the repository folder, after build_trips.py:

    python library/analysis/puget-sound-noncommute-mode-choice/fit_noncommute.py

The sample is the trips of raw/trips_estimation.csv for which the period's transit network finds a trip on foot (a transit trip made where the network
finds none is left out, as is a car trip with no transit option, which has no choice to explain). A binary logit of transit against car, fitted by maximum
likelihood to the trips unweighted (the survey weights are missing for part of 2025; weighted fits are a check). Utility of transit against car:
    constant + b1 ln(riding minutes + 3 x expected minutes late) + b2 ln(driving minutes + congestion delay) + b3 waiting minutes (at the trip's time of day)
    + b4 walking minutes + b5 boardings + destination: b6 ln(job density) + b7 ln(km to downtown) + b8 ln(jobs in the tract) + b9 ln(population density at home)
    + the household: no vehicle, vehicles per adult, income group (and a flag for no answer) + part of the day, purpose and survey wave.
The riding and driving terms are the commute model's (log_model.py). Standard errors are cluster-robust (by household). Models:
    1 the commute model's terms only; 2 plus the household; 3 plus part of the day, purpose and wave (the main model); 4 as 3 with waiting split into peak
    and PM peak against other times; 5 as 3 with a constant for every destination tract in place of the three destination terms; by purpose (3 groups); the
    main model weighted; a check on held-out waves (fitted on 2017 and 2019, scored on 2023 and 2025). Responses: the change in predicted transit trips from
    halving waiting, speeding riding by 10%, halving walking. Writes noncommute_models.csv, noncommute_fit.csv, noncommute_validation.csv and
    noncommute_responses.csv.
"""
import csv
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
LATE = 3.0
PERIOD_DUMMIES = ["early", "peak", "pm", "evening", "night"]  # midday is the base
PURPOSE_GROUPS = {"Shopping": "shopping_errands", "Personal Business/Errand/Appointment": "shopping_errands", "Meal": "meal",
                  "Social/Recreation": "social", "Escort": "escort", "School": "school", "School-related": "school", "Work-related": "work_related"}
BASE = ["ln_ride", "ln_car", "wait_min", "walk_min", "boardings"]
DEST = ["ln_job_density_dest", "ln_dist_downtown_dest", "ln_jobs_in_tract_dest"]
HH = ["zero_vehicle", "veh_per_adult", "income_group", "income_missing"]
PUR = ["p_meal", "p_social", "p_escort", "p_school", "p_work_related", "p_other"]  # shopping_errands is the base
WAVE = ["w2017", "w2023", "w2025"]  # 2019 is the base
SEED = 2031


def pvalue(z):
    return 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))


def prepare():
    t = pd.read_csv(HERE / "raw" / "trips_estimation.csv", dtype={"origin_tract_2020": str, "dest_tract_2020": str, "household_id": str})
    t = t[t.transit_ok == 1].copy()
    t["ln_ride"] = np.log(np.maximum(t.ride_min + LATE * t.mean_late_min, 1.0))
    t["ln_car"] = np.log(np.maximum(t.car_min + t.car_delay_min, 1.0))
    t["veh_per_adult"] = np.clip(t.hh_vehicles / t.hh_adults.fillna(1).clip(lower=1), 0, 3)
    t["income_missing"] = t.income_group.isna().astype(int)
    t["income_group"] = t.income_group.fillna(3)
    for p in PERIOD_DUMMIES:
        t[p] = (t.period == p).astype(int)
    grp = t.purpose.map(PURPOSE_GROUPS).fillna("other")
    t["group"] = grp
    for g in ("meal", "social", "escort", "school", "work_related", "other"):
        t["p_" + g] = (grp == g).astype(int)
    for y in (2017, 2023, 2025):
        t[f"w{y}"] = (t.survey_year == y).astype(int)
    t["wait_peak"] = t.wait_min * t.period.isin(["peak", "pm"])
    t["wait_other"] = t.wait_min * ~t.period.isin(["peak", "pm"])
    need = BASE + DEST + ["ln_pop_density_orig"] + HH
    bad = t[need].isna().any(axis=1)
    print(f"{int(bad.sum()):,} trips dropped for a missing value ({int(t.loc[bad, 'transit'].sum())} on transit): "
          + ", ".join(f"{c} {int(t[c].isna().sum())}" for c in need if t[c].isna().any()))
    return t[~bad].reset_index(drop=True)


def logit(X, y, w=None, ridge=0.0, start=None):
    """Maximum-likelihood binary logit on standardised columns; returns coefficients on the original scale (constant first) and the log-likelihood."""
    n, k = X.shape
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = np.column_stack([np.ones(n), (X - mu) / sd])
    w = np.ones(n) if w is None else w

    def f(b):
        z = Z @ b
        ll = (w * (y * z - np.logaddexp(0, z))).sum()
        p = 1 / (1 + np.exp(-z))
        g = Z.T @ (w * (y - p))
        r = ridge * (b[1:] ** 2).sum() / 2
        return -ll + r, -g + ridge * np.append(0, b[1:])
    b0 = np.zeros(k + 1) if start is None else start
    res = minimize(f, b0, jac=True, method="L-BFGS-B", options={"maxiter": 5000, "maxfun": 20000, "ftol": 1e-12, "gtol": 1e-8})
    b = res.x
    coef = np.append(b[0] - (b[1:] * mu / sd).sum(), b[1:] / sd)
    return coef, -res.fun - (ridge * (b[1:] ** 2).sum() / 2 if ridge else 0.0)


def robust_se(X, y, coef, clusters, w=None, ridge=0.0):
    """Cluster-robust standard errors (sandwich) of the logit at coef; X without a constant."""
    n = len(y)
    Z = np.column_stack([np.ones(n), X])
    w = np.ones(n) if w is None else w
    p = 1 / (1 + np.exp(-(Z @ coef)))
    H = (Z * (w * p * (1 - p))[:, None]).T @ Z + ridge * np.diag(np.append(0, np.ones(X.shape[1])))
    S = Z * (w * (y - p))[:, None]
    codes = pd.factorize(clusters)[0]
    C = np.zeros((codes.max() + 1, Z.shape[1]))
    np.add.at(C, codes, S)
    meat = C.T @ C
    Hi = np.linalg.inv(H)
    return np.sqrt(np.diag(Hi @ meat @ Hi))


def fit(t, cols, name, w=None, rows=None, dest_effects=False, ridge=0.0):
    d = t if rows is None else t[rows]
    X = d[cols].to_numpy(float)
    names = cols
    if dest_effects:
        dum = pd.get_dummies(d.dest_tract_2020).to_numpy(float)
        X = np.column_stack([X, dum[:, 1:]])
        names = cols + [f"dest_{c}" for c in pd.get_dummies(d.dest_tract_2020).columns[1:]]
    y = d.transit.to_numpy(float)
    wt = None if w is None else d[w].to_numpy(float)
    coef, ll = logit(X, y, wt, ridge=1e-3 if dest_effects else ridge)
    se = robust_se(X, y, coef, d.household_id.to_numpy(), wt, ridge=1e-3 if dest_effects else ridge)
    keep = len(cols) + 1
    wv = np.ones(len(y)) if wt is None else wt
    ybar = float((wv * y).sum() / wv.sum())
    ll0 = float((wv * (y * np.log(ybar) + (1 - y) * np.log(1 - ybar))).sum())
    return {"name": name, "terms": ["constant"] + cols, "coef": coef[:keep], "se": se[:keep], "ll": ll, "n": len(y), "transit": int(y.sum()), "ll0": ll0,
            "full": coef, "X": X, "y": y}


def rows_of(m):
    out = []
    for term, c, s in zip(m["terms"], m["coef"], m["se"]):
        z = c / s if s > 0 else float("nan")
        out.append({"model": m["name"], "term": term, "coefficient": round(float(c), 5), "robust_se": round(float(s), 5), "z": round(float(z), 2),
                    "p_value": f"{pvalue(z):.4f}" if np.isfinite(z) else "", "trips": m["n"], "transit_trips": m["transit"]})
    return out


def auc(score, y):
    r = pd.Series(score).rank().to_numpy()
    n1 = y.sum()
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


EXTERNAL = HERE.parents[1] / "maps" / "puget-sound-commute-road-volumes" / "raw" / "external_delay.npz"
PROFILE = HERE.parents[1] / "datasets" / "psrc-household-travel-survey" / "car_trips_by_hour.csv"
VEHICLES_PER_PERSON_TRIP = {"Drive SOV": 1.0, "Drive HOV2": 0.5, "Drive HOV3+": 1 / 3}  # HOV3+ taken as three people: an assumption
BPR_EXPONENT = 4.0  # the road model's delay curve (equilibrium.py)


def hour_scaling():
    """How the road model's 7-8 a.m. external delay carries over to each hour of the weekday. Traffic through the day, from the survey's weekday car trips
    by departure hour, relative to the 7-8 a.m. hour: s. If every road's traffic scaled by s, the delay curve (volume over capacity to the 4th power) would
    scale the external delay by s^4. The model case caps s at 1 (no hour is worse than the 7-8 a.m. hour the road model was run for); the high case does not."""
    s = pd.read_csv(PROFILE).ratio_to_7_to_8_am.astype(float).to_numpy()
    return np.minimum(s, 1.0) ** BPR_EXPONENT, s ** BPR_EXPONENT


def oriented_external(M, o, d, hours):
    """The pair's external delay at 7-8 a.m. in the direction of the morning traffic (5:00-8:59 a.m.), the pair reversed in the afternoon (3:00-6:59 p.m.), and the two
    directions averaged at other times, when traffic runs both ways."""
    od, do = M[o, d], M[d, o]
    return np.nan_to_num(np.where(np.isin(hours, [5, 6, 7, 8]), od, np.where(np.isin(hours, [15, 16, 17, 18]), do, (od + do) / 2)))


def externality(t, p):
    """Minutes of delay a new transit trip takes off the other vehicles on the road, by part of the day: the road model's marginal external delay of each tract
    pair at 7-8 a.m. (maps/puget-sound-commute-road-volumes, equilibrium.py --skims-only --external), carried to the trip's own departure hour as hour_scaling()
    says and oriented as oriented_external() says. A switch from car to transit removes a vehicle with the chance that a car person-trip is a vehicle trip (drive
    alone 1, with one other 1/2, with two or more 1/3). New riders are the trips with the most to gain: each trip counts p(1-p) of the model's chance p of transit.
    Columns: the model case (no hour worse than 7-8 a.m.), the low case (a linear delay curve: a quarter of it) and the high case (hours busier than 7-8 a.m.
    counted as such). Writes noncommute_externality.csv."""
    if not EXTERNAL.exists():
        print("no external delay file: externality skipped")
        return
    z = np.load(EXTERNAL, allow_pickle=True)
    pos = {c: k for k, c in enumerate(z["tracts"].tolist())}
    o = t.origin_tract_2020.map(pos).to_numpy()
    d = t.dest_tract_2020.map(pos).to_numpy()
    hours = t.depart_time_hour.astype(int).to_numpy()
    g_model, g_high = hour_scaling()
    base = oriented_external(z["external_min"], o, d, hours)
    ext, ext_high = base * g_model[hours], base * g_high[hours]
    car = t[t.transit == 0].mode_class.map(VEHICLES_PER_PERSON_TRIP)
    veh = float(car.mean())
    w = p * (1 - p)
    rows = []
    for per_name in ["early", "peak", "midday", "pm", "evening", "night"]:
        s = (t.period == per_name).to_numpy()
        k = float((w[s] * ext[s]).sum() / w[s].sum()) * veh
        kh = float((w[s] * ext_high[s]).sum() / w[s].sum()) * veh
        rows.append({"period": per_name, "vehicles_per_person_trip": round(veh, 3),
                     "mean_external_delay_min_per_vehicle": round(float((w[s] * ext[s]).sum() / w[s].sum()), 2),
                     "delay_saved_min_per_new_transit_trip": round(k, 3), "delay_saved_min_low": round(k / BPR_EXPONENT, 3),
                     "delay_saved_min_high": round(kh, 3)})
    pd.DataFrame(rows).to_csv(HERE / "noncommute_externality.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(rows).to_string(index=False))


def main():
    t = prepare()
    print(f"{len(t):,} trips with a transit option, {int(t.transit.sum()):,} on transit")
    per = PERIOD_DUMMIES
    m1 = fit(t, BASE + DEST + ["ln_pop_density_orig"], "1 commute-model terms")
    m2 = fit(t, BASE + DEST + ["ln_pop_density_orig"] + HH, "2 plus household")
    main_cols = BASE + DEST + ["ln_pop_density_orig"] + HH + per + PUR + WAVE
    m3 = fit(t, main_cols, "3 main: plus part of day, purpose, wave")
    cols4 = [c for c in main_cols if c != "wait_min"] + ["wait_peak", "wait_other"]
    m4 = fit(t, cols4, "4 waiting split: peak and PM peak, other times")
    cols5 = [c for c in main_cols if c not in DEST]
    m5 = fit(t, cols5, "5 destination tract effects", dest_effects=True)
    m0 = fit(t, HH + per + PUR + WAVE, "0 no trip times: household, part of day, purpose, wave only")
    cols4b = [c for c in main_cols] + ["wait_other"]
    m4b = fit(t, cols4b, "4b waiting at other times than peak and PM peak, as a difference from the peak's")
    ms = [m0, m1, m2, m3, m4, m4b, m5]
    t["wgt"] = t.trip_weight
    wsel = t.wgt.notna().to_numpy()
    mw = fit(t, main_cols, "3w main model, weighted (trips with a weight)", w="wgt", rows=wsel)
    ms.append(mw)
    for label, groups in (("shopping, errands, meals", ["shopping_errands", "meal"]), ("social and recreation", ["social"]),
                          ("school, escort, other, business", ["school", "escort", "other", "work_related"])):
        sel = t.group.isin(groups).to_numpy()
        cols = [c for c in main_cols if c not in PUR]
        ms.append(fit(t, cols, f"by purpose: {label}", rows=sel))
    out = [r for m in ms for r in rows_of(m)]
    pd.DataFrame(out).to_csv(HERE / "noncommute_models.csv", index=False, lineterminator="\n")
    fits = [{"model": m["name"], "trips": m["n"], "transit_trips": m["transit"], "log_likelihood": round(m["ll"], 1),
             "null_log_likelihood": round(m["ll0"], 1), "mcfadden_r2": round(1 - m["ll"] / m["ll0"], 4)} for m in ms]
    pd.DataFrame(fits).to_csv(HERE / "noncommute_fit.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 200)
    print(pd.DataFrame(fits).to_string(index=False))
    # coefficients of the main model
    r3 = pd.DataFrame(rows_of(m3))
    print(r3[["term", "coefficient", "robust_se", "z", "p_value"]].to_string(index=False))
    ride_ref = float(np.median(t.loc[t.transit == 1, "ride_min"]))
    b = dict(zip(m3["terms"], m3["coef"]))
    print(f"median transit riding minutes {ride_ref:.1f}; minutes of riding per unit: " +
          ", ".join(f"{k} {b[k] / (b['ln_ride'] / ride_ref):.2f}" for k in ("wait_min", "walk_min", "boardings")))
    print("weighted main model:", {k: round(float(v), 4) for k, v in zip(mw["terms"], mw["coef"]) if k in ("ln_ride", "ln_car", "wait_min", "walk_min", "boardings", "zero_vehicle")})
    print("waiting at other times, difference from peak:", round(float(dict(zip(m4b["terms"], m4b["coef"]))["wait_other"]), 4), "SE", round(float(dict(zip(m4b["terms"], m4b["se"]))["wait_other"]), 4))
    ride_ref2 = float(np.median(t.loc[t.transit == 1, "ride_min"]))
    for m in (m4, m5, ms[-3], ms[-2], ms[-1]):
        bb = dict(zip(m["terms"], m["coef"]))
        ss = dict(zip(m["terms"], m["se"]))
        keys = [k for k in ("ln_ride", "ln_car", "wait_min", "wait_peak", "wait_other", "walk_min", "boardings", "zero_vehicle") if k in bb]
        print(m["name"], {k: f"{bb[k]:.3f} ({ss[k]:.3f})" for k in keys})
    # how much a minute of waiting shortens costs in transit trips, by part of the day (model 4: peaks and other times have their own weight):
    # for a logit, d ln(trips) / d wait = b x (1 - p) on average over the transit trips, i.e. f = sum p(1-p) / sum p, with p the predicted chance of transit
    Z4 = np.column_stack([np.ones(len(t)), t[cols4].to_numpy(float)])
    p4 = 1 / (1 + np.exp(-(Z4 @ m4["coef"])))
    b4 = dict(zip(m4["terms"], m4["coef"]))
    s4 = dict(zip(m4["terms"], m4["se"]))
    wr = []
    for per_name in ["early", "peak", "midday", "pm", "evening", "night"]:
        sel = (t.period == per_name).to_numpy()
        f = float((p4[sel] * (1 - p4[sel])).sum() / p4[sel].sum())
        key = "wait_peak" if per_name in ("peak", "pm") else "wait_other"
        b, se = float(b4[key]), float(s4[key])
        wr.append({"period": per_name, "trips": int(sel.sum()), "transit_trips": int(t.transit[sel].sum()), "predicted_transit_share": round(float(p4[sel].mean()), 4),
                   "mean_one_minus_p_on_transit": round(f, 4), "wait_coefficient": round(b, 5), "wait_se": round(se, 5),
                   "semi_elasticity_per_minute": round(-b * f, 5), "semi_elasticity_low": round(max(-(b + 1.96 * se) * f, 0.0), 5),
                   "semi_elasticity_high": round(-(b - 1.96 * se) * f, 5)})
    pd.DataFrame(wr).to_csv(HERE / "noncommute_wait_response.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(wr).to_string(index=False))
    externality(t, p4)
    # held-out waves
    tr = t.survey_year.isin([2017, 2019]).to_numpy()
    cols_v = [c for c in main_cols if c not in WAVE]
    mv = fit(t, cols_v, "validation", rows=tr)
    te = t[~tr]
    coef = mv["full"]
    Zte = np.column_stack([np.ones(len(te)), te[cols_v].to_numpy(float)])
    p = 1 / (1 + np.exp(-(Zte @ coef)))
    y = te.transit.to_numpy(float)
    ll_model = float((y * np.log(p) + (1 - y) * np.log(1 - p)).sum())
    ytr = t.loc[tr, "transit"]
    ll_naive = float((y * np.log(ytr.mean()) + (1 - y) * np.log(1 - ytr.mean())).sum())
    val = []
    for yr in (2023, 2025):
        s = (te.survey_year == yr).to_numpy()
        val.append({"held_out_wave": yr, "trips": int(s.sum()), "transit_trips": int(y[s].sum()), "observed_transit_share": round(float(y[s].mean()), 4),
                    "predicted_transit_share": round(float(p[s].mean()), 4), "auc": round(auc(p[s], y[s]), 3),
                    "log_likelihood_per_trip": round(float((y[s] * np.log(p[s]) + (1 - y[s]) * np.log(1 - p[s])).mean()), 4),
                    "naive_log_likelihood_per_trip": round(float((y[s] * np.log(ytr.mean()) + (1 - y[s]) * np.log(1 - ytr.mean())).mean()), 4)})
    for per_name in per + ["midday"]:
        s = (te.period == per_name).to_numpy()
        val.append({"held_out_wave": f"2023+2025, {per_name}", "trips": int(s.sum()), "transit_trips": int(y[s].sum()),
                    "observed_transit_share": round(float(y[s].mean()), 4), "predicted_transit_share": round(float(p[s].mean()), 4)})
    for zv in (0, 1):
        s = (te.zero_vehicle == zv).to_numpy()
        val.append({"held_out_wave": f"2023+2025, zero_vehicle={zv}", "trips": int(s.sum()), "transit_trips": int(y[s].sum()),
                    "observed_transit_share": round(float(y[s].mean()), 4), "predicted_transit_share": round(float(p[s].mean()), 4)})
    pd.DataFrame(val).to_csv(HERE / "noncommute_validation.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(val).to_string(index=False))
    # responses of the main model: change in predicted transit trips
    def predict(d):
        Z = np.column_stack([np.ones(len(d)), d[main_cols].to_numpy(float)])
        return 1 / (1 + np.exp(-(Z @ m3["coef"])))
    base = t.copy()
    p0 = predict(base)
    resp = []

    def case(name, fn):
        d = base.copy()
        fn(d)
        p1 = predict(d)
        row = {"change": name, "all_trips": round(100 * (p1.sum() / p0.sum() - 1), 1)}
        for per_name in per + ["midday"]:
            s = (d.period == per_name).to_numpy()
            row[per_name] = round(100 * (p1[s].sum() / p0[s].sum() - 1), 1)
        for zv in (0, 1):
            s = (d.zero_vehicle == zv).to_numpy()
            row[f"zero_vehicle={zv}"] = round(100 * (p1[s].sum() / p0[s].sum() - 1), 1)
        resp.append(row)
    case("waiting halved (all times of day)", lambda d: d.__setitem__("wait_min", d.wait_min * 0.5))
    case("riding 10% faster", lambda d: d.__setitem__("ln_ride", d.ln_ride + np.log(0.9)))
    case("walking halved", lambda d: d.__setitem__("walk_min", d.walk_min * 0.5))
    case("driving 10% slower", lambda d: d.__setitem__("ln_car", d.ln_car + np.log(1.1)))
    pd.DataFrame(resp).to_csv(HERE / "noncommute_responses.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(resp).to_string(index=False))


if __name__ == "__main__":
    main()
