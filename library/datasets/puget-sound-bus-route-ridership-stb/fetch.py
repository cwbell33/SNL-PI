"""Download average weekday riders by bus route for King County Metro, Sound Transit Express and Community Transit, and riders
by stop, from Seattle Transit Blog's ridership tool (which holds the agencies' automatic passenger counts).

Python 3.9+, no packages. Run from the repository folder (about a minute; four requests at a time, to be gentle on a small site):

    python library/datasets/puget-sound-bus-route-ridership-stb/fetch.py

Writes, into raw/ only (the site states no terms for redistributing its data, see README.md):
- route_weekday_riders.csv: agency, route, service change (period), average weekday riders. Each route's latest period, and
  every period from fall 2023 on.
- stops/<agency>_<route>_<period>.csv: the site's own stop-by-stop download for each route's latest period.
"""
import csv
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(__file__).parent / "raw"
BASE = "https://seattletransitridership.com/api/"
NAMES = {"671": "A Line", "672": "B Line", "673": "C Line", "674": "D Line", "675": "E Line", "676": "F Line", "677": "G Line",
         "678": "H Line", "701": "Swift Blue", "702": "Swift Green", "703": "Swift Orange"}
# Periods from the site's own list (frontend/app.js, serviceChangeMapping), oldest first
PERIODS = {"233": "2023-09-02 to 2024-03-29", "2310": "October 2023", "241": "2024-03-30 to 2024-09-13", "243": "2024-09-14 to 2025-03-28",
           "2410": "October 2024", "251": "2025-03-29 to 2025-08-29", "253": "2025-08-30 to 2026-03-27", "2510": "October 2025",
           "261": "2026-03-28 to 2026-08-28", "2610": "October 2026"}


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "transit-research-script"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read().decode("utf-8")
        except Exception as e:
            err = e
    raise RuntimeError(f"{path}: {err}")


def one(job):
    agency, route = job
    rows, notes = [], []
    have = json.loads(get(f"agencies/{agency}/routes/{route}/serviceChanges"))
    wanted = [p for p in PERIODS if p in have]
    for p in wanted:
        try:
            d = json.loads(get(f"ridershipCharts?agency={agency}&route={route}&serviceChange={p}"))["routeDataJson"]
            rows.append([agency, NAMES.get(route, route), p, PERIODS[p], d["avgWeekdayRidership"], p == wanted[-1], d.get("destinations", "")])
        except Exception as e:
            notes.append(f"{agency} {route} {p}: {e}")
    if wanted:
        f = RAW / "stops" / f"{agency}_{route}_{wanted[-1]}.csv"
        if not f.exists():
            try:
                f.write_text(get(f"ridershipData/{agency}/{route}/{wanted[-1]}"), encoding="utf-8")
            except Exception as e:
                notes.append(f"stops {agency} {route}: {e}")
    return rows, notes


def main():
    (RAW / "stops").mkdir(parents=True, exist_ok=True)
    jobs = [(a, r) for a in json.loads(get("agencies")) for r in json.loads(get(f"agencies/{a}/routes"))]
    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, jobs))
    rows = [r for x, _ in out for r in x]
    with open(RAW / "route_weekday_riders.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["agency", "route", "period_code", "period", "avg_weekday_riders", "latest_for_route", "destinations"])
        w.writerows(rows)
    print(f"{len(jobs)} routes, {len(rows)} route-periods")
    for _, notes in out:
        for n in notes:
            print("  not read:", n[:200])


if __name__ == "__main__":
    main()
