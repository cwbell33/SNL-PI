---
title: "Population of US metropolitan areas, July 2025"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: "Public domain (U.S. government work)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

The Census Bureau's population estimate for each of the 387 US metropolitan areas.

**What it shows:** 56 metros have a million people or more, with 195 million people in all. The Seattle metro (King, Pierce and Snohomish counties) has 4.16 million, or 2.1% of that.

To rebuild: `python library/datasets/us-metro-populations-2025/fetch.py`. It takes a few seconds.

**Limits:** estimates, not a count. The Bureau revises them each year.

Used by: [what a robotaxi charge would raise](../../analysis/robotaxi-charge-revenue/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Population by metropolitan area, July 1, 2025 | US Census Bureau, Population Estimates: https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/metro/totals/cbsa-est2025-alldata.csv | POPESTIMATE2025, rows marked Metropolitan Statistical Area | 2026-12-28 | TODO |
