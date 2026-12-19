"""The full-day model with the jurisdiction dummies kept by jurisdiction_fit.py: refit, calibrate, run, route and check.

Run from the repository folder, after jurisdiction_fit.py:

    python library/analysis/puget-sound-full-day-model/jurisdiction_variant.py

A variant of the published full-day model, under the file suffix "_j" (the published files are left alone):
1. fit: the commute model by vehicle group (commute_by_vehicles.py) with the commute dummies kept, as home-tract terms in its
   stage 2, and the non-commute mode model (noncommute_mode.py) with the non-commute dummies kept, at the trip's origin tract;
2. calibrate: the commute attendance factors and the part-of-day constants, so today's totals still match the 2023 survey
   (fullday.calibrate);
3. run: the base day (fullday.run("base_j"));
4. route: each part of the day's trips on the transit network (tag _fd_base_j), then link_station_check.py --tag _fd_base_j
   and the Metro route ranking.
Writes the _j parameter, fit and calibration files, fullday_base_j.csv, fullday_link_stations_j.csv and
jurisdiction_variant_check.csv (the published model's checks beside the variant's).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library/maps/puget-sound-commute-transit-routes"
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import fullday  # noqa: E402
import commute_by_vehicles as cbv  # noqa: E402
import noncommute_mode as nm  # noqa: E402
from jurisdiction_fit import groups  # noqa: E402

lt = cbv.lt
SUFFIX = "_j"


def kept():
    f = pd.read_csv(HERE / "jurisdiction_fit.csv")
    k = f[f.kept.astype(str) == "True"]
    return list(k[k.model.str.startswith("commute")].jurisdiction), list(k[k.model.str.startswith("non-commute")].jurisdiction)


def activate():
    """Point the full-day code at the variant: suffixed files, the commute dummies as home terms, the non-commute dummies in the
    utility of every trip from a tract."""
    j, names, col = groups()
    kc, kn = kept()
    core.SUFFIX = cbv.SUFFIX = nm.SUFFIX = SUFFIX
    ccols = [col[g] for g in kc]
    if not set(ccols) <= set(lt.HOME):
        lt.HOME = lt.HOME + ccols
    load0 = lt.mc.load

    def load():
        d = load0()
        tr = np.array([str(t) for t in d["names"]])[d["oi"]]
        for g in kc:
            x = (j.reindex(tr).to_numpy() == g).astype(float)
            d[col[g]], d["pnr_" + col[g]] = x, x
        return d
    if not getattr(lt.mc.load, "_variant", False):
        load._variant = True
        lt.mc.load = load
    ncols = [col[g] for g in kn]
    nm.COLS = [c for c in nm.COLS if c not in ncols] + ncols
    prep0 = nm.prepare

    def prepare():
        t = prep0()
        og = t.origin_tract_2020.map(j)
        for g in kn:
            t[col[g]] = (og == g).astype(float)
        return t
    if not getattr(nm.prepare, "_variant", False):
        prepare._variant = True
        nm.prepare = prepare
    util0 = core.nc_utility
    tracts, _ = core.tracts()
    origin = np.zeros(len(tracts))

    def nc_utility(b, feat, car, tr, period, group, purpose, hh):
        add = sum(b.get(col[g], 0.0) * (j.reindex(tracts).to_numpy() == g) for g in kn) if kn else origin
        return util0(b, feat, car, tr, period, group, purpose, hh) + np.asarray(add, float)[:, None]
    if not getattr(core.nc_utility, "_variant", False):
        nc_utility._variant = True
        core.nc_utility = nc_utility
    return kc, kn


def route(name):
    tag0 = f"_fd_{name}"
    metro = []
    for period in core.PERIODS:
        tag = f"{tag0}_{period}"
        cmd = [sys.executable, str(TRANSIT / "transit_assign.py"), "--demand", str(fullday.RAW / f"od_{name}_{period}.csv"), "--tag", tag,
               "--window", fullday.WINDOWS[period]]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[-2000:])
        rt = pd.read_csv(TRANSIT / f"route_totals{tag}.csv", dtype={"route": str})
        metro.append(rt[["agency_feed", "route", "morning_boardings"]])
        for f in (f"route_totals{tag}.csv", f"demand_summary{tag}.csv", f"pnr_lot_use{tag}.csv"):
            (TRANSIT / f).unlink(missing_ok=True)
        print("  routed", period, flush=True)
    return pd.concat(metro).groupby(["agency_feed", "route"]).morning_boardings.sum()


def metro_rank(totals, base_routes):
    obs = pd.read_csv(fullday.METRO, dtype={"route": str}).set_index("route").rides_fall_2024
    m = totals.loc["king_county_metro"].reindex(base_routes).to_frame("model").join(obs, how="inner")
    return float(m.model.rank().corr(m.rides_fall_2024.rank())), float(m.model.sum() / m.rides_fall_2024.sum())


def main():
    kc, kn = activate()
    print(f"commute dummies {len(kc)}, non-commute dummies {len(kn)}", flush=True)
    if "--skip-fit" not in sys.argv:
        nm.main()
        cbv.main()
    if "--skip-calibrate" not in sys.argv:
        fullday.calibrate()
    out = fullday.run("base_j")
    totals = route("base_j")
    r = subprocess.run([sys.executable, str(HERE / "link_station_check.py"), "--tag", "_fd_base_j"], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout[:1500], r.stderr[-1500:])
    base = pd.read_csv(HERE / "fullday_routes_base.csv", dtype={"route": str})
    base_routes = base[base.agency == "king_county_metro"].route
    rho, ratio = metro_rank(totals, base_routes)
    st0 = pd.read_csv(HERE / "fullday_link_stations.csv").set_index("station")
    st1 = pd.read_csv(HERE / "fullday_link_stations_j.csv").set_index("station")
    rows = []
    for label, s in (("published", st0), ("jurisdiction dummies", st1)):
        x = s.drop("SeaTac/Airport", errors="ignore")
        mdl, cnt = x.model_weekday_boardings, x.sound_transit_average_weekday_boardings
        sc = mdl * cnt.sum() / mdl.sum()
        rows.append({"model": label, "link_weekday_boardings": round(float(s.model_weekday_boardings.sum())),
                     "station_shape_error_no_airport": round(float(np.mean(np.abs(np.log(np.maximum(sc, 1) / cnt)))), 3),
                     "station_rank_correlation_no_airport": round(float(mdl.rank().corr(cnt.rank())), 3)})
    b0 = base[base.agency == "king_county_metro"].set_index("route").model_weekday_boardings
    obs = pd.read_csv(fullday.METRO, dtype={"route": str}).set_index("route").rides_fall_2024
    m0 = b0.to_frame("model").join(obs, how="inner")
    rows[0]["metro_rank_correlation"] = round(float(m0.model.rank().corr(m0.rides_fall_2024.rank())), 3)
    rows[0]["metro_ratio"] = round(float(m0.model.sum() / m0.rides_fall_2024.sum()), 3)
    rows[1]["metro_rank_correlation"], rows[1]["metro_ratio"] = round(rho, 3), round(ratio, 3)
    for lab in ("Lynnwood City Center", "Mercer Island", "South Bellevue", "Capitol Hill", "U District", "Westlake/Seattle"):
        rows[0][f"ratio_{lab}"] = round(float(st0.loc[lab, "ratio"]), 2)
        rows[1][f"ratio_{lab}"] = round(float(st1.loc[lab, "ratio"]), 2)
    pd.DataFrame(rows).to_csv(HERE / "jurisdiction_variant_check.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(rows).T.to_string())


if __name__ == "__main__":
    main()
