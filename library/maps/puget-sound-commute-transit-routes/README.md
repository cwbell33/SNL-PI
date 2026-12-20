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
script: [transit_assign.py, map.py, compare_ridership.py, route_characteristics.py]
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

**Check against Metro's ridership.** `compare_ridership.py` compares the model's morning commute boardings by route with King County Metro's average weekday rides by route in fall 2024 ([dataset](../../datasets/king-county-metro-route-ridership/README.md), from Metro's 2025 System Evaluation). The two measure different things (the model counts only commuters between tracts boarding for 6:45-8:45 a.m. service; Metro counts every ride all day), so the test is whether the model ranks routes the way the counts do ([ridership_fit.csv](ridership_fit.csv), [ridership_comparison.csv](ridership_comparison.csv)):

| Metro routes | Routes in both | Rank correlation | Model as a share of Metro's rides: median (middle half) |
| --- | --- | --- | --- |
| All matched | 99 | 0.76 | 26% (11% to 46%) |
| RapidRide | 8 | 0.26 | 36% (31% to 42%) |
| Other routes | 81 | 0.70 | 24% (11% to 40%) |
| DART and shuttles (600-999) | 10 | 0.63 | 54% (15% to 135%) |

![Model boardings by route against King County Metro's ridership](figure-ridership.png)

- **The ranking mostly holds:** busy Metro routes get many model riders and quiet ones few (rank correlation 0.76). A morning commute share of about a quarter of all-day rides is plausible, since the evening trip home and non-work trips are not counted, but no source here measures it.
- **Peak-only commuter routes come out high** (for example 269, 111, 204 and 224, at 1.5 to 3 times Metro's all-day rides), as expected when the model counts only peak commuters and gives each rider the quickest path.
- **Some local routes on shared streets come out very low** (routes 13, 2 and 3 get 9 to 45 model riders against 1,400 to 3,900 Metro rides). This is the shared-corridor problem: riders go to whichever line on the street has the shortest wait. Within RapidRide the ranking is weak (0.26 over eight lines).
- **Different years, different networks:** 23 Metro routes in the fall 2024 table (20,167 rides) have no model riders, and 24 routes in the 2027 timetables (14,837 model boardings) aren't in Metro's table. Some were renumbered or restructured between 2024 and 2027; others, such as Sound Transit Express routes that Metro operates (500s) and the First Hill Streetcar, are not in Metro's table at all. Routing on fall 2024 timetables would make a cleaner test (`TODO`: archived feeds are available from feed archives such as the Mobility Database).
- **Other agencies not checked yet:** Sound Transit, Community Transit and Pierce Transit report route ridership in PDF reports (`TODO`).

**Route characteristics.** `route_characteristics.py` describes each of the 248 routes running in the 6:45-8:45 a.m. window ([route_characteristics.csv](route_characteristics.csv)), as inputs for route and mode choice:

- **From the timetables:** peak trips per hour in the busier direction and the matching headway; scheduled speed (straight-line distance between consecutive stops over scheduled running time, so it understates winding routes); and mode, with flags for rail, bus, bus rapid transit (RapidRide, Swift) and ferry. There are 208 regular bus routes, 11 bus rapid transit lines, 3 light rail lines, 2 Sounder lines, 2 streetcars, the monorail and 21 ferry and water taxi routes. Median scheduled speeds: Sounder 56 km/h, light rail 46, regular buses 22 (express buses on freeways raise it), bus rapid transit 22, ferries 14, streetcars 9.
- **From Metro's 2025 System Evaluation (Metro routes only):** weekday percent of trips late (headway adherence for RapidRide) and trip delivery, from the [Metro dataset](../../datasets/king-county-metro-route-ridership/README.md). Sound Transit, Community Transit and Pierce Transit don't publish these by route in anything we have (`TODO`).
- **From the model, crowding:** for each stretch between two stops, all modelled morning commuters against the combined capacity of every trip serving it in the window, using **assumed** capacities per trip (`CAPACITY_PER_TRIP`: 60 on a regular bus, 90 on bus rapid transit, 600 on a light rail train, 900 on Sounder; `TODO` source them), and for each route the share of its passenger-km on over-full stretches. 55 routes have some. They are mostly peak express buses (Pierce Transit 590 and 594, Metro 270, Sound Transit Express 545 and 542, Community Transit's 500 series). Those often run articulated or double-deck buses, so a 60-person capacity overstates their crowding, while the model counts only commuters between tracts, which understates it. Metro itself found no chronically crowded routes in its 2025 evaluation.

- **Crowding with riders beyond commuters (Metro routes):** each Metro route's average weekday rides, less twice its modelled morning commute boardings, are its riders who aren't commuting between tracts (errands, school, commutes the model leaves out); [NHTS 2022](../../datasets/nhts-2022-transit-time-of-day/README.md) says 15.5% of such weekday transit trips start between 6:45 and 8:44 a.m. (95% interval 8% to 25%; national). Adding those riders, spread along each route like its commuters, raises Metro routes' morning loads by a median of 21% (`metro_scale_factor`, middle half 1.00 to 1.62, 83 routes with at least 50 modelled boardings), and the routes with some passenger-km over capacity from 55 to 67 (`share_of_passenger_km_over_capacity_with_other_metro_riders`). Other agencies' routes keep commuters only, for want of route ridership.

**Used in mode choice.** `transit_assign.py --skims` breaks the quickest transit trip between every pair of tracts into minutes riding, waiting and walking, boardings, minutes on rail, expected minutes late (Metro routes, from the table above) and minutes on crowded stretches (`route_characteristics.py` writes those stretches, with Metro's other riders added, to raw/crowded_stretches.csv). The [mode-choice model](../../analysis/puget-sound-commute-mode-choice/README.md) fits on these. The trip tables stay in raw/ (built from the agencies' feeds). Each trip's waiting is also split into the first boarding's (`wait_first_min`) and later boardings' (`wait_transfer_min`), and `--path-weights WAIT,WALK,BOARDING` chooses paths on a cost where a minute of waiting or walking counts that many minutes of riding and each boarding adds minutes (default 1,1,0, the quickest on the clock; trips are still reported in clock minutes). Such runs write only tagged trip tables and leave the base files alone. Each trip also carries the waiting it would have at midday, in the PM peak, in the evening and at night (`wait_midday_min`, `wait_pm_min`, `wait_evening_min`, `wait_night_min`: half the headway at each boarding, from the route's departures at that stop in that part of the day, at most 30 minutes, which is also what no service counts as); `--offpeak-weight W` adds their mean to the cost paths are chosen on. `route_headways.csv` gives each route's typical headway by part of the day (the median over its stops of the departures, averaged over directions; blank where it does not run), and a `--more-service` run also prints the added revenue hours over the whole weekday.

**Driving to transit (park-and-ride).** The network also holds the 2025 lots in [PSRC's park-and-ride database](../../datasets/psrc-park-and-ride-lots/README.md) (163 lots in the three counties; 160 reach the road network). Each lot links to stops within 0.4 km on foot (`LOT_WALK_KM`, our **assumption**), and the drive from each home tract to each lot is the road model's 7-8 a.m. time ([road map](../puget-sound-commute-road-volumes/README.md), raw/lot_skims.npz). For each pair of tracts, `--skims` also writes the quickest trip that drives to a lot and boards at least one transit vehicle (raw/pnr_skims.csv), among lots whose drive is at most half the congested drive to work (`DRIVE_SHARE_MAX`, our **assumption**; without it, trips drove most of the way and walked from a lot near work). 578,081 tract pairs have such a trip; 99,783 of them have no transit trip on foot. The median trip drives 14.6 minutes and rides 47.4, with 2 boardings. The lots chosen most often are Angle Lake, Federal Way Transit Center, Northgate, Mercer Island, Tukwila International Boulevard, Shoreline North and Tacoma Dome. With `--demand`, the file's `pnr_riders` column is routed from home to the lot by car and on by transit, and the riders parking at each lot are written to `pnr_lot_use<tag>.csv`. Lot capacity is not enforced: every rider can park.

**Check against PSRC's lot counts.** `compare_lots.py _mode_choice` compares the commuters the [mode-choice model](../../analysis/puget-sound-commute-mode-choice/README.md) sends to each lot with the cars PSRC counted there in 2025 ([lot_use_fit_mode_choice.csv](lot_use_fit_mode_choice.csv); modelled riders by lot in [pnr_lot_use_mode_choice.csv](pnr_lot_use_mode_choice.csv)). The model was not fitted to these counts. They measure different things: the model counts only morning commuters between tracts in the three counties, at 2020-2024 Census rates; PSRC counts parked cars on a weekday, whatever the trip.
- **The total is close:** 13,779 modelled park-and-ride commuters against 18,497 cars counted at the same 160 lots (0.74).
- **The right lots, mostly:** correlation 0.71 by lot (rank correlation 0.60); 11 of PSRC's 20 busiest lots are among the model's 20 busiest.
- **But riders bunch at one lot per area.** Every rider takes the single quickest lot and lots never fill, so the model overfills some lots and leaves their neighbours nearly empty: Lynnwood City Center 2,116 modelled against 1,667 spaces, Federal Way Transit Center 1,928 against 991, Shoreline North 1,387 against 494, while Mountlake Terrace's garage (652 cars counted) and Shoreline South (462) get about 13 each. 17 lots get more modelled commuters than they have spaces, 3,089 over in all. Along a corridor the totals come closer than lot by lot.
- **Sounder and Tacoma lots get too few:** Tacoma Dome 381 against 1,011 counted, Puyallup 245 against 679.

The lot-by-lot comparison stays in raw/ until PSRC's terms of reuse are confirmed.

**Scenario: Route 48 bus lanes like Route 8's on Denny Way.** King County Metro reports that since the Denny Way bus lane was extended in August 2026, Route 8's eastbound travel times on Denny Way improved by up to 28%, up to about 2 minutes a trip on average, compared with the year before. Its on-time performance reached 82% in October 2026, and ridership rose 11.5% from October 2025, though Seattle also added Route 8 service in the August 2026 service change, so that rise can't be credited to the lane alone. [scenarios/route48_bus_lanes.csv](scenarios/route48_bus_lanes.csv) applies the same to Route 48 in the morning timetable, in both directions:
- **Speed:** 28% off scheduled riding time on its two slowest stretches, Montlake to the U District (East Montlake Pl E to NE 50th and 52nd St, 10 to 14 km/h) and 23rd Ave in the Central District (S Jackson St to E John St, 13 to 16 km/h). The stretches are our choice, not an SDOT plan.
- **Reliability:** 10% fewer late trips. Route 8 went from 20% of weekday trips late in 2024 (Metro's table above) to at most 18% in October 2026 (82% on time; early trips also count as not on time), a cut of at least a tenth. Route 48 was already one of Metro's most reliable routes (9% late), so this takes it to about 8%.

Run with `transit_assign.py --speed-up scenarios/route48_bus_lanes.csv --skims --tag _route48`, then the mode-choice model's `scenario.py _route48` (its version with congestion and a lateness term), then `transit_assign.py --demand library/analysis/puget-sound-commute-mode-choice/raw/od_transit_riders_route48.csv --speed-up ... --tag _route48_mode_choice`:
- **The 48 gets 6.5 minutes faster end to end:** 38.5 to 32.0 scheduled minutes riding northbound, 40.5 to 34.0 southbound. The reliability change is worth far less: about 0.07 fewer minutes late a trip, 0.2 minutes of riding at the model's weight of 3.
- **Few commutes between tracts use it:** the quickest transit trip improves for 1,923 tract pairs with 5,141 car and transit commuters, by the equivalent of 2.1 minutes of riding on average ([scenario_route48.csv](../../analysis/puget-sound-commute-mode-choice/scenario_route48.csv)).
- **So the mode shift is small:** 44 more transit commuters (79,604 to 79,648, with park-and-ride) and about 10 fewer cars in the 7-8 a.m. hour. That is far below what the road model can resolve, so it wasn't rerouted.
- **Route 48 gains riders, mostly from other routes:** its morning commuter boardings rise from 640 to 811 (+27%; [route_totals_route48_mode_choice.csv](route_totals_route48_mode_choice.csv) against [route_totals_mode_choice.csv](route_totals_mode_choice.csv)), while the 45 loses 51, the 8 loses 38 and the 2 and 1 Lines lose 20 and 15. All-or-nothing routing sends every rider to the quickest path, so it likely overstates this switching.
- **What this leaves out:** trips other than morning commutes between tracts, which Metro's all-day ridership counts; a bus lane taking a general lane, which would slow cars on 23rd Ave and Montlake; reliability beyond late arrivals (the spread of travel times, missed transfers); and the 28% is Route 8's best case ("up to").

**A new rail line (2026-12-17).** `transit_assign.py --new-line FILE` adds a line as a branch of an existing route: by default the 1 Line's trains from the south continue at SODO onto the new stations, and the rest of the 1 Line keeps running north from SODO with its own headway. Each station can carry extra minutes for depth and for particular transfers. It was added to compare the [Ballard Link alternatives](../../analysis/ballard-link-alternatives/README.md); built without the line, the network reproduces the base trips exactly.

**Whole lines for a future network (2026-12-20).** `transit_assign.py --add-lines FILE` adds whole lines, run both ways, from a table of their stations, ride times and headways (peak, off-peak and night; each window takes the headway of the part of the day its midpoint falls in). A station named by several lines is one stop, so changing lines there costs only the wait. Where added light rail lines run from the same station to the same next one, the wait pools all their trains (a rider takes whichever comes first), as do the departures counted for other times of day. The lines replace nothing by themselves: take today's routes off with `--more-service` and `trips_change` -1. It was added for the [2046 Sound Transit network](../../analysis/ballard-link-alternatives/README.md) (`network_2046.py` writes the table).

**To rerun,** from the repository folder: the fetch scripts of the LODES, travel-mode and travel-time datasets, then `python library/maps/puget-sound-commute-transit-routes/transit_assign.py` (about 15 seconds) and `map.py` (it also needs the road map's `assign.py` output for the grey roads); for the ridership check, the Metro ridership dataset's fetch.py and then `compare_ridership.py`. For park-and-ride, the PSRC lot dataset's fetch.py and the road map's `equilibrium.py --skims-only --lots-only` first; for the lot check, `compare_lots.py _mode_choice` after the mode-choice model's `--demand` run. The stop-by-stop loads stay in `raw/`.

## Where this stands (2026-12-18)

`transit_assign.py` is shared by the commute, non-commute, full-day and Ballard Link work.

**Added on this branch:**
- `--new-line`: a new rail line as a branch of an existing one.
- `--add-lines`: whole lines for a future network (the 2046 Sound Transit network).
- `--station-minutes`: a test option.
- `--access-points`, with `access_points.py`: block-group start and end points. This is an option and isn't used by the adopted models; it doesn't write skims yet.
- On every run, boardings by stop, split by how riders reached the platform (`raw/stop_boardings<tag>.csv`).

**Timings:** one part of the day without skims takes about 15 seconds, or about 75 seconds with access points.

**Inputs:** the raw inputs are listed under "Where this stands" in the full-day model's README. None of the map's `raw/` outputs are committed.

**Open:** routing over several paths, a transfer cost, and skims from access points.

## Limits

- **Shared corridors go to one line.** Where several lines serve the same stops, every rider takes the line with the shortest wait instead of whichever comes first. Corridor totals (the map) are not affected, but per-route totals are: the 1 Line and 2 Line share track north of downtown Seattle, so their split here is not meaningful, nor is the split among buses sharing a street. The standard fix is the "optimal strategies" model of Spiess and Florian (1989), which shares riders among common lines by frequency.
- **Transit share by home tract.** As on the car map, a tract's transit share applies to all its residents' commutes wherever they go, so transit trips to suburban jobs are overstated and trips into downtown understated. A trip-by-trip mode choice model is the next step (see the car map's Next steps).
- **No crowding or reliability.** Everyone takes the quickest scheduled path; full buses and late trains don't push anyone elsewhere.
- **Park-and-ride lots never fill, and each rider uses one lot.** Every rider drives to the quickest lot whose drive is at most half the drive to work (an assumption), so riders bunch at a few lots (see the check above). Capacity limits, or spreading riders over nearby lots by a lot-choice model, are the usual fixes. The 0.4 km walk from lot to stop is also an assumption.
- **Morning only, and timetables from 2027 for 2024 commutes.** Evening trips aren't routed, and service has changed since 2024: for one, the 2 Line runs across Lake Washington in these timetables, which it didn't in 2024 (`TODO` cite the opening date).
- **Straight lines.** Stretches between stops are drawn straight, so long express runs and ferries cut across the map instead of following roads or water.
- **Same-tract commutes are left out,** as are commutes from or to outside the three counties.
- **Terms.** The network comes from the agencies' feeds. King County's terms allow derived works with the credit line below; Sound Transit's terms (also covering the Community Transit and Pierce Transit files) don't say whether derived data may be republished (`TODO` a maintainer, as for the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md)). So the stop-by-stop loads stay in `raw/`; the maps and route totals here are summaries.


**Access points option (2026-12-18).** `access_points.py` writes [access_points.csv](access_points.csv): one point per census block group, placed and weighted by its workers and jobs (LODES 2024). `transit_assign.py --access-points access_points.csv` then starts and ends each tract's trips at those points, split by weight, instead of at the tract's single point. It doesn't yet write skims.

**Station-type test option (2026-12-18).** `transit_assign.py --station-minutes FILE` adds minutes to (or takes them off) each light rail boarding at the named stops, in route choice only. It's used by the full-day model's link_station_fit.py, which found these terms don't improve the fit to Sound Transit's station counts. Every run also writes `raw/stop_boardings<tag>.csv`, boardings by route and stop.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Route 8 after the Denny Way bus lane extension (August 2026): eastbound Denny Way travel times up to 28% better, up to about 2 minutes a trip; 82% on time in October 2026; ridership up 11.5% since October 2025; added Route 8 service in the August 2026 service change | King County Metro, "Denny Way's new bus lane is performing well" (9 December 2026), https://kingcountymetro.blog/2026/12/09/denny-ways-new-bus-lane-is-performing-well-learn-what-the-data-shows/ | Text and bullet list (comparison months for travel times not stated) | 2026-12-10 | TODO |
| Observed 2024 commute flows between tracts, and the tract points | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | raw/tract_flows_full_2024.csv; tracts.csv | 2026-12-08 | TODO |
| Share of each tract's workers who take public transportation | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS 2020-2024) | B08301_010 / B08301_001 | 2026-12-08 | TODO |
| Transit routes, stops and timetables | Agency GTFS feeds in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | feeds.csv | 2026-12-08 | TODO |
| r5py transit times used in the check | [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | raw/travel_times.csv transit_min | 2026-12-08 | TODO |
| Optimal strategies: a frequency-based transit assignment that shares riders among lines with common stops | Spiess, H. and Florian, M. (1989), "Optimal strategies: A new assignment model for transit networks", Transportation Research Part B 23(2), 83-102, https://doi.org/10.1016/0191-2615(89)90034-9 (DOI not yet checked) | TODO page (not opened by our agent) | 2026-12-08 | TODO |
| Metro percent of trips late and trip delivery by route | [king-county-metro-route-ridership](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_reliability.csv | 2026-12-09 | TODO |
| Route frequency, speed, mode and modelled crowding | This map: route_characteristics.py | route_characteristics.csv | 2026-12-09 | TODO |
| Share of weekday non-commute transit trips starting 6:45-8:44 a.m. (15.5%) | [nhts-2022-transit-time-of-day](../../datasets/nhts-2022-transit-time-of-day/README.md) (FHWA, NHTS 2022) | transit_window_share.csv | 2026-12-09 | TODO |
| King County Metro average weekday rides by route, fall 2024 | [king-county-metro-route-ridership](../../datasets/king-county-metro-route-ridership/README.md) (Metro 2025 System Evaluation, Table 18) | rides_fall_2024 | 2026-12-08 | TODO |
| Comparison with Metro's ridership | This map: compare_ridership.py | ridership_fit.csv; ridership_comparison.csv; figure-ridership.png | 2026-12-08 | TODO |
| Park-and-ride lots: location, spaces and cars parked, 2025 | [psrc-park-and-ride-lots](../../datasets/psrc-park-and-ride-lots/README.md) (PSRC Park and Ride database) | capacity; occupancy; lat; lon | 2026-12-10 | TODO |
| Comparison with PSRC's lot counts | This map: compare_lots.py | lot_use_fit_mode_choice.csv; pnr_lot_use_mode_choice.csv | 2026-12-10 | TODO |
| Riders, boardings and passenger-km by route; demand routed; time check | This map: transit_assign.py | route_totals.csv; demand_summary.csv; time_check.csv | 2026-12-08 | TODO |

Credits: Transit scheduling, geographic, and real-time data provided by permission of King County. Schedule data from Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries and Seattle Center Monorail, provided "as is". Roads © OpenStreetMap contributors (ODbL).
