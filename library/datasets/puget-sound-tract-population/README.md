---
title: Population and land area of census tracts in King, Pierce and Snohomish counties, 2020-2024 (Census ACS 5-year and Gazetteer)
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

Population, employed residents and land area for each of the 863 census tracts in King, Pierce and Snohomish counties. Population and employment are American Community Survey 5-year estimates for 2020-2024, with margins of error; land area is from the 2020 Census Gazetteer. The three counties had 4,061,920 people and 2,132,242 employed residents on average over the period.

The commuter gravity model uses population to turn new residents in a scenario into new commuters. Land area is for density and for comparing the model's parameter with research done on larger or smaller zones.

To refresh it, run `python library/datasets/puget-sound-tract-population/fetch.py` from the repository folder.
- **No key needed:** without one, it reads the public data behind data.census.gov. The official Census API now redirects requests that have no key.
- **With a key:** set the `CENSUS_API_KEY` environment variable first and it uses the official API. Never write the key into a file.
- **Tested:** the no-key path on 2026-12-08; the key path wasn't, because no key was available.

**Limits:** tract estimates have large margins of error, and a 5-year average lags fast-growing tracts.

Used by: [Commuter gravity model for the Seattle metro area, by census tract](../../analysis/puget-sound-commute-gravity-model/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Tract population, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B01003, tracts in King, Pierce and Snohomish counties: https://data.census.gov/table/ACSDT5Y2024.B01003?g=050XX00US53033$1400000 (and counties 53053, 53061) | B01003_001E and B01003_001M | 2026-12-08 | TODO |
| Tract civilian employed residents, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B23025: https://data.census.gov/table/ACSDT5Y2024.B23025?g=050XX00US53033$1400000 (and counties 53053, 53061) | B23025_004E and B23025_004M | 2026-12-08 | TODO |
| Tract land and water area | U.S. Census Bureau, 2020 Census Gazetteer file, Washington tracts: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_gaz_tracts_53.txt | ALAND, AWATER | 2026-12-08 | TODO |
