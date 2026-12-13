"""Approximate the transit network of two earlier periods from today's timetable and Metro's route-level service history.

Run from the repository folder, after the Metro history dataset's fetch_editions.py and parse_editions.py:

    python library/analysis/puget-sound-commute-panel/build_period_networks.py [--skip-run]

The two periods match the CTPP releases:
- A, "2012-2016": each route's weekday platform hours are the mean of fall 2015 and fall 2016 (the earliest the System Evaluations
  give; 2012-2014 are not available);
- B, "2017-2021": the mean of falls 2017, 2018, 2019 and 2020 (fall 2020 is the pandemic; a route not running counts 0).
For every King County Metro route in today's timetable that has weekday platform hours in fall 2024 (the 2025 System Evaluation),
the trips of the route in each period are today's times the period's hours over the fall 2024 hours (a route with no hours in a
period did not exist then and is dropped). Routes without fall 2024 hours (Sound Transit Express buses Metro runs, other
agencies' routes) are left as they are. Link is handled by stations: in A, only Westlake and the stations south to SeaTac/Airport
(before the March 2016 extension to Capitol Hill and the University of Washington, and Angle Lake in September 2016); in B, those
plus Capitol Hill, the University of Washington and Angle Lake (Northgate opened in October 2021, so it is left out); the
2 Line did not exist in either. Every other route stays as today.
It writes rules_A.csv, rules_B.csv (trips_change per route), keep_stops_A.csv and keep_stops_B.csv next to this file, and runs
transit_assign.py --skims on each (tags _hA and _hB; outputs raw/transit_skims_h?.csv, raw/pnr_skims_h?.csv).
"""
import csv
import subprocess
import sys
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
DATA = ROOT / "library" / "datasets"
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
FALLS = {"A": ["fall 2015", "fall 2016"], "B": ["fall 2017", "fall 2018", "fall 2019", "fall 2020"]}
LINK_A = ["Westlake", "Symphony", "Pioneer Square", "Int'l Dist/Chinatown", "Stadium", "SODO", "Beacon Hill", "Mount Baker",
          "Columbia City", "Othello", "Rainier Beach", "Tukwila Int'l Blvd", "SeaTac/Airport"]
LINK_B = LINK_A + ["Capitol Hill", "Univ of Washington", "Angle Lake"]
MIN_RATIO = 0.02  # a route with less than this share of today's hours did not run


def current_routes():
    z = zipfile.ZipFile(DATA / "puget-sound-tract-travel-times" / "raw" / "gtfs_king_county_metro.zip")
    r = pd.read_csv(z.open("routes.txt"), dtype=str)
    return sorted(set(r.route_short_name.where(r.route_short_name.notna(), r.route_long_name).astype(str)))


def main():
    hist = pd.read_csv(DATA / "king-county-metro-route-ridership" / "metro_route_history.csv", dtype={"route": str})
    now = pd.read_csv(DATA / "king-county-metro-route-ridership" / "metro_route_ridership.csv", dtype={"route": str}).set_index("route")
    hours = {(r.route, r.period): r.platform_hours for r in hist.itertuples() if pd.notna(r.platform_hours)}
    cur = current_routes()
    summary = []
    for period, falls in FALLS.items():
        rows = []
        for route in cur:
            h_now = now.platform_hours_fall_2024.get(route)
            if h_now is None or pd.isna(h_now) or h_now <= 0:
                continue
            h = sum(hours.get((route, f), 0) for f in falls) / len(falls)
            ratio = h / h_now
            rows.append({"agency": "king_county_metro", "route": route, "trips_change": round(-1.0 if ratio < MIN_RATIO else ratio - 1, 4),
                         "hours_then": round(h, 1), "hours_fall_2024": h_now})
        rows.append({"agency": "sound_transit", "route": "2 Line", "trips_change": -1.0, "hours_then": 0, "hours_fall_2024": ""})
        pd.DataFrame(rows).to_csv(HERE / f"rules_{period}.csv", index=False, lineterminator="\n")
        keep = LINK_A if period == "A" else LINK_B
        pd.DataFrame([{"agency": "sound_transit", "route": "1 Line", "stop_name": n} for n in keep]).to_csv(
            HERE / f"keep_stops_{period}.csv", index=False, lineterminator="\n")
        d = pd.DataFrame(rows[:-1])
        summary.append(f"{period}: {len(d)} Metro routes scaled; {int((d.trips_change <= -0.999).sum())} dropped (did not run); "
                       f"median ratio of hours to fall 2024 {(d.trips_change + 1).median():.2f}; "
                       f"{int(((d.trips_change > 1.0) | ((d.trips_change > -0.999) & (d.trips_change < -0.5))).sum())} routes with hours more than double or less than half")
    print("\n".join(summary))
    if "--skip-run" in sys.argv:
        return
    procs = []
    for period in ("A", "B"):
        cmd = [sys.executable, str(TRANSIT / "transit_assign.py"), "--more-service", str(HERE / f"rules_{period}.csv"), "--keep-stops",
               str(HERE / f"keep_stops_{period}.csv"), "--skims", "--tag", f"_h{period}"]
        procs.append((period, subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    for period, p in procs:
        out = p.communicate()[0]
        print(period, "exit", p.returncode, "|", [l for l in out.splitlines() if "Transit commuters" in l or "Keep-stops" in l or "rror" in l][:4])


if __name__ == "__main__":
    main()
