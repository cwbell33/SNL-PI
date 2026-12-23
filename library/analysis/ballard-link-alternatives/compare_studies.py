"""Ballard Link's benefits against costs in the yearly accounting Severen (2023) uses for Los Angeles Metro Rail.

Run from the repository folder, after roi_2046.py --land-use=2046 --against=base_split:

    python library/analysis/ballard-link-alternatives/compare_studies.py

Severen compares one year's benefit, once the system runs, with a yearly cost: capital turned into a yearly payment (a 30-year
loan at 6%, his high case, or 2.5% for ever, his low case) plus the yearly operating subsidy. roi.py instead discounts every
year to today at 7%, with construction from 2032 and benefits only from 2042. Here each Ballard Link case's weekday hours
(riders' and drivers', on the 2046 network with 2046 homes and jobs, against the base with trains split by demand) are turned
into a yearly benefit as in roi.py (250 weekdays, $27.68 an hour) and set against the capital midpoint in each yearly
accounting, plus $125 million a year to run (gross, not net of fares; Severen nets fares out). Writes comparison_with_studies.csv.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
VALUE, DAYS, OPERATING = 27.68, 250, 125e6
ACCOUNTING = {"7% over 30 years (roi.py's rate)": (0.07, 30), "6% over 30 years (Severen's high cost)": (0.06, 30),
              "2.5% for ever (Severen's low cost)": (0.025, None)}


def yearly(rate, years):
    return rate if years is None else rate / (1 - (1 + rate) ** -years)


def main():
    r = pd.read_csv(HERE / "roi_2046_lu46_vs_base_split.csv")
    r = r[(r.setting == "main") & ~r.capital_billion.str.startswith("TODO")]
    rows = []
    for _, c in r.iterrows():
        lo, hi = (float(x) for x in c.capital_billion.split(" to "))
        capital = (lo + hi) / 2 * 1e9
        benefit = (c.transit_riders_hours_per_weekday + c.drivers_hours_per_weekday) * DAYS * VALUE
        for label, (rate, years) in ACCOUNTING.items():
            cost = capital * yearly(rate, years) + OPERATING
            rows.append({"case": c.case, "accounting": label, "capital_billion": round(capital / 1e9, 2),
                         "benefit_per_year_million": round(benefit / 1e6, 1), "cost_per_year_million": round(cost / 1e6, 1),
                         "benefit_to_cost": round(benefit / cost, 3)})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "comparison_with_studies.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 200)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
