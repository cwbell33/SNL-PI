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

- **Question:** For a commute between two census tracts, how likely is someone to take transit rather than drive, and which features of the transit trip matter?
- **Answer so far:** Transit use falls with longer transit trips, more transfers and lower density, and rises with longer drives. Splitting the transit trip into riding, waiting and walking, transfers and rail, or adding lateness and crowding, does **not** predict tract shares better than one total transit time does (held-out error 5.3 points in every version). In the version we use, frequency matters most: halving every wait would raise transit's share of car and transit commutes between tracts from 7.8% to 9.0%; riding 10% faster, to 8.4%.
- **How sure we are:** Low to medium. It is fitted to shares by home tract only, has no costs (fares, parking, tolls), uses density as a stand-in for parking and car ownership, and no person has checked it. Lateness and crowding came out with the wrong sign, most likely because busy routes are both late and crowded.
- **Still open:** Tract-to-tract mode data (CTPP, on hold) to fit trip by trip; costs; park-and-ride; crowding from observed loads; congested driving times.

![Transit share by home tract, observed and predicted](figure-fit.png)

## Finding

**The model.** For a commute from home tract i to work tract j, the chance of taking transit rather than driving is a binary logit, P = 1 / (1 + e^-V), with V a weighted sum of the trip's features, and zero where transit can't make the trip. Five versions differ in how they describe the transit trip:

| Version | Transit trip described by |
| --- | --- |
| Time only | transit minus driving minutes (r5py) |
| Time and densities | the same, plus ln(job density at work) and ln(population density at home) |
| Trip parts | the quickest trip on the [transit map](../../maps/puget-sound-commute-transit-routes/README.md)'s network split into minutes riding, minutes waiting and walking, and boardings; driving minutes; the two densities |
| Trip parts and rail | trip parts plus minutes on rail (light rail, Sounder, streetcar, monorail) |
| Route characteristics | trip parts and rail plus expected minutes late and minutes on crowded stretches |

- **Times:** free-flow driving and median 7-9 a.m. transit times between tract points ([travel times](../../datasets/puget-sound-tract-travel-times/README.md)); for the trip-part versions, the transit map's frequency-based network (`transit_assign.py --skims`): waiting is half the headway, capped at 30 minutes, so it stands for frequency, and riding minutes for scheduled speed.
- **Route characteristics** ([route_characteristics.csv](../../maps/puget-sound-commute-transit-routes/route_characteristics.csv)): expected minutes late are riding minutes on each King County Metro route times the weekday share of its trips Metro reports as late ([Metro reliability](../../datasets/king-county-metro-route-ridership/README.md)); other agencies count as never late, for want of data. Crowded minutes are minutes on stretches where the transit map's modelled commuters exceed **assumed** capacities.
- **Densities:** job density (jobs per km² of land, [LODES](../../datasets/puget-sound-commute-flows-lodes/README.md) and [tract areas](../../datasets/puget-sound-tract-population/README.md)) stands in for the cost and difficulty of parking at work; population density for how many households have cars. We have data on neither.

**Fitting.** Census mode data exist only by home tract, so each tract's predicted share is the average of P over the tract's observed 2024 commutes to other tracts, weighted by commuters (LODES), and the parameters are chosen to best match the transit share of each tract's car and transit commuters ([travel modes by tract](../../datasets/puget-sound-tract-commute-modes/README.md), ACS 2020-2024): a grouped binomial likelihood, the standard way to calibrate a logit to zonal shares. All versions are fitted on the same 713 tracts; 147 tracts are left out because one of the networks finds no transit trip to any of their work tracts (they are mostly far from a stop, where riders would drive to park-and-ride; they hold 3,874 transit and 257,670 car commuters).

**Results** ([parameters.csv](parameters.csv), [fit.csv](fit.csv), [ratios.csv](ratios.csv)):

| | Time only | Time and densities | Trip parts | Trip parts and rail | Route characteristics |
| --- | --- | --- | --- | --- | --- |
| Parameters | 2 | 4 | 7 | 8 | 10 |
| Correlation with observed tract shares | 0.78 | 0.83 | 0.83 | 0.83 | 0.83 |
| Weighted error in tract shares | 6.2 points | 5.5 | 5.5 | 5.5 | 5.5 |
| Same, on a third of tracts left out of fitting | 6.7 | 5.3 | 5.3 | 5.3 | 5.3 |
| Likelihood improvement over one regional share (rho-squared) | 0.106 | 0.116 | 0.116 | 0.116 | 0.117 |

- **The route characteristics add almost nothing to the fit.** Once densities are in, describing the transit trip in more detail doesn't predict tract shares any better on tracts the model hasn't seen. With only 713 tract shares to learn from, the model can't tell these features apart well.
- **What the trip-part versions say, in minutes of riding** ([ratios.csv](ratios.csv), trip parts and rail):
  - a boarding costs about **7 minutes** of riding, within the range transfer penalties usually take;
  - a minute on rail counts as about **0.8 minutes** on a bus: riders prefer rail, as studies of a "rail factor" often find;
  - a minute of driving adds about as much to transit's appeal as a minute of riding takes away (1.0);
  - a minute waiting or walking counts as only **0.7 minutes** of riding. Studies usually find waiting and walking weigh **more** than riding, often about twice as much (`TODO` source and compare). Our waits are modelled from headways, not observed, and tracts with frequent service differ in many other ways, so we don't trust this number.
- **Lateness and crowding come out backwards** (route characteristics version): more expected lateness and more crowded minutes go with **more** transit use. That is reverse causation, not a finding that riders like late, full buses: the busiest routes run in the densest, most congested corridors, so they are both late and crowded, and the crowding is computed from the model's own riders. These two terms are left out of predictions until we have lateness for other agencies and crowding from observed loads.
- **The highest-transit tracts are underpredicted.** The 24 tracts where 41% to 73% of car and transit commuters take transit are predicted at 8% to 42%, with a median of 31% ([tract_fit.csv](tract_fit.csv)): the model pulls extremes toward the middle, and misses whatever makes those neighbourhoods different (for example fewer cars per household).
- **Sensitivity** ([sensitivity.csv](sensitivity.csv), trip parts and rail): the model's regional transit share of car and transit commutes between tracts is 7.76%. Halving every wait (doubling frequency, walking unchanged) raises it to 9.02%; riding 10% faster, to 8.38%; every drive 10% slower, to 8.15%. Since the model undervalues waiting compared with the literature, the frequency effect is more likely understated than overstated. The model's regional share is above the Census figure (7.0%) because the Census share covers every commute, including those within a tract or leaving the region.
- **Ridership check.** Routing the model's transit trips pair by pair on the transit network (`transit_assign.py --demand ... --tag _mode_choice`) gives Metro route boardings with a rank correlation of 0.78 against Metro's fall 2024 ridership, up from 0.77 with the earlier time-and-densities model and 0.76 with home-tract shares ([ridership_fit_mode_choice.csv](../../maps/puget-sound-commute-transit-routes/ridership_fit_mode_choice.csv)). Every one of the model's transit riders now finds a route, because riders are only predicted where the network has a trip.

**To rerun,** from the repository folder: the datasets' fetch scripts and the travel-time dataset's compute.py; in the transit map's folder `route_characteristics.py`, then `transit_assign.py --skims`; then `python library/analysis/puget-sound-commute-mode-choice/mode_choice.py` (about 2 minutes). For the ridership check, then `transit_assign.py --demand library/analysis/puget-sound-commute-mode-choice/raw/od_transit_riders.csv --tag _mode_choice` and `compare_ridership.py _mode_choice` in the transit map's folder.

## Local fit

- **The framework transfers:** the binary logit is the standard model of mode choice in travel-demand modelling; we apply it to this region's tracts with local times and shares.
- **But it is fitted on home-tract shares, not trips.** The time effect is identified from differences between tracts in how their commuters' transit and driving times compare, not from individual choices, so it can mix up the effect of time with anything else that differs between tracts (income, age, car ownership). Tract-to-tract mode data (CTPP, paused) or a travel survey would fit it trip by trip.
- **Values for comparison:** published models usually express time effects against cost (value of time); without costs we can't. The ratios between parts of the transit trip (waiting against riding, transfer penalties, rail against bus) can be checked against published reviews (`TODO`: find and open one; until then the comparisons above are not sourced).

## Limitations

- **No costs.** Fares, parking prices and tolls are left out; density stands in for parking. A model with costs would answer pricing questions; this one can't.
- **Two modes only.** Walking, cycling and working from home are not modelled: each tract's share of car and transit commuters among all workers is taken as given.
- **Free-flow driving times.** Peak congestion would make driving slower on the busiest corridors and transit relatively more attractive there; congested times from the road map's equilibrium run are a next step.
- **Mismatched years:** 2024 commutes, 2020-2024 Census modes (including the pandemic years) and 2027 transit timetables.
- **One point per tract** for times, so walking to transit is only as accurate as that point.
- **No park-and-ride.** Transit trips start and end on foot (up to 1.2 km), so tracts far from a stop are left out of fitting.
- **Lateness for Metro only,** and crowding from assumed capacities and modelled riders.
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
| Transit trip parts, lateness and crowding between tracts | The transit map: transit_assign.py --skims; route_characteristics.py; [Metro reliability](../../datasets/king-county-metro-route-ridership/README.md) | raw/transit_skims.csv; raw/crowded_stretches.csv; metro_route_reliability.csv | 2026-12-09 | TODO |
| Model parameters, fit, sensitivity, ridership check | This analysis: mode_choice.py; the transit map's transit_assign.py and compare_ridership.py | parameters.csv; fit.csv; ratios.csv; sensitivity.csv; ridership_fit_mode_choice.csv | 2026-12-09 | TODO |
