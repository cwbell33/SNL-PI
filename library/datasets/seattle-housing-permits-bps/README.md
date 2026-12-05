---
title: Seattle housing units permitted by year, 2012-2025 (Census Building Permits Survey)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: city
license: Public domain (work of the U.S. Census Bureau, a federal agency)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-05
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Housing units authorized by building permits in Seattle each year from 2012 to 2025, split by building size: 1 unit, 2 units, 3-4 units, and 5 or more. Seattle permitted about 8,100 units a year on average. The 2023-2025 average of about 5,200 was 46% below 2015-2022.

To refresh or extend it, run `python library/datasets/seattle-housing-permits-bps/fetch.py` from the repository folder. To add years, change `FIRST_YEAR` and `LAST_YEAR` at the top of the script. It needs internet access and nothing else.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md) (build rate in estimate.md, Step 3).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Yearly units permitted in Seattle by building size, 2012-2025 | U.S. Census Bureau, Building Permits Survey, annual place files, West Region: https://www2.census.gov/econ/bps/Place/West%20Region/ (we2012a.txt to we2025a.txt) | Row "Seattle", state code 53; first set of Bldgs and Units columns | 2026-12-05 | TODO |
