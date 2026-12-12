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
framework: Logit mode choice (random utility), binary and nested, calibrated to zonal mode shares
framework_source: McFadden, D. (1974), "Conditional logit analysis of qualitative choice behavior", in P. Zarembka (ed.), Frontiers in Econometrics, Academic Press; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis: Theory and Application to Travel Demand, MIT Press
code: [mode_choice.py, bootstrap.py, ctpp_fit.py]
---

## Bottom line

> **Provisional (2026-12-11).** The write-up below describes the nested park-and-ride version with waiting and walking combined. [parameters.csv](parameters.csv) and [fit.csv](fit.csv) now also hold a version with waiting and walking apart, which is the one `mode_choice.py` uses for predictions: waiting 0.90 (95% interval 0.59 to 1.63) and walking 1.54 (1.15 to 2.18) times riding, a boarding worth +2.1 minutes (-3.5 to 9.1) ([ratio_intervals.csv](ratio_intervals.csv)). The waiting, walking and transfer weights swing between versions (a boarding: +6.8, +5.0, -1.4, +2.1 minutes) and are identified only from tract shares, so they are not trustworthy; the plan is to refit them on tract-to-tract mode data. A rewrite of this page is pending.

> **Refit on tract-to-tract data (2026-12-12), provisional.** `ctpp_fit.py` fits the same utility to workers by mode for each pair of home and work tract (CTPP 2017-2021, [dataset](../../datasets/ctpp-tract-to-tract-commute-modes/README.md)), so the weights come from differences between work tracts for the same home tract: 36,684 pairs, 806 home tracts, 135,567 transit riders. Results are in [ctpp_parameters.csv](ctpp_parameters.csv) and [ctpp_fit.csv](ctpp_fit.csv), in minutes of riding, 95% intervals from resampling home tracts (100 draws):
>
> | Weight | Home-tract baselines | Work-tract baselines too |
> | --- | --- | --- |
> | Waiting | 1.50 (1.24 to 1.76) | 1.77 (0.99 to 3.12) |
> | Walking | 0.66 (0.46 to 0.85) | 0.74 (0.07 to 1.35) |
> | Boarding | -7.5, a bonus (-9.7 to -5.6) | -9.5 (-17.5 to -4.9) |
> | Transfer dummy (2 or more boardings) | -6.0, a bonus (-9.0 to -2.6) | +6.4 (-8.9 to 30.0) |
>
> What this does and does not show: waiting weighs more than riding, as expected. Walking comes out below riding and transfers come out as a bonus, which does not match the usual findings, and with work-tract baselines as well the intervals are wide and the signs unstable (the weights add only about 575 log-likelihood units there). A conditional estimate that never fits the home-tract constants gives the same signs (waiting 1.68, walking 0.68, boarding -9.7), so this is not an artefact of fitting them. The likely cause is the network, not the people: it charges half the headway of waiting at every boarding, including timed transfers, and picks the quickest path on the clock with no transfer penalty, so the boardings term corrects for that and for how trips to downtown are served. Not tested yet: waiting split into first-boarding and transfer waiting, and paths chosen with a transfer penalty. Until then the transfer weight is not usable, and the ACS-based weights above remain the ones in use, with the same caveat. Network times are for 2025-2026 service and the CTPP flows are for 2017-2021.

- **Question:** For a commute between two census tracts, how likely is someone to take transit rather than drive, and which features of the transit trip matter?
- **Answer so far:** Transit use falls with longer transit trips and lower density, and rises with longer drives; a minute riding and a minute driving weigh the same. Splitting the transit trip into riding, waiting and walking, transfers and rail, or adding lateness and crowding, does **not** predict tract shares better than one total transit time does (held-out error 5.3 to 5.4 points in every version with densities). Adding **park-and-ride** does: letting commuters drive to one of PSRC's 160 lots, and reach transit whichever way is better for them, improves the fit even on tracts where transit can be reached on foot. In the version we use, about 14% of transit commuters between tracts drive to transit (13,800, against 18,500 cars PSRC counted at the lots in 2025), and frequency matters most: halving every wait would raise transit's share of car and transit commutes between tracts from 8.0% to 10.4%; riding 10% faster, to 8.7%; every drive 10% slower, or halving every Metro route's share of late trips, to 8.5%.
- **How sure we are:** Low to medium. It is fitted to shares by home tract only, has no costs (fares, parking, tolls), uses density as a stand-in for parking and car ownership, and no person has checked it. Lateness and crowding came out with the wrong sign, most likely because busy routes are both late and crowded; in the version used, the transfer penalty can't be told apart from zero.
- **Still open:** Waiting at transfers and transfer penalties in the network (the CTPP fit above cannot yet tell them apart); costs; lot capacity and lot choice for park-and-ride; crowding from observed loads.

![Transit share by home tract, observed and predicted](figure-fit.png)

## Finding

**The model.** For a commute from home tract i to work tract j, the chance of taking transit rather than driving is a binary logit, P = 1 / (1 + e^-V), with V a weighted sum of the trip's features, and zero where transit can't make the trip. Eight versions differ in how they describe the transit trip, and four more add park-and-ride:

| Version | Transit trip described by |
| --- | --- |
| Time only | transit minus driving minutes (r5py) |
| Time and densities | the same, plus ln(job density at work) and ln(population density at home) |
| Trip parts | the quickest trip on the [transit map](../../maps/puget-sound-commute-transit-routes/README.md)'s network split into minutes riding, minutes waiting and walking, and boardings; driving minutes; the two densities |
| Trip parts and rail | trip parts plus minutes on rail (light rail, Sounder, streetcar, monorail) |
| Time difference and trip parts | trip parts, but riding and driving minutes enter as one difference (riding minus driving), so a minute of each weighs the same; no rail term |
| Time difference with congestion | the same, with the [road map](../../maps/puget-sound-commute-road-volumes/README.md)'s 7-8 a.m. congestion delay added to each drive |
| Time difference with congestion and lateness | the same, with each trip's mean lateness (expected minutes late on arrival on Metro buses) added to riding at 3 minutes a minute, a weight taken from published research, not fitted |
| Route characteristics | trip parts and rail plus expected minutes late and minutes on crowded stretches |
| Park-and-ride | congestion and lateness, with a second way to reach transit: driving to a lot (see below) |
| Park-and-ride, all tracts | the same, fitted on every tract transit can serve on foot or by car |
| Park-and-ride, nested (used) | the same, with the two ways of reaching transit in a nest: each commuter reaches transit the better way |
| Park-and-ride, drive minutes weighted separately | park-and-ride, all tracts, with its own weight on minutes driving to the lot |

- **Times:** free-flow driving (plus, in the congestion version, the road map's 7-8 a.m. delay between the two tracts) and median 7-9 a.m. transit times between tract points ([travel times](../../datasets/puget-sound-tract-travel-times/README.md)); for the trip-part versions, the transit map's frequency-based network (`transit_assign.py --skims`): waiting is half the headway, capped at 30 minutes, so it stands for frequency, and riding minutes for scheduled speed.
- **Route characteristics** ([route_characteristics.csv](../../maps/puget-sound-commute-transit-routes/route_characteristics.csv)): expected minutes late are riding minutes on each King County Metro route times the weekday share of its trips Metro reports as late ([Metro reliability](../../datasets/king-county-metro-route-ridership/README.md)); other agencies count as never late, for want of data. Crowded minutes are minutes on stretches where the transit map's modelled commuters, plus Metro's riders who aren't commuting between tracts in the morning window (from Metro's route ridership and [NHTS 2022](../../datasets/nhts-2022-transit-time-of-day/README.md) timing), exceed **assumed** capacities.
- **Densities:** job density (jobs per km² of land, [LODES](../../datasets/puget-sound-commute-flows-lodes/README.md) and [tract areas](../../datasets/puget-sound-tract-population/README.md)) stands in for the cost and difficulty of parking at work; population density for how many households have cars. We have data on neither.

**Fitting.** Census mode data exist only by home tract, so each tract's predicted share is the average of P over the tract's observed 2024 commutes to other tracts, weighted by commuters (LODES), and the parameters are chosen to best match the transit share of each tract's car and transit commuters ([travel modes by tract](../../datasets/puget-sound-tract-commute-modes/README.md), ACS 2020-2024): a grouped binomial likelihood, the standard way to calibrate a logit to zonal shares. The eight versions without park-and-ride, and park-and-ride itself, are fitted on the same 713 tracts; 147 tracts are left out because one of the networks finds no transit trip on foot to any of their work tracts (they are mostly far from a stop; they hold 3,874 transit and 257,670 car commuters). The other park-and-ride versions are fitted on 859 tracts: all but one has a transit trip on foot or by car.

**Results** ([parameters.csv](parameters.csv), [fit.csv](fit.csv), [ratios.csv](ratios.csv)):

|  | Time only | Time and densities | Trip parts | Trip parts and rail | Time difference and trip parts | Time difference with congestion | Time difference with congestion and lateness | Route characteristics |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Parameters | 2 | 4 | 7 | 8 | 6 | 6 | 6 | 10 |
| Correlation with observed tract shares | 0.78 | 0.83 | 0.83 | 0.83 | 0.83 | 0.83 | 0.82 | 0.83 |
| Weighted error in tract shares | 6.2 points | 5.5 | 5.5 | 5.5 | 5.5 | 5.6 | 5.6 | 5.5 |
| Same, on a third of tracts left out of fitting | 6.7 | 5.3 | 5.3 | 5.3 | 5.3 | 5.4 | 5.4 | 5.4 |
| Likelihood improvement over one regional share (rho-squared) | 0.106 | 0.116 | 0.116 | 0.116 | 0.116 | 0.115 | 0.115 | 0.117 |

**The regression** ([standard_errors.csv](standard_errors.csv)): coefficients on the log-odds of choosing transit, with standard errors in brackets and 95% intervals from 500 refits on tracts drawn with replacement (`bootstrap.py`). Resampling tracts, not commuters, because the information comes from 713 (or 859) tract shares; textbook standard errors that count every commuter would be far too small.

| Term (unit) | Time only | Time and densities | Trip parts | Trip parts and rail | Time difference and trip parts | Time difference with congestion | Time difference with congestion and lateness | Route characteristics |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Constant | 0.851 (0.196) | -5.882 (0.924) | -7.010 (0.926) | -7.022 (0.946) | -7.000 (0.925) | -7.242 (0.979) | -8.142 (1.048) | -5.975 (1.103) |
| Transit minus driving (min) | -0.0642 (0.0046) | -0.0368 (0.0040) |  |  |  |  |  |  |
| Riding minus driving (min; in the congestion columns, driving with 7-8 a.m. delay; in the lateness column, plus 3 x mean lateness) |  |  |  |  | -0.0409 (0.0057) | -0.0414 (0.0058) | -0.0339 (0.0056) |  |
| Riding (min) |  |  | -0.0407 (0.0067) | -0.0395 (0.0076) |  |  |  | -0.0563 (0.0108) |
| Waiting and walking (min) |  |  | -0.0253 (0.0047) | -0.0259 (0.0048) | -0.0252 (0.0044) | -0.0268 (0.0044) | -0.0281 (0.0045) | -0.0277 (0.0049) |
| Boardings |  |  | -0.241 (0.104) | -0.270 (0.108) | -0.237 (0.097) | -0.290 (0.099) | -0.230 (0.103) | -0.169 (0.105) † |
| Driving (min) |  |  | 0.0412 (0.0101) | 0.0402 (0.0138) † |  |  |  | 0.0421 (0.0135) † |
| On rail (min, on top of riding) |  |  |  | 0.0091 (0.0062) † |  |  |  | 0.0218 (0.0077) |
| Expected late (min) |  |  |  |  |  |  |  | 0.0173 (0.0229) † |
| On crowded stretches (min) |  |  |  |  |  |  |  | 0.0366 (0.0097) |
| ln(job density at work) |  | 0.254 (0.067) | 0.288 (0.065) | 0.291 (0.065) | 0.288 (0.065) | 0.312 (0.068) | 0.400 (0.071) | 0.217 (0.082) |
| ln(population density at home) |  | 0.422 (0.059) | 0.545 (0.063) | 0.542 (0.063) | 0.544 (0.062) | 0.552 (0.064) | 0.562 (0.067) | 0.495 (0.062) |

† the 95% interval includes zero. The intervals are percentiles of the refits and can be lopsided: for driving minutes in trip parts and rail, -0.006 to 0.050.

- **The route characteristics add almost nothing to the fit.** Once densities are in, describing the transit trip in more detail doesn't predict tract shares any better on tracts the model hasn't seen. With only 713 tract shares to learn from, the model can't tell these features apart well.
- **A minute riding and a minute driving weigh the same.** Fitted separately (trip parts and rail), a minute of driving is worth 1.02 minutes of riding (95% interval -0.3 to 1.3). Giving both one weight, as riding minus driving, loses almost nothing (log-likelihood -309,998.2 against -309,998.0, one parameter fewer, both with rail) and narrows the time coefficient's standard error from 0.0076 to 0.0060, so the version used does the same. It follows the usual practice of one weight for time in a vehicle and separate weights for waiting, walking and transfers (Ben-Akiva and Lerman 1985). Driving has no waiting or walking terms because we have no data on parking or walking to the car; the densities partly stand in.
- **What the trip-part versions say, in minutes of riding** ([ratios.csv](ratios.csv), with 95% intervals in [ratio_intervals.csv](ratio_intervals.csv); time difference with congestion and lateness, before park-and-ride; for the version used, see park-and-ride below):
  - a boarding costs about **7 minutes** of riding (95% interval 1.5 to 17): clearly a penalty, but its size is poorly pinned down;
  - a minute waiting or walking counts as only **0.83 minutes** of riding (0.60 to 1.35), so the model rules out the roughly two-to-one weight studies often find. Studies usually find waiting and walking weigh **more** than riding, often about twice as much (`TODO` source and compare). Our waits are modelled from headways, not observed, and tracts with frequent service differ in many other ways, so we don't trust this number.
- **Lateness and crowding come out backwards** (route characteristics version): more expected lateness and more crowded minutes go with **more** transit use. For lateness the interval includes zero (no detectable effect); for crowding it doesn't. That is reverse causation, not a finding that riders like late, full buses: the busiest routes run in the densest, most congested corridors, so they are both late and crowded, and crowding grows with ridership. Adding Metro's observed riders who aren't commuting between tracts to the crowding doesn't change this (0.037 with them, 0.037 without): crowded routes are the popular ones, whoever's riders are counted. Separating the two would take something that changes crowding without changing demand, such as a service change. These two terms stay out of predictions.
- **Congestion fits very slightly worse, but stays in.** Time difference with congestion adds to each drive the 7-8 a.m. delay the [road map's congestion model](../../maps/puget-sound-commute-road-volumes/README.md) finds between the two tracts (3.6 minutes on the average commute transit can make). Its log-likelihood is -310,149.4 against -310,065.6 on free-flow times, with the same number of parameters, and its held-out error 5.40 points against 5.34; every coefficient stays within one standard error of its free-flow value, and the regional transit share is 7.75% against 7.77%. We can't tell from these data why congestion doesn't help. One possibility is that the delay is largest on trips into the dense job centres, which job density already accounts for; another is that the road model's delays, built on assumed capacities, are too rough. We keep it, at a negligible cost in fit, so that the model responds to congestion in scenarios ([feedback.py](../../maps/puget-sound-commute-road-volumes/README.md)) and keeps congestion in place for terms added later.
- **A reliability term, with its weight taken from research (kept in the version used).** Fitted freely, lateness comes out backwards here (see above), so its weight is transferred instead: each trip's mean lateness, the expected minutes late on arrival, counts as 3 minutes of riding, the value British rail forecasting uses (PDFH), which Wardman and Batley (2014) review: their European average is 3.24 (2.7 without British studies), and they judge the survey-based values that drive it likely too high. Mean lateness comes from Metro's 2024 share of each route's weekday trips late (more than 5 minutes behind schedule; for RapidRide, off its headway) times an **assumed** 8 minutes late for a late trip (`LATE_WHEN_LATE_MIN` in the transit map's transit_assign.py; `TODO` source it), added up over the trip's Metro buses; other agencies count as never late. On commutes transit can make, it averages 1.35 minutes, worth about 4 minutes of riding. Adding it costs fit: log-likelihood -310,426 against -310,149 without it, held-out error 5.44 points against 5.40, because in these data the busier, later routes have more riders. The time weight falls to -0.0339 a minute and job density rises to 0.400, taking up some of what busy corridors explain. We use it anyway, because reliability matters to riders in every study that measures it, and a scenario that makes buses more reliable should count for something.
- **The highest-transit tracts are underpredicted.** The 24 tracts where 41% to 73% of car and transit commuters take transit are predicted at 8% to 42%, with a median of 31% ([tract_fit.csv](tract_fit.csv)): the model pulls extremes toward the middle, and misses whatever makes those neighbourhoods different (for example fewer cars per household).
- **Rail is left out of the version used.** With rail and driving tied as above, a minute on rail counts as about 0.8 minutes on a bus, but the 95% interval (0.3 to 1.05) reaches 1, so the extra pull of rail beyond its speed and frequency can't be told apart from none. Dropping it costs 67 log-likelihood points and leaves the held-out error at 5.3 points. Rail trips still get their advantage through shorter riding and waiting minutes. The estimate may be pulled toward zero because the transit trips come from 2027 timetables while the commute shares are from 2020-2024, mostly before the 2 Line and the light rail extensions beyond Northgate and Angle Lake opened (`TODO` source the opening dates); timetables from fall 2024 (on hold) would test it fairly. The rail estimates stay in the trip parts and rail and route characteristics columns.
- **Sensitivity** ([sensitivity.csv](sensitivity.csv), the version used): the model's regional transit share of car and transit commutes between tracts is 8.00%, 1.13 points of it driving to transit. Halving every wait (doubling frequency, walking unchanged) raises it to 10.39%; riding 10% faster, to 8.65%; every congested drive 10% slower (to work and to the lot), to 8.45%; halving every Metro route's share of late trips, to 8.46%; without park-and-ride, it would be 7.46%. Since the model's response to waiting rests on waits modelled from headways, these are rough. The model's regional share is above the Census figure (7.0%) because the Census share covers every commute, including those within a tract or leaving the region.
- **Ridership check.** Routing the model's transit trips pair by pair on the transit network (`transit_assign.py --demand ... --tag _mode_choice`) gives Metro route boardings with a rank correlation of 0.82 against Metro's fall 2024 ridership with the version used (0.817; before park-and-ride, 0.779 with congestion and lateness, 0.777 with congestion only, 0.781 with neither), up from 0.77 with the earlier time-and-densities model and 0.76 with home-tract shares ([ridership_fit_mode_choice.csv](../../maps/puget-sound-commute-transit-routes/ridership_fit_mode_choice.csv)). Every one of the model's transit riders now finds a route, because riders are only predicted where the network has a trip.


**Park-and-ride.** The [transit map](../../maps/puget-sound-commute-transit-routes/README.md) adds the 2025 lots in [PSRC's park-and-ride database](../../datasets/psrc-park-and-ride-lots/README.md), with the drive to each from the [road map](../../maps/puget-sound-commute-road-volumes/README.md)'s 7-8 a.m. times, and finds for each pair of tracts the quickest trip that drives to a lot (at most half the drive to work, our **assumption**) and rides transit from there. Each commuter then chooses among driving to work, transit reached on foot and transit reached by car (Ben-Akiva and Lerman 1985). Both transit options share every weight, the drive to the lot counts as riding minutes, and a fitted park-and-ride constant carries everything else about it (parking, needing a car to hand). P is the chance of either transit option.

|  | Time difference with congestion and lateness | Park-and-ride | Park-and-ride, all tracts | Park-and-ride, nested (used) | Park-and-ride, drive minutes weighted separately |
| --- | --- | --- | --- | --- | --- |
| Tracts fitted | 713 | 713 | 859 | 859 | 859 |
| Log-likelihood on the 713 common tracts | -310,425.6 | -310,425.6 | -311,127.8 | **-309,958.1** | -310,520.9 |
| Weighted error in tract shares, held-out third (points) | 5.44 | 5.49 | 5.27 | **5.05** | 5.18 |
| Correlation with observed tract shares | 0.823 | 0.823 | 0.822 | 0.833 | 0.827 |
| Riding minus driving (min) | -0.0339 (0.0056) | -0.0339 | -0.0461 (0.0082) | -0.0398 (0.0065) | -0.0465 (0.0078) |
| Waiting and walking (min) | -0.0281 (0.0045) | -0.0281 | -0.0533 (0.0078) | -0.0509 (0.0064) | -0.0623 (0.0083) |
| Boardings | -0.230 (0.103) | -0.230 | -0.230 (0.151) † | 0.057 (0.093) † | -0.076 (0.136) † |
| Park-and-ride constant |  | -29.96 (at its bound) | -1.631 (0.139) | -1.415 (0.113) | -2.611 (0.257) |
| Minutes driving to the lot, extra weight |  |  |  |  | 0.0619 (0.0122) |
| Share of transit commuters driving to transit |  | 0% | 26% | 14% |  |

Standard errors and † as above (500 refits); the park-and-ride version on the 713 tracts is not resampled, because its constant runs to its bound. Held-out errors on 859 tracts include many suburban tracts with low transit shares, which are easier to predict, so compare versions on the log-likelihood over the 713 common tracts ([fit.csv](fit.csv), `log_likelihood_on_common_tracts`).

- **On the 713 tracts with transit on foot, plain park-and-ride is switched off.** The fit drives its constant to its bound and nothing else changes: those tracts' transit shares are already explained by trips on foot.
- **Fitted on all 859 tracts, park-and-ride is taken up, at a cost.** 26% of transit commuters drive to transit, at a penalty worth 35 minutes of riding (95% interval 28 to 60), but the fit on the 713 tracts gets worse (-311,128 against -310,426): a plain multinomial logit treats driving to transit as a third, independent option, so it adds transit riders where walking already works.
- **Nesting the two ways of reaching transit fixes that.** With the nested logit, transit's utility is lam * ln(exp(V_foot / lam) + exp(V_car / lam)); lam 1 is the plain logit and lam near 0 means each commuter simply reaches transit the better way. Refitting at each lam ([nest_profile.csv](nest_profile.csv)), the likelihood rises steadily as lam falls and is best at its limit, 0 (log-likelihood on all tracts -331,714 at 1, -330,380 at 0.4, -330,025 at 0.1, -329,993 at 0). So the version used takes the better of the two. It fits the 713 tracts better than any version without park-and-ride (-309,958 against -310,426) and has the lowest held-out error of all (5.05 points). 14% of transit commuters drive to transit; the penalty is worth 36 minutes of riding (27 to 50). A nest parameter at its limit is a boundary estimate: these tract shares can't tell how far below about 0.1 it is.
- **Waiting and walking now weigh more than riding:** 1.28 minutes of riding a minute (0.99 to 2.00), closer to the roughly two-to-one weight studies often find (`TODO` source), against 0.83 without park-and-ride. **But the transfer penalty vanishes:** a boarding is worth -1.4 minutes of riding (-5.2 to 4.2), a coefficient that can't be told apart from zero (71% of refits positive). Park-and-ride trips have more boardings (a median of 2) and serve tracts with few transit trips on foot, so boardings and access are hard to separate in tract shares.
- **The drive to the lot, weighted on its own, comes out backwards** (+0.062 a minute, 95% interval 0.040 to 0.087): longer drives to the lot go with more transit use, likely because tracts far from transit, where commuters drive furthest to a lot, are also where park-and-ride is the only way to transit. So the drive counts as riding minutes, as the time difference does for driving to work.
- **Check against PSRC's lot counts.** Routed on the network, the version used sends 13,779 commuters to lots against 18,497 cars PSRC counted there in 2025, with a correlation of 0.71 by lot; but it bunches riders at one lot per area, overfilling Lynnwood, Federal Way and Shoreline North and leaving neighbouring lots nearly empty ([details](../../maps/puget-sound-commute-transit-routes/README.md)).

**Scenarios for transit changes.** `scenario.py <tag>` applies the fitted model, unchanged, to a scenario's transit trips (the transit map's `transit_assign.py --skims --tag <tag>`, for example with `--speed-up`) and writes the change in transit commuters, peak-hour car trips, the commuters' time saved (the change in the log-sum, in hours of riding, counting only pairs that already had a transit trip) and the home tracts that change most to `scenario<tag>.csv`. The [service priorities](../puget-sound-transit-service-priorities/README.md) analysis runs it once per Metro route. First use: [Route 48 bus lanes like Route 8's](../../maps/puget-sound-commute-transit-routes/README.md) ([scenario_route48.csv](scenario_route48.csv)): 44 more transit commuters between tracts.

**To rerun,** from the repository folder: the datasets' fetch scripts and the travel-time dataset's compute.py; in the transit map's folder `route_characteristics.py`, then `transit_assign.py --skims`; for park-and-ride, first the PSRC lot dataset's fetch.py and the road map's `equilibrium.py --skims-only --lots-only`; then `python library/analysis/puget-sound-commute-mode-choice/mode_choice.py` (about 10 minutes), then `bootstrap.py` in the same folder (about an hour for 500 draws). For the ridership check, then `transit_assign.py --demand library/analysis/puget-sound-commute-mode-choice/raw/od_transit_riders.csv --tag _mode_choice` and `compare_ridership.py _mode_choice` and `compare_lots.py _mode_choice` in the transit map's folder.

## Local fit

- **The framework transfers:** the binary logit is the standard model of mode choice in travel-demand modelling; we apply it to this region's tracts with local times and shares.
- **But it is fitted on home-tract shares, not trips.** The time effect is identified from differences between tracts in how their commuters' transit and driving times compare, not from individual choices, so it can mix up the effect of time with anything else that differs between tracts (income, age, car ownership). Tract-to-tract mode data (CTPP, paused) or a travel survey would fit it trip by trip.
- **Values for comparison:** published models usually express time effects against cost (value of time); without costs we can't. The ratios between parts of the transit trip (waiting against riding, transfer penalties, rail against bus) can be checked against published reviews (`TODO`: find and open one; until then the comparisons above are not sourced).

## Limitations

- **No costs.** Fares, parking prices and tolls are left out; density stands in for parking. A model with costs would answer pricing questions; this one can't.
- **Two modes only.** Walking, cycling and working from home are not modelled: each tract's share of car and transit commuters among all workers is taken as given.
- **Congestion from our own road model,** at 7-8 a.m., with assumed capacities. It fits slightly worse than free-flow times (see above); an independent source of measured peak driving times would be a better test.
- **Mismatched years:** 2024 commutes, 2020-2024 Census modes (including the pandemic years) and 2027 transit timetables.
- **One point per tract** for times, so walking to transit is only as accurate as that point.
- **Park-and-ride is simple.** Each commuter uses the single quickest lot within half the drive to work, lots never fill, and a lot links to stops within 0.4 km (both limits our assumptions); there's no car ownership, so every commuter can drive to a lot. The nest parameter sits at its boundary, and the transfer penalty can't be told apart from zero in the version used.
- **Lateness for Metro only,** from an assumed 8 minutes per late trip and a weight transferred from British rail research, not fitted here; crowding from assumed capacities and modelled riders.
- **Standard errors come from resampling tracts.** They capture how much the results depend on which tracts are in the sample, not the error in each tract's Census share, the times or the assumed capacities, so the true uncertainty is larger.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Mean lateness valued at about 3 minutes of scheduled time (PDFH); European average 3.24, 2.7 without British studies; survey-based late-time values likely too high | Wardman, M. and Batley, R. (2014), "Travel time reliability: a review of late time valuations, elasticities and demand impacts in the passenger rail market in Great Britain", Transportation 41(5), 1041-1069, https://doi.org/10.1007/s11116-014-9526-5 ; accepted version https://eprints.whiterose.ac.uk/id/eprint/101811/ | Accepted version: sections 2.1-2.4 (mean lateness approach, PDFH multipliers), page 23 (Table 3 discussion), Conclusions | 2026-12-10 | TODO |
| Metro counts a bus on time if it is no more than 5 minutes late or 1 minute early | King County Metro Service Guidelines (`TODO` edition and page; seen only in a search summary), https://issuu.com/metro-transit/docs/metro-service-guidelines-111721/10 | TODO | 2026-12-10 | TODO |
| Binary and multinomial logit models of choice | McFadden, D. (1974), "Conditional logit analysis of qualitative choice behavior", in Frontiers in Econometrics, Academic Press | TODO page (not opened by our agent) | 2026-12-09 | TODO |
| Logit mode choice and its calibration in travel-demand models | Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press | TODO page (not opened by our agent) | 2026-12-09 | TODO |
| Car and transit commuters by home tract | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS 2020-2024, B08301) | B08301_002, _010, _016, _017 | 2026-12-09 | TODO |
| Commute flows between tracts, jobs by tract | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) | raw/tract_flows_full_2024.csv; tracts.csv | 2026-12-09 | TODO |
| Population and land area by tract | [puget-sound-tract-population](../../datasets/puget-sound-tract-population/README.md) | population, land_area_sq_km | 2026-12-09 | TODO |
| Driving and transit times between tracts | [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | raw/travel_times.csv | 2026-12-09 | TODO |
| 7-8 a.m. driving delay between tracts | [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md) (equilibrium.py --skims-only) | raw/car_skims.npz, congested_min minus free_flow_min | 2026-12-10 | TODO |
| Transit trip parts, lateness and crowding between tracts | The transit map: transit_assign.py --skims; route_characteristics.py; [Metro reliability](../../datasets/king-county-metro-route-ridership/README.md) | raw/transit_skims.csv; raw/crowded_stretches.csv; metro_route_reliability.csv | 2026-12-09 | TODO |
| Park-and-ride lots and their 2025 spaces and cars parked | [psrc-park-and-ride-lots](../../datasets/psrc-park-and-ride-lots/README.md) (PSRC Park and Ride database) | capacity; occupancy; lat; lon | 2026-12-10 | TODO |
| Driving times to park-and-ride lots; transit trips that drive to a lot | The road map's equilibrium.py (raw/lot_skims.npz) and the transit map's transit_assign.py --skims | raw/lot_skims.npz; raw/pnr_skims.csv | 2026-12-10 | TODO |
| Nested logit | Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press | TODO page (not opened by our agent) | 2026-12-10 | TODO |
| Model parameters, fit, sensitivity, ridership check | This analysis: mode_choice.py; the transit map's transit_assign.py and compare_ridership.py | parameters.csv; fit.csv; ratios.csv; sensitivity.csv; nest_profile.csv; ridership_fit_mode_choice.csv; lot_use_fit_mode_choice.csv; standard_errors.csv and ratio_intervals.csv (bootstrap.py) | 2026-12-09 | TODO |
