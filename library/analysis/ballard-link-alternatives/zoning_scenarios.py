"""Two zoning scenarios for the Ballard Link station areas in 2046, on top of PSRC's growth forecast.

Run from the repository folder, after the PSRC LUV-it dataset's fetch.py and the station land value analysis's new_homes.py:

    python library/analysis/ballard-link-alternatives/zoning_scenarios.py

Which stations get what follows Seattle's current policies (see the README, "Zoning near the Ballard Link stations"):
- homes: the station areas where plans allow housing: Ballard (Regional Center), Interbay (the Dravus Neighborhood Center
  next to the station), Seattle Center (the Uptown Regional Center, to be expanded to half a mile around the station), South
  Lake Union and Denny;
- jobs: Smith Cove, Interbay and Ballard, where the draft BINMIC subarea plan keeps Industry and Innovation zoning for
  employment density and allows no housing (Smith Cove and the Interbay Armory site);
- none: Westlake, Midtown and the International District/Chinatown, next to existing stations.
How much: enough to raise the station areas' share of the growth within 2 miles by the shift measured after past Link
openings (new_homes.py: the half-mile ring's share of homes built within 2 miles, stations opened by 2021, five or more years
after opening against six to ten before: +18 points). The same shift is assumed for jobs, which is not measured.
A station area is the tracts whose centre lies within half a mile of a station (the nearest tract if none does); the ring is
the other tracts within 2 miles, leaving out tracts within half a mile of any station of the 2046 network.
- "moved": the regional totals stay as PSRC forecasts; the ring tracts give up the growth in proportion to their own growth.
- "added": the same growth is added in the station areas and the ring keeps its own: homes and jobs the region would
  otherwise not have.
Within a station area growth is spread by land area. People move with homes at the ring's people per new household.
Writes raw/zoning_moved.csv and raw/zoning_added.csv (tract, households, population, jobs: the change from PSRC's 2046, in
the full-day model's units; not committed, as they derive from PSRC's table) and zoning_scenarios.csv (totals by station).
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
FD = HERE.parents[0] / "puget-sound-full-day-model"
sys.path.insert(0, str(FD))
import core  # noqa: E402
import landuse  # noqa: E402

HOMES = ["Ballard (IBB-2b)", "Interbay (IBB-2b)", "Seattle Center (DT-3a)", "South Lake Union (DT-3a)", "Denny (DT-3a)"]
JOBS = ["Smith Cove (SIB-1)", "Interbay (IBB-2b)", "Ballard (IBB-2b)"]
NEAR_MI, RING_MI = 0.5, 2.0
MILE_KM = 1.609344


def km(lat1, lon1, lat2, lon2):
    return 6371 * np.hypot(np.radians(lat2 - lat1), np.radians(lon2 - lon1) * math.cos(math.radians(47.6)))


def shift():
    t = pd.read_csv(HERE.parents[0] / "link-station-home-prices" / "new_homes_by_period.csv")
    r = t[(t["sample"] == "all stations opened by 2021") & (t.period == "later")].iloc[0]
    return float(r.change_in_near_share_vs_before)


def main():
    core.set_land_use("2046")
    names, feat = core.tracts()
    lv = landuse.levels(names)
    lat, lon = feat.lat.to_numpy(), feat.lon.to_numpy()
    st = pd.read_csv(HERE / "lines" / "preferred.csv").set_index("station")
    net = pd.read_csv(HERE / "lines" / "network_2046_base.csv").drop_duplicates("station")
    other_station = np.zeros(len(names), bool)
    for _, r in net.iterrows():
        other_station |= km(lat, lon, r.lat, r.lon) < NEAR_MI * MILE_KM
    growth = {"households": (lv.hh1 - lv.hh0).to_numpy(), "population": (lv.pop1 - lv.pop0).to_numpy(),
              "jobs": (lv.jobs1 - lv.jobs0).to_numpy()}
    land = lv.land.to_numpy()
    s = shift()
    print(f"shift in the station areas' share of growth within 2 miles: {s:+.3f}")
    moved = {m: np.zeros(len(names)) for m in growth}
    added = {m: np.zeros(len(names)) for m in growth}
    rows = []
    for kind, stations, measures in (("homes", HOMES, ("households",)), ("jobs", JOBS, ("jobs",))):
        area, ring = np.zeros(len(names), bool), np.zeros(len(names), bool)
        per_station = {}
        for name in stations:
            d = km(lat, lon, st.loc[name, "lat"], st.loc[name, "lon"])
            a = d < NEAR_MI * MILE_KM
            if not a.any():
                a = d == d.min()
            per_station[name] = a
            area |= a
            ring |= d < RING_MI * MILE_KM
        ring &= ~area & ~other_station
        for m in measures:
            g = growth[m]
            ga, gr = g[area].sum(), np.clip(g[ring], 0, None).sum()
            amount = min(s * (ga + gr), gr)
            take = np.where(ring, np.clip(g, 0, None), 0.0)
            take = take / take.sum() * amount if take.sum() > 0 else take
            give = np.where(area, land, 0.0)
            give = give / give.sum() * amount
            moved[m] += give - take
            added[m] += give
            if m == "households":  # people move with homes, at the ring's people per new household
                ratio = np.clip(growth["population"][ring], 0, None).sum() / max(gr, 1e-9)
                moved["population"] += (give - take) * ratio
                added["population"] += give * ratio
            for name, a in per_station.items():
                rows.append({"kind": kind, "measure": m, "station": name, "station_area_tracts": int(a.sum()),
                             "psrc_growth_in_station_area": round(float(g[a].sum())),
                             "scenario_increase": round(float(give[a].sum()))})
            rows.append({"kind": kind, "measure": m, "station": "all", "station_area_tracts": int(area.sum()),
                         "psrc_growth_in_station_area": round(float(ga)), "scenario_increase": round(float(amount)),
                         "ring_tracts": int(ring.sum()), "psrc_growth_in_ring": round(float(gr)),
                         "station_area_share_before": round(ga / (ga + gr), 3),
                         "station_area_share_after": round((ga + amount) / (ga + gr), 3)})
    (HERE / "raw").mkdir(exist_ok=True)
    for label, adj in (("moved", moved), ("added", added)):
        with open(HERE / "raw" / f"zoning_{label}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["tract", "households", "population", "jobs"])
            for i, t in enumerate(names):
                if any(abs(adj[m][i]) > 1e-9 for m in adj):
                    w.writerow([t] + [round(float(adj[m][i]), 2) for m in ("households", "population", "jobs")])
    out = pd.DataFrame(rows)
    # PSRC's own growth figures are printed but not written: its table's terms are unconfirmed (see the LUV-it dataset)
    out.drop(columns=[c for c in out.columns if c.startswith("psrc_")]).to_csv(HERE / "zoning_scenarios.csv", index=False,
                                                                                 lineterminator="\n")
    pd.set_option("display.width", 220)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
