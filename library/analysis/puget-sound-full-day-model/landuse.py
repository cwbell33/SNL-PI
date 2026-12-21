"""Homes and jobs in a future year for the full-day model: today's tract totals plus PSRC's LUV-it growth to 2046.

Turned on with core.set_land_use("2046") (fullday_2046.py --land-use=2046); off by default, when the model uses today's homes and
jobs. Needs the PSRC LUV-it dataset's fetch.py (raw/luv_it_growth_2024_2046_tract_2020.csv).

Each tract keeps today's people (ACS 2020-2024), jobs (LODES 2024) and households by vehicles (ACS), and gains LUV-it's growth
from 2024 to 2046. The growth is rescaled so that LUV-it's 2024 regional total matches ours for each measure (LUV-it's jobs count
work outside covered employment, so its totals run higher than LODES's). A tract never falls below zero. What changes:
- population and jobs, and so the densities and jobs counts in the commute and non-commute models, the destinations of trips
  other than commutes, and the jobs reachable in the access measures;
- households by vehicle group: each tract's groups scaled by its growth in households, so the tract's shares stay as today
  (a tract with no households today takes the region's shares);
- workers by vehicle group: scaled by the tract's growth in people;
- commuting between tracts (LODES flows): scaled to the new homes and jobs by iterative proportional fitting (Fratar), so each
  home tract's commuters grow with its people and each work tract's with its jobs, totals set by the homes. Pairs with no
  commuters today stay at none, so a tract that grows from almost nothing gains few commutes.
Not changed: travel times by car (no added congestion), the transit network, car ownership shares beyond what transit access
does, and the calibration constants.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
LIB = HERE.parents[1]
GROWTH = LIB / "datasets" / "psrc-luv-it-land-use-forecast" / "raw" / "luv_it_growth_2024_2046_tract_2020.csv"
POP = LIB / "datasets" / "puget-sound-tract-population" / "tract_population.csv"
TRACTS = LIB / "datasets" / "puget-sound-commute-flows-lodes" / "tracts.csv"
VEH = LIB / "datasets" / "puget-sound-tract-vehicles-available" / "raw" / "vehicles_available_full.csv"
FRATAR_ROUNDS = 30
_cache = {}


def levels(names):
    """Today's and the future year's people, jobs and households by tract, and land area (km2). With a zoning adjustment
    (core.set_land_use("2046:<file>")), the file's households, population and jobs by tract (columns tract, households,
    population, jobs; positive or negative, in the model's own units) are added to the future year after PSRC's growth."""
    import core
    key = (tuple(names), core.LAND_USE)
    if key in _cache:
        return _cache[key]
    pop = pd.read_csv(POP, dtype={"tract": str}).set_index("tract").reindex(names)
    tr = pd.read_csv(TRACTS, dtype={"tract": str})
    tr = tr[tr.year == 2024].set_index("tract").reindex(names)
    veh = pd.read_csv(VEH, dtype={"tract": str}).set_index("tract").reindex(names)
    g = pd.read_csv(GROWTH, dtype={"tract_2020": str}).set_index("tract_2020").reindex(names).fillna(0.0)
    p0 = pop.population.fillna(0.0).to_numpy(float)
    j0 = pd.to_numeric(tr.jobs_held_by_any_wa_resident.astype(str).str.replace("<10", "5"), errors="coerce").fillna(0.0).to_numpy(float)
    h0 = veh[[c for c in veh.columns if c.startswith("households_") and c.endswith("_vehicles")]].fillna(0.0).sum(axis=1).to_numpy(float)
    out = pd.DataFrame({"pop0": p0, "jobs0": j0, "hh0": h0,
                        "land": np.maximum(pop.land_area_sq_km.fillna(1.0).to_numpy(float), 0.05)}, index=names)
    for m, base in (("population", "pop0"), ("jobs", "jobs0"), ("households", "hh0")):
        scale = out[base].sum() / g[f"{m}_2024"].sum()
        out[base.replace("0", "1")] = np.maximum(out[base] + g[f"{m}_growth"].to_numpy(float) * scale, 0.0)
    if ":" in core.LAND_USE:  # a zoning scenario on top of PSRC's growth
        adj = pd.read_csv(core.LAND_USE.split(":", 1)[1], dtype={"tract": str}).set_index("tract").reindex(names).fillna(0.0)
        for m, col in (("population", "pop1"), ("jobs", "jobs1"), ("households", "hh1")):
            out[col] = np.maximum(out[col] + adj[m].to_numpy(float), 0.0)
    _cache[key] = out
    return out


def apply_feat(names, feat):
    """Tract features (core.tracts()) with the future year's people and jobs."""
    lv = levels(names)
    feat = feat.copy()
    feat["population"] = lv.pop1.to_numpy()
    feat["jobs"] = lv.jobs1.to_numpy()
    feat["ln_job_density"] = np.log(np.maximum(lv.jobs1 / lv.land, 1.0)).to_numpy()
    feat["ln_jobs_in_tract"] = np.log(np.maximum(lv.jobs1, 1.0)).to_numpy()
    feat["ln_pop_density"] = np.log(np.maximum(lv.pop1 / lv.land, 1.0)).to_numpy()
    return feat


def apply_groups(names, hh, wk):
    """Households and workers by vehicle group, grown with each tract's households and people."""
    lv = levels(names)
    hh, wk = hh.astype(float), wk.astype(float)
    region = hh.sum(axis=0) / hh.sum()
    base = hh.sum(axis=1)
    hh1 = np.where(base[:, None] > 0, hh * np.divide(lv.hh1.to_numpy(), base, out=np.ones_like(base), where=base > 0)[:, None],
                   lv.hh1.to_numpy()[:, None] * region[None, :])
    rp = np.divide(lv.pop1.to_numpy(), lv.pop0.to_numpy(), out=np.ones(len(names)), where=lv.pop0.to_numpy() > 0)
    return hh1, wk * rp[:, None]


def apply_commute(d):
    """The commute model's tract pairs (mode_choice.load()): future densities and jobs, and commuters grown by Fratar."""
    names = [str(t) for t in d["names"]]
    lv = levels(names)
    oi, dj = d["oi"], d["dj"]
    d["ln_job_density_work"] = np.log(np.maximum(lv.jobs1 / lv.land, 1.0)).to_numpy()[dj]
    d["ln_population_density_home"] = np.log(np.maximum(lv.pop1 / lv.land, 1.0)).to_numpy()[oi]
    d["ln_jobs_in_tract_work"] = np.log(np.maximum(lv.jobs1, 1.0)).to_numpy()[dj]
    n = len(names)
    w = d["w"].astype(float).copy()
    row0, col0 = np.bincount(oi, weights=w, minlength=n), np.bincount(dj, weights=w, minlength=n)
    rp = np.divide(lv.pop1.to_numpy(), lv.pop0.to_numpy(), out=np.ones(n), where=lv.pop0.to_numpy() > 0)
    rj = np.divide(lv.jobs1.to_numpy(), lv.jobs0.to_numpy(), out=np.ones(n), where=lv.jobs0.to_numpy() > 0)
    R, C = row0 * rp, col0 * rj
    C *= R.sum() / C.sum()
    for _ in range(FRATAR_ROUNDS):
        r = np.bincount(oi, weights=w, minlength=n)
        w *= np.divide(R, r, out=np.ones(n), where=r > 0)[oi]
        c = np.bincount(dj, weights=w, minlength=n)
        w *= np.divide(C, c, out=np.ones(n), where=c > 0)[dj]
    d["w"] = w
    return d


def apply_access(t):
    """Accessibility's tract table (tract, lat, lon, jobs) with the future year's jobs."""
    lv = levels(list(t.tract))
    t = t.copy()
    t["jobs"] = lv.jobs1.to_numpy()
    return t
