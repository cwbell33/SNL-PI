---
title: "RapidRide E Line, Route 44 and Route 270 stops, spacing and weekday schedule, December 2026"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
license: "TODO: a maintainer should confirm. A short table of schedule facts, taken from King County Metro's timetable with credit. The timetable file itself is not committed."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-29
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Where three King County Metro lines stop, how far apart, and how long they take, from King County Metro's timetable for December 17, 2026 to March 26, 2027.

**What it shows:**

- **E Line:** between 7 and 10 a.m., 10 buses an hour head downtown. The trip is 12.6 miles with 35 stops and takes about 54 minutes.
- **Route 44, Ballard to the University District:** 5 to 7 buses an hour each way through the day. The trip is about 5.4 miles with 27 stops. It takes 32 to 42 minutes from 8 a.m. to 7 p.m.
- **Route 270, University District to Bellevue:** about 4 buses an hour each way most of the day. The trip is 8.3 miles with 16 or 17 stops. It takes 24 to 36 minutes.

To rebuild it: `python library/datasets/king-county-metro-stops-and-schedules/fetch.py`, about 15 seconds. It downloads an 11 MB file into `raw/`, which isn't committed. Metro replaces the file at each service change, so later runs may differ.

**Limits:**

- **These are scheduled times,** not what buses do.
- **It has no riders by stop.** Seattle Transit Blog's [ridership tool](https://seattletransitridership.com) republishes Metro's counts for the E Line and Route 44. Route 270 opened August 29, 2026 and has none yet.

Used by: [driverless vans on a fixed line](../../analysis/driverless-van-line-tiers/README.md) and [a first test on Route 44](../../analysis/route-44-driverless-test/README.md). The full download also feeds [the network plan and its 3D model](../../analysis/driverless-network-plan/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stops, distances and times | King County Metro timetable: https://metro.kingcounty.gov/GTFS/google_transit.zip | Version FAL26-161.8; stop_times.txt, stops.txt, trips.txt, calendar.txt | 2026-12-29 | TODO |
