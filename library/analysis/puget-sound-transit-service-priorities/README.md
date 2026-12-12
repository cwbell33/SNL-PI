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
- **Answer so far:** Adding a quarter more trips to the 64 ranked King County Metro routes in the 6:45-8:45 a.m. window would add 183 hours of service, about $47,000 at Metro's average operating cost, and save morning commuters about 1,690 hours on an average weekday (the morning trip only, in minutes of riding; the evening trip, other hours and weekends are not counted, and neither is the cost of service outside the window), with a minute of waiting counted as 1.5 minutes of riding (the CTPP refit's estimate on the network's quickest-on-the-clock trips, 95% interval 1.24 to 1.76). At the Seattle-scaled value of time ($27.68 an hour) that is $1.00 of benefit per dollar of cost across all 64 routes: 26 routes pay back and 38 do not, and the median route returns $0.86. At lower or higher waiting weights (0.9 and 2.6) the benefit is $0.70 and $1.35, with 12 and 29 routes paying back; eight routes (32, 161, 70, 24, 31, 49, 8, 182) pay back at all three.
- **How sure we are:** Low. The waiting weight comes from a regression on commute flows between tracts, but it moves with how the network builds the trips (it was 2.6 when I counted waiting and walking double in choosing paths), and the walking and transfer weights are not pinned down. Ranks move with the weight (rank correlation 0.74 between 0.9 and 1.5, and 0.69 between 1.5 and 2.6), so read the table as tiers, not places. The model counts only weekday morning commuters, uses Metro's average cost, and its riders on 13 routes are not credible (left unranked). No person has checked it.
- **Still open:** The waiting weight (a check against Metro's ridership changes cannot narrow it), all-day and non-commute riders, drivers' gains from less congestion, capital projects such as bus lanes, routes Metro's table lacks.

## Finding

**Method** (`service_priorities.py`). For each Metro route with at least 50 modelled morning commute boardings, add a quarter more trips (`CHANGE`, 0.25) to every pattern of the route in the 6:45-8:45 a.m. window, so each wait gets shorter. Then, at the headline waiting weight W = 1.5 and at 0.9 and 2.6 for comparison (a minute of waiting counts W minutes of riding):
1. The [transit map](../../maps/puget-sound-commute-transit-routes/README.md)'s network is rebuilt with the new headways (`transit_assign.py --more-service`), with paths chosen on the model's own cost: a minute of waiting counts W, a minute of walking 1.54 and a boarding 2.07 minutes of riding (the model's weights, `--path-weights`). The base network is rebuilt the same way, so a route's new service can only make the paths the model prefers better.
2. The [mode-choice model](../puget-sound-commute-mode-choice/README.md), with its waiting weight set to W and its constant moved to keep the base number of transit commuters fixed (`scenario.py --wait=W --base=...`), gives each pair's old and new chance of transit.
3. **Benefit** is the change in the model's log-sum, ln(1 + e^V) for car against transit, summed over commuters and divided by the weight on a minute of riding. This is the standard logit measure of what a change in options is worth to users (Small and Rosen 1981): it counts the time saved by people who already ride and half the gain of people who switch, and nothing for pairs where a transit trip first appears. A pair's gain is floored at zero, and the losses dropped (-258, -230 and -198 hours over the ranked routes at 0.9, 1.5 and 2.6) are in [service_priorities.csv](service_priorities.csv).
4. **Cost** is the added revenue hours (added trips times each pattern's scheduled run time) times Metro's operating cost per vehicle revenue hour, $256.20 for directly operated buses in 2024 ([NTD](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)). Hours are valued at USDOT's personal rate scaled to Seattle incomes ([dataset](../../datasets/usdot-value-of-travel-time/README.md)); the national rate ($19.40) is in the file as a check. Waiting is valued through the fitted weight, not USDOT's rule of twice the personal rate.

**Where the waiting weights come from.** 1.5 is the waiting weight in the CTPP refit on home-to-work tract pairs, with each home tract as its own baseline, on trips where paths are the quickest on the clock ([mode-choice README](../puget-sound-commute-mode-choice/README.md)): 1.495, 95% interval 1.24 to 1.76; variants of that regression give 1.1 to 1.8. 0.9 is the weight fitted to home-tract transit shares (interval 0.59 to 1.63). 2.6 is the CTPP refit on trips built with waiting and walking counted double, which is not USDOT's rule but shows the estimate follows how the paths are built. Metro's own ridership response to service changes is [consistent with all three](../puget-sound-metro-service-response/README.md).

**The 26 routes that pay back at W = 1.5** (benefit per dollar of cost at the Seattle value; the last two columns show how much that moves with the waiting weight):

| Rank | Route | Weekday rides | Added hours | Commuter hours saved | Benefit per dollar of cost | Same at W = 0.9 (rank) | Same at W = 2.6 (rank) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 32 | 2,343 | 1.8 | 41 | 2.42 | 2.00 (3) | 2.35 (9) |
| 2 | 17 | 259 | 0.5 | 11 | 2.31 | 2.02 (2) | 0.16 (62) |
| 3 | 161 | 2,115 | 1.9 | 39 | 2.21 | 1.77 (4) | 2.52 (6) |
| 4 | 31 | 1,977 | 1.7 | 33 | 2.11 | 1.67 (7) | 1.89 (11) |
| 5 | 8 | 6,582 | 3.8 | 72 | 2.06 | 1.22 (9) | 2.62 (3) |
| 6 | 70 | 4,840 | 3.5 | 65 | 1.97 | 1.73 (5) | 2.37 (8) |
| 7 | D Line | 9,423 | 5.4 | 86 | 1.71 | 0.91 (18) | 3.33 (1) |
| 8 | 118 | 242 | 0.5 | 7 | 1.61 | 2.07 (1) | 0.46 (51) |
| 9 | 245 | 3,084 | 3.2 | 47 | 1.55 | 0.95 (14) | 2.60 (4) |
| 10 | 24 | 1,223 | 1.3 | 19 | 1.53 | 1.68 (6) | 1.88 (12) |
| 11 | 4 | 6,011 | 4.3 | 59 | 1.48 | 0.92 (16) | 1.68 (13) |
| 12 | 49 | 2,360 | 1.5 | 21 | 1.48 | 1.41 (8) | 1.41 (17) |
| 13 | 50 | 2,584 | 3.6 | 45 | 1.32 | 0.91 (19) | 1.36 (21) |
| 14 | 48 | 4,457 | 2.6 | 30 | 1.23 | 0.92 (17) | 1.40 (18) |
| 15 | 67 | 3,830 | 2.1 | 23 | 1.20 | 0.64 (33) | 0.94 (32) |
| 16 | 101 | 2,580 | 3.4 | 38 | 1.20 | 0.82 (24) | 3.11 (2) |
| 17 | E Line | 13,413 | 7.2 | 79 | 1.19 | 0.68 (29) | 2.42 (7) |
| 18 | 44 | 6,247 | 3.3 | 36 | 1.17 | 0.85 (23) | 1.33 (23) |
| 19 | C Line | 7,444 | 7.2 | 75 | 1.13 | 0.59 (37) | 2.57 (5) |
| 20 | 28 | 1,549 | 1.6 | 16 | 1.10 | 0.75 (27) | 1.56 (15) |
| 21 | 345 | 1,086 | 1.8 | 18 | 1.08 | 1.13 (10) | 0.19 (59) |
| 22 | 182 | 426 | 0.7 | 7 | 1.06 | 1.09 (12) | 1.03 (28) |
| 23 | 348 | 1,989 | 2.4 | 23 | 1.04 | 1.12 (11) | 0.20 (58) |
| 24 | 132 | 2,489 | 2.2 | 21 | 1.04 | 0.68 (30) | 1.34 (22) |
| 25 | 150 | 4,355 | 4.6 | 43 | 1.02 | 0.47 (50) | 2.19 (10) |
| 26 | 60 | 5,396 | 5.5 | 52 | 1.02 | 0.67 (31) | 1.26 (26) |

| Routes | Median benefit per dollar of cost, W = 0.9 | W = 1.5 | W = 2.6 |
| --- | --- | --- | --- |
| All 64 ranked | 0.65 | 0.86 | 0.94 |
| Routes with benefit above cost | 12 | 26 | 29 |
| Same, at the national value of time | 7 | 12 | 15 |

The routes that pay back at every weight are 32, 161, 70, 24, 31, 49, 8 and 182. The busy frequent routes (D Line, E Line, C Line, 7, A Line, H Line) rise as waiting weighs more; the D Line goes from 0.91 at W = 0.9 to 1.71 and 3.33.

**A few small routes fall as waiting weighs more**, which is not what a higher value on waiting should do: 118 and 17 (about 55 to 85 modelled morning boardings, benefit per dollar 2.0 at W = 0.9, 1.6 and 2.3 at 1.5, but 0.46 and 0.16 at 2.6), and 345 and 348 (1.1 at W = 0.9, 0.2 at 2.6). I have not found the cause; with so few modelled riders a few pairs changing paths can move them, so treat their ranks as noise. The file is sorted by the benefit per dollar at W = 1.5; it also has commuter hours saved, new transit commuters and the rank at each weight: [service_priorities.csv](service_priorities.csv); [runs.csv](runs.csv) holds the raw scenario results.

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
- **The waiting weight is a range.** The headline is 1.5, with its regression interval (1.24 to 1.76), but the estimate depends on how the network builds trips, so 0.9 and 2.6 are shown too; there is no single interval on a route's rank.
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
