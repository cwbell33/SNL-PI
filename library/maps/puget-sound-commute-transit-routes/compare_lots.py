"""Compare the commuters the model sends to each park-and-ride lot with the cars PSRC counted there in 2025.

Needs numpy and scipy. Run from the repository folder, after transit_assign.py --demand (which writes
pnr_lot_use<tag>.csv) and the PSRC park-and-ride dataset's fetch.py:

    python library/maps/puget-sound-commute-transit-routes/compare_lots.py _mode_choice

The two measure different things. The model counts commuters between tracts in King, Pierce and
Snohomish who drive to a lot, at 2020-2024 Census commuting rates. PSRC counts parked cars on a
weekday in 2025, whatever the trip and wherever the driver lives. So the check is mainly whether the
model puts riders at the right lots, and roughly how many.

PSRC's terms of reuse are not yet confirmed, so the lot-by-lot comparison is written to raw/ (not
committed) and only the summary is written next to this file:
- lot_use_fit<tag>.csv: lots, totals, correlations, and lots where modelled commuters exceed spaces.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr

HERE = Path(__file__).parent
RAW = HERE / "raw"
LOTS = HERE.parent.parent / "datasets" / "psrc-park-and-ride-lots" / "raw" / "park_and_ride_lots.csv"
LOT_YEAR = "2025"


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "_mode_choice"
    with open(LOTS, encoding="utf-8") as f:
        psrc = {r["prasset_id"]: r for r in csv.DictReader(f) if r["data_year"] == LOT_YEAR}
    with open(HERE / f"pnr_lot_use{tag}.csv", encoding="utf-8") as f:
        model = list(csv.DictReader(f))
    rows = []
    for r in model:
        p = psrc.get(r["prasset_id"], {})
        rows.append({"prasset_id": r["prasset_id"], "lot_name": r["lot_name"], "city": r["city"],
                     "capacity": num(p.get("capacity")), "cars_parked": num(p.get("occupancy")),
                     "modelled": float(r["modelled_park_and_ride_commuters"])})
    RAW.mkdir(exist_ok=True)
    with open(RAW / f"lot_use_comparison{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    cap = np.array([r["capacity"] for r in rows])
    car = np.array([r["cars_parked"] for r in rows])
    mod = np.array([r["modelled"] for r in rows])
    counted = np.isfinite(car)
    m, c = mod[counted], car[counted]
    over = np.isfinite(cap) & (mod > cap)
    top = 20
    top_model = set(np.argsort(-np.where(counted, mod, -1))[:top])
    top_psrc = set(np.argsort(-np.where(counted, car, -1))[:top])
    fit = [
        ("lots in the model", len(rows)),
        ("lots with a 2025 PSRC count", int(counted.sum())),
        ("modelled park-and-ride commuters, those lots", round(m.sum())),
        ("cars parked, PSRC 2025, those lots", round(c.sum())),
        ("modelled / parked", f"{m.sum() / c.sum():.2f}"),
        ("Pearson correlation, by lot", f"{pearsonr(m, c)[0]:.3f}"),
        ("Spearman rank correlation, by lot", f"{spearmanr(m, c)[0]:.3f}"),
        ("lots the model leaves empty (under 5 commuters)", int((m < 5).sum())),
        ("of which PSRC counted 100 or more cars", int(((m < 5) & (c >= 100)).sum())),
        (f"lots in both top {top}", len(top_model & top_psrc)),
        ("lots where modelled commuters exceed spaces", int(over.sum())),
        ("modelled commuters above spaces at those lots", round((mod - cap)[over].sum())),
    ]
    with open(HERE / f"lot_use_fit{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["measure", "value"])
        w.writerows(fit)
    for k, v in fit:
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
