---
title: What driverless taxi rides cost now, what they could cost later, and what that depends on
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
# kind: applied (uses an established framework) | descriptive
kind: descriptive
code: [costs.py]
---

## Bottom line

- **Question:** What does a driverless taxi ride cost today, what might it cost later, and which assumptions decide that?
- **Riders today:** About what a human-driven ride costs, often more. Waymo's one published rate makes a 5-mile, 15-minute ride $22.39.
- **Companies today:** Unknown. Outside estimates run from under $1 to $16 a mile, because they count different things.
- **By 2035:** Most forecasts land around $1 to $1.30 a mile. That is far below a human-driven ride today, but still more than owning a car. ARK Invest's 25 cents is far below what the banks and consultants expect.
- **What matters most:** How many paid rides each car gives per day. In Morgan Stanley's figures, that matters much more than a cheaper car.
- **Prices may not follow costs.** In the same figures, the cost of a ride falls 58% by 2035 but the fare falls only 18%.
- **How sure we are:** High on published prices. Low on every cost and forecast.

## Finding

### What riders pay today

A 5-mile, 15-minute ride:

| Service | Cost | Basis |
| --- | --- | --- |
| Waymo, Las Vegas | $22.39 | Waymo's published rate: $9.49, plus $1.23 a mile and 45 cents a minute. Busy times cost more |
| Tesla, Austin | $10.00 | Reported in March 2026, not published by Tesla: $3.00 plus $1.40 a mile |
| Your own new car | About $4.30 | AAA, 2026: about 86 cents a mile, if you drive 15,000 miles a year |

Las Vegas is the only city where Waymo publishes a rate. Average Bay Area fares went up, not down, between two price studies: Waymo from $19.69 to $23.24. The [price comparisons](../driverless-taxi-landscape/README.md) cover other cities.

### What a mile costs to provide

![Chart: published estimates of cost or price per mile, now and later](estimates.png)

| Who | Now | Later | What to know |
| --- | --- | --- | --- |
| Morgan Stanley, Waymo | $1.43, then $1.36 | $0.99 in 2028 | Covers the car, cleaning, repairs, charging, staff, insurance and parking |
| Morgan Stanley, Tesla | $0.74 | Not found | Same list. Leaves out the safety monitors Tesla pays |
| Goldman Sachs, 2024 | $3.13 | Under $1 in 2030; $0.58 in 2040 | Leaves out company overhead and research |
| Goldman Sachs, 2026 | Not found | Under $1 by 2035 | For a company that builds and runs its own cars |
| McKinsey | $8.20 (for 2024) | $1.30 in 2035 | Assumes large fleets |
| Boston Consulting Group | $8 to $16 in a city's first years | $1.29 in 2035 | Assumes large fleets |
| ARK Invest | Not found | $0.25 "at scale" | A price, not a cost. ARK may own shares in the companies |
| Academic studies, 2018 to 2021 | | $0.29 to $6.01 | The two lowest cover service cost only. The two highest are fares that also cover a profit |

- **Why "now" differs so much:** Goldman's 2024 estimate jumps from $3.13 to $184 a mile once research and overhead are spread over the few miles driven then. What gets counted matters more than the car.
- **Forecasts may be slipping.** Goldman Sachs expected under $1 by 2030 when it wrote in 2024, and by 2035 when it wrote in 2026. The two may not measure exactly the same thing.

### The assumptions, and how they might change

| Assumption | Now | Later | Which way it could go |
| --- | --- | --- | --- |
| **Paid rides per car per day** | 8 (Morgan Stanley, for 2025) | 16 in 2035 | **The biggest lever.** Waymo's own totals suggest about 19 already, by our rough arithmetic. Quiet hours and new cities pull it down |
| **Miles driven empty** | 48% (Waymo in California, summer 2026) | Not forecast in what we read | **Not improving yet.** It was 41% in April 2026 and 49% in September |
| **Price of the car** | $120,000 | $72,000 in 2035 (Morgan Stanley) | Likely down as volume grows. Numbers for Waymo's Ojai already conflict: Morgan Stanley says $125,000, but its reported parts come to under $60,000 |
| **Wear on the car, per mile** | $0.35 | $0.14 in 2035 (Goldman Sachs) | Depends on how long cars last. One study assumes 400,000 miles |
| **Insurance per car, per year** | $14,900 | $4,700 in 2035 (Morgan Stanley) | Down if the safety record holds. One bad crash or a new state rule could reverse it |
| **Cars per remote worker** | 6 (Goldman Sachs) or 26 (Morgan Stanley) | 26 or 38 in 2035 | Waymo's figures suggest about 43 on duty already. A state could require more staff |
| **Cleaning** | Not stated | Every 40 rides (ETH Zurich) | Hard to automate. With no driver to tidy up, it becomes a major cost |
| **Profit per ride** | A loss | 30% to 50% of the fare kept (Goldman Sachs, 2035) | Competition decides whether savings reach riders |
| **Taxes and fees** | Not mentioned | Not mentioned | Local choices. See below |

### How much each one matters

To change these yourself, use the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md).

**More rides beat a cheaper car.** Morgan Stanley's yearly figures for one car, turned into dollars per ride:

| | Fare | Cost | Left over |
| --- | --- | --- | --- |
| 2025: 8 rides a day | $19.79 | $23.01 | Loses $3.22 |
| 2035: 16 rides a day, cheaper car and insurance | $16.20 | $9.64 | Keeps $6.56 |
| Only the lower yearly cost, still 8 rides a day | | $19.28 | |
| Only the extra rides, at today's yearly cost | | $11.51 | |

The last row is a little low, because more rides also mean more charging and cleaning. A 2021 peer-reviewed study agrees on the ranking: of the inputs it tested, how full the schedule is moved the fare most.

**Empty miles could double the cost.** An average California Waymo ride is 4.3 miles, with about as many empty miles behind it. The estimates rarely say whether they count those:

| Cost per mile | Cost of that ride if empty miles are already counted | If they are not | If they are not, but only 30% are empty |
| --- | --- | --- | --- |
| $1.36 (Waymo, 2026) | $5.78 | $11.09 | $8.26 |
| $0.99 (Waymo, 2028) | $4.21 | $8.07 | $6.01 |
| $0.25 (ARK, at scale) | $1.06 | $2.04 | $1.52 |

The 30% is our example, not a forecast.

### A rough timeline

- **Now to 2028:** Prices probably stay near human-driven fares. Companies are still adding cities, and new cities start with few rides per car.
- **2028 to 2030:** Cost could reach about $1 a mile if cheaper cars arrive on time and stay busy.
- **2035:** Most forecasts say about $1 to $1.30 a mile. Riders would pay more than that.
- **Below 50 cents:** This needs nearly everything to go right at once: long-lasting cheap cars, few empty miles, little staff and thin profits.

This is our reading of other people's forecasts. For our own, see the [cost forecast](../driverless-taxi-cost-forecast/README.md).

## Local fit

- **The driver is a bigger share of the cost here.** From January 1, 2027, a rideshare driver must be paid at least $19.25 for a 5-mile, 15-minute trip that starts in Seattle. That is before the app's share, taxes or tip. A driverless company pays none of it, so it has more room to undercut human drivers here than in places without a pay floor. We estimate the whole fare at about $30 before tip; see [Uber and Lyft in Seattle](../driverless-fleet-vs-ownership/README.md).
- **Costs here could be higher.** None of the estimates mentions hills, rain or snow, and a new city starts with few rides per car.
- **A fee on empty miles would matter but not decide the outcome.** At 15 cents on every mile driven, the average California ride would cost about $1.20 more. See [the fee options](../../questions/robotaxi-congestion-charge-and-shuttles/README.md).
- **Cheaper rides mean more traffic.** If costs do fall to $1 a mile or less, the case for a road fee gets stronger. See [the policy question](../../questions/autonomous-vehicle-policy/README.md).

## Limitations

- **No operator has published its cost per mile.** Every cost here is an outsider's estimate.
- **Several are secondhand.** We read Morgan Stanley, McKinsey and Boston Consulting Group on other pages. The Morgan Stanley figures for each car come from a summary on a cryptocurrency exchange's site, so check them against the report before relying on them.
- **Morgan Stanley's numbers don't all fit together.** Its yearly figures give about $23 a ride. Its cost per mile gives $6 to $11 for a typical California ride.
- **Some authors have a stake.** ARK invests in these companies, and McKinsey's figure comes to us through the industry's lobby group.
- **The academic studies predate real driverless service.**
- **Dollars are not adjusted for inflation,** and forecasts rarely say whether theirs are.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every cost estimate and assumption, Waymo's rate, the cost of owning a car, driver pay | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | estimates.csv, assumptions.csv, comparisons.csv, each row's `source_url` | 2026-12-28 | TODO |
| Bay Area averages, Tesla's Austin rate, Waymo's fleet, rides and remote helpers | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | figures.csv | 2026-12-28 | TODO |
| Trip length and empty miles in California | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-27 | TODO |
| How full the schedule is moves the fare most | Nunes and others, Environmental Research Letters 16 (2021) 094036: https://clje.law.harvard.edu/app/uploads/2021/08/Nunes_2021_Environ._Res._Lett._16_094036.pdf | Section 3.1 and table 1 | 2026-12-28 | TODO |
| Cleaning becomes a major cost without a driver | Becker and others, Transportation Research Part A 138 (2020), authors' copy: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB20SAVcostcomparisonsHenrikBeckeretal.pdf | Section 4.2.3 | 2026-12-28 | TODO |
| Waymo's Ojai: $38,000 base vehicle plus under $20,000 of driving hardware, before fitting; Morgan Stanley's $125,000 | The Next Web (secondary): https://thenextweb.com/news/waymo-ojai-robotaxi-geely-sixth-generation-fleet-cost | Paragraph on cost | 2026-12-28 | TODO |
