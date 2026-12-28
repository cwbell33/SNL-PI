---
title: Where drivers would go if I-5 and I-90 were tolled by time of day, and what that does to other roads
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Discrete choice of departure time and trip as in Cook and Li (2025), with each driver taking the best route on a congested road network (user equilibrium)
framework_source: Cook, C. and Li, P. (2025), "Value Pricing or Lexus Lanes?", working paper, https://www.cody-cook.com/papers/dynamic_tolling.pdf ; the road model's own sources are in ../../maps/puget-sound-commute-road-volumes/README.md
code: [network.py, commuters.py, diversion.py, Assign.java, calibrate.py, run.py, report.py, chart.py, verify.py]
---

## Bottom line

- **Question:** If every general lane of I-5 and I-90 had a toll on weekday mornings, how many drivers would leave, where would they go, and would the traffic they add elsewhere cancel the benefit?
- **Answer so far:** About 15% of today's drivers would stop using I-5 or I-90. Roughly two thirds of them would move to other roads and one third would stop driving that trip. Only about 2% would switch to transit. SR 509, SR 520 and SR 99 would each carry about 5% to 6% more traffic in the direction hit hardest, and local streets 0.5% more.
- **Does diversion cancel the benefit?** No, in every test we ran. The driving time added on other roads is about a sixth of what comes off the tolled ones, and just under half in the worst test. The net gain is about $230,000 a morning, or $1.29 for each driver using these highways today.
- **The catch:** Drivers as a group are worse off before the toll money is spent. The state would collect about $490,000 a morning, and at least 54 cents of each dollar would have to come back as something people value for the region to break even.
- **How sure we are:** Medium that diversion is modest and doesn't cancel the gain. Low on the size of the gain and on which streets get busier. The model's response to tolls is set from one case, SR 520 in 2011 and 2012.
- **Still open:** Afternoons, freight, and tolls designed to limit diversion. Also whether I-5 slows gradually or jams behind bottlenecks, which decides how much time tolls save.

![Where drivers go and which roads get busier](figure-diversion.png)

## Scope

Weekdays, 5 to 10 a.m., in King, Pierce and Snohomish counties. Tolls apply only toward Seattle: I-5 from Federal Way and from Everett, and I-90 from Issaquah. They are charged by distance and change by time of day, as designed in our [earlier model](../i5-i90-full-congestion-pricing/README.md). That model looked at each highway alone and couldn't say what happens on other roads. "Full toll" means those tolls. "Half toll" means half as much.

All money is in 2024 dollars. Whether these tolls would be legal is [a separate question](../../questions/interstate-congestion-pricing-legal-authority/README.md).

## Finding

**Where drivers go** ([results.csv](results.csv)). About 177,000 commuters a morning use the stretches we toll.

| | Half toll | Full toll |
| --- | --- | --- |
| Highest toll, whole trip from Federal Way | $9.21 | $18.41 |
| Average toll paid | $1.75 | $3.27 |
| Drivers who leave I-5 and I-90 | 8.2% | 14.8% |
| ... to other roads | 5.5% | 9.7% |
| ... stop driving that trip | 2.6% | 5.1% |
| ... to transit | 0.2% | 0.3% |
| ... to before 5 or after 10 a.m. | 0.0% | -0.2% |

The average toll is far below the highest because most drivers use only part of a tolled stretch. "Stop driving that trip" means anything other than driving or transit, such as working from home or riding with someone. The model can't tell these apart.

**Travel times** ([by_slot.csv](by_slot.csv)). Minutes in the slowest half hour:

| Commute | Today | Half toll | Full toll |
| --- | --- | --- | --- |
| I-5, Federal Way to Seattle | 58 | 52 | 46 |
| I-5, Everett to Seattle | 58 | 53 | 48 |
| I-90, Issaquah to Seattle | 24 | 23 | 21 |

These savings are smaller than in our earlier model, which cut the Federal Way trip to 27 minutes. There, tolls dissolve a queue. Here, roads slow gradually as they fill, so clearing delay takes fewer cars, not just better timing. The earlier model's own test without a queue gave 46 minutes, the same as here.

**Other roads** ([roads.csv](roads.csv), [streets.csv](streets.csv)). With the full toll:

- **Highways:** SR 509 northbound +6.4%, SR 520 westbound +6.1%, SR 99 south of downtown northbound +5.4%, and SR 167 northbound +4.1%. I-405 changes by less than 1%.
- **Streets:** total driving on streets that aren't highways rises 0.5%. The largest increases include Pacific Highway South (+4%), Evergreen Way (+5%), 1st Avenue South (+3%), Martin Luther King Jr. Way South (+3%) and Rainier Avenue South (+2%).
- **Time:** driving time falls by about 16,900 hours a morning on the tolled stretches, partly because fewer cars use them, and rises by about 2,900 elsewhere.

**Gains and losses, per morning:**

| | Half toll | Full toll |
| --- | --- | --- |
| Commuting drivers, before the money is spent | -$191,000 | -$339,000 |
| Time saved by other traffic | $41,000 | $74,000 |
| Toll revenue | $285,000 | $493,000 |
| **Net gain** | **$134,000** | **$229,000** |
| Per driver on I-5 and I-90 today | $0.76 | $1.29 |

The net gain counts a dollar of revenue as a dollar of benefit. It leaves out the cost of collecting tolls.

**Who pays.** Drivers from lower-income neighborhoods would pay slightly more on average: $0.60 to $0.70 per car commuter in the two lowest-income fifths, against $0.48 in the highest ([by_income.csv](by_income.csv)). These are census tract medians, not people's own incomes. The model also gives every neighborhood the same average value of time, so it probably understates how readily lower-income drivers would avoid the toll.

**Two results that don't fit the simple story:**

- **A flat toll does as well as a varying one here.** The same average toll charged evenly from 5 to 10 a.m. gives the same net gain. In our earlier model, a flat toll got only 66% to 76% of the gain. The case for varying tolls rests on queues, which this model doesn't have.
- **Tolls 50% higher would gain more, not less** ($282,000), but would push 24,500 drivers to other roads instead of 17,200. We didn't look for the best toll.

**Tolling I-405 as well** raises the net gain to about $350,000, but doesn't solve diversion. Drivers spend 3,900 extra hours a morning on the roads still untolled, compared with 2,900 on all other roads when only I-5 and I-90 are tolled.

## What would change the answer

Each test changes one thing and compares the full toll with a matching run without it.

| Test | Drivers leaving I-5 and I-90 | To other roads | Added hours on other roads | Net gain per morning |
| --- | --- | --- | --- | --- |
| Main case | 14.8% | 17,200 | 2,900 | $229,000 |
| Drivers a quarter as ready to stop driving | 13.2% | 19,400 | 7,300 | $187,000 |
| Twice as ready to stop driving | 16.4% | 15,900 | -200 | $259,000 |
| Roads slow more abruptly when full | 15.7% | 18,300 | 3,500 | $220,000 |
| Two home points per neighborhood | 14.3% | 16,200 | 2,600 | $231,000 |
| Tolls count at full weight | 31.4% | 35,700 | 6,300 | $280,000 |

**How strongly drivers react to tolls matters most.** If a dollar of toll counted for its full worth in minutes, about twice as many would leave, and SR 520 westbound would get 13% busier. We don't think that is right, because the same setting predicts that SR 520 would have lost about twice the morning traffic it did (next section).

## Does the model get SR 520 right?

SR 520 is the region's only test of tolling every lane. We replayed the start of tolls there and compared the change with [WSDOT's before-and-after counts](../../datasets/sr-520-tolling-before-after/README.md), 5 to 10 a.m. ([calibration.csv](calibration.csv)):

| | WSDOT, March 2012 | Model | Model, tolls at full weight |
| --- | --- | --- | --- |
| SR 520 eastbound | -20.8% | -19.9% | -42.0% |
| SR 520 westbound | -31.8% | -29.7% | -56.1% |
| I-90 westbound | +5.8% | +5.3% | +9.3% |
| I-90's gain as a share of SR 520's loss, westbound | 27% | 24% | 22% |

**This is a fit, not an independent test.** We chose three settings to match these numbers. The settings that matched have drivers treating a dollar of toll as about 45 cents' worth of time. We don't know why. Perhaps SR 520 drivers earn more, or their employers pay. If I-5 drivers care more about tolls than SR 520's did, more would leave. We still subtract every dollar drivers pay in full when we add up gains.

How readily drivers stop driving is the least certain setting. The tests above that change it give 32% and 18% for the last row, on either side of WSDOT's 27% (or 21%, using its March to November average).

## How the model works

It links three models this library already had, for weekday mornings from 5 to 10 a.m. in King, Pierce and Snohomish counties.

1. **Who travels.** 1.6 million commuters between census tracts, and the share who drive or take transit on each pair, from our [commute mode-choice model](../puget-sound-commute-mode-choice/README.md). When they leave home comes from the Census.
2. **What drivers can do.** In each of eight departure slots, drivers take the route that is best for them, counting minutes, tolls and their own liking for each road. They can also leave at another time, including before 5 or after 10 a.m., switch to transit, or stop driving that trip. The weights on time, tolls and being early or late come from Cook and Li's I-405 study, as in our [earlier model](../i5-i90-full-congestion-pricing/README.md).
3. **How roads respond.** Every freeway, highway and main street slows as it fills. The network has 177,000 directed links, condensed from the [road model's](../../maps/puget-sound-commute-road-volumes/README.md) 542,000 without changing any fastest route.
4. **Matching today.** We adjusted delay on ten freeway commutes to match WSDOT's 2024 peak travel times, and drivers' liking for eleven major roads to match WSDOT's 2025 traffic counts ([today_fit.csv](today_fit.csv)).
5. **Matching SR 520.** Three settings have no published value: how much drivers' tastes for roads differ, how strongly they react to a toll, and how readily they stop driving. We chose them by replaying the start of SR 520 tolls.
6. **Tolls.** They come from our earlier model: every general lane of I-5 and I-90 toward Seattle, by time of day, charged by distance.

Then the model repeats until traffic roughly settles. Every case is compared with the same run without the new tolls.

To rerun, after the road and commute models' inputs are in place: `network.py`, `commuters.py`, `calibrate.py`, `run.py all`, `run.py report`, `chart.py` and `verify.py`. It needs Java 21 and takes about two hours in all.

The same model, with drivers split into groups, is used to test [driverless cars](../autonomous-vehicle-congestion/README.md). Without that option its results are unchanged.

`verify.py` checks that time and tolls add up the same over roads and over drivers, that trip costs match a separate shortest-path program, and that no change in tolls gives no change in travel.

## Local fit

- **Suits the region.** Commutes, departure times, road network, travel times and traffic counts are all local. Drivers' preferences come from I-405 and their response to tolls from SR 520.
- **Matches today, mostly by design.** Peak times are within about 2 minutes of WSDOT's, and traffic within 6% on every road except the SR 520 bridge, which is 9% too low.
- **What we didn't fit.** The model has I-5 from Federal Way under 36 mph for 3.0 hours, against WSDOT's 3.1. From Everett it is 3.0 against 1.7, and on I-405 from Tukwila 5.0 against 3.2, so it overstates how long those roads stay slow.
- **Doubtful fit.** SR 520 drivers had one free bridge nearby. I-5 drivers have several slower roads. We assume they weigh tolls the same way.

## Limitations

- **Mornings only.** Afternoon traffic is heavier on some roads and not modelled.
- **Only commuters choose.** Freight, errands and other traffic keep their routes, times and trips, and we don't charge them tolls. In reality they would pay, and some would leave.
- **All lanes are alike.** Carpool and express toll lanes count as ordinary lanes, and I-5's express lanes are open both ways.
- **Transit is as fast and as empty as today.** Faster buses, new service paid for by tolls, or crowding could change how many switch. We also didn't test the model against bus ridership on SR 520 after tolls began.
- **Not counted:** collection costs, crashes, pollution, noise, reliability, and people moving or changing jobs.
- **Small numbers for single streets are rough.** About 5% of traffic is still shifting between routes when a run stops. We compare each run with a matching one without the new tolls, which removes most of this but not all.
- **Our own assumptions, not sourced:** how much non-commute traffic is on the road in each half hour, that half of those leaving before 5 a.m. leave after 4, that a road's weekday morning share of traffic matches SR 520's and I-90's in 2011, and that 15% more people travel than the Census data shows.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Change in SR 520 and I-90 traffic from 5 to 10 a.m. after tolls began, and travel times before | WSDOT presentations, in our dataset [sr-520-tolling-before-after](../../datasets/sr-520-tolling-before-after/README.md) | quarter_hour_volumes.csv; five_minute_travel_times.csv | 2026-12-22 | TODO |
| Peak travel times in 2024, and how often each commute is slower than 36 mph | WSDOT Multimodal Mobility Dashboard, in our dataset [wsdot-corridor-performance-puget-sound](../../datasets/wsdot-corridor-performance-puget-sound/README.md) | travel_times.csv and severe_congestion.csv, 2024 | 2026-12-22 | TODO |
| Daily traffic on ten major roads in 2025 | WSDOT, in our dataset [wsdot-traffic-counts-puget-sound](../../datasets/wsdot-traffic-counts-puget-sound/README.md) | Annual average daily traffic, 2025 | 2026-12-08 | TODO |
| The SR 520 bridge carries about 79,000 vehicles on an average weekday (fiscal 2025) | Stantec for WSDOT, SR 520 Bridge Traffic and Revenue Study, Fall 2025 Report, January 26, 2026: https://wsdot.wa.gov/sites/default/files/2026-11/Toll-SR520Bridge-TrafficRevenue-Study-2026.pdf | Section 3.2.1, page 3-2 | 2026-12-22 | TODO |
| SR 520 weekday toll rates in 2012 ($1.60 to $3.50) and from July 2023 to August 2024 ($2.50 to $4.50) | Same report | Table 2-2 | 2026-12-22 | TODO |
| SR 99 tunnel weekday morning tolls of $1.20 to $1.80 from July 2022 | Washington State Transportation Commission, WSR 22-07-078, amending WAC 468-270-073: https://lawfilesext.leg.wa.gov/Law/WSR/2022/07/22-07-078.htm | Table 7b | 2026-12-22 | TODO |
| Driver preferences: price -0.878 per dollar, travel time -21.877, early -4.428 and late -5.924 per hour | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Table A.2, appendix page 10 | 2026-12-22 | TODO |
| Commuters between census tracts, 2024 | Census LODES, in our dataset [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) | 2024 flows | 2026-12-08 | TODO |
| When commuters leave home, 2020 to 2024 | Census ACS table B08302, in our dataset [puget-sound-tract-departure-times](../../datasets/puget-sound-tract-departure-times/README.md) | B08302 by tract | 2026-12-08 | TODO |
| Median household income by tract | Census ACS, in our dataset [puget-sound-tract-household-income-size](../../datasets/puget-sound-tract-household-income-size/README.md) | median_household_income | 2026-12-16 | TODO |
| Who drives or takes transit, and how that shifts with driving time | Our [commute mode-choice analysis](../puget-sound-commute-mode-choice/README.md) | log_model_parameters.csv, ln_car_min | 2026-12-22 | TODO |
| Tolls by time of day, and the earlier model's results | Our [analysis of pricing every lane](../i5-i90-full-congestion-pricing/README.md) | profiles.csv; Finding and What would change the answer | 2026-12-22 | TODO |
| Consumer prices averaged 229.594 in 2012, 255.657 in 2019 and 313.689 in 2024 | US Bureau of Labor Statistics, CPI-U, series CPIAUCNS on FRED: https://fred.stlouisfed.org/series/CPIAUCNS | Mean of the 12 months | 2026-12-22 | TODO |
