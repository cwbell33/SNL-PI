"""Re-check the typed-in project table against the report's own summary figures.

Standard library only. Run from the repository folder:

    python library/datasets/wa-lihtc-project-costs-fy2025/check.py

It recomputes the medians the report prints on pages 7 and 9 from projects.csv.
"""
import csv
import sys
from pathlib import Path
from statistics import median

ROWS = list(csv.DictReader((Path(__file__).parent / "projects.csv").open(encoding="utf-8")))
# label: (filter, median cost per unit, median cost per residential square foot) as printed
PRINTED = {
    "all projects": (lambda r: True, 406303, 448),
    "all new construction": (lambda r: r["construction"] == "new", 413776, 451),
    "all acquisition/rehab": (lambda r: r["construction"] != "new", 307625, 368),
    "King, new": (lambda r: r["construction"] == "new" and r["county"] == "King", 404287, 488),
    "Seattle, new": (lambda r: r["construction"] == "new" and r["city"] == "Seattle", 391931, 488),
}


def main():
    problems = []
    if len(ROWS) != 36 or abs(median(int(r["total_units"]) for r in ROWS) - 105) > 0.5:
        problems.append("project count or median units differ from page 7 (36 projects, 105 units)")
    for label, (keep, unit, foot) in PRINTED.items():
        chosen = [r for r in ROWS if keep(r)]
        got_unit = median(int(r["cost_per_unit"]) for r in chosen)
        got_foot = median(int(r["cost_per_residential_sq_ft"]) for r in chosen)
        print(f"{label}: {len(chosen)} projects, ${got_unit:,.0f} a unit (printed ${unit:,}), "
              f"${got_foot:,.1f} a sq ft (printed ${foot})")
        if abs(got_unit - unit) > 1 or abs(got_foot - foot) > 1:
            problems.append(label)
    sys.exit("Differences: " + "; ".join(problems) if problems else 0)


if __name__ == "__main__":
    main()
