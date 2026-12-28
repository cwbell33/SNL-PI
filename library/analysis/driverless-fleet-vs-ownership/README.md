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

## Finding

### Fleets are busy, but not efficient

| | Waymo | Average US car |
| --- | --- | --- |
| Hours a day with someone aboard | 4 to 5 | About 1 |
| Miles a year | 52,000 | 11,300 |
| Share of miles empty | 49% in California, September 2026 | None: someone is driving |

- **Each car does a lot.** Counting only miles with a rider, one Waymo does the work of about 2.3 average cars.
- **It isn't improving steadily.** Between trips, a car waited 16 minutes in May 2026 and 24 in September. Empty miles rose from 41% to 49%.
- **It does worse than drivers do.** A preprint from Lawrence Berkeley National Laboratory finds Waymo's empty share more than 50% above that of rideshare with drivers.
- **The car costs a fleet more per mile.** Spread over its miles, Waymo's $125,000 car costs about 44 cents a mile. An average new car costs 37 cents. Waymo's drives about four times as far, but costs three times as much, and our model treats it as worthless after five years.
- **Demand sets a ceiling.** Puget Sound car trips peak from 5 to 6 p.m. A fleet big enough for that hour would average 46% of that load over the whole day.

### Riding wins only for cars driven little

![Chart: yearly cost of owning a car and of riding robotaxis, by miles a year](own_or_ride.png)

Owning costs a lot up front and little per extra mile. Riding is the reverse. So the answer depends on how far the car goes.

| A mile by robotaxi | Price or cost | Cheaper than the average car below | US cars driven less than that | Their share of all miles |
| --- | --- | --- | --- | --- |
| Waymo's published fare | $2.98 | 1,300 miles a year | 15% | Under 1% |
| At cost, today | $1.56 | 2,800 | 25% | 2% |
| At cost, 2035, middle path | $1.14 | 4,100 | 33% | 3% |
| At cost, 2035, fast path | $0.64 | 9,300 | 59% | 15% |

- **"At cost" leaves out profit.** Real fares would be higher. On our slow path, costs rise to $1.65 by 2035.
- **Second cars go first.** In homes with two or more cars, half of the least-used ones go under 4,000 miles a year.
- **A new car is easier to give up.** Against a new car, riding at cost breaks even at about 6,100 miles today and 9,500 on the 2035 middle path.
- **Paid parking changes the answer.** At $100 a month, the 2035 middle-path figure rises from 4,100 to 5,400 miles.

### An owned self-driving car costs about what a new car costs

Tesla's Cybercab sells to invited private buyers for $29,990 plus $299 a month. At 15,000 miles a year we estimate **85 cents a mile**. AAA puts the average new car at 86.

- **Why people may want one:** 15,000 miles is about 510 hours of driving. If riding is 30% less of a burden than driving, that is worth about $3,000 a year. The subscription costs $3,600.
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
- **Gas, insurance and parking differ here.** Higher costs favor riding. TODO: local figures for all three.
- **No robotaxi fare exists for Seattle.** We used Waymo's Las Vegas rate.

## Limitations

- **Trip length matters.** We used 11.5 miles, the average US car trip, and assumed each ride adds the same empty miles as Waymo's 4.3-mile rides do. At 4.3 miles, riding at cost runs about 40% more per mile, so it wins for even fewer cars.
- **The average car mixes sources.** Household spending comes to $6,415 a year per vehicle. We count fuel and AAA's repair rate as the per-mile part, 24 cents, and the rest as fixed. AAA's repair rate is for newer cars.
- **The Cybercab estimate is ours.** We applied AAA's rates for lost value, loan and taxes to its price, and AAA's average insurance. Nobody knows its resale value.
- **Survey miles run high.** People report 13,900 miles a year. National totals suggest 11,300. More cars may be driven little than the table shows.
- **Waymo's hours are pieced together.** They use its 2025 average ride of 16 minutes. The high end divides its December 2026 rides by its whole US fleet. The low end uses the preprint's estimate of its California fleet.
- **Comfort, waiting, car seats, cargo and long trips are not priced.** Most favor owning. Not having to drive or park favors riding.
- **The sales shares are what-ifs.** We also assume no self-driving car is scrapped before 2045, which overstates their share a little.
- **Company and consultant forecasts are context,** not evidence.

To rerun: `node library/analysis/driverless-fleet-vs-ownership/compare.mjs`, then `python library/analysis/driverless-fleet-vs-ownership/chart.py`. Tables: [yearly_cost.csv](yearly_cost.csv), [break_even.csv](break_even.csv), [turnover.csv](turnover.csv).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Shared fleets may not be the most efficient option; many vehicles may stay private because of low variable costs | Bösch, Becker, Becker and Axhausen, Cost-based analysis of autonomous mobility services, Transport Policy 64 (2018): https://ideas.repec.org/a/eee/trapol/v64y2018icp76-91.html | Abstract only | 2026-12-28 | TODO |
| Costs of owning; vehicles, sales and miles; Cybercab price and limits; forecasts; chauffeur experiment; rideshare and ownership; vehicles per home here | [Dataset](../../datasets/car-ownership-facts/README.md) | facts.csv | 2026-12-28 | TODO |
| Cars by miles a year; average trip and speed | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | share_by_annual_miles.csv, driving_speed.csv | 2026-12-28 | TODO |
| Empty miles and waiting time in California | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-28 | TODO |
| Waymo's fleet, weekly rides and weekly miles | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | figures.csv | 2026-12-28 | TODO |
| Waymo's published fare | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | comparisons.csv | 2026-12-28 | TODO |
| Cost of a robotaxi mile today and in 2035 | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) and [forecast](../driverless-taxi-cost-forecast/README.md) | model.js, forecast.js | 2026-12-28 | TODO |
| When car trips start in the Puget Sound region | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | car_trips_by_hour.csv | 2026-12-28 | TODO |
| An hour of personal travel is worth $19.40 | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | value_of_travel_time.csv | 2026-12-28 | TODO |
| Time in a private driverless car is about 30% less of a burden; this is disputed | [Policy question](../../questions/autonomous-vehicle-policy/README.md), citing Huda, Currie and Kamruzzaman (2023) | Its sources table | 2026-12-28 | TODO |
| 34 studies of rideshare and car ownership; mixed results in developed countries | Ridesourcing and vehicle ownership: a systematic review, Transport Reviews (2025): https://eprints.whiterose.ac.uk/id/eprint/229380/1/Ridesourcing%20and%20vehicle%20ownership%20%20a%20systematic%20review.pdf | Abstract; 31 articles and 3 reports | 2026-12-28 | TODO |
