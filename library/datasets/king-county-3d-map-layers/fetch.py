"""Downloads terrain, water and large Seattle buildings for a 3D map of western King County. About a minute. Needs numpy and pillow.

    python library/datasets/king-county-3d-map-layers/fetch.py

Raw downloads go to raw/, which isn't committed. Writes terrain.csv, water.csv and raw/buildings.csv.
The building shapes stay in raw/ because the City layer doesn't state terms for sharing copies.
"""
import csv
import json
import math
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
RAW = HERE / "raw"
WEST, SOUTH, EAST, NORTH = -122.46, 47.27, -121.94, 47.80
COLS, ROWS = 300, 452  # about 130 meters a cell
DEM = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
HYDRO = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer/1/query"
BUILDINGS = "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Building_Outline_2015/FeatureServer/0/query"


def get(url, name, **params):
    path = RAW / name
    if not path.exists():
        req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers={"User-Agent": "Mozilla/5.0 (compatible; research)"})
        with urllib.request.urlopen(req, timeout=90) as r:
            path.write_bytes(r.read())
    return path


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerows(rows)
    print(name, len(rows) - 1, "rows")


def thin(ring, gap):
    """Drops points closer than gap meters to the last one kept."""
    out = [ring[0]]
    for p in ring[1:]:
        if math.hypot((p[0] - out[-1][0]) * 75200, (p[1] - out[-1][1]) * 111200) >= gap:
            out.append(p)
    return out


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    box = f"{WEST},{SOUTH},{EAST},{NORTH}"
    # the server widens the area unless pixels are square in degrees, so ask for square ones and resize
    dem = get(DEM, "dem.tif", bbox=box, bboxSR=4326, imageSR=4326, size="1040,1060", format="tiff", pixelType="F32", interpolation="RSP_BilinearInterpolation", f="image")
    ground = np.array(Image.open(dem), dtype="float32")
    ground = np.where(np.isfinite(ground) & (ground > -50), ground, 0).clip(0)
    ground = np.array(Image.fromarray(ground).resize((COLS, ROWS), Image.Resampling.BOX), dtype=float)
    save("terrain.csv", [["row"] + [f"c{i}" for i in range(COLS)]] + [[i, *(int(round(v)) for v in row)] for i, row in enumerate(ground)])

    hydro = json.loads(get(HYDRO, "hydro.json", where="1=1", geometry=box, geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326, spatialRel="esriSpatialRelIntersects", outFields="NAME,AREAWATER", returnGeometry="true", geometryPrecision=5, maxAllowableOffset=.0001, f="json").read_text())
    rows = [["shape", "ring", "name", "points"]]
    for n, f in enumerate(sorted((f for f in hydro["features"] if int(f["attributes"]["AREAWATER"] or 0) > 40000), key=lambda f: -int(f["attributes"]["AREAWATER"]))):
        for k, ring in enumerate(f["geometry"]["rings"]):
            ring = thin(ring, 25)
            if len(ring) > 3:
                rows.append([n, k, f["attributes"]["NAME"] or "", " ".join(f"{x:.4f},{y:.4f}" for x, y in ring)])
    save("water.csv", rows)

    # outlines of at least 3,000 square feet; roof height is above sea level, in feet, so subtract the ground
    page = lambda i: json.loads(get(BUILDINGS, f"buildings_{i}.json", where="Shape__Area>3000 AND BP99_APEX>0", outFields="OBJECTID,BP99_APEX,Shape__Area", orderByFields="OBJECTID", resultOffset=i * 2000, resultRecordCount=2000, returnGeometry="true", outSR=4326, geometryPrecision=6, maxAllowableOffset=.00002, f="json").read_text()).get("features", [])
    total = json.loads(get(BUILDINGS, "count.json", where="Shape__Area>3000 AND BP99_APEX>0", returnCountOnly="true", f="json").read_text())["count"]
    with ThreadPoolExecutor(4) as pool:
        found = [f for fs in pool.map(page, range(math.ceil(total / 2000))) for f in fs]
    rows = []
    for f in found:
        ring = thin(max(f["geometry"]["rings"], key=len), 4) if f.get("geometry", {}).get("rings") else []
        if len(ring) < 3:
            continue
        x, y = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
        c, r = (x - WEST) / (EAST - WEST) * COLS - .5, (NORTH - y) / (NORTH - SOUTH) * ROWS - .5
        if not (0 <= c < COLS - 1 and 0 <= r < ROWS - 1):
            continue
        i, j = int(r), int(c)
        base = float(np.average(ground[i:i + 2, j:j + 2], weights=np.outer([1 - r + i, r - i], [1 - c + j, c - j])))
        tall = f["attributes"]["BP99_APEX"] * .3048 - base
        if 16 <= tall < 330:
            rows.append([f["attributes"]["OBJECTID"], round(tall), " ".join(f"{a:.5f},{b:.5f}" for a, b in ring[:24])])
    save("raw/buildings.csv", [["id", "height_m", "points"]] + sorted(rows, key=lambda r: -r[1]))
