---
title: Link light rail boardings by month and day type, 1 and 2 Lines and 2 Line-only stations, August 2025 to August 2026 (Sound Transit)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: Public law or public record (cited source)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-18
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Link light rail boardings each month from August 2025 to August 2026, from two spreadsheets on Sound Transit's "Breaking records in 2026" page.

Files:
- [link_boardings_monthly.csv](link_boardings_monthly.csv): boardings on the 1 and 2 Lines on weekdays, Saturdays and Sundays, and the average weekday (weekday boardings over the month's Monday-to-Friday days).
- [two_line_only_stations_monthly.csv](two_line_only_stations_monthly.csv): boardings at the twelve stations only the 2 Line serves (Downtown Redmond to Judkins Park), all days.

What it shows: average weekday boardings rose from about 116,000 in March 2026 to 156,000 in April, after the 2 Line began crossing Lake Washington at the end of March. They reached 178,000 in June, during the FIFA World Cup, and were 169,000 in August.

Limits:
- **Holidays:** the spreadsheet does not say whether holidays count as weekdays. We divide by all Monday-to-Friday days, so in a month with a holiday the average weekday may be up to 5% low.
- **Not station by station.** Sound Transit shows station boardings only in an online dashboard with no download.
- **Totals differ from the federal figure.** Seattle Transit Blog reports 4,675,216 Link boardings in April 2026 from the FTA's monthly data, against 4,274,773 here. We have not found why.
- **Two quirks in the spreadsheets:**
  - Saturday boardings are identical in September and October 2025 (477,852), which looks like a copying error.
  - Boardings at the 2 Line-only stations fall from 240,000 in September 2025 to 96,000 in October. Sound Transit does not explain this here.

Used by: [full-day model](../../analysis/puget-sound-full-day-model/README.md), link_check.py.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Link boardings each month by day type, August 2025 to August 2026 | Sound Transit, link-boarding.xlsx, https://www.soundtransit.org/sites/default/files/documents/link-boarding.xlsx, linked from https://www.soundtransit.org/system-expansion-progress-report/breaking-records-2026 | Sheet1: Day, Weekday, Saturday, Sunday, Total | 2026-12-18 | TODO |
| Boardings each month at 2 Line-only stations | Sound Transit, 2-line-boarding.xlsx, https://www.soundtransit.org/sites/default/files/documents/2-line-boarding.xlsx (same page) | Sheet1: Month, Monthly ridership actual | 2026-12-18 | TODO |
| 4,675,216 Link boardings in April 2026 (FTA monthly data) | Seattle Transit Blog, "Link Ridership Soars 46% After Crosslake Connection Opening", 5 June 2026, https://seattletransitblog.com/2026/06/05/link-ridership-soars-46-after-crosslake-connection-opening/ | Article text | 2026-12-18 | TODO |
