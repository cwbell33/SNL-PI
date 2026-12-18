---
title: King County Metro operating cost per vehicle revenue hour by mode, 2022-2025 (FTA National Transit Database)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
license: "Public domain (U.S. government work)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-11
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

What King County Metro spent to run each hour of service in 2022 to 2025, by mode and by who operates it, from the Federal Transit Administration's National Transit Database. For directly operated Metro buses it was $256.20 per vehicle revenue hour in 2024 (2,984,239 hours; $764.6 million), up from $235.17 in 2022; trolleybus $246.04; streetcar $404.65. It is used to put a dollar cost on adding bus service.

**Limits:**
- A fully allocated average, not the cost of one more hour; capital costs are not included.
- Revenue hours, not the platform hours Metro reports by route.
- Report year 2025 looks like a newer release than 2022-2024 (more decimals); see the dictionary.

**Used by:** [transit service priorities](../../analysis/puget-sound-transit-service-priorities/README.md) (to be written).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| King County Metro operating expenses, vehicle revenue hours and cost per hour by mode, 2022-2025 | FTA, National Transit Database, "2022 - 2025 NTD Annual Data - Metrics", https://data.transportation.gov/resource/ekg5-frzt.json (agency NTD ID 00001) | cost_per_hour; total_operating_expenses; vehicle_revenue_hours | 2026-12-11 | TODO |
| Bus operating expense per vehicle revenue hour of $254.65 in 2024 (cross-check) | FTA, 2024 Annual Agency Profile, King County (NTD ID 00001), https://www.transit.dot.gov/sites/fta.dot.gov/files/transit_agency_profile_doc/2024/00001.1.pdf | Metrics table, Bus row, OE per VRH (read by eye from a screenshot) | 2026-12-11 | TODO |
