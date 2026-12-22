"""Run buses and cars through every signal on Route 62, Denny Way to N 45th St, and test changes to signals and stops.

    python library/analysis/route-62-simulation/simulate.py buses            # bus paths, stops and riders
    python library/analysis/route-62-simulation/simulate.py test 1 12       # 12 runs of every option; add option names to run only those

After network.py. SUMO moves each car and bus second by second. The signal logic here is ours, written to follow how a coordinated
signal works: a fixed cycle; green shares set by the counted traffic; enough green to walk across when someone has pressed the button;
side streets that give up unused green at signals the City lists as SEMI or FULL. The City's real timings are not public, so cycle
lengths come from its 2021 policy ranges and where each signal starts its cycle is drawn at random in each run (the same draw for
every option). Each finished run is kept in raw/results/;
delete that folder after changing the network or the signal logic.
"""
import csv
import json
import math
import os
import random
import sys
import warnings
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

warnings.filterwarnings("ignore")
os.environ["OPENBLAS_NUM_THREADS"] = "1"  # one math thread per process: many run side by side
import pandas as pd  # noqa: E402
import sumolib  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

HERE = Path(__file__).parent
RAW = HERE / "raw"
sys.path.insert(0, str(HERE.parent / "bus-delay-candidates"))
HOURS = {"AM": (450, 510, "AM"), "MID": (720, 780, "MID"), "PM": (990, 1050, "PM")}  # 7:30-8:30, noon-1, 4:30-5:30
WARM, END = 900, 900 + 3600
FULL = .85  # how full engineers let the busiest lane get before they lengthen the cycle
FLOW, START = 1700, 2  # cars an hour a lane at a steady green; seconds lost as each queue starts
WALK, ON_OFF, DOORS = 1.07, 3.0, 6.0  # m/s (3.5 ft/s); seconds a rider; seconds to open and close
# City signal records: PRE runs fixed; SEMI and FULL see waiting cars. Last number: longest cycle, from the 2021 policy (90 downtown, 120 or 150 on arterials).
SIGNALS = {"53107464": ("Denny Way", "SEMI", 120), "53107468": ("Thomas St", "FULL", 90), "6353535218": ("Thomas St", "FULL", 90), "53107469": ("Harrison St", "SEMI", 90),
           "3668981707": ("Republican St", "FULL", 90), "cluster_3668981710_3668981711": ("Mercer St", "SEMI", 150), "53107474": ("Roy St", "SEMI", 120), "53107475": ("Aloha St", "SEMI", 120),
           "53128122": ("Fremont Bridge south end", "SEMI", 150), "34TH": ("N 34th St", "SEMI", 120), "35TH": ("Fremont Pl", "PRE", 120), "53233991": ("Stone Way at N 35th St", "SEMI", 120),
           "53168587": ("Stone Way at Bridge Way", "SEMI", 120), "53120707": ("Stone Way at N 40th St", "PRE", 120), "53185821": ("Stone Way at N 45th St", "FULL", 120)}


# The Fremont Bridge's south end, by approach: Nickerson St with Westlake Ave; Nickerson's double left; Dexter Ave, whose left
# turns share a lane with through traffic; traffic off the bridge. The order is our reading of the lanes and turn arrows, not the City's plan
BIG = {"Denny Way", "Mercer St", "Fremont Bridge south end", "Fremont Pl", "Stone Way at N 35th St", "Stone Way at N 40th St", "Stone Way at N 45th St"}  # two busy streets meet: share the green evenly
BR, DX, WL, NK = "4th Avenue North", "Dexter Avenue North", "Westlake Avenue North", "Nickerson Street"
BRIDGE = [{(WL, NK): "G", (WL, BR): "G", (NK, WL): "G", (NK, DX): "G"}, {(NK, BR): "G", (NK, WL): "G", (NK, DX): "G", (WL, BR): "g", (BR, NK): "G"},
          {(DX, BR): "G", (DX, NK): "G", (DX, WL): "G", (BR, NK): "G"}, {(BR, DX): "G", (BR, WL): "G", (BR, NK): "G", (WL, BR): "G"}]


def label(tls):
    k = "53128122" if "1808034678" in tls else "34TH" if "53218388" in tls else "35TH" if "53232134" in tls else tls
    return SIGNALS.get(k, (tls, "SEMI", 120))


def buses():
    """Paths, stops, times, boardings and loads of each bus route through the network."""
    f = RAW / "buses.json"
    if f.exists():
        return json.loads(f.read_text())
    import io
    import zipfile

    import lost_time as lt
    net = sumolib.net.readNet(str(RAW / "corridor.net.xml"))
    trips, at, st = lt.timetable()
    pick = {}
    for t, (r, d) in trips.items():
        if r in ("62", "40", "31", "32"):
            pick.setdefault((r, d), Counter())[tuple(s[1] for s in sorted(st[t]))] += 1
    z = zipfile.ZipFile(lt.GTFS)
    rows = list(csv.DictReader(io.TextIOWrapper(z.open("trips.txt"), "utf-8-sig")))
    shape = {r["trip_id"]: r["shape_id"] for r in rows if r["trip_id"] in trips}
    line = defaultdict(list)
    need = {}
    for (r, d), c in pick.items():
        seq = c.most_common(1)[0][0]
        t = next(t for t in trips if trips[t] == (r, d) and tuple(s[1] for s in sorted(st[t])) == seq)
        need[shape[t]] = (r, d, seq)
    for r in csv.DictReader(io.TextIOWrapper(z.open("shapes.txt"), "utf-8-sig")):
        if r["shape_id"] in need:
            line[r["shape_id"]].append((int(r["shape_pt_sequence"]), float(r["shape_pt_lat"]), float(r["shape_pt_lon"])))
    out = []
    for sh, (r, d, seq) in need.items():
        pts = [net.convertLonLat2XY(b, a) for _, a, b in sorted(line[sh]) if 47.6183 < a < 47.66155 and -122.3512 < b < -122.3385]
        dense = []
        for p, q in zip(pts, pts[1:]):
            n = max(1, int(math.dist(p, q) / 10))
            dense += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
        if r == "40":  # Westlake Ave is outside; start or end at the bridge
            dense = [p for p in dense if net.convertXY2LonLat(*p)[1] > 47.6452]
        path = follow(net, dense)
        ids, stops = [e.getID() for e in path], []
        for s in seq:
            x, y = net.convertLonLat2XY(at[s][2], at[s][1])
            best = min(((sumolib.geomhelper.distancePointToPolygon((x, y), e.getShape()), i) for i, e in enumerate(path)), default=(99, 0))
            if best[0] < 20:
                e = path[best[1]]
                stops.append([s, at[s][0], e.getID(), min(e.getLength() - 1, sumolib.geomhelper.polygonOffsetWithMinimumDistanceToPoint((x, y), e.getShape()) + 3), best[1]])
        stops.sort(key=lambda q: (q[4], q[3]))
        use = {}
        p = lt.STOPS / f"kcm_{r}_261.csv"
        for q in csv.DictReader(open(p, encoding="utf-8-sig")):
            if q["stopId"] in {s[0] for s in stops}:
                use.setdefault(q["stopId"], {})[q["timeOfDay"]] = (float(q["tripBoardings"]) + float(q["tripAlightings"]), float(q["departingLoad"]))
        times = defaultdict(list)
        for t in trips:
            if trips[t] == (r, d) and stops:
                hit = [s for s in sorted(st[t]) if s[1] == stops[0][0]]
                if hit:
                    for part, (a, b, _) in HOURS.items():
                        if a - 15 <= hit[0][2] < b:
                            times[part].append(round((hit[0][2] - a) * 60 + WARM))
        out.append({"route": r, "direction": d, "edges": ids, "stops": stops, "use": use, "times": times})
        print(r, d, len(ids), "edges", round(sum(e.getLength() for e in path)), "m", [s[1] for s in stops], {k: len(v) for k, v in times.items()})
        for a, b in zip(path, path[1:]):
            if b not in a.getOutgoing():
                print("   gap", a.getID(), a.getName(), b.getID(), b.getName())
    f.write_text(json.dumps(out))
    return out


def follow(net, pts):
    """The legal path through the network that stays closest to a route line."""
    import heapq

    from scipy.spatial import cKDTree
    tree = cKDTree(pts)

    def cost(e):
        g, n = e.getShape(), max(1, int(e.getLength() / 10))
        m = [sumolib.geomhelper.positionAtShapeOffset(g, e.getLength() * (i + .5) / n * .98) for i in range(n)]
        d, k = tree.query(m)
        back = n > 1 and k[-1] < k[0]
        return e.getLength() * (.1 + (max(d.mean() - 6, 0) / 3) ** 2 + 30 * back) + 1, d.max(), k[0], k[-1]
    c = {e: cost(e) for e in net.getEdges() if e.allows("bus")}
    ok = [e for e, x in c.items() if x[1] < 20 and x[2] <= x[3]]
    lo, hi = min(c[e][2] for e in ok), max(c[e][3] for e in ok)
    first = [e for e in ok if c[e][2] <= lo + 8]
    last = {e for e in ok if c[e][3] >= hi - 8}
    heap, best, back = [(c[e][0], i, e, None) for i, e in enumerate(first)], {}, {}
    heapq.heapify(heap)
    n = len(first)
    while heap:
        k, _, e, was = heapq.heappop(heap)
        if e in best:
            continue
        best[e], back[e] = k, was
        if e in last:
            out = []
            while e:
                out.append(e)
                e = back[e]
            return out[::-1]
        for nx in e.getOutgoing():
            if nx in c and nx not in best:
                n += 1
                heapq.heappush(heap, (k + c[nx][0], n, nx, e))
    raise ValueError("no path")


class Signal:
    """One signal: phases in order, on a clock, with optional bus priority."""

    def __init__(self, sim, tls, net, flow, turn, bus, rng, opt):
        self.sim, self.id, self.opt = sim, tls, opt
        self.name, self.kind, self.cycle = label(tls)
        self.kind = opt.get("sensors", {}).get(self.name, self.kind)
        self.cycle = opt.get("cycle", {}).get(self.name, round(self.cycle * opt.get("all_cycles", 1)))
        phases = [(p.duration, p.state) for p in list(net.getTLS(tls).getPrograms().values())[0].getPhases()]
        links = defaultdict(list)
        for a, b, i in net.getTLS(tls).getConnections():
            links[i].append((a, b))
        if self.name == "Fremont Bridge south end":
            name = {i: [(a.getEdge().getName(), b.getEdge().getName()) for a, b in x][0] for i, x in links.items()}
            greens = ["".join(p.get(name[i], "r") for i in range(len(links))) for p in BRIDGE]
            phases = []
            for i, s in enumerate(greens):
                nxt = greens[(i + 1) % len(greens)]
                fade = "".join("y" if a in "Gg" and b == "r" else a for a, b in zip(s, nxt))
                phases += [(30, s), (3, fade), (1.5, fade.replace("y", "r"))]
        clear = lambda i, s: "y" in s or set(s) <= {"r"} or (self.name == "Fremont Bridge south end" and i % 3)
        self.phases = []  # [state, clear, lanes, min, walk]
        for i, (d, s) in enumerate(phases):
            if clear(i, s):
                self.phases[-1][1].append((3 if "y" in s else 1.5, s))
                continue
            lanes = {a.getID() for k, c in enumerate(s) if c in "Gg" for a, b in links.get(k, [])}
            strong = {a.getEdge() for k, c in enumerate(s) if c == "G" for a, b in links.get(k, []) if a.getEdge().getSpeed() > 0}
            wait = {a.getEdge() for k, c in enumerate(s) if c == "r" for a, b in links.get(k, [])} - strong
            wide = max([sum(n.getLaneNumber() for n in e.getToNode().getIncoming() + e.getFromNode().getOutgoing() if n.getName() == e.getName() and (n is e or n.getToNode() is e.getFromNode())) for e in wait], default=2)
            thru = any(c == "G" and b.getEdge().getName() == a.getEdge().getName() for k, c in enumerate(s) for a, b in links.get(k, []))
            self.phases.append([s, [], lanes, 6, (7 + wide * 3.2 / WALK) if thru and d > 10 else 0])
        lost = sum(sum(c[0] for c in p[1]) for p in self.phases)
        need = [max(p[3], p[4]) for p in self.phases]
        # How well each phase serves each lane: the share of its cars that can go, 1 on a protected green and .4 when they must yield
        worth = {}
        for k, x in links.items():
            for l, to in x:
                if flow.get(l.getID(), 0) > 0:
                    w = worth.setdefault(l.getID(), [0] * len(self.phases))
                    for i, p in enumerate(self.phases):
                        w[i] += {"G": 1, "g": .4}.get(p[0][k], 0) * turn.get((l.getID(), to.getEdge().getID()), 0) / flow[l.getID()]
        self.main = max(range(len(self.phases)), key=lambda i: (sum(self.phases[i][0][k] in "Gg" for k in bus), sum(flow[l] * w[i] for l, w in worth.items())))
        n = len(self.phases)
        low, high = opt.get("cycles", {}).get(self.name) or (max(60, math.ceil(lost + sum(need))), self.cycle)
        full = opt.get("full", FULL)

        def share(cycle, least=None):
            """Seconds of green per phase. First the split that keeps the busiest lane least full; then, where the cross street is minor, spare time goes to the main street."""
            A = [[-v for v in w] + [flow[l] / FLOW * cycle] for l, w in worth.items()]
            r = linprog([-1e-4 * (i == self.main) for i in range(n)] + [-1], A_ub=A or None, b_ub=[-START * max(w) for w in worth.values()] or None, A_eq=[[1] * n + [0]], b_eq=[cycle - lost], bounds=[(m, None) for m in need] + [(0, 20)])
            if r.status == 0 and self.name not in BIG:
                z = min(r.x[n], 1 / full)
                r = linprog([-(i == self.main) for i in range(n)] + [0], A_ub=A or None, b_ub=[-START * max(w) for w in worth.values()] or None, A_eq=[[1] * n + [0]], b_eq=[cycle - lost], bounds=[(m, None) for m in need] + [(z - 1e-6, 20)])
            return r
        for cycle in range(low, max(low, high) + 1, 5):  # the shortest cycle that keeps the busiest lane under FULL, or the longest allowed
            r = share(cycle)
            if r.status == 0 and 1 / max(r.x[n], .01) <= full + .001:
                break
        if r.status:  # not even room to start every queue: share the time by flow
            y = [max([flow.get(l, 0) for l in p[2]], default=0) + 50 for p in self.phases]
            r.x = [m + (cycle - lost - sum(need)) * v / sum(y) for m, v in zip(need, y)] + [.8]
        self.cycle, self.room, g = cycle, r.x[n], list(r.x[:n])
        self.plan = g
        shift = rng.random() * self.cycle
        self.calls = rng
        self.i, self.step, self.t, self.sched = 0, -1, 0, -shift  # start partway through the first cycle
        self.cut = 0
        sim.trafficlight.setProgram(tls, "0")
        self.show()

    def show(self):
        p = self.phases[self.i]
        self.sim.trafficlight.setRedYellowGreenState(self.id, p[0] if self.step < 0 else p[1][self.step][1])
        self.sim.trafficlight.setPhaseDuration(self.id, 1e5)

    def waiting(self, lanes):
        for l in lanes:
            n = self.sim.lane.getLength(l)
            for v in self.sim.lane.getLastStepVehicleIDs(l):
                if n - self.sim.vehicle.getLanePosition(v) < 35:
                    return True
        return False

    def tick(self, now, ask):
        """ask: the first bus due here: (seconds away, link, seconds away at the soonest) or None"""
        p = self.phases[self.i]
        self.t += 1
        if self.step >= 0:
            if self.t >= p[1][self.step][0]:
                self.step, self.t = self.step + 1, 0
                if self.step >= len(p[1]):
                    self.sched += self.plan[self.i] + sum(c[0] for c in p[1])
                    self.i, self.step = (self.i + 1) % len(self.phases), -1
                    self.cut = 0 if self.i == 0 else self.cut  # seconds taken from other streets this cycle
                    self.walk = self.kind == "PRE" or self.i == self.main or self.calls.random() < self.opt.get("press", .6)
                    self.began = now
                self.show()
            return
        walk = p[4] if getattr(self, "walk", True) else 0
        least = max(p[3], walk)
        due = self.plan[self.i] - (now - self.t - self.sched)  # planned green less how late it began
        end = max(least, due)
        if self.kind != "PRE" and self.i != self.main and self.t >= least and not self.waiting(p[2]):
            end = self.t
        mode = self.opt.get("priority", {}).get(self.name)
        if mode and ask:  # the smallest change that gets the bus a green, within the limits: hold its green longer, or start it sooner
            eta, link, _ = ask
            left = max(0, end - self.t)
            if p[0][link] in "Gg":
                if left < eta <= left + mode["hold"] - max(0, self.t - due):
                    end = max(end, self.t + 1)
            else:
                wait, k = left + sum(c[0] for c in p[1]), (self.i + 1) % len(self.phases)
                while self.phases[k][0][link] not in "Gg":
                    wait += max(self.phases[k][3], self.plan[k]) + sum(c[0] for c in self.phases[k][1])
                    k = (k + 1) % len(self.phases)
                if self.t >= least and wait > eta and left <= mode["cut"] - self.cut:
                    self.cut += left
                    end = self.t
        if self.t >= end:
            self.step, self.t = 0, 0
            self.show()


def cars(part, seed):
    """The hour's trips, each leaving at a random time, with a warm-up before and a tail after."""
    f = RAW / f"cars_{part}_{seed}.rou.xml"
    if f.exists():
        return f
    rng = random.Random(seed)
    routes = [v.find("route").get("edges") for v in ET.parse(RAW / f"cars_{part}.rou.xml").getroot().iter("vehicle")]
    trips = [(rng.uniform(0, 3600), r) for r in routes]
    trips = [(t + WARM, r) for t, r in trips] + [(t - 2700, r) for t, r in trips if t > 2700] + [(t + END, r) for t, r in trips if t < 600]
    with open(f, "w") as h:
        h.write('<routes><vType id="car" tau="1.3" sigma="0.5" speedDev="0.1" speedFactor="1.0"/>')
        for i, (t, r) in enumerate(sorted(trips)):
            h.write(f'<vehicle id="c{i}" type="car" depart="{t:.1f}" departLane="best" departSpeed="max"><route edges="{r}"/></vehicle>')
        h.write("</routes>")
    return f


def flows(net, part):
    """Cars an hour in each lane into a junction, and by the street they take out of it."""
    flow = defaultdict(float)
    turn = defaultdict(float)
    edge = Counter()
    for v in ET.parse(RAW / f"cars_{part}.rou.xml").getroot().iter("vehicle"):
        e = v.find("route").get("edges").split()
        edge.update(zip(e, e[1:]))
    for (a, b), n in edge.items():
        A = net.getEdge(a)
        ls = {c.getFromLane().getID() for c in A.getOutgoing().get(net.getEdge(b), []) if c.getFromLane().allows("passenger")}
        for l in ls:
            flow[l] += n / len(ls)
            turn[l, b] += n / len(ls)
    return flow, turn


def run(job):
    part, seed, name, opt = job
    import libsumo as sim
    net = sumolib.net.readNet(str(RAW / "corridor.net.xml"), withPrograms=True)
    flow, turn = flows(net, part)
    tag = f"{part}_{seed}_{name}".replace(" ", "_").replace("/", "_").replace(",", "")
    trip = RAW / f"trip_{tag}.xml"
    stops, seen = [], {}
    B = buses()
    add = RAW / f"stops_{tag}.xml"
    with open(add, "w") as h:
        h.write("<additional>")
        for b in B:
            for s in b["stops"]:
                if s[0] not in seen:
                    e = net.getEdge(s[2])
                    pos = s[3]
                    m = opt.get("move", {}).get(s[1] + "|" + b["direction"])
                    eid = s[2]
                    if m:  # just past the signal: the first edge after it with room, 25 m in
                        k = b["edges"].index(s[2])
                        while not (net.getEdge(b["edges"][k]).getToNode().getType() == "traffic_light"):
                            k += 1
                        k += 1
                        while net.getEdge(b["edges"][k]).getLength() < 22:
                            k += 1
                        eid, pos = b["edges"][k], min(net.getEdge(b["edges"][k]).getLength() - 1, 28)
                    lane = next(l for l in net.getEdge(eid).getLanes() if l.allows("bus"))
                    seen[s[0]] = eid
                    h.write(f'<busStop id="{s[0]}" lane="{lane.getID()}" startPos="{max(0, pos - 19):.1f}" endPos="{pos:.1f}" friendlyPos="true"/>')
        h.write("</additional>")
    sim.start(["sumo", "-n", str(RAW / "corridor.net.xml"), "-r", str(cars(part, seed)), "-a", str(add), "--seed", str(seed), "--tripinfo-output", str(trip), "--tripinfo-output.write-unfinished", "--no-step-log", "--no-warnings",
               "--time-to-teleport", "240", "--ignore-route-errors", "--step-length", "1", "--extrapolate-departpos", "false"])
    rng = random.Random(1000 + seed)
    links = defaultdict(set)  # the signal lights the buses use
    for b in B:
        for a, c in zip(b["edges"], b["edges"][1:]):
            for con in net.getEdge(a).getOutgoing().get(net.getEdge(c), []):
                if con.getTLSID():
                    links[con.getTLSID()].add(con.getTLLinkIndex())
    sig = {t: Signal(sim, t, net, flow, turn, links[t], random.Random(f"{seed} {label(t)[0]}"), opt) for t in sim.trafficlight.getIDList()}
    sim.vehicletype.copy("DEFAULT_VEHTYPE", "bus")
    sim.vehicletype.setVehicleClass("bus", "bus")
    for k, v in (("Length", 18), ("Accel", 1.0), ("Decel", 2.5), ("Tau", 1.5), ("MaxSpeed", 20), ("SpeedFactor", .95)):
        getattr(sim.vehicletype, "set" + k)("bus", v)
    plan, info = [], {}
    drop = set(opt.get("drop", []))
    for j, b in enumerate(B):
        sim.route.add(f"b{j}", b["edges"])
        for t in b["times"].get(part, []):
            late = rng.gauss(60, 90)
            vid = f"{b['route']}|{b['direction']}|{t}"
            todo = []
            extra = defaultdict(float)
            order = [s for s in b["stops"]]
            for n, s in enumerate(order):  # riders of a dropped stop use the next one along
                u = b["use"].get(s[0], {}).get(HOURS[part][2], (0, 0))[0]
                if s[1] + "|" + b["direction"] in drop and n + 1 < len(order):
                    extra[n + 1] += u + extra[n]
                    rng.random()
                    continue
                u += extra[n]
                r = random.Random(f"{seed} {vid} {s[0]}")
                k = 0
                x = math.exp(-u)
                p, c, z = x, x, r.random()
                while z > c and k < 60:
                    k += 1
                    p *= u / k
                    c += p
                if k:
                    todo.append((s[0], DOORS + ON_OFF * opt.get("boarding", 1) * k, DOORS + ON_OFF * u))
            plan.append((max(1, t + late), vid, f"b{j}", todo))
            info[vid] = {"stops": {s: (d, m) for s, d, m in todo}, "edges": b["edges"]}
    plan.sort()
    pos, red, enter, at_stop = {}, Counter(), defaultdict(dict), {}
    n = 0
    live = set()
    for now in range(1, END + 2700):
        while n < len(plan) and plan[n][0] <= now:
            _, vid, r, todo = plan[n]
            sim.vehicle.add(vid, r, typeID="bus", departLane="best", departSpeed="max")
            for s, d, _ in todo:
                sim.vehicle.setBusStop(vid, s, duration=d)
            live.add(vid)
            n += 1
        sim.simulationStep()
        live -= set(sim.simulation.getArrivedIDList())
        asks = {}
        here = set(sim.vehicle.getIDList()) if live else set()
        for v in live:
            if v not in here:
                continue
            i = sim.vehicle.getRouteIndex(v)
            enter[v].setdefault(i, now)
            nxt = sim.vehicle.getNextTLS(v)
            if not nxt or nxt[0][0] not in sig:
                continue
            t, link, dist, _ = nxt[0]
            stopped = sim.vehicle.isStopped(v)
            if stopped:
                at_stop.setdefault(v, now)
            else:
                at_stop.pop(v, None)
            if not stopped and sim.vehicle.getSpeed(v) < .5 and dist < 150:
                red[v, sig[t].name] += 1
            mode = opt.get("priority", {}).get(sig[t].name)
            if not mode:
                continue
            eta = dist / 9
            ss = sim.vehicle.getStops(v, 1)
            if ss:
                d = sim.vehicle.getDrivingDistance(v, sim.lane.getEdgeID(ss[0].lane), ss[0].endPos)
                if stopped or 0 <= d < dist:
                    if not mode.get("sees_stops"):
                        continue  # an ordinary system waits until the bus has left the stop
                    mean = info[v]["stops"][ss[0].stoppingPlaceID][1]
                    eta += max(3, mean - (now - at_stop[v])) if stopped else mean + 6
            if eta <= mode["see"] and (t not in asks or eta < asks[t][0]):
                asks[t] = (eta, link, eta)
        for t, s in sig.items():
            s.tick(now, asks.get(t))
        if now > END + 600 and not live:
            break
    sim.close()
    rows = []
    for v, e in enter.items():
        r, d, t = v.split("|")
        if int(t) >= WARM:
            rows.append([part, seed, name, r, d, int(t), json.dumps({info[v]["edges"][i]: x for i, x in e.items()}), json.dumps({s: c for (w, s), c in red.items() if w == v}), v not in live, sum(x[0] for x in info[v]["stops"].values()), len(info[v]["stops"])])
    lost = [(float(x.get("timeLoss")) + float(x.get("departDelay")), float(x.get("departDelay"))) for x in ET.parse(trip).getroot().iter("tripinfo") if x.get("id")[0] == "c" and WARM <= float(x.get("depart")) - float(x.get("departDelay")) < END]
    trip.unlink()
    add.unlink()
    return rows, [part, seed, name, len(lost), sum(a for a, _ in lost) / 3600, sum(b for _, b in lost) / 3600]


ORDINARY = {"see": 10, "hold": 10, "cut": 10}  # hears a bus about 10 seconds away, once it has left its stop; holds green or ends red up to 10 seconds early
EARLY = {"see": 90, "hold": 15, "cut": 20, "sees_stops": True}  # follows each bus from 90 seconds out and guesses its time at the stop; up to 15 seconds held, 20 taken; modeled on Portland's 2024 trial
ALL = [v[0] for v in SIGNALS.values()]
FAR = {"Dexter Ave N & Roy St|0": 1, "Dexter Ave N & Aloha St|1": 1, "Stone Way N & N 40th St|0": 1}  # stops at or just before a signal, moved past it
SKIP = ["Stone Way N & N 42nd St|0", "Stone Way N & N 43rd St|1"]  # one stop each way on Stone Way, where stops are about 170 m apart
AREAS = {"Stone Way": ["Stone Way at N 35th St", "Stone Way at Bridge Way", "Stone Way at N 40th St", "Stone Way at N 45th St"], "Fremont": ["N 34th St", "Fremont Pl"], "bridge south end": ["Fremont Bridge south end"],
         "Dexter": ["Harrison St", "Republican St", "Roy St", "Aloha St"], "Mercer and Denny": ["Mercer St", "Denny Way"]}
HOLD = {**EARLY, "cut": 0}  # holds a green for the bus but never cuts another street short
SENSORS = {"Stone Way at N 40th St": "FULL", "Fremont Pl": "FULL"}  # the two signals the City lists as fixed-time, given sensors for waiting cars and people
NINE = AREAS["Dexter"] + AREAS["bridge south end"] + AREAS["Stone Way"]  # where priority helps buses and costs drivers little
OPTIONS = {
    "today": {},
    "ordinary priority": {"priority": dict.fromkeys(ALL, ORDINARY)},
    "early priority": {"priority": dict.fromkeys(ALL, EARLY)},
    "stops moved": {"move": FAR},
    "one stop fewer": {"drop": SKIP},
    "faster boarding": {"boarding": 2 / 3},
    **{f"early priority at {a}": {"priority": dict.fromkeys(v, EARLY)} for a, v in AREAS.items()},
    "nine signals": {"priority": dict.fromkeys(NINE, EARLY)},
    "nine signals ordinary": {"priority": dict.fromkeys(NINE, ORDINARY)},
    "nine signals, stops moved": {"priority": dict.fromkeys(NINE, EARLY), "move": FAR},
    "nine signals, stops moved, faster boarding": {"priority": dict.fromkeys(NINE, EARLY), "move": FAR, "boarding": 2 / 3},
    "hold only": {"priority": dict.fromkeys(NINE, HOLD)},
    "hold only, stops moved": {"priority": dict.fromkeys(NINE, HOLD), "move": FAR},
    "hold only, stops moved, faster boarding": {"priority": dict.fromkeys(NINE, HOLD), "move": FAR, "boarding": 2 / 3},
    "hold only, ordinary detection": {"priority": dict.fromkeys(NINE, {**ORDINARY, "hold": 15, "cut": 0})},
    "sensors": {"sensors": SENSORS},
    "sensors, hold only, stops moved": {"sensors": SENSORS, "priority": dict.fromkeys(NINE, HOLD), "move": FAR},
    "sensors, hold only, stops moved, faster boarding": {"sensors": SENSORS, "priority": dict.fromkeys(NINE, HOLD), "move": FAR, "boarding": 2 / 3},
    "longer cycles": {"full": .7},  # a second guess at today's signals, to see whether the answer depends on the first
    "longer cycles, hold only": {"full": .7, "priority": dict.fromkeys(NINE, HOLD)},
    "longer cycles, nine signals, stops moved": {"full": .7, "priority": dict.fromkeys(NINE, EARLY), "move": FAR},
    "early priority, stops moved": {"priority": dict.fromkeys(ALL, EARLY), "move": FAR},
    "all but boarding": {"priority": dict.fromkeys(ALL, EARLY), "move": FAR, "drop": SKIP},
    "all": {"priority": dict.fromkeys(ALL, EARLY), "move": FAR, "drop": SKIP, "boarding": 2 / 3},
}


def saved(job):
    """Run a job, or read it back if this network has already run it."""
    f = RAW / "results" / ("_".join(map(str, job[:3])).replace(" ", "-").replace(",", "") + ".json")
    if f.exists():
        return json.loads(f.read_text())
    r = run(job)
    f.write_text(json.dumps(r))
    return r


def run_all(jobs, out, workers=7):
    (RAW / "results").mkdir(exist_ok=True)
    buses()
    for p, s in {(j[0], j[1]) for j in jobs}:
        cars(p, s)
    rows, totals = [], []
    with Pool(workers, maxtasksperchild=6) as pool:
        for r, t in pool.imap(saved, jobs):
            rows += r
            totals.append(t)
    pd.DataFrame(rows, columns=["part", "seed", "option", "route", "direction", "due", "enter", "red", "finished", "dwell", "stops_made"]).to_csv(RAW / f"runs_{out}.csv", index=False)
    pd.DataFrame(totals, columns=["part", "seed", "option", "cars", "car_hours_lost", "car_hours_waiting_to_enter"]).to_csv(RAW / f"cars_{out}.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1:] == ["buses"]:
        buses()
    elif sys.argv[1:] == ["one"]:
        import time
        t = time.time()
        r, c = run(("PM", 1, "today", {}))
        print(time.time() - t, len(r), c)
        for x in r[:6]:
            print(x[3:6], x[7:])
    elif sys.argv[1:] == ["quick"]:
        run_all([(p, s, "today", {}) for p in HOURS for s in (1, 2)], "quick", 6)
    elif sys.argv[1:2] == ["test"]:  # test [first run] [last run] [options]
        a, b = map(int, sys.argv[2:4] or (1, 8))
        pick = [o for o in OPTIONS if o == "today" or o in sys.argv[4:] or not sys.argv[4:]]
        run_all([(p, s, o, OPTIONS[o]) for s in range(a, b + 1) for o in pick for p in HOURS], "test")
    elif sys.argv[1:] == ["check"]:
        run_all([(p, s, "today", {}) for p in HOURS for s in range(1, 9)], "check")
