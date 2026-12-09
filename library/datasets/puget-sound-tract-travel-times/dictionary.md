# Data dictionary: tract travel times

Weekday-morning travel times between every pair of the 863 census tracts in King, Pierce and Snohomish counties, from each tract's point (the activity-weighted point in [puget-sound-commute-flows-lodes/tracts.csv](../puget-sound-commute-flows-lodes/tracts.csv)) to every other tract's point. Computed by `compute.py` with r5py on the inputs listed in `feeds.csv`. The repository holds the county summary and the list of inputs; the full table is rebuilt on your computer.

## raw/travel_times.csv (on your computer only)

`compute.py` writes this file into `raw/`, which Git ignores; it is not in the repository (see the README for why). One row per ordered pair of different tracts that R5 could place on the street network: 861 × 860 = 740,460 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| from_id | Origin tract GEOID (home end) | GEOID |
| to_id | Destination tract GEOID (work end) | GEOID |
| car_min | Driving time, door to door, at OpenStreetMap-based speeds without traffic, leaving at 7:00 | minutes, whole |
| transit_min | Median transit time over departures each minute from 7:00 to 9:00, including walking to and from stops, waiting and transfers | minutes, whole |

A blank means the destination can't be reached within 3 hours by that mode. Times run from the tract's point, snapped to the nearest street, not from every home in the tract.

Tracts left out or incomplete:
- **Not placed on the network:** two water-only tracts, 53033990100 and 53061990100. They have no workers or jobs.
- **No car times:** Vashon Island's two tracts (53033027701, 53033027702), because R5 doesn't drive onto ferries; their transit times include the ferry. Also 53053070100, a large rural tract around Wilkeson, Carbonado and Greenwater, whose point R5 couldn't link to a drivable road; it has no transit times either. The gravity model fills these gaps (see its model.py).

## county_travel_times.csv

One row per pair of counties (home county, work county), over all tract pairs, not weighted by commuters.

| Column | Meaning | Units |
| --- | --- | --- |
| from_county, to_county | County of the origin and destination tracts | name |
| pairs | Number of tract pairs | pairs |
| car_median_min | Median driving time | minutes |
| transit_median_min | Median transit time among pairs reachable within 3 hours | minutes |
| transit_unreachable_share | Share of pairs not reachable by transit within 3 hours | share, 0 to 1 |

## feeds.csv

The input files `fetch.py` downloaded, so a rerun can tell whether the inputs changed.

| Column | Meaning |
| --- | --- |
| source | `osm` for OpenStreetMap, otherwise the transit agency |
| url | Where it was downloaded |
| file | File name in raw/ |
| bytes | File size |
| sha256 | SHA-256 checksum of the file |
| downloaded | Date of the download (from the file's time stamp) |
| service_start, service_end | First and last dates in the feed's service calendar (transit only) |

## Settings

| Setting | Value |
| --- | --- |
| Date and time | Wednesday 13 January 2027, departures 7:00 to 9:00 (transit); 7:00 (car) |
| Transit statistic | Median (50th percentile) over the departure window |
| Access and egress | Walking only, at r5py 1.1.7's default speed (3.6 km/h); no driving to park-and-ride |
| Longest trip | 3 hours |
| Routing engine | r5py 1.1.7 with Conveyal R5, Java 21 (Eclipse Temurin 21.0.13) |

## Notes

- **No traffic.** Car times assume free-flowing roads, so they understate peak-hour driving, most on the busiest corridors.
- **Timetables, not real service.** Transit times follow the published schedules; delays and missed connections aren't included.
- **The future date** is a normal weekday inside every feed's service period (see feeds.csv); it stands for a typical 2026-27 winter weekday.
