"""Link light rail capacity on the 2046 Sound Transit network, without Ballard Link and with each Ballard Link case.

Run from the repository folder, after the Ballard Link analysis's fullday_2046.py (which routes each network's full-day trips and
leaves the ride loads in the transit map's raw/ folder):

    python library/analysis/link-capacity-scenarios/capacity_2046.py [--land-use=2046]

With --land-use=2046 riders come from the run with 2046 homes and jobs, and outputs are named capacity_2046_lu46_*.

Same method as capacity.py, with riders and trains from the 2046 runs instead of today's network:
- riders in the busiest hour on each stretch between two stations, each way: the busier of the morning peak hour (the 6:45 to
  8:45 period's average hour times the peak-hour factor) and the afternoon period's average hour, from the full-day model's
  trips on that network (main car-ownership setting, today's homes and jobs);
- trains an hour: every Link line over the stretch at its peak headway (the network's line file);
- the most trains an hour the stretch allows without upgrades: 20 in today's tunnel and the U-Link and Northgate Link ventilation
  zones, 10 through Rainier Valley (capacity.py's limits). The second tunnel has no limit here.
- capacity at capacity.py's 4 cars of 194 passengers; growth_to_full is how much demand could grow before the trains are full.
load_factor_at_st_2046_scale multiplies riders by the gap left at the Ballard Link stations once the 2046 network is in the model
(Sound Transit's 2046 boardings there over ours, roi_2046.csv: 1.7): a stand-in for growth to 2046, recovery and the model's
undercount, applied to every stretch.
Writes capacity_2046_by_stretch.csv and capacity_2046_summary.csv (each case's tightest stretch in each corridor).
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
BLE = ROOT / "library/analysis/ballard-link-alternatives"
TRANSIT = ROOT / "library/maps/puget-sound-commute-transit-routes"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BLE))
import capacity  # noqa: E402
from network_2046 import CASES_2046, NORTH, ONE  # noqa: E402

DSTT = {"Int'l Dist/Chinatown", "Pioneer Square", "Symphony", "Westlake"}
RAINIER = {"Mount Baker", "Columbia City", "Graham Street", "Othello", "Rainier Beach"}
NEW_TUNNEL = {"International District/Chinatown (CID-3)", "Midtown (DT-3a)"}
BALLARD_PART = {"Westlake (DT-3a)", "Denny (DT-3a)", "South Lake Union (DT-3a)", "Seattle Center (DT-3a)", "Smith Cove (SIB-1)",
                "Interbay (IBB-2b)", "Ballard (IBB-2b)"}
NORTH_TRUNK = ONE[ONE.index("Westlake"):]  # Westlake to Northgate
SOUTH = ONE[:ONE.index("SODO")]
LIGHT_RAIL = ("1 Line", "2 Line", "3 Line", "5 Line")
LU = ("_lu46" + next((f"_{x.split('=', 1)[1]}" for x in sys.argv[1:] if x.startswith("--zoning=")), "")
      if "--land-use=2046" in sys.argv else "")  # --zoning=<name>: a zoning scenario run of fullday_2046.py


def kind(a, b):
    pair = {a, b}
    if pair <= DSTT:
        return "existing downtown tunnel"
    if pair == {"Capitol Hill", "Univ of Washington"}:
        return "U-Link ventilation zone"
    if pair == {"Roosevelt", "Northgate"}:
        return "Northgate Link ventilation zone"
    if pair <= RAINIER:
        return "Rainier Valley (street level)"
    if pair & NEW_TUNNEL or ("Westlake (DT-3a)" in pair and pair & (NEW_TUNNEL | {"SODO"})):
        return "new downtown tunnel"
    if pair <= BALLARD_PART:
        return "Ballard line"
    return "other"


def corridor(a, b):
    pair = {a, b}
    if pair <= BALLARD_PART:
        return "Westlake to Ballard"
    if pair & NEW_TUNNEL:
        return "new tunnel, SODO to Westlake"
    if pair <= DSTT:
        return "existing downtown tunnel"
    if pair <= set(NORTH_TRUNK):
        return "Westlake to Northgate"
    if pair <= set(NORTH) | {"West Alderwood", "Ash Way", "Mariner", "SW Everett Industrial Center", "SR 526/Evergreen", "Everett Station"}:
        return "north of Northgate"
    if pair <= {"Alaska Junction", "Delridge", "SODO"}:
        return "West Seattle"
    if pair <= {"SODO", "Stadium", "Int'l Dist/Chinatown"}:
        return "SODO to Chinatown-ID"
    if pair <= set(SOUTH) | {"SODO"}:
        return "south of SODO"
    return "east (2 Line)"


def limit(k):
    return {"existing downtown tunnel": 20, "U-Link ventilation zone": 20, "Northgate Link ventilation zone": 20,
            "Rainier Valley (street level)": capacity.RAINIER_VALLEY_TPH}.get(k)


def trains(case):
    """Trains an hour each way on each directed stretch, from every light rail line at its peak headway."""
    lines = pd.read_csv(BLE / "lines" / f"network_2046_{case}.csv")
    tph = {}
    for name, g in lines[lines.line.isin(LIGHT_RAIL)].groupby("line"):
        st = list(g.sort_values("order").station)
        n = 60.0 / float(g.peak_headway_min.iloc[0])
        for a, b in zip(st[:-1], st[1:]):
            for k in ((a, b), (b, a)):
                tph[k] = tph.get(k, 0.0) + n
    return tph


def riders(case):
    phf = capacity.peak_hour_factor()
    out = {}
    for period, hours, f in (("peak", capacity.WINDOW_H["am"], phf), ("pm", capacity.WINDOW_H["pm"], 1.0)):
        d = pd.read_csv(TRANSIT / "raw" / f"ride_loads_n46{LU}_route_{case}_{period}.csv")
        d = d[d.route_key.isin([f"sound_transit:add:{x}" for x in LIGHT_RAIL])]
        d = d.assign(a=d.from_stop.str.replace("^add:", "", regex=True), b=d.to_stop.str.replace("^add:", "", regex=True))
        for k, v in (d.groupby(["a", "b"]).riders.sum() / hours * f).items():
            out[k] = max(out.get(k, 0.0), v)
    return out


def main():
    r = pd.read_csv(BLE / f"roi_2046{LU}.csv")
    r = r[(r.setting == "main") & r.case.str.startswith("Ballard Link, every 6")].iloc[0]
    gap = float(r.sound_transit_2046_at_those_stations) / float(r.ballard_station_weekday_boardings)
    rows = []
    for case in CASES_2046:
        tph, load = trains(case), riders(case)
        for (a, b), n in sorted(tph.items()):
            k = kind(a, b)
            lim = limit(k)
            cap = n * capacity.CARS * capacity.CAR_CAPACITY
            v = load.get((a, b), 0.0)
            rows.append({"case": case, "from_station": a, "to_station": b, "corridor": corridor(a, b), "kind": k,
                         "trains_per_hour": round(n, 2), "limit_trains_per_hour": lim,
                         "breaks_limit": bool(lim is not None and n > lim + capacity.TOLERANCE), "capacity_per_hour": round(cap),
                         "riders_busiest_hour": round(v), "load_factor": round(v / cap, 3),
                         "growth_to_full": round(cap / v, 2) if v > 0 else None,
                         "growth_to_crush": round(n * capacity.CARS * capacity.CRUSH_CAR_CAPACITY / v, 2) if v > 0 else None,
                         "load_factor_at_st_2046_scale": round(gap * v / cap, 2)})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / f"capacity_2046{LU}_by_stretch.csv", index=False, lineterminator="\n")
    summary = []
    for (case, c), g in df[df.riders_busiest_hour > 0].groupby(["case", "corridor"], sort=False):
        t = g.sort_values("growth_to_full").iloc[0]
        summary.append({"case": case, "corridor": c, "tightest_stretch": f"{t.from_station} to {t.to_station}",
                        "trains_per_hour": t.trains_per_hour, "most_trains_per_hour_allowed": g.limit_trains_per_hour.max(),
                        "breaks_limit": bool(g.breaks_limit.any()), "capacity_per_hour": t.capacity_per_hour,
                        "riders_busiest_hour": t.riders_busiest_hour, "load_factor": t.load_factor,
                        "growth_to_full": t.growth_to_full, "load_factor_at_st_2046_scale": t.load_factor_at_st_2046_scale})
    s = pd.DataFrame(summary)
    s.to_csv(HERE / f"capacity_2046{LU}_summary.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 250)
    print(f"gap left at the Ballard stations: {gap:.2f}")
    print(s.to_string(index=False))


if __name__ == "__main__":
    main()
