---
title: What share of the people who could ride each bus route actually do? Seattle-area routes, 2026
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Frequency-based transit assignment with optimal strategies, which splits riders among routes that share a street
framework_source: Spiess, H. and Florian, M. (1989), "Optimal strategies: A new assignment model for transit networks", Transportation Research Part B 23(2), 83-102
code: [trip_tables.py, route_potential.py, ratio_check.py, market_share.py]
---

## Bottom line

- **Question:** If everyone who now travels by car or transit took transit, how many would ride each bus route, and what share of them ride it today?
- **Answer so far:** On Metro's mostly-Seattle routes, about 9% (7% with the other way of choosing paths). The middle half of routes run from 6.5% to 14%. Other Metro routes get about 3%.
  - **Highest shares:** routes 36 (24%), 7 (19%), the G Line (17%) and the 2, 14, 48, 49 and 60 (14% to 17%).
  - **Low shares on busy routes:** the C Line (6.5%), H Line (6.6%), 40 (6.8%) and 70 (7.0%).
- **How sure we are:** Medium on which routes rank high or low, low on the exact percentages. The potential is modelled, not counted.
- **Still open:** Why each low-share route is low, and which fixes (frequency, bus lanes, restructures) would gain the most riders per dollar.

## Finding

**What counts as a potential rider.** The [full-day model](../puget-sound-full-day-model/README.md) estimates 8.3 million weekday trips by car or transit between census tracts. We send every one of them over the January 2027 transit network. A route's potential riders are the trips whose best transit path boards that route, however people travel today. A trip that needs two buses counts once on each. The share is the route's real average weekday riders in 2026 over that number.

| Group | Routes | Share riding, all routes together | Median route | Middle half | Share with clock-only paths |
| --- | --- | --- | --- | --- | --- |
| Metro, mostly in Seattle | 55 | 9.1% | 8.9% | 6.5% to 13.8% | 7.0% |
| Metro, elsewhere | 43 | 2.7% | 2.6% | 1.5% to 4.5% | 2.4% |
| Sound Transit Express | 10 | 2.6% | 2.4% | 1.9% to 4.2% | 2.1% |
| Community Transit | 34 | 1.9% | 1.6% | 0.9% to 1.9% | 1.7% |

Metro's busiest mostly-Seattle routes ([all 142 routes](route_market_share.csv)):

| Route | Potential weekday riders | Share riding | Share the model expects | Real riders against the model (1.0 is typical) |
| --- | --- | --- | --- | --- |
| 36 | 34,500 | 23.9% | 12.4% | 2.33 |
| 7 | 62,700 | 19.0% | 11.7% | 1.98 |
| G Line | 41,100 | 17.4% | 19.2% | 1.10 |
| 60 | 46,500 | 14.5% | 10.3% | 1.70 |
| 4 | 58,200 | 12.4% | 14.0% | 1.08 |
| 8 | 64,000 | 10.9% | 15.1% | 0.88 |
| D Line | 102,000 | 10.2% | 14.6% | 0.85 |
| 106 | 54,300 | 10.2% | 7.4% | 1.68 |
| 44 | 74,100 | 9.2% | 9.4% | 1.19 |
| 62 | 83,500 | 8.9% | 10.8% | 1.01 |
| E Line | 153,100 | 8.8% | 12.7% | 0.85 |
| 70 | 75,200 | 7.0% | 13.9% | 0.61 |
| 40 | 132,500 | 6.8% | 12.4% | 0.67 |
| H Line | 127,700 | 6.6% | 8.5% | 0.94 |
| C Line | 123,600 | 6.5% | 13.0% | 0.60 |

**What stands out**

- **A low share is not a failing route.** The E Line is Metro's busiest and has an ordinary share, because it passes so many trips. One more percentage point there is about 1,500 riders a weekday; on the 36 it is about 350.
- **Some routes have fewer riders than their service would predict.** The model already allows for travel time, waiting, walking and transfers. Even so, the C Line, 40, 70, 24, 31 and 33 carry about half to two-thirds of the riders it expects, relative to a typical route. Something it leaves out holds them back: for example crowding, cheap parking, who lives along the route, or competing routes. This analysis does not say which.
- **Routes 7, 36, 60 and 106, which serve southeast Seattle, get more riders than expected.** They carry 1.7 to 2.3 times the model's figure, relative to a typical route.
- **About half the potential is competitive.** On Metro's mostly-Seattle routes, 53% of potential trips take at most 3.7 times as long by transit as by driving, against 31% on its other routes. That is the median for real transit trips in the regional travel survey ([ratio_check.csv](ratio_check.csv)); the ratios look high because driving times leave out parking. The rest are trips few people would switch at today's speeds.

## Local fit

- **Trips:** [trip_tables.py](trip_tables.py) reproduces the full-day model's all-mode and transit totals in every part of the day.
- **Routing:** the paths take no longer, on average, than the plain shortest path, and every trip that can be routed arrives (tested on three destinations).
- **Riders by route** ([fit.csv](fit.csv)): sending the model's own transit trips over the same paths and comparing with 98 Metro routes' real 2026 riders gives a rank correlation of 0.91. The previous one-line-only routing gives 0.85 against the same counts. The model's total is 21% too high, so its expected shares run high too; the "against the model" column corrects for this with the median route.

## Limitations

- **Shares are somewhat overstated.** Real riders include trips under 1.5 miles, trips inside one tract, and visitors. The potential leaves these out, along with walking and cycling trips. About 24% of car and transit trips have no transit path at all and are in no route's potential.
- **Paths matter.** The main figures weight waiting and walking 1.5 times and add 5 minutes per boarding, because that fits real riders better. Clock-only paths give more transfers, so more potential and lower shares: both are in the table.
- **Timing mismatch.** Metro's counts are from March to August 2026, before its 29 August 2026 service change; the timetables are from after. Twelve substantially changed routes are flagged. Routes deleted or created then (such as the 372, 165, 271, 72 and 77) are left out. The counts include summer, when university routes are quieter.
- **Routes that change number partway** share riders in the counts. Route 27's 62% comes from this: with the 33, which it runs into, the two together get 9%.
- **Potential riders are not a forecast.** Nobody expects 100%. Riders also can't be added up across routes, since one trip can board two.

**To rerun:** the full-day model's inputs, `python -m pip install numba`, then `trip_tables.py`, `route_potential.py`, `route_potential.py 1.5,1.5,5`, `ratio_check.py`, the ridership dataset's `fetch.py` and `market_share.py`. The model steps take about three minutes on 16 threads.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Real average weekday riders by route, 2026 | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) (agency passenger counts, Seattle Transit Blog) | avg_weekday_riders, latest period | 2026-12-21 | TODO |
| All weekday car and transit trips, and the model's transit trips | [Full-day model](../puget-sound-full-day-model/README.md) | trip_tables.py; fullday_base.csv | 2026-12-21 | TODO |
| Transit timetables, January 2027 | Agency GTFS feeds in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | feeds.csv | 2026-12-21 | TODO |
| Real transit trips' time against driving: median 3.7 | [PSRC household travel survey](../../datasets/psrc-household-travel-survey/README.md), with the model's travel times | ratio_check.csv | 2026-12-21 | TODO |
| Route changes effective 29 August 2026 | King County Metro, Service Change, https://kingcounty.gov/en/dept/metro/routes-and-service/service-change | New, adjusted, and deleted or replaced routes | 2026-12-21 | TODO |
| Optimal strategies assignment | Spiess and Florian (1989), https://doi.org/10.1016/0191-2615(89)90034-9 | TODO page (paper not opened) | 2026-12-21 | TODO |

Credits: Transit scheduling, geographic, and real-time data provided by permission of King County. Schedule data from Sound Transit, Community Transit and Pierce Transit, provided "as is".
