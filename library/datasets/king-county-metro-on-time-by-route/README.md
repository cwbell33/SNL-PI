---
title: On-time performance by King County Metro route, December 2025 to November 2026 (Metro rider dashboard)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
topic: transportation
level: county
license: Public law or public record (cited source)
retrieved: 2026-12-21
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Share of weekday arrivals that were on time, late and early for 134 King County Metro routes, from "The Dash", Metro's public rider dashboard. Three files: [by route](on_time_by_route.csv), [by route, direction and time of day](on_time_by_route_direction_time.csv), and [by route and month](on_time_by_route_month.csv). RapidRide lines have headway adherence instead: how often buses come at the planned spacing.

**Check:** a sample of October 2026 values for Routes 1 and 2 and the A Line, collected the same way, matches what the dashboard shows on screen.

To refresh, run `python library/datasets/king-county-metro-on-time-by-route/fetch.py`. It asks the dashboard's public data service for the tables on its On-time Performance page.

**Limits:**
- A late share says how often buses are late, not by how much or why.
- Metro can fix lateness by adding time to the timetable, so an on-time route can still be slow.
- RapidRide figures cannot be compared with the other routes'.
- Newer than, and measured over other months than, the 2025 System Evaluation figures in [king-county-metro-route-ridership](../king-county-metro-route-ridership/README.md).

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| On-time, late and early shares and headway adherence by route | King County Metro, "The Dash", linked from https://kingcounty.gov/en/dept/metro/about/data-and-reports | On-time Performance page, table view | 2026-12-21 | TODO |
| On time means 1.5 minutes early to 5.5 minutes late; 80% target | King County Metro, 2025 System Evaluation, https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/2025/system-evaluation.pdf | Appendix A, report page 30; report pages 5 and 8 | 2026-12-21 | TODO |
