---
title: Car or transit for trips other than commuting? A mode-choice model from the PSRC household travel survey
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
framework: Logit mode choice (random utility), car against transit for individual trips
framework_source: McFadden, D. (1974), "Conditional logit analysis of qualitative choice behavior", in P. Zarembka (ed.), Frontiers in Econometrics, Academic Press; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis: Theory and Application to Travel Demand, MIT Press
code: [build_trips.py, fit_noncommute.py]
---

## Bottom line

- **Question:** How do trips other than commuting (shopping, errands, meals, social trips, school and business trips; about three quarters of transit trips) choose between car and transit, and how does that depend on waiting and walking at the trip's time of day and on owning a car?
- **Answer so far:** Owning no vehicle is by far the strongest factor (71% of such households' trips are on transit, against 5% for others), but trip times matter too: a minute of waiting costs about 0.6 minutes of riding on a typical short transit trip (1.2 on a 35-minute one) and a minute of walking about 1.1 (2.4 on a 35-minute one). **Waiting at times other than the peaks costs more** (-0.033 per minute against -0.013 in the morning and afternoon peaks; the difference is -0.020, SE 0.006), unlike the commute model, where off-peak waiting is not distinguishable from zero. Halving waiting at every time of day would raise transit trips by about 10% (4% for households with no vehicle, 15% for others); halving walking, by about 24%.
- **How sure we are:** Medium for the direction and rough size of the waiting and walking effects, which hold with a constant for every destination tract and across purposes; low for the exact numbers: riding time and boardings change a lot when the survey weights are used, the transit trips are 5,033 trips from a household sample, and times are tract-to-tract averages.
- **Still open:** Using the response in the off-peak estimates, a check with the survey weights across all waves (2025 has none for a third of its trips), and whether the larger off-peak waiting weight is real or reflects that off-peak transit is used by people with fewer options.

## Finding

**Sample** ([build_trips.py](build_trips.py); [sample_summary.csv](sample_summary.csv)): 61,531 weekday car and transit trips from the PSRC household travel survey (2017, 2019, 2023, 2025; 2021 dropped), neither end the workplace, between different tracts in the model, over 1.5 miles; 48,851 of them (4,811 on transit) have a transit trip on the network of their own part of the day (the transit map's `--window` networks: early, peak, midday, PM peak, evening, night) and a drive time; 219 transit trips with no network option and 10 with no drive time are left out.

**Model** ([fit_noncommute.py](fit_noncommute.py); a logit of transit against car, maximum likelihood, standard errors clustered by household). Utility of transit: ln(riding minutes with 3 times the expected minutes late), ln(driving minutes with the road model's peak delay), waiting minutes at the trip's time of day, walking minutes, boardings, the destination's job density, distance from downtown and number of jobs, the origin's population density, the household's vehicles (none; per adult), income, the part of the day, the purpose and the survey wave. Main model ([noncommute_models.csv](noncommute_models.csv)):

| Term | Coefficient | Robust SE | z |
| --- | --- | --- | --- |
| ln(riding minutes) | -0.740 | 0.087 | -8.5 |
| ln(driving minutes) | +1.477 | 0.131 | 11.3 |
| Waiting, minute | -0.0253 | 0.0065 | -3.9 |
| Walking, minute | -0.0499 | 0.0049 | -10.1 |
| Boardings | -0.135 | 0.082 | -1.6 |
| Household has no vehicle | +2.182 | 0.178 | 12.2 |
| Vehicles per adult | -1.412 | 0.157 | -9.0 |
| Income group (1 to 6) | -0.134 | 0.030 | -4.4 |
| ln(job density at destination) | +0.189 | 0.039 | 4.8 |
| ln(km from destination to downtown) | -0.359 | 0.043 | -8.4 |
| ln(population density at origin) | +0.412 | 0.034 | 12.1 |

Purpose (against shopping and errands): school +1.67, other +0.80, business +0.43, social +0.36, meals +0.21, escort -1.09. Part of the day (against midday): PM peak +0.31, early +0.29, peak +0.18, evening -0.28.

In minutes of riding at the median transit trip's 16.5 minutes of riding (35 minutes in brackets): a minute of waiting 0.56 (1.20), of walking 1.11 (2.36), a boarding 3.0 (6.4; not significant at p = 0.10). The commute model's values at 35 minutes are 1.6, 1.1 and 0.2.

**How well it fits** ([noncommute_fit.csv](noncommute_fit.csv), [noncommute_validation.csv](noncommute_validation.csv)): McFadden R² 0.40 (0.31 with the household, part of day, purpose and wave only: the trip times add 1,380 log-likelihood units). Fitted on 2017 and 2019 and scored on 2023 and 2025, the area under the ROC curve is 0.91 and 0.89 and the log-likelihood per trip -0.158 and -0.155 against -0.278 and -0.255 for the average share; it predicts 8.7% and 6.0% transit against 7.5% and 6.3% observed, 9.0% in the PM peak against 7.4% observed, 4.8% for households with a vehicle against 4.1%. Most of the discrimination comes from vehicles.

**Checks** ([noncommute_models.csv](noncommute_models.csv)):
- **A constant for every destination tract** in place of the three destination terms: waiting -0.033 (SE 0.007), walking -0.054 (0.005), riding -0.75 (0.09), driving +1.45 (0.13), boardings -0.05 (0.08). The commute model's weights fell by a half or more in the equivalent change; these hardly move.
- **By purpose:** waiting is -0.020 (0.009) for shopping, errands and meals, -0.023 (0.010) for social and recreation, -0.032 (0.009) for school, escort, business and other; walking is -0.05 in all three. Riding time is larger for social trips (-1.14).
- **Weighting by the survey's trip weights** (47,194 trips with a weight): waiting -0.022, walking -0.045, driving +1.26, but riding -0.40 and boardings +0.08 (a bonus) and no vehicle +3.26: the weights change the riding and boardings terms noticeably.
- **Waiting at times other than the peak and PM peak** costs -0.033 per minute against -0.013 in the peaks (difference -0.020, SE 0.006).

**Response** ([noncommute_responses.csv](noncommute_responses.csv); the change in predicted transit trips on these 48,851 trips, which are not weighted to the region): waiting halved at every time of day +10.3% (peak +9.5, midday +9.8, PM +9.5, evening +11.2, night +22.8; no vehicle +3.9, a vehicle +15.4); riding 10% faster +4.4%; walking halved +24.4%; driving 10% slower +8.0%. For the commute model, halving morning waiting raised transit commuters by 22%.

## Local fit

See "How well it fits" above.

## Limitations

- **A household sample.** 4,811 transit trips; 68% of tract pairs with a transit trip have only one. Standard errors are clustered by household but do not carry the variation from building the networks.
- **Tract-to-tract averages.** The transit trip is between tract points, with walking to the nearest stops within 1.2 km; any error pulls the waiting and walking weights toward zero.
- **Timetables of 2027, survey of 2017 to 2025.** The wave constants absorb a general shift, not changes in particular routes.
- **Off-peak drive times are free flow;** only the peak and PM periods carry the road model's 7-8 a.m. delay. Parking and fares are not in the model.
- **No vehicle** is the household's, and these households make 2,753 car trips (as passengers or otherwise) alongside their 2,191 transit trips, so "car" does not mean they own one.
- **Ride hail, walk and bike are left out** (walk and bike by the 1.5-mile cut); 2021 is dropped.
- **Survey weights** are missing for 2,495 trips (all 2025), so the main fit is unweighted; the weighted fit differs in riding time and boardings.
- **No check yet of the larger off-peak waiting weight:** off-peak transit trips may be made by people with fewer alternatives.
- **Trips, not boardings**, and no transfers recorded separately.

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Survey trips, households, modes, purposes, tracts, vehicles | [psrc-household-travel-survey](../../datasets/psrc-household-travel-survey/README.md) (PSRC) | trips.csv, households.csv | 2026-12-13 | TODO |
| Transit trips by part of the day | [Transit map](../../maps/puget-sound-commute-transit-routes/README.md) | transit_assign.py --window --skims | 2026-12-13 | TODO |
| Drive times and congestion delay | [Travel times](../../datasets/puget-sound-tract-travel-times/README.md), [road map](../../maps/puget-sound-commute-road-volumes/README.md) | car_min; car_skims | 2026-12-13 | TODO |
