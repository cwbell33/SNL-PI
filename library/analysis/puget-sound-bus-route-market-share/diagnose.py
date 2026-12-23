"""Why do some busy routes carry fewer riders than the model expects? Checks on the C Line, 40, 70 and H Line, against all Metro routes.

Run from the repository folder, after market_share.py:

    python library/analysis/puget-sound-bus-route-market-share/diagnose.py

Writes:
- area_fit.csv: real against modelled weekday boardings at the stops in each part of Seattle, all Metro routes together, so
  that riders choosing one route over another on the same street cancel out;
- gap_regression.csv: ln(real / modelled riders) by route on the income around its stops, transfers, commutes, lateness,
  the share of boardings in South Lake Union, Queen Anne and Eastlake, and ridership against fall 2019 (robust errors);
- route_diagnosis.csv: the checks side by side for ten busy routes;
- count_check.csv: each route's stop-by-stop boardings summed, against its stated riders and the period before.
"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import market_share as ms

HERE, LIB, MAP = ms.HERE, ms.LIB, ms.MAP
STB = ms.RIDERS.parent
RAPID = {str(671 + i): f"{c} Line" for i, c in enumerate("ABCDEFGH")}
CORE = {"South Lake Union and Denny", "Queen Anne and Belltown", "Eastlake"}
BEFORE = {"H Line": "120"}  # the route it replaced
SHOW = ["C Line", "40", "70", "H Line", "D Line", "E Line", "62", "G Line", "7", "36"]


def area(la, lo):
    """Rough parts of Seattle, drawn by us as boxes (first match wins)."""
    boxes = [("Downtown", 47.598, 47.6165, -122.345, -122.327), ("South Lake Union and Denny", 47.6165, 47.632, -122.345, -122.326),
             ("U District", 47.647, 47.668, -122.322, -122.300), ("Capitol Hill and First Hill", 47.606, 47.632, -122.327, -122.305),
             ("Queen Anne and Belltown", 47.6165, 47.645, -122.43, -122.345), ("Magnolia and Interbay", 47.63, 47.66, -122.43, -122.365),
             ("Ballard", 47.655, 47.70, -122.43, -122.355), ("Eastlake", 47.632, 47.645, -122.345, -122.318),
             ("Fremont, Wallingford and Green Lake", 47.645, 47.70, -122.355, -122.322), ("North Seattle", 47.70, 47.734, -122.43, -122.28),
             ("Northeast Seattle", 47.668, 47.70, -122.322, -122.24), ("West Seattle", 47.495, 47.598, -122.43, -122.35),
             ("Southeast Seattle", 47.50, 47.598, -122.32, -122.24)]
    return next((n for n, a, b, c, d in boxes if a <= la < b and c <= lo < d), "Elsewhere")


def ols(y, X, names, label):
    Z = np.column_stack([np.ones(len(y)), X])
    inv = np.linalg.inv(Z.T @ Z)
    b = inv @ Z.T @ y
    e = y - Z @ b
    V = inv @ (Z.T * e ** 2) @ Z @ inv * len(y) / (len(y) - Z.shape[1])
    r2 = 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return b, [[label, n, round(c, 3), round(s, 3), round(c / s, 1), len(y), round(r2, 2)] for n, c, s in zip(["constant"] + names, b, np.sqrt(np.diag(V)))]


def main():
    real = pd.concat([pd.read_csv(f).assign(route=RAPID.get(Path(f).stem.split("_")[1], Path(f).stem.split("_")[1]))
                      for f in glob.glob(str(STB / "stops" / "kcm_*_261.csv"))])
    m = ms.potential("_weighted")
    m = m[m.a == "kcm"].copy()
    m["sid"] = m.stop.str.split(":").str[1].astype(int)
    st = pd.read_csv(MAP / "raw" / "stops.csv")
    st = st[st.stop_key.str.startswith("king_county_metro:")].copy()
    st["sid"] = st.stop_key.str.split(":").str[1].astype(int)
    pts = pd.read_csv(MAP / "access_points.csv", dtype={"tract": str})
    k = np.cos(np.radians(47.6))
    _, i = cKDTree(np.column_stack([pts.lat, pts.lon * k])).query(np.column_stack([st.lat, st.lon * k]))
    st["tract"] = pts.tract.iloc[i].to_numpy()
    st["area"] = [area(a, b) for a, b in zip(st.lat, st.lon)]
    st = st.set_index("sid")
    inc = pd.read_csv(LIB / "datasets" / "puget-sound-tract-household-income-size" / "household_income_size.csv", dtype={"tract": str})
    inc = pd.to_numeric(inc.set_index("tract").median_household_income, errors="coerce") / 1e4
    m["area"], m["income"] = m.sid.map(st.area), m.sid.map(st.tract).map(inc)
    real["area"] = real.stopId.map(st.area)

    a = pd.DataFrame({"real": real.groupby("area").dailyBoardings.sum(), "model": m.groupby("area").model_riders.sum()})
    a["real_over_model"] = (a.real / a.model).round(2)
    a["modelled_commute_pct"] = (100 * m.groupby("area").commute_riders.sum() / a.model).round(0)
    a.drop(columns=["real", "model"]).sort_values("real_over_model").to_csv(HERE / "area_fit.csv", lineterminator="\n")

    q = m.groupby("route")[["potential", "model_riders", "model_first", "commute_riders", "x_transit_min", "x_car_min"]].sum()
    r = pd.read_csv(ms.RIDERS, dtype={"route": str, "period_code": str})
    r = r[r.agency == "kcm"].pivot_table(index="route", columns="period_code", values="avg_weekday_riders")
    q["real"] = r["261"]
    known = m.dropna(subset=["income"])
    q["income"] = (known.income * known.model_riders).groupby(known.route).sum() / known.groupby("route").model_riders.sum()
    q["transfers"] = 100 * (1 - q.model_first / q.model_riders)
    q["commutes"] = 100 * q.commute_riders / q.model_riders
    q["core"] = 100 * m[m.area.isin(CORE)].groupby("route").model_riders.sum().reindex(q.index).fillna(0) / q.model_riders
    q["late"] = pd.read_csv(LIB / "datasets" / "king-county-metro-route-ridership" / "metro_route_reliability.csv").set_index("route").weekday_pct_late
    h = pd.read_csv(LIB / "datasets" / "king-county-metro-route-ridership" / "metro_route_history.csv", dtype={"route": str})
    h = h[h.period == "fall 2019"].groupby("route").weekday_rides.max()
    q["fall_2019"] = [h.get(BEFORE.get(x, x), np.nan) for x in q.index]
    q["against_2019"] = q.real / q.fall_2019
    z = q[(q.real > 500) & ~q.index.isin(ms.CHANGED)]
    y = lambda d: np.log(d.real / d.model_riders).to_numpy()
    out = []
    f1 = ["income", "transfers", "commutes", "late", "core"]
    d1 = z.dropna(subset=f1)
    b, rows = ols(y(d1), d1[f1].to_numpy(), f1, "places and service")
    out += rows
    q["left_over"] = np.exp(np.log(q.real / q.model_riders) - b[0] - q[f1].to_numpy() @ b[1:])  # 1.0: as routes in such places do
    d2 = z[(z.fall_2019 > 500)].dropna(subset=["against_2019", "income"])
    d2 = d2[d2.against_2019.between(.3, 1.7)]  # leaves out routes restructured beyond comparison
    out += ols(y(d2), np.log(d2[["against_2019"]]).to_numpy(), ["ln riders against fall 2019"], "recovery only")[1]
    out += ols(y(d2), np.column_stack([np.log(d2.against_2019), d2.income, d2.core]), ["ln riders against fall 2019", "income", "core"], "recovery and places")[1]
    pd.DataFrame(out, columns=["model", "term", "coefficient", "robust_se", "t", "routes", "r_squared"]).to_csv(HERE / "gap_regression.csv", index=False, lineterminator="\n")

    typical = float((z.real / z.model_riders).median())
    load = real.groupby("route").departingLoad.max()
    am, pm = (real[real.timeOfDay == t].groupby("route").dailyBoardings.sum() for t in ("AM", "PM"))
    mam = m[m.period.isin(["early", "peak"])].groupby("route").model_riders.sum()
    s = q.loc[SHOW]
    pd.DataFrame({"riders_against_model": (s.real / s.model_riders / typical).round(2), "after_income_place_and_service": s.left_over.round(2),
                  "riders_against_fall_2019": s.against_2019.round(2),
                  "am_riders_against_model": (am / mam / typical).reindex(SHOW).round(2), "income_around_stops": (s.income * 1e4).round(-3).astype(int),
                  "boardings_in_slu_queen_anne_eastlake_pct": s.core.round(0), "late_pct_2024": s.late,
                  "highest_average_load_per_trip": load.reindex(SHOW).round(0),
                  "potential_trip_transit_min": (s.x_transit_min / s.potential).round(0), "potential_trip_drive_min": (s.x_car_min / s.potential).round(0)}
                 ).to_csv(HERE / "route_diagnosis.csv", lineterminator="\n")
    c = pd.DataFrame({"stops_over_stated": (real.groupby("route").dailyBoardings.sum() / r["261"]).round(2), "against_period_before": (r["261"] / r["253"]).round(2)})
    c.dropna(how="all").to_csv(HERE / "count_check.csv", lineterminator="\n")
    for f in ("area_fit", "gap_regression", "route_diagnosis"):
        print(pd.read_csv(HERE / f"{f}.csv").to_string(index=False), "\n")
    print(c.describe().round(2).to_string(), "\n", c[(c.against_period_before > 1.5) | (c.against_period_before < .67) | (c.stops_over_stated.sub(1).abs() > .05)].to_string())
    print("typical", round(typical, 3))


if __name__ == "__main__":
    main()
