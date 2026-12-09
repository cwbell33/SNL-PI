"""Compute weekday-morning car and transit travel times between every pair of
census tracts in King, Pierce and Snohomish counties.

Needs Python 3.9+, r5py (python -m pip install r5py) and Java 21. If Java isn't
installed system-wide, point JAVA_HOME at a Java 21 folder first. Run from the
repository folder, after fetch.py here and the LODES dataset's fetch.py (for the
tract points):

    python library/datasets/puget-sound-tract-travel-times/fetch.py
    python library/datasets/puget-sound-tract-travel-times/compute.py

It routes with r5py, the Python interface to Conveyal's R5 routing engine, on the
OpenStreetMap road and path network and the agencies' published timetables
(GTFS) in raw/. Origins and destinations are the tract points in
../puget-sound-commute-flows-lodes/tracts.csv.

- Car: door-to-door driving time at the speeds R5 takes from OpenStreetMap,
  without traffic.
- Transit: walking to a stop, waiting, riding and transferring, and walking from
  the last stop. For each pair, the median over departures every minute from
  7:00 to 9:00 on the date below (r5py's departure time window).

It writes:
- raw/travel_times.csv (not committed): every pair of tracts, both modes, in
  minutes. It is left out of Git because it is about 23 MB and because the transit
  agencies' terms don't clearly allow republishing data derived from their feeds
  (a maintainer should decide; see the README);
- county_travel_times.csv (committed): median times between and within counties.
The first run builds R5's network from the OpenStreetMap file, which takes several
minutes; r5py also downloads the R5 program itself once.
"""
import argparse
import csv
import datetime as dt
import sys
from pathlib import Path

DEPARTURE = dt.datetime(2027, 1, 13, 7, 0)  # a Wednesday covered by every feed in feeds.csv
WINDOW = dt.timedelta(hours=2)
MAX_TIME = dt.timedelta(hours=3)
HERE = Path(__file__).parent
RAW = HERE / "raw"
TRACTS = HERE.parent / "puget-sound-commute-flows-lodes" / "tracts.csv"


def main():
    ap = argparse.ArgumentParser(description="Tract-to-tract car and transit travel times")
    ap.add_argument("--max-memory", default="75%", help="memory for Java, for example 20G (default 75%%)")
    args = ap.parse_args()
    sys.argv = [sys.argv[0], "--max-memory", args.max_memory]  # r5py reads its settings from the command line

    import geopandas as gpd
    import pandas as pd
    import r5py
    from shapely.geometry import Point

    with open(TRACTS, newline="", encoding="utf-8") as f:
        rows = {r["tract"]: r for r in csv.DictReader(f)}  # the point is the same in every year
    points = gpd.GeoDataFrame(
        {"id": list(rows), "county": [r["county"] for r in rows.values()]},
        geometry=[Point(float(r["lon"]), float(r["lat"])) for r in rows.values()], crs="EPSG:4326")

    feeds = list(csv.DictReader(open(HERE / "feeds.csv", newline="", encoding="utf-8")))
    for feed in feeds:
        if feed["service_end"] and not feed["service_start"] <= DEPARTURE.date().isoformat() <= feed["service_end"]:
            sys.exit(f"{feed['source']} runs {feed['service_start']} to {feed['service_end']}, which doesn't "
                     f"cover {DEPARTURE.date()}: choose another DEPARTURE date or refresh the feeds")
    osm = RAW / next(f["file"] for f in feeds if f["source"] == "osm")
    gtfs = [str(RAW / f["file"]) for f in feeds if f["source"] != "osm"]
    print("Building the network (several minutes the first time)")
    # allow_errors: Everett Transit's feed (December 2026) has empty fare tables, which R5 otherwise rejects.
    # Fares aren't used here. R5 still reports the errors it tolerates.
    network = r5py.TransportNetwork(str(osm), gtfs, allow_errors=True)

    results = {}
    # Car routing doesn't use timetables, so a one-minute window is enough; r5py warns about it, harmlessly.
    for mode, modes, window in (("car", [r5py.TransportMode.CAR], dt.timedelta(minutes=1)),
                                ("transit", [r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK], WINDOW)):
        print(f"Routing by {mode}")
        ttm = r5py.TravelTimeMatrix(network, origins=points, destinations=points, snap_to_network=True,
                                    departure=DEPARTURE, departure_time_window=window,
                                    transport_modes=modes, max_time=MAX_TIME, percentiles=[50])
        results[mode] = pd.DataFrame(ttm).set_index(["from_id", "to_id"])["travel_time"].rename(f"{mode}_min")

    table = pd.concat(results.values(), axis=1).reset_index()
    table = table[table.from_id != table.to_id]
    table.to_csv(RAW / "travel_times.csv", index=False, float_format="%.0f")

    county = dict(zip(points.id, points.county))
    table["from_county"], table["to_county"] = table.from_id.map(county), table.to_id.map(county)
    summary = (table.groupby(["from_county", "to_county"])
               .agg(pairs=("car_min", "size"), car_median_min=("car_min", "median"),
                    transit_median_min=("transit_min", "median"),
                    transit_unreachable_share=("transit_min", lambda s: s.isna().mean()))
               .reset_index())
    summary.to_csv(HERE / "county_travel_times.csv", index=False, float_format="%.3f")
    print(summary.to_string(index=False))
    print(f"Car times missing for {table.car_min.isna().sum():,} pairs; transit unreachable within "
          f"{MAX_TIME} for {table.transit_min.isna().sum():,} of {len(table):,} pairs")


if __name__ == "__main__":
    main()
