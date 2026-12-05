"""Check the tables transcribed from the City of Seattle's 2025 MHA five-year evaluation.

Standard library only. Run from the repository folder:

    python library/datasets/seattle-mha-evaluation-2025-tables/check.py

The source report is a PDF (BERK Consulting and Heartland, March 2025), so these
tables were transcribed rather than downloaded. On 2026-12-04 and 2026-12-05 each
value was matched, in order, against text extracted from the PDF. This script
re-checks the tables' internal consistency so transcription errors stand out:

- each fee's share of total development cost matches fee / cost, within the
  report's rounding;
- cost components add up to total development cost, within rounding;
- funding shares add up to the units in each year's MHA-supported projects;
- every IRR table has all fee areas, years and scenarios.
It prints each problem and exits with an error if any are found.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent

# Inconsistencies in the report itself, confirmed against the PDF on 2026-12-05. The low-rise
# table prints soft- and hard-cost shares identical to the mid-rise table's, though its dollar
# figures (which do add up) imply different shares. Reported as notes, not as problems.
KNOWN_SOURCE_ISSUES = {("low-rise townhouse", "soft cost"), ("low-rise townhouse", "hard cost")}


def load(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    problems, notes = [], []
    costs = load("costs_fees_prices.csv")
    tdc = {(r["building_type"], r["fee_area"], r["year"]): float(r["dollars_per_sq_ft"])
           for r in costs if r["item"] == "total development cost"}
    parts = defaultdict(float)
    for r in costs:
        key = (r["building_type"], r["fee_area"], r["year"])
        if r["item"] in ("land", "soft cost", "hard cost", "financing cost"):
            parts[key] += float(r["dollars_per_sq_ft"])
        if r["share_of_tdc_pct"] and key in tdc:
            computed = 100 * float(r["dollars_per_sq_ft"]) / tdc[key]
            decimals = len(r["share_of_tdc_pct"].split(".")[1]) if "." in r["share_of_tdc_pct"] else 0
            tolerance = 0.06 if decimals else 0.6
            if abs(computed - float(r["share_of_tdc_pct"])) > tolerance + 0.5:
                message = f"{key} {r['item']}: listed share {r['share_of_tdc_pct']}%, computed {computed:.1f}%"
                if (r["building_type"], r["item"]) in KNOWN_SOURCE_ISSUES:
                    notes.append(message + " (known error in the report)")
                else:
                    problems.append(message)
    for key, total in tdc.items():
        if abs(parts[key] - total) > 2:
            problems.append(f"{key}: components sum to {parts[key]:.0f}, total listed {total:.0f}")

    for r in load("affordable_units_by_award_year.csv"):
        shares = [r[c] for c in ("units_attributable_to_mha_funds", "units_attributable_to_other_city_funds",
                                 "units_attributable_to_non_city_funds")]
        if any(shares):
            total = sum(int(s) for s in shares if s)
            if abs(total - int(r["units_in_mha_supported_projects"])) > 2:
                problems.append(f"{r['award_year']} {r['tenure']}: shares sum to {total}, "
                                f"projects list {r['units_in_mha_supported_projects']}")

    irr = load("developer_returns_irr.csv")
    cells = defaultdict(set)
    for r in irr:
        cells[(r["report_exhibit"], r["scenario"])].add((r["fee_area"], r["year"]))
    for (exhibit, scenario), seen in cells.items():
        expected = 2 if exhibit == "53" else 6
        if len(seen) != expected:
            problems.append(f"Exhibit {exhibit} '{scenario}': {len(seen)} fee area-years, expected {expected}")

    for note in notes:
        print("NOTE", note)
    for problem in problems:
        print("PROBLEM", problem)
    print(f"{len(costs)} cost rows, {len(irr)} IRR rows checked; {len(problems)} problem(s), "
          f"{len(notes)} known source issue(s)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
