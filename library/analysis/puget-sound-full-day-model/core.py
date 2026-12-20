"""Shared pieces of the full-day model: tracts, travel times between every pair of tracts at each part of the day, and the
non-commute mode-choice utility and log-sum. Imported by noncommute_trips.py and fullday.py; not run on its own.

Parts of the day are the transit map's (early 5:00-6:44, peak 6:45-8:44, midday 8:45-14:59, PM 15:00-18:29, evening 18:30-21:59,
night 22:00-4:59). Transit trips come from transit_assign.py --window ... --skims --tag <prefix><part> (the base networks are
_tp_<part>); a trip needs at least one boarding (a walk-only trip is not transit). Driving minutes are r5py's free-flow times
(transit minutes where r5py has no drive time), plus the road model's 7-8 a.m. congestion delay in the peak and PM parts only.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
LIB = HERE.parents[1]
MODE = LIB / "analysis" / "puget-sound-commute-mode-choice"
NC = LIB / "analysis" / "puget-sound-noncommute-mode-choice"
SKIMS = LIB / "maps" / "puget-sound-commute-transit-routes" / "raw"
sys.path.insert(0, str(MODE))
sys.path.insert(0, str(NC))
import mode_choice as mc  # noqa: E402
import build_trips as bt  # noqa: E402

PERIODS = [p[0] for p in bt.PERIODS]
PURPOSES = ["shopping_errands", "meal", "social", "escort", "school", "work_related", "other"]
GROUPS = ["none", "one", "two_or_more"]
SUFFIX = ""  # parameter and calibration files of a model variant (jurisdiction_variant.py sets "_j"); "" is the published model
LATE = 3.0
MIN_KM = 1.5 * 1.609 / 1.25  # the survey sample's 1.5-mile cut, as a straight line (network distance taken as 1.25 times)


_TRACTS = []
LAND_USE = ""  # "": today's homes and jobs; "2046": PSRC's LUV-it growth to 2046 added (landuse.py)


def set_land_use(value):
    global LAND_USE
    LAND_USE = value


def tracts():
    if _TRACTS:
        names, feat = _TRACTS[0][0], _TRACTS[0][1].copy()
        if LAND_USE:
            import landuse
            feat = landuse.apply_feat(names, feat)
        return names, feat
    names, feat = bt.tract_features()
    tr = {r["tract"]: r for r in csv.DictReader(open(mc.TRACTS, newline="", encoding="utf-8")) if r["year"] == "2024"}
    pop = {r["tract"]: r for r in csv.DictReader(open(mc.POP, newline="", encoding="utf-8"))}
    feat["lat"] = [float(tr[t]["lat"]) for t in names]
    feat["lon"] = [float(tr[t]["lon"]) for t in names]
    feat["jobs"] = [float(tr[t]["jobs_held_by_any_wa_resident"].replace("<10", "5")) for t in names]
    feat["population"] = [float(pop[t]["population"]) if t in pop else 0.0 for t in names]
    _TRACTS.append((names, feat))
    return tracts()


def straight_km(feat):
    lat, lon = np.radians(feat.lat.to_numpy()), np.radians(feat.lon.to_numpy())
    dy = 6371 * (lat[:, None] - lat[None, :])
    dx = 6371 * (lon[:, None] - lon[None, :]) * np.cos(lat[:, None])
    return np.hypot(dx, dy)


_car = {}


def car_minutes(names, period):
    """Driving minutes between every pair of tracts in a part of the day (n x n)."""
    if "free" not in _car:
        n, pos = len(names), {t: k for k, t in enumerate(names)}
        t = pd.read_csv(mc.TIMES, dtype={"from_id": str, "to_id": str})
        t = t[t.from_id.isin(pos) & t.to_id.isin(pos)]
        o, d = t.from_id.map(pos).to_numpy(), t.to_id.map(pos).to_numpy()
        m = np.full((n, n), np.nan)
        m[o, d] = np.where(t.car_min.isna(), t.transit_min, t.car_min)
        oi, dj = np.divmod(np.arange(n * n), n)
        delay = mc.car_delay(names, oi, dj).reshape(n, n)
        _car["free"], _car["delay"] = m, delay
    return _car["free"] + (_car["delay"] if period in ("peak", "pm") else 0.0)


def transit(names, tag):
    """Transit trip attributes between every pair (n x n each) from raw/transit_skims<tag>.csv; ok where a trip has a boarding."""
    n, pos = len(names), {t: k for k, t in enumerate(names)}
    s = pd.read_csv(SKIMS / f"transit_skims{tag}.csv", dtype={"from_id": str, "to_id": str})
    s = s[(s.boardings >= 1) & s.from_id.isin(pos) & s.to_id.isin(pos)]
    o, d = s.from_id.map(pos).to_numpy(), s.to_id.map(pos).to_numpy()
    out = {"ok": np.zeros((n, n), bool)}
    out["ok"][o, d] = True
    for c in ("ride_min", "wait_min", "walk_min", "boardings", "mean_late_min"):
        m = np.zeros((n, n))
        m[o, d] = s[c].to_numpy()
        out[c] = m
    return out


JURISDICTIONS = HERE / "tract_jurisdictions.csv"  # jurisdictions.py
_JUR = {}


def jcol(group):
    """The term name of a jurisdiction group's dummy, as in jurisdiction_fit.py."""
    return "j_" + "".join(ch if ch.isalnum() else "_" for ch in group).lower()


def jurisdiction_dummies(names):
    """{term: 0/1 array over the given tracts} for every jurisdiction group but Seattle (the base)."""
    key = tuple(names)
    if key not in _JUR:
        j = pd.read_csv(JURISDICTIONS, dtype={"tract": str}).set_index("tract").jurisdiction_group.reindex([str(t) for t in names]).to_numpy()
        _JUR[key] = {jcol(g): (j == g).astype(float) for g in sorted(set(j[pd.notna(j)])) if g != "Seattle"}
    return _JUR[key]


def kept_jurisdictions(model):
    """The dummy terms jurisdiction_fit.py kept for "commute" or "non-commute" (adopted 2026-12-18)."""
    f = pd.read_csv(HERE / "jurisdiction_fit.csv")
    k = f[(f.kept.astype(str) == "True") & f.model.str.startswith(model + " (")]
    return [jcol(g) for g in k.jurisdiction]


def add_commute_jurisdictions(d, terms):
    """The home tract's jurisdiction dummies on every commute pair of d (and for its park-and-ride option)."""
    dummies = jurisdiction_dummies([str(t) for t in d["names"]])
    for t in terms:
        d[t] = d["pnr_" + t] = dummies[t][d["oi"]]


def nc_params():
    with open(HERE / f"noncommute_mode_parameters{SUFFIX}.csv", newline="", encoding="utf-8") as f:
        return {r["term"]: float(r["coefficient"]) for r in csv.DictReader(f)}


def household_means():
    """Adults and income group of households in each vehicle group (survey 2023, household weights): the non-commute mode model's
    household terms at the group's average."""
    h = pd.read_csv(LIB / "datasets" / "psrc-household-travel-survey" / "raw" / "households.csv")
    h = h[h.survey_year == 2023].copy()
    first = lambda s: int(str(s).split()[0]) if str(s).split() and str(s).split()[0].isdigit() else 0
    v = h.vehicle_count.map(first)
    h["group"] = np.where(v == 0, "none", np.where(v == 1, "one", "two_or_more"))
    h["adults"] = h.numadults.map(first).clip(1, 4)
    h["inc"] = h.hhincome_broad.map(bt.INCOME)
    out = {}
    for g, x in h.groupby("group"):
        w = x.hh_weight.fillna(0)
        known = x.inc.notna()
        out[g] = {"adults": float((w * x.adults).sum() / w.sum()),
                  "income_group": float((w[known] * x.inc[known]).sum() / w[known].sum())}
    return out


def nc_utility(b, feat, car, tr, period, group, purpose, hh):
    """Transit-against-car utility of a non-commute trip for every pair (n x n); -inf where there is no transit trip."""
    V = (b["constant"] + b["ln_ride"] * np.log(np.maximum(tr["ride_min"] + LATE * tr["mean_late_min"], 1.0))
         + b["ln_car"] * np.log(np.maximum(car, 1.0))
         + (b["wait_peak"] if period in ("peak", "pm") else b["wait_other"]) * tr["wait_min"]
         + b["walk_min"] * tr["walk_min"] + b["boardings"] * tr["boardings"]
         + (b["ln_job_density_dest"] * feat.ln_job_density.to_numpy() + b["ln_dist_downtown_dest"] * feat.ln_dist_downtown.to_numpy()
            + b["ln_jobs_in_tract_dest"] * feat.ln_jobs_in_tract.to_numpy())[None, :]
         + b["ln_pop_density_orig"] * feat.ln_pop_density.to_numpy()[:, None])
    V = V + {"none": b["no_vehicle"], "one": b["one_vehicle"], "two_or_more": 0.0}[group]
    V = V + b["adults"] * hh[group]["adults"] + b["income_group"] * hh[group]["income_group"] + b["w2023"]
    V = V + (b[period] if period in b else 0.0) + (b[f"p_{purpose}"] if f"p_{purpose}" in b else 0.0)
    jt = [k for k in b if k.startswith("j_")]
    if jt:  # the origin tract's jurisdiction
        dummies = jurisdiction_dummies(tracts()[0])
        V = V + sum(b[k] * dummies[k] for k in jt)[:, None]
    return np.where(tr["ok"] & np.isfinite(car), V, -np.inf)


def nc_logsum(b, car, V):
    """Log-sum of car and transit, with car's utility -b_car ln(driving minutes) (the model's driving term, carried by car)."""
    return -b["ln_car"] * np.log(np.maximum(np.nan_to_num(car, nan=999.0), 1.0)) + np.logaddexp(0.0, V)
