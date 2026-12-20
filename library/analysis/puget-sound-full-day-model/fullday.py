"""The full-day model: car ownership, commutes and other trips, by transit or car, for every tract, on a weekday.

Run from the repository folder, after accessibility.py, car_ownership.py, commute_by_vehicles.py, noncommute_mode.py and
noncommute_trips.py:

    python library/analysis/puget-sound-full-day-model/fullday.py                 # today's network; writes fullday_base.csv
    python library/analysis/puget-sound-full-day-model/fullday.py --calibrate     # first: set the non-commute calibration constants
    python library/analysis/puget-sound-full-day-model/fullday.py --check         # also the survey check and full-day route boardings

How the pieces fit (the order of PSRC's SoundCast and Train 1980, simplified):
1. Car ownership. Each tract's households and car-and-transit commuters by vehicle group (none, one, two or more) are today's
   (ACS 2020-2024, B25044 and B08141). In a scenario they move by an incremental logit: each group's share is multiplied by
   exp(b x the change in the tract's transit access) and the shares rescaled (accessibility.py, car_ownership.py). b is the
   survey model's, scaled to the census's smaller access effect ("main"); --ownership=high uses the survey's, low none.
   Commuters' groups move with their households'.
2. Commutes. Each observed 2024 commute between tracts (LODES) is split over vehicle groups; the commute model (published pair
   weights, stage 2 refitted by group: commute_by_vehicles.py) gives each group's chance of transit. The morning trip is the
   peak's, the trip home the PM's (in reverse, on foot to transit: park-and-ride return trips are not routed separately).
   Not every commuter goes in every weekday: an attendance factor for transit commuters and one for car commuters
   (fullday_commute_attendance.csv, from --calibrate) scale the trips to the survey's 2023 weighted home-to-work trips between
   tracts by each mode.
3. Other trips. Home-based trips start from the household's tract at each group's weekday rate by purpose and part of the
   day (noncommute_rates.csv); trips that are not home-based are spread over origins by the same size term as destinations.
   For routing, the survey's share of home-based trips that are on the way home is turned round (their mode is chosen on the
   outward trip's times).
   Destinations follow destination_parameters.csv (the transit term's weight kept between 0 and 1); the non-commute mode model
   (noncommute_mode_parameters.csv) splits each trip between car and transit on that part of the day's network, with a
   calibration constant for each part of the day, home-based or not (fullday_calibration.csv, from --calibrate): set so that
   today's predicted transit trips match the survey's 2023 weighted transit trips in the same sample. Every regional model
   calibrates its constants to local totals; the route boardings (--check) are then an independent check.
Writes fullday_<name>.csv (weekday transit and car trips by purpose and part of the day, households by vehicle group) and,
for routing, raw/od_<name>_<part>.csv (not committed). --check adds fullday_check.csv (against the survey's 2023 weighted
trips) and routes each part of the day's transit trips on its network to compare weekday boardings by Metro route with
Metro's counts (fullday_route_check.csv).
"""
import csv
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import accessibility  # noqa: E402

sys.path.insert(0, str(core.MODE))
import log_time_fit as lt  # noqa: E402

ROOT = HERE.parents[2]
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
VEH = core.LIB / "datasets" / "puget-sound-tract-vehicles-available" / "raw" / "vehicles_available_full.csv"
METRO = core.LIB / "datasets" / "king-county-metro-route-ridership" / "metro_route_ridership.csv"
RAW = HERE / "raw"
WINDOWS = {p: f"{a // 60}:{a % 60:02d},{b // 60}:{b % 60:02d}" for p, a, b in core.bt.PERIODS}
CLASS_OF = {"shopping_errands": 0, "meal": 0, "social": 1, "escort": 2, "school": 2, "work_related": 2, "other": 2}
GROUP_COLS = {"none": ["0"], "one": ["1"], "two_or_more": ["2", "3plus"]}


def read_csv(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def base_groups(names):
    v = pd.read_csv(VEH, dtype={"tract": str}).set_index("tract").reindex(names)
    hh = np.column_stack([sum(v[f"households_{c}_vehicles"].fillna(0) for c in GROUP_COLS[g]) for g in core.GROUPS])
    wk = np.column_stack([sum(v[f"drove_alone_{c}_vehicles"].fillna(0) + v[f"carpooled_{c}_vehicles"].fillna(0)
                              + v[f"transit_{c}_vehicles"].fillna(0) for c in GROUP_COLS[g]) for g in core.GROUPS])
    if core.LAND_USE:
        import landuse
        hh, wk = landuse.apply_groups(names, hh, wk)
    return hh, wk


def ownership_shift(names, peak_tag, level):
    """Multipliers on each tract's vehicle-group shares from the change in transit access against today's (1 everywhere for today)."""
    if peak_tag == "_alld" or level == "low":
        return np.ones((len(names), 3))
    p = {(r["alternative"], r["term"]): float(r["coefficient"]) for r in read_csv("car_ownership_parameters.csv")}
    acs = {r["term"]: float(r["coefficient"]) for r in read_csv("car_ownership_acs_check.csv")}
    scale = 1.0 if level == "high" else acs["access_transit"] / p[("no_vehicle", "access_transit")]
    # Against today's network with the same homes and jobs: in a future year, today's network's access is recomputed with its jobs.
    a0 = (accessibility.compute("_alld") if core.LAND_USE else pd.read_csv(HERE / "accessibility.csv", dtype={"tract": str})).set_index("tract").reindex(names)
    a1 = accessibility.compute(peak_tag).set_index("tract").reindex(names)
    dA = (a1.access_transit - a0.access_transit).to_numpy()
    dN = ((a1.access_transit == 0).astype(float) - (a0.access_transit == 0).astype(float)).to_numpy()
    dV = [scale * (p[(alt, "access_transit")] * dA + p[(alt, "no_transit")] * dN) for alt in ("no_vehicle", "one_vehicle")]
    return np.column_stack([np.exp(dV[0]), np.exp(dV[1]), np.ones(len(names))])


def regroup(counts, mult):
    """Counts by group in each tract, moved by the multipliers and rescaled to the same total."""
    tot = counts.sum(axis=1, keepdims=True)
    s = counts * mult
    return np.divide(s, s.sum(axis=1, keepdims=True), out=np.zeros_like(s), where=s.sum(axis=1, keepdims=True) > 0) * tot


def commute(names, peak_tag, workers):
    """Morning commute transit trips by tract pair (summed over vehicle groups), and commuters by mode."""
    mc = lt.mc
    mc.SKIMS = mc.SKIMS.with_name(f"transit_skims{peak_tag}.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name(f"pnr_skims{peak_tag}.csv")
    d = mc.load()
    assert [str(t) for t in d["names"]] == list(names)
    if core.LAND_USE:
        import landuse
        landuse.apply_commute(d)
    pub = {r["term"]: float(r["coefficient"]) for r in lt.csv.DictReader(open(core.MODE / "log_model_parameters.csv", encoding="utf-8"))}
    st2 = {r["term"]: float(r["coefficient"]) for r in read_csv(f"commute_by_vehicles_parameters{core.SUFFIX}.csv")}
    jt = [k for k in st2 if k.startswith("j_")]
    core.add_commute_jurisdictions(d, jt)
    cols = lt.PAIR + lt.HOME + jt + ["park_and_ride_constant"]
    X, ok = lt.lm.design(d, cols)
    theta = np.array([st2.get("constant", pub["constant"])] + [st2[c] if c in st2 else pub[c] for c in cols])
    gamma = {"none": st2["no_vehicle"], "one": st2["one_vehicle"], "two_or_more": 0.0}
    n = len(names)
    oi = d["oi"]
    motor = workers.sum(axis=1)
    lodes = np.bincount(oi, weights=d["w"], minlength=n)  # LODES commuters from each tract (between tracts)
    acs_motor = np.divide(d["car_n"] + d["transit_n"], d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    walk, pnr, total = np.zeros(len(oi)), np.zeros(len(oi)), 0.0
    for k, g in enumerate(core.GROUPS):
        th = theta.copy(); th[0] += gamma[g]
        okg = ok.copy()
        if g == "none":
            okg[1] = False
        share_g = np.divide(workers[:, k], motor, out=np.zeros(n), where=motor > 0)
        people = d["w"] * acs_motor[oi] * share_g[oi]
        sh = lt.mc.option_shares(th, X, okg, 0.0)
        walk += people * sh[0]
        pnr += people * sh[1]
        total += people.sum()
    return d, walk, pnr, total


def calibration():
    f = HERE / f"fullday_calibration{core.SUFFIX}.csv"
    if not f.exists():
        return {}
    return {(r["home_based"], r["period"]): float(r["constant"]) for r in read_csv(f"fullday_calibration{core.SUFFIX}.csv")}


def noncommute(names, feat, period_tags, households, rows_out, od, delta=None):
    b, hh = core.nc_params(), core.household_means()
    delta = calibration() if delta is None else delta
    rates = pd.read_csv(HERE / "noncommute_rates.csv")
    dest = read_csv("destination_parameters.csv")
    km = core.straight_km(feat)
    allowed = km >= core.MIN_KM
    np.fill_diagonal(allowed, False)
    jobs, pop = feat.jobs.to_numpy(), feat.population.to_numpy()
    n = len(names)
    for period in core.PERIODS:
        car = core.car_minutes(names, period)
        lncar = np.log(np.maximum(np.nan_to_num(car, nan=999.0), 1.0))
        tr = core.transit(names, period_tags[period])
        T = np.zeros((n, n))
        for k, g in enumerate(core.GROUPS):
            for p in core.PURPOSES:
                V0 = core.nc_utility(b, feat, car, tr, period, g, p, hh)
                for hb in (True, False):
                    V = V0 + delta.get(("yes" if hb else "no", period), 0.0)
                    pt = np.where(np.isfinite(V), 1 / (1 + np.exp(-np.clip(V, -30, 30))), 0.0)
                    L = np.logaddexp(0.0, V)
                    r = rates[(rates.group == g) & (rates.home_based == ("yes" if hb else "no")) & (rates.purpose == p) & (rates.period == period)]
                    rate = float(r.trips_per_household.sum())
                    home_share = float(r.to_home_share.iloc[0]) if hb and len(r) and "to_home_share" in r else 0.0
                    if rate <= 0:
                        continue
                    c = dest[CLASS_OF[p]] if hb else dest[3]
                    gw, th, aw = float(c["driving_weight"]), min(max(float(c["theta_transit"]), 0.0), 1.0), float(c["population_weight"])
                    size = np.log(jobs + aw * pop + 1e-9)
                    U = np.where(allowed, size[None, :] - gw * lncar + th * L, -np.inf)
                    P = np.exp(U - U.max(axis=1, keepdims=True))
                    P /= P.sum(axis=1, keepdims=True)
                    total = households[:, k].sum() * rate
                    origins = households[:, k] * rate if hb else total * np.exp(size) / np.exp(size).sum()
                    trips = origins[:, None] * P
                    tt = trips * pt
                    T += tt * (1 - home_share) + (tt * home_share).T  # trips on the way home run from the destination to home
                    rows_out.append({"purpose": ("home-based " if hb else "not home-based ") + p, "group": g, "period": period,
                                     "trips": float(trips.sum()), "transit_trips": float(tt.sum())})
        od[period] = od.get(period, 0) + T
        print("  non-commute", period, round(float(T.sum())), flush=True)


def run(name, peak_tag="_alld", period_tags=None, level="main", write_od=True):
    period_tags = period_tags or {p: f"_tp_{p}" for p in core.PERIODS}
    names, feat = core.tracts()
    hh0, wk0 = base_groups(names)
    mult = ownership_shift(names, peak_tag, level)
    hh, wk = regroup(hh0, mult), regroup(wk0, mult)
    rows, od = [], {}
    d, walk, pnr, motor = commute(names, peak_tag, wk)
    att = attendance()
    car_trips = (motor - walk.sum() - pnr.sum()) * att["car"]
    walk, pnr = walk * att["transit"], pnr * att["transit"]
    n = len(names)
    morning = np.zeros((n, n)); morning_pnr = np.zeros((n, n))
    np.add.at(morning, (d["oi"], d["dj"]), walk)
    np.add.at(morning_pnr, (d["oi"], d["dj"]), pnr)
    for purpose, period in (("commute (to work)", "peak"), ("commute (home)", "pm")):
        rows.append({"purpose": purpose, "group": "all", "period": period, "trips": float(car_trips + walk.sum() + pnr.sum()),
                     "transit_trips": float(walk.sum() + pnr.sum())})
    noncommute(names, feat, period_tags, hh, rows, od)
    out = pd.DataFrame(rows)
    for k, g in enumerate(core.GROUPS):
        out = pd.concat([out, pd.DataFrame([{"purpose": "households", "group": g, "period": "", "trips": float(hh[:, k].sum()), "transit_trips": np.nan}])])
    out.round(1).to_csv(HERE / f"fullday_{name}.csv", index=False, lineterminator="\n")
    if write_od:
        RAW.mkdir(exist_ok=True)
        for period in core.PERIODS:
            T = od[period].copy()
            P = np.zeros((n, n))
            if period == "peak":
                T += morning; P = morning_pnr
            if period == "pm":
                T += (morning + morning_pnr).T
            i, j = np.nonzero((T + P) > 0.001)
            pd.DataFrame({"home_tract": np.array(names)[i], "work_tract": np.array(names)[j], "transit_riders": T[i, j].round(4),
                          "pnr_riders": P[i, j].round(4)}).to_csv(RAW / f"od_{name}_{period}.csv", index=False, lineterminator="\n")
    tr = out[out.purpose != "households"]
    print(f"{name}: weekday transit trips {tr.transit_trips.astype(float).sum():,.0f} "
          f"(commute {tr[tr.purpose.str.startswith('commute')].transit_trips.astype(float).sum():,.0f}); "
          f"households with no vehicle {hh[:, 0].sum():,.0f}")
    return out


def survey_home_work():
    t = pd.read_csv(core.LIB / "datasets" / "psrc-household-travel-survey" / "raw" / "trips.csv", low_memory=False,
                    usecols=["survey_year", "travel_dow", "mode_class", "trip_weight", "dest_purpose_cat", "origin_purpose_cat",
                             "origin_tract_2020", "dest_tract_2020"], dtype={"origin_tract_2020": str, "dest_tract_2020": str})
    w = t[t.travel_dow.isin(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]) & (t.survey_year == 2023)]
    hw = ((w.origin_purpose_cat == "Home") & (w.dest_purpose_cat == "Work")) | ((w.origin_purpose_cat == "Work") & (w.dest_purpose_cat == "Home"))
    diff = w.origin_tract_2020.str.replace(r"\.0$", "", regex=True) != w.dest_tract_2020.str.replace(r"\.0$", "", regex=True)
    return {"transit": float(w[hw & diff & (w.mode_class == "Transit")].trip_weight.sum()),
            "car": float(w[hw & diff & w.mode_class.isin(["Drive SOV", "Drive HOV2", "Drive HOV3+"])].trip_weight.sum())}


def attendance():
    f = HERE / f"fullday_commute_attendance{core.SUFFIX}.csv"
    if not f.exists():
        return {"transit": 1.0, "car": 1.0}
    return {r["mode"]: float(r["factor"]) for r in read_csv(f"fullday_commute_attendance{core.SUFFIX}.csv")}


def survey_totals():
    t = pd.read_csv(core.NC / "raw" / "trips_estimation.csv")
    t = t[(t.survey_year == 2023) & t.trip_weight.notna()]
    t["hb"] = np.where((t.origin_purpose_cat == "Home") | (t.dest_purpose_cat == "Home"), "yes", "no")
    return t[t.transit == 1].groupby(["hb", "period"]).trip_weight.sum().to_dict()


def calibrate(iterations=5):
    """Constants for each part of the day, home-based or not, so that today's transit trips match the survey's (2023, weighted)."""
    names, feat = core.tracts()
    hh0, _ = base_groups(names)
    target = survey_totals()
    delta = {k: 0.0 for k in target}
    tags = {p: f"_tp_{p}" for p in core.PERIODS}
    hw = survey_home_work()
    _, wk0 = base_groups(names)
    d, walk, pnr, motor = commute(names, "_alld", wk0)
    model = {"transit": 2 * float(walk.sum() + pnr.sum()), "car": 2 * float(motor - walk.sum() - pnr.sum())}
    pd.DataFrame([{"mode": m, "factor": round(hw[m] / model[m], 4), "survey_2023_home_work_trips": round(hw[m]),
                   "model_trips_if_every_weekday": round(model[m])} for m in ("transit", "car")]).to_csv(
        HERE / f"fullday_commute_attendance{core.SUFFIX}.csv", index=False, lineterminator="\n")
    print("commute attendance:", {m: round(hw[m] / model[m], 3) for m in hw}, flush=True)
    for it in range(iterations):
        rows = []
        noncommute(names, feat, tags, hh0, rows, {}, delta)
        m = pd.DataFrame(rows)
        m["hb"] = np.where(m.purpose.str.startswith("home-based"), "yes", "no")
        got = m.groupby(["hb", "period"]).transit_trips.sum().to_dict()
        for k in delta:
            delta[k] += float(np.log(target[k] / max(got.get(k, 1e-9), 1e-9)))
        print(f"  calibration pass {it + 1}: " + ", ".join(f"{k[0]}/{k[1]} {got.get(k, 0) / target[k]:.3f}" for k in sorted(delta)), flush=True)
    pd.DataFrame([{"home_based": k[0], "period": k[1], "constant": round(v, 4), "survey_transit_trips": round(target[k])}
                  for k, v in sorted(delta.items())]).to_csv(HERE / f"fullday_calibration{core.SUFFIX}.csv", index=False, lineterminator="\n")


def survey_check(out):
    import fit_noncommute as fn  # noqa: F401  (on the path through core)
    t = pd.read_csv(core.NC / "raw" / "trips_estimation.csv")
    t = t[(t.survey_year == 2023) & t.trip_weight.notna()]
    t["hb"] = (t.origin_purpose_cat == "Home") | (t.dest_purpose_cat == "Home")
    rows = []
    m = out[~out.purpose.isin(["households"]) & ~out.purpose.str.startswith("commute")].copy()
    m["hb"] = m.purpose.str.startswith("home-based")
    for period in core.PERIODS + ["all"]:
        for hb in (True, False):
            s = t[(t.hb == hb) & ((t.period == period) | (period == "all"))]
            q = m[(m.hb == hb) & ((m.period == period) | (period == "all"))]
            rows.append({"period": period, "home_based": "yes" if hb else "no",
                         "survey_trips": round(float(s.trip_weight.sum())), "model_trips": round(float(q.trips.astype(float).sum())),
                         "survey_transit_trips": round(float(s[s.transit == 1].trip_weight.sum())),
                         "model_transit_trips": round(float(q.transit_trips.astype(float).sum()))})
    pd.DataFrame(rows).to_csv(HERE / "fullday_check.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(rows).to_string(index=False))


def route_check(name, path_weights="1,1,0"):
    """Route each part of the day's transit trips on that part's network and add up boardings by Metro route. path_weights as
    transit_assign.py --path-weights (WAIT,WALK,BOARDING): 1,1,0 is the quickest path on the clock."""
    total = {}
    for period in core.PERIODS:
        tag = f"_fd_{name}_{period}"
        cmd = [sys.executable, str(TRANSIT / "transit_assign.py"), "--demand", str(RAW / f"od_{name}_{period}.csv"), "--tag", tag]
        if path_weights != "1,1,0":
            cmd += ["--path-weights", path_weights]
        if period != "peak":
            cmd += ["--window", WINDOWS[period]]
        else:
            cmd += ["--window", WINDOWS["peak"]]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[-2000:])
        rt = pd.read_csv(TRANSIT / f"route_totals{tag}.csv", dtype={"route": str})
        for x in rt.itertuples():
            key = (x.agency_feed, x.route)
            total[key] = total.get(key, 0.0) + x.morning_boardings
        for f in (f"route_totals{tag}.csv", f"demand_summary{tag}.csv", f"pnr_lot_use{tag}.csv"):
            (TRANSIT / f).unlink(missing_ok=True)
        print("  routed", period, flush=True)
    metro = pd.read_csv(METRO, dtype={"route": str}).set_index("route").rides_fall_2024
    rows = [{"agency": a, "route": r, "model_weekday_boardings": round(v)} for (a, r), v in total.items()]
    df = pd.DataFrame(rows)
    m = df[df.agency == "king_county_metro"].merge(metro.rename("metro_weekday_rides_fall_2024"), left_on="route", right_index=True)
    rho = m.model_weekday_boardings.rank().corr(m.metro_weekday_rides_fall_2024.rank())
    summary = pd.DataFrame([{"path_weights": path_weights, "boardings_all_routes": round(float(df.model_weekday_boardings.sum())), "routes_matched": len(m), "rank_correlation": round(float(rho), 3),
                             "model_boardings": int(m.model_weekday_boardings.sum()), "metro_rides": int(m.metro_weekday_rides_fall_2024.sum()),
                             "ratio_total": round(float(m.model_weekday_boardings.sum() / m.metro_weekday_rides_fall_2024.sum()), 3),
                             "median_route_ratio": round(float((m.model_weekday_boardings / m.metro_weekday_rides_fall_2024).median()), 3)}])
    suffix = "" if path_weights == "1,1,0" else "_weighted"
    df.sort_values("model_weekday_boardings", ascending=False).to_csv(HERE / f"fullday_routes_{name}{suffix}.csv", index=False, lineterminator="\n")
    f = HERE / "fullday_route_check.csv"
    old = pd.read_csv(f) if f.exists() else pd.DataFrame()
    if len(old) and "path_weights" in old:
        old = old[old.path_weights.astype(str) != path_weights]
    pd.concat([old, summary]).to_csv(f, index=False, lineterminator="\n")
    print(summary.to_string(index=False))


def main():
    a = sys.argv[1:]
    if "--calibrate" in a:
        calibrate()
    out = run("base")
    if "--check" in a:
        survey_check(out)
        route_check("base")
        route_check("base", "1.5,1.5,5")


if __name__ == "__main__":
    main()
