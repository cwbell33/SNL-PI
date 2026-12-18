"""An independent measure of how much waiting the timetable adds to each transit trip, from r5py.

Needs the same as the travel-time dataset's compute.py (r5py, Java 21, the downloaded OpenStreetMap file and timetables in that
dataset's raw/ folder). Run from the repository folder:

    python library/analysis/puget-sound-commute-mode-choice/r5_wait_measure.py [--max-memory 14G]

For every pair of tracts, r5py's transit travel time over departures every minute from 7:00 to 9:00 on Wednesday 13 January 2027
(the same as the travel-time dataset), at the 5th, 25th and 50th percentiles. The 5th percentile is a trip that leaves just as
a connection is available, the median a typical one, so the median less the 5th is the extra time the schedule costs a typical
departure: waiting that comes from the timetable itself, not from our frequency formula (half the headway at each boarding),
with errors that are independent of ours. measurement_error_check.py uses it as an instrument for our waiting.

r5py's detailed itineraries (which give each trip's waiting and walking directly) were tried first: they ran out of memory with a
short departure window and took about five seconds a pair otherwise, too slow for the 27,000 pairs of the sample.

Writes raw/transit_percentiles.csv (not committed: derived from the agencies' timetables, like the travel-time dataset's times).
"""
import argparse
import csv
import datetime as dt
import sys
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE.parent.parent / "datasets"
TT = DATA / "puget-sound-tract-travel-times"
TRACTS = DATA / "puget-sound-commute-flows-lodes" / "tracts.csv"
DEPARTURE = dt.datetime(2027, 1, 13, 7, 0)
WINDOW = dt.timedelta(hours=2)
MAX_TIME = dt.timedelta(hours=3)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max-memory", default="14G")
    args = ap.parse_args()
    sys.argv = [sys.argv[0], "--max-memory", args.max_memory]  # r5py reads its settings from the command line
    import geopandas as gpd
    import pandas as pd
    import r5py
    from shapely.geometry import Point

    rows = {r["tract"]: r for r in csv.DictReader(open(TRACTS, newline="", encoding="utf-8"))}
    points = gpd.GeoDataFrame({"id": list(rows)}, geometry=[Point(float(r["lon"]), float(r["lat"])) for r in rows.values()],
                              crs="EPSG:4326")
    feeds = list(csv.DictReader(open(TT / "feeds.csv", newline="", encoding="utf-8")))
    osm = TT / "raw" / next(f["file"] for f in feeds if f["source"] == "osm")
    gtfs = [str(TT / "raw" / f["file"]) for f in feeds if f["source"] != "osm"]
    network = r5py.TransportNetwork(str(osm), gtfs, allow_errors=True)
    ttm = r5py.TravelTimeMatrix(network, origins=points, destinations=points, snap_to_network=True, departure=DEPARTURE,
                                departure_time_window=WINDOW, transport_modes=[r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK],
                                max_time=MAX_TIME, percentiles=[5, 25, 50])
    t = pd.DataFrame(ttm)
    print(t.columns.tolist())
    t = t[t.from_id != t.to_id]
    RAW.mkdir(exist_ok=True)
    t.to_csv(RAW / "transit_percentiles.csv", index=False, float_format="%.0f")
    print(f"{len(t):,} pairs written")


if __name__ == "__main__":
    main()
