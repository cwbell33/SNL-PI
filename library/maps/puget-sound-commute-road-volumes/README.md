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
script: [assign.py, map.py, compare_counts.py]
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

**To rerun,** from the repository folder: the fetch scripts of the LODES, travel-time, travel-mode and departure-time datasets, then `python library/maps/puget-sound-commute-road-volumes/assign.py` (needs `python -m pip install osmium`; takes about 3 minutes the first time) and `map.py`; for the count check, the fetch scripts of the two count datasets and then `compare_counts.py`. Without the travel-mode data, assign.py counts every commuter as a car; without the departure times, it skips time of day. The segment-level results and the location-by-location comparison stay in `raw/` (about 100 MB, not committed); segments.csv there keeps both car trips and commuters as if all drove.

## Limits

- **Modes by home tract, not by trip.** A tract's car share is applied to all its residents' commutes, wherever they go. In reality transit carries a much larger share of trips into downtown Seattle than to suburban jobs, so this map likely puts too many cars on downtown-bound roads and too few elsewhere. Tract-to-tract mode data (CTPP) and a mode-choice model are the next steps.
- **Working from home.** The 2020-2024 survey average includes the pandemic years, when working from home peaked, so today's share may differ. LODES counts the remote workers' jobs, and the vehicle rate removes them on average.
- **Leaving time, not road time.** Trips are placed in the hour the commuter leaves home, not the hour they pass each road; on long commutes that can be an hour later. Evening trips have no time of day, because the survey doesn't ask when people leave work.
- **Several sources for one trip.** Modes and departure times come from the ACS (2020-2024 averages, by home tract) and are applied to LODES 2024 job flows, as if every job holder commuted like their tract's average worker. Departure times cover workers who don't work from home, of all modes.
- **Commutes only.** Other trips (school, shopping, errands, freight) are left out, so these numbers are not traffic volumes and are lower than traffic counts.
- **No traffic.** All-or-nothing assignment sends everyone between two places onto the single fastest route, so freeways get more and parallel roads less than in reality, where congestion spreads traffic out. The standard improvement is equilibrium assignment, in which no driver can save time by switching route (Wardrop 1952). It needs road capacities and a congestion function.
- **One point per tract.** Each tract's trips start and end at one point, so local streets look empty: only 22% of segments carry 10 or more commuters. Read the map for freeways and arterials, not neighbourhood streets.
- **Same-tract commutes are left out** (40,276 workers), and so are Vashon Island's commuters (3,390), because Vashon has no road link to the mainland without the ferry.

## Next steps

1. **Mode choice by trip.** Replace the home-tract mode shares with a mode-choice model that compares each trip's driving and transit times, fitted to tract-to-tract mode data. **Tract-to-tract travel modes (CTPP), on hold.** Census Transportation Planning Products 2017-2021 (AASHTO) has home-tract-to-work-tract commute flows with travel mode (Part 3 flow tables; tract to tract is among its flow geographies). Its privacy protection swaps values between nearby areas, rounds results and publishes a tract pair only if at least 3 survey respondents made that trip, so it suits patterns over many pairs. Two ways to get it: the CTPP data portal's API, which needs a free API key from registering at ctppdata.transportation.org, or the nationwide Part 3 bulk file, about 18 GB, from https://downloads.transportation.org/CensusData/. `TODO` before using it: the exact flow table and its mode categories, and AASHTO's terms of use. Paused on 2026-12-08; the tract mode shares (step 1) are in use meanwhile.
2. **Congestion.** Equilibrium assignment with road capacities, checked against the WSDOT and SDOT counts.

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
| SDOT morning peak-hour volumes | [seattle-arterial-traffic-volumes-2024](../../datasets/seattle-arterial-traffic-volumes-2024/README.md) | AMPK | 2026-12-08 | TODO |

Credits: road data © OpenStreetMap contributors (ODbL).
