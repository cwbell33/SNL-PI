"""Download WSDOT's state highway traffic counts for King, Pierce and Snohomish counties.

Standard library only. Run from the repository folder:

    python library/datasets/wsdot-traffic-counts-puget-sound/fetch.py

Writes raw/wsdot_traffic_counts.csv next to this file (Git ignores raw/: WSDOT's terms
don't say whether the data may be republished, so it isn't committed): one row per
WSDOT count location inside the three counties, with its annual average daily
traffic (AADT).

Sources:
- WSDOT "Traffic Counts" layer (state highway count locations), ArcGIS service
  https://data.wsdot.wa.gov/arcgis/rest/services/Shared/TrafficData/FeatureServer/0
- County boundaries from the Census Bureau's TIGERweb service (Counties layer), used
  only to keep the locations inside the three counties.
WSDOT replaces the layer each year; ReportingYear says which year a download holds.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

WSDOT = "https://data.wsdot.wa.gov/arcgis/rest/services/Shared/TrafficData/FeatureServer/0/query"
TIGER = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1/query"
COUNTIES = {"53033": "King", "53053": "Pierce", "53061": "Snohomish"}
BBOX = (-123.0, 46.6, -120.8, 48.35)  # lon/lat box around the three counties
FIELDS = ["RouteIdentifier", "StateRouteNumber", "RelatedRouteType", "RelatedRouteQualifier", "Location",
          "DirectionOfTravel", "AccumulatedRouteMile", "AADT", "SingleUnitTruckPct", "DoubleUnitTruckPct",
          "TripleUnitTruckPct", "ReportingYear"]
OUT = Path(__file__).parent / "raw" / "wsdot_traffic_counts.csv"
HEADERS = {"User-Agent": "snl-policy-institute-data-script"}


def get_json(url, params):
    full = url + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(full, headers=HEADERS), timeout=120) as r:
        data = json.loads(r.read().decode("utf-8"))
    if "error" in data:
        raise SystemExit(f"Service error from {url}: {data['error']}")
    return data


def inside(lon, lat, rings):
    """Point in polygon (even-odd rule over all rings, so holes work)."""
    hit = False
    for ring in rings:
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                hit = not hit
    return hit


def main():
    where = "GEOID IN (" + ",".join(f"'{g}'" for g in COUNTIES) + ")"
    counties = get_json(TIGER, {"where": where, "outFields": "GEOID", "outSR": 4326, "f": "json"})["features"]
    shapes = {c["attributes"]["GEOID"]: c["geometry"]["rings"] for c in counties}
    if set(shapes) != set(COUNTIES):
        raise SystemExit("County boundaries missing from TIGERweb")

    rows, offset = [], 0
    while True:
        page = get_json(WSDOT, {
            "where": "1=1", "outFields": ",".join(FIELDS), "outSR": 4326, "f": "json",
            "geometry": ",".join(map(str, BBOX)), "geometryType": "esriGeometryEnvelope", "inSR": 4326,
            "spatialRel": "esriSpatialRelIntersects", "orderByFields": "OBJECTID",
            "resultOffset": offset, "resultRecordCount": 2000})
        feats = page.get("features", [])
        for f in feats:
            lon, lat = f["geometry"]["x"], f["geometry"]["y"]
            county = next((COUNTIES[g] for g, rings in shapes.items() if inside(lon, lat, rings)), None)
            if county:
                a = f["attributes"]
                rows.append({"county": county, **{k: a.get(k) for k in FIELDS},
                             "lat": f"{lat:.6f}", "lon": f"{lon:.6f}"})
        if not page.get("exceededTransferLimit") and len(feats) < 2000:
            break
        offset += len(feats)
    OUT.parent.mkdir(exist_ok=True)
    rows.sort(key=lambda r: (r["RouteIdentifier"] or "", r["AccumulatedRouteMile"] or 0))
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["county"] + FIELDS + ["lat", "lon"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    years = sorted({r["ReportingYear"] for r in rows})
    print(f"Wrote {len(rows)} count locations to {OUT.name}; reporting year(s) {years}")


if __name__ == "__main__":
    main()
