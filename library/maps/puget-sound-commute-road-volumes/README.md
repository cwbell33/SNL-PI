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

**Congestion in the morning peak hour.** `equilibrium.py` routes the same 7:00-7:59 a.m. commute car trips (222,123 cars) with congestion. Each road direction gets an hourly capacity: its lanes from OpenStreetMap (tagged on all freeways and most main roads; one lane each way assumed elsewhere, and freeway main lines taken as at least two lanes each way, because one-lane tags on short pieces otherwise became false bottlenecks) times a per-lane figure for its road type, from 1,900 cars an hour on a freeway lane to 600 on a collector. **The per-lane capacities are our planning-level assumptions** (`CAPACITY_PER_LANE` in equilibrium.py; `TODO` source them). Travel time rises with traffic by the Bureau of Public Roads curve, t = t0 × (1 + 0.15 × (volume/capacity)^4), and drivers are moved to faster routes until none could save time by switching: Wardrop's user equilibrium, solved with the Frank-Wolfe algorithm (Sheffi 1985). The run stopped after 18 rounds with a relative gap of 0.49% ([congestion_iterations.csv](congestion_iterations.csv)).

Two choices keep a tract's trips from all entering the network at one point and creating false jams: residential and unclassified streets are left uncongested, as connectors are in regional models (in a first run they carried 86% of all delay); and each tract's trips are spread over up to four points at each end, placed where its jobs are (for arrivals) and where its workers live (for departures): job- and worker-weighted clusters of its census blocks, from LODES (`WORK_POINTS`, `HOME_POINTS`). So one street doesn't take a whole job centre's or neighbourhood's traffic. Before home trips were spread too (`--single-home-point` reruns that version), 2,878 road directions were over capacity with commuters only; with them spread, 2,613, and the average trip time is unchanged.

**Background traffic.** Commuters between tracts are only part of the morning traffic; errands, school runs, deliveries and through traffic use the same roads. `background.py` measures what the traffic counts show beyond the modelled commuters and loads it onto every road before the commuters are routed, so it takes up capacity ([background_by_road_type.csv](background_by_road_type.csv)). At each count, background = counted 7-8 a.m. traffic minus modelled commuters (a commute-only run, `equilibrium.py --no-background --out _commute_only`), per lane; each road type gets the median. A difference, not a ratio, so a road the model leaves nearly empty still gets its background.

| Road type | Background, vehicles per lane in the hour | From | Middle half of counts |
| --- | --- | --- | --- |
| Primary arterials | 175 | 227 SDOT morning peak-hour counts | 86 to 263 |
| Secondary arterials | 159 | 453 SDOT counts | 68 to 256 |
| Collectors | 112 | 425 SDOT counts | 50 to 185 |
| Freeways | 103 | 379 WSDOT counts | -229 to 416 |
| Trunk highways | 101 | 91 WSDOT counts | -24 to 166 |
| Ramps and other links | as their main road type | (assumption) | |
| Local streets | none | not congested here | |

- **WSDOT counts are daily,** so they are turned into a peak hour with Seattle's own share: the 7-8 a.m. hour carries 7.1% of a weekday's traffic on Seattle arterials (median AMPK / AWDT over 1,161 counts; middle half 6.5% to 8.0%). WSDOT's are averages over all days, so this slightly understates weekday freeway traffic.
- **Seattle's values hold in the suburbs.** WSDOT counts on state routes that are arterials, mostly outside Seattle, weren't used to set them: they show 146 vehicles per lane on primary roads (against 175 from Seattle) and 159 on secondary roads (against 159) ([background_check.csv](background_check.csv)).
- **Freeways get little,** because on 41% of freeway counts the model's commuters alone already exceed the count: the model overloads I-405 and parts of I-5.

Peak-hour traffic against road capacity ([capacity_by_road_type.csv](capacity_by_road_type.csv); commuters only in [capacity_by_road_type_commute_only.csv](capacity_by_road_type_commute_only.csv)), at equilibrium:

| Road type | Share of capacity used, commuters only | with background | Road-direction km over capacity, commuters only | with background |
| --- | --- | --- | --- | --- |
| Freeways | 32.4% | 38.2% | 175 | 193 |
| Freeway ramps | 24.3% | 31.8% | 50 | 55 |
| Primary arterials | 22.7% | 43.8% | 118 | 180 |
| Secondary arterials | 11.2% | 33.8% | 81 | 146 |
| Collectors | 4.4% | 23.3% | 18 | 46 |

![How full each road is with 7-8 a.m. commuters, at equilibrium](map-crowding-central.png)

![Morning commute car trips with congestion, King, Pierce and Snohomish counties](map-congested-region.png)

- **Background traffic fills the arterials.** Primary arterials go from 23% to 44% of capacity used, and nearly twice as many kilometres of secondary arterial are over capacity.
- **Congestion moves commuters onto arterials, less so with background.** The freeway share of commuters' vehicle-km falls from 71% with free-flow routes to 67% at equilibrium either way ([congestion_summary.csv](congestion_summary.csv)).
- **Trips take longer:** the average peak-hour commute by car is 25.4 minutes at equilibrium with background traffic, 24.7 without it and 21.4 with no congestion (94,067 commuter vehicle-hours). Background traffic adds 4.4 million vehicle-km in the hour and loses 1,268 vehicle-hours of its own to congestion; all traffic together loses 14,321 vehicle-hours, against 10,623 with commuters only.
- **The counts:** with commuters only, rank correlations at equilibrium are 0.83 on interstates, 0.88 on other state routes, 0.62 on Seattle arterials (all-day counts) and 0.57 against SDOT's morning peak-hour counts ([congestion_count_fit.csv](congestion_count_fit.csv)). Adding background raises the Seattle figures to 0.72 and 0.69, but that is partly circular, since the background comes from those counts; on other state routes, the nearest to an independent test, it stays at 0.88.
- **The maps above still show commuters only.**

**Bottlenecks.** Averages hide where congestion actually is, so `bottlenecks.py` finds each continuous stretch of one road, in one direction, where the 7-8 a.m. traffic at equilibrium (commuters and background) exceeds capacity, and ranks the stretches by the delay they cause (vehicle-hours lost on the stretch by all traffic; [bottlenecks.csv](bottlenecks.csv)). There are 982 such stretches (647 with commuters only); together they hold 12,204 of the 14,321 vehicle-hours of delay, and the worst 20 hold 8,152. The places named are the nearest of a list of city centres to each end, only to say roughly where a stretch is.

| Rank | Road | Direction | Roughly from-to | km | Delay, vehicle-hours | Peak traffic an hour (of it background) / capacity |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | I-5 | northbound | Federal Way to Seattle | 34.7 | 2,227 | 9,437 (308) / 5,700 (1.66) |
| 2 | I-5 | southbound | Shoreline to Seattle | 19.2 | 1,633 | 10,323 (308) / 5,700 (1.81) |
| 3 | I-405 | southbound | Bothell to Bellevue | 18.0 | 1,030 | 11,424 (411) / 7,600 (1.50) |
| 4 | I-405 | northbound | Renton to Bellevue | 17.1 | 921 | 9,413 (308) / 5,700 (1.65) |
| 5 | SR 167 | northbound | Auburn to Renton | 16.0 | 469 | 8,487 (308) / 5,700 (1.49) |
| 6 | I-5 | eastbound | Tacoma to Federal Way | 11.6 | 412 | 11,720 (411) / 7,600 (1.54) |
| 7 | SR 167 | northbound | Puyallup to Auburn | 11.6 | 367 | 7,686 (308) / 5,700 (1.35) |
| 8 | I-405 | southbound | Bellevue to Renton | 8.9 | 135 | 5,373 (206) / 3,800 (1.41) |
| 9 | SR 99 | southbound | Seattle | 5.4 | 120 | 6,168 (304) / 5,100 (1.21) |
| 10 | SR 161 | northbound | Puyallup | 5.2 | 106 | 2,344 (350) / 1,600 (1.47) |

![The 20 worst morning bottlenecks](map-bottlenecks.png)

- **The same freeway corridors dominate,** now longer: I-5 northbound is one jam from Federal Way to Seattle (two stretches with commuters only), and SR 167 northbound reaches Renton. The four worst stretches lose 920 to 2,230 vehicle-hours each in the hour.
- **The pattern is still commuting toward the job centres:** almost every top bottleneck runs toward Seattle or Bellevue.
- **Read the numbers as relative.** Background traffic is an average per lane for each road type, and capacities are assumptions, so the ranking is more reliable than the delay figures.

**Arterial and collector bottlenecks.** Freeways hold 67% of bottleneck delay (8,159 vehicle-hours over 42 stretches). Arterials and collectors have 833 bottleneck stretches (513 with commuters only), losing 2,926 vehicle-hours together, nearly twice as much as with commuters only (1,570); ramps lose 1,119. [bottlenecks_arterial.csv](bottlenecks_arterial.csv) ranks arterials and collectors on their own:

| Arterial rank (overall) | Road | Direction | Roughly | km | Delay, vehicle-hours | Peak traffic an hour (of it background) / capacity | Possible loading artifact |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (10) | SR 161 | northbound | Puyallup | 5.2 | 106 | 2,344 (350) / 1,600 (1.47) | |
| 2 (16) | Canyon Road East | northbound | Puyallup | 6.9 | 72 | 3,273 (524) / 2,400 (1.36) | |
| 3 (17) | SR 169 | westbound | Renton | 3.2 | 68 | 2,302 (350) / 1,600 (1.44) | |
| 4 (24) | SR 204 | southbound | Everett | 2.7 | 48 | 1,233 (175) / 800 (1.54) | |
| 5 (33) | SR 161 | northbound | Puyallup | 3.6 | 37 | 1,120 (175) / 800 (1.40) | |
| 6 (34) | SR 9 | southbound | Mill Creek to Bothell | 3.0 | 36 | 2,108 (350) / 1,600 (1.32) | |
| 7 (38) | Coal Creek Parkway SE | northbound | Bellevue | 2.0 | 33 | 2,206 (350) / 1,600 (1.38) | |
| 8 (39) | Avondale Road NE | southbound | Redmond | 0.4 | 30 | 1,664 (159) / 700 (2.38) | yes |
| 9 (40) | SR 527 | southbound | Mill Creek to Bothell | 1.1 | 30 | 2,360 (350) / 1,600 (1.48) | |
| 10 (41) | SR 99 | northbound | Kent to Tukwila | 1.5 | 29 | 2,335 (350) / 1,600 (1.46) | |

![The 20 worst arterial and collector bottlenecks](map-bottlenecks-arterial.png)

- **The worst arterial bottlenecks are still suburban state highways and the roads feeding the freeways:** SR 161 and Canyon Road in Puyallup, SR 169 in Renton, SR 99 and SR 181 between Kent and Tukwila, SR 204 and SR 9 in Snohomish County, SR 164 near Auburn. With background traffic the top ones lose two to three times as much time, and three reach the overall top 20 (SR 161, Canyon Road, SR 169).
- **Possible loading artifacts are flagged.** A stretch under 1 km that starts or ends within 400 m of a point where a tract's trips enter the network may be jammed only because the model puts that whole tract's trips there. The flag is broad, and now counts home points as well as work points: in denser areas most short stretches are near one, so 723 of the 982 stretches (2,162 vehicle-hours) are flagged.
- **Spreading home trips changed little.** With each tract's departures spread over up to four points instead of one, bottleneck stretches shorter than 1 km fell from 885 to 851 and their delay from 2,607 to 2,475 vehicle-hours; arterial and collector stretches from 879 to 833. The top of both rankings barely moved, except SR 99 between Kent and Tukwila, which fell from third to tenth among arterials. So most short jams don't come from a single home loading point; signal-free capacities and one background figure per road type are likelier causes.
- **Arterials are where this model is weakest:** the per-lane capacity stands in for traffic signals, and the background is one average per lane for each road type, so a busy arterial gets no more than a quiet one of the same type and width.

**Congested driving times between tracts.** `equilibrium.py --skims-only` (or `--skims` on a new run) works out the drive between every pair of tracts with free-flow and with equilibrium times, averaged over each tract's home and work points (raw/car_skims.npz, not committed). Over observed commutes, congestion adds 3.7 minutes to the average drive (20.6 to 24.2 minutes on this network; median pair 2.7 minutes, worst tenth of pairs 12.5 or more). This network's free-flow times track the r5py times the other models use closely (correlation 0.99 over commuted pairs), though they run about 5 minutes shorter, so the other models take only the delay, congested minus free-flow, and add it to r5py's time. With it:
- **The [gravity model](../../analysis/puget-sound-commute-gravity-model/README.md) fits no better:** 73.38% of commuters in the right tract pair with congested times, as with free-flow times (2024).
- **The [mode-choice model](../../analysis/puget-sound-commute-mode-choice/README.md) fits very slightly worse** (log-likelihood -310,149 against -310,066), but uses the congested times anyway, so that it responds to congestion in scenarios.

**Driving times to park-and-ride lots.** The same run (or `equilibrium.py --skims-only --lots-only`, about 3 minutes) also works out the drive from each tract's weighted home points to each of the 2025 lots in [PSRC's park-and-ride database](../../datasets/psrc-park-and-ride-lots/README.md), snapped to the nearest road, with free-flow and 7-8 a.m. times (raw/lot_skims.npz, not committed): 863 tracts to 160 lots (3 lots are too far from the road network). The [transit map](../puget-sound-commute-transit-routes/README.md) uses the congested times for trips that drive to transit. In feedback.py the drive to a lot stays at base-year times.

**Feedback for scenarios.** In the base year, demand is observed (LODES flows, Census modes), so congestion has nothing to feed back into. A scenario that adds homes or jobs changes demand, and that demand changes congestion, which should change where people commute and whether they drive. `feedback.py my_scenario.csv` (the gravity model's scenario file: tract, added_population, added_jobs) runs that loop: the sequential procedure with feedback, averaging demand between loops by the method of successive averages (Boyce, O'Neill and Scherr 2008). Each loop:
1. Driving cost = r5py's free-flow minutes plus the delay from the last road run (the base run's in loop 1).
2. Where people commute: the gravity model on congested times (beta 0.0725 a minute), for base and scenario trip ends. The scenario keeps the observed flows and adds the model's change (scenario model minus base model, floored at zero), so with no changes the base year comes back exactly. Pivoting on observed data this way is our choice (`TODO` source the practice).
3. Whether they drive: each observed pair's chance of transit from the mode-choice model, shifted by the change in driving delay (at its riding-minus-driving weight) and in home and work densities. The pair's car trips scale with its chance of driving. Pairs the mode-choice model has no transit trip for keep their car share.
4. Peak-hour car trips (commuters times the home tract's vehicles per worker and 7-8 a.m. share, as above) are averaged with the last loop's, weight 1/loop, and routed with background traffic (`equilibrium.py --demand ... --skims`).

It stops when the demand from a loop's times moves less than 1% of car trips from the demand just routed, or after `--loops` loops (default 4). Loop 1 alone is the scenario without feedback. It writes `feedback_<scenario>_loops.csv` and `feedback_<scenario>_result.csv` (base, without feedback, with feedback: commuters between counties, peak-hour car trips, transit share, vehicle-hours, average trip, road directions over capacity). Checks so far: an empty scenario gives back the base demand exactly (0.0000 of car trips moved), and a two-loop test ran end to end. **No scenario has been run to convergence yet.** Each loop takes about as long as a base run (about 1.5 hours with background traffic). One caution: a run stops at a 0.5% gap, and a scenario that changes demand by a fraction of a percent changes region-wide totals by a similar amount, so compare scenarios on the corridors they affect, not on regional totals.

**To rerun,** from the repository folder: the fetch scripts of the LODES, travel-time, travel-mode and departure-time datasets, then `python library/maps/puget-sound-commute-road-volumes/assign.py` (needs `python -m pip install osmium`; takes about 3 minutes the first time) and `map.py`; for congestion, `equilibrium.py --no-background --out _commute_only` after assign.py (about 20 minutes), compare_counts.py, `background.py`, then `equilibrium.py` (with background; `--scale` multiplies commute demand), then `equilibrium.py --skims-only`, `bottlenecks.py`, map.py and compare_counts.py again (`--workers 12` shares equilibrium.py's routing between processors, with the same results; `--toll-refs` and `--toll-min-per-km` add a toll on chosen freeways, used by the [I-5 and I-90 pricing model](../../analysis/i5-i90-full-congestion-pricing/README.md); `--single-home-point` loads each tract's departures at one point, as before 2026-12-10); for the count check, the fetch scripts of the two count datasets and then `compare_counts.py`. Without the travel-mode data, assign.py counts every commuter as a car; without the departure times, it skips time of day. The segment-level results and the location-by-location comparison stay in `raw/` (about 100 MB, not committed); segments.csv there keeps both car trips and commuters as if all drove.

## Limits

- **Modes by home tract, not by trip.** A tract's car share is applied to all its residents' commutes, wherever they go. In reality transit carries a much larger share of trips into downtown Seattle than to suburban jobs, so this map likely puts too many cars on downtown-bound roads and too few elsewhere. Tract-to-tract mode data (CTPP) and a mode-choice model are the next steps.
- **Working from home.** The 2020-2024 survey average includes the pandemic years, when working from home peaked, so today's share may differ. LODES counts the remote workers' jobs, and the vehicle rate removes them on average.
- **Leaving time, not road time.** Trips are placed in the hour the commuter leaves home, not the hour they pass each road; on long commutes that can be an hour later. Evening trips have no time of day, because the survey doesn't ask when people leave work.
- **Several sources for one trip.** Modes and departure times come from the ACS (2020-2024 averages, by home tract) and are applied to LODES 2024 job flows, as if every job holder commuted like their tract's average worker. Departure times cover workers who don't work from home, of all modes.
- **Commutes only.** Other trips (school, shopping, errands, freight) are left out, so these numbers are not traffic volumes and are lower than traffic counts.
- **No traffic in the all-day maps.** All-or-nothing assignment sends everyone between two places onto the single fastest route, so freeways get more and parallel roads less than in reality. Only the morning peak hour is routed with congestion (equilibrium assignment, in which no driver can save time by switching route; Wardrop 1952).
- **Background traffic is an average.** Other traffic at 7-8 a.m. is one figure per lane for each road type, from Seattle arterial counts and WSDOT freeway counts, and it doesn't reroute around congestion; suburban county roads have no counts here. The run also treats an hour's departures as if they were all on the road at once, and its capacities are assumptions.
- **Few points per tract.** In the all-day maps each tract's trips start and end at one point (the congestion run uses up to four at each end), so local streets look empty: only 22% of segments carry 10 or more commuters. Read the map for freeways and arterials, not neighbourhood streets.
- **Same-tract commutes are left out** (40,276 workers), and so are Vashon Island's commuters (3,390), because Vashon has no road link to the mainland without the ferry.

## Next steps

1. **Mode choice by trip.** Replace the home-tract mode shares with a mode-choice model that compares each trip's driving and transit times, fitted to tract-to-tract mode data. **Tract-to-tract travel modes (CTPP), on hold.** Census Transportation Planning Products 2017-2021 (AASHTO) has home-tract-to-work-tract commute flows with travel mode (Part 3 flow tables; tract to tract is among its flow geographies). Its privacy protection swaps values between nearby areas, rounds results and publishes a tract pair only if at least 3 survey respondents made that trip, so it suits patterns over many pairs. Two ways to get it: the CTPP data portal's API, which needs a free API key from registering at ctppdata.transportation.org, or the nationwide Part 3 bulk file, about 18 GB, from https://downloads.transportation.org/CensusData/. `TODO` before using it: the exact flow table and its mode categories, and AASHTO's terms of use. Paused on 2026-12-08; the tract mode shares (step 1) are in use meanwhile.
2. **Congestion, further.** Done for the morning peak hour. Background traffic from counts is in (one average per lane by road type). Next: source the per-lane capacities, model other trip purposes (NCHRP Report 716) in place of the count average, load home tracts at several points too (work tracts already are), and feed the congested driving times back into the gravity and mode-choice models.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Observed 2024 commute flows between tracts, and the tract points | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | raw/tract_flows_full_2024.csv; tracts.csv lat, lon | 2026-12-08 | TODO |
| How workers get to work, by tract, and vehicles per worker | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS 2020-2024, B08301) | raw/commute_modes_full.csv; commute_modes_region.csv | 2026-12-08 | TODO |
| Road network, speed limits, one-way streets | OpenStreetMap contributors, Washington extract by Geofabrik, in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | highway, maxspeed, oneway, access tags | 2026-12-08 | TODO |
| Sequential travel forecasting with feedback: congested times fed back to trip distribution and mode choice, with demand averaged between loops by the method of successive averages | Boyce, D., O'Neill, C. R. and Scherr, W. (2008), "Solving the sequential travel forecasting procedure with feedback", Transportation Research Record 2077 (`TODO` confirm issue and pages) | TODO page | 2026-12-10 | TODO |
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
| Background traffic per lane by road type; morning peak-hour share of weekday traffic (7.1%); suburban check | This map: background.py, from the SDOT and WSDOT count datasets | background_by_road_type.csv; background_check.csv | 2026-12-09 | TODO |
| Peak-hour volumes with congestion, capacity use, roads over capacity, count fit | This map: equilibrium.py; compare_counts.py | congestion_summary.csv; capacity_by_road_type.csv; roads_over_capacity.csv; congestion_count_fit.csv | 2026-12-09 | TODO |
| SDOT morning peak-hour volumes | [seattle-arterial-traffic-volumes-2024](../../datasets/seattle-arterial-traffic-volumes-2024/README.md) | AMPK | 2026-12-08 | TODO |

Credits: road data © OpenStreetMap contributors (ODbL).
