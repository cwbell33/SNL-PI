---
title: Household income and household size by census tract, King, Pierce and Snohomish counties, 2020-2024 (Census ACS 5-year, tables B19013, B19001 and B25010)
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
retrieved: 2026-12-16
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Median household income, the share of households under $50,000 and at $150,000 or more, and average household size, for each of the 863 census tracts in King, Pierce and Snohomish counties, from the American Community Survey 5-year estimates for 2020-2024 ([household_income_size.csv](household_income_size.csv)).

Across the three counties, weighting tracts by their households: 20.0% of households have incomes under $50,000, 37.6% have $150,000 or more, and the average household has 2.48 people. Median household income by tract runs from $17,500 to over $250,000; half the tracts are between $92,600 and $150,500.

To refresh it, run `python library/datasets/puget-sound-tract-household-income-size/fetch.py` from the repository folder. It needs no key. Tested on 2026-12-16.

**Limits:**
- Tract estimates have large margins of error: the median tract's median income is uncertain by about $21,000 either way (90% margin).
- Five tracts have no median income, three of them with no households (water).
- Incomes are top-coded: 21 tracts read $250,001, meaning $250,000 or more.
- All households, including those with nobody working. A commuting model may want workers' households only.
- 2020-2024 averages, in 2024 dollars.

Used by: [Car or transit? A mode-choice model of commuting](../../analysis/puget-sound-commute-mode-choice/README.md) (a test of income and household size as home-tract terms).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Median household income by tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B19013: https://data.census.gov/table/ACSDT5Y2024.B19013?g=050XX00US53033$1400000 (and counties 53053, 53061) | B19013_001, estimate and margin of error | 2026-12-16 | TODO |
| Households by income bracket and tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B19001: https://data.census.gov/table/ACSDT5Y2024.B19001?g=050XX00US53033$1400000 (and counties 53053, 53061) | B19001_001 to B19001_017; under $50,000 is _002 to _010, $150,000 or more is _016 and _017 | 2026-12-16 | TODO |
| Average household size of occupied housing units by tract, 2020-2024 | U.S. Census Bureau, American Community Survey 5-year estimates, table B25010: https://data.census.gov/table/ACSDT5Y2024.B25010?g=050XX00US53033$1400000 (and counties 53053, 53061) | B25010_001, estimate and margin of error | 2026-12-16 | TODO |
