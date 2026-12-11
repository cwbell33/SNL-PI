"""Download PSRC's park-and-ride database: capacity and occupancy of the region's lots, by year.

Needs Python 3.9+ and pyproj. Run from the repository folder:

    python library/datasets/psrc-park-and-ride-lots/fetch.py

Writes raw/park_and_ride_lots.csv next to this file (Git ignores raw/: PSRC's terms
don't say whether the data may be republished, so it isn't committed): one row per lot
and year, 2002 onward, for King, Pierce and Snohomish counties (Kitsap is left out),
with capacity (parking spaces), occupancy (cars counted), the utilization rate and
the lot's location converted to latitude and longitude.

Source: Puget Sound Regional Council, "Park_and_Ride" feature service,
https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Park_and_Ride/FeatureServer/0
(ArcGIS Online item 22216a92cbdc47eebf153e2398902738). The counts come from the
region's transit agencies; PSRC notes that some lots are reported by more than one
agency and explains which count it keeps.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

from pyproj import Transformer

URL = ("https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Park_and_Ride/FeatureServer/0/query")
COUNTIES = ("King", "Pierce", "Snohomish")
FIELDS = ["prasset_id", "data_year", "lot_name", "lot_address", "city", "county", "subarea", "ownership_status",
          "capacity", "occupancy", "utilization_rate", "x_coord", "y_coord", "notes"]
# x_coord and y_coord are Washington State Plane North, NAD83, US survey feet (checked against known lots)
to_ll = Transformer.from_crs("EPSG:2285", "EPSG:4326", always_xy=True)
OUT = Path(__file__).parent / "raw" / "park_and_ride_lots.csv"
HEADERS = {"User-Agent": "snl-policy-institute-data-script"}


def get_json(params):
    full = URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(full, headers=HEADERS), timeout=120) as r:
        data = json.loads(r.read().decode("utf-8"))
    if "error" in data:
        raise SystemExit(f"Service error: {data['error']}")
    return data


def main():
    where = "county IN (" + ",".join(f"'{c}'" for c in COUNTIES) + ")"
    rows, offset = [], 0
    while True:
        page = get_json({"where": where, "outFields": ",".join(FIELDS), "f": "json", "orderByFields": "ObjectId",
                         "resultOffset": offset, "resultRecordCount": 2000})
        feats = page.get("features", [])
        for f in feats:
            a = f["attributes"]
            lat = lon = ""
            if a.get("x_coord") and a.get("y_coord"):
                lo, la = to_ll.transform(a["x_coord"], a["y_coord"])
                lat, lon = f"{la:.6f}", f"{lo:.6f}"
            rows.append({**{k: a.get(k) for k in FIELDS if k not in ("x_coord", "y_coord")}, "lat": lat, "lon": lon})
        if not page.get("exceededTransferLimit") and len(feats) < 2000:
            break
        offset += len(feats)
    OUT.parent.mkdir(exist_ok=True)
    rows.sort(key=lambda r: (r["data_year"], r["county"], r["lot_name"] or ""))
    cols = [k for k in FIELDS if k not in ("x_coord", "y_coord")] + ["lat", "lon"]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    last = max(r["data_year"] for r in rows)
    latest = [r for r in rows if r["data_year"] == last]
    print(f"Wrote {len(rows)} lot-years to {OUT.name}; {last}: {len(latest)} lots, "
          f"{sum(r['capacity'] or 0 for r in latest):,} spaces, {sum(r['occupancy'] or 0 for r in latest):,} cars counted")


if __name__ == "__main__":
    main()
