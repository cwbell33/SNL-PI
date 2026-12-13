"""Does a pair of places gain or lose transit commuters when its transit service changes? CTPP 2012-2016 against 2017-2021.

Run from the repository folder, after build_period_networks.py (which writes raw/transit_skims_hA.csv and _hB.csv in the transit map):

    python library/analysis/puget-sound-commute-panel/panel_fit.py [draws]

Data. For each pair of tract groups (tracts of the 2010 and 2020 censuses that share land, from the crosswalk dataset) in both CTPP
releases: workers who take transit (bus, rail, light rail, streetcar, ferry) and who drive (drove alone, carpool, taxi,
motorcycle). Categories are matched by label, since the releases order them differently. Service features are the approximate
networks of the two periods (build_period_networks.py), averaged over the pair's tract pairs weighted by population at home and
jobs at work, for pairs where transit on foot is possible in both periods.

Model. Within a pair, the split of its transit riders between the two periods depends on how the pair's transit trip changed:
    y2 ~ Binomial(y1 + y2, logistic(ln(n2 / n1) + gamma + b . (x2 - x1)))
where y is the pair's transit commuters, n its car and transit commuters, x the trip's features (log of riding minutes, morning
waiting, off-peak waiting at the weakest leg, walking, boardings), and gamma a shift common to all pairs (the pandemic and
everything else that moved commuting between the periods). This is a conditional logit with a baseline for each pair, so
anything about the pair that does not change drops out: the destination's parking, downtown, employers' transit passes. The
second version lets the shift gamma differ by destination group, so a destination whose commuting changed (for example because
more people work from home downtown) is compared with itself. Driving time does not change in this panel (the road model is
today's), so it has no weight here. Standard errors resample origin groups.
Writes panel_results.csv and panel_summary.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
DATA = ROOT / "library" / "datasets"
TRANSIT_RAW = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes" / "raw"
CTPP = DATA / "ctpp-tract-to-tract-commute-modes" / "raw"
GROUPS = DATA / "puget-sound-tract-crosswalk-2010-2020" / "tract_groups.csv"
LATE_MULTIPLIER = 3.0
DRAWS = next((int(a) for a in sys.argv[1:] if a.isdigit()), 0)


def ctpp_counts(year):
    """Transit and car workers for each pair of tract IDs of that release, with categories matched by label."""
    import json
    if year == 2021:
        d = pd.read_csv(CTPP / "tract_flows_modes.csv", dtype={"origin_tract": str, "destination_tract": str}, thousands=",",
                        usecols=["origin_tract", "destination_tract"] + [f"b302103_e{i}" for i in range(1, 19)])
        d.columns = ["origin_tract", "destination_tract"] + [f"e{i}" for i in range(1, 19)]
        names = ["Total", "Drove alone", "2", "3", "4", "5-6", "7+", "Bus", "Subway or elevated rail", "Commuter rail", "Light rail, streetcar or trolley",
                 "Ferryboat", "Bicycle", "Walked", "Taxicab", "Motorcycle", "Other", "Worked from home"]
    else:
        d = pd.read_csv(CTPP / f"tract_flows_modes_{year}.csv", dtype={"origin_tract": str, "destination_tract": str},
                        usecols=["origin_tract", "destination_tract"] + [f"e{i}" for i in range(1, 19)])
        names = [l.strip() for l in json.load(open(CTPP / "labels.json", encoding="utf-8"))[str(year)]]
    car = [i for i, n in enumerate(names, 1) if n.startswith("Car, truck") or n in ("Drove alone", "2", "3", "4", "5-6", "7+")
           or n.startswith("Taxicab") or n.startswith("Motorcycle")]
    transit = [i for i, n in enumerate(names, 1) if n.startswith(("Bus", "Streetcar", "Subway", "Railroad", "Ferry", "Commuter rail", "Light rail"))]
    e = d[[f"e{i}" for i in range(1, 19)]].apply(pd.to_numeric, errors="coerce").fillna(0)
    out = pd.DataFrame({"o": d.origin_tract, "d": d.destination_tract, "transit": e[[f"e{i}" for i in transit]].sum(axis=1),
                        "car": e[[f"e{i}" for i in car]].sum(axis=1)})
    print(f"{year}: transit categories {[names[i - 1][:14] for i in transit]}; car categories {len(car)}")
    return out


def group_pairs(year, vintage):
    g = pd.read_csv(GROUPS, dtype=str)
    m = dict(zip(g[g.vintage == vintage].tract, g[g.vintage == vintage].group))
    c = ctpp_counts(year)
    c = c[c.o != c.d]
    c["og"], c["dg"] = c.o.map(m), c.d.map(m)
    c = c.dropna(subset=["og", "dg"])
    c = c[c.og != c.dg]  # within-group flows have no service contrast
    return c.groupby(["og", "dg"], as_index=False)[["transit", "car"]].sum()


def tract_weights():
    pop = pd.read_csv(DATA / "puget-sound-tract-population" / "tract_population.csv", dtype={"tract": str})
    jobs = pd.read_csv(DATA / "puget-sound-commute-flows-lodes" / "tracts.csv", dtype={"tract": str})
    jobs = jobs[jobs.year == "2024"] if jobs.year.dtype == object else jobs[jobs.year == 2024]
    j = jobs.set_index("tract").jobs_held_by_any_wa_resident.astype(str).str.replace("<10", "5").astype(float)
    return pop.set_index("tract").population.astype(float), j


def features(tag, groups_2020, pop, jobs):
    """Group-pair features of the period's network: weighted means over the member tract pairs that have a transit trip on foot."""
    s = pd.read_csv(TRANSIT_RAW / f"transit_skims{tag}.csv", dtype={"from_id": str, "to_id": str})
    s = s[s.boardings >= 1]
    s["ride_late"] = s.ride_min + LATE_MULTIPLIER * s.mean_late_min
    s["ln_ride"] = np.log(np.maximum(s.ride_late, 1.0))
    s["og"], s["dg"] = s.from_id.map(groups_2020), s.to_id.map(groups_2020)
    s = s.dropna(subset=["og", "dg"])
    s["w"] = s.from_id.map(pop).fillna(0) * s.to_id.map(jobs).fillna(0)
    s = s[(s.w > 0) & (s.og != s.dg)]
    cols = ["ln_ride", "wait_min", "wait_offpeak_weakest_min", "walk_min", "boardings"]
    for c in cols:
        s[c + "_w"] = s[c] * s.w
    g = s.groupby(["og", "dg"])
    out = g[[c + "_w" for c in cols]].sum().div(g.w.sum(), axis=0)
    out.columns = cols
    return out.reset_index()


def fit(y1, y2, off, X, groups=None, start=None, ridge=0.0):
    """Binomial logit: y2 out of y1 + y2, logistic(off + gamma[+ destination shifts] + X b). Returns coefficients (gamma first)."""
    Y = y1 + y2
    cols = [np.ones(len(Y))] + [X[:, k] for k in range(X.shape[1])]
    D = None
    if groups is not None:
        D = np.zeros((len(Y), int(groups.max()) + 1))
        D[np.arange(len(Y)), groups] = 1.0
    M = np.column_stack(cols + ([D[:, 1:]] if D is not None else []))
    scale = np.maximum(np.abs(M).max(axis=0), 1e-9)
    Ms = M / scale

    def f(b):
        z = off + Ms @ b
        p = 1 / (1 + np.exp(-np.clip(z, -30, 30)))
        ll = (y2 * np.log(np.clip(p, 1e-12, 1)) + y1 * np.log(np.clip(1 - p, 1e-12, 1))).sum()
        g = Ms.T @ (y2 - Y * p)
        return -ll + 0.5 * ridge * (b ** 2).sum(), -g + ridge * b
    res = minimize(f, np.zeros(M.shape[1]) if start is None else start * scale, jac=True, method="L-BFGS-B", options={"maxiter": 2000})
    return res.x / scale, -res.fun


def main():
    g = pd.read_csv(GROUPS, dtype=str)
    groups_2020 = dict(zip(g[g.vintage == "2020"].tract, g[g.vintage == "2020"].group))
    pop, jobs = tract_weights()
    a, b = group_pairs(2016, "2010"), group_pairs(2021, "2020")
    p = a.merge(b, on=["og", "dg"], suffixes=("1", "2"))
    fa, fb = features("_hA", groups_2020, pop, jobs), features("_hB", groups_2020, pop, jobs)
    p = p.merge(fa, on=["og", "dg"]).merge(fb, on=["og", "dg"], suffixes=("1", "2"))
    p["Y"] = p.transit1 + p.transit2
    n1, n2 = p.transit1 + p.car1, p.transit2 + p.car2
    p = p[(p.Y > 0) & (n1 > 0) & (n2 > 0)].copy()
    n1, n2 = p.transit1 + p.car1, p.transit2 + p.car2
    feats = ["ln_ride", "wait_min", "wait_offpeak_weakest_min", "walk_min", "boardings"]
    for f_ in feats:
        p["d_" + f_] = p[f_ + "2"] - p[f_ + "1"]
    print(f"{len(p):,} group pairs in both releases with transit riders and a transit trip on foot in both periods; "
          f"{int(p.transit1.sum()):,} and {int(p.transit2.sum()):,} transit workers; shift in transit share "
          f"{p.transit1.sum() / (p.transit1 + p.car1).sum():.3f} to {p.transit2.sum() / (p.transit2 + p.car2).sum():.3f}")
    desc = p[["d_" + f_ for f_ in feats]].describe().T[["mean", "std", "min", "50%", "max"]]
    print(desc.round(3).to_string())
    desc.round(3).to_csv(HERE / "panel_summary.csv", lineterminator="\n")
    p.to_csv(HERE / "raw" / "panel_pairs.csv", index=False)
    y1, y2 = p.transit1.to_numpy(), p.transit2.to_numpy()
    off = np.log((n2 / n1).to_numpy())
    X = p[["d_" + f_ for f_ in feats]].to_numpy()
    og = pd.factorize(p.og)[0]
    dg = pd.factorize(p.dg)[0]
    rows = []

    def run(name, Xv, groups=None, cols=None):
        coef, ll = fit(y1, y2, off, Xv, groups)
        n = Xv.shape[1]
        rows.append((name, ll, coef[:1 + n], cols or []))
        return coef
    run("shift only", np.zeros((len(p), 0)))
    c1 = run("service changes, common shift", X, None, feats)
    c2 = run("service changes, shift for each destination", X, dg, feats)
    # resample origin groups
    boots = {1: [], 2: []}
    rng = np.random.default_rng(2030)
    ug = np.unique(og)
    by = {u: np.flatnonzero(og == u) for u in ug}
    for k in range(DRAWS):
        pick = rng.choice(ug, len(ug))
        idx = np.concatenate([by[u] for u in pick])
        try:
            boots[1].append(fit(y1[idx], y2[idx], off[idx], X[idx])[0][:1 + X.shape[1]])
            boots[2].append(fit(y1[idx], y2[idx], off[idx], X[idx], dg[idx])[0][:1 + X.shape[1]])
        except Exception as e:
            print("draw failed", e)
        if (k + 1) % 20 == 0:
            print(f"  draw {k + 1}", flush=True)
    out = []
    for name, ll, coef, cols in rows:
        for i, term in enumerate(["shift"] + cols):
            row = {"model": name, "term": term, "coefficient": round(coef[i], 5), "log_likelihood": round(ll, 1), "pairs": len(p)}
            key = 1 if name == "service changes, common shift" else 2 if name.endswith("each destination") else None
            if key and boots[key]:
                bb = np.array(boots[key])
                row["bootstrap_se"] = round(float(bb[:, i].std(ddof=1)), 5)
                row["ci95_low"], row["ci95_high"] = (round(float(x), 5) for x in np.percentile(bb[:, i], [2.5, 97.5]))
            out.append(row)
    pd.DataFrame(out).to_csv(HERE / "panel_results.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(out).to_string(index=False))


if __name__ == "__main__":
    main()
