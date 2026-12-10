---
title: Commute car trips on each road in the Seattle metro area (2024)
type: map
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
layers: [OpenStreetMap drivable roads, LODES 2024 commute flows routed by all-or-nothing assignment, ACS 2020-2024 travel modes and departure times by tract]
data_year: 2024
boundaries: None drawn. Roads only, for King, Pierce and Snohomish counties; roads outside the three counties are shown in light grey for context.
projection: UTM zone 10N (EPSG:32610), kilometres
script: [assign.py, equilibrium.py, bottlenecks.py, map.py, compare_counts.py]
---

## What it shows

Every road segment in King, Pierce and Snohomish counties, coloured and sized by how many commute car trips use it on a weekday if each driver takes the fastest route with no traffic. Darker and thicker means more trips.

- **Commuters:** the observed 2024 home-to-work flows between census tracts from Census LODES ([dataset](../../datasets/puget-sound-commute-flows-lodes/README.md)): 1,638,332 commuters, each making two trips (to work and back).
- **Car trips:** each commuter counts as their home tract's vehicles per worker, from how the tract's workers get to work ([travel modes by tract](../../datasets/puget-sound-tract-commute-modes/README.md), ACS 2020-2024). Across the three counties that is 0.62 vehicles per worker: 58% drive alone and 8% carpool, while 5% take transit, 3% walk and 24% work from home. Tracts range from 0.08 to 0.89.

![Commute car trips on each road, King, Pierce and Snohomish counties](map-region.png)

![Commute car trips on each road, Seattle and the Eastside](map-central.png)

**What stands out:**
- **I-5 carries the most.** Its busiest segment gets about 130,000 commute car trips a day, and it takes 31% of all commute vehicle-kilometres ([top_roads.csv](top_roads.csv)). I-405 is next with 12% (up to about 91,000 trips on a segment), then SR 167 (7%), I-90 (3%) and SR 520 (3%).
- **Lake Washington funnels Eastside commutes** onto two bridges: up to about 59,000 commute car trips a day on SR 520 and 38,000 on I-90.
- In all, these commutes add up to about 56 million vehicle-kilometres per weekday: two-thirds of the 86 million if every commuter drove.

**How it's made** (method: all-or-nothing assignment, the simplest standard way to load trips onto a road network; Sheffi 1985):
1. `assign.py` reads the drivable roads (motorways down to residential streets, without private roads or parking aisles) from the OpenStreetMap file in the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md), and splits them at intersections: 293,522 segments.
2. Each segment's driving time uses its OpenStreetMap speed limit where tagged (48% of segments) and otherwise a default for its class (`DEFAULT_MPH` in assign.py: 60 mph for motorways down to 25 mph for residential streets). **The defaults are our assumptions,** not from a source.
3. Each tract's point is attached to the nearest road. For every home tract, the fastest route to every work tract is found, and that pair's commuters are added to each segment on the route, weighted by the home tract's vehicles per worker. Evening trips are routed separately from work to home, because one-way streets differ.
4. `map.py` draws the maps.

Vehicles per worker count a carpooler as a fraction of a car (half for a 2-person carpool, and so on); for carpools of 5-6 and 7 or more we assume 5.5 and 7 people. Taxi or ride-hailing riders and motorcyclists count one vehicle each.

**Check against the earlier car times:** across 734,451 tract pairs, the fastest times on this network correlate at 0.99 with the r5py car times in the travel-time dataset, but are about 15% shorter: the median ratio is 0.85, and the median difference is 5.8 minutes ([time_check.csv](time_check.csv)). The two use different speed rules. What matters here is which route is fastest, and the near-perfect correlation suggests the two rank routes alike.

**Check against traffic counts.** `compare_counts.py` matches the map's road segments to 1,058 WSDOT count locations on state highway main lines (2025 annual average daily traffic, both directions; [dataset](../../datasets/wsdot-traffic-counts-puget-sound/README.md)) and 1,477 SDOT counts on Seattle arterials (average weekday traffic from the 2024 snapshot, leaving out estimates and counts flagged COVID; [dataset](../../datasets/seattle-arterial-traffic-volumes-2024/README.md)). On divided roads it adds the nearest segment in each direction of travel. Results ([count_fit.csv](count_fit.csv)):

| Roads | Counts matched | Rank correlation with counts | Commute car trips as a share of the count (median) |
| --- | --- | --- | --- |
| Interstates (WSDOT) | 219 | 0.82 | 67% |
| Other state routes (WSDOT) | 828 | 0.85 | 31% |
| Seattle arterials (SDOT) | 1,474 | 0.53 | 11% |
| All | 2,521 | 0.76 | 20% |

![Commute car trips on the map against traffic counts](figure-counts.png)

- **The ranking holds on highways.** Where WSDOT counts more traffic, the map mostly puts more commute car trips (rank correlation 0.82 on interstates, 0.85 on other state routes). On Seattle arterials it is much weaker (0.53), as expected with one starting point per tract and no traffic to push drivers off the freeway.
- **Freeways still get too much.** Commutes are only part of traffic, so commute car trips should be well below the counts. Counting cars instead of every commuter brought interstates down from 96% of the counts to 67%, but they remain far above other state routes (31%) and arterials (11%), and I-405 is at 93% (I-5 68%, I-90 24%). All-or-nothing assignment piles every driver onto the fastest road, usually the freeway; equilibrium assignment, which lets congestion spread traffic, is the standard correction.
- **What the check doesn't cover:** commute trips and counts aren't the same thing, so no share is "right"; WSDOT's figures are 2025 averages over all days and SDOT's come from counts made between 2013 and 2024; and Seattle segments on state routes take WSDOT's counts, so the two sources overlap a little. 26% of I-90 locations get no commute trips: all 11 are between mileposts 33 and 51, east of North Bend toward Snoqualmie Pass, where no tract-to-tract commute in the three counties is routed; the 33,000 to 38,000 vehicles a day counted there are other traffic.

**Time of day.** The Census asks workers what time they left home for work ([departure times by tract](../../datasets/puget-sound-tract-departure-times/README.md), ACS 2020-2024). Across the three counties the busiest hour to leave is 7:00 to 7:59 a.m., with 21.7% of workers who don't work from home.

![When commuters leave home for work](figure-departures.png)

`assign.py` splits each home tract's morning car trips by that tract's own mix of departure times, so a tract where people leave early adds more to the early bands. The maps below show the morning car trips of people who leave home between 7:00 and 7:59.

![Morning commute car trips leaving home 7:00-7:59 a.m., King, Pierce and Snohomish counties](map-peak-region.png)

![Morning commute car trips leaving home 7:00-7:59 a.m., Seattle and the Eastside](map-peak-central.png)

**Peak-hour check.** SDOT's data has a morning peak-hour volume (`AMPK`) for 1,161 of the Seattle segments; we take it to be the busiest morning hour, both directions, though SDOT doesn't define it. Against the commute car trips leaving home 7:00 to 7:59, the rank correlation is 0.47 and the median share is 14% (1,159 segments matched; [count_fit.csv](count_fit.csv)). That is weaker than the all-day check on the same streets (0.53). Two reasons are built in: leaving home at 7:30 doesn't mean being on a given street at 7:30, and SDOT's peak hour is whichever hour was busiest on that street.

**Congestion in the morning peak hour.** `equilibrium.py` routes the same 7:00-7:59 a.m. commute car trips (222,123 cars) with congestion. Each road direction gets an hourly capacity: its lanes from OpenStreetMap (tagged on all freeways and most main roads; one lane each way assumed elsewhere, and freeway main lines taken as at least two lanes each way, because one-lane tags on short pieces otherwise became false bottlenecks) times a per-lane figure for its road type, from 1,900 cars an hour on a freeway lane to 600 on a collector. **The per-lane capacities are our planning-level assumptions** (`CAPACITY_PER_LANE` in equilibrium.py; `TODO` source them). Travel time rises with traffic by the Bureau of Public Roads curve, t = t0 × (1 + 0.15 × (volume/capacity)^4), and drivers are moved to faster routes until none could save time by switching: Wardrop's user equilibrium, solved with the Frank-Wolfe algorithm (Sheffi 1985). The run stopped after 15 rounds with a relative gap of 0.46% ([congestion_iterations.csv](congestion_iterations.csv)).

Two choices keep each tract's single loading point from creating false jams: residential and unclassified streets are left uncongested, as connectors are in regional models (in a first run they carried 86% of all delay); and each work tract's arrivals are spread over up to four points placed where its jobs are (job-weighted clusters of its census blocks, from LODES), so one street doesn't take a whole job centre's traffic.

Peak-hour commute cars against road capacity ([capacity_by_road_type.csv](capacity_by_road_type.csv)), with free-flow routing and at equilibrium:

| Road type | Share of capacity used, free-flow | at equilibrium | Road-direction km over capacity, free-flow | at equilibrium |
| --- | --- | --- | --- | --- |
| Freeways | 34.2% | 32.4% | 188 | 172 |
| Freeway ramps | 28.0% | 24.5% | 54 | 49 |
| Primary arterials | 20.4% | 22.3% | 106 | 122 |
| Secondary arterials | 9.6% | 11.1% | 78 | 77 |
| Collectors | 4.1% | 4.6% | 32 | 25 |

![How full each road is with 7-8 a.m. commuters, at equilibrium](map-crowding-central.png)

![Morning commute car trips with congestion, King, Pierce and Snohomish counties](map-congested-region.png)

- **Congestion moves traffic onto arterials.** The freeway share of vehicle-km falls from 71% to 67%, and the worst stretch of I-5 drops from 6.3 times capacity to 1.8 ([congestion_summary.csv](congestion_summary.csv)).
- **Trips take longer:** the average peak-hour commute by car rises from 21.3 to 24.7 minutes (91,266 vehicle-hours against 78,754 without congestion).
- **It matches the counts better.** Rank correlations rise from 0.80 to 0.82 on interstates, 0.85 to 0.88 on other state routes, 0.56 to 0.59 on Seattle arterials (all-day counts) and 0.51 to 0.53 against SDOT's morning peak-hour counts ([congestion_count_fit.csv](congestion_count_fit.csv)).

**Bottlenecks.** Averages hide where congestion actually is, so `bottlenecks.py` finds each continuous stretch of one road, in one direction, where the 7-8 a.m. commute cars at equilibrium exceed capacity, and ranks the stretches by the delay they cause (vehicle-hours lost on the stretch; [bottlenecks.csv](bottlenecks.csv)). There are 662 such stretches; together they hold 9,345 of the 10,775 vehicle-hours of delay, and the worst 20 hold 6,711. The places named are the nearest of a list of city centres to each end, only to say roughly where a stretch is.

| Rank | Road | Direction | Roughly from-to | km | Delay, vehicle-hours | Peak cars an hour / capacity |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | I-5 | southbound | Shoreline to Seattle | 18.0 | 1,450 | 10,039 / 5,700 (1.76) |
| 2 | I-5 | northbound | Tukwila to Seattle | 15.7 | 902 | 11,778 / 7,600 (1.55) |
| 3 | I-405 | southbound | Bothell to Bellevue | 18.0 | 900 | 11,906 / 7,600 (1.57) |
| 4 | I-5 | northbound | Federal Way to Tukwila | 17.9 | 869 | 11,994 / 7,600 (1.58) |
| 5 | I-405 | northbound | Renton to Bellevue | 16.6 | 839 | 9,367 / 5,700 (1.64) |
| 6 | SR 167 | northbound | Auburn to Kent | 10.1 | 349 | 8,358 / 5,700 (1.47) |
| 7 | SR 167 | northbound | Puyallup to Auburn | 11.6 | 318 | 7,457 / 5,700 (1.31) |
| 8 | I-5 | northbound | Tacoma to Federal Way | 7.7 | 261 | 11,267 / 7,600 (1.48) |
| 9 | I-405 | southbound | Bellevue to Renton | 7.4 | 103 | 5,472 / 3,800 (1.44) |
| 10 | SR 99 | northbound | Seattle | 2.6 | 83 | 5,493 / 3,800 (1.45) |

![The 20 worst morning commute bottlenecks](map-bottlenecks.png)

- **Five freeway stretches dominate:** I-5 into Seattle from both directions, I-5 from Federal Way, and I-405 into Bellevue from both directions each lose 840 to 1,450 vehicle-hours in the hour; after them come SR 167 northbound through the Kent Valley and I-5 north of Tacoma.
- **The pattern is commuting toward the job centres:** almost every top bottleneck runs toward Seattle or Bellevue.
- **Read the numbers as relative.** Only commuters are on the road and capacities are assumptions, so the ranking is more reliable than the delay figures.

**Arterial and collector bottlenecks.** Freeways hold 73% of bottleneck delay (6,794 vehicle-hours), so they fill the top of the overall list; arterials and collectors have far more bottleneck stretches (526) but each is short and loses little time (1,557 vehicle-hours together). [bottlenecks_arterial.csv](bottlenecks_arterial.csv) ranks them on their own:

| Arterial rank (overall) | Road | Direction | Roughly | km | Delay, vehicle-hours | Peak cars an hour / capacity | Possible loading artifact |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (19) | SR 161 | northbound | Puyallup | 4.0 | 50 | 2,268 / 1,600 (1.42) | |
| 2 (21) | SR 204 | southbound | Everett | 2.7 | 42 | 1,174 / 800 (1.47) | |
| 3 (34) | SR 161 | northbound | Puyallup | 3.6 | 26 | 1,028 / 800 (1.28) | |
| 4 (35) | SR 9 | southbound | Everett to Mill Creek | 3.9 | 24 | 1,112 / 800 (1.39) | |
| 5 (40) | Sahalee Way NE | northbound | Sammamish to Redmond | 1.5 | 23 | 1,118 / 700 (1.60) | |
| 6 (43) | Avondale Road NE | southbound | Redmond | 0.4 | 22 | 1,573 / 700 (2.25) | yes |
| 7 (44) | 24th Avenue South | northbound | Kent to Tukwila | 0.2 | 22 | 1,464 / 600 (2.44) | yes |
| 8 (48) | SR 164 | westbound | Auburn | 5.3 | 20 | 842 / 700 (1.20) | |
| 9 (50) | SR 9 | southbound | Mill Creek to Bothell | 3.0 | 20 | 1,828 / 1,600 (1.14) | |
| 10 (51) | Republican Street | westbound | Seattle | 0.1 | 19 | 1,423 / 600 (2.37) | yes |

![The 20 worst arterial and collector bottlenecks](map-bottlenecks-arterial.png)

- **The worst arterial bottlenecks are suburban state highways:** 11 of the top 20 are numbered state routes (SR 161 in Puyallup, SR 204 and SR 9 in Snohomish County, SR 164 near Auburn), two-lane roads carrying commutes between suburbs and toward the freeways.
- **Possible loading artifacts are flagged.** A stretch under 1 km that starts or ends within 400 m of a point where a tract's trips enter the network may be jammed only because the model puts that whole tract's trips there; short, very full stretches like Republican Street in Seattle or 24th Avenue South are likely such cases. The flag is broad: in denser areas most short stretches are near a loading point, so 366 of the 526 arterial stretches (804 vehicle-hours) are flagged. Of the overall top 20, only one is (an unnamed ramp near Puyallup).
- **Arterials are where this model is weakest:** the per-lane capacity stands in for traffic signals, and the traffic missing from the model (school trips, errands, buses, deliveries) makes up more of arterial traffic than of freeway traffic.

**To rerun,** from the repository folder: the fetch scripts of the LODES, travel-time, travel-mode and departure-time datasets, then `python library/maps/puget-sound-commute-road-volumes/assign.py` (needs `python -m pip install osmium`; takes about 3 minutes the first time) and `map.py`; for congestion, `equilibrium.py` after assign.py (about 15 minutes; `--scale` multiplies demand), then `bottlenecks.py`, map.py and compare_counts.py again; for the count check, the fetch scripts of the two count datasets and then `compare_counts.py`. Without the travel-mode data, assign.py counts every commuter as a car; without the departure times, it skips time of day. The segment-level results and the location-by-location comparison stay in `raw/` (about 100 MB, not committed); segments.csv there keeps both car trips and commuters as if all drove.

## Limits

- **Modes by home tract, not by trip.** A tract's car share is applied to all its residents' commutes, wherever they go. In reality transit carries a much larger share of trips into downtown Seattle than to suburban jobs, so this map likely puts too many cars on downtown-bound roads and too few elsewhere. Tract-to-tract mode data (CTPP) and a mode-choice model are the next steps.
- **Working from home.** The 2020-2024 survey average includes the pandemic years, when working from home peaked, so today's share may differ. LODES counts the remote workers' jobs, and the vehicle rate removes them on average.
- **Leaving time, not road time.** Trips are placed in the hour the commuter leaves home, not the hour they pass each road; on long commutes that can be an hour later. Evening trips have no time of day, because the survey doesn't ask when people leave work.
- **Several sources for one trip.** Modes and departure times come from the ACS (2020-2024 averages, by home tract) and are applied to LODES 2024 job flows, as if every job holder commuted like their tract's average worker. Departure times cover workers who don't work from home, of all modes.
- **Commutes only.** Other trips (school, shopping, errands, freight) are left out, so these numbers are not traffic volumes and are lower than traffic counts.
- **No traffic in the all-day maps.** All-or-nothing assignment sends everyone between two places onto the single fastest route, so freeways get more and parallel roads less than in reality. Only the morning peak hour is routed with congestion (equilibrium assignment, in which no driver can save time by switching route; Wardrop 1952).
- **Congestion from commuters only.** School trips, errands and freight also use the roads at 7-8 a.m., so real congestion is higher and spreads more traffic onto arterials than shown. The run also treats an hour's departures as if they were all on the road at once, and its capacities are assumptions.
- **One point per tract.** Each tract's trips start and end at one point, so local streets look empty: only 22% of segments carry 10 or more commuters. Read the map for freeways and arterials, not neighbourhood streets.
- **Same-tract commutes are left out** (40,276 workers), and so are Vashon Island's commuters (3,390), because Vashon has no road link to the mainland without the ferry.

## Next steps

1. **Mode choice by trip.** Replace the home-tract mode shares with a mode-choice model that compares each trip's driving and transit times, fitted to tract-to-tract mode data. **Tract-to-tract travel modes (CTPP), on hold.** Census Transportation Planning Products 2017-2021 (AASHTO) has home-tract-to-work-tract commute flows with travel mode (Part 3 flow tables; tract to tract is among its flow geographies). Its privacy protection swaps values between nearby areas, rounds results and publishes a tract pair only if at least 3 survey respondents made that trip, so it suits patterns over many pairs. Two ways to get it: the CTPP data portal's API, which needs a free API key from registering at ctppdata.transportation.org, or the nationwide Part 3 bulk file, about 18 GB, from https://downloads.transportation.org/CensusData/. `TODO` before using it: the exact flow table and its mode categories, and AASHTO's terms of use. Paused on 2026-12-08; the tract mode shares (step 1) are in use meanwhile.
2. **Congestion, further.** Done for the morning peak hour with commuters only. Next: add other traffic (for example from counts), source the per-lane capacities, load home tracts at several points too (work tracts already are), and feed the congested driving times back into the gravity and mode-choice models.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Observed 2024 commute flows between tracts, and the tract points | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | raw/tract_flows_full_2024.csv; tracts.csv lat, lon | 2026-12-08 | TODO |
| How workers get to work, by tract, and vehicles per worker | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS 2020-2024, B08301) | raw/commute_modes_full.csv; commute_modes_region.csv | 2026-12-08 | TODO |
| Road network, speed limits, one-way streets | OpenStreetMap contributors, Washington extract by Geofabrik, in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | highway, maxspeed, oneway, access tags | 2026-12-08 | TODO |
| All-or-nothing assignment loads each origin-destination flow onto its shortest path | Sheffi, Y. (1985), Urban Transportation Networks: Equilibrium Analysis with Mathematical Programming Methods, Prentice-Hall; free copy from the author: https://sheffi.mit.edu/sites/sheffi.mit.edu/files/sheffi_urban_trans_networks_0.pdf | TODO page | 2026-12-08 | TODO |
| Equilibrium assignment: no driver can cut their travel time by changing route | Wardrop, J. G. (1952), "Some theoretical aspects of road traffic research", Proceedings of the Institution of Civil Engineers 1(3), 325-378, https://doi.org/10.1680/ipeds.1952.11259 | TODO page (not opened by our agent) | 2026-12-08 | TODO |
| Segment volumes, road totals, time check | This map: assign.py | raw/segments.csv; top_roads.csv; time_check.csv | 2026-12-08 | TODO |
| State highway traffic counts, 2025 | [wsdot-traffic-counts-puget-sound](../../datasets/wsdot-traffic-counts-puget-sound/README.md) (WSDOT) | AADT, main-line locations counted both ways | 2026-12-08 | TODO |
| Seattle arterial traffic counts, 2024 snapshot | [seattle-arterial-traffic-volumes-2024](../../datasets/seattle-arterial-traffic-volumes-2024/README.md) (SDOT) | AWDT | 2026-12-08 | TODO |
| Comparison with counts | This map: compare_counts.py | count_fit.csv; figure-counts.png | 2026-12-08 | TODO |
| Time leaving home for work, by tract | [puget-sound-tract-departure-times](../../datasets/puget-sound-tract-departure-times/README.md) (ACS 2020-2024, B08302) | raw/departure_times_full.csv; departure_times_region.csv | 2026-12-08 | TODO |
| Travel time grows with volume over capacity as t = t0 × (1 + 0.15 (v/c)^4) | U.S. Bureau of Public Roads (1964), Traffic Assignment Manual, U.S. Department of Commerce | TODO page (not opened by our agent) | 2026-12-09 | TODO |
| Frank-Wolfe algorithm for user equilibrium | Sheffi (1985), as above | TODO page | 2026-12-09 | TODO |
| Bottlenecks: stretches over capacity, ranked by delay, overall and on arterials | This map: bottlenecks.py | bottlenecks.csv; bottlenecks_arterial.csv; map-bottlenecks.png; map-bottlenecks-arterial.png | 2026-12-09 | TODO |
| Peak-hour volumes with congestion, capacity use, roads over capacity, count fit | This map: equilibrium.py; compare_counts.py | congestion_summary.csv; capacity_by_road_type.csv; roads_over_capacity.csv; congestion_count_fit.csv | 2026-12-09 | TODO |
| SDOT morning peak-hour volumes | [seattle-arterial-traffic-volumes-2024](../../datasets/seattle-arterial-traffic-volumes-2024/README.md) | AMPK | 2026-12-08 | TODO |

Credits: road data © OpenStreetMap contributors (ODbL).
