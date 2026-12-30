"""How many legal curb parking spaces lie in front of each kind of home in Seattle. Needs shapely and numpy; run fetch.py first. About a minute.

    python library/datasets/seattle-curb-spaces-by-home/measure.py

Follows the city's own counting rules for parking studies (SDCI Tip 135), on every block front (one side of a street, corner to corner):
1. Start with the curb line. Take off 20 feet next to each crosswalk, marked or not, or 30 feet where that side has a stop sign. The crosswalk is taken
   to start where the first lot starts, since the sidewalk runs along the lot line. Dead ends lose nothing.
2. Take off each driveway and alley, plus 5 feet on each side. Driveways come from the city's map; alleys are gaps of 8 to 35 feet between lots.
3. Count spaces in each stretch that is left with the Tip's table: 16 feet holds 1 car, 32 holds 2, 54 holds 3 and so on, about 19 feet a car.
4. Share each stretch's spaces among the lots behind it, by the feet each lot covers. Fronts marked No Parking Allowed count as zero.
Townhouse lots that touch are treated as one site, so homes at the back share the curb with homes at the front.
Not taken off: fire hydrants (the one city hydrant map we found is marked for approved use only), bus stops, and signs that ban parking on part of a front.

by_home.csv      spaces per home, by kind of home
by_lot.csv       how many lots have 0, 1, 2, 3 or more spaces in front, by kind of home
driveways.csv    lots with one kind of home, with and without a street driveway
photo_check.csv  is not made here: an assistant's reading of 28 random fronts on aerial photos, made before seeing this script's answers
by_area.csv      spaces per home in houses, townhouses and small multiplexes, by council district
"""
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely
from shapely import STRtree

HERE = Path(__file__).parent
KINDS = ["House", "House with a second home on the lot", "Townhouse", "Duplex, triplex or fourplex", "Building with 5 or more homes"]
STRIP, NEAR = 30, 10  # feet from the curb line to look for lots, and for driveways


def load(name):
    with gzip.open(HERE / "raw" / f"{name}.json.gz", "rt") as f:
        return json.load(f)


def kind_of(use, units):
    if use in (2, 6) and units >= 1:
        return KINDS[0] if units == 1 else KINDS[1]
    if use == 29:
        return KINDS[2]
    if use in (3, 4, 5) or (use == 20 and 2 <= units <= 4):  # small condo buildings, many of them a house and its second home sold apart
        return KINDS[3]
    if use in (11, 20, 16) and units >= 5:
        return KINDS[4]


def cars(feet):
    """Tip 135's table: 16-31 feet 1, 32-53 2, 54-69 3, 70-91 4, 92-107 5 ... the same steps repeat every 38 feet."""
    whole, rest = divmod(feet, 38)
    return 2 * int(whole) + (1 if rest >= 16 else 0) + (1 if rest >= 32 else 0)


def spans(tree, shapes, lines, reach):
    """For each line, where each nearby shape lies along it: {line: [(shape, start, end)]}."""
    strips = shapely.buffer(lines, reach, cap_style="flat")
    at, near = tree.query(strips, predicate="intersects")
    parts = shapely.intersection(shapes[near], strips[at])
    xy, which = shapely.get_coordinates(parts, return_index=True)
    along = shapely.line_locate_point(lines[at[which]], shapely.points(xy))
    first, last = np.full(len(at), np.inf), np.full(len(at), -np.inf)
    np.minimum.at(first, which, along)
    np.maximum.at(last, which, along)
    out = defaultdict(list)
    for i in np.flatnonzero(last - first > 1):
        out[int(at[i])].append((int(near[i]), float(first[i]), float(last[i])))
    return out


def merge(cuts):
    out = []
    for a, b in sorted(cuts):
        if out and a <= out[-1][1]:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


def measure():
    """One record per block front, and one per lot."""
    faces = [f for f in load("faces") if f.get("geometry") and len(f["geometry"]["paths"]) == 1 and f["attributes"]["PARKING_CATEGORY"] != "None" and f["attributes"]["WIDTH"]]
    lines = np.array([shapely.LineString(f["geometry"]["paths"][0]) for f in faces])
    info = [f["attributes"] for f in faces]
    ring = lambda f: shapely.make_valid(shapely.union_all([shapely.make_valid(shapely.Polygon(r)) for r in f["geometry"]["rings"] if len(r) > 3])) if len(f["geometry"]["rings"]) < 3 else shapely.make_valid(shapely.Polygon(max(f["geometry"]["rings"], key=len)))
    drive = np.array([ring(f) for f in load("driveways") if f.get("geometry")])
    raw = {f["attributes"]["PIN"]: f for f in load("lots") if f.get("geometry") and f["attributes"]["PIN"]}
    homes = {f["attributes"]["PIN"]: f["attributes"] for f in load("homes")}
    pins = [p for p in raw if p in homes]
    shapes = np.array([ring(raw[p]) for p in pins])
    lots = []
    for p in pins:
        h = homes[p]
        units = (h["SF_UNITS"] or 0) + (h["MF_UNITS"] or 0)
        lots.append({"pin": p, "kind": kind_of(h["LAND_USE_CODE"], units), "homes": units, "built": int(h["YEAR_BUILT"] or 0), "block": h["TRBL20"], "district": h["COUNCIL_DIST"], "spaces": 0.0, "loose": 0.0, "feet": 0.0, "driveway": False, "faces": set()})

    behind, aprons = spans(STRtree(shapes), shapes, lines, STRIP), spans(STRtree(drive), drive, lines, NEAR)
    # a lot belongs to the nearer side of its street
    gap = {(i, l): float(shapely.distance(lines[i], shapes[l])) for i, g in behind.items() for l, _, _ in g}
    sides = defaultdict(list)
    for i, a in enumerate(info):
        sides[a["SEGKEY"]].append(i)
    stops = defaultdict(list)
    for s in load("stops"):
        if s.get("geometry"):
            stops[s["attributes"]["ELMNTKEY"]].append(shapely.Point(s["geometry"]["x"], s["geometry"]["y"]))

    fronts = []
    for i, a in enumerate(info):
        long = lines[i].length
        mine = [(l, s, e) for l, s, e in behind.get(i, []) if all(gap[i, l] <= gap.get((j, l), 99) for j in sides[a["SEGKEY"]])]
        if not mine:
            continue
        edge = merge([[s, e] for _, s, e in mine])
        near_stop = [any(lines[i].project(p) < 60 for p in stops[a["ELMNTKEY"]]), any(lines[i].project(p) > long - 60 for p in stops[a["ELMNTKEY"]])]
        dead_first = "BETWEEN DEAD END" in a["UNITDESC"]
        dead_last = " AND DEAD END" in a["UNITDESC"]
        head = min(edge[0][0], 40) + (30 if near_stop[0] else 20)
        tail = min(long - edge[-1][1], 40) + (30 if near_stop[1] else 20)
        corners = [] if dead_first else [[-1, head]]
        corners += [] if dead_last else [[long - tail, long + 1]]
        alleys = [[x[1], y[0]] for x, y in zip(edge, edge[1:]) if 8 <= y[0] - x[1] <= 35]
        drives = [[s, e] for _, s, e in aprons.get(i, [])]
        banned = a["PARKING_CATEGORY"] == "No Parking Allowed"
        free, loose = [], []
        for cuts, out in ((merge(corners + [[s - 5, e + 5] for s, e in alleys + drives]), free), (merge([c for c in ([-1, 20], [long - 20, long + 1]) if not (dead_first and c[0] < 0) and not (dead_last and c[1] > long)] + alleys + drives), loose)):
            at = 0.0
            for s, e in cuts + [[long, long]]:
                if s - at >= 16:
                    out.append((at, s, 0 if banned else cars(s - at)))
                at = max(at, e)
        for l, s, e in mine:
            lot = lots[l]
            lot["faces"].add(i)
            lot["feet"] += e - s
            for key, stretches in (("spaces", free), ("loose", loose)):
                lot[key] += sum(n * max(0, min(e, y) - max(s, x)) / (y - x) for x, y, n in stretches)
            lot["driveway"] |= any(min(e, y) - max(s, x) > (y - x) / 2 for x, y in drives)
        fronts.append({"key": a["ELMNTKEY"], "street": a["UNITDESC"], "side": a["SIDE"], "category": a["PARKING_CATEGORY"], "feet": round(long), "driveways": len(merge(drives)), "alleys": len(alleys),
                       "spaces": sum(n for _, _, n in free), "loose": sum(n for _, _, n in loose), "city_count": a["TOTAL_SPACES"], "line": lines[i], "free": free, "drives": drives, "lots": [l for l, _, _ in mine]})

    # townhouse lots that touch, or sit within 3 feet, are one site
    town = np.array([k for k, l in enumerate(lots) if l["kind"] == KINDS[2]])
    a, b = STRtree(shapes[town]).query(shapes[town], predicate="dwithin", distance=3)
    root = list(range(len(town)))
    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x
    for x, y in zip(a, b):
        root[find(int(x))] = find(int(y))
    for k, l in enumerate(lots):
        l["site"] = l["pin"]
    for x, k in enumerate(town):
        lots[k]["site"] = lots[town[find(x)]]["pin"]
    return fronts, lots


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


def main():
    fronts, lots = measure()
    sites = defaultdict(lambda: {"homes": 0, "spaces": 0.0, "loose": 0.0, "driveway": False, "faces": set(), "feet": 0.0})
    for l in lots:
        if not l["kind"]:
            continue
        s = sites[l["kind"], l["site"]]
        s["district"] = l["district"]
        s["faces"] |= l["faces"]
        for k in ("homes", "spaces", "loose", "feet"):
            s[k] += l[k]
        s["driveway"] |= l["driveway"]
    middle = lambda v: float(np.median(v))
    each = lambda g, k="spaces": sum(s[k] for s in g) / sum(s["homes"] for s in g)
    out, spread = [], []
    for kind in KINDS:
        g = [s for (k, _), s in sites.items() if k == kind and s["homes"]]
        out.append({"home": kind, "sites": len(g), "homes": sum(s["homes"] for s in g), "homes_per_site": f"{sum(s['homes'] for s in g) / len(g):.1f}", "curb_feet_per_home": round(each(g, "feet")),
                    "spaces_per_site": f"{sum(s['spaces'] for s in g) / len(g):.2f}", "spaces_per_home": f"{each(g):.2f}", "middle_site_spaces_per_home": f"{middle([s['spaces'] / s['homes'] for s in g]):.2f}",
                    "spaces_per_home_if_people_park_closer": f"{each(g, 'loose'):.2f}", "share_of_sites_with_a_street_driveway": f"{sum(s['driveway'] for s in g) / len(g):.3f}"})
        n = [min(3, int(s["spaces"] / s["homes"] + 0.5)) for s in g]
        spread.append({"home": kind, **{f"about_{k}" if k < 3 else "3_or_more": f"{n.count(k) / len(n):.3f}" for k in range(4)}})
    save("by_home.csv", out)
    save("by_lot.csv", spread)
    rows = []
    for kind in (KINDS[0], KINDS[2], KINDS[3]):
        for label, test in (("One street, no street driveway", lambda s: len(s["faces"]) == 1 and not s["driveway"]), ("One street, with a street driveway", lambda s: len(s["faces"]) == 1 and s["driveway"]), ("Corner or two streets", lambda s: len(s["faces"]) > 1), ("No street in front", lambda s: not s["faces"])):
            g = [s for (k, _), s in sites.items() if k == kind and s["homes"] and test(s)]
            rows.append({"home": kind, "lot": label, "sites": len(g), "homes": sum(s["homes"] for s in g), "curb_feet_per_site": round(sum(s["feet"] for s in g) / len(g)), "spaces_per_home": f"{each(g):.2f}"})
    save("driveways.csv", rows)
    rows = []
    for d in range(1, 8):
        r = {"council_district": d}
        for kind, name in zip((KINDS[0], KINDS[2], KINDS[3]), ("house", "townhouse", "multiplex")):
            g = [s for (k, _), s in sites.items() if k == kind and s["homes"] and s["district"] == d]
            r[name] = f"{each(g):.2f}"
        rows.append(r)
    save("by_area.csv", rows)
    live = [f for f in fronts if f["category"] != "No Parking Allowed"]
    print(f"{len(fronts)} block fronts; where parking is allowed, {sum(f['spaces'] for f in live):,} spaces, against {sum(f['city_count'] or 0 for f in live):,} in the city's rough count and {sum(f['loose'] for f in live):,} if people park closer")


if __name__ == "__main__":
    main()
