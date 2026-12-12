---
title: Where would more bus service save the most time per dollar? King County Metro routes ranked
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Logit user benefit (the change in the log-sum, with the rule of half for new riders) from the mode-choice model, divided by operating cost
framework_source: Small, K. A. and Rosen, H. S. (1981), "Applied welfare economics with discrete choice models", Econometrica 49(1), 105-130; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press
code: [service_priorities.py]
---

## Bottom line

> **Provisional (2026-12-11).** The numbers and the table below come from an earlier version of the mode-choice model (waiting and walking combined, waiting at 1.28 times riding) and the USDOT national value of time. [service_priorities.csv](service_priorities.csv) now holds a rerun with waiting and walking apart (waiting 0.90, walking 1.54 times riding) and the Seattle value of time ($27.68 an hour): the ranking changes a lot (Route 8 moves from 54th to 11th, the E Line from 59th to 27th), and for busy trunk routes the benefit counted is far smaller than the loss dropped (E Line: +50 hours counted, -103 dropped). The waiting, walking and transfer weights are not trustworthy yet (see the mode-choice README), so do not act on any ranking here. This page is to be rewritten once the weights are estimated from tract-to-tract mode data.

- **Question:** Where would adding bus service save riders the most time per dollar of operating cost?
- **Answer so far:** Adding a quarter more trips to 62 King County Metro routes in the 6:45-8:45 a.m. window would add 182 hours of service, about $47,000 at Metro's average operating cost, and save morning commuters about 1,175 hours: 6.4 hours per hour of service added, about $40 an hour saved. At the U.S. Department of Transportation's value of time ($19.40 an hour for personal travel including commuting, 2023 dollars), that time is worth about half the cost (0.49), and more than the cost on 6 of the 62 routes (118, 161, 32, 31, 70 and 182, at 1.0 to 1.7 times). Valuing the savings at the department's rate for waiting time ($38.80, twice as much) instead, it is worth 0.76 of the cost overall and more than the cost on 14 routes. It varies a lot by route. The best ten (routes 118, 161, 32, 31, 70, 182, 348, 50, 345 and the D Line) save 14 hours per hour added, about $18.50 an hour saved; the worst four (the E Line, 65, 12, 61) save about 1 or less, at over $200 an hour. The pattern is simple: more service pays where waits are long and many people ride, and little where buses already come every few minutes.
- **How sure we are:** Low. The ranking rests on a mode-choice model fitted to tract shares, not trips; it counts only weekday morning commuters between tracts; the cost is Metro's average, not the cost of one more hour; and the model's riders on some routes are not credible (12 routes are left unranked). Treat ranks as tiers: the top 10 against the middle against the bottom 10, not 4th against 6th.
- **Still open:** All-day and non-commute riders (only scaled by assumption), drivers' gains from less congestion, capital projects such as bus lanes, routes Metro's table lacks (Sound Transit Express buses Metro runs, and other agencies' routes), whole trips: a route can't add a quarter of a trip.

## Finding

**Method** (`service_priorities.py`). For each Metro route with at least 50 modelled morning commute boardings, add a quarter more trips (`CHANGE`, 0.25) to every pattern of the route in the 6:45-8:45 a.m. window, so each wait gets shorter. Then:
1. The [transit map](../../maps/puget-sound-commute-transit-routes/README.md)'s network is rebuilt with the new headways (`transit_assign.py --more-service`), giving new transit trips between every pair of tracts.
2. The [mode-choice model](../puget-sound-commute-mode-choice/README.md), unchanged, gives each pair's old and new chance of transit (`scenario.py`).
3. **Benefit** is the change in the model's log-sum, ln(1 + e^V) for car against transit, summed over commuters and divided by the weight on a minute of riding. This is the standard logit measure of what a change in options is worth to users (Small and Rosen 1981): it counts the time saved by people who already ride and half the gain of people who switch, and nothing for pairs where a transit trip first appears (see below). The unit is minutes of riding: a minute of waiting counts 1.28 minutes of riding in the version used.
4. **Cost** is the added revenue hours (added trips times each pattern's scheduled run time) times Metro's operating cost per vehicle revenue hour, $256.20 for directly operated buses in 2024 ([NTD](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)).

The main measure is **commuter hours saved per revenue hour added**, both in the same two-hour window, so no scaling is needed. [service_priorities.csv](service_priorities.csv) has every route; [runs.csv](runs.csv) the raw scenario results.

| Rank | Route | Weekday rides (Metro, fall 2024) | Hours of service added | Commuter hours saved | Saved per hour added | $ per hour saved | Clock-time version |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 118 | 242 | 0.4 | 9.8 | 21.9 | 12 | 15.4 |
| 2 | 161 | 2,115 | 1.9 | 37.2 | 19.4 | 13 | 15.2 |
| 3 | 32 | 2,343 | 1.8 | 33.4 | 18.2 | 14 | 13.6 |
| 4 | 31 | 1,977 | 1.7 | 26.8 | 15.9 | 16 | 11.5 |
| 5 | 70 | 4,840 | 3.6 | 48.0 | 13.5 | 19 | 8.3 |
| 6 | 182 | 426 | 0.7 | 8.9 | 13.3 | 19 | 8.3 |
| 7 | 348 | 1,989 | 2.4 | 29.8 | 12.3 | 21 | 8.9 |
| 8 | 50 | 2,584 | 3.6 | 44.0 | 12.1 | 21 | 8.6 |
| 9 | 345 | 1,086 | 1.8 | 21.4 | 11.9 | 22 | 8.2 |
| 10 | D Line | 9,423 | 5.4 | 62.8 | 11.6 | 22 | 9.8 |
| 18 | 48 | 4,457 | 2.6 | 21.9 | 8.3 | 31 | 7.3 |
| 22 | 8 | 6,582 | 3.8 | 29.5 | 7.8 | 33 | 12.7 |
| 28 | H Line | 8,127 | 5.9 | 36.5 | 6.2 | 42 | 5.8 |
| 32 | A Line | 9,209 | 4.0 | 23.6 | 5.9 | 43 | 5.0 |
| 50 | C Line | 7,444 | 7.2 | 26.6 | 3.7 | 69 | 5.5 |
| 56 | 7 | 10,828 | 6.8 | 20.3 | 3.0 | 85 | 2.9 |
| 59 | E Line | 13,413 | 7.2 | 8.7 | 1.2 | 211 | 8.7 |
| 62 | 61 | 1,742 | 2.0 | 0.5 | 0.3 | 985 | 9.1 |

Ranks run 1 to 62 (see [service_priorities.csv](service_priorities.csv) for all). The last column re-measures the benefit as clock time: the scheduled minutes (riding, waiting, walking, any drive to a lot) saved by people who already ride, with no weights and no switchers.

- **Long waits and many riders win; frequent routes lose.** Cutting a wait by a fifth matters most where headways are long. The E Line, which already runs often, saves about 1 hour per hour added even with the most riders of any route; its clock-time version is higher (8.7), so its place is less certain than most.
- **The measures agree on the tiers, not the ranks.** The rank correlation between the main measure and the clock-time version is 0.70 over the 62 ranked routes, and the perceived-time measure counts waits at 1.28 times riding (95% interval 0.99 to 2.00 from the mode-choice model's refits). All ten routes in the main measure's top 10 are in the clock-time version's top 20 (six in its top 10); nothing finer than that.
- **Adding service pays for itself on the best routes, not on the median one.** The median route costs $43 per hour saved and a quarter of them over $62, counting only morning commuters. At USDOT's value of personal travel time, $19.40 an hour ([dataset](../../datasets/usdot-value-of-travel-time/README.md)), the time saved is worth more than the cost on 6 routes (the benefit-cost ratio in [service_priorities.csv](service_priorities.csv) is 1.0 to 1.7 on routes 118, 161, 32, 31, 70 and 182) and 0.45 on the median route. The saving is nearly all waiting time, which USDOT values at $38.80 an hour, double; the model's own weight is 1.28 times riding (0.99 to 2.00), and valuing every minute saved at USDOT's waiting rate (`benefit_cost_ratio_usdot_wait_value`) gives more than the cost on 14 routes and 0.70 on the median. The truth is between the two. All of this leaves out evening, midday and other peak riders, drivers' gains and extra fares, so these ratios are lower bounds on the full return; they also set a dollar benefit in 2023 dollars against a 2024 cost, which would move them by a few percent.
- **More service mostly adds riders on the routes that gain most:** the model shows 23 to 43 new transit commuters per hour of service added on the top 10, taking 6 to 10 cars per hour of service added off the road in the 7-8 a.m. hour ([service_priorities.csv](service_priorities.csv), `car_trips_removed_per_added_hour`); those drivers' own gains are not counted.
- **An extrapolation to all weekday riders** (the model's saving per morning boarding times Metro's weekday rides, over the all-day hours a quarter more service would add, `all_rider_hours_saved_per_added_hour`) agrees only roughly (rank correlation 0.51). It rests on each route's modelled morning boardings, which range from 3% to 40% of its observed weekday rides among the ranked routes, so it is shown, not used.

**Checks and fixes along the way.** Counting trips where transit first becomes available (usually where a bus now beats walking the whole way) booked the whole value of having transit as a benefit and put one route first by a wide margin, so those pairs are left out and reported separately (`scenario.py`). The model's riders on 12 routes (903, the B Line, 204, 930, 40, 255, 269, 111, 250, 331, the G Line, 240) exceed half of Metro's weekday rides, which is not credible for two hours of commuters between tracts, so they are listed but not ranked (`MAX_SHARE_OF_RIDES`; the 0.5 cut is our choice and the D Line, at 0.40, is close to it).

**To rerun,** from the repository folder: everything the mode-choice model needs (its README), the NTD cost dataset's `fetch.py`, then `python library/analysis/puget-sound-transit-service-priorities/service_priorities.py` (about 20 minutes with six runs at a time, each a transit-network rebuild and a mode-choice scenario). `--routes 48,8` runs some routes; `--rank-only` rebuilds the table from runs.csv.

## Local fit

- **The framework transfers:** the log-sum change is the standard measure of a logit model's user benefit, and a rate of added operating cost against it is the usual way to compare service options. We apply it to Metro's routes, times and costs.
- **But the model it rests on is fitted to tract shares, not trips,** and its weights for waiting, riding and transfers have wide intervals (a transfer's weight can't be told from zero), so the saving per rider is soft. Rankings change if those weights change.
- **Values for comparison:** frequency elasticities of transit demand in the literature could be checked against the model's response (`TODO`: find and open one).

## Limitations

- **Morning commuters between tracts only.** No evening, midday, weekend or non-commute riders; the all-rider extrapolation is a rough scaling.
- **Drivers' gains are not valued.** Fewer cars means less congestion; the car trips removed are counted but not turned into hours.
- **Value of time is national.** USDOT's $19.40 is not a Puget Sound wage-based value, and its rate for waiting is a rule (twice the personal value), not a measurement here.
- **Average cost, not marginal.** $256.20 an hour is Metro's fully allocated cost for directly operated buses; a peak hour added at the margin may cost more (peak vehicles and operators) or less. It is a revenue-hour cost applied to revenue hours added, so layover is not counted. The ranking doesn't depend on the rate, only the dollar figures do.
- **Fractional trips.** A quarter more trips is a fraction of a trip on routes with few trips in the window; one more trip on a route with three is a third more, not a quarter.
- **Capacity, crowding and reliability are not modelled,** so extra service doesn't ease crowded buses or change lateness.
- **Not every route.** Metro routes missing from Metro's route table (for example 72, 545 and other Sound Transit Express buses Metro runs, 18 routes with at least 50 modelled boardings), every other agency's routes, Link and Sounder are left out, and 12 more are unranked (above).
- **Service only, not capital.** Bus lanes, stops and stations need cost data we don't have.
- **Metro's rides and hours** are fall 2024 averages for routes as they were then.

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| The change in the logit log-sum, divided by the weight on time, measures user benefit; the rule of half for new users | Small, K. A. and Rosen, H. S. (1981), "Applied welfare economics with discrete choice models", Econometrica 49(1), 105-130 | TODO page (not opened by our agent) | 2026-12-11 | TODO |
| Nested and multinomial logit | Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press | TODO page (not opened by our agent) | 2026-12-11 | TODO |
| Operating cost per vehicle revenue hour, directly operated Metro bus, 2024: $256.20 | [ntd-king-county-metro-cost-per-hour](../../datasets/ntd-king-county-metro-cost-per-hour/README.md) (FTA National Transit Database) | cost_per_hour.csv, MB, DO, 2024 | 2026-12-11 | TODO |
| Metro weekday rides and platform hours by route, fall 2024 | [king-county-metro-route-ridership](../../datasets/king-county-metro-route-ridership/README.md) | rides_fall_2024; platform_hours_fall_2024 | 2026-12-08 | TODO |
| Transit trips, headways and modelled morning boardings by route | [Transit map](../../maps/puget-sound-commute-transit-routes/README.md): transit_assign.py (--more-service, --skims); route_totals_mode_choice.csv | raw/transit_skims; morning_boardings | 2026-12-11 | TODO |
| Mode choice, its weights and the share of riders who drive to transit | [Mode-choice model](../puget-sound-commute-mode-choice/README.md): scenario.py; parameters.csv; ratio_intervals.csv | park-and-ride, nested | 2026-12-11 | TODO |
| USDOT's recommended value of time: $19.40 an hour for personal travel, including commuting; $38.80 for waiting and transfer time (2023 dollars) | [usdot-value-of-travel-time](../../datasets/usdot-value-of-travel-time/README.md) (USDOT Benefit-Cost Analysis Guidance, 2025 update) | Table A-2, PDF page 41 of 63 | 2026-12-11 | TODO |
| Per-route scenario results and ranking | This analysis: service_priorities.py | runs.csv; service_priorities.csv | 2026-12-11 | TODO |
