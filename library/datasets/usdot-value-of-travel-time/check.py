"""Re-check value_of_travel_time.csv. Standard library only; run from anywhere:

    python library/datasets/usdot-value-of-travel-time/check.py

The table was typed in by eye from Table A-2 on PDF page 41 of 63 of USDOT's "Benefit Cost Analysis Guidance, 2025
Update (Final)" (https://www.transportation.gov/sites/dot.gov/files/2024-11/Benefit%20Cost%20Analysis%20Guidance%202025%20Update%20%28Final%29.pdf).
That server refuses automated downloads, so this script cannot fetch the PDF. It checks the table's own arithmetic instead:
the all-purposes value should be the 88.2% / 11.8% weighted average of the personal and business values (footnote 2 of the
table), and prints the values so that a person can compare them with the PDF.
"""
import csv
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).parent / "value_of_travel_time.csv", newline="", encoding="utf-8")))
v = {(r["category"], r["subcategory"]): float(r["dollars_per_person_hour_2023"]) for r in rows}
personal, business = v[("General travel time", "Personal")], v[("General travel time", "Business")]
allp = v[("General travel time", "All purposes")]
calc = 0.882 * personal + 0.118 * business
print(f"All purposes: table {allp:.2f}, weighted average of personal and business {calc:.2f}")
assert abs(calc - allp) < 0.1, "all-purposes value does not match the weighted average"
wait = next(x for (c, s), x in v.items() if c.startswith("Walking"))
print(f"Waiting and transfer time is {wait / personal:.2f} times the personal value")
print(f"{len(rows)} rows. Compare by eye with Table A-2 on PDF page 41 of the guidance.")
