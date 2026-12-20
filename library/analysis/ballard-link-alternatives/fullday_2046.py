"""Run the 2046 Sound Transit network (without Ballard Link) through the full-day model, and count weekday riders on each line.

Run from the repository folder, after network_2046.py and the full-day model's fullday.py --calibrate (about 30 minutes):

    python library/analysis/ballard-link-alternatives/fullday_2046.py [--workers=3]

1. The 2046 network for each part of the weekday, with skims (transit_assign.py --add-lines lines/network_2046_base.csv
   --more-service lines/network_2046_removed.csv; the morning one without --window, like the full-day model's _alld).
2. The full-day model (fullday.py) on those skims, with car ownership responding at the "main", "high" and "low" settings, and
   today's network ("base") for comparison. Today's homes, jobs and calibration constants.
3. The main setting's trips of each part of the day routed on that part's 2046 network, and today's on today's network: weekday
   boardings on each line.
Writes fullday_2046.csv (weekday transit trips and households by setting, against today), fullday_2046_lines.csv (weekday boardings
by line, today and 2046) and results/fullday_2046_<setting>.csv (trips by purpose and part of the day). Big files stay in raw/.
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

LINES = HERE / "lines" / "network_2046_base.csv"
REMOVED = HERE / "lines" / "network_2046_removed.csv"
NET = ["--add-lines", LINES, "--more-service", REMOVED]
LEVELS = ["main", "high", "low"]
TAGS = {p: ("_n46" if p == "peak" else f"_n46_tp_{p}") for p in core.PERIODS}


def run(cmd):
    r = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")


def tidy(tag):
    for f in (f"route_totals{tag}.csv", f"demand_summary{tag}.csv", f"pnr_lot_use{tag}.csv", f"new_line_stations{tag}.csv"):
        (TRANSIT / f).unlink(missing_ok=True)


def network(p):
    tag = TAGS[p]
    window = [] if p == "peak" else ["--window", fullday.WINDOWS[p]]
    run([TRANSIT / "transit_assign.py"] + NET + window + ["--skims", "--tag", tag])
    tidy(tag)
    return p


def route(job):
    """Route one part of the day's trips; return its boardings by line."""
    which, p = job
    net = NET if which == "2046" else []
    tag = f"_n46_route_{which}_{p}"
    od = FD / "raw" / (f"od_n46_main_{p}.csv" if which == "2046" else f"od_base_{p}.csv")
    run([TRANSIT / "transit_assign.py"] + net + ["--window", fullday.WINDOWS[p], "--demand", od, "--tag", tag])
    t = pd.read_csv(TRANSIT / f"route_totals{tag}.csv")
    tidy(tag)
    return t.assign(network=which, period=p)


def main():
    workers = next((int(x.split("=")[1]) for x in sys.argv[1:] if x.startswith("--workers=")), 3)
    with ProcessPoolExecutor(workers) as ex:
        list(ex.map(network, [p for p in core.PERIODS if not (TRANSIT / "raw" / f"transit_skims{TAGS[p]}.csv").exists()]))
    print("networks built", flush=True)

    def totals(out):
        tr = out[out.purpose != "households"]
        hh = out[out.purpose == "households"].set_index("group").trips.astype(float)
        return {"weekday_transit_trips": tr.transit_trips.astype(float).sum(),
                "commute_transit_trips": tr[tr.purpose.str.startswith("commute")].transit_trips.astype(float).sum(),
                "households_no_vehicle": hh["none"], "households_one_vehicle": hh["one"]}

    rows = [dict(network="today", ownership_setting="", **totals(fullday.run("base")))]
    for level in LEVELS:
        out = fullday.run(f"n46_{level}", peak_tag=TAGS["peak"], period_tags=TAGS, level=level, write_od=(level == "main"))
        (FD / f"fullday_n46_{level}.csv").replace(HERE / "results" / f"fullday_2046_{level}.csv")
        rows.append(dict(network="2046 without Ballard", ownership_setting=level, **totals(out)))
    df = pd.DataFrame(rows)
    for c in ("weekday_transit_trips", "commute_transit_trips", "households_no_vehicle"):
        df[f"{c}_change"] = df[c] - df[c].iloc[0]
    df["noncommute_transit_trips_change"] = df.weekday_transit_trips_change - df.commute_transit_trips_change
    df.round(0).to_csv(HERE / "fullday_2046.csv", index=False, lineterminator="\n")
    print(df.round(0).to_string(index=False), flush=True)

    with ProcessPoolExecutor(workers) as ex:
        parts = list(ex.map(route, [(w, p) for w in ("today", "2046") for p in core.PERIODS]))
    r = pd.concat(parts)
    lines = (r.groupby(["network", "agency_feed", "route", "route_type"]).morning_boardings.sum().unstack("network").fillna(0)
             .rename(columns={"today": "weekday_boardings_today", "2046": "weekday_boardings_2046"}).reset_index())
    lines["change"] = lines.weekday_boardings_2046 - lines.weekday_boardings_today
    lines = lines.sort_values("weekday_boardings_2046", ascending=False)
    lines.round(0).to_csv(HERE / "fullday_2046_lines.csv", index=False, lineterminator="\n")
    print(lines[lines.agency_feed == "sound_transit"].round(0).to_string(index=False))
    print("all transit boardings", lines.weekday_boardings_today.sum().round(0), lines.weekday_boardings_2046.sum().round(0))


if __name__ == "__main__":
    main()
