"""Time saved for the riders a route already has, from more service at one time of day, against the cost.

Run from the repository folder (needs the transit map's feeds and the Metro, NHTS, NTD, USDOT and ACS income datasets):

    python library/analysis/puget-sound-transit-service-priorities/off_peak_existing_riders.py [--timing=nhts]

For every King County Metro route that runs in a part of the weekday (early 5:00-6:45, morning peak 6:45-8:45, midday 8:45-15:00, PM 15:00-18:30,
evening 18:30-22:00, night 22:00-5:00) with a gap between trips (headway) longer than a target but no more than 60 minutes (so the route runs through that part of the day), it adds the trips that bring the headway down to
the target (15 or 30 minutes) in that part of the day, in each direction. Riders already on the route (not new ones: no demand response) wait
less. Per boarding the wait is half the headway, at most 30 minutes (as in transit_assign.py); a route's boardings are its average weekday rides
in fall 2024 (Metro's System Evaluation, all purposes), spread over the parts of the day it runs (renormalised over the parts it serves) by the timing of
weekday transit trips in the PSRC household travel survey, 2017-2025, weighted ([transit_trips_by_period.csv](../../datasets/psrc-household-travel-survey/));
--timing=nhts uses NHTS 2022's national timing instead, commutes and other trips separately and combined by the survey's share of commutes, as the first
version did (outputs with _nhts_timing in their names).
Cost is the added trips times the route's scheduled revenue hours per trip (the timetable's first departure to last arrival, summed over the
weekday, divided by the trips) at the NTD cost per revenue hour. Benefit is clock hours of waiting saved at the Seattle-scaled value of time ($27.68
an hour), and, as a second figure, the same hours counted at PERCEIVED times that (the mode-choice model's weight on morning waiting in minutes of
riding per minute, about 1.6; its off-peak weight is not estimated well, so this is an assumption). Writes off_peak_existing_riders.csv (one row
per route, part of the day and target) and off_peak_existing_riders_summary.csv (by part of the day and target).
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
sys.path.insert(0, str(TRANSIT))
sys.path.insert(0, str(HERE))
import service_priorities as sp  # noqa: E402
import transit_assign as ta  # noqa: E402

TIMING = "nhts" if "--timing=nhts" in sys.argv else "psrc"
SUFFIX = "_nhts_timing" if TIMING == "nhts" else ""
PSRC_PERIODS = ROOT / "library" / "datasets" / "psrc-household-travel-survey" / "transit_trips_by_period.csv"
TARGETS = [15.0, 30.0]
MAX_HEADWAY_NOW = 60.0  # only routes that already run at least hourly through the band (mean of directions)
PERCEIVED = 1.64  # minutes of riding per minute of waiting, the model's morning weight at a 35-minute ride (an assumption for the off-peak)
BANDS = {"early": ta.EXTRA_BANDS["early"], "peak": ta.EXTRA_BANDS["peak"], "midday": ta.EXTRA_BANDS["midday_full"],
         "pm": ta.PERIODS["pm"], "evening": ta.PERIODS["evening"], "night": ta.PERIODS["night"]}
# position of each band in transit_assign's departures list: PERIODS (midday, pm, evening, night), then EXTRA_BANDS (early, peak, midday_full)
POS = {"early": 4, "peak": 5, "midday": 6, "pm": 1, "evening": 2, "night": 3}


def shares(purpose):
    """Share of weekday transit trips of this purpose that start in each part of the day (NHTS 2022, national)."""
    d = pd.read_csv(sp.NHTS, dtype=str)
    d = d[d.purpose == purpose]
    h = {int(r.start_hour[:2]): float(r.weighted_share) for r in d.itertuples()}
    tot = sum(h.values())
    h = {k: v / tot for k, v in h.items()}
    return {"early": h[5] + 0.75 * h[6], "peak": 0.25 * h[6] + h[7] + 0.75 * h[8],
            "midday": 0.25 * h[8] + sum(h[x] for x in range(9, 15)), "pm": h[15] + h[16] + h[17] + 0.5 * h[18],
            "evening": 0.5 * h[18] + h[19] + h[20] + h[21], "night": sum(h[x] for x in (22, 23, 0, 1, 2, 3, 4))}


def psrc_shares():
    d = pd.read_csv(PSRC_PERIODS)
    return d[d.purpose == "all"].set_index("period").weighted_share.astype(float).to_dict()


def main():
    stops, routes, patterns, service, route_hours = ta.load_feeds()
    if TIMING == "nhts":
        _, commute_share = sp.band_shares()
        s_commute, s_other = shares("commute (home-based work)"), shares("other")
    else:
        commute_share, s_all = float("nan"), psrc_shares()
    cost, value = sp.cost_per_hour(), sp.values_of_time()[1]
    rides = pd.read_csv(sp.METRO, dtype={"route": str}).set_index("route").rides_fall_2024
    # per route and direction: the typical (median over stops) departures in each band, and the busiest stop's departures in the day
    cnt = defaultdict(lambda: defaultdict(list))
    for (route, direction, stop), v in service.items():
        cnt[(route, direction)]["all"].append(sum(v[POS[b]] for b in BANDS))
        for b in BANDS:
            cnt[(route, direction)][b].append(v[POS[b]])
    rows = []
    for rid, info in routes.items():
        if info["agency"] != "king_county_metro" or info["route"] not in rides.index or not np.isfinite(rides[info["route"]]):
            continue
        dirs = [d for (r, d) in cnt if r == rid]
        if not dirs:
            continue
        trips_day = sum(max(cnt[(rid, d)]["all"]) for d in dirs)
        hours_per_trip = route_hours.get(rid, 0.0) / trips_day if trips_day else 0.0
        n = {b: {d: float(np.median(cnt[(rid, d)][b])) for d in dirs} for b in BANDS}
        live = [b for b in BANDS if any(n[b][d] > 0 for d in dirs)]
        if TIMING == "nhts":
            tc, to = sum(s_commute[b] for b in live), sum(s_other[b] for b in live)
            if tc <= 0 or to <= 0:
                continue
            share = {b: commute_share * s_commute[b] / tc + (1 - commute_share) * s_other[b] / to for b in live}
        else:
            ta_ = sum(s_all[b] for b in live)
            if ta_ <= 0:
                continue
            share = {b: s_all[b] / ta_ for b in live}
        for b in live:
            lo, hi = BANDS[b]
            length = hi - lo
            boardings = rides[info["route"]] * share[b]
            for target in TARGETS:
                saved, added, ndir = 0.0, 0.0, 0
                for d in dirs:
                    if n[b][d] <= 0:
                        continue
                    h = length / n[b][d]
                    h2 = min(h, target)
                    added += max(length / h2 - n[b][d], 0.0)
                    saved += min(h / 2, ta.WAIT_CAP) - min(h2 / 2, ta.WAIT_CAP)
                    ndir += 1
                if added < 0.05:
                    continue  # already at or better than the target
                h_now = np.mean([length / n[b][d] for d in dirs if n[b][d] > 0])
                if h_now > MAX_HEADWAY_NOW:
                    continue  # the route runs in only part of this band: a case about longer hours, not frequency
                clock_hours = boardings * saved / ndir / 60
                c = added * hours_per_trip * cost
                rows.append({"route": info["route"], "band": b, "target_headway_min": target, "headway_now_min": round(h_now, 1),
                             "weekday_rides": round(rides[info["route"]]), "boardings_in_band": round(boardings, 1),
                             "added_trips": round(added, 2), "added_revenue_hours": round(added * hours_per_trip, 2),
                             "cost_dollars": round(c), "clock_hours_saved": round(clock_hours, 2),
                             "ratio_clock": round(clock_hours * value / c, 3) if c else np.nan,
                             "ratio_perceived": round(clock_hours * PERCEIVED * value / c, 3) if c else np.nan})
    d = pd.DataFrame(rows).sort_values(["target_headway_min", "ratio_clock"], ascending=[True, False])
    d.to_csv(HERE / f"off_peak_existing_riders{SUFFIX}.csv", index=False, lineterminator="\n")
    out = []
    for (t, b), g in d.groupby(["target_headway_min", "band"]):
        out.append({"target_headway_min": t, "band": b, "routes": len(g), "added_revenue_hours": round(g.added_revenue_hours.sum(), 1),
                    "cost_dollars": int(g.cost_dollars.sum()), "clock_hours_saved": round(g.clock_hours_saved.sum(), 1),
                    "ratio_clock": round(g.clock_hours_saved.sum() * value / g.cost_dollars.sum(), 3),
                    "ratio_perceived": round(g.clock_hours_saved.sum() * PERCEIVED * value / g.cost_dollars.sum(), 3),
                    "routes_with_ratio_clock_at_least_1": int((g.ratio_clock >= 1).sum())})
    s = pd.DataFrame(out)
    s.to_csv(HERE / f"off_peak_existing_riders_summary{SUFFIX}.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 220)
    print(f"value of time ${value:.2f}/h, cost ${cost:.2f}/revenue hour, timing {TIMING}, routes {d.route.nunique()}")
    print(s.to_string(index=False))
    for t in TARGETS:
        print(f"\nbest route-bands at {t:g} minutes")
        print(d[d.target_headway_min == t].head(12)[["route", "band", "headway_now_min", "weekday_rides", "boardings_in_band", "added_revenue_hours",
                                                      "cost_dollars", "clock_hours_saved", "ratio_clock", "ratio_perceived"]].to_string(index=False))


if __name__ == "__main__":
    main()
