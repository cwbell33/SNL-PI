---
title: Link light rail boardings by month, day type and station, 2025 and 2026 (Sound Transit)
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
cleaning_script: fetch.py (spreadsheets); check.py (station table read from the dashboard)
---

## Summary

Link light rail boardings: each month from August 2025 to August 2026, from two spreadsheets on Sound Transit's "Breaking records in 2026" page; and each station's average weekday, Saturday and Sunday in April and October 2026, read from Sound Transit's ridership dashboard.

Files:
- [link_boardings_monthly.csv](link_boardings_monthly.csv): boardings on the 1 and 2 Lines on weekdays, Saturdays and Sundays, and the average weekday (weekday boardings over the month's Monday-to-Friday days).
- [two_line_only_stations_monthly.csv](two_line_only_stations_monthly.csv): boardings at the twelve stations only the 2 Line serves (Downtown Redmond to Judkins Park), all days.
- [station_boardings_monthly.csv](station_boardings_monthly.csv): each station's average weekday, Saturday and Sunday boardings, April and October 2026 (38 and 39 stations; Pinehurst is not in April).
- [dashboard_monthly_totals.csv](dashboard_monthly_totals.csv): the dashboard's Link weekday total and average weekday for those months, which `check.py` uses.

**How the station table was read** (the dashboard has no download). On https://www.soundtransit.org/ride-with-us/system-performance-tracker/ridership, open the Link page of the Power BI report. Set "Plot axis" to Station, "Plot metric" to Avg Boardings per Day, and "Month" to one month. Right-click the chart and choose "Show as a table". Choose one month at a time: with two months, a station renamed between them (Westlake, Chinatown-ID and Tukwila in September and October 2026) appears twice. `check.py` confirms each month's stations add up to the dashboard's Link average weekday (156,329 against 156,328 in April, 169,064 against 169,062 in October). It also confirms April's weekday total matches the spreadsheet.

What it shows: average weekday boardings rose from about 116,000 in March 2026 to 156,000 in April, after the 2 Line began crossing Lake Washington at the end of March. They reached 178,000 in June, during the FIFA World Cup, and were 169,000 in August.

Limits:
- **Holidays:** the spreadsheet does not say whether holidays count as weekdays. We divide by all Monday-to-Friday days, so in a month with a holiday the average weekday may be up to 5% low.
- **Station figures are read by hand** from the dashboard, for two months only. A person needs to repeat the steps above to update them.
- **Seattle Transit Blog's April station figures differ from the dashboard's.** For example, it gives Judkins Park 2,130 and Wilburton 931, against the dashboard's 1,641 and 553. The blog may count all days or a different measure.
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
| Each station's average weekday, Saturday and Sunday boardings, April and October 2026; Link weekday totals | Sound Transit, Ridership dashboard (Power BI), Link page, https://www.soundtransit.org/ride-with-us/system-performance-tracker/ridership | Plot axis Station, metric Avg Boardings per Day, one month, Show as a table | 2026-12-18 | TODO |
