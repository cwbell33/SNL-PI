"""Put each proposed station on the map: the mean of its entrance intersections, as the Draft EIS names them, found in OpenStreetMap.

Run from the repository folder, after the tract travel-time dataset's fetch.py (which downloads washington-latest.osm.pbf):

    python library/datasets/sound-transit-ballard-link-draft-eis/locate_stations.py

Needs the osmium package. For each intersection "Street A & Street B" in stations.csv's entrances column it takes the nodes that a
way named A and a way named B share (streets, footways and paths, in central and north Seattle). Where the two never share a node
(one passes over the other on a bridge or viaduct) it takes the midpoint of the closest pair of their nodes, if within 150 m.
A name not found exactly is tried without its leading direction word (West, North...). Writes stations_located.csv: stations.csv
with lat, lon, the method used for each intersection and the distance between the entrances (km). The EIS drawings
(Appendix J) would place stations more exactly; this is good to about a block.
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import osmium

HERE = Path(__file__).parent
PBF = HERE.parents[1] / "datasets" / "puget-sound-tract-travel-times" / "raw" / "washington-latest.osm.pbf"
BOX = (47.57, -122.42, 47.70, -122.30)  # south, west, north, east
DIRS = ("North ", "South ", "East ", "West ", "Northwest ", "Southwest ")


def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])))


def wanted_names(rows):
    names = set()
    for r in rows:
        for x in r["entrances"].split(";"):
            for n in x.split("&"):
                n = n.strip()
                names.add(n)
                for d in DIRS:
                    if n.startswith(d):
                        names.add(n[len(d):])
    return names


class Streets(osmium.SimpleHandler):
    def __init__(self, names):
        super().__init__()
        self.names, self.nodes = names, defaultdict(dict)  # name -> {node id: (lat, lon)}

    def way(self, w):
        n = w.tags.get("name")
        if n not in self.names or "highway" not in w.tags:
            return
        for nd in w.nodes:
            if nd.location.valid():
                lat, lon = nd.location.lat, nd.location.lon
                if BOX[0] <= lat <= BOX[2] and BOX[1] <= lon <= BOX[3]:
                    self.nodes[n][nd.ref] = (lat, lon)


def lookup(nodes, name):
    if nodes.get(name):
        return nodes[name], name
    for d in DIRS:
        if name.startswith(d) and nodes.get(name[len(d):]):
            return nodes[name[len(d):]], name[len(d):]
    return None, None


def intersect(nodes, a, b):
    na, fa = lookup(nodes, a)
    nb, fb = lookup(nodes, b)
    if not na or not nb:
        return None, f"not found ({a if not na else b})"
    shared = set(na) & set(nb)
    tag = "" if (fa, fb) == (a, b) else f" (as {fa} & {fb})"
    if shared:
        pts = [na[k] for k in shared]
        if len(pts) > 1:  # a street can cross another twice far apart; keep the shared nodes near their median
            mlat, mlon = sorted(p[0] for p in pts)[len(pts) // 2], sorted(p[1] for p in pts)[len(pts) // 2]
            pts = [p for p in pts if km(p, (mlat, mlon)) < 0.15]
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), "shared node" + tag
    best = min(((km(p, q), p, q) for p in na.values() for q in nb.values()), key=lambda t: t[0])
    if best[0] > 0.15:
        return None, f"closest nodes {best[0] * 1000:.0f} m apart"
    return ((best[1][0] + best[2][0]) / 2, (best[1][1] + best[2][1]) / 2), f"closest nodes, {best[0] * 1000:.0f} m apart" + tag


def main():
    with open(HERE / "stations.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    h = Streets(wanted_names(rows))
    h.apply_file(str(PBF), locations=True)
    print(f"{len(h.nodes)} of the street names found in OpenStreetMap")
    out, bad = [], 0
    for r in rows:
        pts, how = [], []
        for x in r["entrances"].split(";"):
            a, b = (s.strip() for s in x.split("&"))
            p, m = intersect(h.nodes, a, b)
            how.append(f"{a} & {b}: {m}")
            if p:
                pts.append(p)
        if not pts:
            bad += 1
            print(f"{r['alternative']} {r['station']}: no intersection found ({'; '.join(how)})")
        lat = sum(p[0] for p in pts) / len(pts) if pts else ""
        lon = sum(p[1] for p in pts) / len(pts) if pts else ""
        spread = max((km(p, q) for p in pts for q in pts), default=0.0)
        out.append(dict(r, lat=f"{lat:.6f}" if pts else "", lon=f"{lon:.6f}" if pts else "",
                        entrance_spread_km=f"{spread:.3f}", located_by="; ".join(how)))
    with open(HERE / "stations_located.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(f"{r['alternative']:7s} {r['station']:32s} {r['lat']:>10s} {r['lon']:>11s}  spread {r['entrance_spread_km']} km  | {r['located_by']}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
