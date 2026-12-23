"""Mode choice for trips other than commuting, refitted on the same vehicle groups as the car-ownership and commute models.

Run from the repository folder, after the non-commute model's build_trips.py:

    python library/analysis/puget-sound-full-day-model/noncommute_mode.py

The sample, data and logit are the non-commute model's (library/analysis/puget-sound-noncommute-mode-choice; car against transit
for weekday survey trips over 1.5 miles, on the transit network of the trip's part of the day). Changes:
- the household's vehicles enter as the same three groups as the car-ownership model (none, one, two or more; constants for
  none and one), with the number of adults, in place of "no vehicle" and "vehicles per adult";
- waiting is split into the morning and afternoon peaks and other times, as the non-commute model found it should be.
Writes noncommute_mode_parameters.csv and noncommute_mode_fit.csv (against the non-commute model's main specification).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
NC = HERE.parents[0] / "puget-sound-noncommute-mode-choice"
sys.path.insert(0, str(NC))
import fit_noncommute as fn  # noqa: E402
sys.path.insert(0, str(HERE))
import core  # noqa: E402

JUR = core.kept_jurisdictions("non-commute")  # origin-tract jurisdiction dummies (jurisdiction_fit.py; adopted 2026-12-18)

TIME = ["ln_ride", "ln_car", "wait_peak", "wait_other", "walk_min", "boardings"]
HOUSEHOLD = ["no_vehicle", "one_vehicle", "adults", "income_group", "income_missing"]
SUFFIX = ""  # output files of a model variant (jurisdiction_variant.py sets "_j")
COLS = TIME + fn.DEST + ["ln_pop_density_orig"] + HOUSEHOLD + fn.PERIOD_DUMMIES + fn.PUR + fn.WAVE + JUR


def prepare():
    t = fn.prepare()
    t["no_vehicle"] = (t.hh_vehicles == 0).astype(float)
    t["one_vehicle"] = (t.hh_vehicles == 1).astype(float)
    t["adults"] = t.hh_adults.fillna(1).clip(1, 4)
    dummies = core.jurisdiction_dummies(sorted(set(t.origin_tract_2020)))
    pos = {tr: i for i, tr in enumerate(sorted(set(t.origin_tract_2020)))}
    for k in JUR:
        t[k] = dummies[k][t.origin_tract_2020.map(pos).to_numpy()]
    return t


def main():
    t = prepare()
    m = fn.fit(t, COLS, "vehicle groups, waiting split")
    old_cols = fn.BASE + fn.DEST + ["ln_pop_density_orig"] + fn.HH + fn.PERIOD_DUMMIES + fn.PUR + fn.WAVE
    m0 = fn.fit(t, old_cols, "non-commute model's main specification")
    rows = fn.rows_of(m)
    with open(HERE / f"noncommute_mode_parameters{SUFFIX}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    fit = [{"model": x["name"], "trips": x["n"], "transit_trips": x["transit"], "log_likelihood": round(x["ll"], 1),
            "parameters": len(x["terms"]), "mcfadden_r2": round(1 - x["ll"] / x["ll0"], 4)} for x in (m, m0)]
    with open(HERE / f"noncommute_mode_fit{SUFFIX}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fit[0]), lineterminator="\n"); w.writeheader(); w.writerows(fit)
    for r in rows:
        if r["term"] in ["constant"] + TIME + HOUSEHOLD:
            print(r)
    print(fit)


if __name__ == "__main__":
    main()
