---
title: Households and commuters by vehicles available, by census tract, King, Pierce and Snohomish counties (ACS 2020-2024)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: Public domain (U.S. government work)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-18
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

For each of the 863 census tracts in King, Pierce and Snohomish counties ([vehicles_available.csv](vehicles_available.csv)), from the American Community Survey 5-year estimates for 2020-2024:
- households by the number of vehicles available (table B25044; owners and renters added together);
- workers 16 and over by means of transportation to work and the vehicles available in their household (table B08141).

Across the three counties, 1,608,596 households:

| Vehicles available | Share of households | Workers | Transit share of car and transit commuters |
| --- | --- | --- | --- |
| None | 8.7% | 103,588 | 47.6% |
| One | 33.1% | 488,271 | 12.1% |
| Two | 35.9% | 810,666 | 4.3% |
| Three or more | 22.4% | 685,942 | 2.9% |

Counts of 1 to 9 are shown as "<10" in the committed file (data policy). `fetch.py` also writes the exact estimates to `raw/vehicles_available_full.csv` (not committed), which the models read. Before writing, it checks each column's label against the Census API's published layout. To refresh, run `python library/datasets/puget-sound-tract-vehicles-available/fetch.py` from the repository folder; it needs no key. Tested on 2026-12-18.

**Limits:**
- Estimates for small groups in a tract (for example transit commuters in households with no vehicle) have wide margins of error; the margins are not kept here.
- "Vehicles available" counts cars, vans and light trucks kept at home for household use, so it is household car access, not ownership by the worker.
- Car commuters here are those who drove alone or carpooled; taxi, ride-hailing, motorcycle and bicycle are one combined category in B08141 and are left out of the car count.

Used by: [the full-day travel model](../../analysis/puget-sound-full-day-model/README.md) (car ownership, and the commute model by vehicle group).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Households by vehicles available and tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B25044: https://data.census.gov/table/ACSDT5Y2024.B25044?g=050XX00US53033$1400000 (and counties 53053, 53061) | B25044_001 to B25044_015 | 2026-12-18 | TODO |
| Workers by means of transportation to work, vehicles available and tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B08141: https://data.census.gov/table/ACSDT5Y2024.B08141?g=050XX00US53033$1400000 (and counties 53053, 53061) | B08141_001 to B08141_035 | 2026-12-18 | TODO |
| Column labels used to check the layout | U.S. Census Bureau API metadata, https://api.census.gov/data/2024/acs/acs5/groups/B08141.json and .../B25044.json | variables, label | 2026-12-18 | TODO |
