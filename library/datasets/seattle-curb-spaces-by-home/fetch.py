"""Download the public maps that measure.py uses, into raw/ (not committed). Needs only Python; a few minutes, about 150 MB.

    python library/datasets/seattle-curb-spaces-by-home/fetch.py

All come from the City of Seattle's open map services. Distances are in feet (state plane, EPSG 2926).
"""
import gzip
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(__file__).parent / "raw"
CITY = "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/"
LAYERS = {
    "faces": ("Blockface/FeatureServer/1", "ELMNTKEY,SEGKEY,UNITDESC,SIDE,WIDTH,BLOCKFACE_LENGTH,PARKING_CATEGORY,TOTAL_SPACES,CSM", "1=1", True),
    "driveways": ("Driveways_and_Parking_Lots/FeatureServer/10", "OBJECTID", "1=1", True),
    "lots": ("Parcel_Boundary/FeatureServer/0", "PIN,PRESENTUSE", "1=1", True),
    "homes": ("King_County_Tax_Parcel_Centroids_with_select_City_of_Seattle_geographic_overlays/FeatureServer/0",
              "PIN,LAND_USE_CODE,SF_UNITS,MF_UNITS,YEAR_BUILT,TRBL20,ZONELUT,CENTER_NO,COUNCIL_DIST,POINT_X,POINT_Y", "1=1", False),
    "stops": ("SDOT_Street_Signs/FeatureServer/1", "ELMNTKEY,SEGKEY,DISTANCE,WIDTH,SIGNTYPE", "SIGNTYPE LIKE 'R1-1%' AND CURRENT_STATUS='INSVC'", True),
}


def ask(url, **q):
    for wait in (1, 3, 9, 0):
        try:
            r = urllib.request.Request(url, urllib.parse.urlencode({"f": "json", **q}).encode(), {"Accept-Encoding": "gzip"})
            with urllib.request.urlopen(r, timeout=90) as f:
                data = f.read()
                got = json.loads(gzip.decompress(data) if f.headers.get("Content-Encoding") == "gzip" else data)
            if "error" not in got:
                return got
        except OSError as e:
            got = e
        time.sleep(wait)
    raise SystemExit(f"{url}: {got}")


def layer(name):
    path = RAW / f"{name}.json.gz"
    if path.exists():
        return
    where, fields, keep, shape = LAYERS[name]
    url = CITY + where + "/query"
    ids = sorted(ask(url, where=keep, returnIdsOnly="true")["objectIds"])
    parts = [ids[i:i + 1000] for i in range(0, len(ids), 1000)]
    page = lambda p: ask(url, where=f"({keep}) AND OBJECTID>={p[0]} AND OBJECTID<={p[-1]}", outFields=fields, returnGeometry=str(shape).lower(), outSR=2926, geometryPrecision=1, resultRecordCount=2000)["features"]
    with ThreadPoolExecutor(6) as pool:
        rows = [r for part in pool.map(page, parts) for r in part]
    assert len(rows) == len(ids), f"{name}: got {len(rows)} of {len(ids)}"
    with gzip.open(path, "wt") as f:
        json.dump(rows, f)
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    for name in LAYERS:
        layer(name)
