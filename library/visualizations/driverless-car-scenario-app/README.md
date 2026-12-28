---
title: "Driverless-car scenario app: adjust the assumptions and see traffic, trip times and demand"
type: visualization
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
data_file: [app/model.json, app/routes.json, app/roads.json, accuracy.csv, trip_accuracy.csv]
script: [sample.py, Routes.java, export.py, verify.mjs, app/index.html, app/model.js, app/worker.js]
units: percent change in hours of delay, miles and commutes; minutes per trip; 2024 dollars; weekday 5 to 10 a.m.
data_date: 2024 (commute flows); 2020-2024 (ACS travel modes and departure times)
---

## What it shows

An app for trying your own assumptions in the [driverless-car traffic model](../../analysis/autonomous-vehicle-congestion/README.md) for King, Pierce and Snohomish counties.

- **Settings.** Share of car trips that are driverless, empty miles, how much easier riding is than driving, road capacity, new trips. For a road charge: where, who pays, what the rate follows, and the most it can cost.
- **Map.** Roads colored by change in time lost, change in traffic, how full they are, or the charge, for people leaving home in each half hour. Pointing at a road gives its speed today and in the scenario.
- **Popular trips.** For the 400 busiest pairs of 40 areas: car and transit commutes today, how each changes, driving minutes today and then, and the charge. Choosing a trip draws its routes.
- **Region totals.** Delay on highways and other roads, miles, car commutes, transit commuters, and charges paid.

These are what-ifs, not forecasts. The owner has a private copy online: https://claude.ai/artifact/9WVAcee62vXauXXdfQjhyZ (they can share it from that page).

To run it from this folder: `python -m http.server -d library/visualizations/driverless-car-scenario-app/app`, then open http://127.0.0.1:8000. A new setting takes about 8 seconds on the computer we tested; a phone will be slower.

## How it works

The full model takes about 13 minutes per scenario, too slow for an app. The app runs a smaller copy with the same formulas for route, departure time, transit, new trips, road speed and charges:

1. It follows 12,000 commutes, drawn in proportion to car commuters, instead of all 288,068 pairs of census tracts. Another 2,400 fill in the table and add no traffic.
2. Each commute has up to 8 routes, found on the full road network under the traffic of 12 full-model cases.
3. It starts from the full model's traffic today and applies the *change* the sample shows, scaled to each road's real traffic. Transport modelers call this pivoting.
4. It repeats until less than about 1% of traffic is still moving between rounds.

One setting is new. Drivers split between routes within about half a minute of each other (`SPREAD`), where the full model puts them all on the best one. We picked that value by comparing with the full model.

## How close it is to the full model

We ran 24 scenarios on both ([accuracy.csv](accuracy.csv)). Thirteen of the 24 had no part in finding the routes, and they come out as close as the rest.

| Change against today | Average miss | Worst miss |
| --- | --- | --- |
| Hours of delay | 1.5 points | 6.2 points (300 bottleneck charges) |
| Highway delay | 1.1 | 3.4 |
| Delay on other roads | 2.8 | 10.9 (300 bottleneck charges) |
| Miles driven | 0.8 | 1.7 |
| Car commutes | 0.4 | 0.9 |
| Transit commuters, before bus slowdowns | about 470 people of 80,100 | about 880 |

- **Charges:** within 13% of the full model, except highways plus main streets, where the app is 22% too high.
- **Charging at set bottlenecks is the weak spot.** The app knows too few ways around each point and collects 1.8 to 3.5 times what the full model does. It hides that figure. Use the [analysis](../../analysis/autonomous-vehicle-congestion/README.md) instead.
- **Trip minutes:** for the same trips timed on the full model's road speeds, the app is off by about 0.2 minutes on average and 2.9 at worst ([trip_accuracy.csv](trip_accuracy.csv), five scenarios without charges).

## Limits

- Everything in the [analysis's limitations](../../analysis/autonomous-vehicle-congestion/README.md) applies: morning commutes only, other traffic fixed in pattern, no crashes, no shuttles or pooling.
- Some settings have no full-model run to compare with: riding easier than 65%, less road capacity, a top price other than $1 a mile, a flat rate, or charging all cars beyond highways. The app says so when you choose one.
- Each table row averages up to six sampled commutes. Read less than a minute, or less than 1%, as no change.
- Areas are the census tracts nearest a center point, within 7 km. The 40 points are approximate, from general knowledge, and don't follow city limits. TODO: check them against an official source.
- Bus effects are a straight-line rule fitted to 15 cases in the analysis. It misses bus time by 0.05 points and riders by about 140 on average, 500 at worst. It uses region totals only, not the agencies' stop-level data.

## Rebuilding

Needs Java 21 and the full model's raw files (rerun both analyses first).

1. `python library/visualizations/driverless-car-scenario-app/sample.py` (about 5 minutes)
2. `python library/visualizations/driverless-car-scenario-app/export.py` (10 seconds)
3. `node library/visualizations/driverless-car-scenario-app/verify.mjs` (about a minute; fails if the app drifts from the full model)

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| The model, its settings and its 25 cases | [Our analysis](../../analysis/autonomous-vehicle-congestion/README.md) | results.csv, fees.csv, transit.csv | 2026-12-28 | TODO |
| Commuters between tracts, 2024 | [LODES dataset](../../datasets/puget-sound-commute-flows-lodes/README.md) | tract_flows.csv | 2026-12-28 | TODO |
| 45% of robotaxi miles are empty in California | [Waymo's California reports](../../datasets/waymo-california-monthly-miles/README.md) | See that entry | 2026-12-28 | TODO |
| Road shapes, names and types | OpenStreetMap, © OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright | By way of the [road map](../../maps/puget-sound-commute-road-volumes/README.md) | 2026-12-28 | TODO |
