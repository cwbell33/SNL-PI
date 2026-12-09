"""Download how workers get to work, by census tract, for King, Pierce and Snohomish
counties (ACS 5-year 2020-2024, table B08301, Means of Transportation to Work).

Standard library only. Run from the repository folder:

    python library/datasets/puget-sound-tract-commute-modes/fetch.py

Writes:
- commute_modes.csv (committed): one row per tract and variable, with the estimate
  and its margin of error. Estimates of 1 to 9 workers are shown as "<10",
  following governance/data-policy.md.
- raw/commute_modes_full.csv (not committed): the same with exact estimates, which
  the commute road map reads.
- commute_modes_region.csv (committed): the three counties together, by variable.

Universe: workers 16 years and over, by where they live; mode is the one used for
most of the distance on the usual commute last week.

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
TABLE = "B08301"
LABELS = {  # from the Census Bureau's variable list for B08301 (2024 ACS 5-year)
    "B08301_001": "Total",
    "B08301_002": "Car, truck, or van",
    "B08301_003": "Car, truck, or van: drove alone",
    "B08301_004": "Car, truck, or van: carpooled",
    "B08301_005": "Carpooled: in 2-person carpool",
    "B08301_006": "Carpooled: in 3-person carpool",
    "B08301_007": "Carpooled: in 4-person carpool",
    "B08301_008": "Carpooled: in 5- or 6-person carpool",
    "B08301_009": "Carpooled: in 7-or-more-person carpool",
    "B08301_010": "Public transportation",
    "B08301_011": "Public transportation: bus",
    "B08301_012": "Public transportation: subway or elevated rail",
    "B08301_013": "Public transportation: long-distance train or commuter rail",
    "B08301_014": "Public transportation: light rail, streetcar or trolley",
    "B08301_015": "Public transportation: ferryboat",
    "B08301_016": "Taxi or ride-hailing services",
    "B08301_017": "Motorcycle",
    "B08301_018": "Bicycle",
    "B08301_019": "Walked",
    "B08301_020": "Other means",
    "B08301_021": "Worked from home",
}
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
        names = ",".join(f"{v}E,{v}M" for v in LABELS)
        query = urllib.parse.urlencode({"get": names, "for": "tract:*", "in": f"state:{STATE} county:{county}",
                                        "key": key})
        data = get_json(f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5?{query}")
        return {r["state"] + r["county"] + r["tract"]: r for r in (dict(zip(data[0], row)) for row in data[1:])}
    query = urllib.parse.urlencode({"g": f"050XX00US{STATE}{county}$1400000", "id": f"ACSDT5Y{ACS_YEAR}.{TABLE}"})
    data = get_json(f"https://data.census.gov/api/access/data/table?{query}")["response"]["data"]
    return {r["GEO_ID"][-11:]: r for r in (dict(zip(data[0], row)) for row in data[1:])}


def shown(n):
    return "<10" if 0 < n < 10 else str(n)


def main():
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    full, region = [], {v: 0 for v in LABELS}
    for county, cname in COUNTIES.items():
        for tract, rec in sorted(county_rows(county, key).items()):
            for v, label in LABELS.items():
                if rec.get(v + "E") is None:
                    sys.exit(f"{v} missing for {tract}; the table layout may have changed")
                n = int(float(rec[v + "E"]))
                full.append({"acs_period": f"{ACS_YEAR - 4}-{ACS_YEAR}", "tract": tract, "county": cname,
                             "variable": v, "mode": label, "workers": n, "margin_of_error": rec[v + "M"]})
                region[v] += n
    fields = list(full[0])
    (HERE / "raw").mkdir(exist_ok=True)
    with (HERE / "raw" / "commute_modes_full.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(full)
    with (HERE / "commute_modes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows({**r, "workers": shown(r["workers"])} for r in full)
    with (HERE / "commute_modes_region.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["acs_period", "variable", "mode", "workers", "share_of_total"])
        for v, label in LABELS.items():
            w.writerow([f"{ACS_YEAR - 4}-{ACS_YEAR}", v, label, region[v], f"{region[v] / region['B08301_001']:.4f}"])
    print(f"Wrote {len(full):,} rows; {region['B08301_001']:,} workers "
          f"({'official API' if key else 'data.census.gov'})")


if __name__ == "__main__":
    main()
