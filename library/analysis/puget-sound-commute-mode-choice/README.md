---
title: Car or transit? A mode-choice model of commuting between census tracts in the Seattle metro area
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
framework: Binary logit mode choice (random utility), calibrated to zonal mode shares
framework_source: McFadden, D. (1974), "Conditional logit analysis of qualitative choice behavior", in P. Zarembka (ed.), Frontiers in Econometrics, Academic Press; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis: Theory and Application to Travel Demand, MIT Press
code: [mode_choice.py]
---

## Bottom line

- **Question:** For a commute between two census tracts, how likely is someone to take transit rather than drive, and how would that change if transit got faster?
- **Answer so far:** A first model. The chance of taking transit falls about 3% (in odds) for each extra minute transit takes compared with driving, and rises with job density at work and population density at home. It reproduces each home tract's transit share with a correlation of 0.84 (0.85 on tracts it wasn't fitted to). If every transit trip were 10% faster, transit's share of car and transit commutes between tracts would rise from 8.0% to 9.2%.
- **How sure we are:** Low to medium. It is fitted to shares by home tract only, has no costs (fares, parking, tolls), uses density as a stand-in for parking and car ownership, and no person has checked it.
- **Still open:** Tract-to-tract mode data (CTPP, on hold) to fit trip by trip; costs; walking, cycling and working from home as choices; congested driving times.

![Transit share by home tract, observed and predicted](figure-fit.png)

## Finding

**The model.** For a commute from home tract i to work tract j, the chance of taking transit rather than driving is a binary logit, P = 1 / (1 + e^-V), with

V = constant + b_time × (transit minutes − driving minutes) + b_jobs × ln(job density at j) + b_people × ln(population density at i),

and zero where transit can't make the trip within 3 hours. Times are weekday-morning free-flow driving and median 7-9 a.m. transit times between tract points ([travel times](../../datasets/puget-sound-tract-travel-times/README.md)). Job density (jobs per km² of land, [LODES](../../datasets/puget-sound-commute-flows-lodes/README.md) and [tract areas](../../datasets/puget-sound-tract-population/README.md)) stands in for the cost and difficulty of parking at work; population density for how many households have cars. We have data on neither.

**Fitting.** Census mode data exist only by home tract, so each tract's predicted share is the average of P over the tract's observed 2024 commutes to other tracts, weighted by commuters (LODES), and the four numbers are chosen to best match the transit share of each tract's car and transit commuters ([travel modes by tract](../../datasets/puget-sound-tract-commute-modes/README.md), ACS 2020-2024): a grouped binomial likelihood, which is the standard way to calibrate a logit to zonal shares. Across the three counties 7.0% of car and transit commuters take transit, from none to 73% by tract.

**Results** ([parameters.csv](parameters.csv), [fit.csv](fit.csv)):

| Term | Time only | Time and densities |
| --- | --- | --- |
| Constant | 0.415 | -5.862 |
| Minutes of transit minus driving | -0.0527 | -0.0295 |
| ln(job density at work) | | 0.222 |
| ln(population density at home) | | 0.417 |
| Correlation with observed tract shares | 0.79 | 0.84 |
| Weighted error in tract shares | 5.9 points | 5.2 points |
| Likelihood improvement over one regional share (rho-squared) | 0.110 | 0.120 |

- **Time matters, but less once density is in.** With densities, each extra minute of transit time relative to driving multiplies the odds of choosing transit by 0.971 (about 3% lower); 10 minutes lowers them by about a quarter. Without densities the time effect is nearly twice as large, because denser places also have faster transit: part of what looks like a time effect is a place effect.
- **The highest-transit tracts are underpredicted.** The 24 tracts where 40% to 73% of car and transit commuters take transit are predicted at 8% to 40%, with a median of about 30% ([tract_fit.csv](tract_fit.csv)): the model pulls extremes toward the middle, as models fitted on averages do, and misses whatever makes those neighbourhoods different (for example fewer cars per household).
- **It holds on tracts it hasn't seen.** Fitted on a random two-thirds of tracts and scored on the other 256, the correlation is 0.85 and the weighted error 5.0 points ([fit.csv](fit.csv)).
- **Sensitivity** ([sensitivity.csv](sensitivity.csv)): with every transit trip 10% faster, the model's regional transit share of car and transit commutes between tracts rises from 7.97% to 9.22%; with every drive 10% slower, to 8.29%. The model's regional share (8.0%) is above the Census figure (7.0%) because the Census share covers every commute, including those within a tract or leaving the region, while the model covers commutes between tracts in the region.
- **Ridership check.** Routing the model's transit trips pair by pair on the transit network ([transit map](../../maps/puget-sound-commute-transit-routes/README.md), `transit_assign.py --demand raw/od_transit_riders.csv --tag _mode_choice`) gives Metro route boardings with a rank correlation of 0.77 against Metro's fall 2024 ridership, slightly above 0.76 with home-tract shares ([ridership_fit_mode_choice.csv](../../maps/puget-sound-commute-transit-routes/ridership_fit_mode_choice.csv)). 98% of the model's transit riders find a route (93% before), because the model sends few riders where transit can't go.

**To rerun,** from the repository folder: the datasets' fetch scripts and the travel-time dataset's compute.py, then `python library/analysis/puget-sound-commute-mode-choice/mode_choice.py` (about 20 seconds). For the ridership check, then `transit_assign.py --demand library/analysis/puget-sound-commute-mode-choice/raw/od_transit_riders.csv --tag _mode_choice` and `compare_ridership.py _mode_choice` in the transit map's folder.

## Local fit

- **The framework transfers:** the binary logit is the standard model of mode choice in travel-demand modelling; we apply it to this region's tracts with local times and shares.
- **But it is fitted on home-tract shares, not trips.** The time effect is identified from differences between tracts in how their commuters' transit and driving times compare, not from individual choices, so it can mix up the effect of time with anything else that differs between tracts (income, age, car ownership). Tract-to-tract mode data (CTPP, paused) or a travel survey would fit it trip by trip.
- **Values for comparison:** published models usually express time effects against cost (value of time); without costs we can't, so the size of b_time can't yet be checked against the literature (`TODO`).

## Limitations

- **No costs.** Fares, parking prices and tolls are left out; density stands in for parking. A model with costs would answer pricing questions; this one can't.
- **Two modes only.** Walking, cycling and working from home are not modelled: each tract's share of car and transit commuters among all workers is taken as given.
- **Free-flow driving times.** Peak congestion would make driving slower on the busiest corridors and transit relatively more attractive there; congested times from the road map's equilibrium run are a next step.
- **Mismatched years:** 2024 commutes, 2020-2024 Census modes (including the pandemic years) and 2027 transit timetables.
- **One point per tract** for times, so walking to transit is only as accurate as that point.
- **Standard errors not reported:** the Census shares are estimates with their own error, so the likelihood would overstate precision.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Binary and multinomial logit models of choice | McFadden, D. (1974), "Conditional logit analysis of qualitative choice behavior", in Frontiers in Econometrics, Academic Press | TODO page (not opened by our agent) | 2026-12-09 | TODO |
| Logit mode choice and its calibration in travel-demand models | Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press | TODO page (not opened by our agent) | 2026-12-09 | TODO |
| Car and transit commuters by home tract | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS 2020-2024, B08301) | B08301_002, _010, _016, _017 | 2026-12-09 | TODO |
| Commute flows between tracts, jobs by tract | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) | raw/tract_flows_full_2024.csv; tracts.csv | 2026-12-09 | TODO |
| Population and land area by tract | [puget-sound-tract-population](../../datasets/puget-sound-tract-population/README.md) | population, land_area_sq_km | 2026-12-09 | TODO |
| Driving and transit times between tracts | [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | raw/travel_times.csv | 2026-12-09 | TODO |
| Model parameters, fit, sensitivity, ridership check | This analysis: mode_choice.py; the transit map's transit_assign.py and compare_ridership.py | parameters.csv; fit.csv; sensitivity.csv; ridership_fit_mode_choice.csv | 2026-12-09 | TODO |
