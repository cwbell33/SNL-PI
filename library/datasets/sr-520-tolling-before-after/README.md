---
title: Traffic on SR 520, I-90 and other roads before and after SR 520 tolls began, 2011-2012 (WSDOT)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
license: "TODO: a maintainer should confirm. Both are WSDOT presentations posted by others, with no terms stated. Only figures read from them are here; the PDFs stay in raw/."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-22
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Every lane of the SR 520 bridge has been tolled since December 29, 2011. This is what WSDOT measured on weekdays before and after, from two of its presentations. It is the region's only test of what happens when a whole highway is priced.

- [daily_change.csv](daily_change.csv): WSDOT's stated change on five highways in 2012. Toll traffic on SR 520 fell 33% (33,000 vehicles a day). I-90 rose 11% (15,000), SR 522 9% (4,000), I-405 in downtown Bellevue 5% (10,000) and I-5 in downtown Seattle 2% (4,000).
- [quarter_hour_volumes.csv](quarter_hour_volumes.csv): traffic every 15 minutes through the day, read from the line drawings in WSDOT's charts: SR 520 both ways and I-90 westbound.
- [five_minute_travel_times.csv](five_minute_travel_times.csv): average minutes to drive between Seattle and Redmond on SR 520, and from Issaquah to Seattle on I-90, by departure time, read the same way.

**What the charts add: the rush hour changed least.**

| Time of day | SR 520, both ways | I-90 westbound, March 2012 |
| --- | --- | --- |
| 7 to 9 a.m. | -18% | -1% |
| 5 to 10 a.m. | -26% | +6% |
| 10 a.m. to 3 p.m. | -42% | +21% |
| All day | -33% | +11% |

From 5 to 10 a.m., SR 520 westbound lost about 4,200 vehicles and I-90 westbound gained about 1,100, or 27% as many (21% using the March to November average).

Morning trips on SR 520 got much faster: from 8:30 to 9 a.m., Seattle to Redmond fell from 27 minutes to 17. From 7 to 8 a.m., Issaquah to Seattle on I-90 took about 3.5 minutes longer.

**Limits:**
- Before and after are different seasons (late October to mid-December 2011, against March or March to November 2012). Nothing removes other changes over that time.
- "Traffic" is vehicles that got through. At rush hour a full road can't show how many more drivers wanted to use it.
- There is no I-90 eastbound chart, and no hourly chart for SR 522, I-5 or I-405.
- `TODO`: WSDOT's own report behind these slides, which we haven't found.

**Check:** adding up the chart readings gives -33% on SR 520 and +11% on I-90 westbound, the same as WSDOT's stated all-day changes. `fetch.py` downloads the slides and repeats the readings.

Used by: [where drivers would go if I-5 and I-90 were tolled](../../analysis/i5-i90-toll-diversion/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Change in daily traffic on five highways in 2012; I-90 westbound volumes, 2011 and March to November 2012 | WSDOT, "I-90 Tolling Update", presentation to Seattle City Council (the meeting file is dated January 28, 2013; the title slide says 2012): https://clerk.seattle.gov/~public/meetingrecords/2013/cbriefing20130128_4a.pdf | Slides 6 and 7 | 2026-12-22 | TODO |
| SR 520 volumes both ways and I-90 westbound volumes, 2011 and March 2012 | WSDOT Toll Division, "SR 520 Bridge Tolling Update", May 3, 2012 (date from the file name): https://www.washingtonpolicy.org/library/docLib/craig-stone-bellevue-wpc-5-3-12.pdf | Slides 13, 15 and 17 | 2026-12-22 | TODO |
| Travel times on SR 520 and I-90, 2011, March 2012 and March to November 2012 | Both presentations | Slides 14, 16 and 18 (May 2012); slide 8 (the later one) | 2026-12-22 | TODO |
| Tolls began December 29, 2011 | Same presentation | "Toll Operations" slide | 2026-12-22 | TODO |
