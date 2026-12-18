"""How much delay a new transit commuter takes off the other drivers: the commute model's pairs against the road model's marginal external delay.

Run from the repository folder, after log_time_fit.py final, `transit_assign.py --skims --tag _alld` and
`equilibrium.py --skims-only --external` (maps/puget-sound-commute-road-volumes):

    python library/analysis/puget-sound-commute-mode-choice/commute_externality.py

For every observed commute between tracts (LODES) the commute model gives the chance p of transit. A commuter who newly takes transit takes
peak-hour cars off the road: the home tract's peak-hour vehicles per worker (equilibrium.car_trip_rates: vehicles per worker times the share
leaving 7:00-7:59 a.m.). Each such vehicle trip was slowing every other vehicle on its fastest route by the road model's external delay for
that tract pair (minutes, summed over all other vehicles, commuters and background traffic). A new rider is weighted p(1 - p), the pairs where a
shift in utility moves the most commuters. So, per new transit commuter:
    peak-hour vehicles removed = sum(w x rate) / sum(w),    delay saved for the others (minutes) = sum(w x rate x external delay) / sum(w),
with w = commuters x p (1 - p). Also the response to waiting: the share by which transit commuters rise per minute of waiting saved
(sum(w) / sum(commuters x p)). Writes commute_externality.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
ROAD = ROOT / "library" / "maps" / "puget-sound-commute-road-volumes"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROAD))
import equilibrium as eq  # noqa: E402
import log_model as lm  # noqa: E402
import mode_choice as mc  # noqa: E402


def main():
    rows = list(csv.DictReader(open(HERE / "log_model_parameters.csv", newline="", encoding="utf-8")))
    names_t, th = [r["term"] for r in rows], np.array([float(r["coefficient"]) for r in rows])
    mc.SKIMS = mc.SKIMS.with_name("transit_skims_alld.csv")
    mc.PNR_SKIMS = mc.PNR_SKIMS.with_name("pnr_skims_alld.csv")
    d = mc.load()
    X, ok = lm.design(d, names_t[1:])
    p = mc.pair_prob(th, X, ok, 0.0)
    n = len(d["names"])
    weight = d["car_n"] + d["transit_n"]
    motor = np.divide(weight, d["workers"], out=np.zeros(n), where=d["workers"] > 0)
    people = d["w"] * motor[d["oi"]]
    rate = eq.car_trip_rates(d["names"])
    rates = np.array([rate[t] for t in d["names"]])[d["oi"]]
    z = np.load(ROAD / "raw" / "external_delay.npz", allow_pickle=True)
    assert z["tracts"].tolist() == list(d["names"]), "the road model's tracts must be the mode-choice model's"
    ext = z["external_min"][d["oi"], d["dj"]]
    good = np.isfinite(ext) & (people > 0) & (p > 0) & (p < 1)
    w = np.where(good, people * p * (1 - p), 0.0)
    veh = float((w * rates).sum() / w.sum())
    k = float((w * rates * np.nan_to_num(ext)).sum() / w.sum())
    car_w = np.where(good, people * (1 - p) * rates, 0.0)
    mean_ext_car = float((car_w * np.nan_to_num(ext)).sum() / car_w.sum())
    f_semi = float(w.sum() / np.where(good, people * p, 0.0).sum())
    dep = {r["variable"]: float(r["share_of_total"]) for r in csv.DictReader(open(ROOT / "library" / "datasets" / "puget-sound-tract-departure-times" /
                                                                                  "departure_times_region.csv", newline="", encoding="utf-8"))}
    hour_share = dep["B08302_007"] + dep["B08302_008"]  # the region's workers leaving 7:00-7:59 a.m.: the rate above already includes this share
    out = [{"measure": "peak_hour_vehicles_removed_per_new_transit_commuter", "value": round(veh, 4)},
           {"measure": "delay_saved_min_per_new_transit_commuter", "value": round(k, 3)},
           {"measure": "external_delay_min_per_peak_hour_vehicle_new_riders", "value": round(k / veh, 2)},
           {"measure": "external_delay_min_per_peak_hour_car_trip_all_car_commuters", "value": round(mean_ext_car, 2)},
           {"measure": "delay_saved_min_per_new_transit_commuter_leaving_7_to_8", "value": round(k / hour_share, 3)},
           {"measure": "mean_one_minus_p_on_transit_commuters", "value": round(f_semi, 4)},
           {"measure": "pairs_used", "value": int(good.sum())}]
    with open(HERE / "commute_externality.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["measure", "value"], lineterminator="\n")
        wr.writeheader()
        wr.writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
