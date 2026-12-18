"""Download households and commuters by vehicles available, by census tract, for King, Pierce and Snohomish counties.

Run from the repository folder, standard library only, no key or account needed:

    python library/datasets/puget-sound-tract-vehicles-available/fetch.py

Reads two tables of the American Community Survey 5-year estimates for 2020-2024 from the public data behind data.census.gov:
- B25044, households by tenure and vehicles available (owners and renters added together here);
- B08141, workers 16 and over by means of transportation to work and vehicles available in their household.
Before writing, it checks each table's column labels against the Census API's published layout (api.census.gov metadata), so
a changed layout stops the script instead of mislabelling the data.

Writes:
- vehicles_available.csv: one row per tract; counts of 1 to 9 shown as "<10" (data policy);
- raw/vehicles_available_full.csv (not committed): the same with exact estimates, for the models.
Columns are described in dictionary.md.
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
VEH = ["0", "1", "2", "3plus"]
# column -> label it must carry in the Census API's metadata
HH = {"0": ["B25044_003", "B25044_010"], "1": ["B25044_004", "B25044_011"], "2": ["B25044_005", "B25044_012"],
      "3plus": ["B25044_006", "B25044_007", "B25044_008", "B25044_013", "B25044_014", "B25044_015"]}
WORKERS = {"all": (2, "Total:"), "drove_alone": (7, "drove alone"), "carpooled": (12, "carpooled"),
           "transit": (17, "Public transportation"), "walked": (22, "Walked"), "other": (27, "Taxi or ride-hailing"),
           "home": (32, "Worked from home")}  # first column of the four vehicle groups


def labels(table):
    url = f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5/groups/{table}.json"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as r:
        return {k[:-1]: v["label"] for k, v in json.loads(r.read())["variables"].items() if k.endswith("E")}


def check_layout():
    hh, wk = labels("B25044"), labels("B08141")
    want = {"0": "No vehicle", "1": "!!1 vehicle", "2": "!!2 vehicles", "3plus": ("3 vehicles", "4 vehicles", "5 or more")}
    for v, cols in HH.items():
        for c in cols:
            ok = want[v] if isinstance(want[v], tuple) else (want[v],)
            if not any(w in hh[c] for w in ok):
                sys.exit(f"B25044 layout changed: {c} is '{hh[c]}'")
    vw = ["No vehicle", "1 vehicle", "2 vehicles", "3 or more"]
    for mode, (first, word) in WORKERS.items():
        for k, w in enumerate(vw):
            c = f"B08141_{first + k:03d}"
            if word not in wk[c] or w not in wk[c]:
                sys.exit(f"B08141 layout changed: {c} is '{wk[c]}'")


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
    try:
        x = float(str(value).replace(",", "").rstrip("+-"))
    except ValueError:
        return None
    return int(x) if x >= 0 else None


def main():
    check_layout()
    full, shown = [], []
    for county, cname in COUNTIES.items():
        hh, wk = table_rows("B25044", county), table_rows("B08141", county)
        if set(hh) != set(wk):
            sys.exit(f"The two tables do not list the same tracts in {cname} County")
        for tract in sorted(hh):
            row = {"acs_period": f"{ACS_YEAR - 4}-{ACS_YEAR}", "tract": tract, "county": cname,
                   "households": number(hh[tract].get("B25044_001E"))}
            for v, cols in HH.items():
                row[f"households_{v}_vehicles"] = sum(number(hh[tract].get(c + "E")) or 0 for c in cols)
            row["workers"] = number(wk[tract].get("B08141_001E"))
            for mode, (first, _) in WORKERS.items():
                for k, v in enumerate(VEH):
                    row[f"{mode}_{v}_vehicles" if mode != "all" else f"workers_{v}_vehicles"] = number(wk[tract].get(f"B08141_{first + k:03d}E"))
            if sum(row[f"households_{v}_vehicles"] for v in VEH) != row["households"]:
                sys.exit(f"B25044 groups do not add up to the total for {tract}")
            full.append(row)
            shown.append({k: ("<10" if isinstance(x, int) and 0 < x < 10 and k not in ("tract",) else x) for k, x in row.items()})
    (HERE / "raw").mkdir(exist_ok=True)
    for path, rows in ((HERE / "raw" / "vehicles_available_full.csv", full), (HERE / "vehicles_available.csv", shown)):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    hh0 = sum(r["households_0_vehicles"] for r in full) / sum(r["households"] for r in full)
    tz = sum(r["transit_0_vehicles"] or 0 for r in full) / max(1, sum(r["workers_0_vehicles"] or 0 for r in full))
    print(f"Wrote {len(full):,} tracts; {100 * hh0:.1f}% of households have no vehicle; {100 * tz:.0f}% of workers in them commute by transit")


if __name__ == "__main__":
    main()
