"""Download monthly counts of Seattle building permits for new housing, from the City's open data.

Standard library only. Run from the repository folder:

    python library/datasets/seattle-new-housing-permits-monthly-sdci/fetch.py

Source: City of Seattle open data, "Building Permits" (dataset 76t5-zqzr), published by the
Seattle Department of Construction and Inspections (SDCI): https://data.seattle.gov/d/76t5-zqzr
The City marks it public domain.

It asks the City's server for totals only, so no individual permit, address or contractor
is downloaded or saved. It writes two files next to this script:

- permits_by_month.csv: for each month since January 2012, the number of new-building
  permits that add housing, and the homes they add, counted by the month the application
  was accepted as complete ("applied") and by the month the permit was issued ("issued"),
  in three project sizes. Only complete months are included.
- pipeline_snapshot.csv: applications for new housing filed since 2015 that have no issue
  date yet, by their current status, as of the day the script runs. Re-running it replaces
  the snapshot; Git keeps the earlier ones.

"New housing" here means permit type "Building", work type "New", with at least one
housing unit added. See dictionary.md for what that does and doesn't include.
"""
import csv
import json
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://data.seattle.gov/resource/76t5-zqzr.json"
HEADERS = {"User-Agent": "snl-policy-institute-data-script", "Accept": "application/json"}
START = date(2012, 1, 1)
NEW_HOUSING = "permittypemapped='Building' AND permittypedesc='New' AND housingunitsadded > 0"
SIZES = {  # size class: condition on homes added by one permit
    "1-4 homes": "housingunitsadded <= 4",
    "5-19 homes": "housingunitsadded BETWEEN 5 AND 19",
    "20 or more homes": "housingunitsadded >= 20",
}
DATES = {"applied": "applieddate", "issued": "issueddate"}


def query(params):
    url = URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as response:
        body = response.read().decode("utf-8")
    try:
        return json.loads(body)
    except ValueError:
        sys.exit("The City's data service didn't return data; try again later.")


def months(first, last):
    year, month = first.year, first.month
    while (year, month) <= (last.year, last.month):
        yield f"{year:04d}-{month:02d}"
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)


def main():
    today = date.today()
    this_month = date(today.year, today.month, 1)
    last_month = date(today.year - 1, 12, 1) if today.month == 1 else date(today.year, today.month - 1, 1)
    rows = []
    for basis, field in DATES.items():
        for size, condition in SIZES.items():
            found = query({
                "$select": f"date_trunc_ym({field}) AS month, count(*) AS permits, sum(housingunitsadded) AS homes",
                "$where": f"{NEW_HOUSING} AND {condition} AND {field} >= '{START.isoformat()}' "
                          f"AND {field} < '{this_month.isoformat()}'",
                "$group": "month", "$order": "month", "$limit": "50000",
            })
            by_month = {r["month"][:7]: r for r in found}
            for month in months(START, last_month):
                r = by_month.get(month, {})
                rows.append({"year": month[:4], "month": month, "date_basis": basis, "size_class": size,
                             "permits": int(float(r.get("permits", 0))),
                             "homes": int(float(r.get("homes", 0) or 0))})
    with (HERE / "permits_by_month.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "month", "date_basis", "size_class", "permits", "homes"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    found = query({
        "$select": "statuscurrent AS status, count(*) AS applications, sum(housingunitsadded) AS homes, "
                   "min(applieddate) AS earliest_applied",
        "$where": f"{NEW_HOUSING} AND issueddate IS NULL AND applieddate >= '2015-01-01'",
        "$group": "status", "$order": "homes DESC", "$limit": "1000",
    })
    snapshot = [{"as_of": today.isoformat(), "status": r.get("status", ""),
                 "applications": int(float(r["applications"])), "homes": int(float(r.get("homes", 0) or 0)),
                 "earliest_applied": (r.get("earliest_applied") or "")[:10]} for r in found]
    with (HERE / "pipeline_snapshot.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["as_of", "status", "applications", "homes", "earliest_applied"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(snapshot)

    print(f"Wrote {len(rows)} rows to permits_by_month.csv ({START:%Y-%m} to {last_month:%Y-%m}) "
          f"and {len(snapshot)} rows to pipeline_snapshot.csv (as of {today}).")
    print("Homes issued per year, all sizes (compare with the Census series in seattle-housing-permits-bps):")
    totals = {}
    for r in rows:
        if r["date_basis"] == "issued":
            totals[r["month"][:4]] = totals.get(r["month"][:4], 0) + r["homes"]
    for year, homes in sorted(totals.items()):
        print(f"  {year}: {homes:,}")


if __name__ == "__main__":
    main()
