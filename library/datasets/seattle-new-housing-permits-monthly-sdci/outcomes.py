"""How often did waiting new-housing applications get a permit within two years?

Standard library only. Run from the repository folder:

    python library/datasets/seattle-new-housing-permits-monthly-sdci/outcomes.py

Same source and definition of new housing as fetch.py. For December 1 of each year from
2016 to 2024, it takes the applications that were waiting for a permit on that day and
counts how many had one 24 months later. It reads only dates, home counts and status
(no addresses, contractors or permit numbers) and saves totals to pipeline_outcomes.csv.

The City doesn't record when an application was withdrawn or canceled, so an unissued
application counts as waiting on a past day unless its expiration date had already passed.
"""
import csv
from datetime import date
from pathlib import Path

from fetch import NEW_HOUSING, query

HERE = Path(__file__).parent
YEARS = range(2016, 2025)
SIZES = {"all sizes": 0, "20 or more homes": 20}


def day(value):
    return date.fromisoformat(value[:10]) if value else None


def age_class(applied, as_of):
    months = (as_of - applied).days / 30.44
    return "under 1 year" if months < 12 else "1 to 3 years" if months < 36 else "3 years or more"


def main():
    permits = []
    while True:
        page = query({
            "$select": "applieddate, readytoissuedate, issueddate, expiresdate, housingunitsadded",
            "$where": f"{NEW_HOUSING} AND applieddate >= '2012-01-01'",
            "$order": ":id", "$limit": "50000", "$offset": str(len(permits)),
        })
        permits += page
        if len(page) < 50000:
            break

    totals = {}
    for p in permits:
        applied, ready, issued, expires = (day(p.get(f)) for f in
                                           ("applieddate", "readytoissuedate", "issueddate", "expiresdate"))
        homes = int(float(p["housingunitsadded"]))
        for year in YEARS:
            as_of, later = date(year, 12, 1), date(year + 2, 12, 1)
            if applied >= as_of or (issued and issued < as_of):
                continue
            if not issued and expires and expires < as_of:
                continue
            stage = "ready to issue" if ready and ready < as_of else "earlier review"
            for size, minimum in SIZES.items():
                if homes < minimum:
                    continue
                for age in (age_class(applied, as_of), "any age"):
                    row = totals.setdefault((as_of.isoformat(), stage, size, age), [0, 0, 0, 0])
                    got = bool(issued and issued < later)
                    row[0] += 1
                    row[1] += homes
                    row[2] += got
                    row[3] += homes if got else 0

    fields = ["as_of", "stage", "size_class", "waiting_since_applied", "applications", "homes",
              "applications_issued_in_24_months", "homes_issued_in_24_months"]
    with (HERE / "pipeline_outcomes.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields)
        for key, values in sorted(totals.items()):
            writer.writerow([*key, *values])

    print(f"Read {len(permits):,} applications. Share of waiting homes with a permit 24 months later:")
    for key, (_, homes, _, got) in sorted(totals.items()):
        if key[2] == "all sizes":
            print(f"  {key[0]}  {key[1]:<15} {key[3]:<16} {got:>6,} of {homes:>6,}  {got / homes:.0%}")


if __name__ == "__main__":
    main()
