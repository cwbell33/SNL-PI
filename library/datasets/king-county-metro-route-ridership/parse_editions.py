"""Read the route-level tables (weekday rides and platform hours, two falls each) from Metro's 2016 to 2022 System Evaluations
(downloaded by fetch_editions.py) and write one row per route and fall.

Needs pypdf (python -m pip install pypdf cryptography). Run from the repository folder:

    python library/datasets/king-county-metro-route-ridership/parse_editions.py

Each edition's appendix has, for every route, the weekday rides and weekday platform hours in two falls, and the changes. A fall
appears in two editions (the later one's value is a restatement: Metro changed how it processes automatic passenger counts in
2017 and applied it to the prior year), so the value from the newest edition that has the fall is kept, and the older value is
written next to it. Writes metro_route_history.csv: route, fall, weekday_rides, platform_hours, edition (the report it came
from), and the value in the older edition, if any. Prints the routes whose two editions differ a lot.
"""
import csv
import re
import sys
from pathlib import Path

try:
    import pypdf
except ImportError:
    sys.exit("This script needs pypdf: python -m pip install pypdf cryptography")

HERE = Path(__file__).parent
ROUTE = re.compile(r"^(\d{1,3}X?|[A-H] Line|[A-Z]{1,3}\d*)$")
LABEL = re.compile(r"Rides\s+in\s+(Fall|Spring)\s*(\d{4})")
NUMBER = re.compile(r"^-?[\d,]+$|^N/A$")


def num(x):
    return None if x == "N/A" else int(x.replace(",", ""))


def read_edition(year):
    """{route: {'fall 2019': (rides, hours), ...}} from the edition's route tables. Tables from 2021 on have status words after
    the route (Suspended, Partial Suspension, ...); a route suspended in the second period has only the first period's figures,
    and is recorded with 0 rides and 0 hours in the second."""
    reader = pypdf.PdfReader(str(HERE / "raw" / f"system-evaluation-{year}.pdf"))
    out = {}
    for page in reader.pages:
        try:
            text = page.extract_text() or ""
        except Exception:  # a page with a very large drawing, such as a map
            continue
        if "Weekday" not in text or "Platform" not in text:
            continue
        labels = []
        for season, yr in LABEL.findall(text):
            lab = f"{season.lower()} {yr}"
            if lab not in labels:
                labels.append(lab)
        if len(labels) != 2:
            continue
        for line in text.splitlines():
            tok = line.strip().split()
            if len(tok) < 3 or not ROUTE.match(tok[0] if len(tok) == 1 else " ".join(tok[:2]) if tok[1] == "Line" else tok[0]):
                continue
            head = 2 if tok[1] == "Line" else 1
            route = " ".join(tok[:head])
            rest = tok[head:]
            k = len(rest)
            while k > 0 and NUMBER.match(rest[k - 1]):
                k -= 1
            nums = [num(x) for x in rest[k:]]
            if len(nums) == 6:
                out.setdefault(route, {})[labels[0]] = (nums[0], nums[3])
                out[route][labels[1]] = (nums[1], nums[4])
            elif len(nums) == 2 and "Suspended" in rest[:k]:
                out.setdefault(route, {})[labels[0]] = (nums[0], nums[1])
                out[route][labels[1]] = (0, 0)
    return out


def main():
    editions = {y: read_edition(y) for y in range(2016, 2023)}
    for y, d in editions.items():
        years = sorted({f for r in d.values() for f in r})
        print(y, len(d), "routes; falls", years)
    rows = {}
    for y in sorted(editions):  # newest last, so it overwrites
        for route, falls in editions[y].items():
            for fall, (rides, hours) in falls.items():
                key = (route, fall)
                old = rows.get(key)
                rows[key] = {"route": route, "period": fall, "weekday_rides": rides, "platform_hours": hours, "edition": y,
                             "rides_in_older_edition": old["weekday_rides"] if old else "",
                             "hours_in_older_edition": old["platform_hours"] if old else ""}
    out = sorted(rows.values(), key=lambda r: (r["period"][-4:], r["period"], r["route"].zfill(8)))
    with open(HERE / "metro_route_history.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(len(out), "route-fall rows")
    big = [r for r in out if r["hours_in_older_edition"] != "" and r["platform_hours"] and r["hours_in_older_edition"]
           and abs(r["platform_hours"] / r["hours_in_older_edition"] - 1) > 0.15 and r["platform_hours"] > 30]
    print("routes whose platform hours differ by more than 15% between editions:", len(big), [(r["route"], r["period"]) for r in big][:12])


if __name__ == "__main__":
    main()
