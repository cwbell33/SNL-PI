"""Build the street network and traffic for the Route 62 simulation, Denny Way to N 45th St.

    python library/analysis/route-62-simulation/network.py

After street_inventory.py in route-62-walkthrough (for the OpenStreetMap files) and fetch.py in seattle-signals-bus-lanes-counts-route-62 (traffic counts). Needs eclipse-sumo, sumolib, libsumo and scipy.
Streets, lanes, turn lanes and signal places come from OpenStreetMap. Traffic comes from the City's directional counts, the latest at
each spot since 2015 (where the City lists one direction and a both-ways total, the other direction is the difference). A count from before 2022 is used only where the street has no newer one within 600 meters, scaled by the middle
ratio of new to old where a street was counted both times.
Trips are then the likeliest set that matches the counts, starting from drivers who mostly go straight (the method of Van Zuylen and
Willumsen, 1980). Writes raw/ (not committed), counts.csv and fit.csv.
"""
import csv
import datetime
import glob
import json
import math
import os
import re
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import quoteattr as q

import numpy as np
import sumo
import sumolib
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
RAW, WALK = HERE / "raw", HERE.parent / "route-62-walkthrough" / "raw"
HOME = Path(sumo.__file__).parent
BIN = Path(sys.executable).parent
SOUTH, NORTH, REACH = 47.6176, 47.6622, 300
KEEP = {"trunk", "trunk_link", "primary", "secondary", "tertiary", "residential", "unclassified", "primary_link", "secondary_link", "tertiary_link", "living_street", "busway"}
ARTERIAL = {"primary", "secondary", "tertiary"}
BRIDGE = "53128122 1808034678 1808034690 3305283095 3305283096 504894105 507964903 3387162893 3305283084 3734039444 504894106"  # one junction, mapped as pieces a few feet long
PIN = {"980381476": ("N 40TH ST", "WHITMAN AVE N", "W", "E"), "-980381476": ("N 40TH ST", "WHITMAN AVE N", "W", "W"), "6479879": ("FLORENTIA ST", "QUEEN ANNE E AVE N", "E", "E"), "-331623984": ("FLORENTIA ST", "QUEEN ANNE E AVE N", "E", "W"),
       "331623988": ("FLORENTIA ST", "NICKERSON ST", "E", "E"), "-369623525": ("FLORENTIA ST", "NICKERSON ST", "E", "W")}  # counts taken on the next block, or older ones that matter here
TURN = .4  # before counts are applied, how likely a route is for each turn it makes, next to one that goes straight
SHORT = {"Avenue": "AVE", "Street": "ST", "North": "N", "Way": "WAY", "Place": "PL"}
QUIET = ("North 38th Street", "North 43rd Street", "Woodland Park Avenue North", "Interlake Avenue North")  # residential cross streets, counted at under 2,000 cars a day each way
OUTSIDE = {("8TH AVE", "WESTLAKE AVE"), ("DENNY WAY", "QUEEN ANNE AVE N")}
COUNTS = HERE.parents[1] / "datasets" / "seattle-signals-bus-lanes-counts-route-62" / "traffic_counts.csv"


def flat(a, b):
    return b * 74900, a * 110574


def osm():
    shapes = json.loads((WALK / "shapes.json").read_text())
    nodes, ways, rules = {}, {}, {}
    for f in glob.glob(str(WALK / "osm" / "*.json")):
        for e in json.load(open(f, encoding="utf-8"))["elements"]:
            if e["type"] == "relation":
                if e.get("tags", {}).get("type") == "restriction":
                    rules[e["id"]] = e
            else:
                (nodes if e["type"] == "node" else ways)[e["id"]] = e
    pts = []
    for line in shapes.values():
        line = [flat(*p) for p in line]
        for a, b in zip(line, line[1:]):
            n = max(1, int(math.dist(a, b) / 15))
            pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    tree = cKDTree([p for p in pts if SOUTH * 110574 < p[1] < NORTH * 110574 and p[0] < -122.3365 * 74900])
    far = {i: tree.query(flat(n["lat"], n["lon"]))[0] for i, n in nodes.items()}
    road = {i: w for i, w in ways.items() if w.get("tags", {}).get("highway") in KEEP}
    near = {i: min((far.get(n, 1e9) for n in w["nodes"]), default=1e9) for i, w in road.items()}
    cross = {w["tags"].get("name") for i, w in road.items() if near[i] < 25} - {None}  # the route's streets and those that meet it, not parallel ones
    use = {i: w for i, w in road.items() if near[i] < 25 or (near[i] < 170 and w["tags"].get("name") in cross and w["tags"]["highway"] in ARTERIAL)}
    out, used = [], set()
    for i, w in use.items():
        run, k = [], 0
        for n in w["nodes"] + [None]:
            if n in nodes and far[n] < REACH:
                run.append(n)
                continue
            if len(run) > 1:
                out.append((i * 100 + k if k else i, run, w["tags"]))
                used |= set(run)
                k += 1
            run = []
    for k, (i, r, t) in enumerate(out):  # netconvert reads a shared center turn lane as "left only" on the through lane: leave it out
        if "lanes:both_ways" in t:
            t = {a: b for a, b in t.items() if "both_ways" not in a}
            t["lanes"] = str(int(t.get("lanes:forward", 1)) + int(t.get("lanes:backward", 1)))
            out[k] = (i, r, t)
    for k, (i, r, t) in enumerate(out):
        if i == 323749014:  # the last yard of N 34th St before Fremont Ave has the same lanes as the block behind it
            out[k] = (i, r, {**t, "lanes": "3", "turn:lanes": "left|left|through;right"})
        if i == 10425972:  # N 35th St: the City's records show a left-hand bus lane for the last 160 feet before Fremont Ave
            gone, j = 0, 0
            while gone + (d := math.dist(*[flat(nodes[n]["lat"], nodes[n]["lon"]) for n in r[j:j + 2]])) < 49:
                gone, j = gone + d, j + 1
            a, b, w = nodes[r[j]], nodes[r[j + 1]], (49 - gone) / d
            nodes["9999000001"] = {"lat": a["lat"] + (b["lat"] - a["lat"]) * w, "lon": a["lon"] + (b["lon"] - a["lon"]) * w}
            used.add("9999000001")
            out[k] = (i, ["9999000001"] + r[j + 1:], t)
            out.append((9999000002, r[:j + 1] + ["9999000001"], {**{a: b for a, b in t.items() if "lanes" not in a}, "lanes": "3", "lanes:forward": "1", "lanes:backward": "2", "turn:lanes:backward": "left|left;through;right"}))
    tag = lambda t: "".join(f"<tag k={q(k)} v={q(v)}/>" for k, v in t.items())
    with open(RAW / "corridor.osm", "w", encoding="utf-8") as f:
        f.write('<osm version="0.6">\n')
        for n in used:
            f.write(f'<node id="{n}" lat="{nodes[n]["lat"]}" lon="{nodes[n]["lon"]}">{tag({k: v for k, v in nodes[n].get("tags", {}).items() if k == "highway" and v == "traffic_signals"})}</node>\n')
        for i, r, t in out:
            f.write(f'<way id="{i}">{"".join(f"<nd ref={chr(34)}{n}{chr(34)}/>" for n in r)}{tag(t)}</way>\n')
        for i, e in rules.items():
            if all(m["ref"] in used or m["ref"] in use for m in e["members"]):
                m = "".join(f'<member type="{m["type"]}" ref="{m["ref"]}" role="{m["role"]}"/>' for m in e["members"])
                f.write(f'<relation id="{i}">{m}{tag(e["tags"])}</relation>\n')
        f.write("</osm>")
    (RAW / "join.nod.xml").write_text(f'<nodes><join nodes="{BRIDGE}"/></nodes>')
    subprocess.run([str(BIN / "netconvert"), "--node-files", str(RAW / "join.nod.xml"), "--osm-files", str(RAW / "corridor.osm"), "-o", str(RAW / "corridor.net.xml"), "--geometry.remove", "--junctions.join", "--junctions.join-dist", "18",
                    "--tls.join", "--tls.join-dist", "25", "--tls.guess-signals", "--tls.guess-signals.dist", "30", "--tls.discard-simple", "--tls.set", "53107475", "--no-turnarounds", "--osm.turn-lanes",
                    "--output.street-names", "--keep-edges.components", "1", "--type-files", str(HOME / "data" / "typemap" / "osmNetconvert.typ.xml"), "--no-warnings"], check=True)
    net = sumolib.net.readNet(str(RAW / "corridor.net.xml"))
    x, y = net.convertLonLat2XY(-122.34972, 47.64606)
    node = min(net.getNodes(), key=lambda n: math.dist(n.getCoord(), (x, y)))
    into = {e.getName(): e.getID() for e in node.getIncoming() if e.getLaneNumber() > 1}
    away = {e.getName(): e.getID() for e in node.getOutgoing()}
    BR, DX, WL, NK = "4th Avenue North", "Dexter Avenue North", "Westlake Avenue North", "Nickerson Street"
    lanes = [(BR, 0, NK, 0), (BR, 0, DX, 0), (BR, 1, WL, 0), (BR, 2, WL, 1), (DX, 0, WL, 0), (DX, 0, BR, 0), (DX, 1, BR, 1), (DX, 1, NK, 2),
             (WL, 0, BR, 0), (WL, 0, NK, 0), (WL, 1, NK, 1), (NK, 0, DX, 0), (NK, 0, WL, 0), (NK, 1, BR, 0), (NK, 2, BR, 1)]  # the mapped turn arrows
    old = [(a.getID(), c.getFromLane().getIndex(), b.getID(), c.getToLane().getIndex()) for n, i in into.items() for a in [net.getEdge(i)] for b, cs in a.getOutgoing().items() for c in cs]
    new = [(into[a], i, away[b], j) for a, i, b, j in lanes]
    # the double right turn from Fremont Pl to the bridge, which the conversion drops
    a, b, wrong = "194334448", "-323749010", "194334447"
    old += [(a, 0, wrong, 0), (a, 1, wrong, 1)]
    new += [(a, 0, b, 0), (a, 1, b, 1), ("-9999000002", 1, b, 0)]  # and buses turn left into the bus lane
    # lanes that open up mid-street with nothing feeding them: let the lane beside them in
    for e in net.getEdges():
        fed = {c.getToLane().getIndex() for cs in e.getIncoming().values() for c in cs}
        same = [(a, cs) for a, cs in e.getIncoming().items() if a.getName() == e.getName() and any(c.getDirection() == "s" for c in cs)]
        for a, cs in same:
            top = max(c.getToLane().getIndex() for c in cs)
            low = min(c.getToLane().getIndex() for c in cs)
            if e.getToNode() is node and low > 0:  # off the bridge: both lanes carry on and the pocket opens on the left
                new += [(a.getID(), i, e.getID(), i) for i in range(a.getLaneNumber())]
                old.append((a.getID(), 0, e.getID(), 1))
            if top + 1 < e.getLaneNumber() and top + 1 not in fed and e.getFromNode() is not node:
                new.append((a.getID(), max(c.getFromLane().getIndex() for c in cs), e.getID(), top + 1))
    with open(RAW / "bridge.con.xml", "w") as f:
        f.write("<connections>" + "".join(f'<delete from="{a}" fromLane="{i}" to="{b}" toLane="{j}"/>' for a, i, b, j in old if (a, i, b, j) not in new)
                + "".join(f'<connection from="{a}" fromLane="{i}" to="{b}" toLane="{j}"/>' for a, i, b, j in new if (a, i, b, j) not in old) + "</connections>")
    # Dexter Ave does not yield to 6th Ave N
    (RAW / "right.nod.xml").write_text('<nodes><node id="60004928" type="priority"/></nodes>')
    # full-time bus lanes in the City's transit lane records: Fremont Pl and Fremont Ave down to N 34th St, and N 35th St
    lanes = {e: 0 for e in ("-323749010", "194334448", "-194334445", "-331584816")} | {"-9999000002": 1}
    (RAW / "right.edg.xml").write_text("<edges>" + "".join(f'<edge id="{e}"><lane index="{i}" allow="bus bicycle"/></edge>' for e, i in lanes.items()) + "".join(f'<edge id="{e.getID()}" priority="{12 if e.getName() == DX else 5}"/>' for e in list(net.getNode("60004928").getIncoming()) + list(net.getNode("60004928").getOutgoing())) + "</edges>")
    subprocess.run([str(BIN / "netconvert"), "-s", str(RAW / "corridor.net.xml"), "-x", str(RAW / "bridge.con.xml"), "-n", str(RAW / "right.nod.xml"), "-e", str(RAW / "right.edg.xml"),
                    "-o", str(RAW / "corridor.net.xml"), "--no-warnings"], check=True)


def studies():
    """The City's counts from Denny Way north, leaving out a few just past the edges of the area the runs were built with."""
    out = []
    for r in csv.DictReader(open(COUNTS, encoding="utf-8")):
        r["START_DATE"] = datetime.datetime.fromisoformat(r["START_DATE"] + "T00:00:00+00:00").timestamp() * 1000
        for k in ("STUDY_AMPK", "STUDY_PMPK", "STUDY_AWDT"):
            r[k] = float(r[k]) if r[k] else None
        if r["lon"] and float(r["lat"]) > 47.61685 and r["O_STREET"] != "QUEEN ANNE AVE N" and (r["O_STREET"], r["X_STREET"]) not in OUTSIDE:
            out.append({"geometry": {"coordinates": [float(r["lon"]), float(r["lat"])]}, "properties": {k: v if v != "" else None for k, v in r.items()}})
    return out


def name_key(s):
    return re.sub(r"[^A-Z0-9]", "", " ".join(SHORT.get(w, w) for w in s.split()).upper())


def counts(net):
    """The latest count for each spot and direction, on the edge of that street that points the counted way."""
    spots, whole = defaultdict(list), {}
    for f in studies():
        p, g = f["properties"], f.get("geometry")
        if p["STUDY_PMPK"] and p["STUDY_DIRFLOW"] == "TOTAL":
            whole[p["O_STREET"], p["X_STREET"], p["DIR_FROM_CROSS_STREET"], p["START_DATE"]] = (p["STUDY_AMPK"], p["STUDY_PMPK"], p["STUDY_AWDT"])
        if g and g["coordinates"] and p["STUDY_PMPK"] and p["STUDY_DIRFLOW"] != "TOTAL":
            c = g["coordinates"]
            while isinstance(c[0], list):
                c = c[len(c) // 2]
            spots[p["O_STREET"], p["X_STREET"], p["DIR_FROM_CROSS_STREET"], p["STUDY_DIRFLOW"]].append((p["START_DATE"], p["STUDY_AMPK"], p["STUDY_PMPK"], p["STUDY_AWDT"], tuple(c)))
    other = {"N": "S", "S": "N", "E": "W", "W": "E", "NE": "SW", "SW": "NE", "NW": "SE", "SE": "NW"}
    for (o, x, side, d), v in list(spots.items()):  # one direction and a both-ways total from the same day: the other direction is the difference
        for t in v if d in other else []:
            all_ = whole.get((o, x, side, t[0]))
            if all_ and not any(u[0] == t[0] for u in spots.get((o, x, side, other[d]), [])):
                left = [a - b for a, b in zip(all_, t[1:4])]
                if min(left) > 0:
                    spots[o, x, side, other[d]].append((t[0], *left, t[4]))
    pairs = []  # same street and direction counted within 400 m, before 2020 and since 2022
    old, new = [], []
    for k, v in spots.items():
        for s in v:
            y = datetime.date.fromtimestamp(s[0] / 1000).year
            (old if y < 2020 else new if y >= 2022 else []).append((k, s))
    for k, s in old:
        near = [t for j, t in new if j[0] == k[0] and j[3] == k[3] and math.dist(flat(*s[4][::-1]), flat(*t[4][::-1])) < 400]
        if near:
            pairs.append(statistics.median(t[3] for t in near) / s[3])
    age = statistics.median(pairs)
    print("new to old counts:", round(age, 3), "from", len(pairs), "pairs")
    want = {"N": 90, "NE": 45, "E": 0, "SE": -45, "S": -90, "SW": -135, "W": 180, "NW": 135}
    rows, taken = [], {}
    for k, v in spots.items():
        s = max(v)
        year = datetime.date.fromtimestamp(s[0] / 1000).year
        if year < 2022 and any(j[0] == k[0] and j[3] == k[3] and math.dist(flat(*s[4][::-1]), flat(*t[4][::-1])) < 600 for j, t in new):
            continue  # a newer count is close by on the same street
        x, y = net.convertLonLat2XY(*s[4])
        best = None
        for e, d in net.getNeighboringEdges(x, y, 45):
            if name_key(e.getName()) != name_key(k[0]) and not (k[0] == "FREMONT BR" and "Fremont" in e.getName()):
                continue
            a, b = e.getShape()[0], e.getShape()[-1]
            turn = abs((math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - want[k[3]] + 180) % 360 - 180)
            if turn < 60 and (best is None or d < best[0]):
                best = (d, e.getID())
        if best:
            f = 1 if year >= 2022 else age
            r = [best[1], *k, year, round(f, 3), round(s[1] * f), round(s[2] * f), round(s[3] * f)]
            if best[1] not in taken or taken[best[1]][5] < year:
                taken[best[1]] = r
    for e, k in PIN.items():
        t = (min if e == "331623988" else max)(spots[k])  # Florentia St eastbound: the 2020 count (300 an hour) looks like the westbound one mislabeled; 2017 counted 12 east, 355 west
        year = datetime.date.fromtimestamp(t[0] / 1000).year
        f = 1 if year >= 2022 else age
        taken[e] = [e, *k, year, round(f, 3), *(round(v * f) for v in t[1:4])]
    rows = sorted(taken.values(), key=lambda r: (r[1], r[2], r[4]))
    with open(HERE / "counts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["edge", "street", "cross_street", "side_of_cross_street", "direction", "year", "scaled_by", "am_peak_hour", "pm_peak_hour", "weekday"])
        w.writerows(rows)
    return rows


def main():
    RAW.mkdir(exist_ok=True)
    osm()
    net = sumolib.net.readNet(str(RAW / "corridor.net.xml"))
    rows = counts(net)
    small = [e for e in net.getEdges() if e.getType().split(".")[-1] in ("residential", "unclassified", "living_street")]
    got = {r[0]: r for r in rows}
    quiet = [statistics.median(got[e.getID()][c] for e in small if e.getID() in got) for c in (7, 8, 9)]
    main_names = {r[1] for r in rows if r[9] > 3000}
    extra = [[e.getID(), e.getName(), "", "", "", "", "", *quiet] for e in small if e.getID() not in got and e.getLength() > 25 and name_key(e.getName()) not in {name_key(n) for n in main_names}]
    seen = defaultdict(list)  # a quiet street counted elsewhere in the area: hold its uncounted blocks to that street's middle count
    for f in studies():
        p = f["properties"]
        if p["STUDY_PMPK"] and p["STUDY_DIRFLOW"] != "TOTAL" and p["START_DATE"] > 1.64e12:
            seen[name_key(p["O_STREET"])].append((p["STUDY_AMPK"], p["STUDY_PMPK"], p["STUDY_AWDT"]))
    known = {name_key(n): [round(statistics.median(c[k] for c in v)) for k in range(3)] for n in QUIET for v in [seen[name_key(n)]]}
    done = {r[0] for r in extra}
    more = [[e.getID(), e.getName(), "", "", "", "", "", *known[name_key(e.getName())]] for e in net.getEdges() if e.getID() not in got and e.getID() not in done and e.getLength() > 25 and name_key(e.getName()) in known]
    extra = [[*r[:7], *known.get(name_key(r[1]), r[7:])] for r in extra] + more
    print("held to counts elsewhere on the street:", sorted({r[1] for r in extra if name_key(r[1]) in known}))
    print("side streets: middle count am, pm, weekday", quiet, "assumed on", len(extra), "without one")
    env = {**os.environ, "SUMO_HOME": str(HOME)}
    tools = HOME / "tools"
    subprocess.run([sys.executable, str(tools / "randomTrips.py"), "-n", str(RAW / "corridor.net.xml"), "-r", str(RAW / "candidates.rou.xml"), "-o", str(RAW / "candidates.trips.xml"), "-e", "3600", "-p", ".09", "--fringe-factor", "60",
                    "--min-distance", "200", "--seed", "62", "--validate", "--edge-permission", "passenger"], check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    starts_ok = {e.getID() for e in net.getEdges() if not [x for x in e.getIncoming() if x.getFromNode() is not e.getToNode()] or e.getLength() > 150}
    tree = ET.parse(RAW / "candidates.rou.xml")  # no trips that begin on a short piece mid-street: they cannot queue where real cars do
    for v in [v for v in tree.getroot().iter("vehicle") if v.find("route").get("edges").split()[0] not in starts_ok]:
        tree.getroot().remove(v)
    tree.write(RAW / "candidates.rou.xml")
    routes = sorted({v.find("route").get("edges") for v in tree.getroot().iter("vehicle")})
    straight = {(a.getID(), b.getID()): any(c.getDirection() == "s" for c in cs) for a in net.getEdges() for b, cs in a.getOutgoing().items()}
    first = np.array([TURN ** sum(not straight[x] for x in zip(r.split(), r.split()[1:])) for r in routes])
    fit = []
    for part, col, share in (("AM", 7, 1), ("PM", 8, 1), ("MID", 9, .06)):  # midday hour: 6% of the weekday, our assumption
        want = {r[0]: max(1, r[col] * share) for r in rows + extra}
        row = {e: i for i, e in enumerate(want)}
        ij = [(row[e], j) for j, r in enumerate(routes) for e in set(r.split()) if e in row]
        A = csr_matrix((np.ones(len(ij)), tuple(zip(*ij))), shape=(len(row), len(routes)))
        c, n = np.array(list(want.values())), np.maximum(1, A.sum(axis=0).A1)
        x = first * c.sum() / (A @ first).sum()
        for _ in range(3000):
            x = x * np.exp(A.T @ np.log(c / np.maximum(A @ x, 1e-6)) / n)
        x[A.sum(axis=0).A1 == 0] = 0
        rng = np.random.default_rng(62)
        pick = np.searchsorted(np.cumsum(x), np.arange(rng.random(), x.sum()))  # whole cars, evenly spaced through the list
        with open(RAW / f"cars_{part}.rou.xml", "w") as f:
            f.write("<routes>" + "".join(f'<vehicle id="{i}" depart="0"><route edges="{routes[j]}"/></vehicle>' for i, j in enumerate(pick) if j < len(routes)) + "</routes>")
        got_now = A @ np.bincount(pick[pick < len(routes)], minlength=len(routes))
        fit += [[part, r[0], round(want[r[0]], 1), int(got_now[row[r[0]]])] for r in rows]
    with open(HERE / "fit.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["part", "edge", "counted", "simulated"])
        w.writerows(fit)
    for part in ("AM", "PM", "MID"):
        x = [(m, s) for p, _, m, s in fit if p == part]
        geh = [math.sqrt(2 * (m - s) ** 2 / (m + s)) if m + s else 0 for m, s in x]
        print(part, len(x), "counts; total", round(sum(m for m, _ in x)), "simulated", round(sum(s for _, s in x)), "; GEH under 5:", f"{sum(g < 5 for g in geh) / len(geh):.0%}")


if __name__ == "__main__":
    main()
