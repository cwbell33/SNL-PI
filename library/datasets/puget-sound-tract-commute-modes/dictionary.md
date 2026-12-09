# Data dictionary: commute modes by tract

ACS 5-year estimates for 2020-2024, table B08301 (Means of Transportation to Work), for the 863 census tracts in King, Pierce and Snohomish counties. Universe: workers 16 years and over, by where they live.

## commute_modes.csv

Long format: one row per tract and variable (863 × 21 = 18,123 rows).

| Column | Meaning | Units |
| --- | --- | --- |
| acs_period | ACS 5-year period | years |
| tract | 11-digit tract GEOID | GEOID |
| county | King, Pierce or Snohomish | name |
| variable | Census variable, B08301_001 (total) to B08301_021 | code |
| mode | Plain label for the variable (see below) | text |
| workers | Estimated workers. Estimates of 1 to 9 are shown as `<10` (data policy); exact values are in raw/commute_modes_full.csv, written by fetch.py | workers |
| margin_of_error | 90% margin of error, as delivered by the Census Bureau (special negative codes where none can be computed) | workers |

**Variables.** Subtotals and their parts are both listed, so don't add every row.

| Code | Mode | Part of |
| --- | --- | --- |
| B08301_001 | Total | |
| B08301_002 | Car, truck, or van | 001 |
| B08301_003 | Drove alone | 002 |
| B08301_004 | Carpooled | 002 |
| B08301_005 to _009 | In a 2-, 3-, 4-, 5- or 6-, 7-or-more-person carpool | 004 |
| B08301_010 | Public transportation (excluding taxicab) | 001 |
| B08301_011 to _015 | Bus; subway or elevated rail; long-distance train or commuter rail; light rail, streetcar or trolley; ferryboat | 010 |
| B08301_016 | Taxi or ride-hailing services | 001 |
| B08301_017 | Motorcycle | 001 |
| B08301_018 | Bicycle | 001 |
| B08301_019 | Walked | 001 |
| B08301_020 | Other means | 001 |
| B08301_021 | Worked from home | 001 |

## commute_modes_region.csv

The three counties together: one row per variable, with exact sums and each one's share of all workers. Margins of error are not summed.

## Notes

- 607 tract-variable rows show `<10` in the committed file.
- Three tracts have no estimated workers: the water-only tracts 53033990100, 53061990002 and 53061990100.
- Vehicles per worker, as the commute road map uses them: drove alone + 2-person carpoolers / 2 + 3-person / 3 + 4-person / 4 + 5-or-6-person / 5.5 + 7-or-more / 7 + taxi or ride-hailing + motorcycle, divided by all workers. Across the three counties that is 0.62; by tract it ranges from 0.08 to 0.89. The 5.5 and 7 are assumptions.
