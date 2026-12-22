"""Turn the commute data into what diversion.py needs (step 2; after network.py). About a minute.

    python library/analysis/i5-i90-toll-diversion/commuters.py

For every observed commute between tracts (LODES 2024): commuters, and the shares who drive, take transit (the commute
mode-choice model) or do neither (work at home, ride along, walk). For every home tract: when people leave (ACS), as a mix
of ideal departure times that reproduces the ACS half hours exactly under the departure-time preferences below.
Writes raw/commuters.npz.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
LIB = HERE.parent.parent
sys.path.insert(0, str(LIB / "maps" / "puget-sound-commute-road-volumes"))
sys.path.insert(0, str(LIB / "analysis" / "puget-sound-commute-mode-choice"))
import equilibrium as eq  # noqa: E402
import log_model as lm  # noqa: E402
import mode_choice as mc  # noqa: E402

B_EARLY, B_LATE = 4.428, 5.924  # utility per hour early or late: Cook and Li (2025), Table A.2
# Departure slots: name, start and end in minutes after midnight, ACS B08302 variables. Traffic is modelled in the middle
# eight; before 5 and after 10 a.m. are choices with no toll and no congestion.
SLOTS = [("before 5:00", 240, 300, ("002",)), ("5:00-6:00", 300, 360, ("003", "004")), ("6:00-6:30", 360, 390, ("005",)),
         ("6:30-7:00", 390, 420, ("006",)), ("7:00-7:30", 420, 450, ("007",)), ("7:30-8:00", 450, 480, ("008",)),
         ("8:00-8:30", 480, 510, ("009",)), ("8:30-9:00", 510, 540, ("010",)), ("9:00-10:00", 540, 600, ("011",)),
         ("after 10:00", 600, 660, ("012",))]
IDEAL = np.arange(225.0, 690.0, 15.0)


def penalties():
    """Utility lost by leaving in each slot, for each ideal departure time (averaged over the minutes of the slot)."""
    S = np.zeros((len(IDEAL), len(SLOTS)))
    late = np.zeros_like(S)  # share of the slot after the ideal time
    for k, (_, a, b, _) in enumerate(SLOTS):
        m = np.arange(a + 2.5, b, 5.0)
        gap = m[None, :] - IDEAL[:, None]
        S[:, k] = -np.log(np.exp(-(np.maximum(gap, 0) * B_LATE + np.maximum(-gap, 0) * B_EARLY) / 60).sum(1) * 5)
        late[:, k] = 1 / (1 + np.exp(-gap.mean(1) / 7.5))
    return S, late


def main():
    d = mc_load()
    names = d["names"]
    rows = list(csv.DictReader(open(mc.HERE / "log_model_parameters.csv", newline="", encoding="utf-8")))
    th = np.array([float(r["coefficient"]) for r in rows])
    X, ok = lm.design(d, [r["term"] for r in rows][1:])
    p = mc.pair_prob(th, X, ok, 0.0)
    n = len(names)
    motor = np.divide(d["car_n"] + d["transit_n"], d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    modes = defaultdict(dict)
    for r in eq.read(eq.MODES):
        modes[r["tract"]][r["variable"]] = int(r["workers"])
    veh = np.array([sum(modes[t].get(v, 0) * k for v, k in eq.VEHICLES_PER_WORKER.items()) for t in names])
    vpw = np.where(d["workers"] > 0, veh / np.maximum(d["workers"], 1), veh.sum() / d["workers"].sum())
    w, oi = d["w"].astype(float), d["oi"]
    mean_drive = np.bincount(oi, w * (1 - p), n) / np.maximum(np.bincount(oi, w, n), 1)
    car = np.minimum(vpw[oi] * (1 - p) / mean_drive[oi], 0.95)  # vehicles per commuter: fewer where transit is good
    transit = motor[oi] * p
    other = np.maximum(1 - car - transit, 0.02)

    dep = defaultdict(dict)
    for r in eq.read(eq.DEPARTURES):
        dep[r["tract"]][r["variable"][-3:]] = int(r["workers"])
    count = np.array([[sum(dep[t].get(v, 0) for v in s[3]) for s in SLOTS] for t in names], float)
    count[:, 0] *= 0.5  # half of those leaving midnight to 5 a.m. are taken to leave after 4 (our assumption)
    total = np.array([dep[t].get("001", 0) for t in names], float)
    region = count.sum(0) / total.sum()
    share = np.where(total[:, None] > 0, count / np.maximum(total, 1)[:, None], region)
    share = 0.98 * share + 0.02 * region  # no slot is quite empty
    S, late = penalties()
    P0 = np.exp(-S)
    P0 /= P0.sum(1, keepdims=True)  # chance of each slot given the ideal time
    mix = np.full((n, len(IDEAL)), 1 / len(IDEAL)) * share.sum(1)[:, None]
    for _ in range(4000):  # expectation-maximisation
        mix *= (share / np.maximum(mix @ P0, 1e-12)) @ P0.T
    # what the mix misses is spread back over the slots, so today's departures are matched exactly
    joint = mix[:, :, None] * P0[None]
    joint *= (share / joint.sum(1))[:, None, :]
    print("Largest correction to a slot after fitting the mix:", np.abs(mix @ P0 - share).max().round(4))
    print(f"{w.sum():,.0f} commuters between tracts; {(w * car).sum():,.0f} cars, {(w * transit).sum():,.0f} transit riders; "
          f"cars leaving 5-10 a.m. {(w * car * share[oi, 1:9].sum(1)).sum():,.0f}")
    np.savez_compressed(HERE / "raw" / "commuters.npz", tracts=np.array(names), oi=oi, dj=d["dj"], workers=w, car=car, transit=transit,
                        other=other, joint=joint.astype(np.float32), late=late)


def mc_load():
    mc.SKIMS = mc.SKIMS.with_name("transit_skims_alld.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name("pnr_skims_alld.csv")
    return mc.load()


if __name__ == "__main__":
    main()
