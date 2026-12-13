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

**Earlier years (2026-12-12).** `fetch_editions.py` downloads Metro's 2016 to 2022 System Evaluations and `parse_editions.py` reads their route-level tables into [metro_route_history.csv](metro_route_history.csv): 1,528 rows of weekday rides and platform hours by route for fall 2015 through fall 2020, spring 2015, and spring 2021 and 2022 (180 to 208 routes a fall). Weekday platform hours for all routes in the tables rise from 11,235 in fall 2015 to 11,919 (2016), 12,462 (2017), 13,136 (2018) and 14,569 (2019), then fall to 10,215 in fall 2020, when 2020 was the pandemic and many routes were suspended (fall 2020 routes suspended have 0). A fall in two editions keeps the newer edition's figure, the restated one (Metro changed how it processes automatic passenger counts in 2017 and applied it to 2015); the older edition's value is in `rides_in_older_edition` and `hours_in_older_edition`. Route numbers are not the same routes over time: Metro restructured many in March and September 2016 (for the Link extension) and later, so a number can be a different route in an earlier year (for example the 48's rides fall from 11,200 to 5,500 between fall 2015 and fall 2016).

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
