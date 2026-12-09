---
title: Transit commuters on each bus and rail line in the Seattle metro area, morning commute (2024 flows, 2027 timetables)
type: map
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
layers: [Transit commuters between consecutive stops, from LODES 2024 flows and ACS transit shares routed on agency timetables, OpenStreetMap main roads as background]
data_year: 2024
boundaries: None drawn. Transit lines and main roads only, for King, Pierce and Snohomish counties.
projection: UTM zone 10N (EPSG:32610), kilometres
script: [transit_assign.py, map.py]
---

## What it shows

How many morning commuters ride each stretch of the region's bus, rail and ferry lines, if each takes the quickest path on the published timetables. Darker and thicker lines carry more riders. All routes and both directions on the same pair of stops are added together, and lines are drawn straight from stop to stop.

- **Riders:** the observed 2024 home-to-work flows between census tracts ([LODES](../../datasets/puget-sound-commute-flows-lodes/README.md)), times each home tract's share of workers who take public transportation ([travel modes by tract](../../datasets/puget-sound-tract-commute-modes/README.md), ACS 2020-2024). That gives 79,470 transit commuters between tracts ([demand_summary.csv](demand_summary.csv)).
- **Network:** the timetables of King County Metro, Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries and the Seattle Center Monorail for Wednesday 13 January 2027 (the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md)'s feeds): 489 route patterns with service leaving their first stop between 6:45 and 8:45 a.m., at 10,256 stops.

![Morning transit commuters on each line, King, Pierce and Snohomish counties](map-region.png)

![Morning transit commuters on each line, Seattle and the Eastside](map-central.png)

**What stands out:**
- **Link light rail carries the most.** In this model the 2 Line gets 19,661 morning boardings and the 1 Line 11,524 ([route_totals.csv](route_totals.csv)); but see the shared-corridor caveat below before comparing the two.
- **Then the frequent buses:** RapidRide E Line (4,362), B Line (4,350), route 40 (3,945), Sound Transit Express 545 (3,898) and RapidRide D Line (3,741). Community Transit's Swift Orange and Blue lines lead in Snohomish County (2,243 and 2,016); Sounder's S Line carries 1,957.
- **Two boardings per rider:** 157,185 boardings for 73,696 routed riders (2.13 each), so most transit commuters transfer once.

**How it's made** (`transit_assign.py`; method: frequency-based transit assignment in its shortest-path form):
1. From each feed, the trips running on 13 January 2027 are grouped into route patterns (route, direction and sequence of stops). Each pattern's headway is 120 minutes divided by its trips leaving the first stop between 6:45 and 8:45 a.m., and its time between stops is the median scheduled time.
2. A network links each tract's point to stops within 1.2 km, stops to each other within 300 m, and stops to each pattern. Walking is at 3.6 km/h (r5py's default) along a path 1.25 times the straight line (our assumption). Boarding costs half the headway in waiting, up to 30 minutes.
3. Each home tract's transit commuters take the quickest path to each work tract; their numbers are added to every stretch of every line they ride.
4. `map.py` adds all routes and both directions on each pair of stops and draws the maps.

**Check against r5py.** Across 394,016 tract pairs both can reach, the quickest times on this network correlate at 0.97 with the r5py transit times in the travel-time dataset, with a median ratio of 1.00 and a median difference of 4.7 minutes ([time_check.csv](time_check.csv)). 31,412 pairs r5py reaches are unreachable here, mostly because of the 1.2 km walking limit; 7% of transit commuters (5,774) live in such pairs and are not on the map.

**Not yet checked against ridership.** The agencies publish route ridership; comparing boardings by route would test the pattern (`TODO` find and catalog the sources).

**To rerun,** from the repository folder: the fetch scripts of the LODES, travel-mode and travel-time datasets, then `python library/maps/puget-sound-commute-transit-routes/transit_assign.py` (about 15 seconds) and `map.py` (it also needs the road map's `assign.py` output for the grey roads). The stop-by-stop loads stay in `raw/`.

## Limits

- **Shared corridors go to one line.** Where several lines serve the same stops, every rider takes the line with the shortest wait instead of whichever comes first. Corridor totals (the map) are not affected, but per-route totals are: the 1 Line and 2 Line share track north of downtown Seattle, so their split here is not meaningful, nor is the split among buses sharing a street. The standard fix is the "optimal strategies" model of Spiess and Florian (1989), which shares riders among common lines by frequency.
- **Transit share by home tract.** As on the car map, a tract's transit share applies to all its residents' commutes wherever they go, so transit trips to suburban jobs are overstated and trips into downtown understated. A trip-by-trip mode choice model is the next step (see the car map's Next steps).
- **No crowding or reliability.** Everyone takes the quickest scheduled path; full buses and late trains don't push anyone elsewhere.
- **Morning only, and timetables from 2027 for 2024 commutes.** Evening trips aren't routed, and service has changed since 2024: for one, the 2 Line runs across Lake Washington in these timetables, which it didn't in 2024 (`TODO` cite the opening date).
- **Straight lines.** Stretches between stops are drawn straight, so long express runs and ferries cut across the map instead of following roads or water.
- **Same-tract commutes are left out,** as are commutes from or to outside the three counties.
- **Terms.** The network comes from the agencies' feeds. King County's terms allow derived works with the credit line below; Sound Transit's terms (also covering the Community Transit and Pierce Transit files) don't say whether derived data may be republished (`TODO` a maintainer, as for the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md)). So the stop-by-stop loads stay in `raw/`; the maps and route totals here are summaries.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Observed 2024 commute flows between tracts, and the tract points | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | raw/tract_flows_full_2024.csv; tracts.csv | 2026-12-08 | TODO |
| Share of each tract's workers who take public transportation | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS 2020-2024) | B08301_010 / B08301_001 | 2026-12-08 | TODO |
| Transit routes, stops and timetables | Agency GTFS feeds in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | feeds.csv | 2026-12-08 | TODO |
| r5py transit times used in the check | [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | raw/travel_times.csv transit_min | 2026-12-08 | TODO |
| Optimal strategies: a frequency-based transit assignment that shares riders among lines with common stops | Spiess, H. and Florian, M. (1989), "Optimal strategies: A new assignment model for transit networks", Transportation Research Part B 23(2), 83-102, https://doi.org/10.1016/0191-2615(89)90034-9 (DOI not yet checked) | TODO page (not opened by our agent) | 2026-12-08 | TODO |
| Riders, boardings and passenger-km by route; demand routed; time check | This map: transit_assign.py | route_totals.csv; demand_summary.csv; time_check.csv | 2026-12-08 | TODO |

Credits: Transit scheduling, geographic, and real-time data provided by permission of King County. Schedule data from Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries and Seattle Center Monorail, provided "as is". Roads © OpenStreetMap contributors (ODbL).
