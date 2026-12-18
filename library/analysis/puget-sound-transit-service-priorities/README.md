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
code: [service_priorities.py, off_peak_existing_riders.py, service_menu.py, peak_trip_by_route.py]
---

## Bottom line

> **Note (2026-12-12):** this ranking was run on the earlier linear mode-choice model (waiting 0.75 and 1.05 minutes of riding per minute, a boarding treated as in that model's ACS fit). The model has since been rebuilt with time in logs ([MODEL_REVIEW.md](../puget-sound-commute-mode-choice/MODEL_REVIEW.md)); the ranking has not been rerun on it, and a quarter more trips on every route is not the case we now want to evaluate (specific service and infrastructure changes are).

- **Question:** Where would adding bus service across the whole day save riders the most time per dollar of operating cost?
- **Answer so far:** Not many places, on time savings alone. Adding a quarter more trips at every time of day to the 64 ranked King County Metro routes would add 1,467 revenue hours a weekday, about $376,000 at Metro's average operating cost. It would save commuters 1,560 to 2,490 hours a weekday and other riders 1,570 to 4,340, depending on how much riders weigh a minute of waiting (below). At the Seattle-scaled value of time ($27.68 an hour) that returns $0.23, $0.38 or $0.50 of time saved per dollar of cost at the low, middle and high weights. Only route 70 reaches $1 at the middle weights (and the tiny route 17 at the high ones); no route reaches it at the low ones. The ranking is stable across the weights (rank correlation 0.91 to 0.98 between settings).
- **Why it differs from the morning-only version:** that ranked a quarter more trips in the 6:45 to 8:45 a.m. window only, and found 26 of 64 routes paying back at one setting. Costing the whole weekday multiplies the cost eightfold ($47,000 to $376,000) while the benefit grows about threefold: off-peak hours have far fewer riders per service hour than the morning peak. The all-day version also counts the morning's other riders and the evening return trip, which the morning-only one left out.
- **How sure we are:** Low. The weights come from a regression on 2017 to 2021 commute flows between tracts and move with how the network builds trips; the value of consistent evening and night service to commuters is estimated with wide intervals and is not robust to controlling for the work tract; other riders' time saved rests on national survey shares of when non-commute trips start and a national share of trips that are commutes; and no one has checked it. Time saved is also only part of what service does: new riders and the fares they pay, cars taken off the road, and access for people with no car are not valued here.
- **Still open:** Which times of day return the most (peak-only against all-day addition), new riders and fare revenue, drivers' gains, capital projects such as bus lanes, routes Metro's table lacks.

## Finding

**Method** (`service_priorities.py`). For each Metro route with at least 50 modelled morning commute boardings, add a quarter more trips (`CHANGE`, 0.25) at every time of day, in every pattern of the route, so each wait gets shorter at all hours. Then, at three settings of the weights (below):
1. The [transit map](../../maps/puget-sound-commute-transit-routes/README.md)'s network is rebuilt with the new service, with paths chosen on the model's own cost: waiting in the morning counts at its weight, the mean of the waiting the same trip would have at midday, in the PM peak, in the evening and at night counts at its weight, walking counts 1.54 and a boarding 2.07 minutes of riding (`--path-weights`, `--offpeak-weight`). The base network is rebuilt the same way, so a route's new service can only make the paths the model prefers better.
2. The [mode-choice model](../puget-sound-commute-mode-choice/README.md), with those weights and its constant moved to keep the base number of transit commuters fixed (`scenario.py --w:NAME=W --base=...`), gives each commuting pair's old and new chance of transit. **Commuters' benefit** is the change in the model's log-sum, ln(1 + e^V) for car against transit, summed over commuters and divided by the weight on a minute of riding (Small and Rosen 1981): the time saved by those who already ride and half the gain of those who switch, nothing for pairs where a trip first appears, each pair's gain floored at zero (losses dropped: 216, 173 and 166 hours over the ranked routes at the three settings). The model's utility counts the waiting on the morning trip and on the same trip at the four other times of day, so the benefit includes what consistent service is worth to commuters, including the evening return.
3. **Other riders' benefit** is computed directly. A route's weekday rides (Metro, fall 2024) that are not commutes (74%; the commute share of transit trips in the 2022 National Household Travel Survey, unweighted, [dataset](../../datasets/nhts-2022-transit-time-of-day/README.md)) are spread over the day as the survey spreads non-commute transit trips, over the parts of the day the route runs ([route_headways.csv](../../maps/puget-sound-commute-transit-routes/route_headways.csv)). Each ride waits half the headway (at most 30 minutes) before and half the shorter headway after; the minutes saved count at the morning waiting weight. Riders who would newly switch to the route are not counted.
4. **Cost** is the added revenue hours over the whole weekday (a quarter of the route's scheduled hours, from the timetables) times Metro's operating cost per vehicle revenue hour, $256.20 for directly operated buses in 2024 ([NTD](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)). Hours are valued at USDOT's personal rate scaled to Seattle incomes ([dataset](../../datasets/usdot-value-of-travel-time/README.md)).

**The weights.** From the CTPP refit with waiting at the four other times of day averaged ([mode-choice README](../puget-sound-commute-mode-choice/README.md), `ctpp_parameters_alld.csv`), in minutes of riding per minute of waiting: morning waiting 0.75 (95% interval 0.39 to 1.08) and the mean of the other four times 1.05 (0.73 to 1.51). Low and high put both at the ends of their intervals at once, so they are extremes.

| Setting | Morning waiting | Other times of day, mean | Commuters' hours saved | Other riders' hours saved | Benefit per dollar of cost, all 64 routes | Routes with benefit above cost |
| --- | --- | --- | --- | --- | --- | --- |
| Low | 0.39 | 0.73 | 1,558 | 1,565 | $0.23 | 0 |
| Middle | 0.75 | 1.05 | 2,124 | 3,010 | $0.38 | 1 |
| High | 1.08 | 1.51 | 2,485 | 4,335 | $0.50 | 2 |

Other riders' hours are 59% of the middle-setting benefit. Commuters alone return $0.11 to $0.18 per dollar.

**The top 15 at the middle setting** (full table with all three settings and the rank at each: [service_priorities.csv](service_priorities.csv)):

| Rank | Route | Weekday rides | Added weekday hours | Cost per weekday | Commuter hours saved | Other riders' hours saved | Benefit per dollar of cost: low | mid | high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 70 | 4,840 | 29.6 | $7,591 | 258 | 58 | 0.70 | 1.15 | 1.21 |
| 2 | 17 | 259 | 1.4 | $371 | 0 | 11 | 0.69 | 0.84 | 1.19 |
| 3 | 32 | 2,343 | 15.2 | $3,907 | 42 | 60 | 0.53 | 0.72 | 0.86 |
| 4 | D Line | 9,423 | 43.6 | $11,173 | 167 | 88 | 0.36 | 0.63 | 0.89 |
| 5 | 161 | 2,115 | 17.1 | $4,386 | 47 | 51 | 0.42 | 0.62 | 0.78 |
| 6 | C Line | 7,444 | 49.6 | $12,708 | 198 | 73 | 0.30 | 0.59 | 0.75 |
| 7 | 4 | 6,011 | 34.6 | $8,872 | 98 | 90 | 0.34 | 0.59 | 0.68 |
| 8 | 31 | 1,977 | 13.6 | $3,477 | 24 | 47 | 0.42 | 0.56 | 0.69 |
| 9 | 8 | 6,582 | 28.8 | $7,368 | 60 | 83 | 0.35 | 0.54 | 0.68 |
| 10 | 132 | 2,489 | 20.8 | $5,326 | 29 | 70 | 0.29 | 0.52 | 0.70 |
| 11 | 131 | 2,431 | 16.8 | $4,296 | 9 | 71 | 0.31 | 0.51 | 0.71 |
| 12 | 24 | 1,223 | 11.0 | $2,821 | 16 | 34 | 0.32 | 0.49 | 0.69 |
| 13 | E Line | 13,413 | 60.9 | $15,608 | 161 | 106 | 0.26 | 0.47 | 0.77 |
| 14 | 48 | 4,457 | 23.2 | $5,941 | 36 | 65 | 0.28 | 0.47 | 0.64 |
| 15 | 49 | 2,360 | 17.7 | $4,540 | 31 | 44 | 0.29 | 0.46 | 0.58 |

Route 17 has few riders (259 a weekday) and a small cost, so its ratio is noisy. The busy frequent routes (D Line, C Line, E Line, H Line) rank high on hours saved but not on cost: their added hours are the most expensive.

**What this does not say.** It does not say service is not worth adding. Time saved is one benefit; fares from new riders, cars taken off the road, and mobility for people without a car are not valued, and the model counts only riders who already use a route (plus commuters who switch) and not other trip makers who would start riding if service were frequent all day. It also does not say the morning peak is where to add service: that comparison, peak-only against all-day trips, is not run.

**Checks and fixes along the way.** Counting trips where transit first becomes available booked the whole value of having transit as a benefit and put one route first by a wide margin, so those pairs are left out and reported separately. Choosing paths by clock time at the higher waiting weights gave some routes fewer riders after more service, so paths are chosen on the model's own cost. The model's riders on 13 routes (903, the B Line, 930, 204, 40, 255, 111, 240, 250, 269, the G Line, 331 and 907) exceed half of Metro's observed weekday rides on the route, which a morning commute between tracts cannot do, so they are not ranked.

**To rerun,** from the repository folder: everything the mode-choice model needs (its README), the NTD cost and NHTS datasets' `fetch.py`, the transit map's `transit_assign.py` (writes `route_headways.csv`), then `python library/analysis/puget-sound-transit-service-priorities/service_priorities.py` (about an hour: it builds three base networks, then three scenario networks for each route, six runs at a time). `--routes 48,8` runs some routes; `--settings mid` one setting; `--rank-only` rebuilds the table from runs.csv.

## Local fit

- **The framework transfers:** the log-sum change is the standard measure of a logit model's user benefit, and a rate of added operating cost against it is the usual way to compare service options. We apply it to Metro's routes, times and costs.
- **But the model it rests on is fitted to tract shares, not trips,** and its weights for waiting, riding and transfers have wide intervals (a transfer's weight can't be told from zero), so the saving per rider is soft. Rankings change if those weights change.
- **Values for comparison:** frequency elasticities of transit demand in the literature could be checked against the model's response (`TODO`: find and open one).

## Limitations

- **Weekdays only, and other riders by assumption.** No weekend service. Non-commute riders' time is built from route-level rides and national survey shares (when trips start, and the 26% that are commutes), not from observed riding by hour on each route; Metro's own boardings by time of day would replace it.
- **Drivers' gains are not valued.** Fewer cars means less congestion; the car trips removed are counted but not turned into hours.
- **Value of time is scaled by income, not measured here.** USDOT's $19.40 is scaled by Seattle's median household income ($27.68), the way USDOT scales it; waiting is valued through the mode-choice weight, not USDOT's rule of twice the personal value.
- **The waiting weights are a range.** They come from a regression whose estimates move with how the network builds trips; the low and high settings are both weights at the ends of their intervals at once.
- **Off-peak weights are fragile.** The value of consistent service at other times of day is estimated with home-tract baselines; with a work-tract baseline too it falls to 0.43 with an interval that includes zero.
- **Average cost, not marginal.** $256.20 an hour is Metro's fully allocated cost for directly operated buses; a peak hour added at the margin may cost more (peak vehicles and operators) or less. It is a revenue-hour cost applied to revenue hours added, so layover is not counted. The ranking doesn't depend on the rate, only the dollar figures do.
- **Fractional trips.** A quarter more trips is a fraction of a trip on routes with few trips at some times of day; one more trip on a route with three is a third more, not a quarter.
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
| The waiting weights: morning 0.75 (0.39 to 1.08), other times of day 1.05 (0.73 to 1.51), minutes of riding per minute | [Mode-choice README](../puget-sound-commute-mode-choice/README.md), CTPP refit; ctpp_parameters_alld.csv | 'with the average of the four', wait_min and wait_offpeak_mean_min | 2026-12-12 | TODO |
| Share of weekday transit trips that are commutes (26%) and when other transit trips start | [nhts-2022-transit-time-of-day](../../datasets/nhts-2022-transit-time-of-day/README.md) (FHWA, 2022 NHTS) | transit_time_of_day.csv, 'other'; transit_window_share.csv, unweighted trips | 2026-12-09 | TODO |
| Headways by route and time of day, and scheduled weekday revenue hours | [Transit map](../../maps/puget-sound-commute-transit-routes/README.md): route_headways.csv; transit_assign.py --more-service | headway_*_min; 'over the whole weekday' | 2026-12-12 | TODO |
| Once riders plan around a timetable, expected schedule delay is half expected wait time, so the cost of a longer gap rises at half the rate | Wardman, M. (2004), "Public transport values of time", Transport Policy 11(4), 363-377; author's copy https://eprints.whiterose.ac.uk/id/eprint/3393/ | Section 2.1, page 2-3 of the author's copy | 2026-12-16 | TODO |
| Metro's ridership response to service is in line with all three weights | [Metro service response](../puget-sound-metro-service-response/README.md) | observed_elasticity.csv; model_elasticity.csv | 2026-12-12 | TODO |

## One extra morning trip on each of the 30 busiest bus routes (new model, 2026-12-12, provisional)

Not part of the ranking above (which is on the older linear model). The 30 bus routes with the most modelled morning commute boardings each get one more trip in each direction in the morning window (6:45 to 8:45), spread over the route's patterns (`maps/puget-sound-commute-transit-routes/scenarios/peak_trip_top30.csv`, run with `transit_assign.py --more-service`, paths chosen on the new model's weights, then `scenario_log.py --same-path-only` on the model with distance to downtown). Results in [peak_trip_top30.csv](peak_trip_top30.csv): 53.75 added revenue hours, $13,771 at $256.20 an hour (NTD 2024); commuters' time saved about 960 hours per weekday, $26,600 at $27.68 an hour: a ratio of about 1.9, or 0.26 if morning waiting is worth the panel's much smaller weight. Counts commuters only, one way, in minutes of riding the model treats as equal (waiting counts about 1.7 times). Average cost per revenue hour probably understates the cost of peak-only trips. The model's standard errors were not final when this was run.

By route ([peak_trip_by_route.py](peak_trip_by_route.py), [peak_trip_by_route.csv](peak_trip_by_route.csv); each route run alone, so the 30 add to 1,032 hours against 960 run together, which was last run before household income and size were added to the model): at the current model's weights 26 of the 30 routes return at least $1 per $1 and the best are Swift Orange (4.3), Metro 40 (4.1), 545 (4.0), the D Line and Pierce 1 (3.2), the E Line (3.1), Pierce 578 (2.8) and 160 (2.7). The best ten cost $5,511 and save 632 hours (ratio 3.2). Rerun 2026-12-17 on the model with household terms: 996 hours, 25 routes and the best ten at 3.1 before; the rank correlation between the two runs is 0.99. Ratios do not follow the number of riders: the gain from one more trip is largest where trips are already far apart (a headway of 30 minutes gains more than one of 10), so the high-frequency B Line (4,592 boardings) returns 1.2. With the panel's morning waiting weight no route reaches 1 (the best is Pierce 578 at 0.84).

**Check for route variants (2026-12-16).** The network waits for each variant (stop pattern) of a route separately, so on a route with two equal variants an extra trip is credited with about twice the waiting it saves. Rerun with riders waiting for any variant that goes on to their next stop, in the base and with the extra trip (`--pool-variants`, [peak_trip_by_route_pooled.csv](peak_trip_by_route_pooled.csv)): the 30 routes save 954 hours instead of 1,032 (8% less), 25 return at least $1 instead of 26, and the best ten return 3.1 instead of 3.2 (current model; on the model before household terms: 926 against 996, 23 against 25, 2.9 against 3.1). Individual routes move more (rank correlation 0.85 between the two): Pierce 578 falls from 2.8 to 1.2 and 545 from 4.0 to 2.5, while Swift Orange rises to 5.1, 40 to 4.8 and route 4 from 0.6 to 1.7. Neither version is exact: pooling gives too little credit to a rider whose destination is on one branch only. Read a route's ratio as lying between its two figures.

## More service at one time of day, for the riders a route already has (2026-12-13, corrected 2026-12-15 and 2026-12-16, provisional)

> **Correction (2026-12-15):** this section and the menu below first took a route's gap between buses to be the length of the part of the day divided by the trips in it. That counted the time before the first bus as waiting and averaged over branches and one-way service, so routes that already ran every 15 or 30 minutes looked like hourly ones: of the 53 options then shown as returning $1 or more, a timetable check found about 37 already at or near the proposed frequency. Both now use the actual departure times.
>
> **Correction (2026-12-16):** two more changes, both lowering the benefits. (1) Waiting is now worked out at every stop on the route. It had been taken from one typical stop and given to all the route's riders, which overstated options where the gap is only on a branch (by about 15% at the median for the 100 options flagged for this; unflagged options barely move). (2) A rider facing a long gap is no longer assumed to turn up at random: beyond 15 minutes they plan around the timetable, at half the cost per minute (Wardman 2004). That roughly halves the value of the time saved. Options returning $1 or more fall from 51 to 31 with the first change and to 4 with both. The order of the options hardly changes (rank correlation 0.98). All figures below include both; the `_random` columns in the CSVs have the first change only.

[off_peak_existing_riders.py](off_peak_existing_riders.py) reads each King County Metro route's actual departures in each part of the weekday, finds the gaps between buses longer than 15 or 30 minutes (with 2 minutes' grace, and up to 65 minutes: anything longer is a break in service), and asks what it would cost to fill them with whole trips and how much waiting that saves the people already riding (all purposes, not only commuters; [by route](off_peak_existing_riders.csv), [by part of the day](off_peak_existing_riders_summary.csv)). Time before the day's first bus and after its last is left alone. Riders are the route's fall 2024 weekday rides spread over its service by when transit trips happen in the [PSRC household travel survey](../../datasets/psrc-household-travel-survey/README.md) (2017-2025, weighted; by part of the day, and by hour within each part), and over its stops in proportion to each stop's departures. The added trips are carried to every stop they serve and the waiting saved is worked out from each stop's own gaps. With buses up to 15 minutes apart a rider's wait is half the gap; each minute of gap beyond that costs half as much, because riders plan around the timetable and, as [Wardman (2004)](https://eprints.whiterose.ac.uk/id/eprint/3393/) puts it (section 2.1), "expected schedule delay is half expected wait time". Cost is the added trips times the route's scheduled revenue hours per trip at $256.20 an hour; waiting is valued at $27.68 an hour as clock time, and, as a second figure, at 1.64 times that (the mode-choice model's morning waiting weight, an assumption for other times of day). The tables below count only the riders a route already has; the new riders each case would draw are added after them.

Benefit to cost for the riders already there, all route-and-time cases with a gap to fill, with the survey's local timing and with the national survey's (NHTS 2022; [its results](off_peak_existing_riders_summary_nhts_timing.csv)). In brackets, routes at 1 or more on local timing:

| Part of the day | Gaps over 15 minutes filled, local timing | National timing | Gaps over 30 minutes filled, local timing | National timing |
| --- | --- | --- | --- | --- |
| Early (5:00-6:45) | 0.19 (0 routes) | 0.03 | 0.22 (0 routes) | 0.04 |
| Morning peak | 0.23 (0) | 0.26 | 0.30 (1) | 0.32 |
| Midday | 0.16 (0) | 0.20 | 0.19 (0) | 0.22 |
| PM peak | **0.26** (0) | 0.23 | **0.37** (1) | 0.33 |
| Evening | 0.10 (0) | 0.09 | 0.12 (0) | 0.12 |
| Night | 0.04 (0) | 0.06 | 0.07 (0) | 0.14 |

The early morning is the part most sensitive to the timing source: the national survey puts far fewer transit trips before 6:45 than the local one.

**New riders and drivers.** A shorter wait draws more transit trips, which take vehicles off the road, which speeds the vehicles left on it. Three pieces, each from a model fitted in this repository:
- *Trips that are not commutes* (the survey's non-work share of transit trips in each part of the day): the [non-commute model](../puget-sound-noncommute-mode-choice/README.md)'s logit response, about 1.8% more trips per minute of waiting saved outside the peaks (95% range 1.1% to 2.5%) and 0.7% in the morning and afternoon peaks (0 to 1.6%) ([noncommute_wait_response.csv](../puget-sound-noncommute-mode-choice/noncommute_wait_response.csv)).
- *Work trips in the early and peak bands* (the morning trip to work): the [commute model](../puget-sound-commute-mode-choice/MODEL_REVIEW.md)'s morning waiting weight, about 2.6% more commuters per minute saved (1.9% to 3.2%). No response is counted for work trips at other times of day or for a new commuter's trip home, so this is conservative.
- *Drivers' time*: each new rider takes vehicles off the road (0.71 vehicles per car person-trip for other trips from the survey; the commute model's vehicles per worker for work trips), and each vehicle taken off speeds every other vehicle on its route by the road model's marginal external delay for that pair of tracts ([commute_externality.csv](../puget-sound-commute-mode-choice/commute_externality.csv), [noncommute_externality.csv](../puget-sound-noncommute-mode-choice/noncommute_externality.csv)): about 19 minutes per vehicle at the 7-8 a.m. peak, commuters and background traffic together. That is 4 times the average delay (about 4 minutes a trip) because the road model's delay curve has an exponent of 4. **Congestion is not only at 7-8 a.m.:** the survey's weekday car trips by departure hour ([car_trips_by_hour.csv](../../datasets/psrc-household-travel-survey/car_trips_by_hour.csv)) are as heavy at midday as in the 7-8 a.m. hour and 1.3 to 1.5 times heavier from 2 to 6 p.m. (SDOT's counts agree the afternoon peak hour is heavier, about 1.2 times). So the 7-8 a.m. external delay is carried to every hour of the weekday in proportion to that hour's traffic to the 4th power (what the delay curve implies if every road's traffic scales together), with the traffic of any hour above the 7-8 a.m. hour held at the 7-8 a.m. level (the model case; the high case lets busier hours count, the low case takes a quarter of the model, as for a linear curve). Directions: the morning pair direction from 5 to 9 a.m., reversed from 3 to 7 p.m., averaged otherwise. Each new rider also gains half the minutes saved (rule of half).

The number of new riders does not depend on the planning assumption: both models were fitted on waits of half the headway, so their response is applied to those minutes. The table adds up all users: riders already there, new riders and drivers. Benefit to cost with the new riders (Riders), then with drivers (All users: low case to model case):

| Part of the day | Over 15 minutes: new trips (range) | Cost per new trip | Riders | All users | Over 30 minutes: new trips (range) | Cost per new trip | Riders | All users |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Early | 1,078 (707-1,470) | $47 | 0.20 | 0.21 | 187 (122-257) | $38 | 0.24 | 0.24-0.25 |
| Morning peak | 1,239 (747-1,785) | $46 | 0.25 | 0.28-0.35 | 222 (133-322) | $32 | 0.34 | 0.37-0.47 |
| Midday | 1,511 (875-2,190) | $109 | 0.17 | 0.17-0.18 | 207 (118-305) | $90 | 0.20 | 0.21 |
| PM peak | 376 (0-828) | $235 | 0.26 | 0.26-0.27 | 84 (0-186) | $159 | 0.38 | 0.38 |
| Evening | 728 (421-1,054) | $169 | 0.10 | 0.10-0.11 | 127 (72-187) | $127 | 0.14 | 0.14 |
| Night | 344 (197-504) | $442 | 0.04 | 0.04 | 131 (75-193) | $226 | 0.08 | 0.08 |

Drivers' time is a small part of the whole: 267 hours a weekday (range 67 to 415) against 3,432 hours for riders if every option were funded, but 37% of the riders' hours in the morning peak (191 of 518 at 15 minutes). Funding every option would draw about 5,275 new transit trips a weekday for $635,052, about $120 each. Why drivers stay small: a new rider takes under one vehicle off the road, and the delay saved per vehicle is a few minutes outside the morning peak; the benefit is on the roads between one and two times capacity.

Limits:
- **How riders cope with infrequent service is assumed, from British evidence.** The half rate beyond 15 minutes is Wardman's (2004) schedule-delay argument; the 15-minute switch is our choice, nobody here has measured it on Metro, and riders who cannot plan (a missed connection, a shift that ends when it ends) lose more. If everyone turned up at random, 31 options would return $1 or more instead of 4 (`ratio_all_users_random` in the menu). Time is valued at $27.68 an hour; valuing waiting at 1.64 times riding instead, as the commute model does in the morning, 24 options reach $1 (`ratio_perceived`).
- **A route's riders are spread over its service by regional timing, and over its stops by departures.** We don't have Metro's boardings by stop or hour.
- **Added trips are costed at the route's average revenue hours per trip.** No driver shifts, spare buses, layover or deadheading are scheduled, and the re-spacing of the other buses in a gap is assumed to be free.
- The road model's capacities and delay curve are planning-level assumptions and the drivers' time scales with them; it was run for 7-8 a.m. only and other hours are scaled from it. The return trip of a new commuter and PM commuters' response are not counted. No value is put on reliability, emissions, fare revenue or access.
- **The same kind of averaging is still in other parts of this work:** waits by time of day in the transit network's skims (trips in the period divided into its length) and the older all-day ranking. The "one extra morning trip" figures were checked for route variants (above).

## A menu of additions for each time of day (corrected 2026-12-15 and 2026-12-16, provisional)

[service_menu.py](service_menu.py) turns the estimate above into a ranked menu, [service_menu.csv](service_menu.csv): 669 options on Metro routes, each one step (fill the gaps over 30 minutes in one part of the day, or then the gaps over 15, priced as the extra over the first step), ranked within each of the six parts of the day by benefit to all users per dollar. `what_to_add` says how many trips, toward where, between which buses. `gap_at_busiest_stop` is `no` or `partly` where the gap is on a branch or part of the route only (100 options); their benefit allows for that, and all 669 are counted below.

**4 options return at least $1 per $1** in time saved (morning peak 2, midday 1, PM peak 1): together $607 a weekday for 31 hours saved (5 of them drivers') and 41 new transit trips. 45 return at least $0.50, for $24,242, 548 hours and 765 new trips (rerun 2026-12-17 on the model with household income and size added: before it was 46, $24,603, 555 and 776; the four options at $1 or more are the same). Median ratios by part of the day: morning peak 0.33, PM peak 0.26, early 0.17, midday 0.17, evening 0.10, night 0.04. If riders turned up at random however long the gap, 31 would return $1 or more and 166 at least $0.50.

The best option in each part of the day:

| Part of the day | Route | What to add | Cost per weekday | Benefit per dollar (low to high) | If riders turned up at random |
| --- | --- | --- | --- | --- | --- |
| Early | 8 | Five trips before about 6:50, where buses are 26 to 31 minutes apart | $951 | 0.68 (0.67-0.68) | 1.31 |
| Morning peak | 56 | One trip toward downtown between the 7:12 and the 8:08 | $134 | 2.52 (1.99-2.78) | 4.29 |
| Midday | 43 | One trip between the 9:34 and the 10:30 | $126 | 1.04 (1.01-1.07) | 2.03 |
| PM peak | 184 | Three trips in 40-minute gaps between about 2:50 and 4:30 p.m. | $217 | 1.04 (1.03-1.10) | 2.08 |
| Evening | 56 | One trip toward Alki between the 6:21 and the 7:00 p.m. | $134 | 0.40 (0.40-0.40) | 0.78 |
| Night | 5 | Four trips in hour-long gaps late at night and before 5:30 a.m. | $866 | 0.21 (0.21-0.21) | 0.45 |

The low and high columns vary the drivers' time only. They do not cover the limits listed above. Time saved is not the only reason to run a bus: nothing here values access for people without a car, reliability, emissions or fares.
