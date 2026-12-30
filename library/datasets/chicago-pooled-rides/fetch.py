"""How pooled Uber and Lyft rides really worked out in Chicago, from the city's public record of every trip.
Needs only Python. About 10 minutes the first time, because the service is slow, seconds after that.

    python library/datasets/chicago-pooled-rides/fetch.py

Asks the city's data service for totals by pickup and drop-off area, one day at a time, for Monday to Thursday in the
second week of October 2019, 2024 and 2025. Answers are kept in raw/ (not committed, under 10 MB).

by_year.csv      how many riders asked to share, how many were matched, and miles, minutes and fares
same_trips.csv   matched rides against rides alone between the same two areas on the same days
by_hour.csv      all rides by day of the week and hour, October 6 to 12, 2025. For this one alone, add the word hours: about 20 seconds
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
SITE = "https://data.cityofchicago.org/resource/"
WEEKS = {2019: ("m6dm-c72p", 7), 2024: ("n26f-ihde", 7), 2025: ("6dvr-xwnh", 6)}
# the 2018-2022 table has no column for "was matched", so there a match is a ride whose car carried more than one booking before it emptied
MATCHED = {2019: "case(trips_pooled > 1, true, true, false)"}


def day(year, date):
    raw = HERE / "raw" / f"{year}-10-{date:02}.json"
    if not raw.exists():
        q = (f"select pickup_community_area as o, dropoff_community_area as d, shared_trip_authorized as asked, {MATCHED.get(year, 'shared_trip_match')} as matched, "
             "count(*) as rides, sum(trip_miles) as miles, sum(trip_seconds) as seconds, sum(fare) as fares, sum(trip_total) as total "
             f"where trip_start_timestamp between '{year}-10-{date:02}T00:00:00' and '{year}-10-{date:02}T23:59:00' group by o, d, asked, matched limit 50000")
        for wait in (5, 15, 30, None):
            try:
                with urllib.request.urlopen(SITE + WEEKS[year][0] + ".json?" + urllib.parse.urlencode({"$query": q}), timeout=170) as r:
                    text = r.read().decode()
                break
            except OSError as e:
                print(year, date, e, flush=True)
                if wait is None:
                    raise
                time.sleep(wait)
        raw.parent.mkdir(exist_ok=True)
        raw.write_text(text)
    return json.loads(raw.read_text())


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, *(HERE / name).read_text().splitlines(), sep="\n")


def hours():
    raw = HERE / "raw" / "2025-hours.json"
    if not raw.exists():
        q = ("select date_extract_dow(trip_start_timestamp) as day, date_extract_hh(trip_start_timestamp) as hour, count(*) as rides, sum(trip_miles) as miles "
             "where trip_start_timestamp between '2025-10-06T00:00:00' and '2025-10-12T23:59:00' group by day, hour limit 200")
        with urllib.request.urlopen(SITE + WEEKS[2025][0] + ".json?" + urllib.parse.urlencode({"$query": q}), timeout=400) as r:
            text = r.read().decode()
        raw.parent.mkdir(exist_ok=True)
        raw.write_text(text)
    rows = sorted(json.loads(raw.read_text()), key=lambda r: ((int(r["day"]) + 6) % 7, int(r["hour"])))
    names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    save("by_hour.csv", [{"day": names[int(r["day"])], "hour": int(r["hour"]), "rides": int(r["rides"]), "miles_with_a_rider": round(float(r["miles"]))} for r in rows])


def main():
    hours()
    if sys.argv[1:] == ["hours"]:
        return
    jobs = [(y, first + i) for y, (_, first) in WEEKS.items() for i in range(4)]
    with ThreadPoolExecutor(2) as pool:  # two at a time: more only slows the city's service
        got = dict(zip(jobs, pool.map(lambda j: day(*j), jobs)))
    years, same = [], []
    for year in WEEKS:
        cells = defaultdict(lambda: [0.0] * 4)  # (from, to, kind) -> rides, miles, seconds, fares
        for (y, _), rows in got.items():
            if y == year:
                for r in rows:
                    kind = "matched" if r.get("asked") and r.get("matched") else "asked, not matched" if r.get("asked") else "alone"
                    for i, k in enumerate(("rides", "miles", "seconds", "fares")):
                        cells[r.get("o"), r.get("d"), kind][i] += float(r.get(k) or 0)
        total = {k: [sum(c[i] for (_, _, kind), c in cells.items() if kind == k) for i in range(4)] for k in ("alone", "asked, not matched", "matched")}
        rides = sum(t[0] for t in total.values())
        for k, (n, mi, s, f) in total.items():
            years.append({"year": year, "ride": k, "rides_in_4_days": round(n), "share_of_rides": f"{n / rides:.4f}", "average_miles": f"{mi / n:.2f}",
                          "average_minutes": f"{s / n / 60:.1f}", "average_fare": f"{f / n:.2f}"})
        pairs = [(cells[o, d, "matched"], cells[o, d, "alone"]) for o, d, k in list(cells) if k == "matched" and o and d and cells[o, d, "alone"][0] >= 20]
        n = sum(m[0] for m, _ in pairs)
        mine = [sum(m[i] for m, _ in pairs) / n for i in (1, 2, 3)]
        alone = [sum(m[0] * a[i] / a[0] for m, a in pairs) / n for i in (1, 2, 3)]  # rides alone, weighted to the matched rides' pairs of areas
        same.append({"year": year, "matched_rides_compared": round(n), "area_pairs": len(pairs), "matched_miles": f"{mine[0]:.2f}", "alone_miles": f"{alone[0]:.2f}",
                     "matched_minutes": f"{mine[1] / 60:.1f}", "alone_minutes": f"{alone[1] / 60:.1f}", "extra_minutes": f"{(mine[1] - alone[1]) / 60:.1f}",
                     "matched_fare": f"{mine[2]:.2f}", "alone_fare": f"{alone[2]:.2f}", "fare_discount": f"{1 - mine[2] / alone[2]:.3f}"})
    save("by_year.csv", years)
    save("same_trips.csv", same)


if __name__ == "__main__":
    main()
