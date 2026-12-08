---
title: Seattle housing stock, tenure and rent, 2024-2025 (Census ACS 1-year, tables DP04 and B25065)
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
retrieved: 2026-12-07
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Eight housing figures for Seattle from the American Community Survey, with margins of error, for 2024 and 2025: total housing units, units built 2020 or later and 2010-2019, owner- and renter-occupied units, units paying rent, median gross rent, and total (aggregate) gross rent. In 2025 Seattle had 223,713 renter households and a median gross rent of $2,120 a month. Renters paid about $502 million a month in total, or about $6.0 billion a year.

To refresh it, run `python library/datasets/seattle-acs-housing-profile/fetch.py` from the repository folder.
- **No key needed:** without one, it reads the public data behind data.census.gov.
- **With a key:** if you have a free Census API key, set the `CENSUS_API_KEY` environment variable first and it uses the official API instead. Never write the key into a file.
- **Tested:** the no-key path was tested on 2026-12-05 (DP04) and 2026-12-07 (DP04 and B25065); the key path wasn't, because no key was available.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md) (rents, build rate and total rent in estimate.md, Steps 3-4).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Seattle housing stock, tenure, units paying rent and median gross rent, 2024 and 2025 | U.S. Census Bureau, American Community Survey 1-year estimates, table DP04, Seattle city, WA: https://data.census.gov/table/ACSDP1Y2025.DP04?g=160XX00US5363000 (and ACSDP1Y2024.DP04) | Variables listed in dictionary.md | 2026-12-05 | TODO |
| Total (aggregate) gross rent paid by Seattle renters, 2024 and 2025 | U.S. Census Bureau, American Community Survey 1-year estimates, table B25065, Seattle city, WA: https://data.census.gov/table/ACSDT1Y2025.B25065?g=160XX00US5363000 (and ACSDT1Y2024.B25065) | B25065_001E and B25065_001M | 2026-12-07 | TODO |
