"""Downloads King County Metro's timetable into raw/ and writes stops.csv and trips_by_hour.csv for the RapidRide E Line and Routes 44 and 270. About 15 seconds.

    python library/datasets/king-county-metro-stops-and-schedules/fetch.py
"""
import csv
import io
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://metro.kingcounty.gov/GTFS/google_transit.zip"
NAMES = {("E Line", "0"): "to Aurora Village", ("E Line", "1"): "to downtown Seattle", ("44", "0"): "to Ballard", ("44", "1"): "to the U District", ("270", "0"): "to Bellevue", ("270", "1"): "to the U District"}
secs = lambda t: sum(int(x) * m for x, m in zip(t.split(":"), (3600, 60, 1)))


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    raw = HERE / "raw" / "google_transit.zip"
    if not raw.exists():
        raw.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; research)"}), timeout=100) as r:
            raw.write_bytes(r.read())
    z = zipfile.ZipFile(raw)
    table = lambda name: csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))
    print("timetable", next(table("feed_info.txt"))["feed_version"])
    routes = {r["route_id"]: r["route_short_name"] for r in table("routes.txt") if r["route_short_name"] in ("E Line", "44", "270")}
    weekday = {r["service_id"] for r in table("calendar.txt") if all(r[d] == "1" for d in ("tuesday", "wednesday", "thursday"))}
    trips = {r["trip_id"]: (routes[r["route_id"]], r["direction_id"]) for r in table("trips.txt") if r["route_id"] in routes and r["service_id"] in weekday}
    stop_names = {r["stop_id"]: r["stop_name"] for r in table("stops.txt")}
    times = defaultdict(list)
    for r in table("stop_times.txt"):
        if r["trip_id"] in trips:
            times[r["trip_id"]].append(r)
    hours, runs = Counter(), defaultdict(list)
    for t, rs in times.items():
        rs.sort(key=lambda r: int(r["stop_sequence"]))
        start = secs(rs[0]["departure_time"])
        hours[trips[t], start // 3600] += 1
        runs[trips[t], start // 3600].append((secs(rs[-1]["arrival_time"]) - start, t))
    save("trips_by_hour.csv", [{"route": d[0], "direction": NAMES[d], "hour": h, "trips": n, "average_minutes": round(sum(s for s, _ in runs[d, h]) / n / 60, 1)} for (d, h), n in sorted(hours.items())])
    out = []
    for d in NAMES:
        for hour in (8, 12, 17):
            trip = sorted(runs[d, hour])[len(runs[d, hour]) // 2][1]  # the trip of middle length that starts in this hour
            rs = times[trip]
            first = secs(rs[0]["departure_time"])
            out += [{"route": d[0], "direction": NAMES[d], "starting_hour": hour, "order": n, "stop": stop_names[r["stop_id"]], "feet_from_start": round(float(r["shape_dist_traveled"] or 0)), "scheduled_minutes": round((secs(r["arrival_time"]) - first) / 60, 2)} for n, r in enumerate(rs, 1)]
    save("stops.csv", out)
    print(len(out), "rows,", len(trips), "weekday trips")
