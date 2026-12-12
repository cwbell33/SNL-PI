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

- **Question:** Where would adding bus service save riders the most time per dollar of operating cost?
- **Answer so far:** It depends on how much a minute of waiting is worth to riders, and the data cannot pin that down: between 0.9 and 2.6 minutes of riding (see below). Adding a quarter more trips to the 64 ranked King County Metro routes in the 6:45-8:45 a.m. window would add 183 hours of service, about $47,000 at Metro's average operating cost, and save morning commuters 1,190, 1,693 or 2,296 hours depending on that weight (waiting at 0.9, 1.5 or 2.6 times riding). At the Seattle-scaled value of time ($27.68 an hour) that is $0.70, $1.00 or $1.35 of benefit per dollar of cost. Eight routes pay back at every weight (32, 161, 70, 24, 31, 49, 8 and 182), 26 only if waiting weighs more, and 30 at none.
- **How sure we are:** Low. Ranks change a lot with the waiting weight (rank correlation 0.74 between the lowest and middle weights and 0.30 between the lowest and highest; only routes 32, 161, 8 and 70 are in the top 10 at all three), so read the table as tiers, not places. The model is fitted to tract shares and trips between tracts in a past period, counts only weekday morning commuters, uses Metro's average cost, and its riders on 13 routes are not credible (left unranked). No person has checked it.
- **Still open:** The waiting weight (the commute data and the network cannot separate it from how the paths are built; a check against Metro's ridership changes cannot either), all-day and non-commute riders, drivers' gains from less congestion, capital projects such as bus lanes, routes Metro's table lacks.

## Finding

**Method** (`service_priorities.py`). For each Metro route with at least 50 modelled morning commute boardings, add a quarter more trips (`CHANGE`, 0.25) to every pattern of the route in the 6:45-8:45 a.m. window, so each wait gets shorter. Then, for each of three waiting weights W (a minute of waiting counts W minutes of riding):
1. The [transit map](../../maps/puget-sound-commute-transit-routes/README.md)'s network is rebuilt with the new headways (`transit_assign.py --more-service`), with paths chosen on the model's own cost: a minute of waiting counts W, a minute of walking 1.54 and a boarding 2.07 minutes of riding (the model's weights, `--path-weights`). The base network is rebuilt the same way, so a route's new service can only make the paths the model prefers better.
2. The [mode-choice model](../puget-sound-commute-mode-choice/README.md), with its waiting weight set to W and its constant moved to keep the base number of transit commuters fixed (`scenario.py --wait=W --base=...`), gives each pair's old and new chance of transit.
3. **Benefit** is the change in the model's log-sum, ln(1 + e^V) for car against transit, summed over commuters and divided by the weight on a minute of riding. This is the standard logit measure of what a change in options is worth to users (Small and Rosen 1981): it counts the time saved by people who already ride and half the gain of people who switch, and nothing for pairs where a transit trip first appears. A pair's gain is floored at zero, and the losses dropped (-258, -230 and -198 hours over the ranked routes at the three weights) are in [service_priorities.csv](service_priorities.csv).
4. **Cost** is the added revenue hours (added trips times each pattern's scheduled run time) times Metro's operating cost per vehicle revenue hour, $256.20 for directly operated buses in 2024 ([NTD](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)). Hours are valued at USDOT's personal rate scaled to Seattle incomes ([dataset](../../datasets/usdot-value-of-travel-time/README.md)); the national rate ($19.40) is in the file as a check.

**Where the three weights come from.** 0.9 is the waiting weight fitted to home-tract transit shares (ACS). 1.5 and 2.6 are what the CTPP tract-to-tract refit gives on the network built with paths chosen on the clock and with waiting and walking counted double ([mode-choice README](../puget-sound-commute-mode-choice/README.md)). The refit's estimates move with how the paths are built, so they are a range, not a finding. Metro's own ridership response to service changes is [consistent with all three](../puget-sound-metro-service-response/README.md).

| Routes | Median benefit per dollar of cost, W = 0.9 | 1.5 | 2.6 |
| --- | --- | --- | --- |
| All 64 ranked | 0.65 | 0.86 | 0.94 |
| Routes with benefit above cost | 12 | 26 | 29 |
| Same, at the national value of time | 7 | 12 | 15 |

**The eight routes that pay back at every weight** (benefit per dollar of cost at the Seattle value; rank among the 64 in brackets):

| Route | Weekday rides (fall 2024) | Added hours | W = 0.9 | W = 1.5 | W = 2.6 |
| --- | --- | --- | --- | --- | --- |
| 32 | 2,343 | 1.8 | 2.00 (3) | 2.42 (1) | 2.35 (9) |
| 161 | 2,115 | 1.9 | 1.77 (4) | 2.22 (3) | 2.52 (6) |
| 70 | 4,840 | 3.6 | 1.73 (5) | 1.97 (6) | 2.37 (8) |
| 24 | 1,223 | 1.3 | 1.68 (6) | 1.53 (10) | 1.88 (12) |
| 31 | 1,977 | 1.7 | 1.67 (7) | 2.11 (4) | 1.89 (11) |
| 49 | 2,360 | 1.5 | 1.41 (8) | 1.48 (12) | 1.41 (17) |
| 8 | 6,582 | 3.8 | 1.22 (9) | 2.06 (5) | 2.62 (3) |
| 182 | 426 | 0.7 | 1.10 (12) | 1.06 (22) | 1.03 (28) |

**The busy frequent routes depend on the weight.** They gain as waiting weighs more:

| Route | Weekday rides | W = 0.9 | W = 1.5 | W = 2.6 |
| --- | --- | --- | --- | --- |
| D Line | 9,423 | 0.91 (18) | 1.71 (7) | 3.33 (1) |
| E Line | 13,413 | 0.68 (29) | 1.19 (17) | 2.42 (7) |
| C Line | 7,444 | 0.60 (37) | 1.13 (19) | 2.57 (5) |
| 48 | 4,457 | 0.92 (17) | 1.23 (14) | 1.40 (18) |
| H Line | 8,127 | 0.49 (46) | 0.96 (27) | 1.67 (14) |
| A Line | 9,209 | 0.43 (56) | 0.79 (37) | 1.29 (24) |
| 7 | 10,828 | 0.44 (55) | 0.76 (41) | 1.37 (20) |

**A few small routes fall as waiting weighs more**, which is not what a higher value on waiting should do: 118 and 17 (about 55 to 85 modelled morning boardings, benefit per dollar 2.0 at W = 0.9 but 0.46 and 0.16 at 2.6), and 345 and 348 (1.1 at W = 0.9, 0.2 at 2.6). I have not found the cause; with so few modelled riders a few pairs changing paths can move them, so treat their ranks as noise. The full table, with commuter hours saved, new transit commuters and the rank at each weight, is [service_priorities.csv](service_priorities.csv); [runs.csv](runs.csv) holds the raw scenario results.

**Checks and fixes along the way.** Counting trips where transit first becomes available (usually where a bus now beats walking the whole way) booked the whole value of having transit as a benefit and put one route first by a wide margin, so those pairs are left out and reported separately. An earlier version of this ranking chose paths by clock time at every weight; at the highest weight some routes then showed fewer riders after more service and the dropped losses grew to 822 hours, so paths are now chosen on the model's own cost. The model's riders on 13 routes (903, the B Line, 930, 204, 40, 255, 111, 240, 250, 269, the G Line, 331 and 907) exceed half of Metro's observed weekday rides on the route, which a morning commute between tracts cannot do, so they are not ranked.

**To rerun,** from the repository folder: everything the mode-choice model needs (its README), the NTD cost dataset's `fetch.py`, then `python library/analysis/puget-sound-transit-service-priorities/service_priorities.py` (about an hour: it builds three base networks, then three scenario networks for each route, six runs at a time). `--routes 48,8` runs some routes; `--waits 0.9,2.6` other weights; `--rank-only` rebuilds the table from runs.csv.

## Local fit

- **The framework transfers:** the log-sum change is the standard measure of a logit model's user benefit, and a rate of added operating cost against it is the usual way to compare service options. We apply it to Metro's routes, times and costs.
- **But the model it rests on is fitted to tract shares, not trips,** and its weights for waiting, riding and transfers have wide intervals (a transfer's weight can't be told from zero), so the saving per rider is soft. Rankings change if those weights change.
- **Values for comparison:** frequency elasticities of transit demand in the literature could be checked against the model's response (`TODO`: find and open one).

## Limitations

- **Morning commuters between tracts only.** No evening, midday, weekend or non-commute riders; the all-rider extrapolation is a rough scaling.
- **Drivers' gains are not valued.** Fewer cars means less congestion; the car trips removed are counted but not turned into hours.
- **Value of time is scaled by income, not measured here.** USDOT's $19.40 is scaled by Seattle's median household income ($27.68), the way USDOT scales it; waiting is valued through the mode-choice weight, not USDOT's rule of twice the personal value.
- **The waiting weight is a range.** The three weights are not draws from one distribution, so there is no single interval on a route's rank.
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
| Per-route scenario results and ranking, at three waiting weights | This analysis: service_priorities.py | runs.csv; service_priorities.csv | 2026-12-12 | TODO |
| The waiting weights 1.5 and 2.6 | [Mode-choice README](../puget-sound-commute-mode-choice/README.md), CTPP refit banners; ctpp_parameters_p0.csv, ctpp_parameters_p2.csv | wait_min ratios | 2026-12-12 | TODO |
| Metro's ridership response to service is in line with all three weights | [Metro service response](../puget-sound-metro-service-response/README.md) | observed_elasticity.csv; model_elasticity.csv | 2026-12-12 | TODO |
