"""Time-varying tolls on every general lane of I-5 and I-90: a departure-time model of eight commutes.

Needs Python 3.9+, numpy and scipy. Run from the repository folder (about two minutes on 12 processors):

    python library/analysis/i5-i90-full-congestion-pricing/model.py

How it works
- Each commute is one highway with a bottleneck. Up to capacity, speed falls as cars per lane rise (Cook and Li's
  speed-density curve for I-405). Beyond capacity a queue forms and drains at capacity (Vickrey 1969).
- Potential drivers have different ideal arrival times and values of time. Each picks a five-minute departure slot, or
  doesn't use the highway, weighing driving time, being early or late, and the toll (nested logit). Costs of time and
  of being early or late are Cook and Li's estimates.
- How readily drivers leave the highway altogether is set so that a toll like SR 520's in 2012 cuts traffic by the 36%
  seen there.
- The number of potential drivers and their ideal arrival times are set so the untolled model matches WSDOT's 2024
  travel times and hours of slow traffic. Tolls are then chosen, in 30-minute steps, to give the most net benefit.

Writes baseline_fit.csv, results.csv, by_value_of_time.csv, profiles.csv, road_model_check.csv and
sensitivity.csv.
"""
import csv
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import NormalDist

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # each commute runs in its own process
import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

HERE = Path(__file__).parent
TIMES = HERE.parent.parent / "datasets" / "wsdot-corridor-performance-puget-sound" / "travel_times.csv"
CPI = 313.689 / 255.657  # CPI-U annual averages, 2024 over 2019: Cook and Li's dollars are 2019's
CPI_2012 = 313.689 / 229.594
BIN = 5  # minutes in a departure slot
TOLL_STEP = 30  # minutes between toll changes

# Cook and Li's I-405 speed-density curve (their equation 7): miles an hour at k cars per lane-mile
V_JAM, V_FREE, THETA1, THETA2, K_C = 7.567, 63.932, 2.495, 0.100, 26.194


def speed(k):
    return V_JAM + (V_FREE - V_JAM) / (1 + np.exp((k - K_C) / THETA1)) ** THETA2


_k = np.linspace(0.05, 100, 40000)
CAPACITY = float((_k * speed(_k)).max())  # cars per lane an hour at the curve's peak
_k = _k[: int((_k * speed(_k)).argmax()) + 1]
# Uncongested branch: minutes per mile at each flow, flat above capacity (a queue takes over). Smoothed over about 25
# cars an hour, and the queue over half a car, only so that the solver meets no sharp corners.
_flow = np.arange(0.0, 2 * CAPACITY, 5.0)
_pace = np.interp(_flow, _k * speed(_k), 60 / speed(_k))
_g = np.exp(-0.5 * (np.arange(-20, 21) * 5.0 / 25) ** 2)
_pace = np.convolve(np.pad(_pace, 20, mode="edge"), _g / _g.sum(), mode="valid")
_slope = np.gradient(_pace, _flow)


@dataclass(frozen=True)
class Setup:
    miles: float
    start: int  # departure slots run from start to end, minutes after midnight
    end: int
    ideal: float = 510.0  # mean ideal arrival, minutes after midnight
    spread: float = 69.1  # standard deviation of ideal arrival, minutes (Cook and Li: 1.152 hours)
    b_price: float = 0.878 / CPI  # utility per 2024 dollar
    b_time: float = 21.877  # per hour of driving
    b_early: float = 4.428  # per hour early
    b_late: float = 5.924  # per hour late
    leave: float = 0.30  # nesting coefficient: 1 = leaving the highway is as easy as changing departure slot
    share: float = 0.5  # share of potential drivers using the highway today (Cook and Li's I-405: 46-55%)
    vot_sigma: float = 0.316  # log spread that gives Cook and Li's 5th-95th percentiles ($16.75-$47.32)
    groups: int = 5  # value-of-time groups
    drop: float = 0.0  # share of capacity lost while there is a queue
    trip: float = 1.0  # share of the corridor each driver covers
    power: float = 0.0  # 0 = bottleneck queue; otherwise no queue, and delay rises with traffic to this power,
    full_delay: float = 0.0  # reaching this many minutes when the road carries its capacity
    toll_lanes: float = 0.0  # share of lanes that are toll lanes beside free ones; 0 = every lane alike
    elsewhere: float = 0.0  # minutes the same trip takes without the highway, so that people who value time highly
    # don't seem to avoid it today (our assumption: halfway between an open road and today's peak)


class Model:
    def __init__(self, s):
        self.s = s
        # With toll lanes, the choices are every departure slot in the free lanes, then every slot in the toll lanes.
        self.lanes = [1.0] if not s.toll_lanes else [1 - s.toll_lanes, s.toll_lanes]
        slots = np.arange(s.start, s.end, BIN) + BIN / 2
        self.slots = len(slots)
        self.t = np.tile(slots, len(self.lanes))
        self.size = np.repeat(np.log(self.lanes), self.slots)  # wider roads draw more cars at equal times
        z = np.array([NormalDist().inv_cdf((i + 0.5) / s.groups) for i in range(s.groups)])
        v = np.exp(s.vot_sigma * z)
        self.vot = v / v.mean()
        ideal = np.arange(s.start, s.end + 61, 5.0)
        w = np.exp(-0.5 * ((ideal - s.ideal) / s.spread) ** 2)
        self.ideal, self.w = ideal, np.tile(w / w.sum() / s.groups, s.groups)
        self.a = np.tile(ideal, s.groups)[:, None]
        self.v = np.repeat(self.vot, len(ideal))[:, None]
        self.free = np.full(len(self.t), s.miles / V_FREE * 60)

    def road(self, dep):
        """Minutes to drive the corridor for each choice, and derivatives by departures per lane (all lanes' average)."""
        n = self.slots
        out = [self.one_road(dep[i * n:(i + 1) * n] / share) for i, share in enumerate(self.lanes)]
        J = np.zeros((len(dep), len(dep)))
        for i, share in enumerate(self.lanes):
            J[i * n:(i + 1) * n, i * n:(i + 1) * n] = out[i][1] / share
        return np.concatenate([o[0] for o in out]), J

    def one_road(self, dep):
        n, cap, soft = len(dep), CAPACITY * BIN / 60, 0.5
        flow = dep * 60 / BIN
        if self.s.power:
            full = flow / CAPACITY
            b = self.s.power
            return (self.s.miles / V_FREE * 60 + self.s.full_delay * full ** b,
                    np.diag(self.s.full_delay * b * full ** (b - 1) / CAPACITY * 60 / BIN))
        T = self.s.miles * np.interp(flow, _flow, _pace)
        J = np.diag(self.s.miles * np.interp(flow, _flow, _slope) * 60 / BIN)
        q, dq, wait = 0.0, np.zeros(n), BIN / (cap * (1 - self.s.drop))
        for i in range(n):
            lost = 1 - math.exp(-q / 20)  # with drop > 0, capacity falls as a queue forms
            x = (q + dep[i] - cap * (1 - self.s.drop * lost)) / soft
            q1 = soft * (x + math.log1p(math.exp(-x)) if x > 0 else math.log1p(math.exp(x)))
            d1 = dq * (1 + cap * self.s.drop * (1 - lost) / 20)
            d1[i] += 1
            d1 = d1 / (1 + math.exp(-min(max(x, -500), 500)))
            T[i] += (q + q1) / 2 * wait
            J[i] += (dq + d1) / 2 * wait
            q, dq = q1, d1
        return T, J

    def drivers(self, T, toll, alpha, jac=True):
        s = self.s
        late = self.t + T * s.trip - self.a
        # early below zero, late above, rounded over about a minute either side of the ideal time
        over = np.logaddexp(0, late)
        V = -s.b_time * self.v * (T - s.elsewhere) * s.trip / 60 - (s.b_late * over + s.b_early * (over - late)) / 60 - s.b_price * toll + self.size
        m = V.max(1, keepdims=True)
        e = np.exp(V - m)
        tot = e.sum(1, keepdims=True)
        cond = e / tot
        U = alpha + s.leave * (m + np.log(tot))[:, 0]
        use = 1 / (1 + np.exp(np.clip(-U, -500, 500)))
        P = cond * use[:, None]
        out = {"P": P, "use": use, "cs": np.logaddexp(0, U) / (s.leave * s.b_price), "dep": self.w @ P}
        if jac:
            g = (-s.b_time * self.v + s.b_early - (s.b_late + s.b_early) / (1 + np.exp(np.clip(-late, -500, 500)))) * s.trip / 60
            wP = self.w[:, None] * P
            keep = (1 - s.leave * (1 - use))[:, None] * cond
            out["J"] = np.diag((wP * g).sum(0)) - wP.T @ (keep * g)
            out["Ja"] = (wP * (1 - use)[:, None]).sum(0)
            out["Js"] = (self.w * use * (1 - use) * s.leave) @ (cond * g)
            out["Jsa"] = self.w @ (use * (1 - use))
        return out

    def solve(self, N, toll=None, alpha=None, T=None, tol=1e-4):
        """Equilibrium for N potential drivers per lane. alpha=None: find the one that gives today's share."""
        n = len(self.t)
        toll = np.zeros(n) if toll is None else toll
        find = alpha is None
        x = np.append(self.free if T is None else T, 0.0 if find else alpha)
        if find:
            for _ in range(30):
                d = self.drivers(x[:n], toll, x[n])
                x[n] -= np.clip((self.w @ d["use"] - self.s.share) / d["Jsa"], -2, 2)

        def resid(x, jac):
            d = self.drivers(x[:n], toll, x[n], jac)
            road, Jr = self.road(N * d["dep"])
            return np.append(x[:n] - road, (self.w @ d["use"] - self.s.share) * 100 if find else 0.0), d, Jr

        F, d, Jr = resid(x, True)
        for it in range(60):
            if np.abs(F).max() < tol:
                break
            J = np.zeros((n + 1, n + 1))
            J[:n, :n] = np.eye(n) - N * Jr @ d["J"]
            J[:n, n] = -N * Jr @ d["Ja"]
            J[n, :n] = d["Js"] * 100 if find else 0
            J[n, n] = d["Jsa"] * 100 if find else 1
            try:
                step = np.linalg.solve(J, -F)
            except np.linalg.LinAlgError:
                break  # reported through "err"
            step *= min(1, 15 / max(np.abs(step[:n]).max(), 1e-9))
            f0, lam = np.abs(F).sum(), 1.0
            while True:
                F1, d1, Jr1 = resid(x + lam * step, True)
                if np.abs(F1).sum() < f0 * (1 - 0.1 * lam) or lam < 1e-3:
                    break
                lam /= 2
            x, F, d, Jr = x + lam * step, F1, d1, Jr1
        T, dep = x[:n], N * d["dep"]
        use = self.w @ d["use"]
        return {"T": T, "dep": dep, "alpha": x[n], "toll": toll, "use": use, "err": float(np.abs(F).max()),
                "cs": float(self.w @ d["cs"]), "rev": float((dep @ toll) / N), "d": d,
                "minutes": float(dep @ T / dep.sum()), "N": N}

    # Tolls -------------------------------------------------------------------------------------------------------

    def _pass(self, d, g):
        """How departures shift (per potential driver) when each slot's utility per unit rises by g."""
        s = self.s
        P, use = d["P"], d["use"]
        cond, wP = P / use[:, None], self.w[:, None] * P
        return np.diag((wP * g).sum(0)) - wP.T @ ((1 - s.leave * (1 - use))[:, None] * cond * g)

    def gain(self, r):
        """Net benefit per potential driver: drivers' own, plus the toll revenue."""
        return r["cs"] + r["rev"]

    def gradient(self, r):
        """Effect on the net benefit of raising the toll in each slot, letting traffic settle again."""
        s, n, N, d = self.s, len(self.t), r["N"], r["d"]
        dep = d["dep"]
        late = self.t + r["T"] * s.trip - self.a
        g_time = (-s.b_time * self.v + s.b_early - (s.b_late + s.b_early) / (1 + np.exp(np.clip(-late, -500, 500)))
                  ) * s.trip / 60
        by_time, by_toll = self._pass(d, g_time), self._pass(d, np.full_like(g_time, -s.b_price))
        _, Jr = self.road(N * dep)
        # equilibrium: T = road(N dep(T, toll)), so dT/dtoll = (I - N Jr by_time)^-1 N Jr by_toll
        W_T = (self.w[:, None] * d["P"] * g_time).sum(0) / s.b_price + r["toll"] @ by_time
        adj = np.linalg.solve((np.eye(n) - N * Jr @ by_time).T, W_T)
        return r["toll"] @ by_toll + adj @ (N * Jr @ by_toll)  # the drivers' loss and the revenue cancel

    def best_toll(self, base, flat=None, most=40.0):
        """Toll by 30-minute step that gives the most net benefit (or one toll over the slots in flat)."""
        n = len(self.t)
        if flat is None:
            k = TOLL_STEP // BIN
            M = np.repeat(np.eye(n // k), k, axis=0)
            if self.s.toll_lanes:
                M = M[:, n // k // 2:]  # only the toll lanes charge
        else:
            M = flat.astype(float)[:, None]
        state = {"r": base}

        def f(x):
            r = self.solve(base["N"], M @ x, base["alpha"], state["r"]["T"])
            if r["err"] > 0.05:  # start again from open road
                r = self.solve(base["N"], M @ x, base["alpha"], self.free)
            if r["err"] > 0.05:
                return 1e3, np.zeros(M.shape[1])
            state["r"] = r
            return -self.gain(r), -(M.T @ self.gradient(r))

        guess = np.clip((base["T"] - base["T"].min()) * self.s.trip * self.s.b_time / self.s.b_price / 60, 0, None)
        x0 = 0.7 * (M.T @ guess) / M.sum(0)
        best = None
        for scale in (1.0, 0.5):
            state["r"] = base
            o = minimize(f, np.minimum(x0 * scale, most), jac=True, method="L-BFGS-B", bounds=[(0, most)] * M.shape[1],
                         options={"maxiter": 60, "ftol": 1e-9})
            if best is None or o.fun < best.fun:
                best = o
        f(best.x)
        return state["r"]


# Commutes ------------------------------------------------------------------------------------------------------------

COMMUTES = [("I-5", "Federal Way to Seattle", "Morning"), ("I-5", "Everett to Seattle", "Morning"),
            ("I-5", "Seattle to Everett", "Evening"), ("I-5", "Seattle to Federal Way", "Evening"),
            ("I-5", "Everett to Seattle", "Evening"), ("I-5", "Federal Way to Seattle", "Evening"),
            ("I-90", "Issaquah to Seattle", "Morning"), ("I-90", "Issaquah to Seattle", "Evening"),
            ("I-90", "Seattle to Issaquah", "Evening")]
CHECKS = [("I-405", "Lynnwood to Bellevue", "Morning"), ("I-405", "Tukwila to Bellevue", "Morning"),
          ("I-405", "Bellevue to Lynnwood", "Evening"), ("I-405", "Bellevue to Tukwila", "Evening")]
WINDOW = {"Morning": (240, 720), "Evening": (720, 1260)}


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def wsdot(hw, trip, period, year="2024"):
    """WSDOT's peak and near-worst minutes, miles, and when at least half of weekdays were slower than 36 mph."""
    row = next(r for r in read(TIMES) if (r["year"], r["commute"], r["time_of_day"], r["lane_type"]) ==
               (year, f"{hw} {trip}", period, "GP"))
    lo, hi = WINDOW[period]
    slow = {}
    for r in read(TIMES.with_name("severe_congestion.csv")):
        m = int(r["time"][:2]) * 60 + int(r["time"][3:])
        if r["year"] == year and r["commute"] == f"{hw} {trip}" and lo <= m < hi:
            slow[m] = float(r["pct_of_weekdays_under_36mph"])
    for level in (50, 25, 10):
        when = [m for m in slow if slow[m] >= level]
        if when:
            break
    half = [m for m in slow if slow[m] >= 50]
    return {"peak": float(row["average_peak_minutes"]), "bad": float(row["p95_peak_minutes"]),
            "miles": float(row["posted_speed_minutes"]),  # minutes at the 60 mph limit, so also miles
            "middle": (min(when) + max(when) + BIN) / 2, "slow": len(half) * BIN,
            "from": min(half, default=None), "to": max(half, default=-BIN) + BIN}


def slow_slots(m, r):
    return m.t[m.s.miles / r["T"] * 60 < 36]


def fit(setup, peak, middle=None):
    """Potential drivers per lane that give WSDOT's peak minutes; ideal times shifted to centre the slow period."""
    for shift in range(3 if middle else 1):
        m = Model(setup)
        r = prev = m.solve(4000.0)
        lo = 4000.0
        while r["T"].max() < peak:
            lo, prev = r["N"], r
            r = m.solve(lo + 1500, T=r["T"])
            if r["err"] > 0.05 and setup.drop:  # let capacity fall by degrees
                r = prev
                for part in np.linspace(0.25, 1, 4):
                    step = Model(replace(setup, drop=setup.drop * part))
                    r = step.solve(lo + 1500, T=r["T"])
        hi, up, down = r["N"], r["T"].max() - peak, prev["T"].max() - peak
        while abs(r["T"].max() - peak) > 0.02 and hi - lo > 1:  # straight-line search between the two
            n = min(max(lo + (hi - lo) * -down / (up - down), lo + 0.1 * (hi - lo)), hi - 0.1 * (hi - lo))
            r = m.solve(n, T=r["T"])
            gap = r["T"].max() - peak
            if gap < 0:
                lo, down = n, gap
            else:
                hi, up = n, gap
        if middle is None:
            break
        t = slow_slots(m, r)
        now = (t.min() + t.max()) / 2 if len(t) else float(m.t[r["T"].argmax()])
        if abs(middle - now) < BIN:
            break
        setup = replace(setup, ideal=setup.ideal + middle - now)
    if r["err"] > 0.05 or abs(r["T"].max() - peak) > 0.5:
        raise RuntimeError(f"no settled fit: {r['T'].max():.1f} minutes against {peak}")
    return m, r


def compare(m, base, new):
    """Money and time per car now using the highway, on one weekday trip."""
    cars = base["use"]
    d0, d1 = base["d"], new["d"]
    change = d1["cs"] - d0["cs"]
    today = m.w * d0["use"]
    t = m.t
    mean = lambda x: float((today * x).sum() / today.sum())
    ones = np.tile(np.arange(m.s.groups)[:, None], len(m.ideal)).ravel()
    return {
        "peak_minutes_now": base["T"].max(), "peak_minutes_priced": new["T"].max(),
        "average_minutes_now": base["minutes"], "average_minutes_priced": new["minutes"],
        "lowest_mph_priced": m.s.miles / new["T"].max() * 60,
        "highest_toll": new["toll"].max(), "average_toll": float(new["dep"] @ new["toll"] / new["dep"].sum()),
        "highest_toll_per_mile": new["toll"].max() / m.s.miles,
        "hours_tolled": float((new["toll"] > 0.25).sum() * BIN / 60),
        "change_in_cars_pct": 100 * (new["use"] / base["use"] - 1),
        "drivers_gain_before_revenue": (new["cs"] - base["cs"]) / cars, "toll_revenue": new["rev"] / cars,
        "net_gain": (new["cs"] + new["rev"] - base["cs"]) / cars,
        "pct_of_todays_drivers_worse_off_before_revenue": 100 * mean(change < 0),
        # Delay each departing car would have to add for everyone else, wherever it goes, to cancel the net gain
        "break_even_minutes_per_car_leaving": 60 * (new["cs"] + new["rev"] - base["cs"]) /
        max(base["use"] - new["use"], 1e-9) / (m.s.b_time / m.s.b_price),
        "cars_per_lane": base["N"] * cars, "solver_error": max(base["err"], new["err"]),
    }, [{"group": g + 1, "value_of_time": m.vot[g] * m.s.b_time / m.s.b_price,
         "today_share": float(d0["use"][ones == g] @ m.w[ones == g] * m.s.groups),
         "gain_before_revenue": float(change[ones == g] @ m.w[ones == g] * m.s.groups / cars),
         "gain_with_equal_rebate": float(change[ones == g] @ m.w[ones == g] * m.s.groups / cars + new["rev"] / cars)}
        for g in range(m.s.groups)]


def leave_from_sr520(share, b_price):
    """Nesting coefficient at which a toll like SR 520's first-year average cuts traffic by the 36% seen there.

    $2.59 is the plain average of the ten weekday Good To Go rates listed for fiscal 2012. No allowance is made for the
    time drivers saved, which would raise the answer."""
    after = share * (1 - 0.36)
    odds = lambda p: math.log(p / (1 - p))
    return (odds(share) - odds(after)) / (b_price * 2.59 * CPI_2012)


def commute_job(key):
    hw, trip, period = key
    w = wsdot(*key)
    s = Setup(w["miles"], *WINDOW[period], ideal=w["middle"] + 35, elsewhere=(w["miles"] + w["peak"]) / 2)
    s = replace(s, leave=leave_from_sr520(s.share, s.b_price))
    m, base = fit(s, w["peak"], w["middle"])
    t = slow_slots(m, base)
    check = {"highway": hw, "commute": trip, "time_of_day": period, "wsdot_peak_minutes": w["peak"],
             "model_peak_minutes": round(base["T"].max(), 1), "wsdot_slow_minutes": w["slow"],
             "model_slow_minutes": len(t) * BIN, "potential_drivers_per_lane": round(base["N"]),
             "mean_ideal_arrival": f"{int(m.s.ideal // 60)}:{int(m.s.ideal % 60):02d}"}
    if hw == "I-405":
        return key, check, None, None, None
    best = m.best_toll(base)
    flat = m.best_toll(base, flat=best["toll"] > 0.25)
    res, groups = compare(m, base, best)
    fl, _ = compare(m, base, flat)
    quarter = Model(replace(m.s, toll_lanes=0.25))
    base4 = quarter.solve(base["N"], None, base["alpha"], np.tile(base["T"], 2))
    q, _ = compare(quarter, base4, quarter.best_toll(base4))
    prof = [{"highway": hw, "commute": trip, "time_of_day": period, "departure": f"{int(x // 60):02d}:{int(x % 60):02d}",
             "minutes_now": round(a, 2), "minutes_priced": round(b, 2), "toll": round(c, 2),
             "cars_per_lane_hour_now": round(d * 60 / BIN), "cars_per_lane_hour_priced": round(e * 60 / BIN)}
            for x, a, b, c, d, e in zip(m.t - BIN / 2, base["T"], best["T"], best["toll"], base["dep"], best["dep"])]
    return key, check, (res, fl, q), groups, prof


# Stress tests --------------------------------------------------------------------------------------------------------

def tests(s, peak=60.0):
    delay = peak - s.miles / V_FREE * 60
    lv = leave_from_sr520
    usdot = 19.40 * 313.689 / 304.702  # USDOT's personal-travel value, 2023 dollars to 2024
    return {
        "Main case": s,
        "Queues cut what the road carries by 5%": replace(s, drop=0.05),
        "Queues cut what the road carries by 10%": replace(s, drop=0.10),
        "Drivers half as ready to leave the highway": replace(s, leave=s.leave / 2),
        "Leaving as easy as changing departure slot": replace(s, leave=1.0),
        "Being early or late costs twice as much": replace(s, b_early=2 * s.b_early, b_late=2 * s.b_late),
        "Time worth USDOT's $20 an hour": replace(s, b_time=usdot * s.b_price),
        "Time worth $40 an hour": replace(s, b_time=40 * s.b_price),
        "Ideal arrival times half as spread out": replace(s, spread=0.531 * 60),
        "30% of potential drivers use it today": replace(s, share=0.3, leave=lv(0.3, s.b_price)),
        "70% of potential drivers use it today": replace(s, share=0.7, leave=lv(0.7, s.b_price)),
        "No queue: delay rises steeply with traffic (4th power)": replace(s, power=4.0, full_delay=delay),
        "No queue: delay rises in step with traffic": replace(s, power=1.0, full_delay=delay),
        "The alternative trip takes no time": replace(s, elsewhere=0.0),
        "Drivers cover half the corridor": replace(s, trip=0.5),
    }


def road_job(key):
    """Minutes a day slower than 36 mph under three kinds of road, each fitted only to WSDOT's peak minutes."""
    w = wsdot(*key)
    s = Setup(w["miles"], *WINDOW[key[2]], ideal=w["middle"] + 35, elsewhere=(w["miles"] + w["peak"]) / 2)
    s = replace(s, leave=leave_from_sr520(s.share, s.b_price))
    t = tests(s, w["peak"])
    out = {"wsdot": w["slow"]}
    for name, test in (("queue", "Main case"), ("steep", "No queue: delay rises steeply with traffic (4th power)"),
                       ("gradual", "No queue: delay rises in step with traffic")):
        out[name] = len(slow_slots(*fit(t[test], w["peak"], w["middle"]))) * BIN
    return key, out


def test_job(job):
    key, name = job
    w = wsdot(*key)
    s = Setup(w["miles"], *WINDOW[key[2]], ideal=w["middle"] + 35, elsewhere=(w["miles"] + w["peak"]) / 2)
    s = replace(s, leave=leave_from_sr520(s.share, s.b_price))
    if name.startswith("Bad day"):
        m, base = fit(s, w["peak"], w["middle"])
        plan = m.best_toll(base)["toll"]
        m2, bad = fit(m.s, w["bad"])
        new = m2.best_toll(bad) if "live" in name else m2.solve(bad["N"], plan, bad["alpha"], bad["T"])
        return key, name, compare(m2, bad, new)[0], len(slow_slots(m2, bad)) * BIN
    m, base = fit(tests(s, w["peak"])[name], w["peak"], w["middle"])
    return key, name, compare(m, base, m.best_toll(base))[0], len(slow_slots(m, base)) * BIN


def write(name, rows):
    with open(HERE / name, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows({k: (f"{v:.2f}" if isinstance(v, float) else v) for k, v in r.items()} for r in rows)


def main():
    main_two = [COMMUTES[0], COMMUTES[6]]
    names = list(tests(Setup(1, 0, 60))) + ["Bad day, tolls set for an average day", "Bad day, live tolls"]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 12) as pool:
        slowest_first = sorted(names, key=lambda n: "Queues cut" not in n)
        b = pool.map(test_job, [(k, n) for k in main_two for n in slowest_first])
        a = pool.map(commute_job, COMMUTES + CHECKS)
        c = pool.map(road_job, [k for k in COMMUTES + CHECKS if wsdot(*k)["slow"]])
        a, b, c = list(a), list(b), list(c)
    write("baseline_fit.csv", [r[1] for r in a])
    a = [r for r in a if r[2]]
    label = lambda k: dict(zip(("highway", "commute", "time_of_day"), k))
    write("results.csv", [{**label(k), "toll": n, **r} for k, _, res, _, _ in a
                          for n, r in zip(("Every lane, varies by half hour", "Every lane, one flat toll", "A quarter of lanes, varies by half hour"), res)])
    write("by_value_of_time.csv", [{**label(k), **g} for k, _, _, gs, _ in a for g in gs])
    write("profiles.csv", [p for r in a for p in r[4]])
    b.sort(key=lambda r: (main_two.index(r[0]), names.index(r[1])))
    write("road_model_check.csv", [{**label(k), **{n + "_slow_minutes": v for n, v in o.items()}} for k, o in c])
    write("sensitivity.csv", [{**label(k), "test": n, "slow_minutes_now": s, **r} for k, n, r, s in b])


if __name__ == "__main__":
    main()
