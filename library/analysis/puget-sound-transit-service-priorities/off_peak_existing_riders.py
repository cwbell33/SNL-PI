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
riding per minute, about 1.6; its off-peak weight is not estimated well, so this is an assumption). New riders: the non-commute model's response of transit trips to waiting (noncommute_wait_response.csv) is applied to the boardings
that are not on work trips (the survey's share in each part of the day), as a logit semi-elasticity per minute of waiting saved, with its 95% range from the
waiting coefficient's standard error; the commute model's morning waiting weight is applied the same way to work trips in the early and peak bands (the morning trip to work;
no response is counted for work trips at other times, or for a new commuter's trip home). Each new rider gains half the minutes saved (rule of half).
Drivers: new riders take vehicles off the road (the survey's vehicles per car person-trip for other trips; the commute model's peak-hour vehicles per worker for work trips),
which speeds every other vehicle on the same roads in the peak hour by the road model's marginal external delay for each tract pair (equilibrium.py --skims-only --external:
the model's delay curve makes it 4 times the average delay; driver_hours_low takes a quarter of it, as for a linear curve). Counted for the 7-8 a.m. peak hour in the
peak band, and for the afternoon peak hour (17-18) as its mirror for other trips. Writes off_peak_existing_riders.csv (one row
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
WAIT_RESPONSE = ROOT / "library" / "analysis" / "puget-sound-noncommute-mode-choice" / "noncommute_wait_response.csv"
EXT_NONCOMMUTE = ROOT / "library" / "analysis" / "puget-sound-noncommute-mode-choice" / "noncommute_externality.csv"
EXT_COMMUTE = ROOT / "library" / "analysis" / "puget-sound-commute-mode-choice" / "commute_externality.csv"
COMMUTE_PARAMS = ROOT / "library" / "analysis" / "puget-sound-commute-mode-choice" / "log_model_parameters.csv"
DEPARTURES = ROOT / "library" / "datasets" / "puget-sound-tract-departure-times" / "departure_times_region.csv"
PROFILE = ROOT / "library" / "datasets" / "psrc-household-travel-survey" / "car_trips_by_hour.csv"
BPR_EXPONENT = 4.0  # the road model's delay curve: marginal external delay is this many times the average delay; 1 is the linear case (the low end)
# a commuter leaving at a given hour: ACS departure-time variable (half hour) -> the weekday hour whose road congestion applies, and the share of it that falls in each band
HALF_HOURS = {"B08302_003": (5, 0.0, 1.0), "B08302_004": (5, 0.0, 1.0), "B08302_005": (6, 0.0, 1.0), "B08302_006": (6, 0.0, 1.0), "B08302_007": (7, 0.0, 1.0),
              "B08302_008": (7, 0.0, 1.0), "B08302_009": (8, 0.0, 1.0), "B08302_010": (8, 0.0, 1.0)}
BAND_PARTS = {"early": {"B08302_003": 1.0, "B08302_004": 1.0, "B08302_005": 1.0, "B08302_006": 0.5},
              "peak": {"B08302_006": 0.5, "B08302_007": 1.0, "B08302_008": 1.0, "B08302_009": 1.0, "B08302_010": 0.5}}
COMMUTE_BANDS = ("early", "peak")  # the commute model's response is to waiting on the morning trip to work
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


def nonwork_shares():
    """Share of transit trips in each part of the day that are not work trips (neither end the workplace), from the survey's unweighted counts."""
    d = pd.read_csv(PSRC_PERIODS, dtype={"unweighted_trips": str})
    d["n"] = d.unweighted_trips.str.replace("<10", "5").astype(float)
    n = d.pivot(index="period", columns="purpose", values="n")
    return (n["other"] / (n["work"] + n["other"])).to_dict()


def commute_response():
    """The commute model's response of transit commuters to a minute of morning waiting saved (a logit semi-elasticity, with its 95% range), and
    the delay a new transit commuter takes off the other drivers, scaled from the average commuter to one leaving in the morning peak band."""
    cx = pd.read_csv(EXT_COMMUTE).set_index("measure").value
    f = float(cx["mean_one_minus_p_on_transit_commuters"])
    pc = pd.read_csv(COMMUTE_PARAMS).set_index("term")
    b, se = -float(pc.loc["wait_min", "coefficient"]), float(pc.loc["wait_min", "bootstrap_se"])
    semi = {"_per_minute": b * f, "_low": max(b - 1.96 * se, 0.0) * f, "_high": (b + 1.96 * se) * f}
    dep = pd.read_csv(DEPARTURES).set_index("variable").share_of_total.astype(float)
    ratio = pd.read_csv(PROFILE).ratio_to_7_to_8_am.astype(float).to_numpy()
    g = {"": np.minimum(ratio, 1.0) ** BPR_EXPONENT, "_high": ratio ** BPR_EXPONENT}  # how the 7-8 a.m. external delay carries to each hour (see fit_noncommute.py)
    k7 = float(cx["delay_saved_min_per_new_transit_commuter_leaving_7_to_8"])  # per new transit commuter who leaves between 7:00 and 7:59
    # a morning commuter in each band leaves at the hours of the ACS half-hours in it; the delay each takes off the others is the 7-8 figure scaled to that hour
    k = {}
    for band, parts in BAND_PARTS.items():
        weights = {v: dep[v] * share for v, share in parts.items()}
        total = sum(weights.values())
        for suffix, scale in g.items():
            k[(band, suffix)] = k7 * sum(weights[v] * scale[HALF_HOURS[v][0]] for v in weights) / total
    return semi, k


def main():
    stops, routes, patterns, service, route_hours = ta.load_feeds()
    wr = pd.read_csv(WAIT_RESPONSE).set_index("period")
    nonwork = nonwork_shares()
    semi_c, k_c = commute_response()  # k_c[(band, suffix)]: minutes of delay a new commuter in the band takes off the other drivers (model; "_high" for hours busier than 7-8)
    ext_nc = pd.read_csv(EXT_NONCOMMUTE).set_index("period")
    k_nc, k_nch = ext_nc.delay_saved_min_per_new_transit_trip.to_dict(), ext_nc.delay_saved_min_high.to_dict()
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
                dwait = saved / ndir  # minutes of waiting saved per boarding
                clock_hours = boardings * saved / ndir / 60
                # new riders: the non-commute model's response of transit trips to a shorter wait (semi-elasticity per minute, a logit), applied to the
                # boardings that are not on work trips; each gains half the minutes saved (rule of half). Work trips get no new riders here.
                base_nw = boardings * nonwork[b]
                base_w = boardings * (1 - nonwork[b]) if b in COMMUTE_BANDS else 0.0  # the work trips, where the commute model speaks
                nw = {k: base_nw * (np.exp(wr.loc[b, f"semi_elasticity{k}"] * dwait) - 1) for k in ("_low", "_per_minute", "_high")}
                cw = {k: base_w * (np.exp(semi_c[k] * dwait) - 1) for k in ("_low", "_per_minute", "_high")}
                new = {k: nw[k] + cw[k] for k in nw}
                new_trips = new["_per_minute"]
                total_hours = clock_hours + 0.5 * new_trips * dwait / 60  # the riders' time: those already there, and half for the new ones
                # drivers' time: each new rider takes vehicles off the road, which speeds the other vehicles on its route in the peak hour
                kc = k_c.get((b, ""), 0.0)
                kch = k_c.get((b, "_high"), 0.0)
                driver_hours = (nw["_per_minute"] * k_nc[b] + cw["_per_minute"] * kc) / 60
                driver_hours_high = (nw["_per_minute"] * k_nch[b] + cw["_per_minute"] * kch) / 60
                c = added * hours_per_trip * cost
                rows.append({"route": info["route"], "band": b, "target_headway_min": target, "headway_now_min": round(h_now, 1),
                             "wait_saved_min": round(dwait, 2), "weekday_rides": round(rides[info["route"]]), "boardings_in_band": round(boardings, 1),
                             "added_trips": round(added, 2), "added_revenue_hours": round(added * hours_per_trip, 2),
                             "cost_dollars": round(c), "clock_hours_saved": round(clock_hours, 2),
                             "ratio_clock": round(clock_hours * value / c, 3) if c else np.nan,
                             "ratio_perceived": round(clock_hours * PERCEIVED * value / c, 3) if c else np.nan,
                             "new_trips": round(new_trips, 2), "new_trips_low": round(new["_low"], 2), "new_trips_high": round(new["_high"], 2),
                             "new_commute_trips": round(cw["_per_minute"], 2), "new_noncommute_trips": round(nw["_per_minute"], 2),
                             "rider_hours": round(total_hours, 2), "driver_hours": round(driver_hours, 3),
                             "driver_hours_low": round(driver_hours / BPR_EXPONENT, 3), "driver_hours_high": round(driver_hours_high, 3),
                             "ratio_clock_with_new_riders": round(total_hours * value / c, 3) if c else np.nan,
                             "ratio_all_users": round((total_hours + driver_hours) * value / c, 3) if c else np.nan,
                             "ratio_all_users_low": round((total_hours + driver_hours / BPR_EXPONENT) * value / c, 3) if c else np.nan,
                             "ratio_all_users_high": round((total_hours + driver_hours_high) * value / c, 3) if c else np.nan,
                             "cost_per_new_trip": round(c / new_trips) if new_trips > 0.01 else np.nan})
    d = pd.DataFrame(rows).sort_values(["target_headway_min", "ratio_clock"], ascending=[True, False])
    d.to_csv(HERE / f"off_peak_existing_riders{SUFFIX}.csv", index=False, lineterminator="\n")
    out = []
    for (t, b), g in d.groupby(["target_headway_min", "band"]):
        out.append({"target_headway_min": t, "band": b, "routes": len(g), "added_revenue_hours": round(g.added_revenue_hours.sum(), 1),
                    "cost_dollars": int(g.cost_dollars.sum()), "clock_hours_saved": round(g.clock_hours_saved.sum(), 1),
                    "ratio_clock": round(g.clock_hours_saved.sum() * value / g.cost_dollars.sum(), 3),
                    "ratio_perceived": round(g.clock_hours_saved.sum() * PERCEIVED * value / g.cost_dollars.sum(), 3),
                    "routes_with_ratio_clock_at_least_1": int((g.ratio_clock >= 1).sum()),
                    "new_trips": round(g.new_trips.sum(), 1), "new_trips_low": round(g.new_trips_low.sum(), 1), "new_trips_high": round(g.new_trips_high.sum(), 1),
                    "cost_per_new_trip": round(g.cost_dollars.sum() / g.new_trips.sum()) if g.new_trips.sum() > 0.01 else np.nan,
                    "rider_hours": round(g.rider_hours.sum(), 1), "driver_hours": round(g.driver_hours.sum(), 2), "driver_hours_low": round(g.driver_hours_low.sum(), 2), "driver_hours_high": round(g.driver_hours_high.sum(), 2),
                    "ratio_clock_with_new_riders": round(g.rider_hours.sum() * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users": round((g.rider_hours.sum() + g.driver_hours.sum()) * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users_low": round((g.rider_hours.sum() + g.driver_hours_low.sum()) * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users_high": round((g.rider_hours.sum() + g.driver_hours_high.sum()) * value / g.cost_dollars.sum(), 3)})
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
