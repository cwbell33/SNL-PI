---
title: Travel times, carpool lane reliability and flow lost to congestion on I-5, I-90 and I-405, 2019 to 2024 (WSDOT)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
license: "Public law or public record (WSDOT Multimodal Mobility Dashboard, cited below)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-22
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Weekday performance of the main commutes on I-5, I-90 and I-405, from the charts on the Washington State Department of Transportation's (WSDOT) Multimodal Mobility Dashboard. Four tables:

- `travel_times.csv`: average and near-worst travel times at the busiest five minutes, by commute, time of day and lane type (2019 to 2024; I-5 starts in 2020).
- `hov_reliability.csv`: how much of the peak hour each carpool (HOV) lane kept to 45 mph (2020 to 2024).
- `flow_in_congestion.csv`: at five places, how much of the highway's highest flow it still carried once congested, every five minutes from 5 a.m. to 8:55 p.m. (2023 and 2024).
- `severe_congestion.csv`: how often each commute was slower than 36 mph, every five minutes of the day it covers (2023 and 2024).

To download them again, run `python library/datasets/wsdot-corridor-performance-puget-sound/fetch.py` from the repository folder. Tested on 2026-12-22.

**Limits:**

- The figures stop at 2024. They miss I-5's long lane closures of 2026.
- They cover whole commutes or single points. They give no vehicle counts or speeds by lane, so they can't be used to estimate how speed falls as traffic thickens.
- The flow table covers southbound and westbound only. WSDOT's northbound and eastbound charts don't offer their figures for download.

**Why not the raw sensor files?** WSDOT also posts five-minute files from its road sensors. Its page says outside users will generally need an agreement, and the licence with the files bars redistributing or reverse engineering them. We don't use them. TODO: ask WSDOT for a data use agreement, or request reports from its [TRACFLOW](https://tracflow.wsdot.wa.gov/) site, which sends them by email.

Used by: [What would congestion pricing on I-5 and I-90 do for traffic, and who would gain?](../../questions/i5-i90-congestion-pricing-effects/README.md) and [the model of pricing every lane](../../analysis/i5-i90-full-congestion-pricing/README.md)

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Travel times by commute and lane type | WSDOT, Multimodal Mobility Dashboard, Central Puget Sound, commute times for I-5, I-90 and I-405: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/interstate5-cps/commute-time.htm (and the interstate90-cps and interstate405-cps pages) | Yearly commute time chart, data download | 2026-12-22 | TODO |
| Share of the peak hour that carpool lanes kept to 45 mph | WSDOT, same dashboard, HOV reliability: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/hov-performance-cps/reliability.htm | Yearly HOV Reliability chart, data download | 2026-12-22 | TODO |
| Flow in congestion as a share of the highest flow | WSDOT, same dashboard, throughput pages: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/interstate5-cps/throughput.htm (and the interstate90-cps and interstate405-cps pages) | Yearly SB/WB throughput productivity chart, data download | 2026-12-22 | TODO |
| Share of weekdays slower than 36 mph, by commute and time of day | WSDOT, same dashboard, severe congestion: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/interstate5-cps/severe-congestion.htm (and the interstate90-cps and interstate405-cps pages) | Yearly severe congestion chart, data download | 2026-12-22 | TODO |
| Definitions of each measure | WSDOT, Handbook for Corridor Capacity Evaluation, 2nd edition: https://wsdot.wa.gov/publications/fulltext/graynotebook/CCR_methodology_2nd_edition.pdf | Table of measures; pages 12 to 14 and 31 to 32 | 2026-12-22 | TODO |
| Outside users will generally need an agreement for WSDOT's traffic data folders | WSDOT, Traffic Data Archive Folder Structure: https://data.wsdot.wa.gov/traffic/ | First paragraph | 2026-12-22 | TODO |
| The licence for the freeway sensor files and tools bars distributing or reverse engineering them | WSDOT, readme.rtf in http://data.wsdot.wa.gov/traffic/NW/FreewayData/ | Software License Agreement, item 1 | 2026-12-22 | TODO |
| Long lane closures on northbound I-5 at the Ship Canal Bridge ran from January to June and July to October 2026 | WSDOT, Revive I-5 Ship Canal Bridge preservation: https://wsdot.wa.gov/construction-planning/search-projects/revive-i-5-ship-canal-bridge-preservation | Timeline | 2026-12-22 | TODO |
