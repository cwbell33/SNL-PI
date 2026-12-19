"""Run every Ballard Link case through the transit network and the commute mode-choice model.

Run from the repository folder, after build_lines.py (about 15 minutes with three at a time):

    python library/analysis/ballard-link-alternatives/run_cases.py [--workers=3]

1. The network without the line (the base): transit_assign.py --skims, as a scenario so the map's shared files are left alone.
2. For each case in lines/: transit_assign.py --new-line (the 1 Line's trains from the south run onto it at SODO; the rest of the
   1 Line keeps running north from SODO through today's tunnel, so service there is unchanged) --skims.
3. The commute model's scenario_log.py on the two sets of trips: new transit commuters, peak-hour car trips taken off the road,
   and commuters' time saved (the log-sum, in minutes of riding at each trip's length). It writes its own CSV and the riders on
   every tract pair.
4. transit_assign.py --new-line --demand with the model's riders: morning commuters boarding and leaving the train at each station.

Outputs in results/: scenario_<case>.csv (from scenario_log.py) and stations_<case>.csv (from step 4), and cases.csv, one row per
case. Big files stay in the transit map's and mode-choice model's raw/ folders.
"""
import csv
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
MODE = ROOT / "library" / "analysis" / "puget-sound-commute-mode-choice"
OUT = HERE / "results"
BASE = "_ble_nobuild"


def run(cmd):
    r = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def base():
    if not (TRANSIT / "raw" / f"transit_skims{BASE}.csv").exists():
        # --window with the default morning window builds the same network, but as a scenario (shared files untouched)
        print(run([TRANSIT / "transit_assign.py", "--skims", "--window", "6:45,8:45", "--tag", BASE]).splitlines()[-1])


def one(case_file):
    tag = "_ble_" + case_file.stem
    line = ["--new-line", case_file]
    run([TRANSIT / "transit_assign.py"] + line + ["--skims", "--tag", tag])
    run([MODE / "scenario_log.py", tag, f"--base={BASE}"])
    shutil.move(MODE / f"scenario{tag}.csv", OUT / f"scenario_{case_file.stem}.csv")
    run([TRANSIT / "transit_assign.py"] + line + ["--demand", MODE / "raw" / f"od_transit_riders{tag}.csv", "--tag", tag + "_mc"])
    shutil.move(TRANSIT / f"new_line_stations{tag}_mc.csv", OUT / f"stations_{case_file.stem}.csv")
    for f in (TRANSIT / f"new_line_stations{tag}.csv", TRANSIT / f"route_totals{tag}.csv", TRANSIT / f"demand_summary{tag}.csv",
              TRANSIT / f"route_totals{tag}_mc.csv", TRANSIT / f"demand_summary{tag}_mc.csv", TRANSIT / f"pnr_lot_use{tag}_mc.csv"):
        f.unlink(missing_ok=True)  # by-products of the scenario runs
    print("done", case_file.stem, flush=True)
    return case_file.stem


def measure(rows, name):
    r = next((x for x in rows if x["measure"] == name), None)
    return r["change"] if r else ""


def summarize():
    with open(HERE / "run_times.csv", newline="", encoding="utf-8") as f:
        cases = list(csv.DictReader(f))
    out = []
    for c in cases:
        stem = c["file"][:-4]
        with open(OUT / f"scenario_{stem}.csv", newline="", encoding="utf-8") as f:
            s = list(csv.DictReader(f))
        with open(OUT / f"stations_{stem}.csv", newline="", encoding="utf-8") as f:
            st = list(csv.DictReader(f))
        new = [x for x in st if x["new_station"] == "True"]
        out.append({"case": c["case"], "alternatives": c["alternatives"],
                    "new_transit_commuters": measure(s, "transit commuters between tracts").lstrip("+"),
                    "peak_hour_car_trips_change": measure(s, "peak-hour (7-8 a.m.) car trips, change"),
                    "commuter_hours_saved_per_weekday": measure(s, "user benefit, hours of riding time saved per weekday commute (log-sum)").lstrip("+"),
                    "hours_lost_per_weekday": measure(s, "hours of loss dropped (not counted)").lstrip("-"),
                    "net_commuter_hours_saved_per_weekday": round(float(measure(s, "user benefit, hours of riding time saved per weekday commute (log-sum)"))
                                                                  + float(measure(s, "hours of loss dropped (not counted)")), 1),
                    "morning_commute_boardings_new_stations": round(sum(float(x["morning_boardings"]) for x in new)),
                    "morning_commute_alightings_new_stations": round(sum(float(x["morning_alightings"]) for x in new)),
                    "sodo_to_ballard_min": c["sodo_to_ballard_min"]})
        print(out[-1])
    with open(HERE / "cases.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


def main():
    workers = next((int(a.split("=")[1]) for a in sys.argv[1:] if a.startswith("--workers=")), 3)
    OUT.mkdir(exist_ok=True)
    base()
    files = sorted((HERE / "lines").glob("*.csv"))
    todo = [f for f in files if not (OUT / f"stations_{f.stem}.csv").exists()]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, todo))
    summarize()


if __name__ == "__main__":
    main()
