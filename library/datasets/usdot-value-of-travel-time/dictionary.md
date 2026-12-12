# Data dictionary: value_of_travel_time.csv

USDOT's recommended hourly values of travel time savings, Table A-2 of the Benefit-Cost Analysis Guidance, 2025 update (PDF page 41 of 63). Typed in by eye from the PDF; 8 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| category | Group in the table: general travel time; walking, cycling, waiting, standing and transfer time; commercial vehicle operators | text |
| subcategory | Row within the group (blank where the group is one row) | text |
| dollars_per_person_hour_2023 | Recommended value of one hour saved | 2023 dollars per person-hour |
| note | The table's footnotes, in short | text |

- **Base year:** 2023 dollars. Values are reissued each year; this file is the 2025 update (released November 2024). Newer editions may exist (`TODO` check).
- **Personal travel** includes commuting (footnote 3: business travel does not include commuting, which is valued at the personal rate). The personal value is for local travel; the guidance gives $27.10 for long-distance intercity personal travel (footnote 1), not in the file.
- **Walking, waiting and transfer time** is $38.80, exactly twice the personal value, "only when actions affect those elements of travel time" (footnote 4).
- **Commercial vehicle operators** are the value of the driver's or operator's time, not passengers' or freight.
- **Cross-check:** the all-purposes value is the weighted average of personal and business with 88.2% personal and 11.8% business (footnote 2): that gives $21.06, against $21.10 in the table (the guidance's own rounding).
- **Source of the figures:** USDOT's 2016 guidance, "Revised Departmental Guidance on Valuation of Travel Time in Economic Analysis", updated for income and inflation; the table cites it. Not read by us beyond its web page.
