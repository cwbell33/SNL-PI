---
title: Time leaving home for work, by census tract, King, Pierce and Snohomish counties, 2020-2024 (Census ACS 5-year, table B08302)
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

When workers leave home to go to work, for each of the 863 census tracts in King, Pierce and Snohomish counties: American Community Survey 5-year estimates for 2020-2024, table B08302, in 14 time bands (half an hour each from 5:00 to 9:00 a.m., wider before and after). It covers workers 16 and over who did not work from home: 1,600,370 across the three counties.

The busiest hour to leave is 7:00 to 7:59 a.m., with 348,049 workers (21.7%). 7:30 to 8:29 is close behind (21.2%). About 6.9% leave between midnight and 4:59 a.m. and 12.2% leave at noon or later ([departure_times_region.csv](departure_times_region.csv)).

To refresh it, run `python library/datasets/puget-sound-tract-departure-times/fetch.py` from the repository folder. It writes the committed files and `raw/departure_times_full.csv`, which keeps exact small estimates for the commute road map. Without a `CENSUS_API_KEY` it reads the public data behind data.census.gov. Tested on 2026-12-08 (no-key path).

**Limits:**
- Estimates for single tracts and half-hour bands are small and have large margins of error; use them summed over many tracts, or as each tract's mix.
- Departure from home only: the survey doesn't ask when people leave work.
- 2020-2024 averages include the pandemic years, when work patterns shifted.

Used by: [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md) (time of day).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Workers by time of departure to go to work, by tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B08302: https://data.census.gov/table/ACSDT5Y2024.B08302?g=050XX00US53033$1400000 (and counties 53053, 53061) | B08302_001 to B08302_015, estimates and margins of error | 2026-12-08 | TODO |
| Band labels and the universe (workers 16 years and over who did not work from home) | U.S. Census Bureau, ACS 2024 5-year variable list for B08302: https://api.census.gov/data/2024/acs/acs5/groups/B08302.json | label, universe | 2026-12-08 | TODO |
