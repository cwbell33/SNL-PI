---
title: Commuter gravity model for the Seattle metro area, by census tract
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
framework: Doubly constrained gravity (spatial interaction) model of commuting, with exponential and power distance decay, calibrated by the common part of commuters
framework_source: Wilson, A. G. (1967), "A statistical theory of spatial distribution models", Transportation Research 1(3), 253-269, https://doi.org/10.1016/0041-1647(67)90035-4 ; Lenormand, M., Bassolas, A. and Ramasco, J. J. (2016), "Systematic comparison of trip distribution laws and models", Journal of Transport Geography 51, 158-169, https://doi.org/10.1016/j.jtrangeo.2015.12.008 (preprint https://arxiv.org/abs/1506.04889)
code: [model.py, figures.py]
---

## Bottom line

- **Question:** How many commuters travel between any two parts of the Seattle metro area, and how would that change if homes or jobs were added somewhere? This is a foundation for later questions, not an answer to one.
- **Answer so far:** A first version works. Knowing only how many workers live in each census tract, how many jobs each tract has, and the straight-line distance between them, it puts 73% of the region's 1.64 million cross-tract commuters in the right home-and-work tract pair (2024). Without distance, the same setup gets 54%. The pull of a job falls by half for every 9 km of distance. It is stable over time: the 2019 calibration does almost as well on 2024 (72.7%).
- **How sure we are:** Medium for short and middle-distance commutes; low for long ones. The model gives about 1,600 Pierce-to-Snohomish commuters where the data show about 13,600.
- **Still open:** Car and transit travel times instead of straight-line distance; which mode people use; a distance-decay curve that fits long commutes; and checks by a person.

![How far commuters travel: observed and modelled](figure-1-trip-lengths.svg)

## Finding

**What the model does.** The region is split into its 863 census tracts (zones). For each tract we know how many people live there and commute to another tract in the region (trip origins), and how many jobs there are filled by people from other tracts (trip destinations). The model spreads each tract's commuters over every possible workplace tract in proportion to that tract's jobs, discounted by distance. It then adjusts so that every tract sends exactly its number of commuters and every tract receives exactly its number of workers. This is the "doubly constrained" gravity model (Wilson 1967). The distance discount (the deterrence function) is either exponential, exp(-beta × km), or a power, km^-beta. Its one parameter, beta, is set to put as many commuters as possible in the right tract pair. That measure is the common part of commuters (CPC), as in Lenormand, Bassolas and Ramasco (2016). The observed flows are Census LODES home-to-work data for primary jobs ([dataset](../../datasets/puget-sound-commute-flows-lodes/README.md)). People who live and work in the same tract (40,276 in 2024, 2.4%) are left out, as in that paper.

**Results** ([parameters.csv](parameters.csv)):

| Year | Distance decay | beta | Commuters in the right pair (CPC) | Mean trip, observed | Mean trip, model |
| --- | --- | --- | --- | --- | --- |
| 2024 | none (baseline) | 0 | 54.5% | 19.9 km | 34.4 km |
| 2024 | exponential | 0.0759 per km | 72.8% | 19.9 km | 18.0 km |
| 2024 | power | 1.028 | 70.1% | 19.9 km | 22.2 km |
| 2019 | exponential | 0.0839 per km | 73.7% | 19.2 km | 17.2 km |
| 2024, using 2019's beta | exponential | 0.0839 per km | 72.7% | 19.9 km | 17.2 km |

Distances are straight lines between tract points, so they are shorter than road distances.

- **Exponential decay fits best overall.** With beta = 0.0759 per km, a job 9.1 km farther away has half the pull (ln 2 / 0.0759). That matches the overall finding of Lenormand et al. across six countries (`TODO` a person should confirm this in the paper's results).
- **The fit barely moved between 2019 and 2024.** beta fell by about 10% (commutes got slightly longer: the observed mean rose from 19.2 to 19.9 km), but using 2019's beta on 2024's trip ends loses only 0.1 percentage points of fit. That is the property a forecasting tool needs, at least over five years.
- **Neither curve gets long commutes right.** 6.7% of commuters travel 50 km or more in a straight line. The exponential model gives 3.0% and the power model 10.7% ([trip_lengths.csv](trip_lengths.csv)). The same split, exponential too short and power too long in the tail, is what Lenormand et al. report for France and the US (`TODO` confirm against the paper's "Commuting distance distribution" results). Between counties ([county_flows_model.csv](county_flows_model.csv)):

| Home county to work county, 2024 | Observed | Exponential model | Power model |
| --- | --- | --- | --- |
| Pierce to King | 138,262 | 138,243 | 163,208 |
| Snohomish to King | 175,094 | 167,925 | 186,884 |
| King to Pierce | 51,699 | 49,205 | 73,596 |
| King to Snohomish | 53,990 | 49,296 | 68,829 |
| Pierce to Snohomish | 13,583 | 1,582 | 18,182 |
| Snohomish to Pierce | 10,528 | 1,002 | 18,176 |

Flows within the same tract are left out of all these numbers, so the King-to-King, Pierce-to-Pierce and Snohomish-to-Snohomish totals are lower than in the dataset's county_flows.csv.

**How to use it for a scenario.** Write a CSV with columns `tract`, `added_population`, `added_jobs` and run

    python library/analysis/puget-sound-commute-gravity-model/model.py scenario my_scenario.csv

It writes `scenario_result.csv`: commuters between counties and total straight-line commute distance, before and after. New residents add commuters at their tract's 2024 rate of cross-tract commuters per resident. Because total jobs are fixed, adding residents without adding jobs moves some existing commuters to jobs farther away: the model treats jobs as filled by whoever is closest. Treat scenario results as rough until travel times are added.

## Local fit

- **Zones.** Census tracts match the LODES and ACS data, and at about 4,700 residents each (4,061,920 / 863) they are small enough to separate neighbourhoods. The average tract has 17.6 km² of land, but the median is 2.7 km²: the rural and mountain tracts are large ([tract population and area](../../datasets/puget-sound-tract-population/README.md)). ZIP codes don't line up with Census data, and blocks are too small for flows that are mostly 1 or 2 workers.
- **The framework transfers.** Lenormand et al. tested it on census commuting data from six countries, including US counties; here it is applied to tracts in one US metro area. Their doubly constrained models placed about 65% of commuters correctly on average (`TODO` a person should check this figure in the paper; our agent could only read part of the text). We get 73% at a finer scale, which is a good sign but not a like-for-like comparison: CPC depends on the zones used.
- **TODO:** Lenormand et al. relate beta to the average size of the zones. A person should read that rule in the paper (with its units) and compare our beta of 0.076 per km.
- **Puget Sound geography.** Water bends commutes: Lake Washington, Puget Sound and the ferry routes make straight lines misleading, for example between West Seattle and Vashon, or across the lake. This is the main reason to move to travel times next.

## Limitations

- **Distance, not travel time or cost.** A 10 km trip on the light rail line and a 10 km trip across a congested bridge count the same. Road and transit times, ideally at peak hours, are the next step.
- **No mode choice.** The model says how many people commute between two tracts, not by car, bus, train, bike or on foot. Mode choice needs travel times for each mode and a separate, established model (`TODO` find one; for example a logit mode-choice model).
- **Jobs, not trips.** LODES counts where people's jobs are, not how often they travel there. Remote and hybrid work since 2020 means many of these commutes don't happen daily. The model has no way to tell.
- **Long commutes are badly fitted** (see above). The exponential model underestimates trips between Pierce and Snohomish by about nine times.
- **Same-tract workers are left out** (2.4% of workers in 2024), and so are commuters to or from outside the three counties (about 270,000 jobs in the three counties are held by people living elsewhere in Washington).
- **Fit is measured on the data it was fitted to,** apart from the 2019-to-2024 test. A test on a different source, such as household travel surveys, would be stronger.
- **Scenario rules are simple:** a fixed commuters-per-resident rate for each tract, and total jobs scaled to equal total commuters.

## Next steps

1. **Travel times by car and transit.** Install Java and r5py, download OpenStreetMap roads and the transit schedules (GTFS) of King County Metro, Sound Transit, Community Transit and Pierce Transit, and compute tract-to-tract times. Then refit the model with time in place of distance, and compare.
2. **A curve for long commutes.** Test a combined power-and-exponential decay, which is common in practice (`TODO` source it from peer-reviewed work before using it).
3. **Mode split.** Pair the times with an established mode-choice model and check it against Census means-of-transportation data.
4. **Check by people.** Open each source, confirm the `TODO` items above, and rerun the scripts.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| The doubly constrained gravity model, with balancing factors so that each zone's trips sent and received match known totals | Wilson, A. G. (1967), "A statistical theory of spatial distribution models", Transportation Research 1(3), 253-269, https://doi.org/10.1016/0041-1647(67)90035-4 | TODO page (paywalled; not opened by our agent) | 2026-12-08 | TODO |
| Exponential and power deterrence functions; doubly constrained model fitted by iterative proportional fitting; CPC formula; flows within a zone left out; the gravity law with exponential decay performs best overall but misses long-distance commutes | Lenormand, M., Bassolas, A. and Ramasco, J. J. (2016), "Systematic comparison of trip distribution laws and models", Journal of Transport Geography 51, 158-169, https://doi.org/10.1016/j.jtrangeo.2015.12.008 ; preprint https://arxiv.org/abs/1506.04889 | Methods, Eqs. 3, 4, 12, 14-15; Results and Discussion | 2026-12-08 | TODO |
| Doubly constrained models placed about 65% of commuters correctly on average, across eight case studies including US counties | Lenormand, Bassolas and Ramasco (2016), as above | TODO: figure or table (our agent read it from a partial copy) | 2026-12-08 | TODO |
| Observed commute flows by tract, 2019 and 2024, and the totals quoted here | [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) (Census LODES 8) | raw/tract_flows_full_2019.csv and _2024.csv, via model.py | 2026-12-08 | TODO |
| Tract population and land area | [puget-sound-tract-population](../../datasets/puget-sound-tract-population/README.md) (ACS 2020-2024, 2020 Gazetteer) | population, land_area_sq_km | 2026-12-08 | TODO |
| Model results: beta, CPC, mean trip lengths, county flows, trip-length shares | This analysis: model.py calibrate | parameters.csv, county_flows_model.csv, trip_lengths.csv | 2026-12-08 | TODO |
