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
framework: Doubly constrained gravity (spatial interaction) model of commuting, with exponential and power decay in distance or travel time, calibrated by the common part of commuters
framework_source: Wilson, A. G. (1967), "A statistical theory of spatial distribution models", Transportation Research 1(3), 253-269, https://doi.org/10.1016/0041-1647(67)90035-4 ; Lenormand, M., Bassolas, A. and Ramasco, J. J. (2016), "Systematic comparison of trip distribution laws and models", Journal of Transport Geography 51, 158-169, https://doi.org/10.1016/j.jtrangeo.2015.12.008 (preprint https://arxiv.org/abs/1506.04889)
code: [model.py, figures.py]
---

## Bottom line

- **Question:** How many commuters travel between any two parts of the Seattle metro area, and how would that change if homes or jobs were added somewhere? This is a foundation for later questions, not an answer to one.
- **Answer so far:** The model works. Knowing only how many workers live in each census tract, how many jobs each tract has, and the weekday-morning driving time between them, it puts 73% of the region's 1.64 million cross-tract commuters in the right home-and-work tract pair (2024). Without any travel cost, the same setup gets 54%. A job's pull halves for every 8 extra minutes of driving. Driving time fits slightly better than straight-line distance (72.8%) and clearly better than transit time (69.5%). The fit held from 2019 to 2024.
- **How sure we are:** Medium for short and middle-length commutes; low for long ones. It gives about 2,600 Pierce-to-Snohomish commuters where the data show about 13,600. Adding morning congestion to the driving times doesn't improve the fit.
- **Still open:** A decay curve that fits long commutes, and checks by a person.

![How far commuters travel: observed and modelled](figure-1-trip-lengths.svg)

## Finding

**What the model does.** The region is split into its 863 census tracts (zones). For each tract we know how many people live there and commute to another tract in the region (trip origins), and how many jobs there are filled by people from other tracts (trip destinations). The model spreads each tract's commuters over every possible workplace tract in proportion to that tract's jobs, discounted by the cost of getting there. It then adjusts so that every tract sends exactly its number of commuters and every tract receives exactly its number of workers. This is the "doubly constrained" gravity model (Wilson 1967).

The cost is one of three: straight-line distance, driving time, or transit time. Times are for a weekday morning, from the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md). The discount (the deterrence function) is either exponential, exp(-beta × cost), or a power, cost^-beta. Its one parameter, beta, is set to put as many commuters as possible in the right tract pair. That measure is the common part of commuters (CPC), as in Lenormand, Bassolas and Ramasco (2016). The observed flows are Census LODES home-to-work data for primary jobs ([dataset](../../datasets/puget-sound-commute-flows-lodes/README.md)). People who live and work in the same tract (40,276 in 2024, 2.4%) are left out, as in that paper.

**Results for 2024** ([parameters.csv](parameters.csv)):

| Cost | Decay | beta | Commuters in the right pair (CPC) | Mean trip, model (observed: 19.9 km) |
| --- | --- | --- | --- | --- |
| none (baseline) | none | 0 | 54.5% | 34.4 km |
| Driving time | exponential | 0.0854 per minute | **73.4%** | 18.4 km |
| Driving time with 7-8 a.m. congestion | exponential | 0.0725 per minute | 73.4% | 18.3 km |
| Straight-line distance | exponential | 0.0759 per km | 72.8% | 18.0 km |
| Driving time | power | 1.561 | 70.0% | 22.3 km |
| Driving time with congestion | power | 1.487 | 70.1% | 22.2 km |
| Straight-line distance | power | 1.028 | 70.1% | 22.2 km |
| Transit time | exponential | 0.0287 per minute | 69.5% | 23.0 km |
| Transit time | power | 2.076 | 66.9% | 25.8 km |

Trip lengths are straight lines between tract points, so they are shorter than road distances.

- **Driving time with exponential decay fits best.** With beta = 0.0854 per minute, a job 8.1 more minutes away has half the pull (ln 2 / 0.0854). The gain over straight-line distance is small (0.6 percentage points), probably because free-flow driving time follows distance closely: across all tract pairs, it is about 11.6 minutes plus 0.82 minutes per straight-line km (fitted in model.py). They didn't, see the next point.
- **Congestion doesn't improve the fit.** Driving times with 7-8 a.m. congestion (free-flow time plus the delay the [road map's congestion model](../../maps/puget-sound-commute-road-volumes/README.md) finds between each pair of tracts: 3.7 minutes on the average commute, 12.5 or more on the worst tenth of pairs) give the same CPC in 2024 (73.38% against 73.38%) and 0.1 points more in 2019 (74.52% against 74.40%). Beta falls to 0.0725 per minute, because every drive is longer; a job's pull now halves every 9.6 minutes. Long commutes come out slightly worse (3.6% of commuters at 50 km or more, against 3.8%). Congested times are kept for scenarios, where congestion should change where people commute ([feedback.py](../../maps/puget-sound-commute-road-volumes/README.md)), since they fit as well.
- **Transit time fits worse than either.** That is expected while the model has no mode choice. Most commuting in the region is by car: 66% of workers drive or carpool and 5% take transit, while 24% work from home ([travel modes by tract](../../datasets/puget-sound-tract-commute-modes/README.md), ACS 2020-2024), so pricing every commute at transit time misplaces many of them. Observed commuters' trips take 25.6 minutes by car on average without traffic, and the median transit trip takes 4 times as long; only 23% of commuters could make their trip by transit within an hour, and 84% within 3 hours ([commute_times.csv](commute_times.csv)).
- **The fit barely moved between 2019 and 2024.** Using 2019's beta on 2024's trip ends loses 0.1 percentage points (73.3% instead of 73.4%, driving time). Commutes got slightly longer: the observed mean rose from 19.2 to 19.9 km. Both years are routed on the same 2026-27 roads and timetables, so this test doesn't cover changes in the networks.
- **Long commutes are badly underestimated.** 6.7% of commuters travel 50 km or more in a straight line. The driving-time model gives 3.8%, the distance model 3.0% ([trip_lengths.csv](trip_lengths.csv)). Power decay overshoots instead (about 10%), the same split Lenormand et al. report for France and the US (`TODO` confirm against the paper's "Commuting distance distribution" results). Between counties ([county_flows_model.csv](county_flows_model.csv)), exponential decay:

| Home county to work county, 2024 | Observed | Model on driving time | Model on distance |
| --- | --- | --- | --- |
| Pierce to King | 138,262 | 134,589 | 138,243 |
| Snohomish to King | 175,094 | 174,787 | 167,925 |
| King to Pierce | 51,699 | 46,068 | 49,205 |
| King to Snohomish | 53,990 | 55,641 | 49,296 |
| Pierce to Snohomish | 13,583 | 2,642 | 1,582 |
| Snohomish to Pierce | 10,528 | 1,545 | 1,002 |

Flows within the same tract are left out of all these numbers, so the King-to-King, Pierce-to-Pierce and Snohomish-to-Snohomish totals are lower than in the dataset's county_flows.csv.

**How to use it for a scenario.** Write a CSV with columns `tract`, `added_population`, `added_jobs` and run

    python library/analysis/puget-sound-commute-gravity-model/model.py scenario my_scenario.csv

It writes `scenario_result.csv`: commuters between counties and total straight-line commute distance, before and after. It uses driving time with exponential decay unless you choose otherwise (`--cost distance_km`, `car_congested_min` or `transit_min`, `--form power`). To let congestion respond to the scenario and feed back into where people commute and whether they drive, use the road map's `feedback.py` with the same file. New residents add commuters at their tract's 2024 rate of cross-tract commuters per resident. Because total jobs are fixed, adding residents without adding jobs moves some existing commuters to jobs farther away: the model treats jobs as filled by whoever is closest. Treat scenario results as rough.

**To rerun everything,** from the repository folder: the fetch scripts of the [LODES](../../datasets/puget-sound-commute-flows-lodes/README.md) and [population](../../datasets/puget-sound-tract-population/README.md) datasets; the [travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md)'s fetch.py and compute.py (needs r5py and Java 21); then `model.py calibrate` and `figures.py`. For the congested times, first run the [road map](../../maps/puget-sound-commute-road-volumes/README.md)'s scripts through `equilibrium.py`, then `equilibrium.py --skims-only`. Without travel times, model.py fits on distance only.

## Local fit

- **Zones.** Census tracts match the LODES and ACS data, and at about 4,700 residents each (4,061,920 / 863) they are small enough to separate neighbourhoods. The average tract has 17.6 km² of land, but the median is 2.7 km²: the rural and mountain tracts are large ([tract population and area](../../datasets/puget-sound-tract-population/README.md)). ZIP codes don't line up with Census data, and blocks are too small for flows that are mostly 1 or 2 workers.
- **The framework transfers.** Lenormand et al. tested it on census commuting data from six countries, including US counties; here it is applied to tracts in one US metro area. Their doubly constrained models placed about 65% of commuters correctly on average (`TODO` a person should check this figure in the paper; our agent could only read part of the text). We get 73% at a finer scale, which is a good sign but not a like-for-like comparison: CPC depends on the zones used.
- **TODO:** Lenormand et al. relate beta to the average size of the zones. A person should read that rule in the paper (with its units) and compare our distance beta of 0.076 per km.
- **Puget Sound geography.** Water bends commutes. Driving and transit times follow the real roads, bridges and ferries, which is why they are worth having even though they improve the fit only a little. Two quirks: the routing engine doesn't drive onto ferries, so Vashon Island's two tracts use transit times (which include the ferry) in place of driving times; and one large rural tract around Wilkeson and Carbonado (53053070100) couldn't be linked to a drivable road, so its driving times are estimated from distance.

## Limitations

- **Congestion from our own road model.** The congested times come from the road map's planning-level model (assumed capacities, average background traffic), at 7-8 a.m. only, and are added to r5py's free-flow times as a delay.
- **No mode choice.** The model says how many people commute between two tracts, not by car, bus, train, bike or on foot. Combining driving and transit times needs a mode-choice model fitted to local data (`TODO` find an established one; for example a logit mode-choice model checked against Census means-of-transportation data).
- **Jobs, not trips.** LODES counts where people's jobs are, not how often they travel there. Remote and hybrid work since 2020 means many of these commutes don't happen daily. The model has no way to tell.
- **Long commutes are badly fitted** (see above): the driving-time model underestimates trips between Pierce and Snohomish by five to seven times.
- **Same-tract workers are left out** (2.4% of workers in 2024), and so are commuters to or from outside the three counties (about 270,000 jobs in the three counties are held by people living elsewhere in Washington).
- **Fit is measured on the data it was fitted to,** apart from the 2019-to-2024 test. A test on a different source, such as household travel surveys, would be stronger.
- **One point per tract.** Travel times run from one point in each tract, not from every home.
- **Scenario rules are simple:** a fixed commuters-per-resident rate for each tract, and total jobs scaled to equal total commuters.

## Next steps

1. **Mode split.** Pair the driving and transit times with an established mode-choice model, so the model can say how many commuters would drive or ride transit, and how that changes with better service. Done so far: each home tract's observed travel modes (ACS B08301) turn commuters into car trips on the [road map](../../maps/puget-sound-commute-road-volumes/README.md). Next, fit the mode-choice model to tract-to-tract mode data:

   **Tract-to-tract travel modes (CTPP), on hold.** Census Transportation Planning Products 2017-2021 (AASHTO) has home-tract-to-work-tract commute flows with travel mode (Part 3 flow tables; tract to tract is among its flow geographies). Its privacy protection swaps values between nearby areas, rounds results and publishes a tract pair only if at least 3 survey respondents made that trip, so it suits patterns over many pairs. Two ways to get it: the CTPP data portal's API, which needs a free API key from registering at ctppdata.transportation.org, or the nationwide Part 3 bulk file, about 18 GB, from https://downloads.transportation.org/CensusData/. `TODO` before using it: the exact flow table and its mode categories, and AASHTO's terms of use. Paused on 2026-12-08; the tract mode shares (step 1) are in use meanwhile.
2. **Congested driving times.** Done with our road model's times (see above); an independent source of measured peak times would be a better test.
3. **A curve for long commutes.** Test a combined power-and-exponential decay, which is common in practice (`TODO` source it from peer-reviewed work before using it).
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
| Weekday-morning driving and transit times between tracts | [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) (r5py on OpenStreetMap and agency GTFS) | raw/travel_times.csv, via model.py | 2026-12-08 | TODO |
| Share of workers who drive, carpool, take transit or work from home, 2020-2024 | [puget-sound-tract-commute-modes](../../datasets/puget-sound-tract-commute-modes/README.md) (ACS B08301) | commute_modes_region.csv | 2026-12-08 | TODO |
| Driving delay at 7-8 a.m. between each pair of tracts | [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md) (equilibrium.py --skims-only) | raw/car_skims.npz, congested_min minus free_flow_min, via model.py load_delay | 2026-12-10 | TODO |
| Model results: beta, CPC, mean trip lengths, county flows, trip-length shares, commuters' travel times | This analysis: model.py calibrate | parameters.csv, county_flows_model.csv, trip_lengths.csv, commute_times.csv | 2026-12-08 | TODO |

Credits: © OpenStreetMap contributors (ODbL). Transit scheduling, geographic, and real-time data provided by permission of King County.
