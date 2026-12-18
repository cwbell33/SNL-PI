---
title: Median household income and median worker earnings, Seattle metro area and United States, 2020-2024 (ACS 5-year)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: economy
# level (optional): city | county | regional | state | federal
level: regional
license: "Public domain (U.S. government work)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-11
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

How much more the Seattle metro area earns than the country as a whole: median household income $115,177 against $80,734 for the United States (1.43 times), and median worker earnings $63,627 against $46,151 (1.38 times), American Community Survey 2020-2024, in 2024 dollars. It is used to scale USDOT's national value of travel time to Seattle incomes.

**Limits:**
- Medians for the whole metro area; incomes vary a lot between tracts and between the commuters who ride transit and those who drive.
- Median household income is not a wage rate; median earnings are for workers with earnings, full-time or not.
- Five-year estimates pool 2020-2024 (the pandemic years) and are in 2024 dollars.

**Used by:** [transit service priorities](../../analysis/puget-sound-transit-service-priorities/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Seattle metro area median household income $115,177 (margin of error $719) and United States $80,734 (margin $166), ACS 2020-2024, 2024 dollars | U.S. Census Bureau, American Community Survey 5-year estimates 2024, table B19013, https://data.census.gov/table/ACSDT5Y2024.B19013 | B19013_001E | 2026-12-11 | TODO |
| Median earnings of workers with earnings: Seattle metro area $63,627 (margin $572), United States $46,151 (margin $90) | U.S. Census Bureau, American Community Survey 5-year estimates 2024, table B20002, https://data.census.gov/table/ACSDT5Y2024.B20002 | B20002_001E | 2026-12-11 | TODO |
