---
title: Average weekday rides, lateness and trip delivery by King County Metro route, 2024 (Metro 2025 System Evaluation)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
license: Public law or public record (cited source)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Average weekday rides and platform hours for 122 King County Metro routes, in fall 2023 and fall 2024, from Table 18 in Appendix G of Metro's 2025 System Evaluation. The routes carried 273,374 rides on an average fall 2024 weekday; the busiest were RapidRide E Line (13,413), route 7 (10,828), RapidRide D Line (9,423), A Line (9,209) and route 40 (8,450).

It also holds, for 108 routes, the weekday, Saturday and Sunday percent of trips late (Table 15, Appendix D; for RapidRide lines Metro measures headway adherence instead of on-time arrival) and the trip delivery rate, the share of scheduled trips actually run (Table 23, Appendix J), in `metro_route_reliability.csv`. Metro reports its bus service was on time 78% of trips (12-month rolling average to March 2025) against an 80% target; the latest routes in the table are 43 and 225 (32% of weekday trips late), then 111 and 208 (30%).

The figures are copied from the report as facts with a citation; the report itself (a PDF) isn't committed. To refresh or re-check, run `python library/datasets/king-county-metro-route-ridership/fetch.py` from the repository folder (needs `python -m pip install pypdf cryptography`). It downloads the report into `raw/`, extracts the table and says whether it matches the committed file. Tested on 2026-12-08.

**Limits:**
- Metro-operated routes only. Sound Transit Express routes that Metro operates (500s), Link, Sounder, the streetcars and other agencies' routes are not in this table.
- Fall service period averages; routes restructured since then may not match today's route numbers.
- New routes with no direct predecessor have no fall 2023 figures.

Used by: [Transit commuters on each bus and rail line](../../maps/puget-sound-commute-transit-routes/README.md) (ridership check).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Average weekday rides and platform hours by route, fall 2023 and fall 2024 | King County Metro, "2025 System Evaluation", https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/2025/system-evaluation.pdf | Appendix G, Table 18, report pages 47-50 (PDF pages 50-53) | 2026-12-08 | TODO |
| Percent of trips late by route (weekday, Saturday, Sunday); RapidRide measured by headway adherence | Same report | Appendix D, Table 15, report pages 39-40 (PDF pages 42-43), and footnote 13 | 2026-12-09 | TODO |
| Trip delivery and unplanned cancellations by route | Same report | Appendix J, Table 23, report pages 59-60 (PDF pages 62-63) | 2026-12-09 | TODO |
| Metro buses on time 78% of trips (12-month rolling average, March 2025); 80% target | Same report | Bus Service Evaluation, Reliability | 2026-12-09 | TODO |
| The report is listed on Metro's data and reports page | King County Metro, Data and reports: https://kingcounty.gov/en/dept/metro/about/data-and-reports | "System Evaluation" list | 2026-12-08 | TODO |
