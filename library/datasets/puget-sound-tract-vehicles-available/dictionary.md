# Data dictionary: vehicles_available.csv

One row per census tract (2020 boundaries), King, Pierce and Snohomish counties. Counts are ACS 5-year estimates for 2020-2024; "<10" stands for an estimate of 1 to 9 (exact values in raw/vehicles_available_full.csv, not committed). Empty: the Census Bureau published no estimate.

| Column | Meaning |
| --- | --- |
| acs_period | 2020-2024 |
| tract | 11-digit tract code |
| county | King, Pierce or Snohomish |
| households | Occupied housing units (B25044_001) |
| households_0_vehicles, _1_, _2_, _3plus_vehicles | Households with no vehicle available, one, two, three or more (owners and renters added: B25044_003+010, 004+011, 005+012, 006 to 008 + 013 to 015) |
| workers | Workers 16 and over (B08141_001) |
| workers_0_vehicles ... workers_3plus_vehicles | Workers by the vehicles available in their household (B08141_002 to 005) |
| drove_alone_*, carpooled_*, transit_*, walked_*, other_*, home_* | Workers by means of transportation to work (drove alone; carpooled; public transportation; walked; taxi or ride-hailing, motorcycle, bicycle or other; worked from home) and vehicles available: 0, 1, 2, 3plus (B08141_007 to 010, 012 to 015, 017 to 020, 022 to 025, 027 to 030, 032 to 035) |

Quirks: in B08141, "public transportation" excludes taxicab; ride-hailing is in "other". The groups of B25044 add up exactly to the total (fetch.py checks this); the B08141 groups are as published.
