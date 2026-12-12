"""Rank King County Metro routes by the rider time saved per dollar of adding service.

For each Metro route with enough modelled morning riders, this adds a share of trips (CHANGE, a quarter by
default) to the route all day, re-runs the transit map's network and the mode-choice model on it, and reads
off the commuters' time saved. It scales that to all weekday riders of the route and divides by the cost of
the extra service hours.

Needs the same inputs as the mode-choice model (see its README), the transit map's route_totals_mode_choice.csv
and the Metro ridership and NTD cost datasets. Run from the repository folder:

    python library/analysis/puget-sound-transit-service-priorities/service_priorities.py          # all routes, three weights (about an hour)
    python library/analysis/puget-sound-transit-service-priorities/service_priorities.py --routes 48,8   # some

The waiting weight is a range, not a point: every route is run at each weight in WAITS (minutes of riding per minute
of waiting: 0.9, the fit to home-tract shares, and 1.5 and 2.6, the CTPP refits), with the network's paths chosen on the
model's own cost at that weight (--path-weights) and scenario.py's --wait=W and --base. The ranking file has the benefit,
benefit-cost ratio and rank at each weight and whether a route pays back at every weight, only at higher ones, or at none.
Each route's run goes through transit_assign.py --more-service, then the mode-choice model's scenario.py, and its
files are deleted afterwards. Results are cached in runs.csv, so a rerun only does routes not already there
(--force redoes them); the ranking is then rebuilt from runs.csv into service_priorities.csv.

How a route's numbers are built (see the README for the assumptions):
- commuter hours saved: the change in the mode-choice model's log-sum (minutes of riding), summed over commuters
  between tracts, for the weekday morning commute;
- all-rider hours saved: that times the route's average weekday rides (Metro, fall 2024) over its modelled morning
  boardings, which assumes riders at other times and for other purposes save the same time each;
- cost: the added platform hours (CHANGE times the route's weekday platform hours, Metro fall 2024) times
  Metro's operating cost per vehicle revenue hour (NTD 2024, directly operated bus);
- benefit-cost ratio: the commuter hours saved (in minutes of riding, waiting at the regression's weight) at USDOT's value
  of personal travel time scaled to Seattle median household income, over that cost; the national value and an
  earnings-scaled value are given as checks.
"""
import argparse
import csv
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
MODE = ROOT / "library" / "analysis" / "puget-sound-commute-mode-choice"
METRO = ROOT / "library" / "datasets" / "king-county-metro-route-ridership" / "metro_route_ridership.csv"
COST = ROOT / "library" / "datasets" / "ntd-king-county-metro-cost-per-hour" / "cost_per_hour.csv"
RAW = HERE / "raw"
CHANGE = 0.25  # share of trips added to a route, all day
MIN_BOARDINGS = 50  # modelled morning commute boardings a route needs to be ranked
MAX_SHARE_OF_RIDES = 0.5  # a route is not ranked if its modelled morning boardings exceed this share of Metro's weekday rides
COST_YEAR = "2024"
VALUE = ROOT / "library" / "datasets" / "usdot-value-of-travel-time" / "value_of_travel_time.csv"
INCOME = ROOT / "library" / "datasets" / "acs-median-income-seattle-metro-and-us" / "income.csv"
PARAMS = MODE / "parameters.csv"
BEST = "park-and-ride, nested, waiting and walking apart"


def cost_per_hour():
    c = pd.read_csv(COST, dtype={"year": str})
    r = c[(c.year == COST_YEAR) & (c["mode"] == "MB") & (c.type_of_service == "DO")]
    return float(r.cost_per_hour.iloc[0])


def values_of_time():
    """USDOT's national value of an hour of personal travel (commuting included, 2023 dollars), and that value scaled to
    the Seattle metro area by the ratio of median household income, which is how USDOT derives it (income elasticity 1.0),
    and by the ratio of median worker earnings as a cross-check."""
    v = {(r["category"][:7], r["subcategory"]): float(r["dollars_per_person_hour_2023"])
         for r in csv.DictReader(open(VALUE, newline="", encoding="utf-8"))}
    national = v[("General", "Personal")]
    inc = {(r["geography"].split()[0].rstrip(","), r["variable"]): float(r["dollars_2024"])
           for r in csv.DictReader(open(INCOME, newline="", encoding="utf-8"))}
    by_income = national * inc[("Seattle-Tacoma-Bellevue", "B19013_001")] / inc[("United", "B19013_001")]
    by_earnings = national * inc[("Seattle-Tacoma-Bellevue", "B20002_001")] / inc[("United", "B20002_001")]
    return national, by_income, by_earnings


def path_weights(w):
    """Paths are chosen on the model's own cost, in minutes of riding: waiting counts w, walking and a boarding as fitted
    (the mode-choice model's weights on them), so the network's quickest path is the one the utility prefers."""
    th = {r["parameter"]: float(r["value"]) for r in csv.DictReader(open(PARAMS, newline="", encoding="utf-8"))
          if r["version"] == BEST}
    ride = th["ride_minus_congested_car_plus_late_min"]
    return f"{w:g},{th['walk_min'] / ride:.4f},{max(th['boardings'] / ride, 0.0):.4f}"


def ensure_base(waits):
    """The base network's trips with paths chosen at each waiting weight (raw/transit_skims_pw<w>.csv, kept)."""
    def one(w):
        tag = f"_pw{w:g}"
        if (TRANSIT / "raw" / f"transit_skims{tag}.csv").exists() and (TRANSIT / "raw" / f"pnr_skims{tag}.csv").exists():
            return
        print(f"Base network, paths chosen with waiting weight {w:g} ({path_weights(w)}) ...", flush=True)
        p = subprocess.run([sys.executable, str(TRANSIT / "transit_assign.py"), "--skims", "--tag", tag, "--path-weights", path_weights(w)],
                           cwd=ROOT, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"base run failed: {p.stderr.strip().splitlines()[-1:]}")
        for f in (TRANSIT / f"route_totals{tag}.csv", TRANSIT / f"demand_summary{tag}.csv", TRANSIT / "raw" / f"ride_loads{tag}.csv"):
            f.unlink(missing_ok=True)
    with ThreadPoolExecutor(len(waits)) as ex:
        list(ex.map(one, waits))


def run_route(route, change, waits):
    """One route's scenario at each waiting weight: returns its rows of results, or [] if a step failed. For each
    weight the paths are chosen on the model's cost with that weight, in the base network and with more trips."""
    RAW.mkdir(exist_ok=True)
    rows = []
    for w in waits:
        tag = "_svc_" + re.sub(r"\W+", "_", route) + f"_pw{w:g}"
        sc = RAW / f"more_service{tag}.csv"
        sc.write_text(f"agency,route,trips_change\nking_county_metro,{route},{change}\n", encoding="utf-8")
        made = [sc, TRANSIT / "raw" / f"transit_skims{tag}.csv", TRANSIT / "raw" / f"pnr_skims{tag}.csv",
                TRANSIT / "raw" / f"ride_loads{tag}.csv", TRANSIT / f"route_totals{tag}.csv", TRANSIT / f"demand_summary{tag}.csv",
                MODE / f"scenario{tag}_w{w:g}.csv", MODE / "raw" / f"od_transit_riders{tag}_w{w:g}.csv"]
        try:
            p = subprocess.run([sys.executable, str(TRANSIT / "transit_assign.py"), "--more-service", str(sc), "--skims", "--tag", tag,
                                "--path-weights", path_weights(w)], cwd=ROOT, capture_output=True, text=True)
            if p.returncode:
                print(f"Route {route}: transit_assign.py failed: {p.stderr.strip().splitlines()[-1:]}", flush=True)
                return []
            m = re.search(r"added revenue hours in the morning window ([\d.]+)", p.stdout)
            hours = float(m.group(1)) if m else None
            p = subprocess.run([sys.executable, str(MODE / "scenario.py"), tag, f"--wait={w:g}", f"--base=_pw{w:g}"],
                               cwd=ROOT, capture_output=True, text=True)
            if p.returncode:
                print(f"Route {route}: scenario.py failed: {p.stderr.strip().splitlines()[-1:]}", flush=True)
                return []
            r = {x["measure"]: x for x in csv.DictReader(open(MODE / f"scenario{tag}_w{w:g}.csv", newline="", encoding="utf-8"))}
            rows.append({"route": route, "trips_change": change, "waiting_weight": w, "added_revenue_hours_morning_window": hours,
                         "commuter_hours_saved": float(r["user benefit, hours of riding time saved per morning commute (log-sum)"]["change"]),
                         "loss_dropped_hours": float(r["hours of loss dropped where the network's quickest path adds a boarding (not counted)"]["change"]),
                         "commuter_clock_hours_saved": float(r["clock hours saved per morning commute by those who ride in the base (scheduled minutes)"]["change"]),
                         "transit_commuters_change": float(r["transit commuters between tracts"]["change"]),
                         "peak_hour_car_trips_change": float(r["peak-hour (7-8 a.m.) car trips, change"]["change"])})
        finally:
            for f in made:
                f.unlink(missing_ok=True)
    print(f"Route {route}: " + "; ".join(f"W={x['waiting_weight']:g}: {x['commuter_hours_saved']:.1f} commuter hours" for x in rows)
          + f" for {hours:.1f} added hours", flush=True)
    return rows


def candidates():
    t = pd.read_csv(TRANSIT / "route_totals_mode_choice.csv", dtype={"route": str})
    t = t[t.agency_feed == "king_county_metro"]
    m = pd.read_csv(METRO, dtype={"route": str})
    j = t.merge(m, on="route", how="inner")
    return j[j.morning_boardings >= MIN_BOARDINGS].sort_values("morning_boardings", ascending=False)


HEADLINE = 1.5  # the waiting weight the ranking is sorted by: the CTPP refit on clock-quickest paths (95% interval 1.24 to 1.76)
WAITS = [0.9, 1.5, 2.6]  # minutes of riding per minute of waiting: the ACS fit, and the CTPP fits on two kinds of paths
RUN_COLS = ["route", "trips_change", "waiting_weight", "added_revenue_hours_morning_window", "commuter_hours_saved",
            "loss_dropped_hours", "commuter_clock_hours_saved", "transit_commuters_change", "peak_hour_car_trips_change"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--routes", help="comma-separated route names to run (default: all candidates)")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--change", type=float, default=CHANGE)
    ap.add_argument("--waits", default=",".join(f"{w:g}" for w in WAITS),
                    help="waiting weights to run, in minutes of riding per minute of waiting")
    ap.add_argument("--force", action="store_true", help="rerun routes already in runs.csv")
    ap.add_argument("--rank-only", action="store_true", help="skip the runs and rebuild the ranking")
    args = ap.parse_args()
    waits = [float(w) for w in args.waits.split(",")]
    cand = candidates()
    runs_path = HERE / "runs.csv"
    runs = pd.read_csv(runs_path, dtype={"route": str}) if runs_path.exists() else pd.DataFrame(columns=RUN_COLS)
    if "waiting_weight" not in runs:  # an older file, run at the fitted weight
        runs = pd.DataFrame(columns=RUN_COLS)
    if not args.rank_only:
        want = args.routes.split(",") if args.routes else list(cand.route)

        def have(r):
            return all(((runs.route == r) & np.isclose(runs.trips_change, args.change) & np.isclose(runs.waiting_weight, w)).any()
                       for w in waits)
        todo = [r for r in want if args.force or not have(r)]
        if todo:
            ensure_base(waits)
        print(f"{len(todo)} routes to run at waiting weights {waits}, {args.workers} at a time", flush=True)
        with ThreadPoolExecutor(args.workers) as ex:
            new = [row for rows in ex.map(lambda r: run_route(r, args.change, waits), todo) for row in rows]
        for f in MODE.joinpath("raw").glob("od_transit_riders_base_w*.csv"):
            f.unlink(missing_ok=True)
        if new:
            nd = pd.DataFrame(new)
            key = nd[["route", "waiting_weight"]].round(6).apply(tuple, axis=1)
            old_key = runs[["route", "waiting_weight"]].round(6).apply(tuple, axis=1) if len(runs) else []
            runs = pd.concat([runs[~pd.Series(old_key, index=runs.index).isin(set(key))] if len(runs) else runs, nd])
            runs.sort_values(["route", "waiting_weight"]).to_csv(runs_path, index=False, lineterminator="\n")
    rank(runs[np.isclose(runs.trips_change, args.change)], cand, args.change, waits)


def rank(runs, cand, change, waits):
    """One row per route, with the benefit and benefit-cost ratio at each waiting weight and the rank at each."""
    rate = cost_per_hour()
    national, by_income, by_earnings = values_of_time()
    print(f"Value of an hour of riding time: ${by_income:.2f} scaled by household income, ${by_earnings:.2f} by earnings, "
          f"${national:.2f} national (2023 dollars)")
    d = cand.copy()
    hours = runs.groupby("route").added_revenue_hours_morning_window.first()
    d = d[d.route.isin(hours.index)].copy()
    d["added_revenue_hours_morning_window"] = d.route.map(hours)
    d["added_cost_morning_window"] = d.added_revenue_hours_morning_window * rate
    # Screen: the model counts only commuters between tracts for two hours, so its boardings on a route can't be
    # more than a share of the route's weekday rides. Where they exceed half, the model's riders on that route are
    # not credible and its saving per rider can't be trusted.
    d["modelled_boardings_share_of_rides"] = d.morning_boardings / d.rides_fall_2024
    d["ranked"] = d.modelled_boardings_share_of_rides <= MAX_SHARE_OF_RIDES
    ws = sorted(waits)
    for w in ws:
        r = runs[np.isclose(runs.waiting_weight, w)].set_index("route")
        k = f"_w{w:g}"
        d["commuter_hours_saved" + k] = d.route.map(r.commuter_hours_saved)
        d["loss_dropped_hours" + k] = d.route.map(r.loss_dropped_hours)
        d["hours_saved_per_added_hour" + k] = d["commuter_hours_saved" + k] / d.added_revenue_hours_morning_window
        # Benefit-cost: minutes of riding (waiting counted at weight w) at USDOT's personal rate scaled to Seattle incomes.
        d["benefit_cost_ratio" + k] = d["commuter_hours_saved" + k] * by_income / d.added_cost_morning_window
        d["benefit_cost_ratio_us_value" + k] = d["commuter_hours_saved" + k] * national / d.added_cost_morning_window
        d["new_commuters" + k] = d.route.map(r.transit_commuters_change)
        d["rank" + k] = d.loc[d.ranked, "hours_saved_per_added_hour" + k].rank(ascending=False, method="min")
    lo, hi = f"_w{ws[0]:g}", f"_w{ws[-1]:g}"
    bcr = d[["benefit_cost_ratio_w%g" % w for w in ws]]
    d["pays_back"] = np.select([bcr.min(axis=1) >= 1, bcr.max(axis=1) >= 1],
                               ["at every waiting weight", "only if waiting weighs more"], "at none")
    head = f"_w{HEADLINE:g}" if any(np.isclose(w, HEADLINE) for w in ws) else lo
    d = d.sort_values(["ranked", "benefit_cost_ratio" + head], ascending=[False, False])
    cols = ["route", "morning_boardings", "rides_fall_2024", "modelled_boardings_share_of_rides", "platform_hours_fall_2024",
            "added_revenue_hours_morning_window", "added_cost_morning_window", "ranked", "pays_back"]
    for w in ws:
        k = f"_w{w:g}"
        cols += ["commuter_hours_saved" + k, "loss_dropped_hours" + k, "hours_saved_per_added_hour" + k,
                 "benefit_cost_ratio" + k, "benefit_cost_ratio_us_value" + k, "new_commuters" + k, "rank" + k]
    out = d[cols].copy()
    for c in cols[6:]:
        if c in ("ranked", "pays_back"):
            continue
        out[c] = out[c].round(3 if ("per_added" in c or "ratio" in c) else 0 if ("rank" in c or "cost" in c or "new_commuters" in c) else 1)
    out["modelled_boardings_share_of_rides"] = out.modelled_boardings_share_of_rides.round(3)
    out.loc[~out.ranked, [c for c in cols if c.startswith("rank_")]] = np.nan
    out.to_csv(HERE / "service_priorities.csv", index=False, lineterminator="\n")
    ok = d[d.ranked]
    print(f"{len(out)} routes at {change:+.0%} trips and ${rate:.2f} an hour; wrote service_priorities.csv")
    print(f"{int(d.ranked.sum())} ranked; {int((~d.ranked).sum())} not ranked (modelled boardings over "
          f"{MAX_SHARE_OF_RIDES:.0%} of Metro's weekday rides)")
    for w in ws:
        k = f"_w{w:g}"
        print(f"waiting weight {w:g}: {int((ok['benefit_cost_ratio' + k] >= 1).sum())} routes with benefit-cost ratio >= 1 "
              f"(median {ok['benefit_cost_ratio' + k].median():.2f}); total {ok['commuter_hours_saved' + k].sum():.0f} commuter hours "
              f"for ${ok.added_cost_morning_window.sum():,.0f}")
    print(ok.pays_back.value_counts().to_string())
    print(out.head(15).to_string(index=False))


if __name__ == "__main__":
    main()
