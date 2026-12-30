"""Where drivers go when I-5 and I-90 are tolled: departure times, transit, and every road in three counties together.

Needs Python 3.9+, numpy, scipy and Java 21 (for Assign.java, the inner loop), after network.py and commuters.py. This file is the model; run.py runs the cases.

Each home point (one per census tract, or two as a test) is a group of drivers with its own value of time and its own opinion of each road
(some avoid freeways, some avoid a certain street), both fixed in advance. In each round, for each home point:
1. the best route to every workplace is found in each of eight departure slots from 5 to 10 a.m., counting minutes on the
   road, the driver's opinion of it, and tolls turned into minutes at the driver's value of time;
2. compared with today, drivers move between departure slots, and between driving, transit and not driving;
3. their cars are put on those routes.
Speeds then respond to the traffic, and the rounds repeat until traffic stops changing (method of successive averages).
"""
import csv
import pickle
import subprocess
from collections import defaultdict
from pathlib import Path
from time import perf_counter
from statistics import NormalDist

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

HERE = Path(__file__).parent
LIB = HERE.parent.parent
RAW = HERE / "raw"
TIMES = LIB / "datasets" / "wsdot-corridor-performance-puget-sound" / "travel_times.csv"
PROFILES = LIB / "analysis" / "i5-i90-full-congestion-pricing" / "profiles.csv"
BACKGROUND = LIB / "maps" / "puget-sound-commute-road-volumes" / "background_by_road_type.csv"
CPI = 313.689 / 255.657  # 2019 to 2024 dollars
CPI_2012 = 313.689 / 229.594
B_PRICE, B_TIME, B_EARLY, B_LATE = 0.878 / CPI, 21.877 / 60, 4.428 / 60, 5.924 / 60  # per 2024 dollar and per minute
VALUE_OF_TIME = 60 * B_TIME / B_PRICE  # dollars an hour, mean
VOT_SIGMA = 0.316
TRANSIT_BY_LN_CAR_MIN = 1.07334  # commute mode-choice model, log_model_parameters.csv, ln_car_min
SLOT_HOURS = np.array([1, .5, .5, .5, .5, .5, .5, 1])
SLOT_START = np.array([300, 360, 390, 420, 450, 480, 510, 540])
NAMES = ["5:00-6:00", "6:00-6:30", "6:30-7:00", "7:00-7:30", "7:30-8:00", "8:00-8:30", "8:30-9:00", "9:00-10:00"]
BACKGROUND_BY_SLOT = np.array([.3, .6, .6, 1, 1, 1, 1, 1])  # our assumption: errands and deliveries start later
T = len(SLOT_HOURS)
# SR 520 tolls by slot: rates from July 2023 to August 2024, and the first ones (2012). SR 99 tunnel: July 2022 to June 2025
SR520_TODAY = np.array([2.50, 3.80, 3.80, 4.50, 4.50, 4.50, 4.50, 3.80])
SR520_2012 = np.array([1.60, 2.80, 2.80, 3.50, 3.50, 3.50, 3.50, 2.80])
SR99_TODAY = np.array([1.20, 1.50, 1.50, 1.80, 1.80, 1.80, 1.80, 1.50])
# WSDOT's commutes: highway, name, from (lat, lon), to (lat, lon)
SEATTLE_5, SEATTLE_90 = (47.609, -122.331), (47.5905, -122.318)
COMMUTES = [("I 5", "I-5 Federal Way to Seattle", (47.314, -122.297), SEATTLE_5), ("I 5", "I-5 Everett to Seattle", (47.965, -122.200), SEATTLE_5),
            ("I 5", "I-5 Seattle to Everett", SEATTLE_5, (47.965, -122.200)), ("I 5", "I-5 Seattle to Federal Way", SEATTLE_5, (47.314, -122.297)),
            ("I 90", "I-90 Issaquah to Seattle", (47.541, -122.035), SEATTLE_90), ("I 90", "I-90 Seattle to Issaquah", SEATTLE_90, (47.541, -122.035)),
            ("I 405", "I-405 Lynnwood to Bellevue", (47.835, -122.262), (47.615, -122.188)), ("I 405", "I-405 Bellevue to Lynnwood", (47.615, -122.188), (47.835, -122.262)),
            ("I 405", "I-405 Tukwila to Bellevue", (47.464, -122.257), (47.615, -122.188)), ("I 405", "I-405 Bellevue to Tukwila", (47.615, -122.188), (47.464, -122.257)),
            ("SR 520", "SR 520 Redmond to Seattle", (47.668, -122.112), (47.644, -122.318)), ("SR 520", "SR 520 Seattle to Redmond", (47.644, -122.318), (47.668, -122.112))]
EASTWEST = ("I 90", "SR 520")
TOLLED = ["I-5 Federal Way to Seattle", "I-5 Everett to Seattle", "I-90 Issaquah to Seattle"]


class Network:
    def __init__(self):
        with open(RAW / "network.pickle", "rb") as f:  # our own file, written by network.py
            self.__dict__.update(pickle.load(f))
        self.M = self.members
        self.ref = ["I 405" if "405" in r else r for r in self.ref]  # two short stretches are labelled differently
        self.groups()
        self.free = np.isin(self.hw, ["motorway", "trunk", "motorway_link", "trunk_link"])
        with open(BACKGROUND, newline="", encoding="utf-8") as f:
            per = {r["highway"]: float(r["background_vehicles_per_lane_hour"]) for r in csv.DictReader(f)}
        self.bg = (np.array([per.get(h, 0.0) for h in self.hw]) * self.lanes)[None] * BACKGROUND_BY_SLOT[:, None]
        a, b = self.ends[:, :2], self.ends[:, 2:]
        ids = {}
        node = lambda p: ids.setdefault((round(p[0], 7), round(p[1], 7)), len(ids))
        self.lu, self.lv = np.array([node(p) for p in a]), np.array([node(p) for p in b])
        self.ln, self.lxy = len(ids), np.array(list(ids))
        self.path, self.zone = {}, {}
        for ref, name, start, end in COMMUTES:
            on = np.array([ref in r.split(";") for r in self.ref]) & (self.hw == "motorway")
            way = np.array(end) - np.array(start)
            head = ((b - a) * way * [1, .455]).sum(1) if ref in EASTWEST else (b - a)[:, 0] * way[0]
            lo, hi = np.minimum(start, end), np.maximum(start, end)
            axis = 1 if ref in EASTWEST else 0
            mid = self.latlon[:, axis]
            self.zone[name] = on & (head > 0) & (mid >= lo[axis]) & (mid <= hi[axis])
            G = csr_matrix((self.km[on] + 1e-6, (self.lu[on], self.lv[on])), shape=(self.ln, self.ln))
            away = np.hypot(*((self.lxy[:, None] - [start, end]) * [111, 75]).transpose(2, 0, 1))  # km to each end
            near = lambda e, nodes: nodes[away[nodes, e].argsort()[:12]]
            best = (1e9,)
            for s in near(0, np.unique(self.lu[on & (head > 0)])):
                dist, pred = dijkstra(G, indices=s, return_predecessors=True)
                for e in near(1, np.unique(self.lv[on & (head > 0)])):
                    if dist[e] + 3 * (away[s, 0] + away[e, 1]) < best[0]:
                        best = (dist[e] + 3 * (away[s, 0] + away[e, 1]), s, e, pred)
            key = {(self.lu[k], self.lv[k]): k for k in np.flatnonzero(on)}
            _, s, e, pred = best
            links = []
            while e != s:
                links.append(key[pred[e], e])
                e = pred[e]
            self.path[name] = np.array(links[::-1])
        self.sr520 = self.pick("SR 520", lambda la, lo: (lo > -122.29) & (lo < -122.245))
        self.tunnel = np.array(["SR 99" in r.split(";") and "unnel" in n for r, n in zip(self.ref, self.name)])

    def pick(self, ref, where):
        return np.array([ref in r.split(";") for r in self.ref]) & where(*self.latlon.T) & np.isin(self.hw, ["motorway", "trunk", "primary"])

    def groups(self):
        """Which road each contracted edge mostly belongs to, for drivers' opinions of roads."""
        first = np.full(self.M.shape[0], -1)
        has = np.diff(self.M.indptr) > 0
        first[has] = self.M.indices[self.M.indptr[:-1][has]]
        ids, g = {}, np.zeros(len(first), int)
        for k, e in enumerate(first):
            if e >= 0 and (self.ref[e] or self.name[e]) and not self.hw[e].endswith("_link"):
                key = self.ref[e].split(";")[0] or (self.name[e], round(self.latlon[e, 0] / .03), round(self.latlon[e, 1] / .045))
                g[k] = ids.setdefault(key, len(ids) + 1)
        self.group, self.n_groups = g, len(ids) + 1

    def corridor_minutes(self, t):
        return {n: t[:, p].sum(1) for n, p in self.path.items()}


# 5 to 10 a.m. weekday traffic, both directions, on major roads: road, the line it crosses (axis 0 latitude, 1 longitude), the
# latitudes the adjustment covers, and vehicles. Vehicles = WSDOT's 2025 average daily count nearby, x 1.05 for weekdays, x 0.27
# for 5 to 10 a.m. (SR 520 had 26% and I-90 westbound 30% of the day's traffic then in 2011). SR 520: Stantec's 79,000 a weekday.
SHARE = 1.05 * 0.27
COUNTS = {
    "SR 520 bridge": ("SR 520", 1, -122.265, (0, 90), 79000 * 0.26), "I-90 bridge": ("I 90", 1, -122.27, (0, 90), 139000 * SHARE),
    "SR 522 at Kenmore": ("SR 522", 1, -122.245, (0, 90), 42000 * SHARE), "I-405 in Bellevue": ("I 405", 0, 47.605, (47.565, 90), 185000 * SHARE),
    "I-405 at Renton": ("I 405", 0, 47.52, (0, 47.565), 142000 * SHARE), "I-5 at the Ship Canal": ("I 5", 0, 47.653, (47.6, 90), 195000 * SHARE),
    "I-5 south of downtown": ("I 5", 0, 47.57, (0, 47.6), 245000 * SHARE), "SR 99 at the Ship Canal": ("SR 99", 0, 47.6465, (47.6, 90), 64000 * SHARE),
    "SR 99 south of downtown": ("SR 99", 0, 47.57, (0, 47.6), 47000 * SHARE), "SR 167 at Kent": ("SR 167", 0, 47.40, (0, 90), 119000 * SHARE),
    "SR 509 at Burien": ("SR 509", 0, 47.49, (0, 90), 47000 * SHARE)}


class Roads:
    """What the fit settles for each link: delay multiplier, a constant liking for the road, and traffic that never reroutes."""

    def __init__(self, net, freeway_power=4.0):
        self.scale, self.liking, self.bg = np.ones(len(net.t0)), np.ones(len(net.t0)), net.bg.copy()
        self.cap = net.cap.copy()
        self.power = np.where(net.free, freeway_power, 4.0)
        self.zones = {n: np.array([ref in r.split(";") for r in net.ref]) & (net.latlon[:, 0] >= lo) & (net.latlon[:, 0] < hi)
                      & ~np.char.endswith(net.hw.astype(str), "_link") for n, (ref, _, _, (lo, hi), _) in COUNTS.items()}

    def copy(self):
        r = Roads.__new__(Roads)
        r.__dict__.update({k: v.copy() if isinstance(v, np.ndarray) else v for k, v in self.__dict__.items()})
        return r

    def minutes(self, net, flow):
        """Minutes on each link for drivers leaving in each slot. flow: modelled cars by the slot they leave in. Trips take about
        as long as a slot, so half of each slot's cars are taken to be on the road during the next one."""
        rate = flow / SLOT_HOURS[:, None]
        on_road = np.vstack([rate[:1], (rate[1:] + rate[:-1]) / 2])
        return net.t0 * (1 + 0.15 * self.scale * ((on_road + self.bg) / self.cap) ** self.power)

    def traffic(self, net, flow):
        return flow + self.bg * SLOT_HOURS[:, None]

    def adjust(self, net, flow, peaks, counts):
        """One step towards WSDOT's peak minutes and traffic counts."""
        m = net.corridor_minutes(self.minutes(net, flow))
        for n, want in peaks.items():
            free = net.t0[net.path[n]].sum()
            z = net.zone[n]
            self.scale[z] = np.clip(self.scale[z] * np.clip(max(want - free, .3) / max(m[n].max() - free, .05), .5, 2) ** .5, .02, 60)
        every = self.traffic(net, flow)
        for n, want in counts.items():
            z, ref, axis, at = self.zones[n], *COUNTS[n][:3]
            now = sum(x.sum() for x in across(net, every, ref, axis, at))
            on = crossing(net, ref, axis, at)
            ratio = want / max(now, 1)
            lanes = (net.lanes[on][None] * (BACKGROUND_BY_SLOT * SLOT_HOURS)[:, None]).sum()
            extra = getattr(self, "extra", {}).get(n, 0.0)
            like = self.liking[z][0]
            if ratio > 1 and like > .6 or ratio < 1 and extra <= 0:
                like = np.clip(like * ratio ** -.4, .6, 3)
            else:
                extra = max(extra + .7 * (want - now) / lanes, 0)
            self.liking[z] = like
            self.extra = {**getattr(self, "extra", {}), n: extra}
            self.bg[:, z] = net.bg[:, z] + extra * net.lanes[z] * BACKGROUND_BY_SLOT[:, None]


def crossing(net, ref, axis, at):
    a, b = net.ends[:, axis], net.ends[:, axis + 2]
    on = np.array([ref in r.split(";") for r in net.ref]) & np.isin(net.hw, ["motorway", "trunk", "primary"])
    return on & ((a <= at) != (b <= at))


def across(net, flow, ref, axis, at):
    """Traffic crossing a line on one road: (northbound or eastbound, southbound or westbound), by slot."""
    on = crossing(net, ref, axis, at)
    up = net.ends[:, axis + 2] > net.ends[:, axis]
    return flow[:, on & up].sum(1), flow[:, on & ~up].sum(1)


class Solver:
    """Runs Assign.java, which works through the home points in parallel."""

    def __init__(self, net, sigma=0.3, points=2, workers=14, tag="", demand=1.15):
        self.net, self.tag = net, tag
        z = np.load(RAW / "commuters.npz")
        names = z["tracts"].tolist()
        at = {t: k for k, t in enumerate(names)}
        inside = np.array([t not in net.left_out for t in names])
        keep = inside[z["oi"]] & inside[z["dj"]]
        oi = z["oi"][keep]
        starts = np.searchsorted(oi, np.arange(len(names) + 1))
        homes = []
        for t in names:
            i = at[t]
            if inside[i] and starts[i + 1] > starts[i]:
                pts = sorted(net.home[t], key=lambda p: -p[1])[:points]  # the points where most of its workers live
                for h, (v, s) in enumerate(pts):
                    q = ((4 * i + h) * 0.6180339887498949) % 1  # values of time spread evenly over home points
                    homes.append((v, i, starts[i], starts[i + 1], s / sum(x for _, x in pts),
                                  np.exp(VOT_SIGMA * NormalDist().inv_cdf(min(max(q, .001), .999)) - VOT_SIGMA ** 2 / 2)))
        work = [net.work[t] for t in names]
        ptr = np.cumsum([0] + [len(w) for w in work])
        i4, f8 = (lambda x: np.asarray(x, "<i4").tobytes()), (lambda x: np.asarray(x, "<f8").tobytes())
        H = list(zip(*homes))
        assert np.array_equal(np.lexsort((net.v, net.u)), np.arange(len(net.u)))
        with open(RAW / f"static{tag}.bin", "wb") as f:
            f.write(i4([net.n, len(net.u), T, z["joint"].shape[1], len(homes), len(oi), net.n_groups, ptr[-1], len(names), 0]))
            f.write(f8([sigma, B_PRICE, B_TIME, B_EARLY, B_LATE, TRANSIT_BY_LN_CAR_MIN, 0]))
            for x in (np.searchsorted(net.u, np.arange(net.n + 1)), net.v, net.group, *H[:4], z["dj"][keep], ptr, [v for w in work for v, _ in w]):
                f.write(i4(x))
            for x in (net.fixed_min + net.M @ net.t0, H[4], H[5], [s for w in work for _, s in w], *(z[k][keep] if k != "people" else z["workers"][keep] * demand for k in ("people", "car", "transit", "other")),
                      z["joint"].ravel(), z["late"].ravel(), SLOT_HOURS):
                f.write(f8(x))
        self.tracts = names
        self.on5 = net.M @ ((net.zone[TOLLED[0]] | net.zone[TOLLED[1]]) * net.km)
        self.on90 = net.M @ (net.zone[TOLLED[2]] * net.km)
        self.java = subprocess.Popen(["java", "-Xmx9g", f"-Djava.util.concurrent.ForkJoinPool.common.parallelism={workers - 1}",
                                      str(HERE / "Assign.java"), str(RAW / f"static{tag}.bin")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        assert self.java.stdout.readline().strip() == "ready"

    def close(self):
        self.java.stdin.close()
        self.java.wait()

    def one_round(self, roads, t, toll, mode, lam=0.3, base=None, weight=1.0, groups=None):
        """Cars on each link and slot if everyone chose their best option at these speeds, and totals. groups: a file splitting
        drivers into groups, described in Assign.java (used by ../autonomous-vehicle-congestion)."""
        net = self.net
        src, dst = RAW / f"round{self.tag}.bin", RAW / f"round{self.tag}.out"
        with open(src, "wb") as f:
            for x in ([lam, weight], net.fixed_min + (net.M @ t.T).T, (net.M @ toll.T).T, self.on5, self.on90, net.M @ (net.t0 * (roads.liking - 1))):
                f.write(np.asarray(x, "<f8").tobytes())
        self.java.stdin.write("|".join([mode, str(src), str(dst), str(base or "-")] + ([str(groups)] if groups else [])) + "\n")
        self.java.stdin.flush()
        assert self.java.stdout.readline().strip() == "done"
        r = np.fromfile(dst, "<f8")
        y, r = r[:T * len(net.u)].reshape(T, -1), r[T * len(net.u):]
        stats = dict(zip(("cars", "toll", "car_minutes", "users5", "users90", "users", "km_tolled"), r[:7 * T].reshape(7, T)))
        stats.update(zip(("gain", "transit_change", "other_change", "cars_outside", "worse_off", "losses", "cars_now"), r[7 * T:7 * T + 7]))
        stats["local_km"] = y @ net.fixed_km
        stats["tracts"] = r[7 * T + 7:].reshape(-1, 4)  # by home tract: drivers' gain, tolls paid, cars, cars using the tolled roads
        return (net.M.T @ y.T).T, stats

    def save_base(self, r, toll, name, weight=1.0):
        """Keep today's trip costs, against which every change is measured. Returns the file to pass as base."""
        self.one_round(r["roads"], r["min"], toll, "costs", weight=weight)
        path = RAW / f"base_{name}.bin"
        (RAW / f"round{self.tag}.out.costs").replace(path)
        return path

    def solve(self, roads, toll, mode="elastic", flow=None, lam=0.3, base=None, rounds=25, tol=0.01, fit=None, quiet=False, weight=1.0):
        """Settle traffic. weight: how strongly a dollar of toll counts, against its worth in minutes. fit: (WSDOT peak minutes, counts) to move towards in each round but the last six (today's run only)."""
        net, roads = self.net, roads.copy()
        x = np.zeros((T, len(net.t0))) if flow is None else flow.copy()
        size, last, stats, k = (1.0 if flow is None else 4.0), None, None, 0  # small steps when starting from settled traffic
        for k in range(1, rounds + 1):
            y, now = self.one_round(roads, roads.minutes(net, x), toll, mode, lam, base, weight)
            miss = float((np.abs(y - x) * net.t0).sum() / (y * net.t0).sum())
            if last is not None:
                size += 1.6 if miss > last else 0.25
            last = miss
            step = 1.0 if flow is None and k == 1 else 1 / (1 + size)
            x = x + step * (y - x)
            stats = now if stats is None or step == 1 else {n: stats[n] + step * (now[n] - stats[n]) for n in now}
            if fit and 3 <= k <= rounds - 6:
                roads.adjust(net, x, *fit)
            if not quiet:
                print(f"  {perf_counter():.0f}s round {k}: {100 * miss:.1f}% of traffic still moving", flush=True)
            if miss < tol and not fit:
                break
        return {"flow": x, "roads": roads, "min": roads.minutes(net, x), "traffic": roads.traffic(net, x), "stats": stats, "miss": miss, "rounds": k}


def wsdot_peaks(net):
    """WSDOT's 2024 morning peak minutes, scaled to our length of each commute (ours are 3% to 18% shorter)."""
    with open(TIMES, newline="", encoding="utf-8") as f:
        return {r["commute"]: float(r["average_peak_minutes"]) * net.km[net.path[r["commute"]]].sum()
                / (float(r["posted_speed_minutes"]) * 1.609344) for r in csv.DictReader(f)
                if r["year"] == "2024" and r["time_of_day"] == "Morning" and r["lane_type"] == "GP"}


def link_toll(net, today520=True, extra=None):
    """Dollars to drive each link in each slot: tolls that exist today (or 2012's), plus extra per corridor (dollars per km)."""
    toll = np.zeros((T, len(net.t0)))
    for links, rate in ((net.sr520, SR520_TODAY if today520 is True else SR520_2012 * CPI_2012 if today520 == 2012 else 0 * SR520_TODAY),
                        (net.tunnel, SR99_TODAY)):
        for way in (1, -1):  # each direction's length carries one toll
            on = links & (np.sign(net.ends[:, 3] - net.ends[:, 1]) == way) if links is net.sr520 else links & (np.sign(net.ends[:, 2] - net.ends[:, 0]) == way)
            if on.any():
                toll[:, on] += rate[:, None] * net.km[on] / net.km[on].sum() * parallel(net, on, links is net.sr520)
    for name, per_km in (extra or {}).items():
        on = net.zone[name]
        toll[:, on] += np.asarray(per_km)[:, None] * net.km[on]
    return toll


def parallel(net, on, eastwest):
    """How many roadways run side by side in a tolled stretch, so that one trip pays one toll."""
    axis = 1 if eastwest else 0
    a, b = net.ends[on][:, axis], net.ends[on][:, axis + 2]
    lo, hi = min(a.min(), b.min()), max(a.max(), b.max())
    return np.abs(b - a).sum() / (hi - lo)


def corridor_tolls():
    """Dollars per km by slot on each tolled commute, from the corridor model's best tolls (profiles.csv)."""
    out = {}
    with open(PROFILES, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["time_of_day"] == "Morning"]
    miles = {r["commute"]: float(r["posted_speed_minutes"]) for r in csv.DictReader(open(TIMES, newline="", encoding="utf-8"))
             if r["year"] == "2024" and r["time_of_day"] == "Morning" and r["lane_type"] == "GP"}
    for name in TOLLED:
        by = defaultdict(list)
        for r in rows:
            if f"{r['highway']} {r['commute']}" == name:
                m = int(r["departure"][:2]) * 60 + int(r["departure"][3:])
                k = np.searchsorted(SLOT_START, m, side="right") - 1
                if 0 <= k and m < 600:
                    by[k].append(float(r["toll"]))
        out[name] = np.array([np.mean(by[k]) for k in range(T)]) / (miles[name] * 1.609344)
    return out

