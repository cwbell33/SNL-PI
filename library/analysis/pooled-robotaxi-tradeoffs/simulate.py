"""What pooling robotaxi rides would do in Seattle: a day of rides, solo and pooled, with the fewest cars that keep every wait under 10 minutes.
Needs numpy, scipy and numba. About 5 minutes on four cores.

    python library/datasets/psrc-household-travel-survey/seattle_trips.py     (once: downloads the survey trips, which can't be committed)
    python library/analysis/pooled-robotaxi-tradeoffs/simulate.py

Method: rides are drawn from surveyed trips inside Seattle, then handed out one at a time, as they are requested, to the car that can take them
for the least extra driving and waiting. Pooled rides go into a car with another party only if nobody's ride gets longer than the limit. This is the
insertion method used in the ride-sharing papers named in README.md. Writes runs.csv.
"""
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
sys.path.insert(0, str(DATA / "psrc-household-travel-survey"))
MPH = {"local": 14, "major": 22, "state highway": 35, "interstate": 50}  # free-flowing, before SLOWER
SLOWER = 1.5     # fits surveyed car trips inside Seattle: minutes reported = 5 + 1.5 times the network's minutes. Checked by --speeds
GROW, DAYS = 4, 6  # the fleet grows for four days, until about 97% of waits are under MAX_WAIT. It is then fixed, and the sixth day is measured
PER_TRACT = 10   # street corners used as addresses in each census tract
LOTS = 25        # places cars go to park when they may not wait at the curb
MAX_WAIT = 10.0  # minutes
PICKUP, DROPOFF = 1.0, 0.5  # minutes stopped
WAIT_WEIGHT = 0.25  # a minute of anyone's extra time counts as this much of a minute of driving when picking a car
MAX_STOPS = 6    # at most three parties promised to one car
CACHE = HERE / "raw" / "network.npz"


@njit(cache=True)
def along(order, before, step):
    """Miles along each fastest route, from the routes' last links."""
    miles = np.zeros(len(order))
    for k in order:
        if before[k] >= 0:
            miles[k] = miles[before[k]] + step[k]
    return miles


def network():
    """Minutes and miles between every pair of addresses by the fastest route, and each address's tract."""
    if CACHE.exists():
        z = np.load(CACHE)
        return z["minutes"], z["miles"], z["tract"]
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    corners = list(csv.DictReader(open(DATA / "seattle-street-network" / "corners.csv")))
    at = {c["corner"]: i for i, c in enumerate(corners)}
    best = {}
    for s in csv.DictReader(open(DATA / "seattle-street-network" / "streets.csv")):
        a, b, m = at[s["from_corner"]], at[s["to_corner"]], max(float(s["miles"]), 0.001)
        t = 60 * m / MPH[s["kind"]]
        for k in ((a, b), (b, a)):
            if k not in best or t < best[k][0]:
                best[k] = (t, m)
    i, j = np.array(list(best)).T
    t, m = np.array(list(best.values())).T
    n = len(corners)
    graph, length = csr_matrix((t, (i, j)), (n, n)), {}
    for k, (_, miles) in best.items():
        length[k] = miles
    rng, spots, tract = np.random.default_rng(1), [], []
    by_tract = {}
    for k, c in enumerate(corners):
        if c["tract"] and c["on_a_street"] == "1":
            by_tract.setdefault(c["tract"], []).append(k)
    for name in sorted(by_tract):
        for k in rng.choice(by_tract[name], min(PER_TRACT, len(by_tract[name])), replace=False):
            spots.append(k)
            tract.append(int(name))
    spots, minutes, miles = np.array(spots), [], []
    for part in np.array_split(spots, 20):
        far, before = dijkstra(graph, indices=part, return_predecessors=True)
        for r in range(len(part)):
            step = np.array([length.get((p, k), 0.0) if p >= 0 else 0.0 for k, p in enumerate(before[r])])
            minutes.append(far[r][spots])
            miles.append(along(np.argsort(far[r]), before[r], step)[spots])
    minutes, miles, tract = np.array(minutes, np.float32), np.array(miles, np.float32), np.array(tract)
    assert np.isfinite(minutes).all()
    CACHE.parent.mkdir(exist_ok=True)
    np.savez(CACHE, minutes=minutes, miles=miles, tract=tract)
    return minutes, miles, tract


def surveyed(tract):
    """Trips by car, transit, Uber, Lyft or taxi inside Seattle: tracts, start minute, weight for one group of travelers, miles and minutes reported."""
    import seattle_trips
    known, rows = set(tract.tolist()), []
    for t in seattle_trips.trips():
        if t["kind"] in ("car", "transit", "Uber, Lyft or taxi") and t["origin_tract_2020"] in known and t["dest_tract_2020"] in known:
            rows.append((t["origin_tract_2020"], t["dest_tract_2020"], 60 * t["depart_time_hour"] + t["depart_time_minute"], t["trip_weight"] / t["travelers"] / 2,
                         t["distance_miles"] or 0, t["duration_minutes"] or 0, t["kind"] == "car"))
    return np.array(rows, float)


def requests(rides, willing, tract, trips, seed):
    """One day of rides in time order: start minute, from, to, and whether the riders accept sharing."""
    rng = np.random.default_rng(seed)
    k = rng.choice(len(trips), rides, p=trips[:, 3] / trips[:, 3].sum())
    spots = {t: np.flatnonzero(tract == t) for t in np.unique(tract)}
    a = np.array([rng.choice(spots[int(t)]) for t in trips[k, 0]])
    b = np.array([rng.choice(spots[int(t)]) for t in trips[k, 1]])
    same = a == b
    while same.any():
        b[same] = [rng.choice(spots[int(t)]) for t in trips[k[same], 1]]
        same = a == b
    when = (trips[k, 2] + rng.uniform(-15, 15, rides)) % 1440  # people round their start times
    order = np.argsort(when, kind="stable")
    return when[order], a[order], b[order], (rng.random(rides) < willing)[order]


@njit(cache=True)
def day(when, a, b, share, T, M, extra, seats, lots, grow, days, wait_weight):
    """Runs the same day `days` times over, so cars start the measured (last) day where a day of work left them. extra: longest delay from sharing.
    lots: empty, or the only places an idle car may stand."""
    n = len(when)
    cap = n // 3 + 500
    A, B, frac = np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap)  # a moving car is `frac` of the way from A to B
    now = np.zeros(cap)                                                             # time of that position
    S = np.zeros((cap, MAX_STOPS), np.int64)                                        # promised stops: +ride+1 pick up, -(ride+1) drop off
    L, inside = np.zeros(cap, np.int64), np.zeros(cap, np.int64)
    going = np.full(cap, -1)                                                        # lot an idle car is driving to
    cars = 0
    picked, dropped = np.zeros(n), np.zeros(n)
    miles = np.zeros(4)      # by parties inside: 0, 1, 2, 3
    to_lot = 0.0
    busy = np.zeros(288)     # minutes of car time not idle, by 5 minutes
    parked_at = np.zeros(288)
    matched = np.zeros(n, np.bool_)
    late = 0
    plan, best_plan = np.zeros(MAX_STOPS + 2, np.int64), np.zeros(MAX_STOPS + 2, np.int64)

    for r0 in range(n * days):
        r, clock = r0 % n, when[r0 % n] + 1440 * (r0 // n)
        if r == 0:
            miles[:] = 0; to_lot = 0.0; busy[:] = 0; matched[:] = False; late = 0
        pick, best, best_n = -1, 1e18, 0
        for v in range(cars):
            # move the car up to now
            while L[v] > 0 or going[v] >= 0:
                stop = S[v, 0]
                to = going[v] if L[v] == 0 else (a[stop - 1] if stop > 0 else b[-stop - 1])
                leg = (1 - frac[v]) * T[A[v], to] + frac[v] * T[B[v], to]
                mi = (1 - frac[v]) * M[A[v], to] + frac[v] * M[B[v], to]
                if frac[v] > 0 and to == B[v]:
                    leg, mi = (1 - frac[v]) * T[A[v], to], (1 - frac[v]) * M[A[v], to]
                if now[v] + leg <= clock:
                    if L[v] == 0:
                        to_lot += mi; miles[0] += mi
                        spend(busy, now[v], now[v] + leg)
                        now[v] += leg; A[v] = B[v] = to; frac[v] = 0; going[v] = -1
                        continue
                    miles[inside[v]] += mi
                    ride = abs(stop) - 1
                    end = now[v] + leg
                    if stop > 0:
                        picked[ride] = end; end += PICKUP; inside[v] += 1
                    else:
                        dropped[ride] = end; end += DROPOFF; inside[v] -= 1
                    spend(busy, now[v], end)
                    now[v] = end; A[v] = B[v] = to; frac[v] = 0
                    for k in range(L[v] - 1):
                        S[v, k] = S[v, k + 1]
                    L[v] -= 1
                    if L[v] == 0 and len(lots) > 0:
                        near = lots[0]
                        for x in lots:
                            if T[to, x] < T[to, near]:
                                near = x
                        going[v] = near if near != to else -1
                else:
                    if leg > 0 and clock > now[v]:
                        done = (clock - now[v]) / leg
                        miles[inside[v]] += mi * done
                        if L[v] == 0:
                            to_lot += mi * done
                        spend(busy, now[v], clock)
                        if to == B[v] and frac[v] > 0:
                            frac[v] += (1 - frac[v]) * done
                        else:
                            # it turned off mid-block: carry on from whichever end it was nearer, with the travel time left unchanged
                            left, near, far = leg * (1 - done), A[v], B[v]
                            if frac[v] >= 0.5:
                                near, far = far, near
                            if T[near, to] < left:
                                near = far if T[far, to] > T[near, to] else near
                            A[v] = near; B[v] = to
                            frac[v] = max(0.0, 1 - left / T[near, to]) if T[near, to] > 0 else 0.0
                        now[v] = clock
                    break
            start = max(now[v], clock)  # a car stopped at the curb leaves when its riders are in
            # quickest it could get here
            here = start + (1 - frac[v]) * T[A[v], a[r]] + frac[v] * T[B[v], a[r]]
            if L[v] == 0:
                wait = here - clock
                if wait <= MAX_WAIT:
                    cost = wait + wait_weight * wait
                    if cost < best:
                        best, pick, best_n = cost, v, 2
                        best_plan[0], best_plan[1] = r + 1, -(r + 1)
                continue
            if here - clock > MAX_WAIT or L[v] + 2 > MAX_STOPS:
                continue
            sharing = share[r] and extra > 0
            for k in range(L[v]):
                if not share[abs(S[v, k]) - 1]:
                    sharing = False
            old, _ = follow(S[v], L[v], start, A[v], B[v], frac[v], inside[v], clock, a, b, when, picked, T, extra, seats, True)
            first = 0 if sharing else L[v]
            for p in range(first, L[v] + 1):
                for q in range(p + 1, L[v] + 2):
                    k0 = 0
                    for k in range(L[v] + 2):
                        if k == p:
                            plan[k] = r + 1
                        elif k == q:
                            plan[k] = -(r + 1)
                        else:
                            plan[k] = S[v, k0]; k0 += 1
                    end, delay = follow(plan, L[v] + 2, start, A[v], B[v], frac[v], inside[v], clock, a, b, when, picked, T, extra, seats, False)
                    if end < 0:
                        continue
                    cost = end - old - T[a[r], b[r]] + wait_weight * (delay - old_delay(S[v], L[v], start, A[v], B[v], frac[v], inside[v], clock, a, b, when, picked, T))
                    if cost < best:
                        best, pick, best_n = cost, v, L[v] + 2
                        best_plan[:] = plan
        if pick < 0 and r0 >= n * grow:  # nobody can come in time and the fleet is full: the soonest car after it finishes what it promised
            late += 1
            for v in range(cars):
                if L[v] + 2 <= MAX_STOPS:
                    for k in range(L[v]):
                        plan[k] = S[v, k]
                    plan[L[v]] = r + 1; plan[L[v] + 1] = -(r + 1)
                    end, _ = follow(plan, L[v] + 2, max(now[v], clock), A[v], B[v], frac[v], inside[v], clock, a, b, when, picked, T, extra, seats, True)
                    if end < best:
                        best, pick, best_n = end, v, L[v] + 2
                        best_plan[:] = plan
        elif pick < 0:  # still growing: add a car here
            pick = cars; cars += 1
            A[pick] = B[pick] = a[r]; now[pick] = clock; frac[pick] = 0; L[pick] = 0; going[pick] = -1; inside[pick] = 0
            best_n = 2; best_plan[0], best_plan[1] = r + 1, -(r + 1)
        now[pick] = max(now[pick], clock)
        L[pick] = best_n
        going[pick] = -1
        for k in range(best_n):
            S[pick, k] = best_plan[k]
        # who shares part of the ride with someone
        load = inside[pick]
        for k in range(best_n):
            load += 1 if S[pick, k] > 0 else -1
            if load >= 2:
                for j in range(best_n):
                    if S[pick, j] < 0:
                        x = -S[pick, j] - 1
                        # x is inside during step k?
                        on = False
                        for i in range(k + 1):
                            if S[pick, i] == x + 1:
                                on = True
                        off = False
                        for i in range(k + 1):
                            if S[pick, i] == -(x + 1):
                                off = True
                        was = True
                        for i in range(best_n):
                            if S[pick, i] == x + 1:
                                was = False
                        if (on or was) and not off:
                            matched[x] = True
    return cars, picked, dropped, miles, to_lot, busy, matched, late


@njit(cache=True)
def spend(busy, start, end):
    t = start
    while t < end:
        k = int(t // 5)
        upto = min(end, (k + 1) * 5.0)
        if upto <= t:
            break
        busy[k % 288] += upto - t
        t = upto


@njit(cache=True)
def follow(stops, many, start, A, B, frac, inside, clock, a, b, when, picked, T, extra, seats, free):
    """When a plan would finish and everyone's waiting and riding, or -1 if it breaks a promise."""
    t, here, load, delay = start, -1, inside, 0.0
    for k in range(many):
        s = stops[k]
        ride = abs(s) - 1
        to = a[ride] if s > 0 else b[ride]
        if here < 0:
            leg = (1 - frac) * T[A, to] + frac * T[B, to] if not (frac > 0 and to == B) else (1 - frac) * T[A, to]
        else:
            leg = T[here, to]
        t += leg
        if s > 0:
            asked = clock - (clock - when[ride]) % 1440
            wait = t - asked
            load += 1
            if not free and (wait > MAX_WAIT + 1e-6 or load > seats):
                return -1.0, 0.0
            delay += wait
            t += PICKUP
        else:
            got = -1.0
            leave = 0.0
            for j in range(k):
                if stops[j] == ride + 1:
                    got = 1.0
            if got > 0:  # picked up in this plan: ride time is worked out from the start
                leave = board(stops, k, start, A, B, frac, a, b, T, ride)
            else:
                leave = picked[ride]
            over = t - leave - PICKUP - T[a[ride], b[ride]]
            if not free and over > extra + 1e-6 and extra > 0:
                return -1.0, 0.0
            delay += over
            load -= 1
            t += DROPOFF
        here = to
    return t, delay


@njit(cache=True)
def board(stops, many, start, A, B, frac, a, b, T, ride):
    t, here = start, -1
    for k in range(many):
        s = stops[k]
        x = abs(s) - 1
        to = a[x] if s > 0 else b[x]
        if here < 0:
            t += (1 - frac) * T[A, to] + frac * T[B, to] if not (frac > 0 and to == B) else (1 - frac) * T[A, to]
        else:
            t += T[here, to]
        if s == ride + 1:
            return t
        t += PICKUP if s > 0 else DROPOFF
        here = to
    return t


@njit(cache=True)
def old_delay(stops, many, start, A, B, frac, inside, clock, a, b, when, picked, T):
    return follow(stops, many, start, A, B, frac, inside, clock, a, b, when, picked, T, 0.0, 9, True)[1]


def run(job):
    rides, willing, extra, seats, curb, seed, grow, weight = job
    began = time.time()
    minutes, miles, tract = network()
    minutes = minutes * np.float32(SLOWER)
    trips = surveyed(tract)
    when, a, b, share = requests(rides, willing, tract, trips, seed)
    lots = np.zeros(0, np.int64)
    if not curb:  # lots near the most rides: pick the spot that helps most, again and again
        want, near = np.bincount(b, minlength=len(tract)).astype(np.float32), np.full(len(tract), 1e9, np.float32)
        for _ in range(LOTS):
            k = int((np.minimum(near[None, :], minutes.T) @ want).argmin())
            lots = np.append(lots, k)
            near = np.minimum(near, minutes[:, k])
    direct = miles[a, b].sum()
    cars, picked, dropped, drove, to_lot, busy, matched, late = day(when, a, b, share, minutes, miles, float(extra), seats, lots, grow, DAYS, weight)
    # rides still under way when the day ends finish after it: use only rides asked for before 11 pm for the riders' times
    assert abs(drove[1] - direct) < 0.02 * direct or extra > 0, "solo cars should drive exactly the riders' own miles"
    ok = (when < 1380) & (dropped > picked)
    wait = (picked - when + 720)[ok] % 1440 - 720
    over = (dropped - picked)[ok] - PICKUP - minutes[a, b][ok]
    assert over.max() < extra + 0.5, f"a ride ran {over.max():.1f} minutes long"
    moving = busy / 5
    return {"rides": rides, "willing_to_share": willing, "longest_extra_minutes": extra, "parties_at_once": seats, "idle_cars_wait": "at the curb" if curb else "in lots", "seed": seed, "days_growing": grow, "wait_weight": weight,
            "cars": cars, "waits_over_10_minutes": round(late / rides, 4), "rides_per_car": round(rides / cars, 1), "vehicle_miles_per_ride": round(drove.sum() / rides, 3),
            "empty_miles_per_ride": round(drove[0] / rides, 3), "to_parking_miles_per_ride": round(to_lot / rides, 3), "direct_miles_per_ride": round(direct / rides, 3),
            "empty_share": round(drove[0] / drove.sum(), 4), "matched_share": round(matched.mean(), 4), "average_wait": round(wait.mean(), 2), "longest_wait": round(wait.max(), 1),
            "wait_95": round(np.quantile(wait, 0.95), 2), "average_extra_ride": round(over.mean(), 2),
            "extra_ride_if_matched": round(over[matched[ok]].mean(), 2) if matched.any() else 0, "longest_extra_ride": round(over.max(), 1), "direct_minutes": round(float(minutes[a, b].mean()), 2),
            "parked_average": round(cars - moving.mean()), "parked_midday": round(cars - moving[120:180].mean()), "parked_night": round(cars - moving[24:48].mean()),
            "parked_fewest": round(cars - moving.max()), "seconds": round(time.time() - began, 1)}  # the longest wait shows the 10-minute promise held


def speeds():
    """How the network's minutes compare with what people in the survey reported for car trips between the same tracts."""
    minutes, miles, tract = network()
    spots = {t: np.flatnonzero(tract == t) for t in np.unique(tract)}
    t = surveyed(tract)
    t = t[(t[:, 6] == 1) & (t[:, 4] > 0) & (t[:, 4] < 25) & (t[:, 5] >= 2) & (t[:, 5] < 120) & (t[:, 0] != t[:, 1])]
    pick = [np.ix_(spots[o], spots[d]) for o, d in t[:, :2]]
    free, far, w = np.array([minutes[k].mean() for k in pick]), np.array([miles[k].mean() for k in pick]), t[:, 3]
    fit = np.linalg.lstsq(np.c_[np.ones(len(t)), free] * np.sqrt(w)[:, None], t[:, 5] * np.sqrt(w), rcond=None)[0]
    mean = lambda v: (v * w).sum() / w.sum()
    print(f"{len(t):,} car trips. Miles: survey {mean(t[:, 4]):.2f}, network {mean(far):.2f}. Minutes reported = {fit[0]:.1f} + {fit[1]:.2f} times the network's {mean(free):.1f}")


def main():
    if "--speeds" in sys.argv:
        return speeds()
    base = dict(rides=20000, willing=1, extra=5, seats=2, curb=True, seed=1, grow=GROW, weight=WAIT_WEIGHT)
    vary = [dict(rides=n, extra=e) for n in (125000, 60000, 5000, 20000) for e in (0, 5)]                  # how busy the service is
    vary += [dict(extra=e, seats=k) for e, k in ((2.5, 2), (10, 2), (10, 3))]                              # how much delay riders accept
    vary += [dict(willing=w) for w in (0.1, 0.25, 0.5)]                                                    # how many riders accept sharing
    vary += [dict(curb=False, extra=e) for e in (0, 5)]                                                    # no waiting at the curb
    vary += [dict(seed=k, extra=e) for k in (2, 3) for e in (0, 5)]                                        # other random days
    vary += [dict(grow=2, extra=e) for e in (0, 5)] + [dict(weight=1.0, extra=e) for e in (0, 5)]          # do our own settings matter?
    network()
    run(tuple({**base, "rides": 500}.values()))  # compile once, before the workers start
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(run, [tuple({**base, **v}.values()) for v in vary]))
    with open(HERE / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, [k for k in rows[0] if k != "seconds"], lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("slowest run, seconds:", max(r["seconds"] for r in rows))


if __name__ == "__main__":
    main()
