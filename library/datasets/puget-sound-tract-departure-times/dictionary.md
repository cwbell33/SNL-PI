# Data dictionary: departure times by tract

ACS 5-year estimates for 2020-2024, table B08302 (Time of Departure to Go to Work), for the 863 census tracts in King, Pierce and Snohomish counties. Universe: workers 16 years and over who did not work from home.

## departure_times.csv

Long format: one row per tract and variable (863 × 15 = 12,945 rows).

| Column | Meaning | Units |
| --- | --- | --- |
| acs_period | ACS 5-year period | years |
| tract | 11-digit tract GEOID | GEOID |
| county | King, Pierce or Snohomish | name |
| variable | Census variable: B08302_001 is the total, _002 to _015 the departure bands | code |
| band | Departure band, for example `7:00 a.m. to 7:29 a.m.`; `Total` for B08302_001 | text |
| start_min, end_min | Start and end of the band in minutes after midnight (end not included); 0 and 1440 for the total | minutes |
| workers | Estimated workers. Estimates of 1 to 9 are shown as `<10` (data policy); exact values are in raw/departure_times_full.csv, written by fetch.py | workers |
| margin_of_error | 90% margin of error, as delivered by the Census Bureau (special negative codes where none can be computed) | workers |

## departure_times_region.csv

The three counties together, one row per variable, with exact sums and each band's share of the total. Margins of error are not summed.

| Column | Meaning |
| --- | --- |
| acs_period, variable, band, start_min, end_min | As above |
| workers | Sum of tract estimates |
| share_of_total | workers / total workers |

## Notes

- Bands: 12:00-4:59 a.m.; half-hour bands from 5:00 to 8:59 a.m.; hourly bands 9:00 to 11:59 a.m.; 12:00-3:59 p.m.; 4:00-11:59 p.m.
- Tract totals sum to 1,600,370 workers.
- 227 tract-band rows show `<10` in the committed file.
