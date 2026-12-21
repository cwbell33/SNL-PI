"""What share of the people who could ride each bus route actually do? Real weekday riders over potential riders, by route.

Run from the repository folder, after route_potential.py (both path settings) and the ridership dataset's fetch.py:

    python library/analysis/puget-sound-bus-route-market-share/market_share.py

Potential riders: every weekday car or transit trip whose best transit path boards the route (raw/potential_weighted.csv; the
clock-only paths, raw/potential.csv, give the other end of the range). Real riders: average weekday riders in each route's
latest period, from the agencies' passenger counters (../../datasets/puget-sound-bus-route-ridership-stb, raw/).
Writes route_market_share.csv, fit.csv and summary.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
LIB = HERE.parents[1]
MAP = LIB / "maps" / "puget-sound-commute-transit-routes"
RIDERS = LIB / "datasets" / "puget-sound-bus-route-ridership-stb" / "raw" / "route_weekday_riders.csv"
AGENCY = {"kcm": "King County Metro", "st": "Sound Transit Express", "ct": "Community Transit"}
CURRENT = {("kcm", "261"), ("st", "261"), ("st", "2610"), ("ct", "2610")}  # spring-summer or October 2026; older counts are left out
# Routes whose path, hours or frequency Metro changed substantially on 29 August 2026 (README, Sources). Their counts are from
# before the change and the timetables from after. Not listed: small changes (routes 8, 45, 62, 65, 75, 101, 102, 113, 150, 240, 256).
CHANGED = {"111", "121", "156", "168", "181", "182", "183", "187", "193", "203", "218", "249", "269", "331"}


def potential(tag):
    p = pd.read_csv(HERE / "raw" / f"potential{tag}.csv", dtype={"route": str})
    feed = {"king_county_metro": "kcm", "community_transit": "ct", "sound_transit": "st"}
    p["a"] = p.agency.map(feed)
    # Sound Transit Express routes are in the feeds of the agencies that run them, numbered 510 to 599
    p.loc[p.route.str.fullmatch(r"5[1-9]\d") & (p.type == 3), "a"] = "st"
    p["route"] = p.route.where(p.a != "ct", p.route.str.replace("Swift ", "").map(lambda r: f"Swift {r.replace(' Line', '')}" if not r[0].isdigit() else r))
    return p[(p.type == 3) & p.a.notna()]


def seattle_share(p):
    stops = pd.read_csv(MAP / "raw" / "stops.csv").drop_duplicates("stop_key").set_index("stop_key")
    pts = pd.read_csv(MAP / "access_points.csv", dtype={"tract": str})
    j = pd.read_csv(LIB / "analysis" / "puget-sound-full-day-model" / "tract_jurisdictions.csv", dtype={"tract": str}).set_index("tract").jurisdiction
    k = np.cos(np.radians(47.6))
    _, i = cKDTree(np.column_stack([pts.lat, pts.lon * k])).query(np.column_stack([stops.lat, stops.lon * k]))
    inside = pd.Series((j.reindex(pts.tract.iloc[i]) == "Seattle").to_numpy(), index=stops.index)
    q = p.assign(s=p.stop.map(inside).fillna(False).astype(float) * p.potential)
    g = q.groupby(["a", "route"])[["s", "potential"]].sum()
    return g.s / g.potential


def main():
    main_, clock = potential("_weighted"), potential("")
    num = [c for c in main_.columns if c.startswith(("potential", "model", "x_"))]
    m = main_.groupby(["a", "route"])[num].sum()
    m["potential_clock"] = clock.groupby(["a", "route"]).potential.sum()
    m["model_clock"] = clock.groupby(["a", "route"]).model_riders.sum()
    m["seattle"] = seattle_share(main_)
    r = pd.read_csv(RIDERS, dtype={"route": str, "period_code": str})
    r = r[r.latest_for_route & np.array([x in CURRENT for x in zip(r.agency, r.period_code)])]
    r = r.rename(columns={"agency": "a"}).set_index(["a", "route"])
    d = m.join(r[["avg_weekday_riders", "period"]], how="inner").rename(columns={"avg_weekday_riders": "real"})
    d["changed"] = [a == "kcm" and x in CHANGED for a, x in d.index]
    d["share"] = d.real / d.potential
    d["share_clock"] = d.real / d.potential_clock
    d["model_share"] = d.model_riders / d.potential
    d["competitive"] = d["potential_3.7x"] / d.potential
    same = d[(~d.changed) & (d.index.get_level_values(0) == "kcm")]
    typical = float((same.real / same.model_riders).median())
    d["against_model"] = d.real / d.model_riders / typical
    fit = []
    for name, x in (("Metro, all matched routes", d.loc[["kcm"]]), ("Metro, routes not changed in August 2026", same)):
        for paths, col in (("waits and walks weighted (main)", "model_riders"), ("clock time only", "model_clock")):
            fit.append([name, paths, len(x), round(x[col].rank().corr(x.real.rank()), 3), round(x[col].sum() / x.real.sum(), 2),
                        round((x[col] / x.real).median(), 2)])
    pd.DataFrame(fit, columns=["routes", "paths", "n", "rank_correlation", "model_over_real_total", "median_route_ratio"]).to_csv(
        HERE / "fit.csv", index=False, lineterminator="\n")
    out = pd.DataFrame({
        "agency": [AGENCY[a] for a, _ in d.index], "route": [x for _, x in d.index], "mostly_seattle": np.where(d.seattle >= .5, "yes", "no"),
        "changed_aug_2026": np.where(d.changed, "yes", "no"), "count_period": d.period.to_numpy(),
        "potential_riders": d.potential.round(-2).astype(int).to_numpy(),
        "share_riding_pct": (100 * d.share).round(1).to_numpy(), "share_riding_pct_clock_paths": (100 * d.share_clock).round(1).to_numpy(),
        "model_share_pct": (100 * d.model_share).round(1).to_numpy(), "riders_against_model": d.against_model.round(2).to_numpy(),
        "competitive_trips_pct": (100 * d.competitive).round(1).to_numpy(),
        "avg_drive_min": (d.x_car_min / d.potential).round(0).to_numpy(), "avg_transit_min": (d.x_transit_min / d.potential).round(0).to_numpy(),
        "avg_wait_min": (d.x_wait_min / d.potential).round(0).to_numpy(), "avg_walk_min": (d.x_walk_min / d.potential).round(0).to_numpy()})
    out.sort_values("share_riding_pct", ascending=False).to_csv(HERE / "route_market_share.csv", index=False, lineterminator="\n")
    rows = []
    for name, x in (("Mostly Seattle routes, Metro", d[(d.seattle >= .5) & (d.index.get_level_values(0) == "kcm")]),
                    ("Other Metro routes", d[(d.seattle < .5) & (d.index.get_level_values(0) == "kcm")]),
                    ("Sound Transit Express", d.loc[["st"]]), ("Community Transit", d.loc[["ct"]])):
        rows.append([name, len(x), round(100 * x.real.sum() / x.potential.sum(), 1), round(100 * x.share.median(), 1),
                     round(100 * x.share.quantile(.25), 1), round(100 * x.share.quantile(.75), 1),
                     round(100 * x.real.sum() / x.potential_clock.sum(), 1), round(100 * x["potential_3.7x"].sum() / x.potential.sum(), 1)])
    s = pd.DataFrame(rows, columns=["group", "routes", "share_all_boardings_pct", "median_route_pct", "lower_quartile_pct",
                                    "upper_quartile_pct", "share_all_boardings_pct_clock_paths", "competitive_trips_pct"])
    s.to_csv(HERE / "summary.csv", index=False, lineterminator="\n")
    d.to_pickle(HERE / "raw" / "table.pkl")
    pd.set_option("display.width", 250)
    print(pd.DataFrame(fit).to_string()); print(s.to_string()); print("typical real/model", round(typical, 2))


if __name__ == "__main__":
    main()
