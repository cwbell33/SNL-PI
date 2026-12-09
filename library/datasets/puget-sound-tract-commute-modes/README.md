---
title: How workers get to work, by census tract, King, Pierce and Snohomish counties, 2020-2024 (Census ACS 5-year, table B08301)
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
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

How workers living in each of the 863 census tracts in King, Pierce and Snohomish counties usually got to work, from the American Community Survey 5-year estimates for 2020-2024, table B08301 (Means of Transportation to Work): driving alone, carpools by size, transit by type, taxi or ride-hailing, motorcycle, bicycle, walking, other, and working from home.

Across the three counties ([commute_modes_region.csv](commute_modes_region.csv)), of 2,107,042 workers:

| How they got to work | Share |
| --- | --- |
| Drove alone | 57.7% |
| Carpooled | 8.0% |
| Public transportation | 5.0% |
| Walked | 3.3% |
| Bicycle | 0.8% |
| Taxi, motorcycle and other means | 1.2% |
| Worked from home | 24.0% |

Transit's share ranges from none to 47% of a tract's workers; half the tracts are at 3.1% or less.

To refresh it, run `python library/datasets/puget-sound-tract-commute-modes/fetch.py` from the repository folder. It writes the committed files and `raw/commute_modes_full.csv`, which keeps exact small estimates for the commute road map. Without a `CENSUS_API_KEY` it reads the public data behind data.census.gov. Tested on 2026-12-08 (no-key path).

**Limits:**
- By where workers live, not where they work, and not by trip: a tract's transit share is the same whether its residents work downtown or in a suburb. Tract-to-tract modes need another source: CTPP 2017-2021, on hold for now (see the road map's Next steps).
- One mode per worker: the one used for most of the distance on the usual commute "last week". People who sometimes work from home and sometimes commute are counted by what they did that week.
- 2020-2024 averages include the pandemic years, when working from home peaked.
- Tract estimates have large margins of error.

Used by: [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md) (vehicles per worker).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Workers by means of transportation to work, by tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B08301: https://data.census.gov/table/ACSDT5Y2024.B08301?g=050XX00US53033$1400000 (and counties 53053, 53061) | B08301_001 to B08301_021, estimates and margins of error | 2026-12-08 | TODO |
| Variable labels and the universe (workers 16 years and over) | U.S. Census Bureau, ACS 2024 5-year variable list for B08301: https://api.census.gov/data/2024/acs/acs5/groups/B08301.json | label, universe | 2026-12-08 | TODO |
| The mode counted is the one used for most of the distance on the usual trip to work last week | U.S. Census Bureau, American Community Survey subject definitions, "Means of Transportation to Work" | TODO: open the current subject definitions and give the page | 2026-12-08 | TODO |
