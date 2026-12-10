---
title: When weekday transit trips start, by purpose, from the 2022 National Household Travel Survey
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: Public domain (U.S. government work)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-09
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

The share of weekday public-transit trips in the United States that start in each hour of the day, for home-based work trips and for all other trips, from the public-use trip file of the 2022 National Household Travel Survey (NHTS), weighted with its national trip weights. It is used to say how many of a bus route's riders who aren't commuting are on board in the morning peak.

Of weekday transit trips other than home-based work, **15.5%** start between 6:45 and 8:44 a.m. (95% interval 8.0% to 24.7%, from 221 trips; [transit_window_share.csv](transit_window_share.csv)), against 34.5% of home-based work trips (22.9% to 46.1%, 78 trips). Trips other than commuting spread across the day: 55% of them start between 10 a.m. and 3:59 p.m. ([transit_time_of_day.csv](transit_time_of_day.csv)).

To rerun: `python library/datasets/nhts-2022-transit-time-of-day/fetch.py` from the repository folder. It downloads FHWA's public CSV files (about 4.5 MB zipped) into `raw/` (not committed; it holds the full survey) and rewrites both tables. Tested on 2026-12-09.

**Limits:**
- **National, not Seattle.** The public file has too few transit trips to split by region; the Puget Sound Regional Council's own travel survey would give local timing (`TODO`: it is hosted by NREL's Transportation Secure Data Center, which may need registration).
- **Few trips.** 299 weekday transit trips in all, so the hourly shares are noisy; hours with fewer than 10 trips are marked `<10`. Use the window share and its interval, not single hours.
- **Trips, not boardings.** A trip with a transfer is one trip here but two boardings on a route.
- **Start time only.** A trip starting at 8:40 counts in the window even if most of it is later.

Used by: [Transit commuters on each bus and rail line](../../maps/puget-sound-commute-transit-routes/README.md) (route crowding with riders beyond commuters).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Weekday public-transit trips by start time and purpose, with trip weights | Federal Highway Administration, 2022 NextGen National Household Travel Survey, public-use files: https://nhts.ornl.gov/media/2022/download/csv.zip | tripv2pub.csv: TRPTRANS, TDWKND, TRIPPURP, STRTTIME, WTTRDFIN | 2026-12-09 | TODO |
| Codes for mode, weekday and purpose | NHTS 2022 codebook: https://nhts.ornl.gov/media/2022/doc/codebook.xlsx | Trip sheet | 2026-12-09 | TODO |
| Window shares and intervals | This dataset: fetch.py | transit_window_share.csv | 2026-12-09 | TODO |
