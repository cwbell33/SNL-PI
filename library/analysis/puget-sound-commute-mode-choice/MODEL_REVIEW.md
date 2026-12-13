# Review of the commute mode-choice model as it stands (2026-12-12, after the log-time rebuild and a first critical review)

A plain-words inventory: what is in the model, the coefficient on each term with its standard error and p-value, how it responds to changes, what is assumed and not estimated, where every input comes from, and what is weak. Everything here is provisional and no person has checked it. Detailed write-ups: [README.md](README.md) (mode choice), the [transit map](../../maps/puget-sound-commute-transit-routes/README.md), the [route ranking](../puget-sound-transit-service-priorities/README.md) (**still on the earlier linear model**, see section 10).

## 1. Summary

- **What it is:** a logit for the chance a commuter takes transit rather than drives, from each home tract to each work tract, with time in logs, fitted in two stages (CTPP pairs set the weights that vary between work tracts; ACS tract shares set the constant, home density and the park-and-ride constant).
- **What holds up:** it reproduces tract transit shares (correlation 0.81), Metro's route ridership order (0.79) and park-and-ride use (76% of PSRC's cars, correlation 0.72), and it gives the same Route 48 bus-lane result as the earlier model (+48 commuters, -11 peak car trips, +26 hours of riding a weekday).
- **What does not:** the size of its responses to time and frequency. Differences *between* destinations (downtown against a suburb) drive most of what the pair data show. A version that can only use differences between pairs sharing a work tract fits the tract shares just as well but responds 2 to 4 times less, and has no off-peak effect at all (section 6). **Treat the responses as a range, not a number** (section 6 has two attempts to narrow it: time effects of riding and driving look to be between about a third and all of the main values once measurement error is allowed for; waiting, walking and off-peak effects stay unresolved).
- **A first review found and fixed one inconsistency:** the two stages had estimated different park-and-ride constants (-0.69 and -1.51). Making them agree (-1.74) changed the pair weights by 7 to 34%, and the boarding weight by three quarters (section 3). Numbers I gave earlier for this model are superseded by these.

## 2. How the model works

For a commute from home tract *i* to work tract *j*, it gives the chance that the worker takes transit rather than drives (a logit; McFadden 1974, Ben-Akiva and Lerman 1985). Transit is reached on foot or by driving to a park-and-ride lot; the two ways form a nest with parameter 0, so each commuter reaches transit whichever way is better. A tract's predicted transit share is the average over its commutes (LODES), and the weights are chosen to match observed shares. For each way of reaching transit the utility against driving is

constant + b₁·ln(riding minutes) + b₂·ln(driving minutes) + b₃·waiting minutes (morning) + b₄·off-peak waiting at the weakest leg + b₅·walking minutes + b₆·boardings + b₇·ln(job density at work) + b₈·ln(population density at home) + b₉·[driving to a lot]

Riding minutes include 3 times the expected minutes late and, for a park-and-ride trip, the drive to the lot. Driving minutes are free-flow plus the road model's congestion delay. The off-peak term is the longest, over the trip's boardings, of the mean waiting (half the headway, at most 30 minutes; no service counts as 30) the boarding would have at midday, in the PM peak, in the evening and at night.

## 3. Coefficients

Stage 1 is fitted to 36,684 pairs of home and work tract (806 home tracts, 135,567 transit riders; CTPP 2017-2021) with each home tract its own baseline. Stage 2 is fitted to the transit shares of 859 tracts (ACS 2020-2024). The two stages are iterated until they agree on the park-and-ride constant. **Standard errors are from 300 resamples that redraw CTPP home tracts for stage 1 and ACS tracts for stage 2, so they carry both stages** ([log_model_parameters.csv](log_model_parameters.csv)). p-values are normal approximations (z = coefficient / SE).

| Term | Stage | Coefficient | Standard error | z | p-value | Source of the feature |
| --- | --- | --- | --- | --- | --- | --- |
| Constant | 2 | -11.050 | 0.668 | -16.54 | <0.001 | |
| ln(riding minutes) | 1 | -1.135 | 0.105 | -10.79 | <0.001 | Our transit network (agency timetables); lateness from Metro |
| ln(driving minutes) | 1 | +1.832 | 0.120 | 15.25 | <0.001 | r5py on OpenStreetMap, plus the road model's congestion delay |
| Waiting, morning (minutes) | 1 | -0.0489 | 0.0072 | -6.76 | <0.001 | Our network: half the headway at each boarding, 6:45 to 8:45 |
| Off-peak waiting at the weakest leg (minutes) | 1 | -0.0386 | 0.0096 | -4.01 | <0.001 | Our network: timetables at midday, PM peak, evening, night |
| Walking (minutes) | 1 | -0.0482 | 0.0055 | -8.82 | <0.001 | Our network (3.6 km/h, 1.25 times the straight line) |
| Boardings (count) | 1 | -0.0171 | 0.0666 | -0.26 | **0.80** | Our network |
| ln(job density at work tract) | 1 | +0.513 | 0.017 | 31.07 | <0.001 | LODES 2024 jobs per land area |
| ln(population density at home tract) | 2 | +0.644 | 0.067 | 9.65 | <0.001 | ACS and Census Gazetteer |
| Driving to a park-and-ride lot | 2 | -1.742 | 0.132 | -13.23 | <0.001 | PSRC lots; drive from the road model |

Because time is in logs, the cost of a minute depends on trip length: a minute of riding costs b₁ divided by the trip's riding minutes. In minutes of riding, for the median transit commuter (about 35 riding minutes) and for a 70-minute trip, with 95% intervals from the same resamples ([log_model_ratios.csv](log_model_ratios.csv)):

| One unit of | At 35 minutes of riding | At 70 minutes of riding |
| --- | --- | --- |
| Morning waiting, minute | 1.5 (1.1 to 2.0) | 3.0 (2.1 to 4.0) |
| Off-peak waiting at the weakest leg, minute | 1.2 (0.6 to 1.9) | 2.4 (1.1 to 3.8) |
| Walking, minute | 1.5 (1.1 to 1.9) | 3.0 (2.2 to 3.8) |
| A boarding | 0.5 (-3.5 to 4.7) | 1.1 (-7.0 to 9.3) |
| Driving to a lot, beyond its minutes | 54 (44 to 67) | 107 (88 to 135) |

**The consistency fix.** Stage 1 had estimated its own park-and-ride constant (-0.69) and stage 2 then fitted -1.51. With stage 1 held at -1.51 its weights moved by 13 to 24% (riding -0.97 to -1.10, driving +1.43 to +1.76, waiting -0.036 to -0.044, walking -0.037 to -0.046, a boarding -0.076 to -0.039); iterating until the stages agree, at -1.74, moved them again (table above, against the first fit: riding -0.97, driving +1.43, waiting -0.036, off-peak -0.036, walking -0.037, boarding -0.076). The pair weights depend on the park-and-ride constant because it decides which pairs reach transit by car. The boarding weight is the most sensitive and is never distinguishable from zero.

## 4. How well it fits and what it was checked against

| Measure | Log-time, two stages | Earlier ACS fit (linear) |
| --- | --- | --- |
| Correlation of predicted and observed tract shares | 0.805 | 0.833 |
| Weighted error, percentage points | 5.58 | 5.16 |
| Same, refitted on two-thirds of tracts, scored on the other 256: correlation / error | 0.81 / 5.47 | 0.835 / 5.05 |
| Modelled transit commuters between tracts (share) | 80,651 (6.9%) | 79,532 (6.8%) |
| Modelled boardings by Metro route against Metro's weekday rides, rank correlation (RapidRide only) | 0.79, 95 routes (0.31) | 0.81, 99 routes (0.21) |
| Modelled park-and-ride cars against PSRC's 2025 count, total and correlation by lot | 14,105 of 18,497; 0.72 | 12,890 of 18,497; 0.69 |
| Lots the model leaves empty / lots over capacity | 91 / 13 | 72 / 15 |

The two-stage model fits tract shares a little worse than the earlier fit because the pair-level weights are not free to chase the tract shares. Ridership by route and lot use are about the same.

## 5. How it responds

The change in the overall transit share (7.97% of commuters between tracts) from changing every transit trip, or every drive, in the region ([model_review_checks.csv](model_review_checks.csv)). Left: the model as fitted. Right: the version that uses only differences between pairs sharing a work tract (next section).

| Change | Main model | Within-destination version |
| --- | --- | --- |
| Riding 10% faster | +8.6% | +2.9% |
| Driving 10% slower (congestion) | +12.7% | +3.1% |
| Morning waits halved | +28% | +15% |
| Off-peak waits at the weakest leg halved | +21% | -0.3% |
| Morning and off-peak waits halved (frequency doubled all day) | +57% | +15% |
| Walking halved | +29.5% | +6.4% |
| No park-and-ride | -7.1% | -3.8% |

For scale: in the main model a doubling of frequency all day (waits halved) is a ridership elasticity of about 0.65 to frequency; Metro's riders moved 0.6 to 1.2% for each 1% of service hours between fall 2023 and 2024, though hours changed for reasons other than frequency ([analysis](../puget-sound-metro-service-response/README.md)). The Route 48 bus-lane scenario (the 48 made 6.5 minutes faster end to end; [scenario](../../maps/puget-sound-commute-transit-routes/README.md)) through [scenario_log.py](scenario_log.py) gives +48 transit commuters, -11.1 peak-hour car trips and +26.4 hours of riding time saved a weekday, against +44, -10.8 and +26.0 from the earlier model. The within-destination version would give far fewer new commuters (its response to riding time is about a third as large); that run was not done.

## 6. The main caveat: differences between destinations

A baseline for each home tract removes everything about where people live, but not what the work tracts are like. Downtown has long, congested drives, frequent all-day service and expensive parking, and these go together. So part of what the pair data attribute to driving time, waiting and walking is really "downtown against a suburb". Adding a baseline for each work tract too keeps only differences between pairs that share a work tract ([model_review_checks.py](model_review_checks.py)):

| Weight | Home-tract baselines (the model) | Home and work tract baselines |
| --- | --- | --- |
| ln(riding minutes) | -1.13 | -0.40 |
| ln(driving minutes) | +1.83 | +0.48 |
| Morning waiting | -0.049 | -0.026 |
| Off-peak waiting, weakest leg | -0.038 | **+0.0005** |
| Walking | -0.048 | -0.011 |
| Boardings | -0.017 | **+0.056** (a bonus again) |
| Tract-share correlation / error | 0.805 / 5.58 | 0.806 / 5.50 |

The second version fits the tract shares as well as the first, so the tract data cannot say which is right. The truth is probably between them: the within-destination version has less variation to work with and more measurement error, which shrinks weights toward zero. For decisions, this means: **time and frequency effects are uncertain by a factor of two to four, whichever kind of change; and the claim that consistent evening and night service raises transit use is not supported by within-destination variation** (it may still be true, since evening and night service is concentrated where the destinations are, but the data cannot show it separately from the destination).

**How much do the destination controls already capture? (2026-12-12)** The model controls for the work tract with ln(job density), a stand-in for parking cost and downtown-ness. [destination_controls_check.py](destination_controls_check.py) refits stage 1 with different destination controls ([destination_controls_check.csv](destination_controls_check.csv)); the weights are per minute or per log unit, and the last column is a baseline for every work tract (a different sample of 31,531 pairs, so its log-likelihood is not comparable):

| Weight | No destination control | Job density (the model) | Plus distance to downtown and jobs in the tract | Baseline for each work tract |
| --- | --- | --- | --- | --- |
| ln(riding minutes) | -1.40 | -0.97 | -0.71 | -0.33 |
| ln(driving minutes) | +2.41 | +1.43 | +0.97 | +0.37 |
| Morning waiting | -0.073 | -0.036 | -0.035 | -0.022 |
| Off-peak waiting, weakest leg | -0.051 | -0.036 | **-0.007** | -0.003 |
| Walking | -0.084 | -0.037 | -0.020 | -0.011 |
| Boardings | -0.147 | -0.076 | -0.017 | +0.032 |
| Log-likelihood | -300,371 | -277,964 | **-271,970** | |

Job density is a real control: it roughly halves the waiting and walking weights. But it is not enough: adding two more destination measures (distance from downtown Seattle and the number of jobs in the tract) improves the fit by 6,000 log-likelihood units with two terms and moves every weight further toward the work-tract-baseline values. **The off-peak effect all but disappears (-0.036 to -0.007) once distance to downtown is controlled: much of the "consistent service" effect in the cross-section was downtown-ness.** Morning waiting is steadier (-0.036 to -0.035, and -0.022 with full baselines). What job density and distance still miss is what makes a destination different beyond its density and distance: parking price, employers' transit passes, and how central it is in the transit network.

**Two attempts to narrow the range (2026-12-12).**

*Correcting the within-destination weights for measurement error* ([measurement_error_check.py](measurement_error_check.py), [measurement_error_check.csv](measurement_error_check.csv)). With a baseline for each work tract, what is left is small variation in time, and error in how we measure it pulls its weight toward zero. Riding, driving and waiting each have an independent second measure, used as instruments in a control function: for riding time r5py's timetable-based transit time; for driving time the road model's own congested minutes (a separate routing; r5py's free-flow time is the base of ours); for waiting the extra time r5py's timetable adds to a typical departure over its best one (its median less its 5th-percentile transit time over 7:00 to 9:00, [r5_wait_measure.py](r5_wait_measure.py)). r5py's detailed itineraries, which give each trip's waiting and walking directly, were tried first and were too slow (about five seconds a pair, and out of memory with a short window). On transit on foot only (26,888 pairs, 687 home tracts; standard errors from 100 resamples of home tracts):

| Weight | Home-tract baselines | Home and work baselines | Same, corrected for measurement error |
| --- | --- | --- | --- |
| ln(riding minutes) | -1.48 | -0.39 (SE 0.11) | **-0.93 (SE 0.43)** |
| ln(driving minutes) | +2.74 | +0.40 (SE 0.14) | **+0.90 (SE 0.36)** |
| Morning waiting | -0.064 | -0.015 (SE 0.008) | **-0.009 (SE 0.016)** |
| Off-peak waiting, weakest leg | -0.035 | +0.005 (SE 0.008) | +0.005 (SE 0.008), not corrected |
| Walking | -0.074 | -0.008 (SE 0.005) | -0.004 (SE 0.007), not corrected |

The corrected riding and driving weights are more than double the uncorrected within-destination ones and about 63% and 33% of the home-tract ones, with wide intervals. **Waiting did not rise:** its corrected weight is -0.009 (SE 0.016), about 15% of the home-tract value and 3.5 standard errors away from it, from a reasonably strong instrument (first-stage partial R-squared 0.43; 0.82 for riding, 0.98 for driving). So the large waiting effect in the main model looks mostly like a difference between destinations (frequent all-day service is where the downtown jobs are), not a response to frequency within a destination; but the within-destination estimate is itself imprecise and the instrument measures timetable waiting, which may differ from what riders respond to. The correction terms are not individually significant (0.62, -0.52 and -0.005, SE 0.45, 0.44 and 0.015), so measurement error in riding and driving is plausible, not established. Off-peak waiting, walking and boardings have no independent second measure and stay near zero.

*Metro's route-level response* ([service_response_log.py](../puget-sound-metro-service-response/service_response_log.py), [model_elasticity_log.csv](../puget-sound-metro-service-response/model_elasticity_log.csv)). A quarter more trips at all times of day on 20 busy Metro routes, boardings on the route after against before: median elasticity 1.11 (middle half 0.95 to 1.79) with the main weights and 0.95 (0.65 to 1.72) with the within-destination ones, against Metro's own 0.6 to 1.2 (a mix of frequency and other service changes). **This does not discriminate:** most of a route's gain is riders switching from other routes, which depends on times and not on the mode-choice weights, and the versions differ on what matters, new transit riders (2,026 and 784 across the 20 routes: 21% and 9% of the added boardings), which route data cannot see.

*Comparing the same pairs over time* ([puget-sound-commute-panel](../puget-sound-commute-panel/README.md)). CTPP 2012-2016 against 2017-2021 for 4,882 pairs of tract groups, with approximate old networks built from Metro's route-level service history (the archived timetables need a paid Transitland plan). A pair is compared with itself, so nothing about its destination can confound the weights. Per unit: off-peak waiting at the weakest leg -0.012 (SE 0.004) and walking -0.014 (SE 0.006) are clearly negative; morning waiting -0.004 (SE 0.007), log riding time -0.16 (SE 0.11) and boardings -0.07 (SE 0.05) are not distinguishable from zero; with a destination-specific shift the picture is the same. These are 8% to 32% of the cross-section weights, and probably too small, since mismeasured service changes pull weights toward zero. Doubling all-day frequency would raise the transit share by about 14% on these weights (3.8% from morning waits, 9.4% from off-peak), the same as the within-destination cross-section (15%) and a quarter of the main model's 57%.

**Where that leaves the range.** Riding and driving time effects, once measurement error is allowed for, are probably between about a third and all of the main values. **Frequency effects are probably much smaller than the main model says: the two methods that remove destination effects (within-destination, panel) both put the effect of doubling all-day frequency near +15%, against +57%**; the panel also finds off-peak service matters (the within-destination cross-section did not), while morning waiting barely does. Before the panel I had written that waiting effects might be a fifth of the main model's or less (corrected within-destination waiting weight -0.009 against -0.049 in the model, imprecise), and off-peak and walking effects are not supported within destinations at all. A bus lane or a travel-time change is therefore better pinned down than a frequency or walking change, and the main model's frequency responses (waits halved +28%, frequency doubled all day +57%) should be read as upper bounds. The panel above is a first version with approximate old networks; real timetables for 2016 and 2019 would sharpen it (they need a paid Transitland plan), as would a survey that records parking and employer transit benefits.

## 7. Which form was chosen, and what it cost

On home tracts held out (five folds; scored on how well the model spreads each held-out tract's transit riders over its work tracts, per rider, higher is better; [log_model_cv.csv](log_model_cv.csv); computed before the park-and-ride consistency fix, which changes the fits slightly):

| Form | Held-out log-likelihood per rider | Boarding |
| --- | --- | --- |
| Linear time, off-peak waiting summed over legs (the earlier CTPP refit) | -3.0076 | bonus |
| Linear time, off-peak at the weakest leg | -3.0128 | bonus |
| Logs, off-peak waiting summed over legs | **-3.0055** | bonus |
| **Logs, off-peak at the weakest leg (the model)** | -3.0099 | penalty |
| Same, no boardings term | -3.0089 | |
| Logs, no off-peak term | -3.0104 | penalty |

All forms predict about equally well. The best (logs, summed over legs) beats the chosen form by 0.0044 per rider, about 600 log-likelihood units. **I chose the chosen form because the boarding comes out with the expected sign, not because it predicts best, after trying a dozen forms on the same data.** The off-peak term improves held-out prediction over having none by only 0.0005 per rider (about 70 units).

## 8. Assumed, not estimated

| Item | Value | Basis |
| --- | --- | --- |
| Nest parameter (two ways to reach transit) | 0 | The likelihood rises to this limit |
| Weight on expected lateness | 3 minutes of riding per minute late | British rail forecasting handbook, per Wardman and Batley (2014); not opened by us |
| Minutes late when a Metro trip is late | 8 | Our assumption (TODO source) |
| Walking | 3.6 km/h along 1.25 times the straight line; to stops within 1.2 km of a tract point, between stops within 0.3 km | r5py's speed; the rest our assumption |
| Longest wait | 30 minutes (also what no service counts as in the off-peak term) | Our assumption |
| Wait at a boarding | Half the headway | Standard for random arrivals |
| Park-and-ride | Lots within 0.4 km walk of a stop; the drive at most half the drive to work | Our assumptions (TODO sources) |
| Transit availability | A trip exists only if the network finds one; the 1.2 km walking limit leaves 7% of transit commuters without a trip | |
| Path choice | The quickest path on the clock in the fit; scenarios choose paths on the model's own cost | |
| Value of an hour | $27.68: USDOT's $19.40 personal rate scaled by Seattle/US median household income | USDOT guidance, ACS |
| Operating cost per revenue hour | $256.20 | FTA National Transit Database, 2024, directly operated Metro bus |

## 9. Where each input comes from

| Input | Source | Period | Notes |
| --- | --- | --- | --- |
| Share of home-tract workers using transit, and car, taxi, motorcycle | Census ACS 5-year, table B08301 ([dataset](../../datasets/puget-sound-tract-commute-modes/README.md)) | 2020-2024 | Stage 2's outcome; 863 tracts |
| Workers by mode between tract pairs | Census CTPP, table B302103 ([dataset](../../datasets/ctpp-tract-to-tract-commute-modes/README.md)) | 2017-2021 | Stage 1's outcome; rounded, small flows withheld; pair file not committed (terms unconfirmed) |
| Commutes between tracts (weights for averaging); jobs per tract | Census LODES ([dataset](../../datasets/puget-sound-commute-flows-lodes/README.md)) | 2024 | 288,926 pairs; remote workers count at their employer; job density is jobs located in the work tract per land area |
| Population and land area | [dataset](../../datasets/puget-sound-tract-population/README.md) (ACS and Gazetteer) | 2020-2024 | |
| Driving time at 7:00 a.m. | r5py on OpenStreetMap ([dataset](../../datasets/puget-sound-tract-travel-times/README.md)) | OSM downloaded 2026-12-08 | Free-flow; license TODO |
| Congestion delay | Our road model ([map](../../maps/puget-sound-commute-road-volumes/README.md)): equilibrium assignment of the 7:00 to 7:59 commute trips with background traffic from counts | 2024 to 2025 data | Lanes from OSM; leaving times from ACS B08302 ([dataset](../../datasets/puget-sound-tract-departure-times/README.md)); counts from [WSDOT](../../datasets/wsdot-traffic-counts-puget-sound/README.md) and [SDOT](../../datasets/seattle-arterial-traffic-volumes-2024/README.md) |
| Transit riding, waiting, walking, boardings; waiting at other times of day | Our transit network from agency timetables (King County Metro, Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries, Seattle Monorail) ([map](../../maps/puget-sound-commute-transit-routes/README.md)) | Wednesday 13 January 2027 service; downloaded 2026-12-08 | Morning window 6:45 to 8:45; midday 9:00 to 15:00, PM 15:00 to 18:30, evening 18:30 to 22:00, night 22:00 to 5:00 |
| Expected lateness of Metro trips | King County Metro 2025 System Evaluation, Table 15 ([dataset](../../datasets/king-county-metro-route-ridership/README.md)) | Fall 2024 | Weekday share late by route; Metro routes only |
| Park-and-ride lots, capacity, cars parked | PSRC park-and-ride database ([dataset](../../datasets/psrc-park-and-ride-lots/README.md)) | 2025 | License TODO |
| Metro weekday rides and platform hours by route | King County Metro 2025 System Evaluation, Table 18 | Fall 2023 and 2024 | Used to check the model and in the ranking |
| When non-commute transit trips start; share that are commutes | NHTS 2022 ([dataset](../../datasets/nhts-2022-transit-time-of-day/README.md)) | 2022 | National, 299 transit trips; route ranking only |
| Value of time; operating cost | USDOT BCA Guidance 2025, Table A-2 ([dataset](../../datasets/usdot-value-of-travel-time/README.md)); ACS median household income ([dataset](../../datasets/acs-median-income-seattle-metro-and-us/README.md)); FTA National Transit Database ([dataset](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)) | 2023 dollars; 2024 | |

## 10. What is still missing or weak

1. **Destination effects** (section 6): responses to time and frequency are uncertain by a factor of two to four, and the off-peak finding is not identified within destinations.
2. **No money.** No fares, parking prices, tolls or fuel. Density stands in for parking and car ownership, so the model cannot value a fare or parking change, and a service benefit is only a time saving.
3. **No household characteristics.** Income, car ownership and zero-vehicle households by tract (in the ACS) are unused; people without a car are the riders for whom service matters most.
4. **One path per pair.** Real riders choose among several; dense networks are undervalued. The weakest-leg measure is a partial fix.
5. **Different periods.** ACS 2020-2024, CTPP 2017-2021 (pandemic years inside), LODES 2024, transit service for January 2027. The pair weights rest on a commute mix from before 2022.
6. **The form was chosen partly on the sign of the boarding weight** (section 7), after trying many forms on the same data. It needs checking on data not used here (a later CTPP release, or the PSRC household travel survey).
7. **The boarding weight is not estimated** (p = 0.80) and flips sign in the within-destination version. Transfers are not valued reliably.
8. **The route ranking is still on the earlier linear model** (`scenario.py`, `service_priorities.py`). The new model has its own scenario script, [scenario_log.py](scenario_log.py), which turns utility changes into minutes of riding at each pair's own trip length. The ranking has not been ported because the cases to evaluate are being redefined (specific service and infrastructure changes, not a quarter more trips everywhere).
9. **Earlier versions** (kept for the record in README.md and the CSVs): the ACS-only fit with waiting 0.90, walking 1.54, boarding +2.1 minutes of riding (all linear); the CTPP linear refits with a boarding bonus of 7 to 13 minutes; and this model's first fit before the park-and-ride consistency fix.
