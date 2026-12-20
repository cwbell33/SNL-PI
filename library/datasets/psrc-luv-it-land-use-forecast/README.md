---
title: Households, people and jobs by census tract, 2018 to 2050, King, Kitsap, Pierce and Snohomish counties (PSRC LUV-it land use forecast)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: regional
license: TODO no redistribution terms published (the portal item's licence field holds data caveats only); the table is kept in raw/ and not committed until a maintainer confirms the terms
# retrieved: YYYY-MM-DD
retrieved: 2026-12-20
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

PSRC's Land Use Vision – Implemented Targets (LUV-it) forecast: households, people and jobs in every 2010 census tract of the
four central Puget Sound counties for 2018, 2020, 2025, 2030, 2035, 2040, 2044 and 2050. It is a policy forecast, not a
prediction of the market. PSRC sets each city's totals from the countywide 2044 growth targets that implement VISION 2050's
Regional Growth Strategy, then spreads them within the city with its UrbanSim land use model.

To get it, run `python library/datasets/psrc-luv-it-land-use-forecast/fetch.py` from the repository folder. It downloads the
table (about 0.7 MB) into `raw/` and writes, also in `raw/`, the growth from 2024 to 2046 on 2020 tracts for the travel model.
Neither file is committed, because PSRC publishes no terms that allow redistributing the table.

**Growth in King, Pierce and Snohomish counties, 2024 to 2046** (interpolated; fetch.py's output):
- households: 1,658,000 to 2,175,000 (+31%)
- people: 4,218,000 to 5,319,000 (+26%)
- jobs: 2,381,000 to 3,116,000 (+31%)

**Limits:**
- **A plan, not a prediction:** the totals are the adopted growth targets. Where a city zones for less than its target, the
  forecast may place more growth than the market would build there.
- **Years:** 2024 and 2046 are interpolated in a straight line between published years.
- **Old tract boundaries:** the table uses 2010 tracts. Moving it to 2020 tracts by land area can misplace growth where a
  tract was split.
- **Jobs:** LUV-it's jobs include work not counted in covered employment, so its totals are above LODES's. The travel model
  uses the growth, not the levels.
- PSRC notes that tract figures may not match OFM or Census tract estimates, because of how parcels were matched to tracts.

Used by: the [full-day travel model](../../analysis/puget-sound-full-day-model/README.md)'s 2046 land use, for the
[Ballard Link analysis](../../analysis/ballard-link-alternatives/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Households, people and jobs by 2010 tract, 2018 to 2050 | PSRC, LUV-it_Tract_2010_Summaries_2023 (ArcGIS feature service, item 7041d73a14ef4df6b3c98c76de9ea486, modified 2025-04-02), https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/LUV-it_Tract_2010_Summaries_2023/FeatureServer/0 | households_<year>, TotPop_<year>, AllJobs<year> | 2026-12-20 | TODO |
| What LUV-it is: 2044 growth targets implementing VISION 2050, allocated with UrbanSim; tract figures may not match OFM or Census | Same item, description and licence fields, https://www.arcgis.com/sharing/rest/content/items/7041d73a14ef4df6b3c98c76de9ea486 | description; licenseInfo notes 1 to 5 | 2026-12-20 | TODO |
| LUV-it overview and documentation | PSRC, Projections for Cities and Other Places, https://www.psrc.org/projections-cities-and-other-places; data guide, https://www.psrc.org/sites/default/files/2023-05/luv-it-data-guide.pdf | page text | 2026-12-20 | TODO |
| Which 2010 and 2020 tracts overlap | [Tract crosswalk dataset](../puget-sound-tract-crosswalk-2010-2020/README.md) (Census relationship file) | tract_relationships.csv | 2026-12-12 | TODO |
