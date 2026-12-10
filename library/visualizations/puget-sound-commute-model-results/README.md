---
title: Puget Sound commute model: all results on one page
type: visualization
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
data_file: [sources.csv]
script: [page/index.html, page/app.js, page/style.css, check_sources.py]
units: as in each source (commuters, vehicles per hour, vehicle-hours, minutes, shares)
data_date: 2024 (commute flows); 2020-2024 (ACS modes and departure times); 2024-2025 (traffic counts, Metro ridership); 2022 (NHTS); 2027 timetables
---

## What it shows

One page that brings together every part of the commute model for King, Pierce and Snohomish counties, in the order the pieces feed each other. Published as a private Claude artifact for the owner: https://claude.ai/artifact/3LUqxAdBUuq1MixNmXPxK6 (the owner can share it from that page).

- **Where people commute:** the gravity model's fit by travel cost, and commuters between counties, observed and modelled ([gravity model](../../analysis/puget-sound-commute-gravity-model/README.md)).
- **Roads and counts:** the commute car-trip map and its fit to WSDOT and SDOT traffic counts ([road map](../../maps/puget-sound-commute-road-volumes/README.md)).
- **Peak-hour congestion:** background traffic per lane from the counts, capacity used by road type, and average trip times with and without congestion.
- **Bottlenecks:** the 10 worst overall and the 10 worst arterial and collector stretches, with their maps.
- **Transit lines:** the transit commuter map, model boardings against King County Metro ridership, route characteristics for the busiest lines, and the NHTS 2022 time-of-day shares ([transit map](../../maps/puget-sound-commute-transit-routes/README.md), [NHTS dataset](../../datasets/nhts-2022-transit-time-of-day/README.md)).
- **Car or transit:** fit of each mode-choice version, the regression table with bootstrap standard errors, and what would raise transit's share ([mode choice](../../analysis/puget-sound-commute-mode-choice/README.md)).
- **Limits and next steps**, shared by all parts.

It adds no new results: every table and every figure quoted in its sentences is read from one of the library files listed in [sources.csv](sources.csv), and its figures are the maps and charts those contributions already commit. The findings, caveats and sources are in each linked page.

**How it's built.** The page is a Claude "Data" artifact. Each source in `sources.csv` is a copy of a committed library file uploaded to the artifact (`page_url`), with the SHA-256 of the file as uploaded; the page's code is in `page/` (`index.html`, `app.js`, `style.css`). It runs only inside that artifact, which supplies `dash` (loading the sources, worked-out values and drawing) and `d3`; opened from disk it shows only its text. Values worked out on the page (percents, the regression table's layout, totals) are declared with `dash.calc` in `app.js`, so a reader can see how each is made from its source.

**To update after a rerun:** run `python library/visualizations/puget-sound-commute-model-results/check_sources.py` from the repository folder. It lists every source whose library file has changed since upload; re-upload those to the artifact, point the page's source at the new copy, and update `sources.csv`. On 2026-12-09 all 24 sources matched.

**Checks.** The artifact's own check passed with every source loaded, and no marked figure disagreed with its source. Not yet looked over by a person in a browser (`TODO`).

**Limits:** everything in the linked pages' limits applies. The page shows the top 10 or 12 rows of the longer tables; the full tables are in the source files.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Gravity model fits and commuters between counties | [puget-sound-commute-gravity-model](../../analysis/puget-sound-commute-gravity-model/README.md) | parameters.csv; county_flows_model.csv | 2026-12-09 | TODO |
| Road volumes, count fit, congestion, background traffic and bottlenecks | [puget-sound-commute-road-volumes](../../maps/puget-sound-commute-road-volumes/README.md) | count_fit.csv; congestion_summary*.csv; background_*.csv; capacity_by_road_type*.csv; bottlenecks*.csv | 2026-12-09 | TODO |
| Transit boardings against Metro ridership, route characteristics | [puget-sound-commute-transit-routes](../../maps/puget-sound-commute-transit-routes/README.md) | ridership_fit_mode_choice.csv; route_characteristics.csv | 2026-12-09 | TODO |
| Share of weekday transit trips starting 6:45-8:44 a.m. | [nhts-2022-transit-time-of-day](../../datasets/nhts-2022-transit-time-of-day/README.md) | transit_window_share.csv | 2026-12-09 | TODO |
| Mode-choice fit, coefficients, standard errors and sensitivity | [puget-sound-commute-mode-choice](../../analysis/puget-sound-commute-mode-choice/README.md) | fit.csv; standard_errors.csv; sensitivity.csv | 2026-12-09 | TODO |
