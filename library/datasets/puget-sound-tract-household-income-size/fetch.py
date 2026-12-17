"""Download household income and household size by census tract for King, Pierce and Snohomish counties.

Run from the repository folder, standard library only, no key or account needed:

    python library/datasets/puget-sound-tract-household-income-size/fetch.py

Reads three tables of the American Community Survey 5-year estimates for 2020-2024 from the public data behind
data.census.gov: B19013 (median household income), B19001 (households by income bracket) and B25010 (average household
size). Writes household_income_size.csv beside this script: one row per tract, with the two bracket shares computed
and the household count shown as <10 where it is 1 to 9 (data policy). Columns are described in dictionary.md.
"""
import csv
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ACS_YEAR = 2024
STATE = "53"
COUNTIES = {"033": "King", "053": "Pierce", "061": "Snohomish"}
HERE = Path(__file__).parent
HEADERS = {"User-Agent": "snl-policy-institute-data-script", "Accept": "application/json"}
UNDER_50K = [f"B19001_{k:03d}" for k in range(2, 11)]  # less than $10,000 up to $45,000 to $49,999
FROM_150K = ["B19001_016", "B19001_017"]  # $150,000 to $199,999, and $200,000 or more


def table_rows(table, county):
    query = urllib.parse.urlencode({"g": f"050XX00US{STATE}{county}$1400000", "id": f"ACSDT5Y{ACS_YEAR}.{table}"})
    url = f"https://data.census.gov/api/access/data/table?{query}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as r:
        body = r.read().decode("utf-8")
    try:
        data = json.loads(body)["response"]["data"]
    except (ValueError, KeyError, TypeError):
        sys.exit(f"Not data (the service may be down or have changed): {url}")
    return {r["GEO_ID"][-11:]: r for r in (dict(zip(data[0], row)) for row in data[1:])}


def number(value):
    """A published estimate or margin, or None where the Census Bureau gives a symbol or a negative code."""
    try:
        x = float(str(value).replace(",", "").rstrip("+-"))
    except ValueError:
        return None
    return x if x >= 0 else None


def text(x, places=0):
    return "" if x is None else f"{x:.{places}f}"


def main():
    rows = []
    for county, cname in COUNTIES.items():
        med, brackets, size = (table_rows(t, county) for t in ("B19013", "B19001", "B25010"))
        if not (set(med) == set(brackets) == set(size)):
            sys.exit(f"The three tables do not list the same tracts in {cname} County")
        for tract in sorted(med):
            b = brackets[tract]
            total = number(b.get("B19001_001E"))
            parts = [number(b.get(f"B19001_{k:03d}E")) for k in range(2, 18)]
            if total is None or any(p is None for p in parts) or sum(parts) != total:
                sys.exit(f"B19001 brackets do not add up to the total for {tract}; the table layout may have changed")
            share = lambda codes: 100 * sum(number(b[c + "E"]) for c in codes) / total if total else None
            rows.append({
                "acs_period": f"{ACS_YEAR - 4}-{ACS_YEAR}", "tract": tract, "county": cname,
                "households": "<10" if 0 < total < 10 else text(total),
                "median_household_income": text(number(med[tract].get("B19013_001E"))),
                "median_household_income_moe": text(number(med[tract].get("B19013_001M"))),
                "average_household_size": text(number(size[tract].get("B25010_001E")), 2),
                "average_household_size_moe": text(number(size[tract].get("B25010_001M")), 2),
                "pct_households_under_50k": text(share(UNDER_50K) if total >= 10 else None, 1),
                "pct_households_150k_or_more": text(share(FROM_150K) if total >= 10 else None, 1),
            })
    with (HERE / "household_income_size.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    missing = sum(not r["median_household_income"] for r in rows)
    print(f"Wrote {len(rows):,} tracts; {missing} without a median income")


if __name__ == "__main__":
    main()
