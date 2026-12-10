"""When transit trips start over a weekday, by purpose, from the 2022 National Household Travel Survey.

Run from the repository folder (needs Python 3.9+ and numpy):

    python library/datasets/nhts-2022-transit-time-of-day/fetch.py

Downloads FHWA's public-use NHTS 2022 files (CSV, about 4.5 MB zipped) into raw/ (not
committed) and, from the trip file, writes next to this file:
- transit_time_of_day.csv: the weighted share of weekday public-transit trips starting in each
  hour, separately for home-based work trips and all other trips, with unweighted trip counts;
- transit_window_share.csv: the weighted share starting 6:45-8:44 a.m. (the transit map's
  morning window), with a 95% interval from resampling households.

Definitions (codebook, Trip file):
- public transit: TRPTRANS 08 (public or commuter bus), 10 (streetcar or trolley), 11 (subway or
  elevated rail), 12 (commuter rail); school buses, paratransit, Amtrak and ride-hailing left out;
- weekday: TDWKND 02;
- commute: TRIPPURP 01 (home-based work, in either direction); everything else is "other";
- start time: STRTTIME (24-hour local time, HHMM); weight: WTTRDFIN (national trip weight).
"""
import csv
import io
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
RAW = HERE / "raw"
URL = "https://nhts.ornl.gov/media/2022/download/csv.zip"
ZIP = RAW / "nhts_2022_csv.zip"
TRANSIT = {"08", "10", "11", "12"}
WINDOW = (645, 845)  # HHMM, start inclusive, end exclusive
DRAWS, SEED = 2000, 2026


def download():
    RAW.mkdir(exist_ok=True)
    if not ZIP.exists():
        urllib.request.urlretrieve(URL, ZIP)


def in_window(hhmm):
    return WINDOW[0] <= hhmm < WINDOW[1]


def main():
    download()
    trips = []  # (household, purpose group, start HHMM, weight)
    with zipfile.ZipFile(ZIP) as z, z.open("tripv2pub.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            if r["TRPTRANS"] not in TRANSIT or r["TDWKND"] != "02" or int(r["STRTTIME"]) < 0:
                continue
            group = "commute (home-based work)" if r["TRIPPURP"] == "01" else "other"
            trips.append((r["HOUSEID"], group, int(r["STRTTIME"]), float(r["WTTRDFIN"])))
    print(f"{len(trips)} weekday public-transit trips")

    rows = []
    for group in ("commute (home-based work)", "other"):
        t = [x for x in trips if x[1] == group]
        total = sum(x[3] for x in t)
        for hour in range(24):
            h = [x for x in t if x[2] // 100 == hour]
            n = len(h)
            rows.append({"purpose": group, "start_hour": f"{hour:02d}:00-{hour:02d}:59",
                         "weighted_share": f"{sum(x[3] for x in h) / total:.4f}",
                         "unweighted_trips": n if n >= 10 else "<10"})
    with open(HERE / "transit_time_of_day.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # Share in the morning window, with an interval from resampling households (trips of one
    # household are not independent).
    homes = sorted({x[0] for x in trips})
    index = {h: k for k, h in enumerate(homes)}
    rng = np.random.default_rng(SEED)
    draws = [np.bincount(rng.integers(0, len(homes), len(homes)), minlength=len(homes)) for _ in range(DRAWS)]
    out = []
    for group in ("commute (home-based work)", "other", "all"):
        t = [x for x in trips if group == "all" or x[1] == group]
        hk = np.array([index[x[0]] for x in t])
        wt = np.array([x[3] for x in t])
        inw = np.array([in_window(x[2]) for x in t])
        share = wt[inw].sum() / wt.sum()
        boot = [(wt * d[hk])[inw].sum() / (wt * d[hk]).sum() for d in draws]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        out.append({"purpose": group, "window": "06:45-08:44", "weighted_share": f"{share:.4f}",
                    "ci95_low": f"{lo:.4f}", "ci95_high": f"{hi:.4f}", "unweighted_trips": len(t),
                    "unweighted_trips_in_window": int(inw.sum())})
    with open(HERE / "transit_window_share.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
