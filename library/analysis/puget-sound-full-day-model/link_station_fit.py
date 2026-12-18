"""Test station-type terms in route choice against Link station counts and Metro route counts.

Run from the repository folder, after link_station_types.py and the base full-day run (its OD files in raw/):

    python library/analysis/puget-sound-full-day-model/link_station_fit.py            # the grid (about 15 minutes)
    python library/analysis/puget-sound-full-day-model/link_station_fit.py --report   # only re-read the saved grid

Route choice in the base model takes each rider's quickest path, a light rail boarding costing its wait like any other. Here a
light rail boarding at an urban station costs URBAN minutes more (negative: fewer, never below zero) and at a park-and-ride
station PNR minutes more (transit_assign.py --station-minutes). The airport is left out of every comparison: its shortfall is
air travellers, whom the model does not have. For each pair of values on the grid, the full-day base trips are routed for all
six parts of the day and compared with:
- Sound Transit's average weekday boardings at 38 stations, October 2026: the shape of the pattern (mean absolute log of the
  model-to-count ratio, after scaling the model's total to the counts), the rank correlation and the total;
- King County Metro's fall 2024 weekday rides by route: the rank correlation, as fullday.route_check computes it.
The pair with the smallest shape error is the fit. To test it on stations it was not fitted to, the stations are split into two
halves (alternately by count); the pair that fits one half best is scored on the other, and the reverse.
Writes link_station_fit_grid.csv (every pair) and link_station_fit_stations.csv (each station, base and fitted).
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library/maps/puget-sound-commute-transit-routes"
RAW = HERE / "raw"
sys.path.insert(0, str(HERE))
import fullday  # noqa: E402
from link_station_check import RENAME, ST, MONTH, PERIODS  # noqa: E402

URBAN = [0, -1, -2, -3, -4, -6]
PNR = [0, 2, 4, 6, 9, 12]
LINK = {"sound_transit:100479", "sound_transit:2LINE"}
AIRPORT = "SeaTac/Airport"


def run_pair(pair):
    u, p = pair
    tag0 = f"_sf_u{-u}_p{p}"
    types = pd.read_csv(HERE / "link_station_types.csv")
    sm = RAW / f"station_minutes{tag0}.csv"
    types.assign(stop_name=types.station, minutes=types.type.map({"urban": u, "park-and-ride": p}).fillna(0.0))[
        ["stop_name", "minutes"]].to_csv(sm, index=False)
    stops, metro = [], []
    for period in PERIODS:
        tag = f"{tag0}_{period}"
        cmd = [sys.executable, str(TRANSIT / "transit_assign.py"), "--demand", str(RAW / f"od_base_{period}.csv"), "--tag", tag,
               "--window", fullday.WINDOWS[period], "--station-minutes", str(sm)]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[-2000:])
        sb = pd.read_csv(TRANSIT / "raw" / f"stop_boardings{tag}.csv")
        stops.append(sb[sb.route_key.isin(LINK)])
        rt = pd.read_csv(TRANSIT / f"route_totals{tag}.csv", dtype={"route": str})
        metro.append(rt[rt.agency_feed == "king_county_metro"][["route", "morning_boardings"]])
        for f in (TRANSIT / f"route_totals{tag}.csv", TRANSIT / f"demand_summary{tag}.csv", TRANSIT / f"pnr_lot_use{tag}.csv",
                  TRANSIT / "raw" / f"stop_boardings{tag}.csv", TRANSIT / "raw" / f"ride_loads{tag}.csv"):
            f.unlink(missing_ok=True)
    sm.unlink(missing_ok=True)
    s = pd.concat(stops)
    s = s.assign(station=s.stop_name.replace(RENAME)).groupby("station").boardings.sum()
    m = pd.concat(metro).groupby("route").morning_boardings.sum()
    return u, p, s, m


def scores(model, counts, stations):
    x, c = model.reindex(stations).fillna(0.0), counts.reindex(stations)
    scaled = x * c.sum() / x.sum()
    return {"shape_error": float(np.mean(np.abs(np.log(np.maximum(scaled, 1) / c)))),
            "rank_correlation": float(x.rank().corr(c.rank())), "total_ratio": float(x.sum() / c.sum())}


def main():
    st = pd.read_csv(ST)
    counts = st[(st.year == MONTH[0]) & (st.month == MONTH[1])].set_index("station").average_weekday_boardings
    counts = counts.drop(AIRPORT)
    metro_obs = pd.read_csv(fullday.METRO, dtype={"route": str}).set_index("route").rides_fall_2024
    store = RAW / "link_station_fit_runs.pkl"
    if "--report" in sys.argv:
        runs = pd.read_pickle(store)
    else:
        pairs = [(u, p) for u in URBAN for p in PNR]
        with ProcessPoolExecutor(max_workers=6) as ex:
            runs = list(ex.map(run_pair, pairs))
        pd.to_pickle(runs, store)
    order = counts.sort_values(ascending=False).index
    halves = [list(order[0::2]), list(order[1::2])]
    rows, by_pair = [], {}
    for u, p, s, m in runs:
        by_pair[(u, p)] = s
        sc = scores(s, counts, list(counts.index))
        mm = m.to_frame("model").join(metro_obs, how="inner")
        rows.append({"urban_minutes": u, "pnr_minutes": p, **{k: round(v, 4) for k, v in sc.items()},
                     "half_a_shape_error": round(scores(s, counts, halves[0])["shape_error"], 4),
                     "half_b_shape_error": round(scores(s, counts, halves[1])["shape_error"], 4),
                     "metro_rank_correlation": round(float(mm.model.rank().corr(mm.rides_fall_2024.rank())), 3),
                     "link_weekday_boardings": round(float(s.sum()))})
    g = pd.DataFrame(rows).sort_values(["urban_minutes", "pnr_minutes"], ascending=[False, True])
    g.to_csv(HERE / "link_station_fit_grid.csv", index=False, lineterminator="\n")
    base = g[(g.urban_minutes == 0) & (g.pnr_minutes == 0)].iloc[0]
    best = g.sort_values("shape_error").iloc[0]
    a = g.sort_values("half_a_shape_error").iloc[0]
    b = g.sort_values("half_b_shape_error").iloc[0]
    print(g.to_string(index=False))
    print(f"\nbase: shape error {base.shape_error:.3f}, rank {base.rank_correlation:.3f}, Metro rank {base.metro_rank_correlation}")
    print(f"fit: urban {best.urban_minutes}, park-and-ride {best.pnr_minutes}: shape error {best.shape_error:.3f}, "
          f"rank {best.rank_correlation:.3f}, total ratio {best.total_ratio:.3f}, Metro rank {best.metro_rank_correlation}")
    print(f"held out: fitted on half A ({a.urban_minutes}, {a.pnr_minutes}) -> half B error {a.half_b_shape_error:.3f} "
          f"(base {base.half_b_shape_error:.3f}); fitted on half B ({b.urban_minutes}, {b.pnr_minutes}) -> half A error "
          f"{b.half_a_shape_error:.3f} (base {base.half_a_shape_error:.3f})")
    types = pd.read_csv(HERE / "link_station_types.csv").assign(station=lambda d: d.station.replace(RENAME)).set_index("station").type
    out = pd.DataFrame({"type": types, "sound_transit_october_2026": counts,
                        "model_base": by_pair[(0, 0)].round(), "model_fitted": by_pair[(best.urban_minutes, best.pnr_minutes)].round()})
    out["ratio_base"] = (out.model_base / out.sound_transit_october_2026).round(3)
    out["ratio_fitted"] = (out.model_fitted / out.sound_transit_october_2026).round(3)
    out.sort_values("sound_transit_october_2026", ascending=False).reset_index(names="station").to_csv(
        HERE / "link_station_fit_stations.csv", index=False, lineterminator="\n")
    print(out.groupby("type")[["sound_transit_october_2026", "model_base", "model_fitted"]].sum().round())


if __name__ == "__main__":
    main()
