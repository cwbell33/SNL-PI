---
title: "Driverless taxi cost calculator: change the assumptions and see the cost per mile and per ride"
type: visualization
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
data_file: app/model.js
script: [app/index.html, app/model.js, app/forecast.js, app/own.js, app/private.js, app/charge.js, verify.mjs]
units: dollars per ride, per mile driven and per mile with a rider; not adjusted for inflation
data_date: 2016 to 2026, by assumption; sources read December 28, 2026
---

## What it shows

A calculator for what a driverless taxi ride costs to provide. Change any of 16 assumptions and see the cost per ride, per mile driven and per mile with a rider, plus the fare needed.

- **Assumptions:** rides per day, empty miles, trip length, car price and life, insurance, remote staff, charging and repairs, cleaning, other costs, profit and government fees. Each has buttons for the values our sources give.
- **Results:** where the money goes, how the fare compares with other ways to make the trip (including Uber or Lyft in Seattle), and which assumption would help most if it got 20% better.
- **Forecast to 2035:** a second tab turns the settings into a yearly forecast, with slow, middle and fast paths you can change. The [forecast analysis](../../analysis/driverless-taxi-cost-forecast/README.md) explains the method and its limits.
- **Own or ride:** a third tab charts the yearly cost of owning a car or a Tesla Cybercab, Uber or Lyft in Seattle, robotaxis and transit, by miles a year. You can change your miles, trip length, number of adults, car costs, fares and the monthly pass. It shows the working for each line. Robotaxi costs follow the first two tabs. The [own-or-ride analysis](../../analysis/driverless-fleet-vs-ownership/README.md) explains the method and its limits.
- **Buy self-driving?:** a fourth tab compares a private self-driving car with a standard new car, line by line. Choose a Tesla Cybercab or a standard car with self-driving added, then low, middle or high costs, or type your own. The [private car analysis](../../analysis/private-self-driving-car-cost/README.md) has the sources.
- **Charge and buses:** a fifth tab projects what a charge per mile on robotaxis would raise each year in King, Pierce and Snohomish counties, and the bus service it would buy. Choose one of eight prices, a forecast path and bus costs, or try a bigger service. The [revenue analysis](../../analysis/robotaxi-charge-revenue/README.md) explains the method and its limits.
- **Safety or time?:** a sixth tab weighs the delay each price saves against the crashes it adds, on weekday mornings with robotaxis at 5% or 30% of car trips. Change how safe robotaxis are, what an hour or a death is worth, and whether to count trips given up. The [safety and delay analysis](../../analysis/robotaxi-safety-vs-delay/README.md) explains the method and its limits.
- **What it means:** a seventh tab is a short write-up: what Seattle households are likely to do, what isn't known, and the next steps toward policy recommendations. Its numbers are fixed and come from the [household analysis](../../analysis/seattle-household-car-choices/README.md).

Open `app/index.html` in a browser. It needs nothing else. The owner has a private copy online: https://claude.ai/artifact/NmEuS5THJ4UVNBXfdVgz3K (they can share it from that page).

**Four starting points:**

| Starting point | Cost per ride | Per mile driven | What it is |
| --- | --- | --- | --- |
| Waymo today, roughly | $9.58 | $1.16 | Waymo's own ride count and remote staffing, with outside estimates for the rest |
| Morgan Stanley, 2025 | $23.01 | $2.78 | Matches its yearly cost per car |
| Morgan Stanley, 2035 | $9.64 | $1.17 | Matches its forecast |
| Cheap car, very busy | $3.77 | $0.61 | A what-if. 30 rides a day, 30% empty miles and 10% profit are our guesses |

Even the last one is well above the 25 cents a mile that ARK Invest expects.

## How it works

It adds up a car's yearly costs and divides by its rides. Researchers use the same kind of bottom-up count (Becker and others, 2020).

- **Miles driven** = rides × trip length ÷ (1 − empty share).
- **The car** = price ÷ years in service. It is replaced at the age you set, or once it has driven the miles you set, if that comes first.
- **Remote staff** = yearly cost of one staffed post ÷ cars per worker.
- **Fare** = cost ÷ (1 − share kept as profit).

**Does it make sense?** The Waymo starting point gives $1.16 a mile, or $1.42 with the $200,000 Jaguar. Morgan Stanley's separate estimates are $1.36 and $1.43. That is a rough check, not proof: some inputs are Morgan Stanley's too.

## Limits

- **The starting values are the weak part.** Many are outside estimates, and some are secondhand. See the [dataset's limits](../../datasets/robotaxi-cost-estimates/README.md).
- **Left out:** company overhead and research, loan interest and building depots.
- **Each assumption moves alone.** In real life, more rides a day may mean lower fares or more empty driving.
- **Our own readings:**
  - Waymo's 19 rides a day divides its rides by its whole fleet.
  - The MIT study's $211,662 a year for remote oversight is read as one post staffed around the clock.
  - Five years of service comes from dividing Morgan Stanley's car price by its yearly wear.
- **"Everything else" in the Morgan Stanley starting points** is whatever is left of its yearly total. Our summary of that report does not break it down.
- **Charging, repairs, cleaning and parking are in 2016 dollars,** so they are probably low.
- **The Uber or Lyft fare is our estimate for Seattle,** before tip: the least the driver must be paid in 2027, divided by the 65% of the fare drivers got in 2024. It is probably too low for trips under about 3 miles. [How it compares with reported fares](../../analysis/driverless-fleet-vs-ownership/README.md).
- **Trip comparisons on the first tab assume 20 miles an hour.** The own-or-ride tab starts from the US average car trip: 11.45 miles at 29.2 miles an hour.
- **The own-or-ride tab rounds car costs,** so its totals can differ from the analysis tables by a few dollars.

**Check:** `node library/visualizations/driverless-taxi-cost-calculator/verify.mjs` compares the starting values with the datasets and the totals with Morgan Stanley's. It also checks the forecast's inputs, and the last five tabs against their analysis tables. All 790 checks passed on 2026-12-28.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Cost of owning a car, average car trip, and the check on the own-or-ride results | [Analysis](../../analysis/driverless-fleet-vs-ownership/README.md) | yearly_cost.csv and break_even.csv | 2026-12-28 | TODO |
| Charge and buses tab: every input and result | [Analysis](../../analysis/robotaxi-charge-revenue/README.md) | Data table; by_year.csv and by_size.csv | 2026-12-28 | TODO |
| Private self-driving car against a standard new car | [Analysis](../../analysis/private-self-driving-car-cost/README.md) | line_by_line.csv and by_miles.csv | 2026-12-28 | TODO |
| What Seattle households are likely to do, open questions and next steps | [Analysis](../../analysis/seattle-household-car-choices/README.md) | households.csv, transit_plus_rides.csv and tipping_points.csv | 2026-12-28 | TODO |
| Waymo is under 1% of trips in Phoenix and San Francisco | [Analysis](../../analysis/waymo-share-of-trips/README.md) | Bottom line | 2026-12-28 | TODO |
| Curb spaces by kind of home | [Dataset](../../datasets/seattle-curb-spaces-by-home/README.md) | by_home.csv, by_lot.csv and driveways.csv | 2026-12-28 | TODO |
| Houses against apartments; what a garage could be worth | [Analysis](../../analysis/seattle-household-car-choices/README.md) | by_home_type.csv and garage_option.csv | 2026-12-28 | TODO |
| Parking buttons; apartment parking by neighborhood | Datasets: [apartments](../../datasets/seattle-apartment-parking-prices/README.md) and [garages](../../datasets/seattle-car-costs/README.md) | summary.csv and garage_prices.csv | 2026-12-28 | TODO |
| "Use Seattle car costs" button: insurance, gas, car tabs and sales tax | [Analysis](../../analysis/seattle-household-car-choices/README.md) | seattle_extra.csv | 2026-12-28 | TODO |
| Transit fares and monthly pass | [Dataset](../../datasets/puget-sound-transit-fares-2025/README.md) | facts.csv | 2026-12-28 | TODO |
| Length of local bus and train trips | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | transit_trip_length.csv | 2026-12-28 | TODO |
| Seattle driver pay and the share of the fare Uber kept | [Dataset](../../datasets/seattle-rideshare-fares/README.md) | facts.csv | 2026-12-28 | TODO |
| Every assumption, the cost of owning a car, Waymo's rate | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | assumptions.csv and comparisons.csv, each row's `source_url` | 2026-12-28 | TODO |
| Waymo's rides, fleet and remote helpers; prices of the Jaguar, Ojai and Cybercab; Alphabet's loss | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | figures.csv | 2026-12-28 | TODO |
| Trip length and empty miles | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv, April and July to September 2026 | 2026-12-27 | TODO |
| Seattle's 70 cents a trip on rideshare | [Policy question](../../questions/autonomous-vehicle-policy/README.md) | Its sources table | 2026-12-27 | TODO |
| Learning rates, fleet forecast, Waymo's claims and growth (forecast tab) | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | improvement.csv | 2026-12-28 | TODO |
| Discounts for automated, electric and fleet cars; exchange rate and wages behind the overhead figure | Becker and others, Transportation Research Part A 138 (2020), authors' copy: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB20SAVcostcomparisonsHenrikBeckeretal.pdf | Tables A.5, A.6 and A.10 | 2026-12-28 | TODO |
