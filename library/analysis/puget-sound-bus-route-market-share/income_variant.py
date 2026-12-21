"""Put neighborhood income, and the right number of downtown trips, into the full-day model's non-commute trips.

The full-day model estimates how a household's income changes its choice of transit, but its forecasts give every household with
the same number of vehicles the region's average income, wherever it lives. This variant:
1. refits the non-commute mode model (same trips, same terms) with two terms added for home-based trips: the home tract's
   percentages of households under $50,000 and at $150,000 or more, the commute model's own income terms;
2. gives each tract's households an income group from a regression on the survey's households (vehicles and those two tract
   percentages), in place of the regional average;
3. scales how strongly four parts of Seattle draw trips, so their shares of trip ends match the weighted survey. The published
   destination model was fitted without the survey's weights, and the survey over-samples central Seattle: it sends about three
   times too many non-commute trips downtown and to South Lake Union;
4. resets the calibration constants, by part of the day, so transit trips still match the survey's 2023 totals.
It also tests, without adopting it, a term for trips with an end in South Lake Union, Queen Anne or Eastlake, where bus counts
are far below the model. The published full-day model and its files are left alone.

    python library/analysis/puget-sound-bus-route-market-share/income_variant.py

Writes income_model_fit.csv, income_model_parameters.csv, income_by_vehicles.csv, destination_pull.csv and
income_calibration.csv. Bus ridership is not used in any step, so it stays an independent check. trip_tables.py
--income then uses them.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
FD = HERE.parent / "puget-sound-full-day-model"
sys.path.insert(0, str(FD))
import core  # noqa: E402

INC = core.LIB / "datasets" / "puget-sound-tract-household-income-size" / "household_income_size.csv"
TERMS = ["home_under_50k", "home_from_150k"]
GROUPS = core.GROUPS


def tract_shares():
    d = pd.read_csv(INC, dtype={"tract": str}).set_index("tract")[["pct_households_under_50k", "pct_households_150k_or_more"]]
    d = d.apply(pd.to_numeric, errors="coerce")
    d.columns = TERMS
    return (d.fillna(d.median()) - d.median()) / 10  # tens of percentage points from the median tract


def params():
    return pd.read_csv(HERE / "income_model_parameters.csv").set_index("term").coefficient.to_dict()


def calibration():
    c = pd.read_csv(HERE / "income_calibration.csv")
    return {(r.home_based, r.period): r.constant for r in c.itertuples()}


def income_groups(names):
    """Average income group of each tract's households in each vehicle group (tracts x 3)."""
    c = pd.read_csv(HERE / "income_by_vehicles.csv").set_index("term").coefficient
    s = tract_shares().reindex(names).to_numpy()
    base = np.column_stack([np.full(len(names), c[g]) for g in GROUPS])
    return np.clip(base + (s @ c[TERMS].to_numpy())[:, None], 1, 6)


def home_terms(names, b, means):
    """Added to a home-based trip's transit utility, by home tract and vehicle group: the tract terms, and the household income
    term at the tract's own income group in place of the region's average that core.nc_utility used."""
    s = tract_shares().reindex(names).to_numpy() @ np.array([b[t] for t in TERMS])
    g = income_groups(names)
    return np.column_stack([s + b["income_group"] * (g[:, k] - means[x]["income_group"]) for k, x in enumerate(GROUPS)])


DISTRICTS = {"Downtown and South Lake Union": {"Downtown", "South Lake Union and Denny"}, "Queen Anne, Belltown and Eastlake": {"Queen Anne and Belltown", "Eastlake"},
             "Capitol Hill and First Hill": {"Capitol Hill and First Hill"}, "Rest of Seattle": None}


def district(feat):
    import diagnose
    out = []
    for la, lo in zip(feat.lat, feat.lon):
        a = diagnose.area(la, lo)
        out.append("Rest of region" if a == "Elsewhere" else next((d for d, x in DISTRICTS.items() if x and a in x), "Rest of Seattle"))
    return np.array(out)


def pulls(feat):
    c = pd.read_csv(HERE / "destination_pull.csv").set_index("district").ln_pull
    return pd.Series(district(feat)).map(c).fillna(0.0).to_numpy()


def survey_ends(names, d):
    """Weighted share of trip ends other than the traveller's home, by district, all survey years, with household-bootstrap intervals."""
    s = pd.read_csv(core.NC / "raw" / "trips_estimation.csv", dtype={"origin_tract_2020": str, "dest_tract_2020": str, "household_id": str})
    s = s[s.trip_weight > 0]
    at = dict(zip(names, d))
    hb = (s.origin_purpose_cat == "Home") | (s.dest_purpose_cat == "Home")
    e = pd.concat([pd.DataFrame({"d": s[c].map(at), "w": s.trip_weight, "hh": s.household_id})[~hb | (s[p] != "Home")]
                   for c, p in (("origin_tract_2020", "origin_purpose_cat"), ("dest_tract_2020", "dest_purpose_cat"))]).dropna()
    t = e.pivot_table(index="hh", columns="d", values="w", aggfunc="sum", fill_value=0)
    rng, x = np.random.default_rng(2031), t.to_numpy()
    b = np.array([(lambda y: y.sum(0) / y.sum())(x[rng.integers(0, len(x), len(x))]) for _ in range(300)])
    return pd.DataFrame({"survey": x.sum(0) / x.sum(), "low": np.percentile(b, 2.5, axis=0), "high": np.percentile(b, 97.5, axis=0)}, index=t.columns)


def ends_part(job):
    import trip_tables as tt
    period, pull, delta = job
    return tt.noncommute(period, income=True, delta=delta, pull=pull)[6]


def calibrate_pull(ex):
    import fullday as fd
    names, feat = core.tracts()
    d = district(feat)
    target = survey_ends(names, d)
    k, first = pd.Series(0.0, index=DISTRICTS), None
    for _ in range(5):
        pull = pd.Series(d).map(k).fillna(0.0).to_numpy()
        ends = sum(ex.map(ends_part, [(p, pull, fd.calibration()) for p in core.PERIODS]))
        got = pd.Series(ends).groupby(d).sum() / ends.sum()
        first = got if first is None else first
        last, used = got, k.copy()
        k += np.log((target.survey / target.survey["Rest of region"]) / (got / got["Rest of region"])).reindex(k.index)
    t = target.assign(model_before=first, model_after=last)
    t = (100 * t).round(2).add_suffix("_pct_of_ends")
    t.insert(0, "ln_pull", used.reindex(t.index).fillna(0.0).round(4))
    t.rename_axis("district").to_csv(HERE / "destination_pull.csv", lineterminator="\n")
    print(t.to_string())


def fit():
    import noncommute_mode as nm
    fn = nm.fn
    t = nm.prepare()
    shares = tract_shares()
    home = np.where(t.origin_purpose_cat == "Home", t.origin_tract_2020, np.where(t.dest_purpose_cat == "Home", t.dest_tract_2020, None))
    for k in TERMS:
        t[k] = pd.Series(home).map(shares[k]).fillna(0.0).to_numpy()
    box = pd.read_csv(core.LIB / "datasets" / "puget-sound-commute-flows-lodes" / "tracts.csv", dtype={"tract": str})
    box = box[box.year == 2024]
    near = set(box[box.lat.between(47.6165, 47.645) & (box.lon < -122.318) & (box.lon > -122.40)].tract)
    t["core"] = (t.origin_tract_2020.isin(near) | t.dest_tract_2020.isin(near)).astype(float)
    models = [fn.fit(t, nm.COLS, "published terms"), fn.fit(t, nm.COLS + TERMS, "with home-tract income"),
              fn.fit(t, nm.COLS + TERMS + ["core"], "with South Lake Union, Queen Anne and Eastlake too (test only)")]
    out = []
    for m in models:
        for r in fn.rows_of(m):
            if r["term"] in TERMS + ["income_group", "core", "ln_ride", "wait_peak", "wait_other"]:
                out.append({"model": m["name"], "term": r["term"], "coefficient": r["coefficient"], "robust_se": r["robust_se"], "z": r["z"],
                            "log_likelihood": round(m["ll"], 1), "trips": r["trips"], "trips_in_core": int(t.core.sum())})
    pd.DataFrame(out).to_csv(HERE / "income_model_fit.csv", index=False, lineterminator="\n")
    pd.DataFrame([{k: r[k] for k in ("term", "coefficient", "robust_se")} for r in fn.rows_of(models[1])]).to_csv(
        HERE / "income_model_parameters.csv", index=False, lineterminator="\n")
    h = t.drop_duplicates("household_id")
    h = h[(h.income_missing == 0)]
    ht = pd.Series(home, index=t.index).groupby(t.household_id).first()  # a household's home tract, from its home-based trips
    h = h.assign(home=h.household_id.map(ht)).dropna(subset=["home"])
    X = np.column_stack([(h.no_vehicle == 1), (h.one_vehicle == 1), (h.no_vehicle + h.one_vehicle == 0)] + [h.home.map(shares[k]).fillna(0) for k in TERMS]).astype(float)
    c, *_ = np.linalg.lstsq(X, h.income_group.to_numpy(float), rcond=None)
    pd.DataFrame({"term": GROUPS + TERMS, "coefficient": c.round(4), "households": len(h)}).to_csv(HERE / "income_by_vehicles.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(out).to_string(index=False)); print(pd.read_csv(HERE / "income_by_vehicles.csv").to_string(index=False))


def calibrate_part(period):
    import trip_tables as tt
    import fullday as fd
    target = fd.survey_totals()
    delta = {(hb, period): fd.calibration().get((hb, period), 0.0) for hb in ("yes", "no")}
    for _ in range(6):
        got = tt.noncommute(period, income=True, delta=delta)[2]
        for hb in ("yes", "no"):
            delta[(hb, period)] += float(np.log(target[(hb, period)] / got[hb]))
    got = tt.noncommute(period, income=True, delta=delta)[2]
    return [[hb, period, round(delta[(hb, period)], 4), round(target[(hb, period)]), round(got[hb])] for hb in ("yes", "no")]


def main():
    fit()
    with ProcessPoolExecutor(6) as ex:
        calibrate_pull(ex)
        rows = sum(ex.map(calibrate_part, core.PERIODS), [])
    d = pd.DataFrame(rows, columns=["home_based", "period", "constant", "survey_transit_trips", "model_transit_trips"])
    d.to_csv(HERE / "income_calibration.csv", index=False, lineterminator="\n")
    print(d.to_string(index=False))


if __name__ == "__main__":
    main()
