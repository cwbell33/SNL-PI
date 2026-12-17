"""Time saved for the riders a route already has, from more service at one time of day, against the cost.

Run from the repository folder (needs the transit map's feeds and the Metro, PSRC survey, NHTS, NTD, USDOT and ACS income datasets):

    python library/analysis/puget-sound-transit-service-priorities/off_peak_existing_riders.py [--timing=nhts]

For every King County Metro route, direction and part of the weekday (early 5:00-6:45, morning peak 6:45-8:45, midday 8:45-15:00, PM 15:00-18:30,
evening 18:30-22:00, night 22:00-5:00), it reads the actual departure times at a typical stop (the one with the median number of departures in that
part of the day) and looks at the gaps between consecutive buses. A gap belongs to the part of the day its midpoint is in. Gaps longer than the target
(15 or 30 minutes) plus TOLERANCE_MIN, and no longer than MAX_GAP_MIN, are filled: each run of consecutive long gaps gets the fewest whole trips that
bring it to the target plus the tolerance or better, with the buses in the run re-spaced evenly between its first and last departure. Time before the
day's first bus, after its last, and in breaks longer than MAX_GAP_MIN is not waiting time and is not filled (longer service hours are a different
question). Until 2026-12-15 the headway was the length of the part of the day divided by the trips in it, which counted the time before the first bus
as a long wait and overstated the gaps, most of all in the early morning.

A route's boardings are its average weekday rides in fall 2024 (Metro's System Evaluation, all purposes), spread over its minutes of service in
proportion to when weekday transit trips happen: the PSRC household travel survey's share of trips in each part of the day (2017-2025, weighted), with
the survey's share by hour giving the shape inside each part. --timing=nhts uses NHTS 2022's national timing by hour instead (outputs with _nhts_timing
in their names). Within a route and direction they are spread over the stops in proportion to each stop's departures in that part of the day (we have no
boardings by stop). The added trips and the evened-out existing ones are carried to every stop they serve, and the waiting saved is worked out at each
stop from that stop's own gaps, so a gap that is only on a branch counts only for the riders there.

What a gap costs a rider (gap_cost): with buses up to PLAN_ABOVE_MIN apart people turn up without looking and wait half the gap; beyond that they plan
around the timetable, and each further minute costs half as much (Wardman 2004, "Public transport values of time", Transport Policy 11(4), section 2.1:
expected schedule delay is half expected wait time, so it rises at half the rate). The *_random columns are the same plans with everyone turning up at
random however long the gap, the assumption until 2026-12-16, kept as an upper case. New riders are not affected by this choice: the models that predict
them were fitted on half-the-headway waits, so the response uses those minutes.
Cost is the added trips times the route's scheduled revenue hours per trip (the timetable's first departure to last arrival, summed over the
weekday, divided by the trips) at the NTD cost per revenue hour. Benefit is those hours of waiting saved at the Seattle-scaled value of time ($27.68
an hour), and, as a second figure, the same hours counted at PERCEIVED times that (the mode-choice model's weight on morning waiting in minutes of
riding per minute, about 1.6; its off-peak weight is not estimated well, so this is an assumption). New riders: the non-commute model's response of transit trips to waiting (noncommute_wait_response.csv) is applied to the boardings
that are not on work trips (the survey's share in each part of the day), as a logit semi-elasticity per minute of waiting saved (for the riders in the
gaps that are filled), with its 95% range from the waiting coefficient's standard error; the commute model's morning waiting weight is applied the same way to
work trips in the early and peak bands (the morning trip to work; no response is counted for work trips at other times, or for a new commuter's trip home).
Each new rider gains half the minutes saved (rule of half).
Drivers: new riders take vehicles off the road (the survey's vehicles per car person-trip for other trips; the commute model's peak-hour vehicles per worker for work trips),
which speeds every other vehicle on the same roads by the road model's marginal external delay for each tract pair (equilibrium.py --skims-only --external:
the model's delay curve makes it 4 times the average delay; driver_hours_low takes a quarter of it, as for a linear curve), carried from 7-8 a.m. to the other
hours by the survey's car trips by hour. Writes off_peak_existing_riders.csv (one row per route, part of the day and target, with the gaps filled in
what_to_add, and in gap_at_busiest_stop whether those gaps are also there at the route's busiest stop: where they are not, they are on a branch or part of the
route, and the benefit is overstated because all of the route's riders are assumed to face them) and off_peak_existing_riders_summary.csv (by part of the day and target).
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
PSRC_HOURS = ROOT / "library" / "datasets" / "psrc-household-travel-survey" / "transit_trips_by_hour.csv"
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
TOLERANCE_MIN = 2.0  # a gap this little over the target already counts as meeting it (schedules run 31 or 32 minutes apart)
MAX_GAP_MIN = 65.0  # a longer gap is a break in service: a case about longer hours, not frequency
LEAD_IN_MIN = 15.0  # riders of the first bus of the day, or after a break: counted over this many minutes before it, and unaffected
PLAN_ABOVE_MIN = 15.0  # buses further apart than this and riders plan around the timetable (the threshold is our assumption)
PLANNED_RATE = 0.5  # how fast the cost of a gap rises beyond it, relative to turning up at random (Wardman 2004, section 2.1)
METRO_FEED = ta.FEEDS / "raw" / "gtfs_king_county_metro.zip"
PERCEIVED = 1.64  # minutes of riding per minute of waiting, the model's morning weight at a 35-minute ride (an assumption for the off-peak)
BANDS = {"early": ta.EXTRA_BANDS["early"], "peak": ta.EXTRA_BANDS["peak"], "midday": ta.EXTRA_BANDS["midday_full"],
         "pm": ta.PERIODS["pm"], "evening": ta.PERIODS["evening"], "night": ta.PERIODS["night"]}
DAY_START, DAY_MIN = 300, 1440


def demand_by_minute():
    """How weekday transit trips are spread over the minutes of the day: an array over clock minutes 0-1439 that sums to 1."""
    hour_of = lambda x: int(str(x)[:2])
    if TIMING == "nhts":
        _, commute_share = sp.band_shares()
        d = pd.read_csv(sp.NHTS, dtype=str)
        d = d[d.purpose.isin(["commute (home-based work)", "other"])].assign(h=lambda x: x.start_hour.map(hour_of), s=lambda x: x.weighted_share.astype(float))
        t = d.pivot(index="h", columns="purpose", values="s").reindex(range(24)).fillna(0)
        t = t / t.sum()
        hourly = (commute_share * t["commute (home-based work)"] + (1 - commute_share) * t["other"]).to_numpy()
        q = np.repeat(hourly / 60, 60)
        return q / q.sum()
    per = pd.read_csv(PSRC_PERIODS)
    per = per.pivot(index="period", columns="purpose", values="weighted_share").astype(float)
    # the share of transit trips that are work trips, as the period table's three columns imply it
    x, y = per["work"] - per["other"], per["all"] - per["other"]
    work = float((x * y).sum() / (x * x).sum())
    d = pd.read_csv(PSRC_HOURS, dtype=str).assign(h=lambda f: f.start_hour.map(hour_of), s=lambda f: f.weighted_share.astype(float))
    t = d.pivot(index="h", columns="purpose", values="s").reindex(range(24)).fillna(0)
    q = np.repeat((work * t["work"] + (1 - work) * t["other"]).to_numpy() / 60, 60)
    for b, (lo, hi) in BANDS.items():  # the period shares exactly, the hourly shares for the shape inside each
        m = np.arange(lo, hi) % DAY_MIN
        q[m] *= per.loc[b, "all"] / q[m].sum()
    return q / q.sum()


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


def timetable():
    """Metro's weekday service: {(route_id, direction): {stop_id: sorted minutes}}, the same as trips ({(route_id, direction): {trip_id: {stop_id: minute}}}),
    and each route and direction's usual headsign."""
    trips = ta.read(METRO_FEED, "trips.txt")
    trips = trips[trips.service_id.isin(ta.active_services(METRO_FEED))]
    st = ta.read(METRO_FEED, "stop_times.txt")[["trip_id", "departure_time", "stop_id"]].dropna()
    st = st.merge(trips[["trip_id", "route_id", "direction_id"]], on="trip_id")
    st["dep"] = st.departure_time.map(ta.minutes)
    st = st.drop_duplicates(["trip_id", "stop_id"])
    deps, runs = defaultdict(dict), defaultdict(dict)
    for (route_id, d, stop), g in st.groupby(["route_id", "direction_id", "stop_id"]):
        deps[(f"king_county_metro:{route_id}", d)][stop] = np.unique(g.dep.to_numpy())
    for (route_id, d, trip), g in st.groupby(["route_id", "direction_id", "trip_id"]):
        runs[(f"king_county_metro:{route_id}", d)][trip] = dict(zip(g.stop_id, g.dep))
    signs = {}
    for (route_id, d), g in trips.groupby(["route_id", "direction_id"]):
        mode = g.trip_headsign.dropna().mode()
        signs[(f"king_county_metro:{route_id}", d)] = mode.iloc[0] if len(mode) else f"direction {d}"
    return deps, runs, signs


def typical_stop(stops, lo, hi):
    """The stop with the median number of departures in the band; None if most stops have none."""
    def inside(t):
        return int((((t >= lo) & (t < hi)) | ((t < DAY_START) if lo == 22 * 60 else False)).sum())
    counted = sorted((inside(t), s) for s, t in stops.items())
    med = float(np.median([n for n, _ in counted]))
    if med <= 0:
        return None
    return min((c for c in counted if c[0] > 0), key=lambda c: (abs(c[0] - med), c[1]))[1]


def band_of(minute):
    m = minute + DAY_MIN if minute < DAY_START else minute
    for b, (lo, hi) in BANDS.items():
        if lo <= m < hi:
            return b
    return "night"


def riders_weight(lo, hi, q):
    """The share of the day's trips made from minute lo to minute hi."""
    t = np.arange(lo, hi, 0.25) + 0.125
    return float(q[t.astype(int) % DAY_MIN].sum() * 0.25)


def gap_cost(gap):
    """Minutes of waiting, or their equivalent in planning around the timetable, for a rider whose buses are `gap` minutes apart."""
    return (np.minimum(gap, PLAN_ABOVE_MIN) + PLANNED_RATE * np.maximum(gap - PLAN_ABOVE_MIN, 0)) / 2


def fill(run, target):
    """The departures after filling a run of long gaps (run: its departure times, both ends included)."""
    gaps = int(np.ceil((run[-1] - run[0]) / (target + TOLERANCE_MIN) - 1e-9))
    return np.linspace(run[0], run[-1], gaps + 1)


def long_at_busiest_stop(stops, run, target):
    """Whether a run of long gaps is also there at the route's busiest stop then. Where it is not, the gap is on a branch or part of the route only."""
    lo, hi = run[0], run[-1]
    busiest = max(stops.values(), key=lambda t: int(((t >= lo - LEAD_IN_MIN) & (t <= hi + LEAD_IN_MIN)).sum()))
    gaps = [b - a for a, b in zip(busiest[:-1], busiest[1:]) if lo <= (a + b) / 2 <= hi]
    return bool(gaps) and max(gaps) > target + TOLERANCE_MIN


def clock(minute):
    m = int(round(minute)) % DAY_MIN
    return f"{m // 60}:{m % 60:02d}"


def band_service(times, b, q):
    """The gaps of one stop's day that belong to band b, and the weight of the riders in them (lead-ins included)."""
    gaps, weight = [], 0.0
    for i, t in enumerate(times):
        if (i == 0 or t - times[i - 1] > MAX_GAP_MIN) and band_of(t) == b:
            weight += riders_weight(t - LEAD_IN_MIN, t, q)
        if i and t - times[i - 1] <= MAX_GAP_MIN and band_of((t + times[i - 1]) / 2) == b:
            gaps.append(i)
            weight += riders_weight(times[i - 1], t, q)
    return gaps, weight


def timetable_after(trips, anchor, plans):
    """Every stop's departures once the plans are in. plans: [(departures at the anchor stop now, after)], one per run of long gaps. The buses already
    in a run move to the nearest free slot of the even spacing and take their whole trip with them; each added trip copies the stops and running times
    of the nearest existing trip."""
    at_anchor = defaultdict(list)
    for trip, times in trips.items():
        if anchor in times:
            at_anchor[times[anchor]].append(trip)
    shift, added = {}, []
    for old, new in plans:
        taken = [int(round(j * (len(new) - 1) / (len(old) - 1))) for j in range(len(old))]
        for t, slot in zip(old, taken):
            for trip in at_anchor.get(t, []):
                shift[trip] = new[slot] - t
        for slot in sorted(set(range(len(new))) - set(taken)):
            near = old[np.argmin(np.abs(old - new[slot]))]
            template = max(at_anchor[near], key=lambda k: len(trips[k]))
            added.append({stop: t + new[slot] - near for stop, t in trips[template].items()})
    out = defaultdict(list)
    for trip, times in trips.items():
        for stop, t in times.items():
            out[stop].append(t + shift.get(trip, 0.0))
    for times in added:
        for stop, t in times.items():
            out[stop].append(t)
    return {stop: np.unique(t) for stop, t in out.items()}


def offsets_from(trips, anchor):
    """Each stop's usual running time from the anchor stop (negative before it), over the trips that serve both."""
    seen = defaultdict(list)
    for times in trips.values():
        if anchor in times:
            for stop, t in times.items():
                seen[stop].append(t - times[anchor])
    return {stop: float(np.median(v)) for stop, v in seen.items()}


def waits(times, t):
    """For riders there at minutes t: minutes to the next departure, and the gap they are in (nan before the first bus and after the last)."""
    i = np.searchsorted(times, t)
    inside = (i > 0) & (i < len(times))
    i = np.clip(i, 1, max(len(times) - 1, 1))
    if len(times) < 2:
        return np.full(len(t), np.nan), np.full(len(t), np.nan)
    return np.where(inside, times[i] - t, np.nan), np.where(inside, times[i] - times[i - 1], np.nan)


def savings_by_stop(before, after, offsets, plans, b, riders, q):
    """For each stop and run of long gaps: riders affected, and the minutes of waiting each saves, at random arrival and as valued (gap_cost).
    riders: the route direction's boardings in the band, spread over stops in proportion to their departures in it."""
    lo_b, hi_b = BANDS[b]
    weight = {}
    for stop, times in before.items():
        m = ((times >= lo_b) & (times < hi_b)) | ((times < DAY_START) if b == "night" else False)
        if m.sum():
            weight[stop] = int(m.sum())
    total = sum(weight.values())
    out = []
    for stop, n in weight.items():
        if stop not in offsets:
            continue  # no trip links this stop to the one the plan is drawn at: nothing changes here
        # the stop's gaps belong to the band by the anchor stop's clock, so a gap doesn't change band on the way down the route
        band_weight = band_service(before[stop] - offsets[stop], b, q)[1]
        spans = [(old[0] + offsets[stop], old[-1] + offsets[stop]) for old, _ in plans]
        band_weight = max(band_weight, sum(riders_weight(lo, hi, q) for lo, hi in spans))  # never more riders than the stop has
        if band_weight <= 0:
            continue
        density = riders * n / total / band_weight
        for lo, hi in spans:
            t = np.arange(lo, hi, 0.25) + 0.125
            w0, g0 = waits(before[stop], t)
            w1, g1 = waits(after[stop], t)
            ok = np.isfinite(w0) & np.isfinite(w1) & (g0 <= MAX_GAP_MIN)
            if not ok.any():
                continue
            r = density * q[t[ok].astype(int) % DAY_MIN] * 0.25
            if r.sum() <= 0:
                continue
            w0, g0, w1, g1 = w0[ok], g0[ok], w1[ok], g1[ok]
            random = float((r * (w0 - w1)).sum() / r.sum())
            valued = float((r * (w0 * gap_cost(g0) / (g0 / 2) - w1 * gap_cost(g1) / (g1 / 2))).sum() / r.sum())
            out.append((float(r.sum()), random, valued))
    return out


def main():
    _, routes, _, _, route_hours = ta.load_feeds()
    deps, trip_times, signs = timetable()
    q = demand_by_minute()
    wr = pd.read_csv(WAIT_RESPONSE).set_index("period")
    nonwork = nonwork_shares()
    semi_c, k_c = commute_response()  # k_c[(band, suffix)]: minutes of delay a new commuter in the band takes off the other drivers (model; "_high" for hours busier than 7-8)
    ext_nc = pd.read_csv(EXT_NONCOMMUTE).set_index("period")
    k_nc, k_nch = ext_nc.delay_saved_min_per_new_transit_trip.to_dict(), ext_nc.delay_saved_min_high.to_dict()
    cost, value = sp.cost_per_hour(), sp.values_of_time()[1]
    rides = pd.read_csv(sp.METRO, dtype={"route": str}).set_index("route").rides_fall_2024
    rows = []
    for rid, info in routes.items():
        if info["agency"] != "king_county_metro" or info["route"] not in rides.index or not np.isfinite(rides[info["route"]]):
            continue
        dirs = sorted(d for (r, d) in deps if r == rid)
        if not dirs:
            continue
        trips_day = sum(max(len(t) for t in deps[(rid, d)].values()) for d in dirs)
        hours_per_trip = route_hours.get(rid, 0.0) / trips_day if trips_day else 0.0
        service = {}  # (band, direction) -> (departures at the typical stop, the band's gaps, riders' weight)
        for b, (lo, hi) in BANDS.items():
            for d in dirs:
                anchor = typical_stop(deps[(rid, d)], lo, hi)
                if anchor is None:
                    continue
                times = deps[(rid, d)][anchor]
                gaps, weight = band_service(times, b, q)
                service[(b, d)] = (times, gaps, weight, anchor)
        total_weight = sum(v[2] for v in service.values())
        if total_weight <= 0:
            continue
        per_weight = rides[info["route"]] / total_weight  # boardings per unit of rider weight
        for b in BANDS:
            boardings = per_weight * sum(v[2] for k, v in service.items() if k[0] == b)
            if boardings <= 0:
                continue
            base_share = {"nw": nonwork[b], "cw": (1 - nonwork[b]) if b in COMMUTE_BANDS else 0.0}
            for target in TARGETS:
                clock_min, random_min, added, old_len, old_gaps, what, whole = 0.0, 0.0, 0, 0.0, 0, [], []
                nw = {k: 0.0 for k in ("_low", "_per_minute", "_high")}
                cw = dict(nw)
                new_min, new_min_random = 0.0, 0.0  # new trips x minutes saved
                for d in dirs:
                    if (b, d) not in service:
                        continue
                    times, gaps, weight, anchor = service[(b, d)]
                    runs = []
                    for i in gaps:
                        if times[i] - times[i - 1] <= target + TOLERANCE_MIN:
                            continue
                        if runs and runs[-1][-1] == i - 1:
                            runs[-1].append(i)
                        else:
                            runs.append([i])
                    if not runs:
                        continue
                    plans = []
                    for run in runs:
                        old = times[run[0] - 1:run[-1] + 1]
                        new_deps = fill(old, target)
                        plans.append((old, new_deps))
                        whole.append(long_at_busiest_stop(deps[(rid, d)], old, target))
                        k_added = len(new_deps) - len(old)
                        added += k_added
                        old_len += old[-1] - old[0]
                        old_gaps += len(old) - 1
                        what.append(f"+{k_added} toward {signs[(rid, d)]}, {clock(old[0])}-{clock(old[-1])}: every {(old[-1] - old[0]) / (len(old) - 1):.0f} min now, "
                                    f"{(new_deps[1] - new_deps[0]):.0f} after")
                    trips = trip_times[(rid, d)]
                    after = timetable_after(trips, anchor, plans)
                    for riders, random, valued in savings_by_stop(deps[(rid, d)], after, offsets_from(trips, anchor), plans, b, per_weight * weight, q):
                        clock_min += riders * valued
                        random_min += riders * random
                        for k in nw:  # the response is to half-the-headway minutes, which is what random is
                            a_nw = riders * base_share["nw"] * (np.exp(wr.loc[b, f"semi_elasticity{k}"] * random) - 1)
                            a_cw = riders * base_share["cw"] * (np.exp(semi_c[k] * random) - 1)
                            nw[k] += a_nw
                            cw[k] += a_cw
                            if k == "_per_minute":
                                new_min += (a_nw + a_cw) * valued
                                new_min_random += (a_nw + a_cw) * random
                if added < 1:
                    continue  # no gap in this part of the day is longer than the target
                clock_hours = clock_min / 60
                new = {k: nw[k] + cw[k] for k in nw}
                new_trips = new["_per_minute"]
                total_hours = clock_hours + 0.5 * new_min / 60  # the riders' time: those already there, and half for the new ones
                random_hours = (random_min + 0.5 * new_min_random) / 60
                # drivers' time: each new rider takes vehicles off the road, which speeds the other vehicles on its route
                kc = k_c.get((b, ""), 0.0)
                kch = k_c.get((b, "_high"), 0.0)
                driver_hours = (nw["_per_minute"] * k_nc[b] + cw["_per_minute"] * kc) / 60
                driver_hours_high = (nw["_per_minute"] * k_nch[b] + cw["_per_minute"] * kch) / 60
                c = added * hours_per_trip * cost
                rows.append({"route": info["route"], "band": b, "target_headway_min": target, "headway_now_min": round(old_len / old_gaps, 1),
                             "what_to_add": "; ".join(what),
                             "gap_at_busiest_stop": "yes" if all(whole) else "partly" if any(whole) else "no",
                             "wait_saved_min": round(clock_min / boardings, 2), "weekday_rides": round(rides[info["route"]]), "boardings_in_band": round(boardings, 1),
                             "added_trips": added, "added_revenue_hours": round(added * hours_per_trip, 2),
                             "cost_dollars": round(c), "clock_hours_saved": round(clock_hours, 2),
                             "ratio_clock": round(clock_hours * value / c, 3) if c else np.nan,
                             "ratio_perceived": round(clock_hours * PERCEIVED * value / c, 3) if c else np.nan,
                             "new_trips": round(new_trips, 2), "new_trips_low": round(new["_low"], 2), "new_trips_high": round(new["_high"], 2),
                             "new_commute_trips": round(cw["_per_minute"], 2), "new_noncommute_trips": round(nw["_per_minute"], 2),
                             "rider_hours": round(total_hours, 2), "rider_hours_random": round(random_hours, 2), "driver_hours": round(driver_hours, 3),
                             "driver_hours_low": round(driver_hours / BPR_EXPONENT, 3), "driver_hours_high": round(driver_hours_high, 3),
                             "ratio_clock_with_new_riders": round(total_hours * value / c, 3) if c else np.nan,
                             "ratio_all_users": round((total_hours + driver_hours) * value / c, 3) if c else np.nan,
                             "ratio_all_users_low": round((total_hours + driver_hours / BPR_EXPONENT) * value / c, 3) if c else np.nan,
                             "ratio_all_users_high": round((total_hours + driver_hours_high) * value / c, 3) if c else np.nan,
                             "ratio_all_users_random": round((random_hours + driver_hours) * value / c, 3) if c else np.nan,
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
                    "rider_hours": round(g.rider_hours.sum(), 1), "rider_hours_random": round(g.rider_hours_random.sum(), 1), "driver_hours": round(g.driver_hours.sum(), 2), "driver_hours_low": round(g.driver_hours_low.sum(), 2), "driver_hours_high": round(g.driver_hours_high.sum(), 2),
                    "ratio_clock_with_new_riders": round(g.rider_hours.sum() * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users": round((g.rider_hours.sum() + g.driver_hours.sum()) * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users_low": round((g.rider_hours.sum() + g.driver_hours_low.sum()) * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users_high": round((g.rider_hours.sum() + g.driver_hours_high.sum()) * value / g.cost_dollars.sum(), 3),
                    "ratio_all_users_random": round((g.rider_hours_random.sum() + g.driver_hours.sum()) * value / g.cost_dollars.sum(), 3)})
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
