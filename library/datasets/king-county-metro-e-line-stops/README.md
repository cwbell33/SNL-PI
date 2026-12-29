---
title: "RapidRide E Line stops, spacing and weekday schedule, December 2026"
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

Where the E Line stops, how far apart, and how long it takes, from King County Metro's timetable for December 17, 2026 to March 26, 2027.

**What it shows:** between 7 and 10 a.m., 10 buses an hour head downtown. The trip is 12.6 miles with 35 stops and takes about 54 minutes, or 14 miles an hour.

To rebuild it: `python library/datasets/king-county-metro-e-line-stops/fetch.py`, about 15 seconds. It downloads an 11 MB file into `raw/`, which isn't committed. Metro replaces the file at each service change, so later runs may differ.

**Limits:**

- **These are scheduled times,** not what buses do.
- **It has no riders by stop.** We found no public source. `TODO`: ask Metro.

Used by: [driverless vans on a fixed line](../../analysis/driverless-van-line-tiers/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stops, distances and times | King County Metro timetable: https://metro.kingcounty.gov/GTFS/google_transit.zip | Version FAL26-161.8; stop_times.txt, stops.txt, trips.txt, calendar.txt | 2026-12-29 | TODO |
