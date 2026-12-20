---
title: A full-day travel model for the Seattle metro: car ownership, commutes and other trips by transit or car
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
framework: Linked car-ownership, destination and mode-choice logits, with access log-sums carrying transit service into car ownership and destinations (the structure of PSRC's SoundCast, simplified to trips)
framework_source: Train, K. (1980), "A structured logit model of auto ownership and mode choice", Review of Economic Studies 47(2), 357-370; Bowman, J. L. and Ben-Akiva, M. E. (2001), "Activity-based disaggregate travel demand model system with activity schedules", Transportation Research Part A 35(1), 1-28; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press
code: [core.py, accessibility.py, car_ownership.py, jurisdictions.py, jurisdiction_fit.py, commute_by_vehicles.py, noncommute_mode.py, noncommute_trips.py, fullday.py, benefits.py, induced.py, link_check.py, link_station_check.py]
---

## Bottom line

- **Question:** Can our commute and non-commute models be joined into one weekday model? It would cover every trip purpose and every part of the day, with car ownership responding to transit, so service changes can be judged on all riders.
- **Answer so far:** Yes, at a first, calibrated level. Households' car ownership is now an outcome of transit, car and walking access. The commute and non-commute mode choices both depend on it, and non-commute destinations depend on how easy they are to reach by car and transit. Calibrated to the PSRC survey's 2023 totals, the model reproduces Metro's weekday boardings route by route:
  - rank correlation 0.83 to 0.85 over 106 routes
  - the median route 5 to 8% above Metro's count
  - the total 27 to 32% high, mostly on the busiest RapidRide lines
  - **Adopted 2026-12-18:** jurisdiction terms in both mode choices (every city and unincorporated area outside Seattle uses transit less than the other terms predict; see Local fit). Link station fit improved, the Metro total rose a little. The model before them is kept in the files ending `_before_jurisdictions`.
- **How sure we are:** Low to medium.
  - The pieces are each fitted or calibrated to local data and checked on data they were not fitted to.
  - The car-ownership response to access is uncertain by a factor of four (the survey says 1.07, the census 0.27) and is partly self-selection. Forecasts use the census-sized effect, with the survey's as a high case.
  - Non-commute trips are a household sample spread over 863 tracts, and short trips (under 1.5 miles) and walking and cycling are left out.
- **Still open:** Short trips and walking; more than one path per trip in routing; tours (a stop on the way to work); growth to future years; a joint fit of the time weights across purposes.

## Finding

**How the pieces fit.** It follows the order of PSRC's own SoundCast model and Train (1980), simplified from tours to trips:

1. **Car ownership** ([car_ownership.py](car_ownership.py)). A multinomial logit of households with no vehicle, one, or two or more, on 14,055 PSRC survey households (2017 to 2025). The terms are:
   - income group, people, adults and workers
   - home-tract population density
   - three access measures from the home tract ([accessibility.py](accessibility.py)): jobs reachable by transit, weighted by the commute model's time weights; jobs reachable by car; and jobs within a mile on foot

   | Effect on the odds of a household having no vehicle | Survey households | Census tracts (ACS share with no vehicle) |
   | --- | --- | --- |
   | Transit access, per unit (a unit is about e = 2.7 times more jobs reachable) | +1.07 (SE 0.12) | +0.27 (SE 0.07) |
   | Walking access, per unit | +0.46 (SE 0.04) | +0.15 (SE 0.03) |
   | Car access, per unit | -0.09 (not significant) | +0.20 (not significant) |

   - **Fit:** fitted on 2017 to 2021 and scored on 2023 and 2025, it predicts 12.1% of households with no vehicle against 13.6% observed. The log-likelihood per household is -0.68 against -1.01 for the shares alone. The census version fits tract shares with correlation 0.91.
   - **Which effect forecasts use:** the two disagree on the size of the access effect by a factor of four, and both include people who do not want a car choosing to live where access is good. So the forecasts scale the survey's access effects down to the census's ("main"), with the survey's as "high" and no response as "low". In a scenario, each tract's vehicle-group shares move from today's census counts by an incremental logit (B25044, [dataset](../../datasets/puget-sound-tract-vehicles-available/README.md)).
2. **Commutes** ([commute_by_vehicles.py](commute_by_vehicles.py)). The published commute model with its pair weights unchanged and its stage 2 refitted to transit shares in each vehicle group in each tract (ACS B08141). Workers with no vehicle cannot drive to a park-and-ride lot.
   - **Group constants:** +3.69 for no vehicle and +0.97 for one, against two or more.
   - **Household size** falls from -0.51 to -0.14, so it had been standing in for car ownership.
   - **Fit by group:** 46% predicted against 48% observed with no vehicle, 12.1% against 12.1% with one, 3.7% against 3.6% with two or more. The tract correlation, groups combined, is 0.90 (0.85 for the published model).
3. **Other trips: mode** ([noncommute_mode.py](noncommute_mode.py)). The non-commute model refitted on the same vehicle groups (+4.15 for no vehicle, +0.86 for one), with waiting split into peaks (-0.015 a minute) and other times (-0.033). Its log-likelihood is within 15 units of the original, which used vehicles per adult.
4. **Other trips: how many and where** ([noncommute_trips.py](noncommute_trips.py)).
   - **Rates:** weekday car and transit trips over 1.5 miles per household, from the 2023 survey weights: 0.9 with no vehicle, 3.0 with one, 5.5 with two or more, split by purpose and part of the day.
   - **Destinations:** a logit over every tract, with a size term (jobs plus a weight on population), ln(driving minutes), and the transit part of the mode-choice log-sum. Driving's weight is 2.7 to 3.1. Transit's is 0.34 for social trips, 0.18 for school, escort and business trips, 0.21 for trips that are not home-based, and zero for shopping. All are under 1, which consistency requires. So better transit also draws some trips to newly reachable places.
5. **Putting it together** ([fullday.py](fullday.py)). Every tract's households and commuters by vehicle group, their commutes (morning out, PM home) and other trips by purpose and part of the day, each split between car and transit on that part of the day's network. Two calibrations to the survey's 2023 weighted trips ([fullday_calibration.csv](fullday_calibration.csv), [fullday_commute_attendance.csv](fullday_commute_attendance.csv)):
   - **A constant for each part of the day, home-based or not.** Trips that are not home-based needed large negative constants: spreading their origins by jobs and population puts too many where transit is good.
   - **Commute attendance:** transit commuters make 57%, and car commuters 62%, of the trips they would if they went in every weekday. That is hybrid work in 2023.

**Today, on a weekday** ([fullday_base.csv](fullday_base.csv)):
- **Transit trips:** 362,600 between tracts. That is 90,000 commutes and 272,600 other trips over 1.5 miles, about 4% of such trips.
- **By part of the day:** 76,000 in the morning peak, 123,700 midday, 142,500 in the PM peak, 15,500 in the evening, and 4,800 early or at night.
- **Against the survey:** it expands to 454,000 weekday transit trips in 2023 when short trips, trips within a tract and trips leaving the region are included.

**Riders' time saved by a change** ([benefits.py](benefits.py)). For every trip the model has today, the change in the car-and-transit log-sum is turned into minutes of riding at that trip's length (Small and Rosen 1981), net of time lost. Commutes count both trips of the day at the survey's attendance; other trips count on each part of the day's network. Used for the [Ballard Link cases](../ballard-link-alternatives/README.md).

**Trips that would not happen otherwise** ([induced.py](induced.py), [induced_trip_parameters.csv](induced_trip_parameters.csv)). A Poisson regression of a person's weekday trips by any mode (on days they travel) on their home tract's access and household, on 40,174 survey person-days, finds no more trips where transit access is better: -0.010 per unit (robust SE 0.012). The model therefore creates no new trips; the top of the interval (+0.013) is a high case in the [Ballard social return](../ballard-link-alternatives/README.md). The survey's public file has no days without trips, so going out at all is not measured.

## Local fit

- **Survey totals** ([fullday_check.csv](fullday_check.csv)): transit trips match by construction (calibration). Total car and transit trips by part of the day come from the survey's own rates applied to the census's households, and land within 1% of the survey's, so this only checks the bookkeeping.
- **Metro's weekday boardings by route** ([fullday_route_check.csv](fullday_route_check.csv), [fullday_routes_base.csv](fullday_routes_base.csv)). Each part of the day's transit trips are routed on that part's network and the boardings added up, then compared with Metro's fall 2024 average weekday rides:

  | Routing | Rank correlation, 106 routes | Model / Metro, total | Median route |
  | --- | --- | --- | --- |
  | Quickest on the clock | 0.83 | 1.32 | 1.08 |
  | Waiting and walking 1.5 times, 5 minutes a transfer | 0.85 | 1.27 | 1.05 |

  With the jurisdiction terms adopted on 2026-12-18. Before them: 0.83, 1.28, 1.03 and 0.84, 1.23, 1.02 ([fullday_route_check_before_jurisdictions.csv](fullday_route_check_before_jurisdictions.csv)).

  - The busiest RapidRide lines come out 1.4 to 2.3 times Metro's counts. Routing every trip on one best path piles riders onto fast, frequent lines.
  - Some busy local routes come out low: route 7 at 0.63, and the A Line at 0.50.
  - With the morning commute model alone, the rank correlation was 0.80.
- **Link against Sound Transit's counts** ([link_check.py](link_check.py), [fullday_link_check.csv](fullday_link_check.csv), 2026-12-18). The model puts 122,700 weekday boardings on the 1 and 2 Lines; with waits and walks weighted, 104,100.
  - Sound Transit's average weekday in April, May and August 2026 was 159,900 ([Link boardings dataset](../../datasets/sound-transit-link-boardings/README.md)). These are the months after the 2 Line began crossing the lake, leaving out the World Cup months.
  - So **the model has 77% of Link's riders (65% weighted), while it has 132% of Metro's bus riders**: it draws too few riders to rail relative to buses. (Before the jurisdiction terms: 77%, 66% and 128%.)
  - Two likely reasons:
    - Trips it leaves out: the airport, visitors, events and anyone from outside the three counties.
    - No preference for rail over bus beyond time: the mode and route choices see only minutes.
- **Station by station** ([link_station_check.py](link_station_check.py), [fullday_link_stations.csv](fullday_link_stations.csv)). Against Sound Transit's October 2026 average weekday at 39 stations, read from its ridership dashboard: rank correlation 0.72, and the model has 73% of the boardings (with the jurisdiction terms; 0.70 before). The station figures below, and the tests under them, are from the model before the jurisdiction terms ([fullday_link_stations_before_jurisdictions.csv](fullday_link_stations_before_jurisdictions.csv)); with them, Lynnwood is 173% of its count and South Bellevue 141%. The pattern is clear:
  - **Too few at stations people walk to and at special trip generators:**
    - SeaTac/Airport: 14%
    - University of Washington: 24%
    - Chinatown-ID: 26%
    - Capitol Hill to Northgate together: 53%
    - Federal Way: 27%
  - **Too many at hubs where buses and cars feed the line:**
    - Lynnwood: 226%
    - Mercer Island: 279%
    - Overlake Village: 266%
    - the 2 Line's own stations together: 141%
    - Symphony: 174%, against 72% at the next station, Westlake. Each tract's trips start from one point, which decides which downtown station they use.
  - Likely reasons:
    - **Trips the model leaves out:** air travellers, visitors and students.
    - **Bus-to-rail transfers drawn too readily:** quickest-path routing sends riders to the nearest rail hub.
    - **Tract-point geography.**
- **Where the overcounts come from: bus transfers** (fullday_link_stations.csv, model boardings split by how riders reached the platform; transit_assign.py writes the split in raw/stop_boardings<tag>.csv; 2026-12-18).
  - **Lynnwood:** 9,256 weekday Link boardings in the model against 4,097 counted.
    - Of the model's, 7,379 come off buses, 1,270 from park-and-ride and 607 on foot.
    - PSRC's 2025 count found 1,727 cars parked at the Lynnwood garage and lots, so the model's park-and-ride figure is in the right range.
    - The bus transfers alone are 1.8 times the station's whole count.
  - **Mercer Island:** 2,092 off buses, 1,278 on foot and 182 from park-and-ride, against 1,274 counted in all.
  - **South Bellevue:** 3,521 off buses, against 2,213 counted in all. The model has only 72 from park-and-ride, but PSRC counted 426 cars parked there.
  - **Mountlake Terrace and Shoreline South** get most of their model riders off buses as well.
  - So the model sends far too many bus riders onto Link at the hubs where buses end. A plausible cause is that a change from bus to train costs nothing in route choice, so a bus-and-train path wins whenever it saves a minute.
  - **University of Washington and Stadium have no walk-up riders in the model at all.** No tract's starting point is within walking reach of either station, so every rider there arrives by bus. This is part of why UW has only 24% of its count.
- **Finer access: block-group access points** ([access_points.py](../../maps/puget-sound-commute-transit-routes/access_points.py), `transit_assign.py --access-points`, [fullday_link_stations_ap.csv](fullday_link_stations_ap.csv), 2026-12-18).
  - **The change:** each tract's trips start and end at its block groups (2,738 points, about 3 a tract) instead of one point. Each point is placed and weighted by the workers and jobs in its blocks (LODES 2024). Rerouting the base day this way:
  - **Metro routes improve:** rank correlation 0.83 to 0.86 on the same 106 routes.
  - **The station pattern improves a little and ranks a little worse:** shape error 0.543 to 0.517, rank correlation 0.75 to 0.71 (SeaTac left out).
  - **Downtown and the Eastside sort out better:**
    - Symphony goes from 174% to 139%, Pioneer Square from 66% to 102%, BelRed from 16% to 100%, Spring District from 200% to 90%.
    - Others overshoot instead: SODO goes from 143% to 19%, Stadium from 59% to 176%.
  - **The main misses stay:**
    - Lynnwood (220%), Mercer Island (274%) and South Bellevue (162%) are still bus transfers.
    - University of Washington is still 26%: it gets almost no walk-up riders, because the nearest points are 0.8 to 1.1 km away and students aren't in LODES.
    - Capitol Hill to Northgate is still 54%.
  - About 1% of trips can't be routed: their point has no stop within the 1.2 km walk.
  - **The base model still uses tract points.** The access points are an option, and the mode choice's transit times are still from tract points.
- **Jurisdiction dummies: transit use outside Seattle is lower than the model predicts** ([jurisdictions.py](jurisdictions.py), [tract_jurisdictions.csv](tract_jurisdictions.csv), [jurisdiction_fit.py](jurisdiction_fit.py), [jurisdiction_fit.csv](jurisdiction_fit.csv), [jurisdiction_fit_summary.csv](jurisdiction_fit_summary.csv), 2026-12-18).
  - **The setup:** each tract is assigned to the city holding most of its workers and jobs, or to its county's unincorporated area. Cities with fewer than 8 tracts are pooled by county, giving 26 groups with Seattle as the base. A dummy for each other group entered the commute model (home tract, stage 2) and the non-commute model (origin tract). Those with |z| of 1.96 or more were kept and the models refitted.
  - **Commute:**
    - All 25 dummies are negative, from −0.40 (Bellevue, Redmond, Tacoma) to −0.97 (Edmonds, unincorporated Snohomish).
    - The standard errors are scaled for overdispersion: tract shares vary 52 times more than a binomial of their worker counts allows. On that basis, 20 dummies are kept.
    - On the third of tracts held out of the fit, the error in tract transit share falls from 5.25 to 5.04 points, and the correlation rises from 0.83 to 0.85.
  - **Non-commute:**
    - All 25 are negative, and 15 are kept. The kept set includes Lynnwood (−1.36), unincorporated Snohomish (−1.42) and smaller Snohomish cities (−2.08).
    - Held-out log-likelihood per trip improves only slightly, from −0.1962 to −0.1953.
    - Several kept dummies rest on very few transit trips. Edmonds has 2, University Place 3, smaller Snohomish cities 5 and smaller Pierce cities 6, so those estimates are fragile.
  - **What it means:**
    - Given travel times, density, income, household size and cars, people outside Seattle use transit less than the model predicts. That fits the overcount of suburban bus-to-rail transfers.
    - The dummies don't say why. Possible reasons include parking that is free and plentiful (not in the model), walking environments, and who chooses to live where.
    - Testing 25 dummies at 5% would flag about one by chance alone. The held-out improvement and the consistent sign are the stronger evidence.
  - **Carried into the full day as a variant** ([jurisdiction_variant.py](jurisdiction_variant.py); files ending `_j`, with the published files unchanged; [jurisdiction_variant_check.csv](jurisdiction_variant_check.csv)).
    - **The steps:**
      - The commute model by vehicle group was refitted with the 20 commute dummies at the home tract ([commute_by_vehicles_parameters_j.csv](commute_by_vehicles_parameters_j.csv)).
      - The non-commute mode model was refitted with the 15 non-commute dummies at the origin ([noncommute_mode_parameters_j.csv](noncommute_mode_parameters_j.csv)).
      - Attendance factors and part-of-day constants were recalibrated, so today's totals still match the 2023 survey.
      - The base day was rerun and routed.
    - **Results against the published model:**

      | | Published | With jurisdiction dummies |
      | --- | --- | --- |
      | Link station shape error (no SeaTac) | 0.543 | **0.496** |
      | Link station rank correlation (no SeaTac) | 0.75 | **0.77** |
      | Link weekday boardings | 122,700 | 122,700 |
      | Metro route rank correlation | 0.830 | 0.834 |
      | Metro total, model against counts | 1.28 | 1.32 |
      | Lynnwood, model against count | 2.26 | **1.73** |
      | South Bellevue | 1.67 | **1.41** |
      | Mercer Island | 2.79 | 2.78 |
      | Capitol Hill to Northgate | 0.53 | 0.56 |

    - **What changes:** fewer suburban transit trips, so less overcounting at Lynnwood and South Bellevue. The totals are held to the survey, so riders move toward Seattle and the 1 Line south. North of Northgate falls from 127% to 110%.
    - **What doesn't:** Mercer Island, the University of Washington, the airport and the shortfall from Capitol Hill to Northgate.
    - **Standard errors:** in the commute refit they come from the curvature of the likelihood, not scaled for overdispersion, so they are too small. The kept set came from jurisdiction_fit.py, where they were scaled.
    - **Adopted on 2026-12-18.**
      - The commute and non-commute mode parameters, the destination parameters, the calibration and the attendance factors were refitted, and the base day rerun and routed.
      - The Ballard Link full-day cases, benefits and social return, and the Link capacity scenarios, were rerun too.
      - The model before the terms is kept in the files ending `_before_jurisdictions`.
- **Station-type terms in route choice don't help** ([link_station_types.py](link_station_types.py), [link_station_fit.py](link_station_fit.py), [link_station_fit_grid.csv](link_station_fit_grid.csv), [link_station_fit_stations.csv](link_station_fit_stations.csv), 2026-12-18).
  - **The test:** stations were sorted by rules set in advance:
    - park-and-ride: a 2025 lot of 300 or more spaces within a 400 m walk (15 stations)
    - airport: SeaTac only
    - urban: the denser half of the rest by people and jobs per square kilometre (14 stations)
    - other: the rest (9 stations)

    A light rail boarding at an urban station then cost 0 to 6 minutes less, and at a park-and-ride station 0 to 12 minutes more: 36 pairs, each routed over the whole day. SeaTac was left out of every comparison.
  - **Result:**
    - The best pair (urban 1 minute less, park-and-ride no change) barely moves the fit. The shape error goes from 0.543 to 0.538, and the rank correlation falls from 0.75 to 0.73.
    - Each half of the stations, scored with the pair fitted on the other half, improves by under 2%.
    - Any park-and-ride penalty makes the fit worse. Metro's route ranking stays at 0.83 throughout.
  - **Why:** the errors belong to particular stations, not to types.
    - Among park-and-ride stations, Lynnwood (226%) and Mercer Island (279%) are too high, but Northgate (54%), Federal Way (27%) and Tukwila (53%) are too low.
    - Among urban stations, University of Washington (24%) and Chinatown-ID (26%) are too low, while Symphony (174%) and Bellevue Downtown (143%) are too high.
    - That points to how feeder buses meet the line at particular hubs, to particular trip generators (the university, King Street Station and the stadiums), and to tract-point geography splitting riders between neighbouring downtown stations.
  - **The base model is unchanged.**
- **Link stations against Sound Transit's forecasts** ([Ballard Link alternatives](../ballard-link-alternatives/README.md)). For the preferred Ballard line, the nine new stations rank like Sound Transit's 2046 forecasts, at about a quarter of their size (today's homes and jobs, no growth).

## A future year's homes and jobs (2026-12-20)

`landuse.py` lets the model run on 2046 homes and jobs instead of today's: `core.set_land_use("2046")` before `fullday.run`
(the Ballard Link analysis's `fullday_2046.py --land-use=2046` does this). Off by default; today's results are unchanged.
- **Growth:** PSRC's LUV-it forecast ([dataset](../../datasets/psrc-luv-it-land-use-forecast/README.md)), 2024 to 2046, added to
  each tract's people, jobs and households and rescaled to our regional totals.
- **What follows:** densities and jobs counts in both mode models, destinations of other trips, jobs reachable in the access
  measures, households and workers by vehicle group (each tract's shares kept), and commuting between tracts, scaled to the new
  homes and jobs by iterative proportional fitting (Fratar).
- **Car ownership:** a future network is compared with today's network on the same future homes and jobs, so only the network's
  effect on car ownership counts.
- **Result on today's network:** weekday transit trips 362,500 to 533,400 (+47%) for 26% more people: commutes grow 26% and
  other trips 29%, and the transit share rises from 6.2% to 6.8% (commutes) and 4.0% to 4.7% (other trips).
- **Not changed:** car travel times (no added congestion), car ownership shares beyond the network's effect, and the calibration
  constants. Commuting can't appear between tracts with no commuters today.

## Where this stands (2026-12-18)

**Status:** a working first version, calibrated to the PSRC 2023 survey, with jurisdiction terms adopted on 2026-12-18. It drives the Ballard Link full-day results and the Link capacity riders. Not reviewed by a member.

**Run order** (from the repository folder; times are rough, on a 16-thread computer, and "not timed" where we didn't measure):
1. `accessibility.py`: transit, car and walking access log-sums. Not timed.
2. `car_ownership.py`: the car-ownership model, with its ACS check. Not timed.
3. `jurisdictions.py`, then `jurisdiction_fit.py`: tract jurisdictions, and the dummy test that picks the kept terms. Several minutes.
4. `commute_by_vehicles.py`: the commute model's stage 2 by household vehicles, with the kept commute dummies. About 3 to 5 minutes.
5. `noncommute_mode.py`: under a minute.
6. `noncommute_trips.py`: trip rates and destination parameters. About 3 minutes.
7. `fullday.py --calibrate --check`. About 5 to 10 minutes:
   - calibration: commute attendance, then part-of-day constants
   - the base day
   - the survey check
   - routing each part of the day twice (quickest path, then waits and walks weighted)

   The weighted routing runs second and overwrites the `_fd_base_` ride loads and stop boardings in the transit map's `raw/`. Before the Link station checks, reroute the six parts of the day with quickest paths (as `fullday.route_check("base")` does).
8. Checks: `link_check.py` and `link_station_check.py` (seconds). `link_station_types.py` and `link_station_fit.py` (36 pairs, each routed over six parts of the day) take roughly 15 to 30 minutes; `induced.py` isn't timed.

**Inputs kept out of the repository** (each rebuilt by its dataset's or map's own script):
- **Transit timetables** (`puget-sound-tract-travel-times/raw/gtfs_*.zip`): that dataset's `fetch.py`. Downloading the feeds means accepting each agency's terms.
- **r5py car and transit times** (`puget-sound-tract-travel-times/raw/travel_times.csv`): that dataset's `compute.py`. It needs `pip install r5py` and Java 21, and took about 45 minutes on a 16-thread computer with 32 GB of memory.
- **Road network, congested car times and park-and-ride drive times** (`puget-sound-commute-road-volumes/raw/car_skims.npz`, `lot_skims.npz`, `external_delay.npz`): that map's `assign.py`, `background.py` and `equilibrium.py`.
- **LODES flows and block files** (`puget-sound-commute-flows-lodes/raw/`) and **ACS commute modes** (`puget-sound-tract-commute-modes/raw/`): their `fetch.py`. These are public domain.
- **CTPP tract-to-tract commute modes** (`ctpp-tract-to-tract-commute-modes/raw/`): its `fetch.py` with a member's own `CTPP_API_KEY` (never written into a file). Its terms are unread, so it isn't committed.
- **PSRC household travel survey** (`psrc-household-travel-survey/raw/`, about 126 MB, about 20 minutes): its `fetch.py`. **No licence is stated, so the microdata must never be committed.** The non-commute model's `raw/trips_estimation.csv` is built from it by `build_trips.py`.
- **PSRC park-and-ride lots** (`psrc-park-and-ride-lots/raw/`): its `fetch.py`. Licence TODO, so not committed.
- **Transit network skims:**
  - the morning skims (`transit_assign.py --skims --tag _alld`)
  - the six part-of-day skims (`--window ... --skims --tag _tp_<period>`; see the non-commute model's `build_trips.py`)
  - with `transit_assign.py` writing ride loads and stop boardings to the transit map's `raw/`

**Calibration choices:**
- Part-of-day constants, home-based or not, match the survey's 2023 weighted transit trips.
- Commute attendance factors match the survey's home-to-work trips (transit 0.567, car 0.622).
- Car ownership responds to access at the ACS-sized effect (0.27), with the survey's (1.07) as a high case.
- Destination log-sum weights are kept between 0 and 1.

**Known weaknesses:**
- **Link:** 73% of Sound Transit's October 2026 station boardings, rank 0.72. Too few at walk-up stations, UW (23%) and the airport (14%); too many at bus hubs (Lynnwood 173%, Mercer Island 278%).
- **Metro routes:** 132% of the total, with the busiest RapidRide lines 1.4 to 2.3 times their counts.
- **Routing:** single-path, quickest on the clock, with no transfer cost.
- **Trips left out:** short trips (under 1.5 miles), walking and cycling, tours, and airport and visitor trips.
- **Mode choice:** the commute model's boarding term is near zero; the non-commute one is borderline.
- **Fragile estimates:** several non-commute jurisdiction dummies rest on under 10 transit trips.

**Open TODOs:**
- A bus-to-rail transfer cost tested within the estimated bounds (0 to 3 minutes).
- Routing over several paths.
- Adopting the block-group access points, which would need skims from them and a refit.
- Airport and university trip markets.
- Growth to future years.
- A joint fit of the time weights across purposes.
- Overdispersion-scaled standard errors in `commute_by_vehicles.py`.

## Limitations

- **Trips over 1.5 miles between tracts only,** by car or transit. Short trips, walking, cycling and ride-hailing are left out, so the model has no walk-to-transit switch for short trips. It has about a fifth fewer non-commute transit trips than the survey's full count for that reason (272,600 against 348,000 weighted trips without a work end in 2023).
- **Car ownership's response to access is uncertain and partly self-selection** (see above). Even the high setting moves few households: 618 give up a vehicle with the preferred Ballard line. Their trips are a small part of any scenario's new riders.
- **Trips, not tours.** A stop on the way to or from work is a separate trip, and its mode is not tied to the commute's. Trips that are not home-based are spread over origins by jobs and population, which needed a large calibration.
- **One path per trip** in routing, which overloads fast frequent lines; the waits are timetable averages for each part of the day.
- **Today only.** 2024 jobs, ACS 2020-2024 households, the 2023 survey and January 2027 timetables; no growth.
- **The time weights are not fitted jointly** across commutes and other trips. Each mode model keeps its own (the commute model's from CTPP flows, the non-commute model's from survey trips). Joining them is possible with the same data.
- **Standard errors** for the refitted commute stage 2 come from the curvature of the likelihood with the pair weights held fixed, so they are too small.

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Households, persons and trips: vehicles, income, size, purposes, modes, times, tracts, weights | [PSRC household travel survey](../../datasets/psrc-household-travel-survey/README.md) | households.csv, trips.csv (raw, not committed) | 2026-12-13 | TODO |
| Households and commuters by vehicles available, by tract | [ACS B25044 and B08141](../../datasets/puget-sound-tract-vehicles-available/README.md) | vehicles_available.csv | 2026-12-18 | TODO |
| Commute mode-choice model and its pair weights | [Commute mode-choice model](../puget-sound-commute-mode-choice/README.md) | log_model_parameters.csv | 2026-12-17 | TODO |
| Non-commute trip sample and transit trips by part of the day | [Non-commute mode-choice model](../puget-sound-noncommute-mode-choice/README.md) | build_trips.py, raw/trips_estimation.csv | 2026-12-13 | TODO |
| Jobs and population by tract | [LODES 2024 tracts](../../datasets/puget-sound-commute-flows-lodes/README.md); [tract population](../../datasets/puget-sound-tract-population/README.md) | jobs_held_by_any_wa_resident; population, land_area_sq_km | 2026-12-09 | TODO |
| Metro weekday rides by route, fall 2024 | [King County Metro route ridership](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_ridership.csv, rides_fall_2024 | 2026-12-08 | TODO |
| Car ownership and mode choice as a structured (nested) logit | Train, K. (1980), "A structured logit model of auto ownership and mode choice", Review of Economic Studies 47(2), 357-370, https://doi.org/10.2307/2296997 | TODO page (not opened by our agent; bibliographic record seen) | 2026-12-18 | TODO |
| Activity-based model system linked by log-sums | Bowman, J. L. and Ben-Akiva, M. E. (2001), Transportation Research Part A 35(1), 1-28 | TODO page (not opened by our agent; bibliographic record seen) | 2026-12-18 | TODO |
| SoundCast's car-ownership model is a multinomial logit using mode-choice log-sums | PSRC, SoundCast mode choice, log-sum and auto ownership estimation report, https://psrc.org/media/2224 | TODO page (seen in a search summary only) | 2026-12-18 | TODO |
| Destination choice with a mode-choice log-sum; log-sum weight at most 1 | Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press | TODO page (not opened by our agent) | 2026-12-18 | TODO |
| Link average weekday boardings, April, May and August 2026 | [Sound Transit Link boardings dataset](../../datasets/sound-transit-link-boardings/README.md) | link_boardings_monthly.csv | 2026-12-18 | TODO |
| Link average weekday boardings by station, October 2026 | [Sound Transit Link boardings dataset](../../datasets/sound-transit-link-boardings/README.md) | station_boardings_monthly.csv | 2026-12-18 | TODO |
| Cars parked at park-and-ride lots near Lynnwood City Center, Mercer Island and South Bellevue stations, 2025 | [PSRC park-and-ride lots dataset](../../datasets/psrc-park-and-ride-lots/README.md) (raw/, not committed) | occupancy, data_year 2025 | 2026-12-18 | TODO |
