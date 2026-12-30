"""Pick the commutes the app works with, and find their routes (step 1; then export.py). About ten minutes with four threads.

    python library/visualizations/driverless-car-scenario-app/sample.py

Needs the raw files of the toll model and the driverless-car model (../../analysis/i5-i90-toll-diversion and
../../analysis/autonomous-vehicle-congestion) and Java 21.
1. Traffic sample: REGION commutes between tracts, drawn in proportion to car commuters, so each stands for the same number of cars.
2. Table sample: up to PER_PAIR commutes for each of the PAIRS busiest pairs of areas. An area is the tracts nearest one of PLACES,
   within AREA_KM. These don't add traffic; they only show what happens to people making those trips.
3. Routes: the fastest ones for those commutes in each half hour under the traffic of the cases in LEARN.
Writes raw/sample.pickle and raw/routes.bin.
"""
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
RAW = HERE / "raw"
AV = HERE.parent.parent / "analysis" / "autonomous-vehicle-congestion"
sys.path.insert(0, str(AV))
import scenarios as sc  # noqa: E402

dv, toll_run = sc.dv, sc.toll_run
REGION, PAIRS, PER_PAIR, AREA_KM = 12000, 400, 6, 7.0
# cases whose traffic teaches the app its routes; the others are kept back to test it
LEARN = ["zero", "taxi5_fee", "taxi30", "taxi30_100_points", "taxi30_av_fee", "taxi30_main_roads", "taxi30_highway_fee", "taxi30_percent_full",
         "owned", "owned_cap50", "owned_fee", "owned_highway_fee"]
# Area centers, approximate and from general knowledge (TODO: check each against an official source)
PLACES = [("Downtown Seattle", 47.6062, -122.3321), ("South Lake Union", 47.6256, -122.3360), ("Capitol Hill", 47.6205, -122.3170), ("Queen Anne", 47.6370, -122.3580),
          ("Ballard", 47.6687, -122.3847), ("University District", 47.6613, -122.3130), ("Northgate", 47.7066, -122.3255), ("West Seattle", 47.5612, -122.3868),
          ("Rainier Valley", 47.5593, -122.2867), ("Sodo and Georgetown", 47.5650, -122.3250), ("Shoreline", 47.7557, -122.3415), ("Edmonds", 47.8107, -122.3774),
          ("Lynnwood", 47.8209, -122.3151), ("Mill Creek", 47.8601, -122.2043), ("Paine Field", 47.9066, -122.2815), ("Everett", 47.9790, -122.2021),
          ("Marysville", 48.0518, -122.1771), ("Lake Stevens", 48.0151, -122.0637), ("Monroe", 47.8554, -121.9710), ("Bothell", 47.7601, -122.2054),
          ("Woodinville", 47.7543, -122.1635), ("Kirkland", 47.6815, -122.2087), ("Redmond", 47.6740, -122.1215), ("Bellevue", 47.6101, -122.2015),
          ("Sammamish", 47.6163, -122.0356), ("Issaquah", 47.5301, -122.0326), ("Mercer Island", 47.5707, -122.2221), ("Renton", 47.4829, -122.2171),
          ("SeaTac and Tukwila", 47.4550, -122.2800), ("Burien", 47.4704, -122.3468), ("Kent", 47.3809, -122.2348), ("Maple Valley", 47.3929, -122.0465),
          ("Auburn", 47.3073, -122.2285), ("Federal Way", 47.3223, -122.3126), ("Tacoma", 47.2529, -122.4443), ("Lakewood", 47.1718, -122.5185),
          ("Puyallup", 47.1854, -122.2929), ("Bonney Lake", 47.1773, -122.1865), ("Spanaway", 47.1040, -122.4346), ("Gig Harbor", 47.3293, -122.5801)]


def draw(weight, n, rng):
    """n picks in proportion to weight, spread evenly along the list (so along homes, then workplaces)."""
    c = np.cumsum(weight)
    return np.searchsorted(c, (np.arange(n) + rng.random()) * c[-1] / n, side="right")


def main():
    RAW.mkdir(exist_ok=True)
    rng = np.random.default_rng(2027)
    net, today = dv.Network(), toll_run.load("today")
    s = dv.Solver(net, toll_run.SIGMA, points=1, workers=4, tag="_app", demand=1.15)
    s.close()
    static = dv.RAW / "static_app.bin"
    z = np.load(dv.RAW / "commuters.npz")
    names = z["tracts"].tolist()
    inside = np.array([t not in net.left_out for t in names])
    keep = np.flatnonzero(inside[z["oi"]] & inside[z["dj"]])
    oi, dj = z["oi"][keep], z["dj"][keep]
    people = z["workers"][keep] * 1.15
    cars, riders = people * z["car"][keep], people * z["transit"][keep]
    best = {t: max(net.home[t], key=lambda p: p[1])[0] for t in names if net.home.get(t)}
    has = [i for i, t in enumerate(names) if inside[i] and (oi == i).any()]
    home_of = {i: h for h, i in enumerate(has)}  # the same order as the model's home points
    b = open(static, "rb").read(40)
    n, m, T, A, homes = np.frombuffer(b, "<i4")[:5]
    assert homes == len(has)

    import csv
    with open(dv.LIB / "datasets" / "puget-sound-commute-flows-lodes" / "tracts.csv", newline="", encoding="utf-8") as f:
        at = {r["tract"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f) if r["year"] == "2024"}
    xy = np.array([at[t] for t in names]) * [111.2, 75.1]
    p = np.array([q[1:] for q in PLACES]) * [111.2, 75.1]
    far = np.hypot(*(xy[:, None] - p[None]).transpose(2, 0, 1))
    area = np.where(far.min(1) <= AREA_KM, far.argmin(1), -1)

    region = draw(cars, REGION, rng)
    both = (area[oi] >= 0) & (area[dj] >= 0) & (area[oi] != area[dj])
    code = np.where(both, area[oi] * len(PLACES) + area[dj], -1)
    total = np.bincount(code[both], (cars + riders)[both], len(PLACES) ** 2)
    top = np.argsort(-total)[:PAIRS]
    rows, pair, share = [region], [np.full(REGION, -1)], [np.full(REGION, cars.sum() / REGION)]
    table = []
    for k, c in enumerate(top):
        members = np.flatnonzero(code == c)
        w = (cars + riders)[members]
        got = np.unique(members[draw(w, PER_PAIR, rng)], return_counts=True) if len(members) > PER_PAIR else (members, w / w.sum() * PER_PAIR)
        rows.append(got[0]); pair.append(np.full(len(got[0]), k)); share.append(got[1] / PER_PAIR)
        table.append((int(c // len(PLACES)), int(c % len(PLACES)), float(cars[members].sum()), float(riders[members].sum())))
    rows, pair, share = np.concatenate(rows), np.concatenate(pair), np.concatenate(share)
    order = np.lexsort((rows, [home_of[i] for i in oi[rows]]))
    rows, pair, share = rows[order], pair[order], share[order]
    home = np.array([home_of[i] for i in oi[rows]])
    node = []
    for r in rows:  # one point per workplace, by its share of the tract's jobs
        pts = net.work[names[dj[r]]]
        w = np.array([q[1] for q in pts])
        node.append(pts[rng.choice(len(pts), p=w / w.sum())][0])

    M, fixed = net.M, net.fixed_min
    f8 = lambda x: np.asarray(x, "<f8").tobytes()
    i4 = lambda x: np.asarray(x, "<i4").tobytes()
    from statistics import NormalDist
    q = np.array([(4 * i * 0.6180339887498949) % 1 for i in has])
    income = np.array([np.exp(dv.VOT_SIGMA * NormalDist().inv_cdf(min(max(v, .001), .999)) - dv.VOT_SIGMA ** 2 / 2) for v in q])
    per_dollar = toll_run.WEIGHT * dv.B_PRICE / (dv.B_TIME * income)
    roads = today["roads"]
    mid = fixed + M @ today["min"][3]
    with open(RAW / "sample.bin", "wb") as f:
        f.write(i4([len(rows)])); f.write(i4(np.searchsorted(home, np.arange(homes + 1)))); f.write(i4(node))
        f.write(f8(fixed + M @ net.t0)); f.write(f8(mid)); f.write(f8(M @ (net.t0 * (roads.liking - 1)))); f.write(f8(per_dollar))
    files = []

    def conditions(name, minutes, toll, ease):
        path = RAW / f"cond_{name}.bin"
        with open(path, "wb") as f:
            f.write(f8([ease])); f.write(f8(fixed + (M @ minutes.T).T)); f.write(f8((M @ toll.T).T))
        files.append(path)
    conditions("today", today["min"], today["toll"], 1.0)
    for name in LEARN:
        r = sc.load(name); c = r["settings"]; minutes = r["min"].astype(float)
        if c["share"] < 1:
            conditions(name + "_human", minutes, today["toll"] + (r["fee"] if c["fee"] == "highways" else 0), 1.0)
        if c["share"] > 0:
            conditions(name + "_rider", minutes, today["toll"] + r["fee"] * (c["per_trip"] if c["fee"] else 0), c["ease"])
    print(len(files), "sets of conditions", flush=True)
    subprocess.run(["java", "-Xmx10g", str(HERE / "Routes.java"), str(static), str(RAW / "sample.bin"), str(RAW / "routes.bin"), *map(str, files)], check=True)
    for f in files:
        f.unlink()
    with open(RAW / "sample.pickle", "wb") as f:
        pickle.dump({"rows": rows, "home": home, "home_tract": np.array(has), "income": income, "pair": pair, "share": share, "table": table, "oi": oi[rows], "dj": dj[rows],
                     "people": people[rows], "car": z["car"][keep][rows], "transit": z["transit"][keep][rows], "other": z["other"][keep][rows],
                     "area": area, "xy": np.array([at[t] for t in names]), "cars_all": float(cars.sum())}, f)


if __name__ == "__main__":
    main()
