---
title: "What would a charge on robotaxis raise, and how much bus service would it buy?"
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
kind: descriptive
code: [run.mjs]
---

## Bottom line

- **Little at first.** On our middle forecast, the charge raises about $4 million in 2030 and $34 million in 2035. That would buy about 118,000 bus hours in 2035, or 3.4% more than King County Metro runs today.
- **The number of robotaxis decides nearly everything.** The slow path raises $16 million in 2035. The fast path raises $93 million.
- **The 10-cent minimum matters most.** On the fast path in 2035, a live price from 10 cents to $1 raises about $93 million. One that is free on clear roads, up to 25 cents, raises $31 million.
- **The $1 maximum is for traffic, not money.** It raises about the same as a 25-cent or 50-cent maximum. It clears all the delay robotaxis add, and costs them about a third of their morning commutes.
- **How sure we are:** low on any dollar figure. Medium that a minimum price matters more to revenue than the top price does.

## Question

If robotaxis paid by the mile, how much would that raise each year in King, Pierce and Snohomish counties, and what bus service would it pay for?

## Finding

**1. By year, our proposal.** A flat 10 cents until robotaxis are 2% of all driving, then a live price from 10 cents to $1.

| Year | Middle path: robotaxis here | Raised | Bus hours | Fast path: robotaxis here | Raised | Bus hours |
| --- | --- | --- | --- | --- | --- | --- |
| 2028 | 130 | $0.6 million | 2,000 | 150 | $0.8 million | 3,000 |
| 2030 | 900 | $4 million | 15,000 | 1,200 | $6 million | 22,000 |
| 2032 | 2,100 | $10 million | 34,000 | 3,300 | $18 million | 62,000 |
| 2034 | 4,800 | $23 million | 78,000 | 8,900 | $49 million | 170,000 |
| 2035 | 7,400 | $34 million | 118,000 | 14,700 | $93 million | 323,000 |

On the fast path, the live price starts in 2035. On the middle path, robotaxis are only 1.4% of driving by 2035, so it never starts.

**2. By price, if robotaxis were 5% of all driving.** That would take about 27,000 of them on the middle path's 2035 settings.

| Price per mile | Raised a year | Bus hours | More Metro service | Rush-hour delay | Robotaxi commutes lost |
| --- | --- | --- | --- | --- | --- |
| No charge | $0 | 0 | | +4.4% | |
| Flat 10 cents | $123 million | 426,000 | 12% | +3.0% | 14% |
| Live, free to 25 cents | $48 million | 165,000 | 5% | +1.7% | 16% |
| Live, free to 50 cents | $52 million | 178,000 | 5% | +0.5% | 23% |
| Live, free to $1 | $51 million | 175,000 | 5% | -0.2% | 28% |
| Live, 10 to 25 cents | $137 million | 472,000 | 14% | +1.5% | 21% |
| Live, 10 to 50 cents | $142 million | 492,000 | 14% | +0.3% | 28% |
| **Live, 10 cents to $1 (the proposal)** | **$141 million** | **488,000** | **14%** | **-0.4%** | **33%** |

**3. In buses.** The $34 million would keep 20 buses on the road 16 hours a day, every day. That means buying about 24. Put another way, it is about twice what Route 8 uses.

**4. What moves the middle path's 2035 figure.** From [what_matters.csv](what_matters.csv):

| Change | Raised in 2035 | Bus hours |
| --- | --- | --- |
| As proposed | $34 million | 118,000 |
| Slow path | $16 million | 54,000 |
| Twice our share of US robotaxis | $78 million | 269,000 |
| Live price from the start, free to 25 cents | $13 million | 45,000 |
| Live from the start, 10 cents to $1 | $39 million | 135,000 |
| Collecting it costs 25%, not 10% | $28 million | 98,000 |
| Bus hours at $196, not $268 | $34 million | 157,000 |

## Data

| Input | Value | Where it comes from |
| --- | --- | --- |
| US robotaxis by 2035 | 175,000, 350,000 or 700,000 | [Our cost forecast](../driverless-taxi-cost-forecast/README.md). The middle one is Boston Consulting Group's. The others are half and double |
| Miles per robotaxi | About 53,000 a year in 2035 on the middle path | The same forecast |
| This area's share | 2.1%, after three years of growth | [Its share of people](../../datasets/us-metro-populations-2025/README.md) in metros over a million. Using that is our assumption |
| First paid rides | 2028 | Our guess. State law doesn't allow them yet |
| All driving here | 28.3 billion miles in 2023 | [State report](../../datasets/puget-sound-vehicle-miles/README.md). We hold it flat |
| When robotaxis drive | 24% in weekday rush hours, 28% in the rest of the weekday, 48% nights and weekends | [Chicago's Uber and Lyft trips](../../datasets/chicago-pooled-rides/README.md) |
| Average price by time of day | 19 cents in rush hour, 12 cents midday and 10 cents at other times, for a live price from 10 cents to $1 | [Ramp-up test](../robotaxi-charge-ramp-up/README.md), average_price.csv |
| Cost of collecting it | 10% | Our guess |
| A bus hour | $268, plus $21 to buy the bus | [Metro's 2025 average](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md). A $1.25 million bus, 20% spares, 12 years, 16 hours a day. All but the price are our assumptions |

## Method

Robotaxis here × miles per car × average price, less the cost of collecting it, divided by the cost of a bus hour. Rush-hour miles are cut by the share of commutes the model says each price would lose.

The arithmetic is in the calculator's [charge.js](../../visualizations/driverless-taxi-cost-calculator/app/charge.js), so the "Charge and buses" tab and these tables always match. Change anything there.

**A check:** at 5% of car trips, the traffic model itself collects about $28 million a year from morning commutes under a price that is free to 25 cents. Two rush hours would be about $55 million. This method gives $56 million for them, before collection costs, plus $37 million for midday, which the traffic model doesn't cover.

## Limitations

- **Live prices are only modeled for weekday mornings.** We assume the afternoon rush is the same, midday is like 9 to 10 a.m., and nights and weekends are clear. Real evenings and weekends have traffic, so a live price would raise more than shown.
- **The model's commutes are long.** Lost rides are probably overstated for short trips.
- **Chicago's hours may not be ours.** They also leave out miles driven empty.
- **2% of driving is measured across three counties.** Robotaxis would cluster in Seattle, where they could pass 2% years sooner.
- **Buses cost more than this.** Bus bases, chargers and hiring are left out. On the other side, Metro's 2025 budget added service at about $196 an hour, below its average.
- **The money may be locked.** A bill filed for 2027 would limit charges on highway miles to highway purposes. See [is it legal?](../../questions/robotaxi-congestion-charge-and-shuttles/README.md)
- **We ignore fees lost** when robotaxi rides replace Uber and Lyft rides that pay Seattle's 70 cents.

## How to rerun this

`node library/analysis/robotaxi-charge-revenue/run.mjs` takes seconds.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Money and bus hours by year, price and assumption | This analysis | by_year.csv, by_size.csv and what_matters.csv | 2026-12-28 | TODO |
| Average prices, delay and lost commutes | [Ramp-up test](../robotaxi-charge-ramp-up/README.md) | average_price.csv and top_price.csv | 2026-12-28 | TODO |
| US fleet and miles per car | [Cost forecast](../driverless-taxi-cost-forecast/README.md) | forecast.csv | 2026-12-28 | TODO |
| 28.3 billion miles a year | [Dataset](../../datasets/puget-sound-vehicle-miles/README.md) | county_miles.csv | 2026-12-28 | TODO |
| 2.1% of people in big metros | [Dataset](../../datasets/us-metro-populations-2025/README.md) | metros.csv | 2026-12-28 | TODO |
| Rides by hour | [Dataset](../../datasets/chicago-pooled-rides/README.md) | by_hour.csv | 2026-12-28 | TODO |
| $268 a bus hour, 3.49 million hours and 25.6 riders an hour at Metro in 2025 | [Dataset](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md) | fares_and_costs.csv, bus and trolleybus rows | 2026-12-28 | TODO |
| Route 8 used 155 bus hours a weekday in fall 2024 | [Dataset](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_ridership.csv | 2026-12-28 | TODO |
| $111 million for 89 battery buses, or $1.25 million each | King County Metro, March 2024: https://kingcountymetro.blog/2024/03/14/king-county-metro-green-lights-contract-for-89-new-battery-electric-buses-growing-its-zero-emission-fleet/ | First paragraphs. The average is ours | 2026-12-28 | TODO |
| $33 million to add 168,500 bus hours in 2025, or $196 each | Metro Magazine (secondary): https://www.metro-magazine.com/news/executive-constantines-2025-budget-approved | "Increasing transit services". It also names some paratransit and van services. The average is ours | 2026-12-28 | TODO |
