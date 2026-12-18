"""Which version of the log-time model reproduces how Metro's ridership responds to service?

Run from the repository folder, after log_time_fit.py final, model_review_checks.py (which makes
log_model_within_parameters.csv from its within-destination fit) and `transit_assign.py --skims --tag _alld`:

    python library/analysis/puget-sound-metro-service-response/service_response_log.py [--routes 8,62]

For each of twenty busy Metro routes this adds a quarter more trips at every time of day (as service_response.py does),
runs the mode-choice model on the new trips with two sets of coefficients, assigns the riders to the network and compares the
route's morning boardings with the base's:
- main: the log-time model of log_time_fit.py (baselines for each home tract), whose time and frequency weights partly
  reflect differences between destinations;
- within-destination: the same model with a baseline for each work tract too (model_review_checks.py), whose weights can
  only come from differences between pairs that share a work tract, and are probably too small.
Elasticity = ln(boardings after / before) / ln(1.25). Metro's own change, fall 2023 to 2024, is 0.6 to 1.2 percent more
weekday rides per percent more platform hours across routes (observed_elasticity.csv), a figure that mixes frequency with
other service changes and with riders switching routes, so it is a rough guide. Writes model_elasticity_log.csv.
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
CHANGE = 0.25
ROUTES = ["E Line", "D Line", "8", "62", "70", "60", "160", "245", "44", "101", "C Line", "H Line", "F Line", "A Line", "50", "7",
          "161", "45", "128", "150"]
VERSIONS = {"main": "log_model_parameters.csv", "within": "log_model_within_parameters.csv"}
RAW = HERE / "raw"


def sh(cmd):
    p = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        print(f"failed: {cmd[1:3]}: {p.stderr.strip().splitlines()[-1:]}", flush=True)
        raise SystemExit(1)
    return p.stdout


def tag_of(route):
    return "_srl_" + "".join(ch if ch.isalnum() else "_" for ch in route)


def scenario_file(route):
    t = tag_of(route)
    f = RAW / f"more_service{t}.csv"
    f.write_text(f"agency,route,trips_change\nking_county_metro,{route},{CHANGE}\n", encoding="utf-8")
    return f, t


def boardings(path, route):
    t = pd.read_csv(path, dtype={"route": str})
    r = t[(t.agency_feed == "king_county_metro") & (t.route == route)]
    return float(r.morning_boardings.iloc[0]) if len(r) else 0.0


def phase_one(route):
    f, t = scenario_file(route)
    sh([TRANSIT / "transit_assign.py", "--more-service", f, "--skims", "--tag", t])
    out = {}
    for v, params in VERSIONS.items():
        sh([MODE / "scenario_log.py", t, "--base=_alld", f"--params={params}", f"--out=_{v}"])
        rows = {r["measure"]: r for r in csv.DictReader(open(MODE / f"scenario{t}_{v}.csv", newline="", encoding="utf-8"))}
        out[v] = (float(rows["transit commuters between tracts"]["base"]), float(rows["transit commuters between tracts"]["scenario"]))
    print(f"{route}: new riders written", flush=True)
    return route, out


def phase_two(job):
    kind, route, v = job
    if kind == "base":
        none = RAW / "no_change_srl.csv"
        none.write_text("agency,route,trips_change\nking_county_metro,none,0\n", encoding="utf-8")
        sh([TRANSIT / "transit_assign.py", "--more-service", none, "--demand", MODE / "raw" / f"od_transit_riders_base_{v}.csv", "--tag", f"_srl_base_{v}"])
        return
    f, t = scenario_file(route)
    sh([TRANSIT / "transit_assign.py", "--more-service", f, "--demand", MODE / "raw" / f"od_transit_riders{t}_{v}.csv", "--tag", f"{t}_{v}_assigned"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--routes")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    routes = a.routes.split(",") if a.routes else ROUTES
    RAW.mkdir(exist_ok=True)
    for v, params in VERSIONS.items():  # the base riders of each version, once
        sh([MODE / "scenario_log.py", "--base=_alld", f"--params={params}", f"--out=_{v}"])
        (MODE / f"scenario_{v}.csv").unlink(missing_ok=True)
    with ThreadPoolExecutor(a.workers) as ex:
        shifts = dict(ex.map(phase_one, routes))
    jobs = [("base", None, v) for v in VERSIONS] + [("route", r, v) for r in routes for v in VERSIONS]
    print(f"{len(jobs)} assignments", flush=True)
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(phase_two, jobs))
    rows = []
    for r in routes:
        for v in VERSIONS:
            b0 = boardings(TRANSIT / f"route_totals_srl_base_{v}.csv", r)
            b1 = boardings(TRANSIT / f"route_totals{tag_of(r)}_{v}_assigned.csv", r)
            c0, c1 = shifts[r][v]
            rows.append({"route": r, "version": v, "morning_boardings_base": round(b0), "morning_boardings_more_service": round(b1),
                         "elasticity": round(np.log(b1 / b0) / np.log(1 + CHANGE), 3) if b0 > 0 and b1 > 0 else "",
                         "new_transit_commuters": round(c1 - c0)})
            print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(HERE / "model_elasticity_log.csv", index=False, lineterminator="\n")
    for d in (RAW, TRANSIT, TRANSIT / "raw", MODE, MODE / "raw"):
        for g in list(d.glob("*_srl_*")) + list(d.glob("od_transit_riders_base_main.csv")) + list(d.glob("od_transit_riders_base_within.csv")):
            g.unlink(missing_ok=True)
    (RAW / "no_change_srl.csv").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
