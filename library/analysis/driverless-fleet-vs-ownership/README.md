---
title: "Robotaxi fleets or self-driving cars of our own? What a mile costs each way, and how fast cars could change over"
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: "Cost-based comparison of transport options: full yearly cost of each, divided by the miles people travel"
framework_source: "Bösch, Becker, Becker and Axhausen, Cost-based analysis of autonomous mobility services, Transport Policy 64, 2018: https://ideas.repec.org/a/eee/trapol/v64y2018icp76-91.html"
code: [compare.mjs, chart.py]
---

## Bottom line

- **Question:** Do robotaxi companies run efficient fleets, or will people gradually swap their own cars for self-driving ones?
- **Answer so far:** Probably both, for different cars. Robotaxis can replace cars that are driven little. For cars driven a lot, owning stays cheaper, and self-driving versions would replace them slowly.
- **Are the fleets efficient?** They are busy, but not efficient. A Waymo carries riders about 4 to 5 hours a day. The average car is used about 1. But nearly half of Waymo's miles in California are empty.
- **How sure we are:** Medium that owning wins at high mileage. Low on the timing, because the first private sales we found were in December 2026.
- **Against Uber and Lyft:** A 4-mile Seattle ride costs about $25 before tip, by our estimate. Waymo's published rate would make it about $21. We put its cost to provide, without company overhead, near $10.
- **Against the bus and train:** For one adult, transit costs least at any distance. A $3 fare works out to about 41 cents a mile, or $1,296 a year with a monthly pass.

## Finding

### Fleets are busy, but not efficient

| | Waymo | Average US car |
| --- | --- | --- |
| Hours a day with someone aboard | 4 to 5 | About 1 |
| Miles a year | 52,000 | 11,300 |
| Share of miles empty | 49% in California, September 2026 | None: someone is driving |

- **Each car does a lot.** Counting only miles with a rider, one Waymo does the work of about 2.3 average cars.
- **It isn't improving steadily.** Between trips, a car waited 16 minutes in May 2026 and 24 in September. Empty miles rose from 41% to 49%.
- **Whether drivers do better is disputed.** A preprint from Lawrence Berkeley National Laboratory finds Waymo's empty share more than 50% above that of rideshare with drivers. But a drivers' union report puts Uber drivers in Washington at 55% empty in 2024, worse than Waymo.
- **The car costs a fleet more per mile.** Spread over its miles, Waymo's $125,000 car costs about 44 cents a mile. An average new car costs 37 cents. Waymo's drives about four times as far, but costs three times as much, and our model treats it as worthless after five years.
- **Demand sets a ceiling.** Puget Sound car trips peak from 5 to 6 p.m. A fleet big enough for that hour would average 46% of that load over the whole day.

### What Uber and Lyft cost in Seattle

No one publishes official fares, so this is our estimate. We take the least a driver must be paid in 2027 and assume the driver gets 65% of the fare, as Uber drivers did in 2024.

| Trip | Driver's legal minimum | Our estimate, before tip | A fare website's range for UberX | Waymo's Las Vegas rate |
| --- | --- | --- | --- | --- |
| 2 miles, 8 minutes | $9 | **$14** | $21 to $30 | $16 |
| 4.3 miles, 13 minutes | $17 | **$25** | | $21 |
| 5 miles, 16 minutes | $20 | **$31** | $30 to $43 | $23 |
| 10 miles, 25 minutes | $35 | **$54** | $47 to $68 | $33 |
| 11.5 miles, 24 minutes | $36 | **$56** | | $34 |

- **It fits other reported fares, at the low end.** Our 5-mile figure sits near the bottom of the website's range. A lender's study found $60 for 30 minutes; ours gives $59 for 10 miles in that time. Uber's sample Seattle fare is $33.20 with fees, for a trip of unstated length.
- **Drivers' own records:** Uber trips averaged $37.07 in 2024, over about 8 miles, or roughly $4.60 a mile. Our 35% comes from the same records, so this is not a separate check.
- **It looks too low for short trips.** The website's 2-mile price is at least 50% higher than ours.
- **Lyft may cost a little less.** The same website puts it at $27 to $34 for 5 miles.
- **The driver's share is the big gap.** On a 4.3-mile trip the driver must get about $17. That alone is more than our $10 cost for a whole Waymo ride.
- **Government fees are small.** They come to about $1.47 a trip.

### Riding wins only for cars driven little

![Chart: yearly cost of owning a car or a Tesla Cybercab, riding Uber or Lyft in Seattle, riding robotaxis, and taking the bus or train, by miles a year](own_or_ride.png)

Owning costs a lot up front and little per extra mile. Riding is the reverse. So the answer depends on how far the car goes.

| How you ride | Price or cost per mile | Cheaper than the average car below | US cars driven less than that | Their share of all miles |
| --- | --- | --- | --- | --- |
| Uber or Lyft in Seattle | $4.88 | 800 miles a year | 10% | Under 1% |
| Waymo's published fare | $2.98 | 1,300 | 15% | Under 1% |
| At cost, today | $1.56 | 2,800 | 25% | 2% |
| At cost, 2035, middle path | $1.14 | 4,100 | 33% | 3% |
| At cost, 2035, fast path | $0.64 | 9,300 | 59% | 15% |
| Bus or train, $3 fare, one rider | $0.41 | 21,600 | Over 87% | Not estimated |

- **"At cost" leaves out profit.** Real fares would be higher. On our slow path, costs rise to $1.65 by 2035.
- **Second cars go first.** In homes with two or more cars, half of the least-used ones go under 4,000 miles a year.
- **A new car is easier to give up.** Against a new car, riding at cost breaks even at about 6,100 miles today and 9,500 on the 2035 middle path.
- **Paid parking changes the answer.** At $100 a month, the 2035 middle-path figure rises from 4,100 to 5,400 miles. Seattle apartment buildings charge about $220, the middle of [26 we sampled](../../datasets/seattle-apartment-parking-prices/README.md); see [Seattle households](../seattle-household-car-choices/README.md).

### For one person, transit costs least

An adult pays $3.00 on Metro, ST Express and Link, with free transfers for two hours. The average local bus or train trip is 7.3 miles, so the fare comes to **41 cents a mile**.

- **A monthly pass is cheaper for regular riders.** At $108, it pays off above 36 rides a month. A full year costs $1,296, or about a third of the average car's fixed costs.
- **Families do the math differently.** Each adult pays, while a car costs the same however many ride. Two adults who always travel together break even with the average car at about 6,300 miles a year on single fares. Riders 18 and under are free.
- **The fare isn't the full cost.** In 2025, buses and trains here cost $2.21 to run for each mile a passenger rode, and fares covered 9%. That is close to our cost for a Waymo ride today: $1.56 a mile on an 11.5-mile trip and $2.23 on a 4.3-mile one. This is an average, so it doesn't say what one more rider costs. Neither figure is complete: transit's leaves out building the lines, and Waymo's leaves out company overhead.
- **Price isn't everything.** The average transit trip in the survey took 51 minutes for those 7.3 miles. Many car trips have no good bus or train.

### An owned self-driving car costs a little more than a new car

Tesla's Cybercab sells to invited private buyers for $29,990 plus $299 a month. At 15,000 miles a year we estimate **95 cents a mile**, against 86 for the average new car. The range is 62 cents to $1.12, mostly because nobody knows its resale value. See [each cost, line by line](../private-self-driving-car-cost/README.md).

- **Why people may want one:** 15,000 miles is about 510 hours of driving. If riding is 30% less of a burden than driving, that is worth about $3,000 a year. The car costs about $1,350 more.
- **It can't replace most cars yet.** It has two seats, runs only where Tesla allows, and may not carry paying riders. Tesla says owners' cars may join its taxi network around spring 2027.
- **Owners skip many fleet costs.** They clean the car themselves and need no depot. They also drive few empty miles, unless they send the car out alone.

### The swap would be slow

The US has 289 million vehicles and buys about 16 million new ones a year. Even if every new car drove itself, replacing them all would take 18 years.

| What-if: self-driving share of new cars | Share of all cars in 2035 | In 2045 |
| --- | --- | --- |
| Slow: 4% in 2035, 25% in 2045 | 1% | 10% |
| Middle: 20%, then 60% | 6% | 29% |
| Fast: 50%, then 100% | 14% | 57% |

- **Published forecasts:** the World Economic Forum expects about 4% of new cars in 2035, our slow case. Milliman, an actuarial firm, expects under 3% of US personal cars by then. A University of Texas simulation got 25% to 87% of vehicles by 2045.
- **Rideshare didn't end ownership.** After Uber and Lyft arrived, vehicles per person rose 0.7% in US urban areas. Drivers buying cars may explain part of that. A 2025 review of 34 studies found mixed results in developed countries.
- **Miles could shift faster than cars.** Goldman Sachs expects 3 million self-driving vehicles on US roads in 2035. That is 1% of vehicles. If each drove as much as a Waymo, it would be about 5% of miles.

### What it means for policy

- **Cover owned cars too.** When 43 Sacramento households were given chauffeurs to mimic owning a self-driving car, their miles rose 60%, about half of it empty. A fee on robotaxis alone would miss that. Our [policy proposal](../../questions/autonomous-vehicle-policy/README.md) ends in a fee on all driving at rush hour, which would not.
- **Don't plan on robotaxis emptying garages soon.** On these numbers, the likelier early change is homes going from two cars to one.
- **Watch parking rules.** Paid parking makes giving up a car more attractive; free parking does the opposite.

## Local fit

The framework compares full yearly costs, as Bösch and others (2018) did. They also found that many vehicles may stay private because each extra mile is cheap. We use US costs because AAA and the Bureau of Labor Statistics don't publish this for Seattle.

- **Second cars are common here.** 58% of homes in King, Pierce and Snohomish counties have two or more vehicles: 52% in King, 67% in the other two. 9% have none.
- **Gas, insurance and parking differ here.** Higher costs favor riding. [Local prices for all three, and car taxes,](../../datasets/seattle-car-costs/README.md) are used in our [Seattle household analysis](../seattle-household-car-choices/README.md), not here.
- **No robotaxi fare exists for Seattle.** We used Waymo's Las Vegas rate. Uber and Lyft fares are for Seattle.
- **Seattle's pay rules make drivers cost more here.** For the same 4.3-mile trip outside the city, the legal minimum implies about $18, not $25.
- **Seattle rides are short.** Half of the Uber, Lyft and taxi trips from Seattle in the 2023 and 2025 regional surveys were under 3.3 miles (123 trips).

## Limitations

- **Transit's cost per mile depends on trip length.** By survey year it runs from 38 cents (2023) to 45 cents (2025); bus-only trips come to 48 cents and train trips to 25. Counting each boarding as a separate trip, as federal data does, gives 5.5 miles, or 55 cents. All of these are below every paid ride in the table.
- **The transit and car lines use different trips.** Each uses its own average length: 7.3 miles by transit, 11.5 by car. At 11.5 miles, a $3 fare is 26 cents a mile. Sounder trains cost more, up to $5.75.
- **The Uber and Lyft fares rest on interested parties.** The 35% share comes from 347 drivers who gave their records to their union. Uber has called a later report by the union "unrepresentative", and its own figures come from a campaign against the pay rules. If companies kept 20%, a 4.3-mile ride would be about $21; at 42%, $29.
- **Those fares are a floor plus a share.** We assume drivers get the legal minimum. Busy times cost more, and tips, tolls and airport fees are extra. The 35% is for Uber; we apply it to Lyft too.
- **The $4.60 a mile mixes two groups of drivers.** The fare is from Seattle drivers, the trip length from drivers across Washington.
- **Trip length matters.** We used 11.5 miles, the average US car trip, and assumed each ride adds the same empty miles as Waymo's 4.3-mile rides do. At 4.3 miles, riding at cost runs about 40% more per mile, so it wins for even fewer cars.
- **The average car mixes sources.** Household spending comes to $6,415 a year per vehicle. We count fuel and AAA's repair rate as the per-mile part, 24 cents, and the rest as fixed. AAA's repair rate is for newer cars.
- **The Cybercab estimate is ours,** and it changed. We first put it at 85 cents a mile. [The line-by-line version](../private-self-driving-car-cost/README.md) explains why it is now 95.
- **Survey miles run high.** People report 13,900 miles a year. National totals suggest 11,300. More cars may be driven little than the table shows.
- **Waymo's hours are pieced together.** They use its 2025 average ride of 16 minutes. The high end divides its December 2026 rides by its whole US fleet. The low end uses the preprint's estimate of its California fleet.
- **Comfort, waiting, car seats, cargo and long trips are not priced.** Most favor owning. Not having to drive or park favors riding.
- **The sales shares are what-ifs.** We also assume no self-driving car is scrapped before 2045, which overstates their share a little.
- **Company and consultant forecasts are context,** not evidence.

To try your own numbers, use the "Own or ride" tab of the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md).

To rerun: `node library/analysis/driverless-fleet-vs-ownership/compare.mjs`, then `python library/analysis/driverless-fleet-vs-ownership/chart.py`. Tables: [yearly_cost.csv](yearly_cost.csv), [break_even.csv](break_even.csv), [seattle_rideshare.csv](seattle_rideshare.csv), [turnover.csv](turnover.csv).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Shared fleets may not be the most efficient option; many vehicles may stay private because of low variable costs | Bösch, Becker, Becker and Axhausen, Cost-based analysis of autonomous mobility services, Transport Policy 64 (2018): https://ideas.repec.org/a/eee/trapol/v64y2018icp76-91.html | Abstract only | 2026-12-28 | TODO |
| Costs of owning; vehicles, sales and miles; Cybercab price and limits; forecasts; chauffeur experiment; rideshare and ownership; vehicles per home here | [Dataset](../../datasets/car-ownership-facts/README.md) | facts.csv | 2026-12-28 | TODO |
| Yearly cost of a Cybercab | [Analysis](../private-self-driving-car-cost/README.md) | by_miles.csv | 2026-12-28 | TODO |
| Cars by miles a year; average trip and speed | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | share_by_annual_miles.csv, driving_speed.csv | 2026-12-28 | TODO |
| Empty miles and waiting time in California | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-28 | TODO |
| Waymo's fleet, weekly rides and weekly miles | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | figures.csv | 2026-12-28 | TODO |
| Uber and Lyft fares, driver pay, the company's share, fees and empty miles in Washington | [Dataset](../../datasets/seattle-rideshare-fares/README.md) | facts.csv | 2026-12-28 | TODO |
| Uber calls the drivers' union report "unrepresentative" | Seattle Red: https://seattlered.com/transportation/seattle-rideshare-cost-protest/4116895 | Uber's response | 2026-12-28 | TODO |
| Length of Uber, Lyft and taxi trips from Seattle | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | ride_hail_trips.csv | 2026-12-28 | TODO |
| Adult fares, passes and transfers | [Dataset](../../datasets/puget-sound-transit-fares-2025/README.md) | facts.csv | 2026-12-28 | TODO |
| Length of local bus and train trips | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | transit_trip_length.csv | 2026-12-28 | TODO |
| What transit costs to run, passenger miles and fares earned | [Dataset](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md) | fares_and_costs.csv, 2025, bus and train modes | 2026-12-28 | TODO |
| Waymo's published fare | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | comparisons.csv | 2026-12-28 | TODO |
| Cost of a robotaxi mile today and in 2035 | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) and [forecast](../driverless-taxi-cost-forecast/README.md) | model.js, forecast.js | 2026-12-28 | TODO |
| When car trips start in the Puget Sound region | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | car_trips_by_hour.csv | 2026-12-28 | TODO |
| An hour of personal travel is worth $19.40 | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | value_of_travel_time.csv | 2026-12-28 | TODO |
| Time in a private driverless car is about 30% less of a burden; this is disputed | [Policy question](../../questions/autonomous-vehicle-policy/README.md), citing Huda, Currie and Kamruzzaman (2023) | Its sources table | 2026-12-28 | TODO |
| 34 studies of rideshare and car ownership; mixed results in developed countries | Ridesourcing and vehicle ownership: a systematic review, Transport Reviews (2025): https://eprints.whiterose.ac.uk/id/eprint/229380/1/Ridesourcing%20and%20vehicle%20ownership%20%20a%20systematic%20review.pdf | Abstract; 31 articles and 3 reports | 2026-12-28 | TODO |
