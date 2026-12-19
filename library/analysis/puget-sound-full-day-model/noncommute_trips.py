"""How many trips other than commuting each household makes, and where they go: the trip rates and destination model of the full-day model.

Run from the repository folder, after noncommute_mode.py (and the non-commute model's build_trips.py and period networks):

    python library/analysis/puget-sound-full-day-model/noncommute_trips.py

Trips are those of the non-commute mode model's sample (weekday car and transit trips, neither end the workplace, between two
model tracts over 1.5 miles; build_trips.py). A trip is home-based if either end is home; its production end is then the home,
otherwise its origin.

Rates (noncommute_rates.csv): weekday trips per household by vehicle group (none, one, two or more), home-based or not,
purpose and part of the day, from the 2023 wave with the survey's trip and household weights (2023 is the latest wave with a
weight on every trip), and the share of the home-based ones that are on the way home.

Destinations (destination_parameters.csv): a logit over every tract at least MIN_KM away in a straight line (the 1.5-mile cut)
other than the production tract, with utility ln(jobs + a x population) - g x ln(driving minutes) + theta x ln(1 + e^V), V the
non-commute model's transit-against-car utility from the production tract at the trip's part of the day, for the household's
vehicle group and the purpose (core.nc_utility). The last term is the transit part of the mode-choice log-sum; its weight theta
should be at most 1 for the two models to be consistent (Ben-Akiva and Lerman 1985), and is capped at 1 in forecasts if it is
not. Driving gets its own weight g because the mode model fixes only the difference between car and transit, not how much a
minute of driving puts people off a destination.
Fitted by maximum likelihood on all four waves, unweighted, for four classes: home-based shopping, errands and meals;
home-based social and recreation; home-based school, escort, business and other; and not home-based. Because transit enters
through the log-sum, better transit also changes where people go (Ben-Akiva and Lerman 1985, ch. 10: destination choice with a
mode-choice log-sum). Trips whose destination is under MIN_KM away in a straight line are left out of the fit (counted).
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402

sys.path.insert(0, str(core.NC))
import fit_noncommute as fn  # noqa: E402

CLASSES = {"home-based shopping, errands, meals": ("hb", ["shopping_errands", "meal"]),
           "home-based social": ("hb", ["social"]),
           "home-based school, escort, business, other": ("hb", ["school", "escort", "work_related", "other"]),
           "not home-based": ("nhb", core.PURPOSES)}


def trips(names):
    t = pd.read_csv(core.NC / "raw" / "trips_estimation.csv",
                    dtype={"origin_tract_2020": str, "dest_tract_2020": str, "household_id": str})
    t["hb"] = (t.origin_purpose_cat == "Home") | (t.dest_purpose_cat == "Home")
    pos = {n: k for k, n in enumerate(names)}
    home_dest = t.dest_purpose_cat == "Home"
    t["p_tract"] = np.where(t.hb & home_dest, t.dest_tract_2020, t.origin_tract_2020)
    t["a_tract"] = np.where(t.hb & home_dest, t.origin_tract_2020, t.dest_tract_2020)
    t["pi"], t["aj"] = t.p_tract.map(pos), t.a_tract.map(pos)
    t["group"] = np.where(t.hh_vehicles == 0, "none", np.where(t.hh_vehicles == 1, "one", "two_or_more"))
    t["pgroup"] = t.purpose.map(fn.PURPOSE_GROUPS).fillna("other")
    return t.dropna(subset=["pi", "aj"]).astype({"pi": int, "aj": int})


def rates(t):
    h = pd.read_csv(core.LIB / "datasets" / "psrc-household-travel-survey" / "raw" / "households.csv", dtype={"home_tract_2020": str})
    h = h[(h.survey_year == 2023)].copy()
    names, _ = core.tracts()
    h = h[h.home_tract_2020.str.replace(r"\.0$", "", regex=True).isin(set(names))]
    first = lambda s: int(str(s).split()[0]) if str(s).split() and str(s).split()[0].isdigit() else 0
    v = h.vehicle_count.map(first)
    h["group"] = np.where(v == 0, "none", np.where(v == 1, "one", "two_or_more"))
    H = h.groupby("group").hh_weight.sum()
    x = t[(t.survey_year == 2023) & t.trip_weight.notna()]
    x = x.assign(to_home_w=x.trip_weight * (x.dest_purpose_cat == "Home"))
    g = x.groupby(["group", "hb", "pgroup", "period"])[["trip_weight", "to_home_w"]].sum().reset_index()
    g["trips_per_household"] = g.trip_weight / g.group.map(H)
    g["to_home_share"] = (g.to_home_w / g.trip_weight).where(g.hb, 0.0).round(4)
    g["home_based"] = np.where(g.hb, "yes", "no")
    out = g[["group", "home_based", "pgroup", "period", "trips_per_household", "to_home_share"]].rename(columns={"pgroup": "purpose"})
    out["trips_per_household"] = out.trips_per_household.round(5)
    out.to_csv(HERE / "noncommute_rates.csv", index=False, lineterminator="\n")
    tot = out.groupby("group").trips_per_household.sum()
    print("weekday non-commute car and transit trips over 1.5 miles per household:", tot.round(2).to_dict(),
          "households (weighted):", H.round(0).to_dict())


def logsum_rows(t, names, feat, b, hh):
    """For each trip, ln(driving minutes) and ln(1 + e^V) from its production tract to every tract (float32), and the allowed destinations."""
    L = np.zeros((len(t), len(names)), np.float32)
    C = np.zeros((len(t), len(names)), np.float32)
    km = core.straight_km(feat)
    for period in core.PERIODS:
        car = core.car_minutes(names, period)
        tr = core.transit(names, f"_tp_{period}")
        lncar = np.log(np.maximum(np.nan_to_num(car, nan=999.0), 1.0))
        rows_p = np.flatnonzero((t.period == period).to_numpy())
        C[rows_p] = lncar[t.pi.to_numpy()[rows_p]]
        for g in core.GROUPS:
            for p in core.PURPOSES:
                sel = np.flatnonzero(((t.period == period) & (t.group == g) & (t.pgroup == p)).to_numpy())
                if not len(sel):
                    continue
                V = core.nc_utility(b, feat, car, tr, period, g, p, hh)
                L[sel] = np.logaddexp(0.0, V)[t.pi.to_numpy()[sel]]
        print("  log-sums for", period, flush=True)
    allowed = (km[t.pi.to_numpy()] >= core.MIN_KM)
    allowed[np.arange(len(t)), t.pi.to_numpy()] = False
    return C, L, allowed


def fit_class(C, L, allowed, aj, jobs, pop):
    def nll(x):
        g, theta, la = x
        size = np.log(jobs + np.exp(la) * pop + 1e-9)
        U = size[None, :] - g * C + theta * L
        U = np.where(allowed, U, -np.inf)
        m = U.max(axis=1, keepdims=True)
        lse = m[:, 0] + np.log(np.exp(U - m).sum(axis=1))
        return -float((U[np.arange(len(aj)), aj] - lse).sum())
    r = minimize(nll, np.array([2.5, 0.5, np.log(0.5)]), method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-4, "maxiter": 4000})
    eps = 1e-3
    H = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            e_i, e_j = np.eye(3)[i] * eps, np.eye(3)[j] * eps
            H[i, j] = (nll(r.x + e_i + e_j) - nll(r.x + e_i - e_j) - nll(r.x - e_i + e_j) + nll(r.x - e_i - e_j)) / (4 * eps * eps)
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    # log-likelihood with size alone (theta 0) and with equal chances, for scale
    size_only = nll(np.array([0.0, 0.0, r.x[2]]))
    return r.x, se, -r.fun, -size_only


def main():
    names, feat = core.tracts()
    t = trips(names)
    rates(t)
    b, hh = core.nc_params(), core.household_means()
    C, L, allowed = logsum_rows(t, names, feat, b, hh)
    ok = allowed[np.arange(len(t)), t.aj.to_numpy()]
    print(f"{int((~ok).sum()):,} of {len(t):,} trips have a destination under {core.MIN_KM:.2f} km in a straight line: left out of the fit")
    jobs, pop = feat.jobs.to_numpy(), feat.population.to_numpy()
    rows = []
    for name, (kind, purposes) in CLASSES.items():
        sel = ok & (t.hb == (kind == "hb")).to_numpy() & t.pgroup.isin(purposes).to_numpy()
        x, se, ll, ll_size = fit_class(C[sel], L[sel], allowed[sel], t.aj.to_numpy()[sel], jobs, pop)
        rows.append({"class": name, "trips": int(sel.sum()), "driving_weight": round(float(x[0]), 4), "driving_se": round(float(se[0]), 4),
                     "theta_transit": round(float(x[1]), 4), "theta_se": round(float(se[1]), 4),
                     "population_weight": round(float(np.exp(x[2])), 4), "ln_population_weight_se": round(float(se[2]), 4),
                     "log_likelihood": round(ll, 1), "log_likelihood_size_only": round(ll_size, 1)})
        print(rows[-1], flush=True)
    with open(HERE / "destination_parameters.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
