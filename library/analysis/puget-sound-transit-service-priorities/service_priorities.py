"""Rank King County Metro routes by the rider time saved per dollar of adding service across the whole weekday.

For each Metro route with enough modelled morning riders, this adds a quarter more trips (CHANGE) to the route at every
time of day, re-runs the transit map's network and the mode-choice model on it, and adds up two kinds of time saved:
- commuters', from the mode-choice model: the change in its log-sum, in minutes of riding, per weekday. The model's
  utility counts the waiting on a trip in the morning and, from the CTPP refit, the waiting the same trip has at midday,
  in the PM peak, in the evening and at night (so consistent service through the day raises transit use);
- other riders', directly: the route's weekday rides that are not commutes, spread over the day as NHTS 2022 spreads
  transit trips that are not commutes, each riding more often when the route runs often, save the shorter wait at that
  time of day, valued at the model's weight on waiting.
It divides by the cost of the added revenue hours over the whole weekday.

Needs the same inputs as the mode-choice model (see its README), the transit map's route_totals_mode_choice.csv and
route_headways.csv, and the Metro ridership, NHTS time-of-day and NTD cost datasets. Run from the repository folder:

    python library/analysis/puget-sound-transit-service-priorities/service_priorities.py          # all routes, three settings (about an hour)
    python library/analysis/puget-sound-transit-service-priorities/service_priorities.py --routes 48,8   # some

The waiting weights are a range, not a point: SETTINGS holds the CTPP refit's estimates of the weight on waiting in the
morning and on the mean waiting at other times of day (point estimates, and the ends of their bootstrap intervals). Each
route is run at each setting, with the network's paths chosen on the model's own cost at that setting (--path-weights and
--offpeak-weight) and scenario.py's --w:NAME=W and --base. Results are cached in runs.csv, so a rerun only does routes not
already there (--force redoes them); the ranking is then rebuilt from runs.csv into service_priorities.csv.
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
NHTS = ROOT / "library" / "datasets" / "nhts-2022-transit-time-of-day" / "transit_time_of_day.csv"
NHTS_WINDOW = ROOT / "library" / "datasets" / "nhts-2022-transit-time-of-day" / "transit_window_share.csv"
HEADWAYS = TRANSIT / "route_headways.csv"
RAW = HERE / "raw"
CHANGE = 0.25  # share of trips added to a route, at every time of day
MIN_BOARDINGS = 50  # modelled morning commute boardings a route needs to be ranked
MAX_SHARE_OF_RIDES = 0.5  # a route is not ranked if its modelled morning boardings exceed this share of Metro's weekday rides
WAIT_CAP = 30.0  # as in transit_assign.py: a wait is at most this many minutes
COST_YEAR = "2024"
VALUE = ROOT / "library" / "datasets" / "usdot-value-of-travel-time" / "value_of_travel_time.csv"
INCOME = ROOT / "library" / "datasets" / "acs-median-income-seattle-metro-and-us" / "income.csv"
PARAMS = MODE / "parameters.csv"
BEST = "park-and-ride, nested, waiting and walking apart"
# Weights, in minutes of riding per minute: on waiting in the morning (the model's wait_min) and on the mean of the waiting
# the same trip would have at midday, in the PM peak, in the evening and at night (wait_offpeak_mean_min). From the CTPP
# refit with the average of the four, home-tract baselines (ctpp_parameters_alld.csv): estimates and 95% bootstrap
# intervals. The low and high settings put both weights at the ends of their intervals at once, so they are extremes.
SETTINGS = {
    "low": {"wait_min": 0.39, "wait_offpeak_mean_min": 0.73},
    "mid": {"wait_min": 0.75, "wait_offpeak_mean_min": 1.05},
    "high": {"wait_min": 1.08, "wait_offpeak_mean_min": 1.51},
}
HEADLINE = "mid"
BANDS = ["early", "peak", "midday_full", "pm", "evening", "night"]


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


def band_shares():
    """Shares of weekday transit trips that are not commutes starting in each part of the day, from NHTS 2022 (national;
    hours are split at 6:45, 8:45 and 18:30 as the timetable bands are), and the share of transit trips that are commutes
    (unweighted survey trips, so a rough national figure)."""
    d = pd.read_csv(NHTS, dtype=str)
    other = d[d.purpose == "other"].copy()
    h = {int(r.start_hour[:2]): float(r.weighted_share) for r in other.itertuples()}
    tot = sum(h.values())
    h = {k: v / tot for k, v in h.items()}
    night = sum(h[x] for x in (22, 23, 0, 1, 2, 3, 4))
    sh = {"early": h[5] + 0.75 * h[6], "peak": 0.25 * h[6] + h[7] + 0.75 * h[8],
          "midday_full": 0.25 * h[8] + sum(h[x] for x in range(9, 15)), "pm": h[15] + h[16] + h[17] + 0.5 * h[18],
          "evening": 0.5 * h[18] + h[19] + h[20] + h[21], "night": night}
    w = pd.read_csv(NHTS_WINDOW)
    n = w.set_index("purpose").unweighted_trips
    commute_share = n["commute (home-based work)"] / (n["commute (home-based work)"] + n["other"])
    return sh, float(commute_share)


def other_riders_hours(route, rides, change, weight, headways, shares, commute_share):
    """Hours of riding equivalent saved per weekday by the route's riders who are not commuting: each ride in a part of
    the day waits half the headway (at most WAIT_CAP) before, and half the shorter headway after. Rides are spread over the
    parts of the day in which the route runs as non-commute transit trips are nationally. Valued at `weight` minutes of
    riding per minute of waiting. Riders who would newly switch to the route are not counted."""
    h = headways.get(route)
    if h is None or not np.isfinite(rides):
        return np.nan
    live = {b: v for b, v in h.items() if np.isfinite(v)}
    tot = sum(shares[b] for b in live)
    if tot <= 0:
        return 0.0
    minutes = 0.0
    for b, hw in live.items():
        saved = min(hw / 2, WAIT_CAP) - min(hw / (1 + change) / 2, WAIT_CAP)
        minutes += rides * (1 - commute_share) * shares[b] / tot * saved
    return minutes * weight / 60


def path_args(setting):
    """transit_assign.py arguments that choose paths on the model's own cost at this setting, in minutes of riding: waiting in
    the morning at its weight, the mean of the waiting at other times at its weight, walking and a boarding as fitted."""
    th = {r["parameter"]: float(r["value"]) for r in csv.DictReader(open(PARAMS, newline="", encoding="utf-8"))
          if r["version"] == BEST}
    ride = th["ride_minus_congested_car_plus_late_min"]
    s = SETTINGS[setting]
    return ["--path-weights", f"{s['wait_min']:g},{th['walk_min'] / ride:.4f},{max(th['boardings'] / ride, 0.0):.4f}",
            "--offpeak-weight", f"{s['wait_offpeak_mean_min']:g}"]


def weight_args(setting):
    s = SETTINGS[setting]
    return [f"--w:{k}={v:g}" for k, v in s.items()]


def ensure_base(settings):
    """The base network's trips with paths chosen at each setting (raw/transit_skims_pw<setting>.csv, kept)."""
    def one(name):
        tag = f"_pw{name}"
        if (TRANSIT / "raw" / f"transit_skims{tag}.csv").exists() and (TRANSIT / "raw" / f"pnr_skims{tag}.csv").exists():
            return
        print(f"Base network, setting {name} {SETTINGS[name]} ...", flush=True)
        p = subprocess.run([sys.executable, str(TRANSIT / "transit_assign.py"), "--skims", "--tag", tag] + path_args(name),
                           cwd=ROOT, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"base run failed: {p.stderr.strip().splitlines()[-1:]}")
        for f in (TRANSIT / f"route_totals{tag}.csv", TRANSIT / f"demand_summary{tag}.csv", TRANSIT / "raw" / f"ride_loads{tag}.csv"):
            f.unlink(missing_ok=True)
    with ThreadPoolExecutor(len(settings)) as ex:
        list(ex.map(one, settings))


def run_route(route, change, settings):
    """One route's scenario at each setting: returns its rows of results, or [] if a step failed."""
    RAW.mkdir(exist_ok=True)
    rows = []
    for name in settings:
        tag = "_svc_" + re.sub(r"\W+", "_", route) + f"_pw{name}"
        sc = RAW / f"more_service{tag}.csv"
        sc.write_text(f"agency,route,trips_change\nking_county_metro,{route},{change}\n", encoding="utf-8")
        made = [sc, TRANSIT / "raw" / f"transit_skims{tag}.csv", TRANSIT / "raw" / f"pnr_skims{tag}.csv",
                TRANSIT / "raw" / f"ride_loads{tag}.csv", TRANSIT / f"route_totals{tag}.csv", TRANSIT / f"demand_summary{tag}.csv",
                MODE / f"scenario{tag}_{name}.csv", MODE / "raw" / f"od_transit_riders{tag}_{name}.csv"]
        try:
            p = subprocess.run([sys.executable, str(TRANSIT / "transit_assign.py"), "--more-service", str(sc), "--skims", "--tag", tag]
                               + path_args(name), cwd=ROOT, capture_output=True, text=True)
            if p.returncode:
                print(f"Route {route}: transit_assign.py failed: {p.stderr.strip().splitlines()[-1:]}", flush=True)
                return []
            m = re.search(r"added revenue hours in the morning window ([\d.]+); over the whole weekday ([\d.]+)", p.stdout)
            hours_morning, hours_day = (float(m.group(1)), float(m.group(2))) if m else (None, None)
            p = subprocess.run([sys.executable, str(MODE / "scenario.py"), tag, f"--base=_pw{name}", f"--out=_{name}"] + weight_args(name),
                               cwd=ROOT, capture_output=True, text=True)
            if p.returncode:
                print(f"Route {route}: scenario.py failed: {p.stderr.strip().splitlines()[-1:]}", flush=True)
                return []
            r = {x["measure"]: x for x in csv.DictReader(open(MODE / f"scenario{tag}_{name}.csv", newline="", encoding="utf-8"))}
            rows.append({"route": route, "trips_change": change, "setting": name, "added_revenue_hours_morning_window": hours_morning,
                         "added_revenue_hours_weekday": hours_day,
                         "commuter_hours_saved": float(r["user benefit, hours of riding time saved per morning commute (log-sum)"]["change"]),
                         "loss_dropped_hours": float(r["hours of loss dropped where the network's quickest path adds a boarding (not counted)"]["change"]),
                         "transit_commuters_change": float(r["transit commuters between tracts"]["change"]),
                         "peak_hour_car_trips_change": float(r["peak-hour (7-8 a.m.) car trips, change"]["change"])})
        finally:
            for f in made:
                f.unlink(missing_ok=True)
    print(f"Route {route}: " + "; ".join(f"{x['setting']}: {x['commuter_hours_saved']:.1f} commuter hours" for x in rows)
          + f" for {rows[0]['added_revenue_hours_weekday']:.1f} added weekday hours", flush=True)
    return rows


def candidates():
    t = pd.read_csv(TRANSIT / "route_totals_mode_choice.csv", dtype={"route": str})
    t = t[t.agency_feed == "king_county_metro"]
    m = pd.read_csv(METRO, dtype={"route": str})
    j = t.merge(m, on="route", how="inner")
    return j[j.morning_boardings >= MIN_BOARDINGS].sort_values("morning_boardings", ascending=False)


RUN_COLS = ["route", "trips_change", "setting", "added_revenue_hours_morning_window", "added_revenue_hours_weekday",
            "commuter_hours_saved", "loss_dropped_hours", "transit_commuters_change", "peak_hour_car_trips_change"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--routes", help="comma-separated route names to run (default: all candidates)")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--change", type=float, default=CHANGE)
    ap.add_argument("--settings", default=",".join(SETTINGS), help="which of the weight settings to run")
    ap.add_argument("--force", action="store_true", help="rerun routes already in runs.csv")
    ap.add_argument("--rank-only", action="store_true", help="skip the runs and rebuild the ranking")
    args = ap.parse_args()
    settings = args.settings.split(",")
    cand = candidates()
    runs_path = HERE / "runs.csv"
    runs = pd.read_csv(runs_path, dtype={"route": str}) if runs_path.exists() else pd.DataFrame(columns=RUN_COLS)
    if "setting" not in runs:  # an older file (morning only)
        runs = pd.DataFrame(columns=RUN_COLS)
    if not args.rank_only:
        want = args.routes.split(",") if args.routes else list(cand.route)

        def have(r):
            return all(((runs.route == r) & np.isclose(runs.trips_change, args.change) & (runs.setting == s)).any() for s in settings)
        todo = [r for r in want if args.force or not have(r)]
        if todo:
            ensure_base(settings)
        print(f"{len(todo)} routes to run at settings {settings}, {args.workers} at a time", flush=True)
        with ThreadPoolExecutor(args.workers) as ex:
            new = [row for rows in ex.map(lambda r: run_route(r, args.change, settings), todo) for row in rows]
        for f in MODE.joinpath("raw").glob("od_transit_riders_base_*.csv"):
            f.unlink(missing_ok=True)
        if new:
            nd = pd.DataFrame(new)
            keys = set(zip(nd.route, nd.setting))
            keep = runs[[(r, s) not in keys for r, s in zip(runs.route, runs.setting)]] if len(runs) else runs
            runs = pd.concat([keep, nd])
            runs.sort_values(["route", "setting"]).to_csv(runs_path, index=False, lineterminator="\n")
    rank(runs[np.isclose(runs.trips_change, args.change)], cand, args.change, [s for s in SETTINGS if s in set(runs.setting)])


def rank(runs, cand, change, settings):
    """One row per route: the added hours and cost, the commuters' and other riders' time saved and the benefit-cost
    ratio at each setting, and the rank at each."""
    rate = cost_per_hour()
    national, by_income, by_earnings = values_of_time()
    print(f"Value of an hour of riding time: ${by_income:.2f} scaled by household income, ${by_earnings:.2f} by earnings, "
          f"${national:.2f} national (2023 dollars)")
    shares, commute_share = band_shares()
    hw = pd.read_csv(HEADWAYS, dtype={"route": str})
    hw = hw[hw.agency_feed == "king_county_metro"].set_index("route")
    headways = {r: {b: (x[f"headway_{b}_min"] if pd.notna(x[f"headway_{b}_min"]) else np.inf) for b in BANDS} for r, x in hw.iterrows()}
    first = runs.groupby("route")[["added_revenue_hours_morning_window", "added_revenue_hours_weekday"]].first()
    d = cand[cand.route.isin(first.index)].copy()
    d["added_revenue_hours_weekday"] = d.route.map(first.added_revenue_hours_weekday)
    d["added_cost_weekday"] = d.added_revenue_hours_weekday * rate
    # Screen: the model counts only commuters between tracts for two hours, so its boardings on a route can't be more
    # than a share of the route's weekday rides. Where they exceed half, the model's riders on that route are not credible.
    d["modelled_boardings_share_of_rides"] = d.morning_boardings / d.rides_fall_2024
    d["ranked"] = d.modelled_boardings_share_of_rides <= MAX_SHARE_OF_RIDES
    for name in settings:
        r = runs[runs.setting == name].set_index("route")
        k = f"_{name}"
        d["commuter_hours_saved" + k] = d.route.map(r.commuter_hours_saved)
        d["loss_dropped_hours" + k] = d.route.map(r.loss_dropped_hours)
        d["other_riders_hours_saved" + k] = [other_riders_hours(rt, rd, change, SETTINGS[name]["wait_min"], headways, shares, commute_share)
                                             for rt, rd in zip(d.route, d.rides_fall_2024)]
        d["hours_saved" + k] = d["commuter_hours_saved" + k] + d["other_riders_hours_saved" + k].fillna(0)
        d["benefit_cost_ratio" + k] = d["hours_saved" + k] * by_income / d.added_cost_weekday
        d["benefit_cost_ratio_commuters_only" + k] = d["commuter_hours_saved" + k] * by_income / d.added_cost_weekday
        d["benefit_cost_ratio_us_value" + k] = d["hours_saved" + k] * national / d.added_cost_weekday
        d["new_commuters" + k] = d.route.map(r.transit_commuters_change)
        d["rank" + k] = d.loc[d.ranked, "benefit_cost_ratio" + k].rank(ascending=False, method="min")
    bcr = d[[f"benefit_cost_ratio_{n}" for n in settings]]
    d["pays_back"] = np.select([bcr.min(axis=1) >= 1, bcr.max(axis=1) >= 1], ["at every setting", "only at higher weights"], "at none")
    head = f"_{HEADLINE}" if HEADLINE in settings else f"_{settings[0]}"
    d = d.sort_values(["ranked", "benefit_cost_ratio" + head], ascending=[False, False])
    cols = ["route", "morning_boardings", "rides_fall_2024", "modelled_boardings_share_of_rides", "platform_hours_fall_2024",
            "added_revenue_hours_weekday", "added_cost_weekday", "ranked", "pays_back"]
    for name in settings:
        k = f"_{name}"
        cols += ["commuter_hours_saved" + k, "other_riders_hours_saved" + k, "hours_saved" + k, "loss_dropped_hours" + k,
                 "benefit_cost_ratio" + k, "benefit_cost_ratio_commuters_only" + k, "benefit_cost_ratio_us_value" + k,
                 "new_commuters" + k, "rank" + k]
    out = d[cols].copy()
    for c in cols[5:]:
        if c in ("ranked", "pays_back"):
            continue
        out[c] = out[c].round(3 if "ratio" in c else 0 if ("rank" in c or "cost" in c or "new_commuters" in c) else 1)
    out["modelled_boardings_share_of_rides"] = out.modelled_boardings_share_of_rides.round(3)
    out.loc[~out.ranked, [c for c in cols if c.startswith("rank_")]] = np.nan
    out.to_csv(HERE / "service_priorities.csv", index=False, lineterminator="\n")
    ok = d[d.ranked]
    print(f"{len(out)} routes at {change:+.0%} trips and ${rate:.2f} an hour; wrote service_priorities.csv")
    print(f"{int(d.ranked.sum())} ranked; {int((~d.ranked).sum())} not ranked (modelled boardings over "
          f"{MAX_SHARE_OF_RIDES:.0%} of Metro's weekday rides)")
    print(f"commute share of transit trips assumed {commute_share:.2f}; shares of other trips by band "
          f"{ {b: round(v, 3) for b, v in shares.items()} }")
    for name in settings:
        k = f"_{name}"
        print(f"setting {name} {SETTINGS[name]}: {int((ok['benefit_cost_ratio' + k] >= 1).sum())} routes with benefit-cost ratio >= 1 "
              f"(median {ok['benefit_cost_ratio' + k].median():.2f}); {ok['commuter_hours_saved' + k].sum():.0f} commuter hours + "
              f"{ok['other_riders_hours_saved' + k].sum():.0f} other riders' hours a weekday for ${ok.added_cost_weekday.sum():,.0f}")
    print(ok.pays_back.value_counts().to_string())
    print(out.head(15).to_string(index=False))


if __name__ == "__main__":
    main()
