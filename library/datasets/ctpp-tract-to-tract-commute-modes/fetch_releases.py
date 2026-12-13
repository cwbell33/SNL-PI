"""Download the CTPP tract-to-tract workers by means of transportation for the earlier releases, to compare with 2017-2021.

Standard library only. Run from the repository folder with the environment variable CTPP_API_KEY set (see README):

    python library/datasets/ctpp-tract-to-tract-commute-modes/fetch_releases.py [2016 2010 2000]

Releases (the portal's dataset years; the table with workers by means of transportation, 18 categories, for tract-to-tract flows):
- 2016: ACS 2012-2016, table A302103
- 2010: ACS 2006-2010, table A302103
- 2000: Census 2000, table T30006
fetch.py has 2017-2021 (table B302103) with the margins of error and travel times; these files keep only the estimates and
margins of the means-of-transportation table, under the same column names for every release (e1..e18, m1..m18), so releases
can be stacked. The categories are matched by position and checked by label (labels.json lists each release's, since the
portal words them differently). Tract boundaries differ between releases (2000, 2010 and 2020 tracts): see the README.

Writes raw/tract_flows_modes_<year>.csv and raw/labels.json (not committed, like the 2017-2021 pair file: the portal's terms
are unconfirmed).
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
API = "https://ctppdata.transportation.org/api"
STATE = "53"
COUNTIES = {"033": "King", "053": "Pierce", "061": "Snohomish"}
TABLES = {2016: "A302103", 2010: "A302103", 2000: "T30006"}


def get(path, retries=4, **params):
    key = os.environ.get("CTPP_API_KEY", "").strip()
    if not key:
        sys.exit("Set the environment variable CTPP_API_KEY first (see README).")
    req = urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(params)}",
                                 headers={"X-API-Key": key, "User-Agent": "snl-policy-institute-data-script"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, "code", None) in (401, 403):
                sys.exit("The portal refused the key. Check CTPP_API_KEY.")
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))


def num(x):
    try:
        return int(float(str(x).replace(",", "")))
    except ValueError:
        return ""


def main():
    years = [int(a) for a in sys.argv[1:]] or list(TABLES)
    RAW.mkdir(exist_ok=True)
    labels = {}
    for year in years:
        table = TABLES[year]
        var = get(f"groups/{table}/variables", year=year)["data"]
        est = [v["name"] for v in var if "_e" in v["name"]]
        mar = [v["name"] for v in var if "_m" in v["name"]]
        labels[year] = [v["label"].strip() for v in var if "_e" in v["name"]]
        n = 0
        with open(RAW / f"tract_flows_modes_{year}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["origin_tract", "destination_tract"] + [f"e{i + 1}" for i in range(len(est))] + [f"m{i + 1}" for i in range(len(mar))])
            for oc in COUNTIES:
                for dc in COUNTIES:
                    rows = get(f"data/{year}", get=",".join(est + mar),
                               **{"for": "tract:*", "in": f"state:{STATE} county:{oc}", "d-for": "tract:*",
                                  "d-in": f"state:{STATE} county:{dc}"}, page=1, size=1000000)["data"]
                    for r in rows:
                        w.writerow([r["origin_geoid"].split("US")[-1], r["destination_geoid"].split("US")[-1]]
                                   + [num(r.get(v.lower(), "")) for v in est] + [r.get(v.lower(), "") for v in mar])
                    n += len(rows)
        print(f"{year} ({table}): {n:,} tract pairs written")
    (RAW / "labels.json").write_text(json.dumps({str(k): v for k, v in labels.items()}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
