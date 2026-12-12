"""Rank King County Metro routes by the rider time saved per dollar of adding service.

For each Metro route with enough modelled morning riders, this adds a share of trips (CHANGE, a quarter by
default) to the route all day, re-runs the transit map's network and the mode-choice model on it, and reads
off the commuters' time saved. It scales that to all weekday riders of the route and divides by the cost of
the extra service hours.

Needs the same inputs as the mode-choice model (see its README), the transit map's route_totals_mode_choice.csv
and the Metro ridership and NTD cost datasets. Run from the repository folder:

    python library/analysis/puget-sound-transit-service-priorities/service_priorities.py          # all routes (about an hour)
    python library/analysis/puget-sound-transit-service-priorities/service_priorities.py --routes 48,8   # some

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


def run_route(route, change):
    """One route's scenario: returns its row of results, or None if a step failed."""
    tag = "_svc_" + re.sub(r"\W+", "_", route)
    RAW.mkdir(exist_ok=True)
    sc = RAW / f"more_service{tag}.csv"
    sc.write_text(f"agency,route,trips_change\nking_county_metro,{route},{change}\n", encoding="utf-8")
    made = [sc, TRANSIT / "raw" / f"transit_skims{tag}.csv", TRANSIT / "raw" / f"pnr_skims{tag}.csv",
            TRANSIT / "raw" / f"ride_loads{tag}.csv", TRANSIT / f"route_totals{tag}.csv",
            TRANSIT / f"demand_summary{tag}.csv", MODE / f"scenario{tag}.csv", MODE / "raw" / f"od_transit_riders{tag}.csv"]
    try:
        hours = None
        for cmd in ([sys.executable, str(TRANSIT / "transit_assign.py"), "--more-service", str(sc), "--skims", "--tag", tag],
                    [sys.executable, str(MODE / "scenario.py"), tag]):
            p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if p.returncode:
                print(f"Route {route}: {Path(cmd[1]).name} failed: {p.stderr.strip().splitlines()[-1:]}", flush=True)
                return None
            m = re.search(r"added revenue hours in the morning window ([\d.]+)", p.stdout)
            hours = float(m.group(1)) if m else hours
        rows = {r["measure"]: r for r in csv.DictReader(open(MODE / f"scenario{tag}.csv", newline="", encoding="utf-8"))}
        out = {"route": route, "trips_change": change, "added_revenue_hours_morning_window": hours,
               "commuter_hours_saved": float(rows["user benefit, hours of riding time saved per morning commute (log-sum)"]["change"]),
               "loss_dropped_hours": float(rows["hours of loss dropped where the network's quickest path adds a boarding (not counted)"]["change"]),
               "commuter_clock_hours_saved": float(rows["clock hours saved per morning commute by those who ride in the base (scheduled minutes)"]["change"]),
               "transit_commuters_change": float(rows["transit commuters between tracts"]["change"]),
               "peak_hour_car_trips_change": float(rows["peak-hour (7-8 a.m.) car trips, change"]["change"])}
        print(f"Route {route}: {out['commuter_hours_saved']:.1f} commuter hours for {hours:.1f} added hours, "
              f"{out['transit_commuters_change']:+.0f} riders", flush=True)
        return out
    finally:
        for f in made:
            f.unlink(missing_ok=True)


def candidates():
    t = pd.read_csv(TRANSIT / "route_totals_mode_choice.csv", dtype={"route": str})
    t = t[t.agency_feed == "king_county_metro"]
    m = pd.read_csv(METRO, dtype={"route": str})
    j = t.merge(m, on="route", how="inner")
    return j[j.morning_boardings >= MIN_BOARDINGS].sort_values("morning_boardings", ascending=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--routes", help="comma-separated route names to run (default: all candidates)")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--change", type=float, default=CHANGE)
    ap.add_argument("--force", action="store_true", help="rerun routes already in runs.csv")
    ap.add_argument("--rank-only", action="store_true", help="skip the runs and rebuild the ranking")
    args = ap.parse_args()
    cand = candidates()
    runs_path = HERE / "runs.csv"
    runs = pd.read_csv(runs_path, dtype={"route": str}) if runs_path.exists() else pd.DataFrame(
        columns=["route", "trips_change", "added_revenue_hours_morning_window", "commuter_hours_saved", "loss_dropped_hours", "commuter_clock_hours_saved",
                 "transit_commuters_change",
                 "peak_hour_car_trips_change"])
    if not args.rank_only:
        want = args.routes.split(",") if args.routes else list(cand.route)
        todo = [r for r in want if args.force or not ((runs.route == r) & np.isclose(runs.trips_change, args.change)).any()]
        print(f"{len(todo)} routes to run, {args.workers} at a time", flush=True)
        with ThreadPoolExecutor(args.workers) as ex:
            new = [r for r in ex.map(lambda r: run_route(r, args.change), todo) if r]
        if new:
            runs = pd.concat([runs[~runs.route.isin([r["route"] for r in new])], pd.DataFrame(new)])
            runs.sort_values("route").to_csv(runs_path, index=False, lineterminator="\n")
    rank(runs[np.isclose(runs.trips_change, args.change)], cand, args.change)


def rank(runs, cand, change):
    rate = cost_per_hour()
    d = cand.merge(runs, on="route")
    d["added_cost_morning_window"] = d.added_revenue_hours_morning_window * rate
    # Main measure: the morning commute's time saved per revenue hour added in the same two-hour window.
    d["hours_saved_per_added_hour"] = d.commuter_hours_saved / d.added_revenue_hours_morning_window
    d["hours_saved_per_1000_dollars"] = d.commuter_hours_saved / (d.added_cost_morning_window / 1000)
    # Dollars. The hours are minutes of riding: the model counts a minute of waiting at its fitted weight, so waiting
    # is valued from the regression, not by a rule. Riding time is valued at USDOT's personal rate scaled to Seattle
    # incomes (the headline), at the national rate and at the earnings-scaled rate (checks).
    national, by_income, by_earnings = values_of_time()
    d["benefit_cost_ratio"] = d.commuter_hours_saved * by_income / d.added_cost_morning_window
    d["benefit_cost_ratio_us_value"] = d.commuter_hours_saved * national / d.added_cost_morning_window
    d["benefit_cost_ratio_earnings_scaled"] = d.commuter_hours_saved * by_earnings / d.added_cost_morning_window
    print(f"Value of an hour of riding time: ${by_income:.2f} scaled by household income, ${by_earnings:.2f} by earnings, "
          f"${national:.2f} national (2023 dollars)")
    d["dollars_per_hour_saved"] = d.added_cost_morning_window / d.commuter_hours_saved
    d["clock_hours_saved_per_added_hour"] = d.commuter_clock_hours_saved / d.added_revenue_hours_morning_window
    d["new_commuters_per_added_hour"] = d.transit_commuters_change / d.added_revenue_hours_morning_window
    d["car_trips_removed_per_added_hour"] = -d.peak_hour_car_trips_change / d.added_revenue_hours_morning_window
    # Extrapolation to all weekday riders: the model's morning saving per boarding times Metro's weekday rides, over
    # the all-day service hours added (change times Metro's weekday platform hours).
    d["minutes_saved_per_morning_boarding"] = d.commuter_hours_saved * 60 / d.morning_boardings
    d["all_rider_hours_saved_per_weekday"] = d.commuter_hours_saved / d.morning_boardings * d.rides_fall_2024
    d["all_rider_hours_saved_per_added_hour"] = d.all_rider_hours_saved_per_weekday / (change * d.platform_hours_fall_2024)
    # Screen: the model counts only commuters between tracts for two hours, so its boardings on a route can't be
    # more than a share of the route's weekday rides. Where they exceed half, the model's riders on that route are
    # not credible and its saving per rider can't be trusted.
    d["modelled_boardings_share_of_rides"] = d.morning_boardings / d.rides_fall_2024
    d["ranked"] = d.modelled_boardings_share_of_rides <= MAX_SHARE_OF_RIDES
    d = d.sort_values(["ranked", "hours_saved_per_added_hour"], ascending=[False, False])
    d["rank"] = np.where(d.ranked, np.cumsum(d.ranked), 0)
    d["rank"] = d["rank"].astype(int).astype(str).replace("0", "not ranked")
    cols = ["rank", "route", "morning_boardings", "rides_fall_2024", "modelled_boardings_share_of_rides", "platform_hours_fall_2024",
            "added_revenue_hours_morning_window", "added_cost_morning_window", "commuter_hours_saved",
            "loss_dropped_hours", "hours_saved_per_added_hour", "hours_saved_per_1000_dollars", "dollars_per_hour_saved", "benefit_cost_ratio", "benefit_cost_ratio_us_value", "benefit_cost_ratio_earnings_scaled", "clock_hours_saved_per_added_hour",
            "transit_commuters_change", "new_commuters_per_added_hour", "peak_hour_car_trips_change",
            "car_trips_removed_per_added_hour", "minutes_saved_per_morning_boarding", "all_rider_hours_saved_per_weekday",
            "all_rider_hours_saved_per_added_hour"]
    out = d[cols].copy()
    for c in cols[6:]:
        out[c] = out[c].round(3 if "per_added" in c or "per_1000" in c or "per_morning" in c or "share" in c or "ratio" in c else 1 if "dollars" not in c else 0)
    out["modelled_boardings_share_of_rides"] = out.modelled_boardings_share_of_rides.round(3)
    out = out.rename(columns={"commuter_hours_saved": "commuter_hours_saved_morning"})
    out.to_csv(HERE / "service_priorities.csv", index=False, lineterminator="\n")
    print(f"{len(out)} routes ranked at {change:+.0%} trips and ${rate:.2f} an hour; wrote service_priorities.csv")
    print(f"{int(d.ranked.sum())} ranked; {int((~d.ranked).sum())} not ranked (modelled boardings over "
          f"{MAX_SHARE_OF_RIDES:.0%} of Metro's weekday rides)")
    print(out.head(15).to_string(index=False))


if __name__ == "__main__":
    main()
