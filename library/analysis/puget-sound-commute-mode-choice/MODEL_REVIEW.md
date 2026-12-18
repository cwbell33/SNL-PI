# Review of the commute mode-choice model as it stands (2026-12-17, after adding household income mix and size to the home-tract terms; distance to downtown and jobs in the work tract were added 2026-12-12)

A plain-words inventory: what is in the model, the coefficient on each term with its standard error and p-value, how it responds to changes, what is assumed and not estimated, where every input comes from, and what is weak. Everything here is provisional and no person has checked it. Detailed write-ups: [README.md](README.md) (mode choice), the [transit map](../../maps/puget-sound-commute-transit-routes/README.md), the [route ranking](../puget-sound-transit-service-priorities/README.md) (**still on the earlier linear model**, see section 10).

## 1. Summary

- **What it is:** a logit for the chance a commuter takes transit rather than drives, from each home tract to each work tract, with time in logs, fitted in two stages (CTPP pairs set the weights that vary between work tracts; ACS tract shares set the constant, home density and the park-and-ride constant).
- **What changed last (2026-12-16, adopted 2026-12-17):** the home tract's income mix (share of households under $50,000, share at $150,000 or more) and average household size were added to stage 2, after passing a rule fixed before fitting (section 12). Held-out error in transit share 5.39 to 5.07 points (25 held-out folds). The service weights barely moved (morning waiting -0.0375 to -0.0380, riding -0.800 to -0.746); home population density fell from 0.72 to 0.50; doubling frequency all day gives +22% against +25%. The coefficients before are in [log_model_parameters_before_household.csv](log_model_parameters_before_household.csv). Tables below are the current model unless a column says otherwise; the tests in sections 6 to 11 were run on the version before.
- **Before that (2026-12-12):** a test showed ln(job density) alone leaves much of "downtown against a suburb" in the weights ([destination_controls_check.py](destination_controls_check.py), section 6). Adding the work tract's distance from downtown Seattle (Westlake station) and its number of jobs improved the fit (pair log-likelihood -279,223 to -272,280; held-out tract-share correlation 0.81 to 0.825) and cut every time and frequency weight: riding -1.13 to -0.80, driving +1.83 to +1.16, morning waiting -0.049 to -0.038, walking -0.048 to -0.025, off-peak waiting -0.039 to **-0.005 (no longer distinguishable from zero, p = 0.53)**, boardings about zero. The previous coefficients are kept in [log_model_parameters_job_density_only.csv](log_model_parameters_job_density_only.csv).
- **What holds up:** it reproduces tract transit shares (correlation 0.85, 0.83 on held-out tracts), and gives the Route 48 bus-lane result of the earlier models (+29 commuters, -6 peak car trips, +26 hours of riding a weekday, against +48, -11, +26 on the job-density-only model). Morning waiting (p < 0.001), walking, riding and driving time are clearly estimated. Metro's route ridership order and park-and-ride use were checked on the model before this change (0.79; 76% of PSRC's cars, correlation 0.72) and **have not been rerun on this version**.
- **What does not:** the size of the responses to time and frequency is still uncertain. Distance to downtown may over-control (transit service is concentrated near downtown, so some of its effect could be a real service effect); a baseline for every work tract moves the weights further still, and the same-pair comparison over time ([panel](../puget-sound-commute-panel/README.md)) gives smaller morning-waiting and ride-time weights and clear off-peak and walking weights. **Treat the responses as a range, not a number** (section 6). Doubling frequency all day gives about +22% transit commuters in the main model (+25% before household terms, +57% before the 2026-12-12 refit), against +11% with the panel's weights.
- **An earlier review found and fixed one inconsistency:** the two stages had estimated different park-and-ride constants (-0.69 and -1.51). Making them agree changed the pair weights by 7 to 34%. The refit's stages agree on -1.145 (section 3).

## 2. How the model works

For a commute from home tract *i* to work tract *j*, it gives the chance that the worker takes transit rather than drives (a logit; McFadden 1974, Ben-Akiva and Lerman 1985). Transit is reached on foot or by driving to a park-and-ride lot; the two ways form a nest with parameter 0, so each commuter reaches transit whichever way is better. A tract's predicted transit share is the average over its commutes (LODES), and the weights are chosen to match observed shares. For each way of reaching transit the utility against driving is

constant + b₁·ln(riding minutes) + b₂·ln(driving minutes) + b₃·waiting minutes (morning) + b₄·off-peak waiting at the weakest leg + b₅·walking minutes + b₆·boardings + b₇·ln(job density at work) + b₈·ln(km from the work tract to downtown Seattle) + b₉·ln(jobs in the work tract) + b₁₀·ln(population density at home) + b₁₁·(share of home-tract households under $50,000) + b₁₂·(share at $150,000 or more) + b₁₃·(average household size) + b₁₄·[driving to a lot]

Riding minutes include 3 times the expected minutes late and, for a park-and-ride trip, the drive to the lot. Driving minutes are free-flow plus the road model's congestion delay. The off-peak term is the longest, over the trip's boardings, of the mean waiting (half the headway, at most 30 minutes; no service counts as 30) the boarding would have at midday, in the PM peak, in the evening and at night.

## 3. Coefficients

Stage 1 is fitted to 36,684 pairs of home and work tract (806 home tracts, 135,567 transit riders; CTPP 2017-2021) with each home tract its own baseline. Stage 2 is fitted to the transit shares of 859 tracts (ACS 2020-2024; the income and size terms are from the same survey). The two stages are iterated until they agree on the park-and-ride constant. **Standard errors are from 300 resamples that redraw CTPP home tracts for stage 1 and ACS tracts for stage 2, so they carry both stages** ([log_model_parameters.csv](log_model_parameters.csv)). p-values are normal approximations (z = coefficient / SE).

| Term | Stage | Coefficient | Standard error | z | p-value | Before household terms (2026-12-12) | Source of the feature |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Constant | 2 | -7.514 | 0.601 | -12.50 | <0.001 | -9.039 |  |
| ln(riding minutes) | 1 | -0.746 | 0.105 | -7.12 | <0.001 | -0.800 | Our transit network (agency timetables); lateness from Metro |
| ln(driving minutes) | 1 | +1.073 | 0.120 | 8.97 | <0.001 | +1.164 | r5py on OpenStreetMap, plus the road model's congestion delay |
| Waiting, morning (minutes) | 1 | -0.0380 | 0.0062 | -6.15 | <0.001 | -0.0375 | Our network: half the headway at each boarding, 6:45 to 8:45 |
| Off-peak waiting at the weakest leg (minutes) | 1 | -0.0018 | 0.0094 | -0.19 | **0.85** | -0.0053 | Our network: timetables at midday, PM peak, evening, night |
| Walking (minutes) | 1 | -0.0210 | 0.0052 | -4.00 | <0.001 | -0.0248 | Our network (3.6 km/h, 1.25 times the straight line) |
| Boardings (count) | 1 | +0.0074 | 0.0578 | 0.13 | **0.90** | -0.0043 | Our network |
| ln(job density at work tract) | 1 | +0.222 | 0.026 | 8.65 | <0.001 | +0.223 | LODES 2024 jobs per land area |
| ln(km from work tract to downtown Seattle) | 1 | -0.510 | 0.030 | -17.29 | <0.001 | -0.504 | Tract point (LODES activity-weighted) to Westlake station (47.6113, -122.3376; location TODO source) |
| ln(jobs in work tract) | 1 | +0.055 | 0.023 | 2.41 | 0.016 | +0.050 | LODES 2024 |
| ln(population density at home tract) | 2 | +0.503 | 0.061 | 8.23 | <0.001 | +0.720 | ACS and Census Gazetteer |
| Households under $50,000, per 10 points of share | 2 | +0.258 | 0.048 | 5.35 | <0.001 | (not in) | [ACS 2020-2024 B19001](../../datasets/puget-sound-tract-household-income-size/README.md); centred at 20.0 |
| Households at $150,000 or more, per 10 points of share | 2 | +0.071 | 0.030 | 2.39 | 0.017 | (not in) | Same; centred at 37.6 |
| Average household size, per person | 2 | -0.514 | 0.109 | -4.70 | <0.001 | (not in) | ACS B25010; centred at 2.5 people |
| Driving to a park-and-ride lot | 2 | -0.959 | 0.124 | -7.71 | <0.001 | -1.145 | PSRC lots; drive from the road model |

Because time is in logs, the cost of a minute depends on trip length: a minute of riding costs b₁ divided by the trip's riding minutes. In minutes of riding, for the median transit commuter (about 35 riding minutes) and for a 70-minute trip, with 95% intervals from the same resamples ([log_model_ratios.csv](log_model_ratios.csv); before household terms: [log_model_ratios_before_household.csv](log_model_ratios_before_household.csv)):

| One unit of | At 35 minutes of riding | At 70 minutes of riding |
| --- | --- | --- |
| Morning waiting, minute | 1.8 (1.2 to 2.5) | 3.6 (2.3 to 5.1) |
| Off-peak waiting at the weakest leg, minute | 0.1 (-0.5 to 1.3) | 0.2 (-1.0 to 2.5) |
| Walking, minute | 1.0 (0.6 to 1.6) | 2.0 (1.2 to 3.1) |
| A boarding | -0.4 (-5.2 to 5.7) | -0.7 (-10.4 to 11.4) |
| Driving to a lot, beyond its minutes | 45 (32 to 64) | 90 (64 to 127) |

**The consistency fix (for the earlier, job-density-only model).** Stage 1 had estimated its own park-and-ride constant (-0.69) and stage 2 then fitted -1.51. With stage 1 held at -1.51 its weights moved by 13 to 24% (riding -0.97 to -1.10, driving +1.43 to +1.76, waiting -0.036 to -0.044, walking -0.037 to -0.046, a boarding -0.076 to -0.039); iterating until the stages agree, at -1.74, moved them again (table above, against the first fit: riding -0.97, driving +1.43, waiting -0.036, off-peak -0.036, walking -0.037, boarding -0.076). The pair weights depend on the park-and-ride constant because it decides which pairs reach transit by car. The boarding weight is the most sensitive and is never distinguishable from zero.

## 4. How well it fits and what it was checked against

| Measure | Current (household terms added) | Before household terms | Job density only | Earlier ACS fit (linear) |
| --- | --- | --- | --- | --- |
| Pair log-likelihood (stage 1; 36,684 pairs) | -272,178 | -272,280 | -279,223 | |
| Correlation of predicted and observed tract shares | 0.851 | 0.818 | 0.805 | 0.833 |
| Weighted error, percentage points | 4.99 | 5.37 | 5.58 | 5.16 |
| Same, refitted on two-thirds of tracts, scored on the other 256: correlation / error | 0.830 / 5.25 | 0.825 / 5.22 | 0.81 / 5.47 | 0.835 / 5.05 |
| Modelled transit commuters between tracts (share) | 80,118 (6.9%) | 80,307 (6.9%) | 80,651 (6.9%) | 79,532 (6.8%) |
| Modelled boardings by Metro route against Metro's weekday rides, rank correlation (RapidRide only) | not rerun | not rerun | 0.79, 95 routes (0.31) | 0.81, 99 routes (0.21) |
| Modelled park-and-ride cars against PSRC's 2025 count, total and correlation by lot | not rerun | not rerun | 14,105 of 18,497; 0.72 | 12,890 of 18,497; 0.69 |
| Lots the model leaves empty / lots over capacity | not rerun | not rerun | 91 / 13 | 72 / 15 |

The current model fits tract shares better than the job-density-only model and the earlier ACS-only fit (0.851 against 0.833), though its pair-level weights are not free to chase the tract shares. On the single 256-tract holdout reported here the household terms do not lower the error (5.22 to 5.25); the gain is in the average over 25 held-out folds (section 12). The route-ridership and park-and-ride checks (compare_ridership.py, compare_lots.py) were run on the earlier model and not repeated here.

## 5. How it responds

The change in the overall transit share (7.97% of commuters between tracts) from changing every transit trip, or every drive, in the region ([model_review_checks.csv](model_review_checks.csv)). Columns: the current model as fitted; the model before household terms; the same model with the weights on riding, morning and off-peak waiting, walking and boardings replaced by the panel's (constant moved to keep the base share; [panel](../puget-sound-commute-panel/README.md)); the job-density-only model; and its within-destination version (next section). The first, second and third columns from the same function as the panel's [panel_responses.csv](../puget-sound-commute-panel/panel_responses.csv); the last two from [model_review_checks.csv](model_review_checks.csv).

| Change | Current model | Before household terms | Current model, panel weights | Job density only | Within-destination version (job density only) |
| --- | --- | --- | --- | --- | --- |
| Riding 10% faster | +5.4% | +5.9% | +1.2% | +8.6% | +2.9% |
| Driving 10% slower (congestion) | not rerun | not rerun | not applicable | +12.7% | +3.1% |
| Morning waits halved | +21% | +22% | +3.0% | +28% | +15% |
| Off-peak waits at the weakest leg halved | +0.9% | +2.7% | +7.9% | +21% | -0.3% |
| Morning and off-peak waits halved (frequency doubled all day) | +22% | +25% | +11.1% | +57% | +15% |
| Walking halved | +11.7% | +14.6% | +9.2% | +29.5% | +6.4% |
| No park-and-ride | not rerun | not rerun | | -7.1% | -3.8% |

For scale: in the job-density-only model a doubling of frequency all day (waits halved) was a ridership elasticity of about 0.65 to frequency (the current model's +22% is about 0.29); Metro's riders moved 0.6 to 1.2% for each 1% of service hours between fall 2023 and 2024, though hours changed for reasons other than frequency ([analysis](../puget-sound-metro-service-response/README.md)). The Route 48 bus-lane scenario (the 48 made 6.5 minutes faster end to end; [scenario](../../maps/puget-sound-commute-transit-routes/README.md)) through [scenario_log.py](scenario_log.py) gives +29 transit commuters, -6.4 peak-hour car trips and +25.7 hours of riding time saved a weekday on the current model (+32, -7.0 and +24.8 before household terms; +48, -11.1 and +26.4 on the job-density-only model; +44, -10.8 and +26.0 from the earlier linear model). The within-destination version would give far fewer new commuters (its response to riding time is about a third as large); that run was not done.

## 6. The main caveat: differences between destinations

The tables below were computed for the job-density-only model; the refit with distance to downtown moves the main model part of the way toward the within-destination column (last paragraph before section 7).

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

**Where that leaves the range (before the refit with distance to downtown).** Riding and driving time effects, once measurement error is allowed for, are probably between about a third and all of the main values. **Frequency effects are probably much smaller than the main model says: the two methods that remove destination effects (within-destination, panel) both put the effect of doubling all-day frequency near +15%, against +57%**; the panel also finds off-peak service matters (the within-destination cross-section did not), while morning waiting barely does. Before the panel I had written that waiting effects might be a fifth of the main model's or less (corrected within-destination waiting weight -0.009 against -0.049 in the model, imprecise), and off-peak and walking effects are not supported within destinations at all. A bus lane or a travel-time change is therefore better pinned down than a frequency or walking change, and the main model's frequency responses (waits halved +28%, frequency doubled all day +57%) should be read as upper bounds. The panel above is a first version with approximate old networks; real timetables for 2016 and 2019 would sharpen it (they need a paid Transitland plan), as would a survey that records parking and employer transit benefits.

**After the refit.** The new model's frequency response (doubling all day +25%) falls between the job-density-only model (+57%) and the within-destination version and the panel (+15% and +12%); its off-peak weight (-0.005) is no longer distinguishable from zero, as in the within-destination fit, while the panel still finds one (-0.012, SE 0.004). The three methods now agree better on the order of magnitude for frequency (about +12% to +25% for doubling all day), and still disagree on whether off-peak service matters. Whether distance to downtown over-controls is not settled: the full work-tract baselines go further than it does in every weight, but they also discard the real service differences between work tracts.

## 7. Which form was chosen, and what it cost

On home tracts held out (five folds; scored on how well the model spreads each held-out tract's transit riders over its work tracts, per rider, higher is better; [log_model_cv.csv](log_model_cv.csv); computed before the park-and-ride consistency fix, which changes the fits slightly, and before distance to downtown and jobs in the tract were added; not rerun):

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
| Downtown | Westlake station, 47.6113 N, 122.3376 W, as the point distances are measured to; km straight line from the tract's activity-weighted point, at least 0.2 | Our assumption (TODO source) |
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

1. **Destination effects** (section 6): adding distance to downtown and jobs in the tract narrowed the range (doubling frequency all day +25% against +57%; +22% with household terms), but the remaining responses to time and frequency are uncertain by about a factor of two, and whether off-peak service matters is not settled.
2. **No money.** No fares, parking prices, tolls or fuel. Density stands in for parking and car ownership, so the model cannot value a fare or parking change, and a service benefit is only a time saving.
3. **No household characteristics in the published model.** Income mix and household size have been tested and pass (section 12) but are not adopted yet. Car ownership is left out on purpose, because it depends partly on transit service and walkability.
4. **One path per pair.** Real riders choose among several; dense networks are undervalued. The weakest-leg measure is a partial fix.
5. **Different periods.** ACS 2020-2024, CTPP 2017-2021 (pandemic years inside), LODES 2024, transit service for January 2027. The pair weights rest on a commute mix from before 2022.
6. **The form was chosen partly on the sign of the boarding weight** (section 7), after trying many forms on the same data. It needs checking on data not used here (a later CTPP release, or the PSRC household travel survey).
7. **The boarding weight is not estimated** (p = 0.80) and flips sign in the within-destination version. Transfers are not valued reliably.
8. **The route ranking is still on the earlier linear model** (but a one-trip-per-route case for the 30 busiest bus routes has been run on the new model: [peak_trip_by_route.csv](../puget-sound-transit-service-priorities/peak_trip_by_route.csv)) (`scenario.py`, `service_priorities.py`). The new model has its own scenario script, [scenario_log.py](scenario_log.py), which turns utility changes into minutes of riding at each pair's own trip length. The ranking has not been ported because the cases to evaluate are being redefined (specific service and infrastructure changes, not a quarter more trips everywhere).
9. **Earlier versions** (kept for the record in README.md and the CSVs): the ACS-only fit with waiting 0.90, walking 1.54, boarding +2.1 minutes of riding (all linear); the CTPP linear refits with a boarding bonus of 7 to 13 minutes; and this model's first fit before the park-and-ride consistency fix.

## 11. How often the bus comes and how late it runs, measured apart (2026-12-15)

The model's off-peak term divides each part of the day by the trips in it, so at night it mixes how often a bus comes with how late it runs: it correlates 0.84 with how early the last bus home leaves. Its near-zero coefficient was therefore not a clean test of off-peak frequency. [span_fit.py](span_fit.py) measures the two apart, on the same trips, and refits. The versions and the four stress tests were each fixed before they were fitted; the starting-point check was added after the stress tests disagreed with the first fit.

- **Off-peak frequency:** minutes to the next departure while the route is running (actual gaps at the boarding stop; midday, PM peak and evening; the trip's weakest leg).
- **Span:** hours short of midnight that the last bus home leaves (0 to 6).

**Result: suggestive for frequency, nothing usable on span. The model is not changed.**

| | Current model (A) | Frequency in place of the old term (B) | B plus span (C) |
| --- | --- | --- | --- |
| Morning wait, per minute | -0.036 | -0.028 | -0.031 |
| Off-peak wait, per minute | -0.008 (old term) | -0.023 | -0.026 |
| Last bus one hour earlier | | | +0.048 (wrong sign) |
| Pair log-likelihood, best of 8 starting points | -272,271 | -272,234 | -272,164 |
| Held-out home tracts, log-likelihood per rider (higher is better) | -3.0058 | -3.0055 | -3.0072 |

Coefficients are the best-fitting of eight starting points for stage 1, park-and-ride constant held at each version's two-stage value ([span_model_starts.csv](span_model_starts.csv)). Held-out scores are from [span_model_cv.csv](span_model_cv.csv).

**Stress tests of B's off-peak coefficient** ([span_model_stress.csv](span_model_stress.csv); 95% intervals from 200 resamples of home tracts). Each is run twice, because how the park-and-ride constant is handled moves the answer by itself.

| Test | Park-and-ride constant held | Park-and-ride constant estimated with the pairs |
| --- | --- | --- |
| All pairs | -0.023 (-0.047 to -0.003), p = 0.06 | -0.016 (-0.035 to +0.002), p = 0.12 |
| Only trips with midday service (no peak-only routes) | -0.024 (-0.053 to +0.012), p = 0.14 | -0.022 (-0.044 to -0.002), p = 0.06 |
| Only King County homes | -0.039 (-0.063 to +0.002), p = 0.02 | -0.021 (-0.046 to +0.000), p = 0.09 |
| Only homes outside King County | -0.008 (-0.030 to +0.018), p = 0.50 | +0.000 (-0.024 to +0.024), p = 1.00 |
| A baseline for each work tract too | +0.005 (-0.017 to +0.022), p = 0.59 | +0.014 (-0.008 to +0.032), p = 0.16 |

p-values are from the coefficient over its bootstrap standard error and intervals are percentiles of the resamples, so the two can disagree at the margin. The morning wait, in the same ten fits, is negative every time (-0.018 to -0.032).

**Reading it.**

1. Measured properly, a minute of off-peak waiting goes with about 2% lower odds of commuting by transit, against about 0.5% to 1% for the old term. That is in the expected direction and survives dropping peak-only commuter routes.
2. It is not robust. It is absent outside King County and disappears when commuters to the same workplace are compared with each other (the caveat in section 6). It does not improve prediction for held-out tracts. These data cannot separate "frequent service brings riders" from "places with riders get frequent service".
3. Span cannot be estimated this way. An earlier last bus goes with *more* transit commuting, stably across starting points, most likely because express routes built for 9-to-5 commuters stop early. This says nothing about what running the last bus later would do.
4. **The fit has local optima.** B's two-stage fit as first run stopped at an off-peak coefficient of -0.030 (p = 0.009, [span_model_parameters_B.csv](span_model_parameters_B.csv)); a better-fitting solution gives -0.023 (p = 0.06). The current model gives the same stage-1 answer from all eight starting points (off-peak -0.008 to -0.009 at this park-and-ride constant). Any new version should be fitted from several starting points before a p-value is read off it. The `span_model_parameters_*.csv` files are single-start fits, kept as the record of the first run.

Counting every variant of a route in the morning wait (version E) was also tried: it does not predict better (-3.0075 per rider).

## 12. Household income and household size (2026-12-16)

Two properties of the home tract were tested: the income mix (share of households under $50,000 and share at $150,000 or more) and average household size, both from ACS 2020-2024 ([dataset](../../datasets/puget-sound-tract-household-income-size/README.md)). Car ownership was left out on purpose, because it depends partly on the transit service and walkability a household has. The versions and the four-part rule for keeping a variable were committed before any version was fitted ([household_fit.py](household_fit.py)).

**Result: both pass the rule. Adopted as the current model on 2026-12-17.** `log_time_fit.py final` now fits them (the terms are added in `mode_choice.py`'s `load`), the previous coefficients are kept in `log_model_parameters_before_household.csv`, and the scenarios, route ranking inputs and service menu were rerun on the new coefficients. The tests in sections 6 to 11 were run on the version before and are not repeated; `span_fit.py` keeps fitting without the new terms, so that record can be reproduced.

Six versions, each scored on home tracts it was not fitted to (five folds, five random splits, stage 1 held at the published fit; [household_model_screen.csv](household_model_screen.csv)):

| Added to the current model | Held-out error in transit share, points | Change | Splits with a better log-likelihood |
| --- | --- | --- | --- |
| Nothing (current model) | 5.39 | | |
| Median household income | 5.32 | -0.08 | 5 of 5 (fails the 0.1-point rule) |
| Income mix: under $50k and $150k+ | 5.22 | -0.17 | 5 of 5 |
| Household size | 5.26 | -0.14 | 5 of 5 |
| **Income mix and household size** | **5.07** | **-0.33** | **5 of 5** |
| Median income and household size | 5.17 | -0.23 | 5 of 5 |

Household size still helps on top of the income mix: a better held-out log-likelihood on all five splits and a further 0.16 points off the error ([household_model_compare_E_C.csv](household_model_compare_E_C.csv)).

The full two-stage fit with both, 300 resamples of home tracts ([household_model_parameters_E.csv](household_model_parameters_E.csv)):

| Home tract has | Odds of commuting by transit | 95% interval | p | Same sign in King, and in Pierce and Snohomish? |
| --- | --- | --- | --- | --- |
| 10 points more households under $50k | +29% | +17% to +42% | < 0.0001 | Yes (+27%, +34%) |
| 10 points more households at $150k+ | +7% | +1% to +14% | 0.017 | Yes (+4%, +5%) |
| One more person in the average household | -40% | -51% to -24% | < 0.0001 | Yes, but close to nothing outside King (-42%, -4%) |

The county columns are point estimates from the stage-2 screen ([household_model_coefficients.csv](household_model_coefficients.csv)); the income shares are relative to households between $50,000 and $150,000. Refitting from eight starting points gives the same coefficients to within 0.002.

**What changes.**

- The coefficient on home population density falls from 0.72 to 0.50: some of what density was credited with is who lives in dense places.
- The service weights barely move. Morning waiting is -0.0380 per minute against -0.0375, off-peak waiting is still indistinguishable from zero (-0.002, p = 0.85), riding -0.75 against -0.80, walking -0.021 against -0.025. Doubling frequency all day now gives +22% transit commuters instead of +25% (section 5), and the Route 48 bus lanes +29 commuters instead of +32.
- Fit to all tracts improves (correlation 0.818 to 0.851, error 5.37 to 4.99 points). On the single 30% holdout that `log_time_fit.py` reports, it does not: correlation 0.825 to 0.830, error 5.22 to 5.25. The gain above is the average over 25 held-out folds, which is the test fixed in advance.

**Reading it.**

1. These are differences between neighbourhoods. More transit commuting where there are more high-income households does not show that the high-income people are the ones riding.
2. The low-income effect is the solid one. The high-income effect is small and about half as large within either part of the region as in the pooled fit.
3. Household size is mostly a King County result. It may stand for families with children, whose trips are harder to make on transit, or for the kind of housing; these data do not say which.
4. None of the three is an effect of changing anyone's income or household. They belong in the model so that other coefficients are not credited with them, and so that predicted ridership by neighbourhood is closer.

## 13. Does it match actual ridership, and does it agree with natural-experiment research? (2026-12-17)

Both checks are on the current model (with household income and size). The first is the model against counts. The second is a comparison of its weights with studies that have better controls than ours; a person has not yet opened these sources (the README's source rows say `TODO`).

### 13a. Against actual ridership

**Tracts** ([validation_fit.py](validation_fit.py); [by group](validation_by_group.csv), [by decile](validation_by_decile.csv), [by tract](validation_by_tract.csv)). For each tract the prediction comes from a stage-2 fit that never saw it (five folds; stage 1 saw every tract). Car and transit commuters, ACS 2020-2024:

| | Tracts | Observed transit share | Predicted | Mean absolute error, points | Correlation |
| --- | --- | --- | --- | --- | --- |
| Region | 859 | 7.05% | 7.06% | 3.3 | 0.85 |
| King County | 494 | 10.55% | 10.26% | 4.3 | 0.83 |
| Pierce County | 192 | 2.60% | 2.56% | 1.9 | 0.50 |
| Snohomish County | 173 | 3.66% | 4.47% | 2.5 | 0.55 |

Grouping tracts into ten equal-sized groups by predicted share, the observed share rises with the prediction all the way up (1.0% observed against 0.7% predicted in the lowest group, 26.5% against 25.0% in the highest). The worst gap is the eighth group, 7.8% observed against 9.3% predicted. Most of the fit is King County against the rest of the region. Within Pierce and Snohomish it is weaker (correlation about 0.5), and Snohomish is overpredicted by 0.8 points.

**Routes** ([ridership_fit_current.csv](../../maps/puget-sound-commute-transit-routes/ridership_fit_current.csv)). The model's morning commute boardings by Metro route against Metro's average weekday rides, fall 2024. They count different things (commuters, one direction, 6:45 to 8:45 against every ride all day), so the ratio is not expected to be one; the check is whether routes rank alike:

| Routes | Matched | Rank correlation, now | Job-density-only model (earlier) | Median ratio |
| --- | --- | --- | --- | --- |
| All matched | 97 | 0.80 | 0.79 | 0.17 |
| RapidRide | 8 | 0.48 | 0.31 | 0.41 |
| Other Metro routes | 80 | 0.74 | 0.74 | 0.15 |
| DART and shuttles | 9 | 0.52 | 0.43 | 0.08 |

Twenty-five Metro routes (20,821 rides) have no modelled riders, and 23 routes in the model are not in Metro's table (13,904 boardings). The RapidRide ranking is better than in the job-density-only model but eight routes is a small sample, and the other groups barely moved.

**Park-and-ride lots** ([lot_use_fit_current.csv](../../maps/puget-sound-commute-transit-routes/lot_use_fit_current.csv)). Modelled commuters who drive to a lot, against cars PSRC counted there in 2025: 12,879 against 18,497 (70%; 76% in the job-density-only model); correlation by lot 0.71 (0.72 before), rank 0.62 (0.58 before); 12 of the top 20 lots are the same. The model leaves 89 of 160 lots nearly empty (91 before), including 9 where PSRC counted 100 or more cars (9 before), and puts more commuters than spaces at 11 lots (13 before). The same weaknesses: it undercounts overall and leaves many lots with no riders.

### 13b. Against research with better controls

Compared with the model's weights at the median 35-minute ride. "Quasi-experimental" below means the study uses variation from a service change or a strike, with a comparison group or the same route over time; the others are surveys or choice experiments, listed as the usual benchmark.

| What | This model | Research | Same direction? |
| --- | --- | --- | --- |
| **Waiting against riding.** Minutes of riding a minute of waiting is worth | 1.8 (1.2 to 2.5) at 35 minutes; 3.6 at 70 | **Quasi-experimental:** Jakarta's bus rapid transit expansion, 2016 to 2020, matched to route-launch event studies: 2.4 times for BRT stops, 4.2 times for ordinary stops (Kreindler et al. 2023). Benchmark: UK pooled evidence, 1.47 times (Wardman 2001a, as reported in Wardman 2004); recommended 2.5 times (Wardman 2004). | **Yes, inside the range** |
| **Boardings** (transfers), beyond the waiting and riding they bring | -0.4 min (-5.2 to +5.7) | **Quasi-experimental:** Jakarta finds no transfer penalty beyond waiting and riding; for BRT it rules out a cost of more than 4.3 minutes of bus time. The review it cites finds 22 minutes on average (5 to 50) in mostly hypothetical choices (Currie 2005, second-hand). | **Yes**: ours is also about zero, well under 22 |
| **Frequency** (waits all day halved) | transit commuters +22%, an elasticity of about 0.29 | **Within-route panel, not a policy shock:** weekday boardings per route segment, four US agencies, 2012 to 2018: elasticity 0.66 to 0.78 (Berrebi et al. 2021, Table 6); comparing route segments at one time gives 1.21 to 1.50. Metro's own year-on-year change gives 0.6 to 1.2 per cent of platform hours ([service response](../puget-sound-metro-service-response/README.md)). | **Same sign, ours is smaller**: boardings also include new trips and switches between routes; ours counts commuters choosing between car and transit |
| **Riding time** (10% faster) | +5.4% (elasticity about 0.5) | **Quasi-experimental:** Chile, about 500 routes, bus rapid transit corridors raised speeds about 7% at peak and 5% off-peak; peak ridership showed no detectable change, off-peak ridership rose about 10%, and one estimator found no ridership effect at all (González and Silva 2025, Table 2, Fig. 1). | **Cannot tell**: their ridership intervals are wide |
| **Walking** | 1.0 min of riding per minute (0.6 to 1.6) at 35 minutes | Benchmark only: 1.66 times (Wardman 2001a); about 2 times recommended (Wardman 2004). No quasi-experimental estimate found. | Same sign; **ours is at or below the low end** |
| **Off-peak waiting** | about zero (p = 0.85) | Nothing contradicts a role for it: Chile's off-peak ridership responded more than peak. The usual rule that off-peak elasticities run 1.5 to 2 times peak is from a review the Chile paper cites, not tested there. | **Unclear**; our test uses commuters only (sections 6 and 11) |
| **Driving time and cost**, **home density**, **income mix and household size**, **park-and-ride** | see section 3 | No quasi-experimental study of these weights found in this scan; the Stockholm trial's transit effects were not located. | **Not checked** |

**Reading it.** The weights on time (waiting, riding, boardings) are the ones the quasi-experimental research can speak to, and they are in the same direction and plausible size. The strongest agreement is on waiting against riding and on transfers, both from Jakarta, a very different city. The frequency elasticity is lower than the panel evidence; the panel's weights (section 5) give a lower one still, and the panel estimate carries its own endogeneity caveat (service may follow demand). Neighbourhood terms (density, income, household size) are controls we cannot test this way.

**What was not read.** The Chicago study of Almagro et al. (NBER 32185) could not be fetched (403), and only a research brief was read; its estimates are not used. Tsivanidis (2026) on Bogotá was read, but it estimates commuting-location elasticities, not mode weights. The Hall, Palsson and Price study of Uber and transit could not be fetched. These numbers are from papers read by an agent, not by a person.
