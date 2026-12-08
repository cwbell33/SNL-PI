"""Download selected housing figures for Seattle from the American Community Survey (ACS).

Standard library only. Run from the repository folder:

    python library/datasets/seattle-acs-housing-profile/fetch.py

Writes seattle_acs_housing_profile.csv next to this file: one row per year and
variable, with the estimate and its margin of error (90% confidence).

Sources: ACS 1-year estimates for Seattle city, Washington (place 63000, state 53):
- data profile table DP04 (Selected Housing Characteristics);
- detailed table B25065 (Aggregate Gross Rent), the total monthly rent of units
  paying cash rent.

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

YEARS = (2024, 2025)
STATE, PLACE, GEO_ID = "53", "63000", "160XX00US5363000"
# Table: (data.census.gov table id prefix, official API path, {variable: label})
TABLES = {
    "DP04": ("ACSDP1Y", "acs/acs1/profile", {
        "DP04_0001": "Total housing units",
        "DP04_0017": "Housing units built 2020 or later",
        "DP04_0018": "Housing units built 2010 to 2019",
        "DP04_0046": "Owner-occupied housing units",
        "DP04_0047": "Renter-occupied housing units",
        "DP04_0126": "Occupied units paying rent",
        "DP04_0134": "Median gross rent (dollars per month)",
    }),
    "B25065": ("ACSDT1Y", "acs/acs1", {
        "B25065_001": "Aggregate gross rent (dollars per month, all units paying cash rent)",
    }),
}
OUT = Path(__file__).with_name("seattle_acs_housing_profile.csv")
HEADERS = {"User-Agent": "snl-policy-institute-data-script", "Accept": "application/json"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as response:
        body = response.read().decode("utf-8")
    try:
        return json.loads(body)
    except ValueError:
        sys.exit(f"Not data (the service may need a key or be down): {url.split('?')[0]}")


def from_official_api(year, table, key):
    _, path, variables = TABLES[table]
    names = ",".join(f"{v}E,{v}M" for v in variables)
    query = urllib.parse.urlencode({"get": names, "for": f"place:{PLACE}", "in": f"state:{STATE}", "key": key})
    header, row = get_json(f"https://api.census.gov/data/{year}/{path}?{query}")[:2]
    return dict(zip(header, row))


def from_data_census_gov(year, table):
    query = urllib.parse.urlencode({"g": GEO_ID, "id": f"{TABLES[table][0]}{year}.{table}"})
    data = get_json(f"https://data.census.gov/api/access/data/table?{query}")["response"]["data"]
    return dict(zip(data[0], data[1]))


def main():
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    rows = []
    for year in YEARS:
        for table, (_, _, variables) in TABLES.items():
            values = from_official_api(year, table, key) if key else from_data_census_gov(year, table)
            for code, label in variables.items():
                estimate, moe = values.get(code + "E"), values.get(code + "M")
                if estimate is None:
                    sys.exit(f"{year}: {code} missing from the response; the table layout may have changed")
                rows.append({"year": year, "variable": code, "label": label,
                             "estimate": estimate, "margin_of_error": moe})
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "variable", "label", "estimate", "margin_of_error"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT.name} ({'official API' if key else 'data.census.gov'})")


if __name__ == "__main__":
    main()
