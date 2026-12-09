"""Download the time people leave home for work, by census tract, for King, Pierce
and Snohomish counties (ACS 5-year 2020-2024, table B08302).

Standard library only. Run from the repository folder:

    python library/datasets/puget-sound-tract-departure-times/fetch.py

Writes:
- departure_times.csv (committed): one row per tract and departure band, with the
  estimate and its margin of error. Estimates of 1 to 9 workers are shown as "<10",
  following governance/data-policy.md.
- raw/departure_times_full.csv (not committed): the same with exact estimates, which
  the commute road map reads.
- departure_times_region.csv (committed): the three counties together, by band.

Universe: workers 16 years and over who did not work from home.

How it connects:
- If the environment variable CENSUS_API_KEY is set, it uses the official Census
  Data API (https://api.census.gov). Keys are free from the Census Bureau; never
  write a key into this file or commit it.
- Otherwise it uses the public data address behind data.census.gov, which needs no
  key but is not a documented API and may change.
"""
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ACS_YEAR = 2024
STATE = "53"
COUNTIES = {"033": "King", "053": "Pierce", "061": "Snohomish"}
TABLE = "B08302"
BANDS = {  # variable: (label, start, end) with times as minutes after midnight
    "B08302_002": ("12:00 a.m. to 4:59 a.m.", 0, 300),
    "B08302_003": ("5:00 a.m. to 5:29 a.m.", 300, 330),
    "B08302_004": ("5:30 a.m. to 5:59 a.m.", 330, 360),
    "B08302_005": ("6:00 a.m. to 6:29 a.m.", 360, 390),
    "B08302_006": ("6:30 a.m. to 6:59 a.m.", 390, 420),
    "B08302_007": ("7:00 a.m. to 7:29 a.m.", 420, 450),
    "B08302_008": ("7:30 a.m. to 7:59 a.m.", 450, 480),
    "B08302_009": ("8:00 a.m. to 8:29 a.m.", 480, 510),
    "B08302_010": ("8:30 a.m. to 8:59 a.m.", 510, 540),
    "B08302_011": ("9:00 a.m. to 9:59 a.m.", 540, 600),
    "B08302_012": ("10:00 a.m. to 10:59 a.m.", 600, 660),
    "B08302_013": ("11:00 a.m. to 11:59 a.m.", 660, 720),
    "B08302_014": ("12:00 p.m. to 3:59 p.m.", 720, 960),
    "B08302_015": ("4:00 p.m. to 11:59 p.m.", 960, 1440),
}
TOTAL = "B08302_001"
HERE = Path(__file__).parent
HEADERS = {"User-Agent": "snl-policy-institute-data-script", "Accept": "application/json"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as r:
        body = r.read().decode("utf-8")
    try:
        return json.loads(body)
    except ValueError:
        sys.exit(f"Not data (the service may need a key or be down): {url.split('?')[0]}")


def county_rows(county, key):
    if key:
        names = ",".join(f"{v}E,{v}M" for v in [TOTAL, *BANDS])
        query = urllib.parse.urlencode({"get": names, "for": "tract:*", "in": f"state:{STATE} county:{county}",
                                        "key": key})
        data = get_json(f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5?{query}")
        return {r["state"] + r["county"] + r["tract"]: r for r in (dict(zip(data[0], row)) for row in data[1:])}
    query = urllib.parse.urlencode({"g": f"050XX00US{STATE}{county}$1400000", "id": f"ACSDT5Y{ACS_YEAR}.{TABLE}"})
    data = get_json(f"https://data.census.gov/api/access/data/table?{query}")["response"]["data"]
    return {r["GEO_ID"][-11:]: r for r in (dict(zip(data[0], row)) for row in data[1:])}


def shown(v):
    n = int(float(v))
    return "<10" if 0 < n < 10 else str(n)


def main():
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    full, region = [], {v: 0 for v in [TOTAL, *BANDS]}
    for county, cname in COUNTIES.items():
        for tract, rec in sorted(county_rows(county, key).items()):
            for v in [TOTAL, *BANDS]:
                if rec.get(v + "E") is None:
                    sys.exit(f"{v} missing for {tract}; the table layout may have changed")
                label, start, end = BANDS.get(v, ("Total", 0, 1440))
                full.append({"acs_period": f"{ACS_YEAR - 4}-{ACS_YEAR}", "tract": tract, "county": cname,
                             "variable": v, "band": label, "start_min": start, "end_min": end,
                             "workers": int(float(rec[v + "E"])), "margin_of_error": rec[v + "M"]})
                region[v] += int(float(rec[v + "E"]))
    fields = list(full[0])
    (HERE / "raw").mkdir(exist_ok=True)
    with (HERE / "raw" / "departure_times_full.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(full)
    with (HERE / "departure_times.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows({**r, "workers": shown(r["workers"])} for r in full)
    with (HERE / "departure_times_region.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["acs_period", "variable", "band", "start_min", "end_min", "workers", "share_of_total"])
        for v in [TOTAL, *BANDS]:
            label, start, end = BANDS.get(v, ("Total", 0, 1440))
            w.writerow([f"{ACS_YEAR - 4}-{ACS_YEAR}", v, label, start, end, region[v],
                        f"{region[v] / region[TOTAL]:.4f}"])
    print(f"Wrote {len(full):,} rows; {region[TOTAL]:,} workers who did not work from home "
          f"({'official API' if key else 'data.census.gov'})")


if __name__ == "__main__":
    main()
