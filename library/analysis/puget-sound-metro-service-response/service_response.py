"""Does ridership respond to more bus service as the mode-choice model says?

Two parts. Run from the repository folder:

    python library/analysis/puget-sound-metro-service-response/service_response.py observed
    python library/analysis/puget-sound-metro-service-response/service_response.py model [--routes 8,62] [--waits 0.9,1.5,2.6]

observed: for King County Metro routes in both years of the route ridership dataset, the elasticity of average weekday
rides with respect to platform hours from fall 2023 to fall 2024, from a regression of the log change in rides on the log
change in hours (constant included, for growth common to all routes), with a bootstrap interval over routes. Several
subsets, because some routes were restructured (route numbers reused or merged) and their changes are not like the rest.
Writes observed_elasticity.csv.

model: for chosen routes, add a quarter more trips (all day) to the route on the transit map's network, rerun the
mode-choice model on the new trips with a minute of waiting weighing W minutes of riding (scenario.py --wait=W, which keeps
the base number of transit commuters fixed by moving the constant), assign the new riders to the network, and compare the
route's boardings with the base's at the same W. Elasticity = ln(boardings after / before) / ln(1.25). The boardings are
for the weekday morning commute (the transit map's 6:45-8:45 window, with all-or-nothing assignment), include riders who
switch to the route from other routes as well as new riders, as the observed change does, and are not scaled to all-day
rides. Writes model_elasticity.csv. Takes about an hour for ten routes and three weights: it runs the transit map's
network about forty times.
"""
import argparse
import csv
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
CHANGE = 0.25
ROUTES = ["E Line", "D Line", "8", "62", "70", "60", "160", "245", "44", "101"]  # spread over modelled ridership
WAITS = [0.9, 1.5, 2.6]  # minutes of riding per minute of waiting: the ACS fit, and the CTPP fits on two kinds of paths


def regression(x, y, w=None, draws=2000, seed=1):
    X = np.column_stack([np.ones(len(x)), x])
    w = np.ones(len(x)) if w is None else w

    def solve(i):
        return np.linalg.solve(X[i].T @ (X[i] * w[i][:, None]), X[i].T @ (w[i] * y[i]))
    allrows = np.arange(len(x))
    b = solve(allrows)
    rng = np.random.default_rng(seed)
    slopes = [solve(rng.integers(0, len(x), len(x)))[1] for _ in range(draws)]
    return b, np.percentile(slopes, [2.5, 97.5])


def observed():
    d = pd.read_csv(METRO, dtype={"route": str})
    c = ["rides_fall_2023", "rides_fall_2024", "platform_hours_fall_2023", "platform_hours_fall_2024"]
    d = d.dropna(subset=c)
    d = d[(d[c] > 0).all(axis=1)].copy()
    d["lh"] = np.log(d.platform_hours_fall_2024 / d.platform_hours_fall_2023)
    d["lr"] = np.log(d.rides_fall_2024 / d.rides_fall_2023)
    mild = d[d.lh.abs() < np.log(1.5)]
    subsets = [
        ("all routes", d, False),
        ("all routes, weighted by fall 2023 rides", d, True),
        ("hours changed by less than 50%", mild, False),
        ("hours changed by less than 50%, weighted by fall 2023 rides", mild, True),
        ("hours changed by less than 50%, fall 2023 rides over 1,000", mild[mild.rides_fall_2023 > 1000], False),
    ]
    rows = []
    for name, s, weighted in subsets:
        b, ci = regression(s.lh.to_numpy(), s.lr.to_numpy(), s.rides_fall_2023.to_numpy() if weighted else None)
        rows.append({"routes": name, "n_routes": len(s), "elasticity_of_rides_to_hours": round(b[1], 2),
                     "low_95": round(ci[0], 2), "high_95": round(ci[1], 2), "growth_common_to_all_routes": round(b[0], 3)})
        print(rows[-1])
    with open(HERE / "observed_elasticity.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sh(cmd):
    p = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        print(f"failed: {cmd[:1]} {cmd[1:3]}: {p.stderr.strip().splitlines()[-1:]}", flush=True)
        raise SystemExit(1)
    return p.stdout


def tag_of(route):
    return "_sr_" + "".join(ch if ch.isalnum() else "_" for ch in route)


def boardings(path, route):
    t = pd.read_csv(path, dtype={"route": str})
    r = t[(t.agency_feed == "king_county_metro") & (t.route == route)]
    return float(r.morning_boardings.iloc[0]) if len(r) else 0.0


def scenario_files(route):
    t = tag_of(route)
    f = RAW / f"more_service{t}.csv"
    f.write_text(f"agency,route,trips_change\nking_county_metro,{route},{CHANGE}\n", encoding="utf-8")
    return f, t


RAW = HERE / "raw"
SHIFT = {}  # (route, waiting weight) -> transit commuters between tracts, base and with more service


def phase_one(route, waits):
    """The route's network with more service (trips), and the mode-choice model's new riders at each weight."""
    f, t = scenario_files(route)
    sh([TRANSIT / "transit_assign.py", "--more-service", f, "--skims", "--tag", t])
    for w in waits:
        sh([MODE / "scenario.py", t, f"--wait={w:g}"])
        for r in csv.DictReader(open(MODE / f"scenario{t}_w{w:g}.csv", newline="", encoding="utf-8")):
            if r["measure"] == "transit commuters between tracts":  # all routes together: the mode shift
                SHIFT[(route, w)] = (float(r["base"]), float(r["scenario"]))
    print(f"{route}: new riders written", flush=True)


def phase_two(job):
    """Assign riders to the network and read the boardings of the route."""
    kind, route, w = job
    if kind == "base":  # base riders on the base network (an empty service change keeps the shared files alone)
        none = RAW / "no_change.csv"
        none.write_text("agency,route,trips_change\nking_county_metro,none,0\n", encoding="utf-8")
        t = f"_sr_base_w{w:g}"
        sh([TRANSIT / "transit_assign.py", "--more-service", none, "--demand", MODE / "raw" / f"od_transit_riders_base_w{w:g}.csv",
            "--tag", t])
        return None
    f, tag = scenario_files(route)
    t = f"{tag}_w{w:g}_assigned"
    sh([TRANSIT / "transit_assign.py", "--more-service", f, "--demand", MODE / "raw" / f"od_transit_riders{tag}_w{w:g}.csv",
        "--tag", t])
    return None


def model(routes, waits, workers):
    RAW.mkdir(exist_ok=True)
    print(f"{len(routes)} routes: skims and new riders", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda r: phase_one(r, waits), routes))
    jobs = [("base", None, w) for w in waits] + [("route", r, w) for r in routes for w in waits]
    print(f"{len(jobs)} assignments", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(phase_two, jobs))
    rows = []
    for r in routes:
        for w in waits:
            b0 = boardings(TRANSIT / f"route_totals_sr_base_w{w:g}.csv", r)
            b1 = boardings(TRANSIT / f"route_totals{tag_of(r)}_w{w:g}_assigned.csv", r)
            c0, c1 = SHIFT[(r, w)]
            rows.append({"route": r, "waiting_weight": w, "morning_boardings_base": round(b0), "morning_boardings_more_service": round(b1),
                         "transit_commuters_base": round(c0), "transit_commuters_more_service": round(c1),
                         "change_in_transit_commuters_over_base_route_boardings": round((c1 - c0) / b0, 3) if b0 > 0 else "",
                         "elasticity": round(np.log(b1 / b0) / np.log(1 + CHANGE), 3) if b0 > 0 and b1 > 0 else ""})
            print(rows[-1], flush=True)
    path = HERE / "model_elasticity.csv"
    old = pd.read_csv(path, dtype={"route": str}) if path.exists() else pd.DataFrame()
    new = pd.DataFrame(rows)
    both = pd.concat([old[~old.set_index(["route", "waiting_weight"]).index.isin(new.set_index(["route", "waiting_weight"]).index)] if len(old) else old, new])
    both.to_csv(path, index=False, lineterminator="\n")
    # Clean up the scratch files.
    for pat in ("*_sr_*", "od_transit_riders_base_w*"):
        for d in (RAW, TRANSIT, TRANSIT / "raw", MODE, MODE / "raw"):
            for g in d.glob(pat):
                g.unlink(missing_ok=True)
    (RAW / "no_change.csv").unlink(missing_ok=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("part", choices=["observed", "model"])
    ap.add_argument("--routes")
    ap.add_argument("--waits")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    if a.part == "observed":
        observed()
    else:
        model(a.routes.split(",") if a.routes else ROUTES, [float(x) for x in a.waits.split(",")] if a.waits else WAITS, a.workers)
