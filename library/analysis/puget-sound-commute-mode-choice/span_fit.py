"""Refit the commute mode-choice model with how often the bus comes and how late it runs as separate variables.

Run from the repository folder, in order (the first needs everything `transit_assign.py --skims` needs):

    python library/analysis/puget-sound-commute-mode-choice/span_fit.py skims     # raw/ skims with the new columns
    python library/analysis/puget-sound-commute-mode-choice/span_fit.py cv        # held-out comparison of the versions
    python library/analysis/puget-sound-commute-mode-choice/span_fit.py fit C 300 # one version, with 300 resamples
    python library/analysis/puget-sound-commute-mode-choice/span_fit.py stress    # stress tests of version B
    python library/analysis/puget-sound-commute-mode-choice/span_fit.py starts    # how much the answer depends on where the fit starts

Why. The current model's off-peak variable (wait_offpeak_weakest_min) takes the length of each part of the day over the
trips in it. At night (22:00 to 05:00) that mixes how often a bus comes with how late it runs, and half of night
departures sit at the 30-minute cap. Four trip measures replace or join it, each on the same quickest trip as the
current model (paths are unchanged):

- wait_running_offpeak_min: minutes to the next departure for someone turning up while the route is running, from the
  actual gaps between departures at the boarding stop (gaps over 65 minutes are breaks in service), averaged over midday,
  the PM peak and the evening, at the boarding where it is longest. Where a route runs in none of the three, its morning wait.
- evening_hours_short: how many hours short of midnight the last bus home is, from 0 (runs to midnight or later) to 6
  (last bus by 6 p.m.), at the boarding where it is largest. "Home" is the same route's other direction (its own
  direction if the feed has only one), at the median of its stops.
- no_midday_service: 1 if any boarding has fewer than two departures at its stop between 9 a.m. and 3 p.m.
- wait_variants_min: the morning wait counting every variant of the route that goes on to the same next stop (the current
  wait_min treats each variant as a separate route).

Versions, fixed before any was fitted:

- A  the current model, as a check that this script reproduces it
- B  A with wait_running_offpeak_min in place of the current off-peak variable
- C  B plus evening_hours_short (the main test: frequency and span apart)
- D  C plus no_midday_service
- E  C with wait_variants_min in place of wait_min

Everything else (two stages, destination controls, resampling) is log_time_fit.py's, which this imports. Outputs are
span_model_*.csv beside this script; the current model's files are not touched.
"""
import csv
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MAPS = HERE.parents[1] / "maps" / "puget-sound-commute-transit-routes"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MAPS))

TAG = "_span"
NEW = ["wait_variants_min", "wait_running_offpeak_min", "evening_hours_short", "no_midday_service"]
WEAKEST = {"wait_running_offpeak_min", "evening_hours_short", "no_midday_service"}  # the largest over a trip's boardings, not the sum
RUNNING_PERIODS = [(540, 900), (900, 1110), (1110, 1320)]  # midday, PM peak, evening, minutes after midnight
MAX_GAP_MIN = 65.0


def departures(ta):
    """Weekday departure times at each stop: {(route key, direction, stop key): sorted minutes of the service day}."""
    import pandas as pd
    out = {}
    feeds = pd.read_csv(ta.FEEDS / "feeds.csv")
    for f in feeds[feeds.source != "osm"].itertuples():
        z = ta.FEEDS / "raw" / f.file
        trips = ta.read(z, "trips.txt")
        trips = trips[trips.service_id.isin(ta.active_services(z))]
        if "direction_id" not in trips:
            trips["direction_id"] = "0"
        st = ta.read(z, "stop_times.txt")[["trip_id", "departure_time", "stop_id"]].dropna()
        st = st.merge(trips[["trip_id", "route_id", "direction_id"]], on="trip_id")
        st["dep"] = st.departure_time.map(ta.minutes)
        for (route, d, stop), g in st.groupby(["route_id", "direction_id", "stop_id"]):
            out[(f"{f.source}:{route}", d, f"{f.source}:{stop}")] = np.unique(g.dep.to_numpy())
    return out


def running_wait(times):
    """Mean minutes to the next departure while the route is running, averaged over the parts of the day it runs in."""
    waits = []
    gaps = np.diff(times)
    mid = (times[1:] + times[:-1]) / 2
    for lo, hi in RUNNING_PERIODS:
        g = gaps[(mid >= lo) & (mid < hi) & (gaps <= MAX_GAP_MIN)]
        if g.sum() > 0:
            waits.append(float((g ** 2).sum() / g.sum() / 2))
    return float(np.mean(waits)) if waits else None


def make_skims():
    import transit_assign as ta
    deps = departures(ta)
    last = defaultdict(list)  # (route, direction) -> each stop's last departure
    for (route, d, _), t in deps.items():
        last[(route, d)].append(t[-1])
    last = {k: float(np.median(v)) for k, v in last.items()}
    first_col = len(ta.SKIM_FIELDS)
    ta.SKIM_FIELDS.extend(NEW)
    weakest_cols = [first_col + NEW.index(f) for f in NEW if f in WEAKEST]
    base_attributes = ta.skim_attributes

    def attributes(kind, ew, pat_of, pos_of, patterns, routes, late_change=None, service=None):
        a = base_attributes(kind, ew, pat_of, pos_of, patterns, routes, late_change, service)
        pair_trips = defaultdict(float)  # (route, direction, stop, next stop) -> morning trips on any variant
        for p in patterns:
            for pair in set(zip(p["stops"][:-1], p["stops"][1:])):
                pair_trips[(p["route"], p["dir"]) + pair] += (ta.WINDOW[1] - ta.WINDOW[0]) / p["headway"]
        for e in np.flatnonzero(kind == 3):
            p, k = patterns[pat_of[e]], pos_of[e]
            route, d, stop = p["route"], p["dir"], p["stops"][k]
            n = pair_trips[(route, d, stop, p["stops"][k + 1])]
            morning = min((ta.WINDOW[1] - ta.WINDOW[0]) / n / 2, ta.WAIT_CAP)
            t = deps.get((route, d, stop), np.array([]))
            run = running_wait(t) if len(t) > 1 else None
            home = [v for (r, dd), v in last.items() if r == route and dd != d] or [last.get((route, d), 0.0)]
            short = 6.0 - min(max((max(home) - 1080) / 60, 0.0), 6.0)
            midday = int(((t >= 540) & (t < 900)).sum())
            a[first_col:, e] = [morning, min(run, ta.WAIT_CAP) if run is not None else morning, short, float(midday < 2)]
        return a

    def origin(src, o, dist, pred, DN, T, nxt, keys, attrs):
        dests = np.flatnonzero(np.isfinite(dist[DN:DN + T]))
        dests = dests[dests != o]
        sums = np.zeros((attrs.shape[0], T))
        most = np.zeros((attrs.shape[0], T))
        first_wait = np.zeros(T)
        cur, who = DN + dests, dests.copy()
        while len(cur):
            p = pred[cur]
            e = np.searchsorted(keys, p.astype(np.int64) * nxt + cur)
            for k in range(attrs.shape[0]):
                np.add.at(sums[k], who, attrs[k, e])
            board = attrs[3, e] == 1
            first_wait[who[board]] = attrs[1, e[board]]
            for k in [15] + weakest_cols:
                np.maximum.at(most[k], who[board], attrs[k, e[board]])
            more = p != src
            cur, who = p[more], who[more]
        sums[9], sums[10] = first_wait, sums[1] - first_wait
        for k in [15] + weakest_cols:
            sums[k] = most[k]
        return [(int(x), float(sums[0, x] + sums[1, x] + sums[2, x]), sums[:, x]) for x in dests]

    ta.skim_attributes, ta.skim_origin = attributes, origin
    # The run also rewrites a few small summary files of the base network; keep them as they are.
    keep = {p: p.read_bytes() for p in MAPS.glob("*.csv")}
    sys.argv = ["transit_assign.py", "--skims", "--tag", TAG]
    try:
        ta.main()
    finally:
        for p, b in keep.items():
            p.write_bytes(b)
        for p in set(MAPS.glob(f"*{TAG}*.csv")):
            p.unlink()


OFF = "wait_offpeak_weakest_min"


def versions(current):
    swap = lambda feats, old, new: [new if f == old else f for f in feats]
    b = swap(current, OFF, "wait_running_offpeak_min")
    c = b[:4] + ["evening_hours_short"] + b[4:]
    return {"A": current, "B": b, "C": c, "D": c[:5] + ["no_midday_service"] + c[5:], "E": swap(c, "wait_min", "wait_variants_min")}


def load():
    import log_time_fit as lt
    mc = lt.mc
    mc.SKIMS = mc.SKIMS.with_name(f"transit_skims{TAG}.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name(f"pnr_skims{TAG}.csv")
    d = mc.load()
    pos = {t: k for k, t in enumerate(d["names"])}
    n = len(d["names"])
    index = np.full(n * n, -1, np.int64)
    index[d["oi"].astype(np.int64) * n + d["dj"]] = np.arange(len(d["oi"]))
    for prefix, path in (("", mc.SKIMS), ("pnr_", mc.PNR_SKIMS)):
        for f in NEW:
            d[prefix + f] = np.zeros(len(d["oi"]))
        with open(path, newline="", encoding="utf-8") as fh:
            rd = csv.reader(fh)
            head = next(rd)
            cols = [head.index(f) for f in NEW]
            for r in rd:
                o, w = pos.get(r[0]), pos.get(r[1])
                k = index[o * n + w] if o is not None and w is not None else -1
                if k >= 0:
                    for f, c in zip(NEW, cols):
                        d[prefix + f][k] = float(r[c])
    ks, y, tot = lt.cf.read_pairs(d)
    return lt, d, ks, y, tot


def cv():
    lt, d, ks, y, tot = load()
    out = Path(tempfile.mkdtemp())
    lt.FORMS = {name: (feats, "log") for name, feats in versions(list(lt.PAIR)).items()}
    lt.HERE = out
    lt.cv(d, ks, y, tot)
    shutil.copy(out / "log_model_cv.csv", HERE / "span_model_cv.csv")


def fit(name, draws):
    lt, d, ks, y, tot = load()
    out = Path(tempfile.mkdtemp())
    (out / "raw").mkdir()
    lt.PAIR = versions(list(lt.PAIR))[name]
    lt.HOME = ["ln_population_density_home"]  # as when this was run (2026-12-15), before the household terms were adopted
    lt.HERE = out
    lt.final(d, ks, y, tot, draws)
    shutil.copy(out / "log_model_parameters.csv", HERE / f"span_model_parameters_{name}.csv")
    shutil.copy(out / "log_model_fit.csv", HERE / f"span_model_fit_{name}.csv")


STRESS = {  # fixed before any was run: ways version B's frequency coefficient could be an artifact
    "as fitted": "all pairs, a baseline for each home tract",
    "work-tract baselines": "a baseline for each work tract as well (the destination controls drop out)",
    "midday service only": "only pairs whose trips have midday service on every boarding (no peak-only routes)",
    "King County homes": "only home tracts in King County",
    "other counties' homes": "only home tracts outside King County",
}


PNR_WAYS = ["held at the full model's value", "estimated with the pairs"]


def stress_one(which, pnr, draws):
    """Version B's pair model (stage 1) under one stress test. The park-and-ride constant is either held at the value the
    two-stage fit settles on, as in the headline fit, or estimated from the pairs along with everything else."""
    lt, d, ks0, y0, tot0 = load()
    feats = versions(list(lt.PAIR))["B"]
    work = which == "work-tract baselines"
    if work:
        feats = [f for f in feats if f not in lt.DESTINATION]
    cols = feats + ["park_and_ride_constant"]
    X, ok = lt.lm.design(d, cols)
    ks, y, tot = lt.pair_data(d, ks0, y0, tot0, X, ok)
    keep = np.ones(len(ks), bool)
    if which == "midday service only":
        keep = (d["no_midday_service"][ks] == 0) & (d["pnr_no_midday_service"][ks] == 0)
    elif "County" in which or "counties" in which:
        king = np.array([str(t).startswith("53033") for t in d["names"]])[d["oi"][ks]]
        keep = king if which == "King County homes" else ~king
    ks, y, tot = ks[keep], y[keep], tot[keep]
    while True:  # a baseline needs at least one transit rider
        m = np.ones(len(ks), bool)
        for ids in [d["oi"][ks]] + ([d["dj"][ks]] if work else []):
            m &= np.bincount(ids, weights=y, minlength=len(d["names"]))[ids] >= 1
        if m.all():
            break
        ks, y, tot = ks[m], y[m], tot[m]
    held = pnr == PNR_WAYS[0]
    if held:
        with open(HERE / "span_model_parameters_B.csv", newline="", encoding="utf-8") as fh:
            const = next(float(r["coefficient"]) for r in csv.DictReader(fh) if r["term"] == "park_and_ride_constant")
        col = np.stack([np.zeros(X.shape[1]), np.full(X.shape[1], const)])[:, :, None]
        X = np.concatenate([X[:, :, :-1], col], axis=2)
    pr = lt.problem(d, ks, y, tot, X, ok, "home and work" if work else "home")
    fitter = (lambda **kw: lt.fit_offset(pr, **kw)) if held else pr.fit
    th, _ = fitter()
    rng = np.random.default_rng(lt.SEED)
    g = pr.groups
    boots = []
    for _ in range(draws):
        c = np.bincount(rng.integers(0, g, g), minlength=g).astype(float)
        boots.append(fitter(start=th, wt=c[pr.org], polish=False)[0])
    boots = np.array(boots)
    rows = []
    for k, term in enumerate(cols):
        if term not in ("wait_min", "wait_running_offpeak_min"):
            continue
        se = float(boots[:, k].std(ddof=1))
        lo, hi = np.percentile(boots[:, k], [2.5, 97.5])
        rows.append({"test": which, "park_and_ride_constant": pnr, "what": STRESS[which], "pairs": len(ks), "transit_riders": int(y.sum()), "term": term,
                     "coefficient": round(float(th[k]), 5), "bootstrap_se": round(se, 5), "p_value": f"{lt.pvalue(th[k] / se):.4f}",
                     "ci95_low": round(float(lo), 5), "ci95_high": round(float(hi), 5)})
    print(which, "|", pnr, "done", flush=True)
    return rows


def stress(draws=200):
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(t, w) for w in PNR_WAYS for t in STRESS]
    with ProcessPoolExecutor(5) as ex:
        out = [r for rows in ex.map(stress_one, *zip(*jobs), [draws] * len(jobs)) for r in rows]
    import log_time_fit as lt
    lt.write(HERE / "span_model_stress.csv", out)
    for r in out:
        print(r)


def starts():
    """Stage 1 of versions A, B and C from several starting points, the park-and-ride constant held at each version's fitted
    value. The better-of-two-options utility has kinks, so a fit can stop at a local optimum: this shows how far apart they are."""
    lt, d, ks0, y0, tot0 = load()
    current = list(lt.PAIR)
    out = []
    for v in "ABC":
        feats = versions(current)[v]
        X, ok = lt.lm.design(d, feats + ["park_and_ride_constant"])
        ks, y, tot = lt.pair_data(d, ks0, y0, tot0, X, ok)
        with open(HERE / f"span_model_parameters_{v}.csv", newline="", encoding="utf-8") as fh:
            saved = {r["term"]: float(r["coefficient"]) for r in csv.DictReader(fh)}
        pr = lt.problem_with_offset(d, ks, y, tot, X, ok, saved["park_and_ride_constant"])
        fitted = np.array([saved[f] for f in feats])
        rng = np.random.default_rng(7)
        tries = [("the two-stage fit's", fitted), ("zero", None)] + [
            (f"random {i + 1}", fitted + rng.normal(0, 1, len(fitted)) * np.maximum(np.abs(fitted) * 0.5, 0.02)) for i in range(6)]
        for name, start in tries:
            t, f = lt.fit_offset(pr, start=start)
            c = dict(zip(feats, t))
            off = c.get("wait_running_offpeak_min", c.get(OFF))
            out.append({"version": v, "start": name, "pair_log_likelihood": round(-float(f), 1),
                        "morning_wait": round(float(c.get("wait_min", float("nan"))), 4), "off_peak_wait": round(float(off), 4),
                        "evening_hours_short": round(float(c["evening_hours_short"]), 4) if "evening_hours_short" in c else "",
                        "boardings": round(float(c["boardings"]), 4)})
            print(out[-1], flush=True)
    lt.write(HERE / "span_model_starts.csv", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    what = a[0]
    if what == "skims":
        make_skims()
    elif what == "cv":
        cv()
    elif what == "fit":
        fit(a[1], int(a[2]) if len(a) > 2 else 0)
    elif what == "stress":
        stress()
    elif what == "starts":
        starts()
