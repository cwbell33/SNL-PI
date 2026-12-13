# Review of the commute mode-choice model as it stands (2026-12-12, after the log-time rebuild)

A plain-words inventory: what is in the model, the coefficient on each term with its standard error and p-value, what is assumed and not estimated, where every input comes from, and what is still weak. Everything here is provisional and no person has checked it. Detailed write-ups: [README.md](README.md) (mode choice), the [transit map](../../maps/puget-sound-commute-transit-routes/README.md), the [route ranking](../puget-sound-transit-service-priorities/README.md) (**still on the earlier linear model**, see section 9).

## 1. What changed in the rebuild

- **Time enters in logs, not minutes.** A minute of riding costs the same on a 30-minute and a 150-minute trip in the earlier model, which over-penalised long trips and made a boarding look like a *bonus* (tests: [boarding_diagnostics.py](boarding_diagnostics.py), section 7).
- **Off-peak service is measured at the trip's weakest leg,** not summed over legs. Summing half-headways over every boarding made the off-peak term grow with the number of boardings, which also produced the bonus.
- **Two stages instead of two disagreeing fits.** Stage 1 takes the weights that vary between work tracts from the CTPP pair data; stage 2 fits the terms that only vary between home tracts (constant, population density, driving to a lot) to the ACS tract shares, holding stage 1 fixed. Walking, waiting and boardings now have one estimate each, not an ACS one and a CTPP one.
- **Result:** a boarding is a small penalty (as expected), though still not distinguishable from zero.

## 2. How the model works

For a commute from home tract *i* to work tract *j*, it gives the chance that the worker takes transit rather than drives (a logit; McFadden 1974, Ben-Akiva and Lerman 1985). Transit is reached on foot or by driving to a park-and-ride lot; the two ways form a nest with parameter 0, so each commuter reaches transit whichever way is better. A tract's predicted transit share is the average over its commutes (LODES), and the weights are chosen to match observed shares. For each way of reaching transit the utility against driving is

constant + b₁·ln(riding minutes) + b₂·ln(driving minutes) + b₃·waiting minutes (morning) + b₄·off-peak waiting at the weakest leg + b₅·walking minutes + b₆·boardings + b₇·ln(job density at work) + b₈·ln(population density at home) + b₉·[driving to a lot]

Riding minutes include 3 times the expected minutes late and, for a park-and-ride trip, the drive to the lot. Driving minutes are free-flow plus the road model's congestion delay. The off-peak term is the longest, over the trip's boardings, of the mean waiting (half the headway, at most 30 minutes; no service counts as 30) the boarding would have at midday, in the PM peak, in the evening and at night.

## 3. Coefficients

Stage 1 is fitted to 36,684 pairs of home and work tract (806 home tracts, 135,567 transit riders; CTPP 2017-2021) with each home tract its own baseline. Stage 2 is fitted to the transit shares of 859 tracts (ACS 2020-2024). **Standard errors are from 300 resamples that redraw CTPP home tracts for stage 1 and ACS tracts for stage 2, so they carry both stages** ([log_model_parameters.csv](log_model_parameters.csv)). p-values are normal approximations (z = coefficient / SE).

| Term | Stage | Coefficient | Standard error | z | p-value | Source of the feature |
| --- | --- | --- | --- | --- | --- | --- |
| Constant | 2 | -10.554 | 0.631 | -16.73 | <0.001 | |
| ln(riding minutes) | 1 | -0.972 | 0.098 | -9.89 | <0.001 | Our transit network (agency timetables); lateness from Metro |
| ln(driving minutes) | 1 | +1.428 | 0.116 | 12.30 | <0.001 | r5py on OpenStreetMap, plus the road model's congestion delay |
| Waiting, morning (minutes) | 1 | -0.0364 | 0.0065 | -5.61 | <0.001 | Our network: half the headway at each boarding, 6:45 to 8:45 |
| Off-peak waiting at the weakest leg (minutes) | 1 | -0.0360 | 0.0066 | -5.49 | <0.001 | Our network: timetables at midday, PM peak, evening, night |
| Walking (minutes) | 1 | -0.0372 | 0.0043 | -8.65 | <0.001 | Our network (3.6 km/h, 1.25 times the straight line) |
| Boardings (count) | 1 | -0.0761 | 0.0566 | -1.34 | **0.18** | Our network |
| ln(job density at work tract) | 1 | +0.517 | 0.014 | 35.92 | <0.001 | LODES 2024 jobs per land area |
| ln(population density at home tract) | 2 | +0.619 | 0.064 | 9.65 | <0.001 | ACS and Census Gazetteer |
| Driving to a park-and-ride lot | 2 | -1.506 | 0.113 | -13.27 | <0.001 | PSRC lots; drive from the road model |

Because time is in logs, the cost of a minute depends on trip length: a minute of riding costs b₁ divided by the trip's riding minutes. In minutes of riding, for the median transit commuter (35 riding minutes) and for a 70-minute trip, with 95% intervals from the same resamples ([log_model_ratios.csv](log_model_ratios.csv)):

| One unit of | At 35 minutes of riding | At 70 minutes of riding |
| --- | --- | --- |
| Morning waiting, minute | 1.32 (0.86 to 1.77) | 2.62 (1.72 to 3.52) |
| Off-peak waiting at the weakest leg, minute | 1.30 (0.78 to 2.00) | 2.59 (1.55 to 3.98) |
| Walking, minute | 1.35 (1.07 to 1.77) | 2.68 (2.13 to 3.52) |
| A boarding | 2.8 (-1.0 to 8.1) | 5.5 (-2.0 to 16.2) |
| Driving to a lot, beyond its minutes | 55 (44 to 70) | 109 (88 to 139) |

## 4. How well it fits and what it was checked against

| Measure | Log-time, two stages | Earlier ACS fit (linear) |
| --- | --- | --- |
| Correlation of predicted and observed tract shares | 0.813 | 0.833 |
| Weighted error, percentage points | 5.47 | 5.16 |
| Same, refitted on two-thirds of tracts, scored on the other 256: correlation / error | 0.820 / 5.32 | 0.835 / 5.05 |
| Modelled transit commuters between tracts (share) | 80,294 (6.9%) | 79,532 (6.8%) |
| Modelled boardings by Metro route against Metro's weekday rides, rank correlation (RapidRide only) | 0.79, 95 routes (0.31) | 0.81, 99 routes (0.21) |
| Modelled park-and-ride cars against PSRC's 2025 count, total and correlation by lot | 12,992 of 18,497; 0.72 | 12,890 of 18,497; 0.69 |
| Lots the model leaves empty / lots over capacity | 88 / 12 | 72 / 15 |

The two-stage model fits tract shares a little worse than the earlier fit because the pair-level weights are not free to chase the tract shares. Ridership by route and lot use are about the same.

## 5. Which form was chosen, and what it cost

On home tracts held out (five folds; scored on how well the model spreads each held-out tract's transit riders over its work tracts, per rider, higher is better; [log_model_cv.csv](log_model_cv.csv)):

| Form | Held-out log-likelihood per rider | Boarding |
| --- | --- | --- |
| Linear time, off-peak waiting summed over legs (the earlier CTPP refit) | -3.0076 | bonus |
| Linear time, off-peak at the weakest leg | -3.0128 | bonus |
| Logs, off-peak waiting summed over legs | **-3.0055** | bonus |
| **Logs, off-peak at the weakest leg (the model)** | -3.0099 | penalty |
| Same, no boardings term | -3.0089 | |
| Logs, no off-peak term | -3.0104 | penalty |

All forms predict about equally well. The best (logs, summed over legs) beats the chosen form by 0.0044 per rider, about 600 log-likelihood units. **I chose the chosen form because the boarding comes out with the expected sign and a sensible size, not because it predicts best, after trying a dozen forms on the same data.** Two more things to know: the off-peak term improves held-out prediction over having none by only 0.0005 per rider (about 70 units), so the evidence that consistent service all day raises transit use is weaker out of sample than the in-sample z-score of -5.5 suggests; and with a baseline for each work tract too (not rerun in this form), the earlier linear version's off-peak weight fell to 0.43 with an interval including zero.

## 6. Assumed, not estimated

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

## 7. Why a boarding looked like a bonus

[boarding_diagnostics.py](boarding_diagnostics.py) and [log_time_fit.py](log_time_fit.py) test explanations on the same pairs. Not the cause: my waiting estimates (modelled and r5py's implied waits agree for every boarding count) and rail trips (adding rail minutes left the bonus at about 8 minutes). Part of the cause: time in minutes (squares of the times halve the bonus; logs of riding and driving time remove it in a narrow recipe). But in the full model with off-peak waiting the bonus came back (+0.24, about 9 minutes) until the off-peak term was measured at the weakest leg instead of summed over legs, because a sum over legs rises with the number of boardings by construction. Together, logs and the weakest-leg measure give a boarding penalty of -0.076 per boarding (not significant). This is a single set of tests on one data set: the form needs checking on new data (for example a later CTPP release, or the PSRC household travel survey).

## 8. Where each input comes from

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

## 9. What is still missing or weak

1. **No money.** No fares, parking prices, tolls or fuel. Density stands in for parking and car ownership, so the model cannot value a fare or parking change, and a service benefit is only a time saving.
2. **No household characteristics.** Income, car ownership and zero-vehicle households by tract (in the ACS) are unused; people without a car are the riders for whom service matters most.
3. **One path per pair.** Real riders choose among several; dense networks are undervalued. The weakest-leg measure is a partial fix.
4. **Different periods.** ACS 2020-2024, CTPP 2017-2021 (pandemic years inside), LODES 2024, transit service for January 2027. The pair weights rest on a commute mix from before 2022.
5. **The estimates depend on the choices above** (which form, which off-peak measure, clock-quickest paths in the fit); the standard errors reflect sampling only. The held-out comparison in section 5 shows the forms predict almost equally.
6. **The route ranking and other scenario outputs are still on the earlier linear model** (`scenario.py`, `service_priorities.py`). The new model has its own scenario script, [scenario_log.py](scenario_log.py), which turns utility changes into minutes of riding at each pair's own trip length. The ranking has not been ported because the cases to evaluate are being redefined (specific service and infrastructure changes, not a quarter more trips everywhere).
7. **Earlier versions** (kept for the record in README.md and the CSVs): the ACS-only fit with waiting 0.90, walking 1.54, boarding +2.1 minutes of riding (all linear); the CTPP linear refits with a boarding bonus of 7 to 13 minutes.
