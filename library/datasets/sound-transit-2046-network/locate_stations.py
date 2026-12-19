"""Put each station of the 2046 network on the map, from the place stations.csv gives it.

Run from the repository folder, after the tract travel-time dataset's fetch.py (washington-latest.osm.pbf and the GTFS feeds):

    python library/datasets/sound-transit-2046-network/locate_stations.py

Needs the osmium package. The place column holds one of:
- "Street A & Street B" (several separated by ";", for a station "between" two cross streets): the nodes a way named A and a way
  named B share in OpenStreetMap, or the midpoint of their closest nodes if within 150 m; "ref:I 405" matches a way by its ref;
- "osm:Name": the mean of the nodes of OpenStreetMap features with that exact name;
- "gtfs:feed:pattern": the mean of the stops in that agency's GTFS feed whose names match the pattern (an existing station or
  transit centre).
A station with no place (the Everett stations; Beardslee Blvd on Stride S3; Avalon, removed) is left without coordinates.
Writes stations_located.csv: stations.csv with lat, lon and how each was found. Good to about a block; the projects' EIS drawings
would place stations more exactly.
"""
import csv
import math
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import osmium

HERE = Path(__file__).parent
RAW_TT = HERE.parents[0] / "puget-sound-tract-travel-times" / "raw"
PBF = RAW_TT / "washington-latest.osm.pbf"
BOX = (47.15, -122.55, 48.05, -121.95)


def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])))


class Ways(osmium.SimpleHandler):
    def __init__(self, names, refs, features):
        super().__init__()
        self.names, self.refs, self.features = names, refs, features
        self.nodes = defaultdict(dict)
        self.feat = defaultdict(list)

    def take(self, key, w):
        for nd in w.nodes:
            if nd.location.valid():
                p = (nd.location.lat, nd.location.lon)
                if BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]:
                    self.nodes[key][nd.ref] = p

    def way(self, w):
        n, r = w.tags.get("name"), w.tags.get("ref", "")
        if "highway" in w.tags:
            if n in self.names:
                self.take(n, w)
            for ref in self.refs:
                if ref in [x.strip() for x in r.split(";")]:
                    self.take("ref:" + ref, w)
        if n in self.features:
            for nd in w.nodes:
                if nd.location.valid():
                    self.feat[n].append((nd.location.lat, nd.location.lon))

    def node(self, nd):
        n = nd.tags.get("name")
        if n in self.features:
            self.feat[n].append((nd.location.lat, nd.location.lon))


def intersect(nodes, a, b):
    na, nb = nodes.get(a), nodes.get(b)
    if not na or not nb:
        return None, f"not found ({a if not na else b})"
    shared = set(na) & set(nb)
    if shared:
        pts = [na[k] for k in shared]
        mlat, mlon = sorted(p[0] for p in pts)[len(pts) // 2], sorted(p[1] for p in pts)[len(pts) // 2]
        pts = [p for p in pts if km(p, (mlat, mlon)) < 0.3]
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), "shared node"
    best = min(((km(p, q), p, q) for p in na.values() for q in nb.values()), key=lambda t: t[0])
    if best[0] > 0.15:
        return None, f"closest nodes {best[0] * 1000:.0f} m apart"
    return ((best[1][0] + best[2][0]) / 2, (best[1][1] + best[2][1]) / 2), f"closest nodes, {best[0] * 1000:.0f} m apart"


def gtfs(feed, pattern):
    with zipfile.ZipFile(RAW_TT / f"gtfs_{feed}.zip") as z:
        rows = list(csv.DictReader(line.decode("utf-8-sig") for line in z.open("stops.txt")))
    pts = [(float(r["stop_lat"]), float(r["stop_lon"])) for r in rows if re.search(pattern, r["stop_name"])]
    return pts


def main():
    with open(HERE / "stations.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    names, refs, features = set(), set(), set()
    for r in rows:
        for part in filter(None, (x.strip() for x in r["place"].split(";"))):
            if part.startswith("osm:"):
                features.add(part[4:])
            elif "&" in part:
                for n in (s.strip() for s in part.split("&")):
                    (refs.add(n[4:]) if n.startswith("ref:") else names.add(n))
    h = Ways(names, refs, features)
    h.apply_file(str(PBF), locations=True)
    out, missing = [], 0
    for r in rows:
        pts, how = [], []
        for part in filter(None, (x.strip() for x in r["place"].split(";"))):
            if part.startswith("gtfs:"):
                _, feed, pat = part.split(":", 2)
                p = gtfs(feed, pat)
                if p:
                    pts.append((sum(x[0] for x in p) / len(p), sum(x[1] for x in p) / len(p)))
                how.append(f"{part}: {len(p)} stops")
            elif part.startswith("osm:"):
                p = h.feat.get(part[4:], [])
                if p:
                    pts.append((sum(x[0] for x in p) / len(p), sum(x[1] for x in p) / len(p)))
                how.append(f"{part}: {len(p)} nodes")
            else:
                a, b = (s.strip() for s in part.split("&"))
                p, m = intersect(h.nodes, a, b)
                how.append(f"{part}: {m}")
                if p:
                    pts.append(p)
        if r["place"] and not pts:
            missing += 1
        out.append(dict(r, lat=f"{sum(p[0] for p in pts) / len(pts):.6f}" if pts else "",
                        lon=f"{sum(p[1] for p in pts) / len(pts):.6f}" if pts else "", located_by="; ".join(how)))
    with open(HERE / "stations_located.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(f"{r['project'][:22]:22s} {r['station'][:30]:30s} {r['lat']:>10s} {r['lon']:>11s} | {r['located_by'][:110]}")
    print(f"{missing} station(s) with a place not found")


if __name__ == "__main__":
    main()
