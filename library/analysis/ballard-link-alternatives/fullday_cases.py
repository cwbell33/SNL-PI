"""Run Ballard Link cases through the full-day model: every trip purpose and part of the weekday, with car ownership responding.

Run from the repository folder, after run_cases.py (which builds the morning networks) and the full-day model's fullday.py
--calibrate (about 10 minutes a case, three at a time):

    python library/analysis/ballard-link-alternatives/fullday_cases.py [--workers=3] [--cases=preferred,DT-4]

For each case: the transit network with the line for the five other parts of the day (transit_assign.py --new-line --window
--skims; the morning one is run_cases.py's, built here if it is missing, as on a fresh checkout), then the full-day model (library/analysis/puget-sound-full-day-model/fullday.py)
with car ownership responding to the change in transit access at the "main", "high" and "low" settings, and the main
setting's trips routed on each part of the day's network to count weekday boardings at each new station. Writes
fullday_cases.csv (one row per case and setting), results/fullday_<case>_<setting>.csv (trips by purpose and part of the day)
and results/fullday_stations_<case>.csv. Big files stay in raw/ folders.
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
FD = ROOT / "library" / "analysis" / "puget-sound-full-day-model"
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
sys.path.insert(0, str(FD))
import fullday  # noqa: E402
import core  # noqa: E402

CASES = ["preferred", "DT-4", "SIB-2_IBB-3", "CID-2a_DT-3b", "CID-2b_DT-3b", "diag_CID-2a_DT-3a", "highest_cost"]
LEVELS = ["main", "high", "low"]


def run(cmd):
    r = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")


def tags(case):
    return {p: (f"_ble_{case}" if p == "peak" else f"_ble_tp_{case}_{p}") for p in core.PERIODS}


def networks(case):
    line = HERE / "lines" / f"{case}.csv"
    for p, tag in tags(case).items():
        if (TRANSIT / "raw" / f"transit_skims{tag}.csv").exists():
            continue
        # The morning network is run_cases.py's (no --window); built here too, as run_cases.py skips cases whose results are
        # committed, so on a fresh checkout it would be missing.
        window = [] if p == "peak" else ["--window", fullday.WINDOWS[p]]
        run([TRANSIT / "transit_assign.py", "--new-line", line] + window + ["--skims", "--tag", tag])
        for f in (f"new_line_stations{tag}.csv", f"route_totals{tag}.csv", f"demand_summary{tag}.csv"):
            (TRANSIT / f).unlink(missing_ok=True)
    return case


def stations(case):
    """Route the main setting's trips of each part of the day on that part's network with the line; add up its stations."""
    line = HERE / "lines" / f"{case}.csv"
    parts = []
    for p in core.PERIODS:
        tag = f"_ble_fd_{case}_{p}"
        run([TRANSIT / "transit_assign.py", "--new-line", line, "--window", fullday.WINDOWS[p], "--demand",
             FD / "raw" / f"od_ble_{case}_main_{p}.csv", "--tag", tag])
        s = pd.read_csv(TRANSIT / f"new_line_stations{tag}.csv")
        s["period"] = p
        parts.append(s)
        for f in (f"new_line_stations{tag}.csv", f"route_totals{tag}.csv", f"demand_summary{tag}.csv", f"pnr_lot_use{tag}.csv"):
            (TRANSIT / f).unlink(missing_ok=True)
    s = pd.concat(parts)
    s = s[s.new_station].groupby("station")[["morning_boardings", "morning_alightings"]].sum().round(0)
    s.columns = ["weekday_boardings", "weekday_alightings"]
    s.to_csv(HERE / "results" / f"fullday_stations_{case}.csv", lineterminator="\n")
    return float(s.weekday_boardings.sum())


def one(case):
    networks(case)
    rows = []
    for level in LEVELS:
        out = fullday.run(f"ble_{case}_{level}", peak_tag=f"_ble_{case}", period_tags=tags(case), level=level, write_od=(level == "main"))
        (FD / f"fullday_ble_{case}_{level}.csv").replace(HERE / "results" / f"fullday_{case}_{level}.csv")
        tr = out[out.purpose != "households"]
        hh = out[out.purpose == "households"].set_index("group").trips.astype(float)
        rows.append({"case": case, "ownership_setting": level, "weekday_transit_trips": tr.transit_trips.astype(float).sum(),
                     "commute_transit_trips": tr[tr.purpose.str.startswith("commute")].transit_trips.astype(float).sum(),
                     "households_no_vehicle": hh["none"], "households_one_vehicle": hh["one"]})
    rows[0]["new_station_weekday_boardings"] = stations(case)
    print("done", case, flush=True)
    return rows


def main():
    a = sys.argv[1:]
    workers = next((int(x.split("=")[1]) for x in a if x.startswith("--workers=")), 3)
    cases = next((x.split("=", 1)[1].split(",") for x in a if x.startswith("--cases=")), CASES)
    base = fullday.run("base")
    btr = base[base.purpose != "households"]
    bhh = base[base.purpose == "households"].set_index("group").trips.astype(float)
    b = {"weekday_transit_trips": btr.transit_trips.astype(float).sum(),
         "commute_transit_trips": btr[btr.purpose.str.startswith("commute")].transit_trips.astype(float).sum(),
         "households_no_vehicle": bhh["none"]}
    with ProcessPoolExecutor(workers) as ex:  # separate processes: the commute model sets module-level file paths
        rows = [r for res in ex.map(one, cases) for r in res]
    df = pd.DataFrame(rows)
    df["new_transit_trips"] = df.weekday_transit_trips - b["weekday_transit_trips"]
    df["new_commute_transit_trips"] = df.commute_transit_trips - b["commute_transit_trips"]
    df["new_noncommute_transit_trips"] = df.new_transit_trips - df.new_commute_transit_trips
    df["households_giving_up_a_vehicle"] = df.households_no_vehicle - b["households_no_vehicle"]
    cols = ["case", "ownership_setting", "new_transit_trips", "new_commute_transit_trips", "new_noncommute_transit_trips",
            "households_giving_up_a_vehicle", "new_station_weekday_boardings", "weekday_transit_trips"]
    out = HERE / "fullday_cases.csv"
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=cols)
    old = old[~old.case.isin(cases)] if len(old) else old
    pd.concat([old, df[cols].round(0)]).to_csv(out, index=False, lineterminator="\n")
    print(df[cols].round(0).to_string(index=False))


if __name__ == "__main__":
    main()
