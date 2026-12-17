"""One extra morning trip in each direction on a route, one route at a time: commuters' time saved against the cost, for the 30 bus routes
with the most modelled morning commute boardings.

Run from the repository folder, after the mode-choice model is fitted (log_time_fit.py final) and the transit map's base files exist:

    python library/analysis/puget-sound-transit-service-priorities/peak_trip_by_route.py [--params=FILE] [--workers=3] [--pool-variants]

--pool-variants: riders wait for any variant of a route that goes on to their next stop, in the base and with the extra trip. Without it each
variant is waited for on its own, so on a route with two equal variants an extra trip is credited with about twice the waiting it saves; with it,
a rider whose destination is on one branch only is credited with too little. Results: peak_trip_by_route_pooled.csv.

For each route: transit_assign.py --more-service adds one trip per direction in the morning window (6:45 to 8:45), spread over the route's
patterns in proportion to their trips, with paths chosen on the model's own weights (--path-weights, --offpeak-weight below: the model's
weights on morning waiting, walking, a boarding and off-peak waiting, in minutes of riding at the median transit trip). Then scenario_log.py
--same-path-only (a shorter wait on the trip a pair already had; a floor) gives the commuters' time saved, at the model's coefficients
and again with the morning waiting weight at the panel's value (puget-sound-commute-panel). Cost is the added revenue hours at the NTD cost per
hour, benefit the hours saved at the Seattle-scaled value of time (service_priorities.py). Results: peak_trip_by_route.csv.
"""
import csv
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
MODE = ROOT / "library" / "analysis" / "puget-sound-commute-mode-choice"
RAW = HERE / "raw"
TOP = 30
PANEL_WAIT = -0.00408  # the panel's weight on morning waiting (panel_results.csv, common shift)
# The model's weights in minutes of riding per minute at the median transit trip (36.5 minutes): morning waiting, walking, a boarding, off-peak waiting.
PATH_ARGS = ["--path-weights", "1.71,1.13,0.20", "--offpeak-weight", "0.24", "--skims"]
POOL = "--pool-variants" in sys.argv
if POOL:
    PATH_ARGS.append("--pool-variants")
BASE = "_nbasepool" if POOL else "_nbase"
OUT = "peak_trip_by_route_pooled.csv" if POOL else "peak_trip_by_route.csv"


def rules_for(agency, route, path):
    path.write_text(f"agency,route,trips_change,added_trips\n{agency},{route},,1\n", encoding="utf-8")


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).stdout


def number(out, label):
    m = re.search(rf"'measure': '{re.escape(label)}'.*?'change': '([^']*)'", out)
    return float(m.group(1)) if m else float("nan")


def one(job):
    k, agency, route, params = job
    tag = f"_pk{k}"
    rf = RAW / f"rules_{k}.csv"
    rules_for(agency, route, rf)
    out = run([sys.executable, str(TRANSIT / "transit_assign.py"), "--more-service", str(rf), "--tag", tag] + PATH_ARGS)
    hours = re.search(r"added revenue hours ([\d.]+)", out)
    row = {"agency": agency, "route": route, "added_revenue_hours": float(hours.group(1)) if hours else float("nan")}
    for name, extra in (("", []), ("_low", [f"--c:wait_min={PANEL_WAIT}"])):
        o = run([sys.executable, str(MODE / "scenario_log.py"), tag, f"--base={BASE}", f"--out=_pk{name}", f"--params={params}", "--same-path-only"] + extra)
        row["hours_saved" + name] = number(o, "user benefit, hours of riding time saved per weekday commute (log-sum)")
        row["new_commuters" + name] = number(o, "transit commuters between tracts")
        row["car_trips" + name] = number(o, "peak-hour (7-8 a.m.) car trips, change")
    for f in list(TRANSIT.joinpath("raw").glob(f"*{tag}.csv")) + list(TRANSIT.glob(f"*{tag}.csv")):  # the scenario's network files are not kept
        f.unlink()
    for f in MODE.joinpath("raw").glob(f"*{tag}_pk*.csv"):
        f.unlink()
    for f in MODE.glob(f"scenario{tag}_pk*.csv"):
        f.unlink()
    print(row, flush=True)
    return row


def main():
    args = sys.argv[1:]
    params = next((a.split("=", 1)[1] for a in args if a.startswith("--params=")), str(MODE / "log_model_parameters.csv"))
    workers = int(next((a.split("=", 1)[1] for a in args if a.startswith("--workers=")), 3))
    RAW.mkdir(exist_ok=True)
    if not (TRANSIT / "raw" / f"transit_skims{BASE}.csv").exists():  # the base network at the same path weights
        rf = RAW / "rules_null.csv"
        rf.write_text("agency,route,trips_change,added_trips\nking_county_metro,40,0,\n", encoding="utf-8")
        run([sys.executable, str(TRANSIT / "transit_assign.py"), "--more-service", str(rf), "--tag", BASE] + PATH_ARGS)
        for f in TRANSIT.glob(f"*{BASE}.csv"):  # only the base's trips (in raw/) are kept
            f.unlink()
    t = pd.read_csv(TRANSIT / "route_totals_mode_choice.csv", dtype={"route": str})
    top = t[t.route_type == 3].sort_values("morning_boardings", ascending=False).head(TOP)
    jobs = [(k, r.agency_feed, r.route, params) for k, r in enumerate(top.itertuples())]
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, jobs))
    d = pd.DataFrame(rows)
    d["morning_boardings"] = top.morning_boardings.to_numpy()
    sys.path.insert(0, str(HERE))
    import service_priorities as sp
    cost, value = sp.cost_per_hour(), sp.values_of_time()[1]
    d["cost_dollars"] = d.added_revenue_hours * cost
    for s in ("", "_low"):
        d["benefit_dollars" + s] = d["hours_saved" + s] * value
        d["ratio" + s] = d["benefit_dollars" + s] / d.cost_dollars
    d = d.sort_values("ratio", ascending=False)
    d.round(3).to_csv(HERE / OUT, index=False, lineterminator="\n")
    print(d[["agency", "route", "morning_boardings", "added_revenue_hours", "hours_saved", "ratio", "ratio_low"]].round(2).to_string(index=False))
    print("total", round(d.added_revenue_hours.sum(), 2), "hours;", round(d.hours_saved.sum(), 1), "hours saved (sum of routes)")


if __name__ == "__main__":
    main()
