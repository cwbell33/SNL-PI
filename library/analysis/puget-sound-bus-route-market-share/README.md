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
code: [trip_tables.py, route_potential.py, ratio_check.py, market_share.py, diagnose.py, route_speeds.py, income_variant.py, corrected_share.py, cline_test.py, cline_package.py, cline_load_check.py]
---

## Bottom line

- **Question:** If everyone who now travels by car or transit took transit, how many would ride each bus route, and what share of them ride it today?
- **Answer so far:** On Metro's mostly-Seattle routes, about 9% (7% with the other way of choosing paths). The middle half of routes run from 6.5% to 14%. Other Metro routes get about 3%.
  - **Highest shares:** routes 36 (24%), 7 (19%), the G Line (17%) and the 2, 14, 48, 49 and 60 (14% to 17%).
  - **Low shares on busy routes:** the C Line (6.5%), H Line (6.6%), 40 (6.8%) and 70 (7.0%).
- **How sure we are:** Medium on which routes rank high or low, low on the exact percentages. The potential is modelled, not counted.
- **Model error found (2026-12-21):** The model sends about 3.6 times too many non-commute trip ends to downtown and South Lake Union. Corrected, the C Line's share is 7.7%, the 40's 7.8%, the 70's 12.0% and the H Line's 6.8%. The tables below, apart from the two sections on the correction and the C Line, are from before it.
- **Why the C Line, 40, 70 and H Line are low:** Partly that error, partly slow trips; not crowding or lateness. After the correction the 70 and H Line are close to typical, and the C Line and 40 carry about 20% to 25% fewer riders than expected.
- **C Line test:** Faster buses between Avalon Way and South Lake Union would save riders about 290 hours a weekday and pay for themselves if they cost under about $35 million. A third more trips would return about a third of its running cost.
- **Which C Line fixes:** Recovering half of the delay on five stretches would be worth about $15 million to $17 million to C Line riders and bus budgets, and about $49 million if every bus on those stretches gains too. The West Seattle Bridge to SR 99 approach and 3rd Ave are nearly three quarters of that larger figure.
- **Still open:** What these fixes would cost and how much time each really recovers. The same test on other routes, and what the 40 gains from the bus lanes finished in October 2026.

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
- **Some routes have fewer riders than the model expects.** The C Line, 40, 70, 24, 31 and 33 carry about half to two-thirds of the expected riders, relative to a typical route. See the diagnosis below: part of this is the model, not the route.
- **Routes 7, 36, 60 and 106, which serve southeast Seattle, get more riders than expected.** They carry 1.7 to 2.3 times the model's figure, relative to a typical route.
- **About half the potential is competitive.** On Metro's mostly-Seattle routes, 53% of potential trips take at most 3.7 times as long by transit as by driving, against 31% on its other routes. That is the median for real transit trips in the regional travel survey ([ratio_check.csv](ratio_check.csv)); the ratios look high because driving times leave out parking. The rest are trips few people would switch at today's speeds.

### Why are the C Line, 40, 70 and H Line low?

([route_diagnosis.csv](route_diagnosis.csv), [area_fit.csv](area_fit.csv), [gap_regression.csv](gap_regression.csv), [route_speeds.csv](route_speeds.csv))

| Route | Riders against the model | After allowing for income, place and service | Riders against fall 2019 | Afternoon trip longer than late evening | Potential trips: transit and driving minutes |
| --- | --- | --- | --- | --- | --- |
| C Line | 0.58 | 0.73 | 0.72 | 20% to 24% | 72 and 23 |
| 40 | 0.64 | 0.90 | 0.68 | 35% to 44% | 64 and 20 |
| 70 | 0.59 | 0.71 | 0.65 | 24% to 42% | 58 and 16 |
| H Line | 0.90 | 0.79 | 1.03 (the 120, which it replaced) | 20% to 23% | 74 and 23 |
| 7, for comparison | 1.90 | 1.29 | 1.06 | 23% to 33% | 60 and 19 |

**Causes the data do not support**

- **Crowding:** the fullest stretch averages 32 to 39 people a trip on each of the four, at any part of the day. Single trips can be fuller.
- **Lateness:** late routes do not have bigger gaps across 69 Metro routes. The 70 was late least often of the four in 2024 (9%).
- **Riders lost since 2019:** the C Line, 40 and 70 are 28% to 35% below fall 2019 and the H Line is not. But across 54 routes, those further below 2019 do not have bigger gaps, so this describes the three routes without explaining them.

**Causes the data do support**

- **Income.** Across the 69 routes, each $10,000 more in median household income around a route's stops goes with about 6% fewer riders than the model expects. We tested whether this was the model leaving out neighborhood income for non-commute trips. It mostly is not (next section).
- **South Lake Union, Queen Anne and Eastlake.** Real boardings at Metro stops there, all routes together, are 42% to 60% of the model's; in Southeast Seattle they are 120%. Because all routes are added up, this is not riders choosing one route over another. Much of this is the model error described in the next section.
- These two, with transfers, commutes and lateness, explain 29% of the differences between routes. Most is unexplained.

**Route by route**

(Written before the correction in the next section, which closes most of the 70's gap.)

- **40:** mostly explained by where it runs. It is also slowed the most: 84 minutes to Northgate in the afternoon against 58 late in the evening. The City finished new bus lanes on it in October 2026, after these counts. Measure those before proposing more.
- **70:** a real gap remains. Eastlake Ave was under construction for the RapidRide J Line during the counts. The J Line, with bus lanes, is due to replace the 70 in 2027.
- **C Line:** a real gap remains and we found no finished or funded project for the whole line. About 5 of its 12.5 lost afternoon minutes northbound are between 3rd Ave and Seneca St and South Lake Union, and 2.6 are between Avalon Way and the waterfront. A detour near Westwood Village (April to September 2026) affected only its southern end.
- **H Line:** close to what the model expects, and above the 120's 2019 riders. Its low share comes from long trips that take over three times as long as driving.

### Correcting the model: income and downtown trips

([income_model_fit.csv](income_model_fit.csv), [destination_pull.csv](destination_pull.csv), [corrected_fit.csv](corrected_fit.csv), [corrected_share.csv](corrected_share.csv))

- **Neighborhood income made no real difference.** Added to the non-commute model, its two terms are not statistically distinguishable from zero (z of 1.6 and 1.3), and modelled ridership matched counts no better.
- **Downtown trips did.** The model put 5.3% of non-commute trip ends away from home in downtown and South Lake Union. The survey, weighted to represent the region, says 1.5% (95% interval 1.2% to 1.8%). The destination model had been fitted without the weights, and the survey deliberately over-samples central Seattle. [income_variant.py](income_variant.py) scales four parts of Seattle to the weighted survey.
- **The check is independent.** Bus counts were not used in the correction.

| Real riders against the model (1.0 is typical) | Before | After | Share of potential riders, before | After |
| --- | --- | --- | --- | --- |
| C Line | 0.61 | 0.77 | 6.5% | 7.7% |
| 40 | 0.68 | 0.80 | 6.8% | 7.8% |
| 70 | 0.62 | 0.92 | 7.0% | 12.0% |
| H Line | 0.95 | 1.02 | 6.6% | 6.8% |

- **It is not a full fix.** Across all 98 routes the fit improves only slightly (rank correlation 0.910 to 0.914; the typical miss, weighted by riders, falls from 0.43 to 0.40 log points). The model still has 22% too many Metro boardings, and routes 7 and 36 still carry two or more times what it expects.
- **It may affect the Ballard Link analysis,** which uses the uncorrected model and serves the same places. That has not been rerun.

### C Line test: faster buses or more buses?

([cline_test.csv](cline_test.csv), [cline_speeds.csv](cline_speeds.csv); today's homes and jobs, corrected model)

| Change | Riders' hours saved per weekday | New transit trips per weekday | Benefits per year | Running cost per year | Capital cost at which it breaks even |
| --- | --- | --- | --- | --- | --- |
| Faster, Seneca St to South Lake Union (1.7 miles) | 70 | 74 | $0.5 million | saves $0.4 million | $11 million |
| Faster, Avalon Way to South Lake Union (5.4 miles) | 294 | 288 | $2.0 million | saves $0.8 million | $35 million |
| A third more trips all day | 211 | 268 | $1.5 million | $4.5 million | none: returns 0.33 of its running cost |
| Faster (5.4 miles) and a third more trips | 537 | 585 | $3.7 million | $3.4 million | $4 million |

- **Speed beats frequency on this route.** This holds whichever way paths are chosen and whether or not results are scaled down. The C Line already runs every 8 to 13 minutes.
- **"Faster" means late-evening running times all day:** 7.4 minutes less each way in the afternoon peak and 3.5 in the morning. That is the most lanes and signal priority could do, because late buses also stop less. 3rd Ave is already a transit street, so much of the delay there may be stops and signals, not traffic.
- **Results are scaled by 0.61,** because the model has 13,200 C Line boardings and 8,000 are counted. Unscaled, the longer stretch saves 485 hours and breaks even at $51 million; on clock-only paths, scaled, 225 hours and $29 million.
- **We have no cost estimate for the C Line.** The one comparison found, a 2022 budget of $26.5 million for about 3 miles of lanes on Route 40, comes from a search summary; we could not open the source, and another report puts that project far higher.
- **Break-even** uses 30 years at 7%, $27.68 per rider hour, $271 per bus hour and 250 weekdays. Left out: weekends, better reliability, delay to drivers and freight, new buses, and gains to other routes on the same streets.

### Which C Line fixes?

([cline_package.csv](cline_package.csv), [cline_stretches.csv](cline_stretches.csv), [cline_load_check.csv](cline_load_check.csv))

"Lost" time is the scheduled time beyond late-evening trips, in each part of the day. The test gives back a share of it on five stretches between Avalon Way and Valley St. **The shares are our assumptions, not engineering estimates.** "All buses" adds Metro routes that run between the same stops or cross from West Seattle to Alaskan Way & Jackson St.

| Half the lost time recovered on | Hours saved per weekday, C Line only | All buses there | Breaks even at, C Line only | All buses there |
| --- | --- | --- | --- | --- |
| West Seattle Bridge, SR 99 and Alaskan Way | 71 | 171 | $7.8 million | $18.9 million |
| 3rd Ave, Columbia St to Virginia St | 18 | 130 | $2.5 million | $17.1 million |
| Waterfront and Avalon Way | 35 | 44 | $3.9 million | $5.0 million |
| South Lake Union, Denny Way to Valley St | 5 | 30 | $1.6 million | $4.5 million |
| Denny Way to 3rd & Virginia | 9 | 31 | $1.3 million | $3.6 million |
| **All five** | **142** | **408** | **$17.4 million** | **$49.3 million** |
| All five, a quarter recovered | 69 | 201 | $8.5 million | $24.4 million |
| All five, three quarters recovered | 218 | 619 | $26.5 million | $74.4 million |

- **The bridge approach comes first either way.** It gains the most for the C Line alone, and the H Line and 125 share it.
- **3rd Ave matters for every route, not for the C Line.** It is small for the C Line and second largest for all buses.
- **South Lake Union is small for the C Line,** because buses are emptier near the end of the line.
- **Checks:** recovering all the lost time gives 298 hours, against 294 from the earlier test. Counted riders on board, without the travel model, give 112 hours for the C Line at half recovery, not 142; that breaks even at about $15 million.
- **Weaker for the other routes:** we assume they lose the same minutes as the C Line on the same stretch, and their riders were not checked against counts.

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

- **The diagnosis finds patterns, not proven causes.** The parts of Seattle are boxes we drew. Late-evening trips also stop less, so not all the extra afternoon time is traffic.

- **The C Line test keeps destinations and cars fixed** and estimates new trips from the model's average response to travel time.

**To rerun:** the full-day model's inputs, `python -m pip install numba`, then `trip_tables.py`, `route_potential.py`, `route_potential.py 1.5,1.5,5`, `ratio_check.py`, the ridership dataset's `fetch.py`, `market_share.py`, `diagnose.py` and `route_speeds.py`. For the correction and the C Line: `income_variant.py`, `trip_tables.py --income`, `route_potential.py 1.5,1.5,5 --income`, `corrected_share.py`, `cline_test.py`, `cline_package.py` and `cline_load_check.py` (about 15 minutes). The model steps take about three minutes on 16 threads.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Real average weekday riders by route, 2026 | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) (agency passenger counts, Seattle Transit Blog) | avg_weekday_riders, latest period | 2026-12-21 | TODO |
| All weekday car and transit trips, and the model's transit trips | [Full-day model](../puget-sound-full-day-model/README.md) | trip_tables.py; fullday_base.csv | 2026-12-21 | TODO |
| Transit timetables, January 2027 | Agency GTFS feeds in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | feeds.csv | 2026-12-21 | TODO |
| Real transit trips' time against driving: median 3.7 | [PSRC household travel survey](../../datasets/psrc-household-travel-survey/README.md), with the model's travel times | ratio_check.csv | 2026-12-21 | TODO |
| Route changes effective 29 August 2026 | King County Metro, Service Change, https://kingcounty.gov/en/dept/metro/routes-and-service/service-change | New, adjusted, and deleted or replaced routes | 2026-12-21 | TODO |
| Ridership by route, fall 2019; lateness, 2024 | [king-county-metro-route-ridership](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_history.csv; metro_route_reliability.csv | 2026-12-21 | TODO |
| Median household income by tract | [puget-sound-tract-household-income-size](../../datasets/puget-sound-tract-household-income-size/README.md) | median_household_income | 2026-12-21 | TODO |
| Route 40 bus lanes; completion celebrated 29 October 2026 | Seattle Department of Transportation, Route 40 Transit-Plus Multimodal Corridor, https://seattle.gov/transportation/route40 | Page updated 30 October 2026 | 2026-12-21 | TODO |
| RapidRide J Line: replaces Route 70 in 2027, with bus lanes | Seattle Department of Transportation, RapidRide J Line, https://seattle.gov/transportation/projects-and-programs/programs/transit-program/transit-plus-multimodal-corridor-program/rapidride-j-line | Project overview; service launch | 2026-12-21 | TODO |
| Construction on Eastlake Ave during the counts | RapidRide J Line Construction News, 1 May 2026, https://content.govdelivery.com/accounts/WASEATTLE/bulletins/4156e02 | Eastlake construction | 2026-12-21 | TODO |
| C Line detour near Westwood Village; construction April to August 2026, routes restored 12 September 2026 | Seattle Department of Transportation, SW Barton St Layover Repaving, https://seattle.gov/transportation/projects-and-programs/current-projects/sw-barton-st-layover-repaving | Project schedule | 2026-12-21 | TODO |
| Weighted shares of trip ends by part of Seattle | [PSRC household travel survey](../../datasets/psrc-household-travel-survey/README.md), 2017 to 2025 | trip_weight; destination_pull.csv | 2026-12-21 | TODO |
| Metro's cost per bus hour, $271 in 2025 | [ntd-king-county-metro-cost-per-hour](../../datasets/ntd-king-county-metro-cost-per-hour/README.md) | MB, DO, cost_per_hour | 2026-12-21 | TODO |
| Value of riders' time, discount rate and horizon | [Ballard Link analysis](../ballard-link-alternatives/README.md) | roi.py | 2026-12-21 | TODO |
| Route 40 budget of $26.5 million as of August 2022 | TODO: from a search summary; SDOT presentation to the Transit Advisory Board, 24 May 2023, not opened (the site refused the request) | TODO | 2026-12-21 | TODO |
| Optimal strategies assignment | Spiess and Florian (1989), https://doi.org/10.1016/0191-2615(89)90034-9 | TODO page (paper not opened) | 2026-12-21 | TODO |

Credits: Transit scheduling, geographic, and real-time data provided by permission of King County. Schedule data from Sound Transit, Community Transit and Pierce Transit, provided "as is".
