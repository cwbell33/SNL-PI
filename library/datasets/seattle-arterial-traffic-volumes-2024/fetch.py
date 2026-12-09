"""Download SDOT's 2024 arterial traffic volumes for Seattle.

Standard library only. Run from the repository folder:

    python library/datasets/seattle-arterial-traffic-volumes-2024/fetch.py

Writes seattle_arterial_traffic_volumes_2024.csv next to this file: one row per
arterial flow segment, with its traffic volumes and its line as WKT (longitude
latitude pairs, WGS 84).

Source: Seattle Department of Transportation, "2024 Arterial Traffic Volumes",
City of Seattle GIS open data, item b557859cd84a47d49364022b8583a25b, ArcGIS service
https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/2024_Arterial_Traffic_Volumes/FeatureServer/0
The City describes it as a one-time snapshot for 2024 with no refresh.
"""
import csv
import datetime as dt
import json
import urllib.parse
import urllib.request
from pathlib import Path

URL = ("https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/"
       "2024_Arterial_Traffic_Volumes/FeatureServer/0/query")
FIELDS = ["FLOWSEGID", "STNAME_ORD", "DOWNTOWN", "START_DATE", "AWDT", "ADT", "AWDT_ROUND", "AMPK", "PMPK",
          "DATAQUALIT", "FLAGS", "SegStatus", "DIR_FLOW"]
OUT = Path(__file__).with_name("seattle_arterial_traffic_volumes_2024.csv")
HEADERS = {"User-Agent": "snl-policy-institute-data-script"}


def get_json(params):
    full = URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(full, headers=HEADERS), timeout=120) as r:
        data = json.loads(r.read().decode("utf-8"))
    if "error" in data:
        raise SystemExit(f"Service error: {data['error']}")
    return data


def main():
    rows, offset = [], 0
    while True:
        page = get_json({"where": "1=1", "outFields": ",".join(FIELDS), "outSR": 4326, "f": "json",
                         "orderByFields": "FLOWSEGID", "resultOffset": offset, "resultRecordCount": 2000,
                         "geometryPrecision": 6})
        feats = page.get("features", [])
        for f in feats:
            a = f["attributes"]
            paths = f.get("geometry", {}).get("paths", [])
            wkt = "MULTILINESTRING (" + ", ".join(
                "(" + ", ".join(f"{x:.6f} {y:.6f}" for x, y in p) + ")" for p in paths) + ")" if paths else ""
            start = a.get("START_DATE")
            rows.append({**{k: (a.get(k).strip() if isinstance(a.get(k), str) else a.get(k)) for k in FIELDS},
                         "START_DATE": dt.datetime.fromtimestamp(start / 1000, dt.timezone.utc).date().isoformat()
                         if start else "", "wkt": wkt})
        if not page.get("exceededTransferLimit") and len(feats) < 2000:
            break
        offset += len(feats)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS + ["wkt"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} segments to {OUT.name}")


if __name__ == "__main__":
    main()
