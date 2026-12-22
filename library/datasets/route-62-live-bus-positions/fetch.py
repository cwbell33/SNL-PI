"""Record live positions of buses on Route 62 and the routes that share its streets.

    python library/datasets/route-62-live-bus-positions/fetch.py [hours]

Reads King County Metro's public real-time feed (no key) about every 10 seconds, and only when the file has changed. Appends one row
per new bus report to raw/positions.csv (not committed). Vehicles are buses, not people; no driver or rider data is in the feed.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://s3.amazonaws.com/kcm-alerts-realtime-prod/vehiclepositions_pb.json"
ROUTES = {"100252": "62", "102574": "40", "100184": "31", "100193": "32", "102576": "C Line"}  # route_id in Metro's timetable feed
OUT = Path(__file__).parent / "raw" / "positions.csv"
COLS = ["vehicle", "route", "direction", "trip", "start_date", "time", "lat", "lon", "status", "stop_id", "stop_sequence"]


def main():
    end = time.time() + 3600 * float(sys.argv[1] if len(sys.argv) > 1 else 1)
    OUT.parent.mkdir(exist_ok=True)
    new = not OUT.exists()
    seen, etag = {}, ""
    with open(OUT, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(COLS)
        while time.time() < end:
            try:
                q = urllib.request.Request(URL, headers={"User-Agent": "transit-research", "If-None-Match": etag})
                with urllib.request.urlopen(q, timeout=15) as r:
                    etag = r.headers.get("ETag", "")
                    d = json.load(r)
                for e in d["entity"]:
                    v = e.get("vehicle", {})
                    t, p = v.get("trip", {}), v.get("position", {})
                    if t.get("route_id") in ROUTES and seen.get(v["vehicle"]["id"]) != v.get("timestamp"):
                        seen[v["vehicle"]["id"]] = v.get("timestamp")
                        w.writerow([v["vehicle"]["id"], ROUTES[t["route_id"]], t.get("direction_id"), t.get("trip_id"), t.get("start_date"), v.get("timestamp"),
                                    p.get("latitude"), p.get("longitude"), v.get("current_status"), v.get("stop_id"), v.get("current_stop_sequence")])
                f.flush()
            except urllib.error.HTTPError as e:
                if e.code != 304:
                    print(time.ctime(), e, flush=True)
            except Exception as e:  # keep recording through short outages
                print(time.ctime(), e, flush=True)
            time.sleep(10)


if __name__ == "__main__":
    main()
