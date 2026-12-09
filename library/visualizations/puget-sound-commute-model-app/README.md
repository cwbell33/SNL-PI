---
title: Interactive commute map and what-if model for the Seattle metro area
type: visualization
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
data_file: [app/tracts.json, app/flows.json, app/times.json, app/roads.json]
script: [export.py, app/index.html]
units: commute car trips per weekday (roads); workers (tracts and flows); minutes of free-flow driving
data_date: 2024 (commute flows); 2020-2024 (ACS travel modes, departure times, population)
---

## What it shows

A browser app built from the [commute gravity model](../../analysis/puget-sound-commute-gravity-model/README.md) and the [commute car trips map](../../maps/puget-sound-commute-road-volumes/README.md), for King, Pierce and Snohomish counties. Published as a private Claude artifact for the owner: https://claude.ai/artifact/9aj67zdXrHCgMMymPmR4G3 (the owner can share it from that page).

- **Road heat map** you can pan and zoom, with three layers: commute car trips all day, car trips by people leaving home 7:00-7:59 a.m., and commuters as if everyone drove. Pointing at a road shows its name and volume.
- **Tracts.** Each dot is a census tract. Clicking one shows its people, commuters, jobs, cars per worker, how its workers get to work, the share leaving 7-8 a.m., and its top work tracts by the Census records and by the model; the map marks where its commuters go. Quick picks jump to 15 city centres. A selected tract is kept in the address (`#tract-53033008102`), so a link opens on it.
- **Transit riders (private copy only).** A fourth layer shows morning transit commuters between stops, from the [transit map](../../maps/puget-sound-commute-transit-routes/README.md). Its data (`transit.json`) is derived from the transit agencies' feeds, whose terms on republishing aren't confirmed, so export.py writes it to `raw/` (not committed) and it is published only with the owner's private app; without it the page hides the button.
- **What if?** Add residents or jobs to any tract and the doubly constrained gravity model reruns in the browser for all 863 tracts (driving time, exponential decay, beta 0.0854 per minute). It shows the change in commuters between counties and in daily commute driving hours. Road volumes don't change in what-ifs.

**How it's built.** `export.py` writes the four JSON files in `app/` from the datasets, the gravity model's `parameters.csv` and the road map's `raw/` outputs; `app/index.html` is the page (one file; it loads d3 7.9.0 from cdnjs for pan and zoom). To rebuild: run the scripts listed at the top of export.py, then `python library/visualizations/puget-sound-commute-model-app/export.py`, then publish the five files in `app/`.

**Checks.** The page's model code, run in Node on the exported data, reproduces a Python run of the same model exactly (for example 869,563 King-to-King commuters; Python 869,563) and converges in about 0.1 seconds. The page script was also run in Node against a stand-in for the browser: loading, the tract panel, a what-if, layer switching and road hover ran without errors. It has not been checked by a person in a real browser yet (`TODO`), nor in dark mode.

**Differences from the model and map pages:**
- Tract totals of 1 to 9 workers are shown as 5 (data policy), which changes the model's inputs negligibly.
- Missing driving times (Vashon Island; tract 53053070100) are estimated from straight-line distance, so the app publishes no data derived from transit agency feeds. The analysis used transit times for Vashon instead.
- Driving times are rounded to whole minutes.
- Only road segments with 10 or more commute car trips a day are drawn in colour (64,394), plus other main roads in grey (34,806), simplified to about 12 m.

**Limits:** everything in the limits of the model and map pages applies: modes by home tract rather than by trip, free-flow driving with all-or-nothing routing, commutes only, one point per tract, and Census flows of fewer than 10 workers not shown.

**Terms.** Roads and driving times derive from OpenStreetMap (© OpenStreetMap contributors, ODbL), credited on the page; derived data is shared under the same license. Census data is public domain.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Commute flows and tract trip ends, 2024 | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | tract_flows.csv; raw/tract_flows_full_2024.csv; tracts.csv | 2026-12-08 | TODO |
| Population, travel modes and departure times by tract | [puget-sound-tract-population](../../datasets/puget-sound-tract-population/README.md), [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md), [puget-sound-tract-departure-times](../../datasets/puget-sound-tract-departure-times/README.md) (ACS 2020-2024) | population; B08301; B08302 | 2026-12-08 | TODO |
| Free-flow driving times between tracts | [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) (r5py on OpenStreetMap) | raw/travel_times.csv car_min | 2026-12-08 | TODO |
| Gravity model parameter | [puget-sound-commute-gravity-model](../../analysis/puget-sound-commute-gravity-model/README.md) | parameters.csv, 2024, car_min, exponential | 2026-12-08 | TODO |
| Road volumes by segment | [puget-sound-commute-road-volumes](../../maps/puget-sound-commute-road-volumes/README.md) | raw/segments.csv, raw/morning_by_departure.npy | 2026-12-08 | TODO |
| Morning transit commuters between stops (private app layer) | [puget-sound-commute-transit-routes](../../maps/puget-sound-commute-transit-routes/README.md) | raw/ride_loads.csv, raw/stops.csv | 2026-12-08 | TODO |
| City centre locations for labels and quick picks (approximate) | Our own list in export.py (`PLACES`); `TODO` check each against an official source | PLACES | 2026-12-08 | TODO |
