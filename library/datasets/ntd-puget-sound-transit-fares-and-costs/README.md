---
title: Fare revenue, rides and operating cost by mode for the five Puget Sound transit agencies, 2022-2025 (FTA National Transit Database)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: "Public domain (U.S. government work)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

What King County Metro, Sound Transit, Community Transit, Pierce Transit and Everett Transit earned in fares, carried in riders and spent on service, by mode, 2022 to 2025. From the Federal Transit Administration's National Transit Database (NTD).

**What it shows:** in 2024 the five agencies' buses and trains earned $148.3 million in fares on 143.9 million rides, or $1.03 a ride. In 2025 riders went 5.5 miles a boarding, each mile cost $2.21 to run, and fares covered 9%. A bus hour cost from $192 (Everett Transit) to $309 (Sound Transit).

**Limits:**
- Averages, not the cost of one more hour or the fare of one more rider. Capital costs are left out.
- A ride is one boarding, so a trip with a transfer is two rides.
- One average for all riders. Whether commuters pay more isn't known here (`TODO`: a source that splits fares by trip purpose).

An older dataset, [Metro's cost per hour](../ntd-king-county-metro-cost-per-hour/README.md), uses the same NTD table for Metro alone.

**Used by:** [driverless cars and traffic](../../analysis/autonomous-vehicle-congestion/README.md) and [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Fares, rides, operating expenses and revenue hours by agency, mode and year, 2022-2025 | FTA, National Transit Database, "2022 - 2025 NTD Annual Data - Metrics", https://data.transportation.gov/resource/ekg5-frzt.json | ntd_id 00001, 00003, 00005, 00029, 00040; the fields named in fetch.py | 2026-12-28 | TODO |
