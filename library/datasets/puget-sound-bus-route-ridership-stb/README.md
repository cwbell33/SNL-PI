---
title: Average weekday riders by bus route and stop, King County Metro, Sound Transit Express and Community Transit, 2023-2026 (Seattle Transit Blog ridership tool)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: TODO the site allows reuse of its charts with credit but states no terms for the data; tables stay in raw/ until confirmed
# retrieved: YYYY-MM-DD
retrieved: 2026-12-21
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Average weekday riders for 199 bus routes, by service period from fall 2023 to October 2026, from the agencies' automatic passenger counters as published by Seattle Transit Blog's [ridership tool](https://seattletransitridership.com). The newest period is spring and summer 2026 for Metro (28 March to 28 August 2026) and October 2026 for Community Transit; Sound Transit Express routes have one or the other. It also downloads boardings and alightings by stop and part of the day for each route's latest period.

This is newer than [Metro's own table](../king-county-metro-route-ridership/README.md), which stops at fall 2024.

**The tables are not committed.** The site states no terms for redistributing the data, so they stay in `raw/`. Run `python library/datasets/puget-sound-bus-route-ridership-stb/fetch.py` (about three minutes) to download them.

**Check against Metro's own table:** for the same period (fall 2024) and 107 routes, the median route is 3% above Metro's figure, and the middle half are 1% to 4% above.

## Limits

- Second-hand: the blog republishes the agencies' counts. The agencies' own release would be a better source (`TODO`).
- Some routes turn into another route partway through a trip (the site lists 1/14, 2/13, 5/21, 24 and 33/124, 28/131 and 132, 45/75 and 65/67). Riders on board when the number changes count towards the new route.
- Some older figures are wrong: the E Line shows 27,874 for fall 2024, twice Metro's 13,413. The spring and summer 2026 figures pass a check: each route's stops add up to its total, and none moved by half or more from the period before.
- Metro's latest period includes the summer, when university routes are quieter.
- The site failed to return five route-periods: Community Transit 115, 116 and 196 (October 2023) and Metro 893 and 895 (September 2024 to March 2025).

Used by: [What share of potential riders use each bus route?](../../analysis/puget-sound-bus-route-market-share/README.md)

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Average weekday riders by route and period; riders by stop | Seattle Transit Blog, Seattle Transit Ridership, https://seattletransitridership.com | avgWeekdayRidership for each route and service change; CSV download by stop | 2026-12-21 | TODO |
| Data come from automatic passenger counters; routes that change number partway; charts may be reused with credit | Same site, About page, https://seattletransitridership.com/frontend/about.html | FAQ | 2026-12-21 | TODO |
| Fall 2024 rides used in the check | [king-county-metro-route-ridership](../king-county-metro-route-ridership/README.md) | rides_fall_2024 | 2026-12-21 | TODO |
