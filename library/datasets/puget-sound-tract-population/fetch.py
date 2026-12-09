"""Download population, employed residents and land area for every census tract
in King, Pierce and Snohomish counties.

Standard library only. Run from the repository folder:

    python library/datasets/puget-sound-tract-population/fetch.py

Writes tract_population.csv next to this file: one row per 2020 census tract.

Sources:
- American Community Survey 5-year estimates, 2020-2024 (U.S. Census Bureau):
  table B01003 (Total Population) and table B23025 (Employment Status for the
  Population 16 Years and Over), line 004 (civilian employed).
- 2020 Census Gazetteer file for Washington tracts (land area).

How it connects:
- If the environment variable CENSUS_API_KEY is set, it uses the official Census
  Data API (https://api.census.gov). Keys are free from the Census Bureau; never
  write a key into this file or commit it.
- Otherwise it uses the public data address behind data.census.gov, which needs no
  key but is not a documented API and may change. (Since late 2026 the official API
  redirects requests without a key.)
"""
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ACS_YEAR = 2024  # last year of the 5-year period
STATE = "53"
COUNTIES = {"033": "King", "053": "Pierce", "061": "Snohomish"}
VARIABLES = {
    "B01003_001": ("population", "ACSDT5Y", "acs/acs5"),
    "B23025_004": ("employed_residents", "ACSDT5Y", "acs/acs5"),
}
GAZETTEER = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_gaz_tracts_53.txt"
OUT = Path(__file__).with_name("tract_population.csv")
HEADERS = {"User-Agent": "snl-policy-institute-data-script", "Accept": "application/json"}
SQ_M_PER_SQ_KM = 1_000_000


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as r:
        return r.read().decode("utf-8")


def get_json(url):
    body = get(url)
    try:
        return json.loads(body)
    except ValueError:
        sys.exit(f"Not data (the service may need a key or be down): {url.split('?')[0]}")


def table_rows(table, county, key):
    """Return {tract GEOID: {column: value}} for one table and county."""
    if key:
        names = ",".join(f"{v}E,{v}M" for v in VARIABLES if v.startswith(table))
        query = urllib.parse.urlencode({"get": names, "for": "tract:*", "in": f"state:{STATE} county:{county}",
                                        "key": key})
        data = get_json(f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5?{query}")
        header = data[0]
        out = {}
        for row in data[1:]:
            rec = dict(zip(header, row))
            out[rec["state"] + rec["county"] + rec["tract"]] = rec
        return out
    query = urllib.parse.urlencode({"g": f"050XX00US{STATE}{county}$1400000", "id": f"ACSDT5Y{ACS_YEAR}.{table}"})
    data = get_json(f"https://data.census.gov/api/access/data/table?{query}")["response"]["data"]
    header = data[0]
    return {dict(zip(header, row))["GEO_ID"][-11:]: dict(zip(header, row)) for row in data[1:]}


def main():
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    values = {}
    for county in COUNTIES:
        for table in sorted({v.split("_")[0] for v in VARIABLES}):
            for geoid, rec in table_rows(table, county, key).items():
                for var, (name, _, _) in VARIABLES.items():
                    if var.startswith(table):
                        if rec.get(var + "E") is None:
                            sys.exit(f"{var} missing for {geoid}; the table layout may have changed")
                        values.setdefault(geoid, {})[name] = rec[var + "E"]
                        values[geoid][name + "_moe"] = rec[var + "M"]

    area = {}
    for row in csv.DictReader(get(GAZETTEER).splitlines(), delimiter="\t"):
        row = {k.strip(): v.strip() for k, v in row.items()}
        area[row["GEOID"]] = (int(row["ALAND"]) / SQ_M_PER_SQ_KM, int(row["AWATER"]) / SQ_M_PER_SQ_KM)

    fields = ["acs_period", "tract", "county", "population", "population_moe", "employed_residents",
              "employed_residents_moe", "land_area_sq_km", "water_area_sq_km"]
    rows = []
    for geoid in sorted(values):
        if geoid not in area:
            sys.exit(f"Tract {geoid} is not in the 2020 Gazetteer; tract vintages may differ")
        land, water = area[geoid]
        rows.append({"acs_period": f"{ACS_YEAR - 4}-{ACS_YEAR}", "tract": geoid, "county": COUNTIES[geoid[2:5]],
                     **values[geoid], "land_area_sq_km": f"{land:.4f}", "water_area_sq_km": f"{water:.4f}"})
    with OUT.open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    total = sum(int(r["population"]) for r in rows)
    print(f"Wrote {len(rows)} tracts to {OUT.name}; population {total:,} "
          f"({'official API' if key else 'data.census.gov'})")


if __name__ == "__main__":
    main()
