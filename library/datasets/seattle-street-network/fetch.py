"""Seattle's streets as a network a car can be routed over: corners and the streets between them, from the city's Street Network Database.
Needs shapely and scipy. Under a minute.

    python library/datasets/seattle-street-network/fetch.py

Downloads go to raw/ (not committed, about 30 MB). Writes corners.csv and streets.csv.
"""
import csv
import json
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely import STRtree, points
from shapely.geometry import shape

HERE = Path(__file__).parent
STREETS = "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Street_Network_Database_SND/FeatureServer/0/query"
TRACTS = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer/6/query"
KIND = {1: "local", 5: "major", 9: "state highway", 13: "interstate"}
OPEN = {0, 1, 2, 4, 7, 8, 40}  # leaves out alleys, transit-only streets, stairs, walkways, trails, railroads and docks


def ask(url, **q):
    with urllib.request.urlopen(url, urllib.parse.urlencode(q).encode(), timeout=60) as r:
        return json.load(r)


def pages(name, url, **q):
    raw = HERE / "raw" / f"{name}.json"
    if not raw.exists():
        n = ask(url, where=q["where"], returnCountOnly="true", f="json")["count"]
        step = 2000 if name == "streets" else 100
        with ThreadPoolExecutor(4) as pool:
            parts = pool.map(lambda o: ask(url, resultOffset=o, resultRecordCount=step, f="geojson", outSR=4326, **q)["features"], range(0, n, step))
        rows = [f for p in parts for f in p]
        assert len(rows) == n, (name, len(rows), n)
        raw.parent.mkdir(exist_ok=True)
        raw.write_text(json.dumps(rows))
    return json.loads(raw.read_text())


def main():
    streets = pages("streets", STREETS, where="1=1", outFields="F_INTR_ID,T_INTR_ID,SND_FEACODE,ST_CODE,GIS_SEG_LENGTH", orderByFields="OBJECTID", geometryPrecision=6)
    tracts = pages("tracts", TRACTS, where="STATE='53' AND COUNTY='033' AND TRACT<'012200'", outFields="GEOID", orderByFields="GEOID", geometryPrecision=6)
    where, links = {}, []
    for s in streets:
        p = s["properties"]
        if p["SND_FEACODE"] in KIND and p["ST_CODE"] in OPEN and s["geometry"]:
            line = s["geometry"]["coordinates"]
            line = line if s["geometry"]["type"] == "LineString" else [c for part in line for c in part]
            a, b = p["F_INTR_ID"], p["T_INTR_ID"]
            where.setdefault(a, line[0])
            where.setdefault(b, line[-1])
            if a != b:
                links.append((a, b, p["GIS_SEG_LENGTH"] / 5280, KIND[p["SND_FEACODE"]]))
    ids = {n: i for i, n in enumerate(sorted(where))}
    i, j = [ids[k[0]] for k in links], [ids[k[1]] for k in links]
    _, part = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(len(ids), len(ids))), directed=False)
    main_part = np.bincount(part).argmax()  # drop scraps that no road joins to the rest
    keep = {n for n, k in ids.items() if part[k] == main_part}
    xy = np.array([where[n] for n in sorted(keep)])
    tree = STRtree([shape(t["geometry"]) for t in tracts])
    corner, tract = tree.query(points(xy), predicate="within")
    inside = dict(zip(corner.tolist(), tract.tolist()))
    local = defaultdict(int)
    for a, b, _, kind in links:
        if kind in ("local", "major"):
            local[a] += 1
            local[b] += 1
    with open(HERE / "corners.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["corner", "lon", "lat", "tract", "on_a_street"])
        for k, n in enumerate(sorted(keep)):
            w.writerow([n, f"{xy[k][0]:.5f}", f"{xy[k][1]:.5f}", tracts[inside[k]]["properties"]["GEOID"] if k in inside else "", int(local[n] > 0)])
    with open(HERE / "streets.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["from_corner", "to_corner", "miles", "kind"])
        w.writerows((a, b, f"{m:.4f}", k) for a, b, m, k in links if a in keep and b in keep)
    print(f"{len(keep):,} corners ({len(ids) - len(keep)} cut off and dropped), {sum(a in keep and b in keep for a, b, *_ in links):,} streets, {len(tracts)} tracts")
    print({k: round(sum(m for *_, m, kk in links if kk == k)) for k in KIND.values()}, "miles")


if __name__ == "__main__":
    main()
