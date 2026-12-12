# Review of the commute mode-choice model as it stands (2026-12-12)

A plain-words inventory: what is in the model, the coefficient on each term with its standard error and p-value, which numbers are assumed and not estimated, and where every input comes from. Everything here is provisional and no person has checked it. The detailed write-ups are in [README.md](README.md) (mode choice), the [transit map](../../maps/puget-sound-commute-transit-routes/README.md) and the [route ranking](../puget-sound-transit-service-priorities/README.md).

## 1. What the model does

For a commute from home tract *i* to work tract *j*, it gives the chance that the worker takes transit rather than drives (a logit; McFadden 1974, Ben-Akiva and Lerman 1985). Transit can be reached on foot or by driving to a park-and-ride lot; the two ways form a nest whose parameter is set to 0, so each commuter reaches transit whichever way is better. Each tract's predicted transit share is the average over its commutes, weighted by how many people make each one (LODES), and the weights are chosen to match each tract's observed share.

There are **two sets of estimates**, and the route ranking uses a mix of them:

| Layer | Data it is fitted to | What it supplies |
| --- | --- | --- |
| **A. ACS fit** (the base model) | One transit share per home tract (859 tracts) | The constant, the density terms, the park-and-ride constant, and the weights on riding, walking and boardings |
| **B. CTPP refit** | Workers by mode for each pair of home and work tract (36,684 pairs, 806 home tracts) | The weights on waiting in the morning and at other times of day, which replace A's waiting weight in the ranking |

The ranking therefore uses: riding 1; walking 1.54 and a boarding 2.07 minutes of riding (from A); morning waiting 0.75 and the mean of the other four times of day 1.05 (from B); the constant moved so the base number of transit commuters stays fixed.

## 2. Layer A: the ACS-fitted model

Binomial likelihood over tracts of each tract's transit commuters against car commuters, nested logit with the nest parameter at 0. 859 tracts; log-likelihood -329,873; 8 estimated terms. **Standard errors are from resampling tracts (500 draws)**, not from a textbook formula, because tracts are not independent draws. **p-values are normal approximations from those standard errors** (z = coefficient / SE).

| Term | Coefficient | Standard error | z | p-value | Meaning |
| --- | --- | --- | --- | --- | --- |
| Constant | -7.802 | 0.947 | -8.24 | <0.001 | Baseline against driving, with every other term at zero |
| Riding minus driving, plus lateness (minutes) | -0.0387 | 0.0060 | -6.42 | <0.001 | Per minute by which the transit ride (plus 3 times its expected lateness) exceeds the congested drive |
| Waiting (minutes) | -0.0350 | 0.0091 | -3.84 | <0.001 | Half the headway at each boarding, at most 30 minutes |
| Walking (minutes) | -0.0594 | 0.0081 | -7.33 | <0.001 | To the first stop, between stops, and from the last stop |
| Boardings (count) | -0.0800 | 0.1138 | -0.70 | 0.48 | Each time a rider boards; **not distinguishable from zero** |
| ln(job density at the work tract) | 0.462 | 0.068 | 6.75 | <0.001 | Stand-in for parking cost and workplace access (no parking data) |
| ln(population density at the home tract) | 0.491 | 0.061 | 8.02 | <0.001 | Stand-in for car ownership and walkability (no car-ownership term) |
| Driving to a lot, instead of walking to transit | -1.540 | 0.130 | -11.89 | <0.001 | Everything else about park-and-ride (parking, needing a car) |

In minutes of riding (coefficient / riding coefficient), 95% intervals from the same resamples ([ratio_intervals.csv](ratio_intervals.csv)): a minute waiting **0.90 (0.59 to 1.63)**; a minute walking **1.54 (1.15 to 2.18)**; a boarding **+2.07 (-3.48 to 9.14)**; the park-and-ride constant **39.9 (28.9 to 53.6)** minutes.

**How well it fits** ([fit.csv](fit.csv)): the correlation between observed and predicted tract shares is 0.83, with an error of 5.2 percentage points (weighted); refitted on two-thirds of the tracts and scored on the other 256 the correlation is 0.835 and the error 5.05 points. Pseudo R-squared against a single share for all tracts: 0.13. Against other checks: the modelled boardings by Metro route correlate 0.81 with Metro's weekday rides (99 routes; 0.21 for the RapidRide lines); modelled park-and-ride use is 12,890 cars against PSRC's count of 18,497 (correlation 0.69; 72 lots empty in the model). Modelled transit share across the region: 8.0%.

## 3. Layer B: the CTPP refit (waiting weights)

Binomial likelihood over pairs of home and work tract, each home tract with its own baseline (so the home tract's density, income and car ownership drop out and weights come from differences between work tracts). 36,684 pairs, 806 home tracts, 135,567 transit riders; log-likelihood -278,636. **Standard errors are from resampling home tracts (300 draws);** p-values are normal approximations as above. The coefficients are in logit units per minute.

| Term | Coefficient | Standard error | z | p-value | In minutes of riding (SE) |
| --- | --- | --- | --- | --- | --- |
| Riding minus driving, plus lateness | -0.0379 | 0.0034 | -11.03 | <0.001 | 1 |
| Waiting, morning (6:45 to 8:45) | -0.0284 | 0.0075 | -3.80 | <0.001 | **0.75 (0.18)** |
| Mean waiting at midday, PM peak, evening and night | -0.0398 | 0.0056 | -7.11 | <0.001 | **1.05 (0.20)** |
| Walking | -0.0273 | 0.0044 | -6.20 | <0.001 | 0.72 (0.12) |
| Boardings | **+0.505** | 0.0621 | 8.13 | <0.001 | **-13.3 (1.7): a bonus, the wrong sign** |
| ln(job density at the work tract) | 0.548 | 0.014 | 39.12 | <0.001 | not a time |
| Driving to a lot, instead of walking to transit | -0.158 | 0.063 | -2.49 | 0.013 | 4.2 (1.7) |

The same regression without the off-peak term ([ctpp_parameters_alld_review.csv](ctpp_parameters_alld_review.csv)) gives morning waiting 1.50 (SE 0.14), walking 0.66 (0.11) and boardings -7.5 (1.1); the off-peak term is why the morning weight falls to 0.75. Each of midday, PM peak, evening and night alone has a weight between 0.57 and 0.75 with intervals above zero ([ctpp_parameters_alld.csv](ctpp_parameters_alld.csv)); entered together, only evening (0.42) and night (0.44) stay clearly above zero.

**Cautions on these p-values.** They are tiny because there are 36,684 pairs, but the pairs share home and work tracts, so the standard errors understate the uncertainty about anything that varies between work tracts. With a baseline for each work tract too, the weight on off-peak waiting falls to 0.43 with an interval of -0.04 to 1.33, and the morning waiting weight to a wide 1.58 (0.58 to 3.16). The estimates also move with how the transit network builds each trip: counting waiting and walking double when choosing paths gave a waiting weight of 2.6 instead of 1.5.

## 4. Assumed, not estimated

| Item | Value | Basis |
| --- | --- | --- |
| Nest parameter (two ways to reach transit) | 0 | The likelihood rises to this limit ([nest_profile.csv](nest_profile.csv)) |
| Weight on expected lateness | 3 minutes of riding per minute late | Value the British rail forecasting handbook uses, per Wardman and Batley (2014); not opened by us. Fitted terms came out backwards |
| Minutes late when a Metro trip is late | 8 | Our assumption (TODO source) |
| Walking | 3.6 km/h, along 1.25 times the straight line; to stops within 1.2 km of a tract point, between stops within 0.3 km | r5py's speed; the rest our assumption |
| Longest wait | 30 minutes | Our assumption |
| Wait at a boarding | Half the headway | Standard for random arrivals |
| Park-and-ride | Lots within 0.4 km walk of a stop; the drive to the lot at most half the drive to work | Our assumptions (TODO sources) |
| Transit availability | A trip exists only if the network finds one (the 1.2 km walking limit leaves 7% of transit commuters without a trip) | |
| Value of an hour | $27.68: USDOT's $19.40 personal rate scaled by Seattle/US median household income | USDOT guidance, ACS; income elasticity 1 per USDOT |
| Operating cost per revenue hour | $256.20 | FTA National Transit Database, 2024, directly operated Metro bus |

## 5. Where each input comes from

| Input | Source | Period | Notes |
| --- | --- | --- | --- |
| Share of home-tract workers using transit, and car, taxi, motorcycle | Census ACS 5-year, table B08301 ([dataset](../../datasets/puget-sound-tract-commute-modes/README.md)) | 2020-2024 | The ACS fit's outcome; 863 tracts |
| Workers by mode between tract pairs | Census CTPP special tabulation, table B302103 ([dataset](../../datasets/ctpp-tract-to-tract-commute-modes/README.md)) | 2017-2021 | The CTPP fit's outcome; rounded, small flows withheld; pair file not committed (terms unconfirmed) |
| Commutes between tracts (weights for averaging) | Census LODES ([dataset](../../datasets/puget-sound-commute-flows-lodes/README.md)) | 2024 | 288,926 pairs; remote workers count at their employer |
| Jobs located in the work tract (job density) | Same LODES dataset (`jobs_held_by_any_wa_resident`), divided by land area | 2024 | Land area from the Census Gazetteer |
| Population and land area (population density) | [dataset](../../datasets/puget-sound-tract-population/README.md) (ACS and Gazetteer) | 2020-2024 | |
| Driving time at 7:00 a.m. | r5py on OpenStreetMap ([dataset](../../datasets/puget-sound-tract-travel-times/README.md)) | OSM downloaded 2026-12-08 | Free-flow; license TODO |
| Congestion delay on the drive | Our road model ([map](../../maps/puget-sound-commute-road-volumes/README.md)): equilibrium assignment of the 7:00 to 7:59 commute trips, with background traffic taken from counts | 2024 to 2025 data | Lanes from OSM; leaving times from ACS B08302 ([dataset](../../datasets/puget-sound-tract-departure-times/README.md)); counts from [WSDOT](../../datasets/wsdot-traffic-counts-puget-sound/README.md) and [SDOT](../../datasets/seattle-arterial-traffic-volumes-2024/README.md) |
| Transit riding, waiting, walking and boardings; waiting at other times of day | Our transit network, built from agency timetables (King County Metro, Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries, Seattle Monorail) ([map](../../maps/puget-sound-commute-transit-routes/README.md)) | Wednesday 13 January 2027 service; feeds downloaded 2026-12-08 | Morning window 6:45 to 8:45; other bands midday 9:00 to 15:00, PM 15:00 to 18:30, evening 18:30 to 22:00, night 22:00 to 5:00 |
| Expected lateness of Metro trips | King County Metro 2025 System Evaluation, Table 15 ([dataset](../../datasets/king-county-metro-route-ridership/README.md)) | Fall 2024 | Weekday share of trips late, by route; Metro routes only |
| Park-and-ride lots, capacity, cars parked | PSRC park-and-ride database ([dataset](../../datasets/psrc-park-and-ride-lots/README.md)) | 2025 | Drive from home to a lot from the road model; license TODO |
| Metro weekday rides and platform hours by route | King County Metro 2025 System Evaluation, Table 18 | Fall 2023 and 2024 | Used to check the model and in the ranking |
| When non-commute transit trips start; share that are commutes | National Household Travel Survey, 2022 ([dataset](../../datasets/nhts-2022-transit-time-of-day/README.md)) | 2022 | National and small (299 transit trips); used only in the route ranking |
| Value of time | USDOT Benefit-Cost Analysis Guidance, 2025 update, Table A-2 ([dataset](../../datasets/usdot-value-of-travel-time/README.md)); ACS median household income ([dataset](../../datasets/acs-median-income-seattle-metro-and-us/README.md)) | 2023 dollars; ACS 2020-2024 | |
| Operating cost | FTA National Transit Database ([dataset](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)) | 2024 | |

## 6. What is missing or weak

1. **No money.** No fares, parking prices, tolls or fuel. Density stands in for parking and car ownership, so the model cannot say what a fare change or parking charge would do, and a bus-lane or service benefit is only a time saving.
2. **No household characteristics.** No income, car ownership or zero-vehicle households by tract (ACS has them; not used). People without a car are the riders who have no choice, and their service benefits are not valued.
3. **The two layers disagree.** Walking is 1.54 minutes of riding in the ACS fit and 0.72 in the CTPP fit; a boarding is a small, insignificant penalty (+2.1 minutes) in the ACS fit and a significant bonus (-13 minutes) in the CTPP fit. The ranking takes walking and boarding from the ACS fit and waiting from the CTPP fit. The transfer weight is not trustworthy either way.
4. **Waiting weights depend on how trips are built** (0.75 and 1.05 here; 2.6 on trips built with doubled weights), and off-peak service matters mainly between destinations, not within them (above).
5. **Different periods.** ACS shares are 2020-2024, CTPP flows 2017-2021 (which include pandemic years), LODES 2024, and the transit network is for service in January 2027.
6. **One path per pair.** Each pair gets one transit trip (the quickest on the model's cost); real riders choose among several, which understates the value of a dense network and is why a boarding count seems to act as a bonus.
7. **Morning commute only in the base model.** The off-peak terms stand in for the rest of the day; non-commute trips are not modelled and enter the ranking only through national survey shares.
8. **Many standard errors are modest compared with the model's real uncertainty.** They reflect sampling, not the choices above (which variables, which paths, which period).

## 7. Why a boarding looks like a bonus: what we have tested

[boarding_diagnostics.py](boarding_diagnostics.py) refits the CTPP pair model on the same pairs with different features ([boarding_diagnostics.csv](boarding_diagnostics.csv)). Log-likelihoods are compared on the same 31,101 pairs; "bonus" means a boarding raises the chance of transit.

| Test | Boardings | Log-likelihood | Reading |
| --- | --- | --- | --- |
| The CTPP refit's features (A) | Bonus, 9 minutes of riding | -265,210 | Starting point |
| Our waiting replaced by the waiting r5py's total time implies (F) | Bonus, 6 minutes | -265,328 | Not an artefact of how we model waiting; modelled and r5py waits agree for every boarding count (10 vs 12 minutes at one boarding, 42 vs 40 at four or more) |
| Rail minutes and an any-rail indicator added (H) | Bonus, 8 minutes | -264,343 | Not explained by trips that use Link or Sounder |
| Squares of the times added (C) | Bonus, 4 minutes | -260,538 | A much better fit (+4,700) and half the bonus: the time effect is not linear |
| Logs of riding and driving time (D) | Small penalty (-0.034, about 3 minutes on a 70-minute ride) | -264,028 | Fits 1,183 better than A with fewer terms; boardings adds only 8 log-likelihood units and is not needed |
| r5py's single time difference instead of our parts (B) | Small penalty, 2 minutes | -267,015 | Fits worse than our parts (by 1,800) but shows the bonus appears when time is split into parts with linear weights |

**Reading.** With time entering linearly, a minute costs the same on a 30-minute and a 150-minute trip, so long trips (which have more boardings) are over-penalised, and a boarding bonus makes up for it. With time in logs the bonus disappears and the weights look ordinary (waiting about 2.8 and walking about 1.9 times riding at a 70-minute ride, a boarding about 3 minutes), but these come from trying several forms on the same data, so they need checking on pairs held out before they are used. The log form also changes how a time saving is turned into hours (it depends on the trip's length), which the benefit calculation does not yet do.
