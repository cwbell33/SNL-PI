"""Download median household income (B19013) and median earnings of workers (B20002) for the Seattle-Tacoma-Bellevue
metropolitan area and the United States, from the American Community Survey 2020-2024 5-year estimates.

Run from anywhere (standard library only):

    python library/datasets/acs-median-income-seattle-metro-and-us/fetch.py

How it connects:
- If the environment variable CENSUS_API_KEY is set, it uses the official Census Data API. Keys are free from the Census
  Bureau; never write a key into this file or commit it.
- Otherwise it uses the public data address behind data.census.gov, which needs no key but is not a documented API and may
  change.

Writes income.csv next to this file and prints it. Amounts are in 2024 inflation-adjusted dollars.
"""
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ACS_YEAR = 2024
HERE = Path(__file__).parent
HEADERS = {"User-Agent": "snl-policy-institute-data-script", "Accept": "application/json"}
GEOS = {"Seattle-Tacoma-Bellevue, WA Metro Area": ("310XX00US42660", "metropolitan statistical area/micropolitan statistical area:42660"),
        "United States": ("0100000US", "us:1")}
VARS = {"B19013_001": "Median household income", "B20002_001": "Median earnings of workers with earnings",
        "B20002_002": "Median earnings of male workers with earnings", "B20002_003": "Median earnings of female workers with earnings"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as r:
        body = r.read().decode("utf-8")
    try:
        return json.loads(body)
    except ValueError:
        sys.exit(f"Not data (the service may need a key or be down): {url.split('?')[0]}")


def read(geo, key):
    g, api_for = GEOS[geo]
    if key:
        names = ",".join(f"{v}{s}" for v in VARS for s in ("E", "M"))
        q = urllib.parse.urlencode({"get": names, "for": api_for, "key": key})
        data = get_json(f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5?{q}")
        return dict(zip(data[0], data[1]))
    out = {}
    for table in ("B19013", "B20002"):
        q = urllib.parse.urlencode({"g": g, "id": f"ACSDT5Y{ACS_YEAR}.{table}"})
        data = get_json(f"https://data.census.gov/api/access/data/table?{q}")["response"]["data"]
        out.update(dict(zip(data[0], data[1])))
    return out


def main():
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    rows = []
    for geo in GEOS:
        rec = read(geo, key)
        for v, label in VARS.items():
            rows.append({"acs_period": f"{ACS_YEAR - 4}-{ACS_YEAR}", "geography": geo, "variable": v, "measure": label,
                         "dollars_2024": int(float(rec[v + "E"])), "margin_of_error": int(float(rec[v + "M"]))})
    with open(HERE / "income.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)
    m = {(r["geography"], r["variable"]): r["dollars_2024"] for r in rows}
    for v in ("B19013_001", "B20002_001"):
        print(f"{VARS[v]}: Seattle metro / United States = {m[(list(GEOS)[0], v)] / m[(list(GEOS)[1], v)]:.3f}")


if __name__ == "__main__":
    main()
