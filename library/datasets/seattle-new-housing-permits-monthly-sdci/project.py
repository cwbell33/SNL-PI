"""Apply past two-year permit rates to the new-housing applications waiting today.

Standard library only. Run from the repository folder, after outcomes.py:

    python library/datasets/seattle-new-housing-permits-monthly-sdci/project.py

Same source and rules as outcomes.py. It saves totals of today's waiting applications to
pipeline_current.csv (no addresses, contractors or permit numbers), then multiplies the
homes in each size and age group by the share that got a permit within 24 months for the
groups waiting on December 1 of 2022, 2023 and 2024.

To match how the past groups were counted, the rates are applied to every unissued,
unexpired application, including ones now marked withdrawn or canceled.
"""
import csv
from datetime import date
from pathlib import Path

from fetch import NEW_HOUSING, query
from outcomes import age_class, day

HERE = Path(__file__).parent
CLOSED = {"Withdrawn", "Canceled"}
AGES = ["under 1 year", "1 to 3 years", "3 years or more"]
YEARS = ["2022", "2023", "2024"]


def main():
    today = date.today()
    permits = []
    while True:
        page = query({
            "$select": "applieddate, readytoissuedate, expiresdate, statuscurrent, housingunitsadded",
            "$where": f"{NEW_HOUSING} AND applieddate >= '2012-01-01' AND issueddate IS NULL",
            "$order": ":id", "$limit": "50000", "$offset": str(len(permits)),
        })
        permits += page
        if len(page) < 50000:
            break

    totals, expired = {}, [0, 0]
    for p in permits:
        applied, ready, expires = (day(p.get(f)) for f in ("applieddate", "readytoissuedate", "expiresdate"))
        homes = int(float(p["housingunitsadded"]))
        status = "withdrawn or canceled" if p.get("statuscurrent") in CLOSED else "open"
        if expires and expires < today:
            if status == "open":
                expired[0] += 1
                expired[1] += homes
            continue
        key = (today.isoformat(), "ready to issue" if ready else "earlier review",
               "20 or more homes" if homes >= 20 else "under 20 homes", age_class(applied, today), status)
        row = totals.setdefault(key, [0, 0])
        row[0] += 1
        row[1] += homes

    with (HERE / "pipeline_current.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["as_of", "stage", "size_class", "waiting_since_applied", "status_group",
                         "applications", "homes"])
        for key, values in sorted(totals.items()):
            writer.writerow([*key, *values])

    past = {}
    with (HERE / "pipeline_outcomes.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["waiting_since_applied"] == "any age":
                continue
            row = past.setdefault((r["as_of"][:4], r["size_class"], r["waiting_since_applied"]), [0, 0])
            row[0] += int(r["homes"])
            row[1] += int(r["homes_issued_in_24_months"])

    def rate(year, size, age):
        homes, got = past.get((year, "20 or more homes", age), (0, 0))
        if size == "under 20 homes":
            all_homes, all_got = past[(year, "all sizes", age)]
            homes, got = all_homes - homes, all_got - got
        return got / homes

    print(f"Waiting on {today}. Open applications left out because they have expired: "
          f"{expired[0]:,} ({expired[1]:,} homes).")
    for stage in ("ready to issue", "earlier review"):
        for status in ("open", "withdrawn or canceled"):
            rows = [v for k, v in totals.items() if k[1] == stage and k[4] == status]
            print(f"  {stage}, {status}: {sum(v[0] for v in rows):,} applications, {sum(v[1] for v in rows):,} homes")
    print("Homes by size and age (open / withdrawn or canceled), and past rates for 2022, 2023, 2024:")
    pool = {}
    for key, (_, homes) in totals.items():
        group = pool.setdefault((key[2], key[3]), {"open": 0, "withdrawn or canceled": 0})
        group[key[4]] += homes
    for (size, age), group in sorted(pool.items()):
        rates = ", ".join(f"{rate(y, size, age):.0%}" for y in YEARS)
        print(f"  {size:<17} {age:<16} {group['open']:>6,} / {group['withdrawn or canceled']:>6,}   {rates}")

    open_homes = sum(g["open"] for g in pool.values())
    print(f"Expected homes with a permit within 24 months, against {open_homes:,} open homes:")
    for year in YEARS:
        expected = sum((g["open"] + g["withdrawn or canceled"]) * rate(year, *k) for k, g in pool.items())
        low = sum(g["open"] * rate(year, *k) for k, g in pool.items())
        print(f"  {year} rates: {expected:,.0f} ({expected / open_homes:.0%}); "
              f"applied to open homes only: {low:,.0f} ({low / open_homes:.0%})")


if __name__ == "__main__":
    main()
