---
title: Commute trips on each road in the Seattle metro area, if every commuter drove the fastest route (2024)
type: map
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
layers: [OpenStreetMap drivable roads, LODES 2024 commute flows routed by all-or-nothing assignment]
data_year: 2024
boundaries: None drawn. Roads only, for King, Pierce and Snohomish counties; roads outside the three counties are shown in light grey for context.
projection: UTM zone 10N (EPSG:32610), kilometres
script: [assign.py, map.py]
---

## What it shows

Every road segment in King, Pierce and Snohomish counties, coloured and sized by how many commute trips would use it on a weekday if every commuter drove the fastest route, with no traffic. Darker and thicker means more trips. Trips are the observed 2024 home-to-work flows between census tracts from Census LODES ([dataset](../../datasets/puget-sound-commute-flows-lodes/README.md)): 1,638,332 commuters, each counted twice (to work and back), so 3,276,664 trips.

![Commute trips on each road, King, Pierce and Snohomish counties](map-region.png)

![Commute trips on each road, Seattle and the Eastside](map-central.png)

**What stands out:**
- **I-5 carries the most.** Its busiest segments get about 239,000 commute trips a day in this map, and it takes 31% of all commute vehicle-kilometres ([top_roads.csv](top_roads.csv)). I-405 is next with 12%, then SR 167 (6%), SR 520 (4%) and I-90 (3%).
- **Lake Washington funnels Eastside commutes** onto two bridges: up to about 113,000 trips a day on SR 520 and 67,000 on I-90.
- In all, these commutes add up to about 86 million vehicle-kilometres per weekday if everyone drove.

**How it's made** (method: all-or-nothing assignment, the simplest standard way to load trips onto a road network; Sheffi 1985):
1. `assign.py` reads the drivable roads (motorways down to residential streets, without private roads or parking aisles) from the OpenStreetMap file in the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md), and splits them at intersections: 293,522 segments.
2. Each segment's driving time uses its OpenStreetMap speed limit where tagged (48% of segments) and otherwise a default for its class (`DEFAULT_MPH` in assign.py: 60 mph for motorways down to 25 mph for residential streets). **The defaults are our assumptions,** not from a source.
3. Each tract's point is attached to the nearest road. For every home tract, the fastest route to every work tract is found, and that pair's commuters are added to each segment on the route. Evening trips are routed separately from work to home, because one-way streets differ.
4. `map.py` draws the maps.

**Check against the earlier car times:** across 734,451 tract pairs, the fastest times on this network correlate at 0.99 with the r5py car times in the travel-time dataset, but are about 15% shorter: the median ratio is 0.85, and the median difference is 5.8 minutes ([time_check.csv](time_check.csv)). The two use different speed rules. What matters here is which route is fastest, and the near-perfect correlation suggests the two rank routes alike.

**To rerun,** from the repository folder: the fetch scripts of the LODES and travel-time datasets, then `python library/maps/puget-sound-commute-road-volumes/assign.py` (needs `python -m pip install osmium`; takes about 3 minutes the first time) and `map.py`. The segment-level results stay in `raw/` (about 100 MB, not committed).

## Limits

- **Every commuter drives.** Transit riders, walkers and cyclists are counted as drivers, so volumes are too high, most where transit is strong, such as into downtown Seattle. The next step is a mode split.
- **Commutes only, and every weekday.** Other trips (school, shopping, errands, freight) are left out, so these numbers are not traffic volumes and are lower than traffic counts. Remote and hybrid workers are counted as if they commuted every day, so they push the other way. LODES records where jobs are, not who travels.
- **No traffic.** All-or-nothing assignment sends everyone between two places onto the single fastest route, so freeways get more and parallel roads less than in reality, where congestion spreads traffic out. The standard improvement is equilibrium assignment, in which no driver can save time by switching route (Wardrop 1952). It needs road capacities and a congestion function.
- **One point per tract.** Each tract's trips start and end at one point, so local streets look empty: only 22% of segments carry 10 or more trips. Read the map for freeways and arterials, not neighbourhood streets.
- **Same-tract commutes are left out** (40,276 workers), and so are Vashon Island's commuters (3,390), because Vashon has no road link to the mainland without the ferry.
- **Not yet checked against traffic counts.** Comparing these volumes with WSDOT's counts on state highways would show how far the pattern holds (`TODO`).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Observed 2024 commute flows between tracts, and the tract points | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | raw/tract_flows_full_2024.csv; tracts.csv lat, lon | 2026-12-08 | TODO |
| Road network, speed limits, one-way streets | OpenStreetMap contributors, Washington extract by Geofabrik, in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | highway, maxspeed, oneway, access tags | 2026-12-08 | TODO |
| All-or-nothing assignment loads each origin-destination flow onto its shortest path | Sheffi, Y. (1985), Urban Transportation Networks: Equilibrium Analysis with Mathematical Programming Methods, Prentice-Hall; free copy from the author: https://sheffi.mit.edu/sites/sheffi.mit.edu/files/sheffi_urban_trans_networks_0.pdf | TODO page | 2026-12-08 | TODO |
| Equilibrium assignment: no driver can cut their travel time by changing route | Wardrop, J. G. (1952), "Some theoretical aspects of road traffic research", Proceedings of the Institution of Civil Engineers 1(3), 325-378, https://doi.org/10.1680/ipeds.1952.11259 | TODO page (not opened by our agent) | 2026-12-08 | TODO |
| Segment volumes, road totals, time check | This map: assign.py | raw/segments.csv; top_roads.csv; time_check.csv | 2026-12-08 | TODO |

Credits: road data © OpenStreetMap contributors (ODbL).
