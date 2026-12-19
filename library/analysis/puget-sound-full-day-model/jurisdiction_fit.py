"""Test a dummy for each jurisdiction in the commute and non-commute mode-choice models, keeping those that are significant.

Run from the repository folder, after jurisdictions.py, the commute model's inputs (transit_assign.py --skims --tag _alld) and
the non-commute model's build_trips.py:

    python library/analysis/puget-sound-full-day-model/jurisdiction_fit.py

Jurisdiction groups (tract_jurisdictions.csv; Seattle the base) enter at the home tract in the commute model and at the trip's
origin tract in the non-commute model. In each model:
1. all 25 dummies are added and fitted;
2. those with |z| >= 1.96 (p < 0.05) are kept and the model is refitted with only them;
3. the kept model is compared with the published one on data held out of the fit.
Commute: stage 2 of log_time_fit.py (the published stage-1 pair weights held fixed; constant, home terms, park-and-ride constant
and the dummies fitted to ACS tract transit shares). Standard errors from the curvature of the likelihood at the optimum, scaled
by the square root of the Pearson dispersion, since tract shares vary far more than a binomial of their worker counts allows.
They still leave out stage 1's uncertainty. Held out: the third of tracts
log_time_fit.py holds out (weighted error in transit share, points). Non-commute: fit_noncommute.fit with the vehicle-group
specification (noncommute_mode.py), robust standard errors clustered by household. Held out: five folds of households (log-
likelihood per trip). Testing 25 dummies at 5% would flag about one by chance alone, so a kept dummy needs the held-out check too.
Writes jurisdiction_fit.csv (every dummy in each model: all-in estimate, z, kept, and kept-model estimate) and
jurisdiction_fit_summary.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
MC = ROOT / "library/analysis/puget-sound-commute-mode-choice"
sys.path.insert(0, str(MC))
sys.path.insert(0, str(HERE))
import log_time_fit as lt  # noqa: E402
import log_model as lm  # noqa: E402
import mode_choice as mc  # noqa: E402
import noncommute_mode as nm  # noqa: E402
import fit_noncommute as fn  # noqa: E402

Z = 1.96
BASE_NC = [c for c in nm.COLS if not c.startswith("j_")]  # the non-commute model before the dummies were adopted


def groups():
    j = pd.read_csv(HERE / "tract_jurisdictions.csv", dtype={"tract": str}).set_index("tract").jurisdiction_group
    names = sorted(g for g in j.unique() if g != "Seattle")
    return j, names, {g: "j_" + "".join(ch if ch.isalnum() else "_" for ch in g).lower() for g in names}


def hessian(f, x, h=1e-4):
    n = len(x)
    H = np.zeros((n, n))
    for i in range(n):
        for k in range(i, n):
            e_i, e_k = np.eye(n)[i] * h, np.eye(n)[k] * h
            H[i, k] = H[k, i] = (f(x + e_i + e_k) - f(x + e_i - e_k) - f(x - e_i + e_k) + f(x - e_i - e_k)) / (4 * h * h)
    return H


def commute(j, names, col):
    d, ks, y, tot = lt.load()
    tr = np.array([str(t) for t in d["names"]])[d["oi"]]
    for g in names:
        x = (j.reindex(tr).to_numpy() == g).astype(float)
        d[col[g]], d["pnr_" + col[g]] = x, x
    p = pd.read_csv(MC / "log_model_parameters.csv").set_index("term").coefficient
    th1 = p[lt.PAIR].to_numpy()
    common, all_tracts = mc.fit_tracts(d)
    n = len(d["names"])
    rng = np.random.default_rng(mc.SEED)
    test = rng.random(n) < 1 / 3
    weight = d["car_n"] + d["transit_n"]
    obs = np.divide(d["transit_n"], weight, out=np.zeros(n), where=weight > 0)

    def run(extra, samples):
        home = lt.HOME + extra
        lt.HOME = home
        X, ok = lm.design(d, lt.PAIR + home + ["park_and_ride_constant"])
        th, nll = lt.stage2(d, X, ok, th1, samples)
        colmap = {f: k + 1 for k, f in enumerate(lt.PAIR + home + ["park_and_ride_constant"])}
        free = [0] + [colmap[f] for f in home + ["park_and_ride_constant"]]
        base = th.copy()

        def f(t):
            b = base.copy()
            b[free] = t
            pr, has = mc.tract_share(b, X, ok, d, 0.0)
            m = samples & has & (d["car_n"] + d["transit_n"] > 0)
            pr = np.clip(pr[m], 1e-9, 1 - 1e-9)
            return -float((d["transit_n"][m] * np.log(pr) + d["car_n"][m] * np.log(1 - pr)).sum())
        lt.HOME = home[:len(home) - len(extra)]
        return th, nll, X, ok, free, f

    out = {}
    home0 = list(lt.HOME)
    th_all, nll_all, X, ok, free, f = run([col[g] for g in names], all_tracts)
    H = hessian(f, th_all[free])
    # Tract shares vary more than a binomial with thousands of workers allows (overdispersion), so the curvature alone gives
    # standard errors far too small: scale them by the square root of the Pearson dispersion (quasi-likelihood).
    pr, has = mc.tract_share(th_all, X, ok, d, 0.0)
    m = all_tracts & has & (weight > 0)
    resid = (d["transit_n"][m] - weight[m] * pr[m]) ** 2 / np.maximum(weight[m] * pr[m] * (1 - pr[m]), 1e-9)
    dispersion = float(resid.sum() / (m.sum() - len(free)))
    se = np.sqrt(np.clip(np.diag(np.linalg.pinv(H)), 0, None) * dispersion)
    print(f"commute stage 2: Pearson dispersion {dispersion:.1f}", flush=True)
    terms = ["constant"] + home0 + [col[g] for g in names] + ["park_and_ride_constant"]
    est = dict(zip(terms, zip(th_all[free], se)))
    kept = [g for g in names if abs(est[col[g]][0] / est[col[g]][1]) >= Z]
    th_k, nll_k, *_ = run([col[g] for g in kept], all_tracts)
    th_0, nll_0, *_ = run([], all_tracts)
    terms_k = ["constant"] + home0 + [col[g] for g in kept] + ["park_and_ride_constant"]
    free_k = [0] + [1 + len(lt.PAIR) + k for k in range(len(home0) + len(kept))] + [1 + len(lt.PAIR) + len(home0) + len(kept)]
    kept_est = dict(zip(terms_k, th_k[free_k]))

    def held_out(extra):
        th, _, Xh, okh, *_ = run(extra, all_tracts & ~test)
        pt, has = mc.tract_share(th, Xh, okh, d, 0.0)
        m = test & has & (weight > 0) & all_tracts
        return 100 * float(np.sqrt(np.average((obs[m] - pt[m]) ** 2, weights=weight[m]))), float(np.corrcoef(obs[m], pt[m])[0, 1])
    rmse0, r0 = held_out([])
    rmsek, rk = held_out([col[g] for g in kept])
    for g in names:
        b, s = est[col[g]]
        out[g] = {"model": "commute (home tract)", "jurisdiction": g, "all_in_coefficient": round(float(b), 4), "all_in_se": round(float(s), 4),
                  "all_in_z": round(float(b / s), 2), "kept": g in kept, "kept_coefficient": round(float(kept_est[col[g]]), 4) if g in kept else ""}
    summary = {"model": "commute (home tract)", "dispersion": round(dispersion, 2), "dummies_tested": len(names), "kept": len(kept), "kept_names": "; ".join(kept),
               "log_likelihood_published_terms": round(-nll_0, 1), "log_likelihood_all_dummies": round(-nll_all, 1), "log_likelihood_kept": round(-nll_k, 1),
               "held_out_measure": "weighted error in tract transit share, points (lower is better)",
               "held_out_published_terms": round(rmse0, 3), "held_out_kept": round(rmsek, 3),
               "held_out_correlation_published": round(r0, 3), "held_out_correlation_kept": round(rk, 3)}
    return list(out.values()), summary


def noncommute(j, names, col):
    t = nm.prepare()
    og = t.origin_tract_2020.map(j)
    for g in names:
        t[col[g]] = (og == g).astype(float)
    dums = [col[g] for g in names]
    m_all = fn.fit(t, BASE_NC + dums, "all dummies")
    terms = dict(zip(m_all["terms"], zip(m_all["coef"], m_all["se"])))
    kept = [g for g in names if abs(terms[col[g]][0] / terms[col[g]][1]) >= Z and t[col[g]].sum() > 0]
    m_k = fn.fit(t, BASE_NC + [col[g] for g in kept], "kept")
    m_0 = fn.fit(t, BASE_NC, "published")
    kt = dict(zip(m_k["terms"], m_k["coef"]))
    # held out: five folds of households
    hh = t.household_id.unique()
    fold = dict(zip(hh, np.random.default_rng(2028).integers(0, 5, len(hh))))
    f_ = t.household_id.map(fold).to_numpy()

    def cv(cols):
        ll, n = 0.0, 0
        for k in range(5):
            m = fn.fit(t, cols, "cv", rows=f_ != k)
            X = np.column_stack([np.ones((f_ == k).sum()), t.loc[f_ == k, cols].to_numpy(float)])
            u = X @ m["full"][:X.shape[1]]
            yk = t.loc[f_ == k, "transit"].to_numpy(float)
            ll += float((yk * -np.logaddexp(0, -u) + (1 - yk) * -np.logaddexp(0, u)).sum())
            n += len(yk)
        return ll / n
    cv0, cvk = cv(BASE_NC), cv(BASE_NC + [col[g] for g in kept])
    rows = []
    for g in names:
        b, s = terms[col[g]]
        rows.append({"model": "non-commute (origin tract)", "jurisdiction": g, "all_in_coefficient": round(float(b), 4), "all_in_se": round(float(s), 4),
                     "all_in_z": round(float(b / s), 2) if s > 0 else "", "kept": g in kept,
                     "kept_coefficient": round(float(kt[col[g]]), 4) if g in kept else "", "transit_trips_from": int(t.loc[og == g, "transit"].sum())})
    summary = {"model": "non-commute (origin tract)", "dummies_tested": len(names), "kept": len(kept), "kept_names": "; ".join(kept),
               "log_likelihood_published_terms": round(m_0["ll"], 1), "log_likelihood_all_dummies": round(m_all["ll"], 1), "log_likelihood_kept": round(m_k["ll"], 1),
               "held_out_measure": "log-likelihood per trip, five folds of households (higher is better)",
               "held_out_published_terms": round(cv0, 5), "held_out_kept": round(cvk, 5)}
    return rows, summary


def main():
    j, names, col = groups()
    rows_n, sum_n = noncommute(j, names, col)
    print(sum_n, flush=True)
    rows_c, sum_c = commute(j, names, col)
    print(sum_c, flush=True)
    pd.DataFrame(rows_c + rows_n).to_csv(HERE / "jurisdiction_fit.csv", index=False, lineterminator="\n")
    pd.DataFrame([sum_c, sum_n]).to_csv(HERE / "jurisdiction_fit_summary.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(rows_c + rows_n).to_string(index=False))


if __name__ == "__main__":
    main()
