---
title: "Is the time a robotaxi charge saves worth the safety it gives up?"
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
framework: Benefit-cost analysis of crashes and travel time, as the federal government does it for road projects
framework_source: USDOT, Benefit-Cost Analysis Guidance, 2025 Update, https://www.transportation.gov/sites/dot.gov/files/2024-11/Benefit%20Cost%20Analysis%20Guidance%202025%20Update%20%28Final%29.pdf
code: [traffic.mjs, weigh.py]
---

## Bottom line

- **Robotaxis' safety is worth far more than the delay they cause.** With robotaxis at 5% of car trips and no charge, weekday mornings would have about $94 million less in crash costs a year and $16 million more in delay.
- **A charge gives some of that safety back.** Fewer robotaxi rides clear the roads a little, and other people drive more. At every price we tested, the delay saved and the crash costs added are close to a tie.
- **A price of 10 to 25 cents comes out best** at 5% of car trips, once we also count trips people gain or give up. The proposal now uses it. Ceilings of 20 and 35 cents are nearly as good, so the exact number matters less than avoiding a high one. Raising it from 25 cents to $1 is worth $2 million more to travelers, but adds $9 million in crash costs. At 30% of trips, it is $20 million against $41 million.
- **On clear roads, the 10-cent minimum raises money but fixes no harm.** Each robotaxi mile there saves about 10 cents in crashes if the ride replaces driving.
- **How sure we are:** medium that safety is as large as the delay savings. Low on which side wins. It depends on whether robotaxis are safer on highways, which nobody independent has shown.

## Question

A charge on robotaxis reduces traffic. It also reduces rides in cars that seem to crash less. In dollars, which is bigger?

## Finding

All figures are for weekday mornings, 5 to 10 a.m., in King, Pierce and Snohomish counties, per year.

**1. Against no charge, delay saved and crash costs added are close to equal** when robotaxis are 5% of car trips.

| Price per mile | Delay saved | Crash costs added | Difference | All travelers' gain, less crashes |
| --- | --- | --- | --- | --- |
| Flat 10 cents | $10 million | $12 million | -$2 million | $13 million |
| Live, free to 25 cents | $17 million | $16 million | $0 | $17 million |
| Live, 10 to 20 cents | $15 million | $16 million | -$1 million | $17 million |
| **Live, 10 to 25 cents (the proposal)** | $18 million | $19 million | -$1 million | **$17 million** |
| Live, 10 to 35 cents | $22 million | $22 million | $0 | $16 million |
| Live, 10 to 50 cents | $26 million | $25 million | $1 million | $14 million |
| Live, free to $1 | $29 million | $26 million | $3 million | $10 million |
| Live, 10 cents to $1 | $30 million | $28 million | $3 million | $10 million |

The last column is the fuller test. It adds what people gain by traveling when they want, subtracts what robotaxi riders give up, and counts the charge as money returned to the public.

**2. When robotaxis are 30% of trips, delay matters more, and the lower ceilings still come out ahead** on the fuller test.

| Price per mile | Delay saved | Crash costs added | Difference | All travelers' gain, less crashes |
| --- | --- | --- | --- | --- |
| Flat 10 cents | $63 million | $47 million | $16 million | $85 million |
| Live, 10 to 20 cents | $94 million | $65 million | $28 million | $107 million |
| **Live, 10 to 25 cents (the proposal)** | $110 million | $75 million | $36 million | $115 million |
| Live, 10 to 35 cents | $130 million | $88 million | $42 million | **$117 million** |
| Live, 10 to 50 cents | $154 million | $102 million | $52 million | $113 million |
| Live, 10 cents to $1 | $182 million | $115 million | $66 million | $94 million |

**3. In people, not dollars.** With robotaxis at 5% of trips, compared with today:

| | Fatal crashes | Serious-injury crashes | Hours stuck in traffic |
| --- | --- | --- | --- |
| No charge | 3.3 fewer | 16 fewer | 0.8 million more |
| Live, 10 to 25 cents | 2.7 fewer | 13 fewer | 0.1 million fewer |
| Live, 10 cents to $1 | 2.3 fewer | 11 fewer | 0.8 million fewer |

So the proposal saves about 0.9 million hours a year against no charge, and gives up less than one avoided fatal crash and about three serious ones. A $1 ceiling saves about 1.6 million hours, and gives up about one and five. **The fatal figure is an assumption.** Waymo hasn't driven enough to measure deaths, so we use its record on injuries.

**4. Why a charge costs safety.** At 5%, the proposal cuts robotaxi driving by about 0.7 million miles a morning. Other drivers add 0.4 million. A mile driven by a person costs about 29 cents in crashes, and a robotaxi mile about 6.

**5. Empty miles eat about a fifth of the benefit.** A robotaxi drives 1.8 miles for each mile with a rider. If at least 37% of rides replace a person driving the same trip, robotaxis cut crash costs. If fewer do, they add to them.

**6. What could change the answer.** The proposal at 5% of trips, against no charge:

| If | Delay saved, less crash costs added | All travelers' gain, less crashes |
| --- | --- | --- |
| Our middle case | -$1 million | $17 million |
| Robotaxis are no safer than people on highways | $20 million | $38 million |
| Crash rates are at the less favorable end of the study's range | $6 million | $23 million |
| They are at the more favorable end | -$4 million | $13 million |
| Deaths are left out | $8 million | $26 million |
| Each car removed prevents every crash it would have been in | -$13 million | $5 million |
| An hour is worth twice as much | $18 million | $21 million |
| Everyone who drove before robotaxis goes back to driving | -$9 million | $8 million |

The charge is worth having on the fuller test in every case.

On the fuller test, the 25-cent ceiling beats $1 in every case at 5% but one: if robotaxis are no safer on highways, the two are about even. At 30%, $1 wins in that case.

**Try it:** the "Safety or time?" tab in our [calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) lets you change these assumptions.

## Data

| Input | Value | Where it comes from |
| --- | --- | --- |
| Local crashes, 2023 | 286 fatal, 1,414 serious, 54,476 others | [State crash portal](../../datasets/puget-sound-crashes-by-severity/README.md) |
| Cost of each crash | $12.9 million if fatal, down to $15,100 with no injury | [North Carolina's values](../../datasets/crash-costs-and-waymo-crash-rates/README.md), built on a federal method |
| Robotaxi crash rate | 81% lower for injuries, 63% lower for the rest | [Independent study of Waymo](../../datasets/crash-costs-and-waymo-crash-rates/README.md), city streets only |
| All driving, 2023 | 28.3 billion miles | [State report](../../datasets/puget-sound-vehicle-miles/README.md) |
| Value of an hour | $19.40 a person | [Federal figure](../../datasets/usdot-value-of-travel-time/README.md) |
| People per car | 1.3, and none in empty robotaxis | Our assumption |
| Weekday mornings a year | 250 | Our assumption |

## Method

1. `traffic.mjs` runs the small [traffic model](../../visualizations/driverless-car-scenario-app/README.md) for each price. It counts miles and delay for robotaxis and for everyone else. Robotaxis run empty for 45% of their miles.
2. `weigh.py` prices them. The crash cost of a mile is all local crash costs divided by all local miles, about 29 cents. Robotaxis get the study's lower rates, about 6 cents. Empty robotaxis' delay counts for nothing.
3. The fuller test uses the model's own measure of commuters' gain, plus other drivers' time.

## Local fit

Crashes, miles and traffic are local. The robotaxi crash rates are from Phoenix, San Francisco, Los Angeles and Austin. **We found no crash results for driverless service in Seattle's rain and hills.** In San Francisco, the closest match, Waymo had 35% fewer reported crashes, and about 76% fewer with injuries.

## Limitations

- **Highways are the biggest gap.** The study leaves them out, and California barred Waymo from them in November 2026. We assume the same safety gain there. If service stays on streets, the balance shifts toward the charge.
- **This is about Waymo.** Nothing here shows that Tesla or Zoox is as safe.
- **We use the average crash.** Rush-hour crashes are probably less deadly than late-night ones, which would shrink the safety side. Working the other way, minor crashes often go unreported, and taking one car off the road can prevent a crash that involves two.
- **Weekday mornings only.** At night and on weekends there is less delay to save and probably more drunk driving to prevent, so a charge then has a weaker case. We haven't modeled those hours.
- **Clearer roads are faster roads,** which can make crashes worse. We leave that out.
- **We leave out the good the money could do,** such as [more bus service](../robotaxi-charge-revenue/README.md), and pollution.
- **How riders respond to the price is uncertain.** See the [ramp-up test](../robotaxi-charge-ramp-up/README.md).

## How to rerun this

`node library/analysis/robotaxi-safety-vs-delay/traffic.mjs` takes about 75 seconds. Then `python library/analysis/robotaxi-safety-vs-delay/weigh.py` takes a second. Neither needs anything outside this repository.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Delay, crash costs and travelers' gain by price | This analysis | weighed.csv, tests.csv | 2026-12-28 | TODO |
| Crashes and hours against today | This analysis | against_today.csv | 2026-12-28 | TODO |
| 29 cents, 6 cents, 10 cents and 37% | This analysis | per_mile.csv | 2026-12-28 | TODO |
| Local crashes in 2023 | [Dataset](../../datasets/puget-sound-crashes-by-severity/README.md) | crashes.csv | 2026-12-28 | TODO |
| Crash costs; Waymo's crash rates, overall and by city | [Dataset](../../datasets/crash-costs-and-waymo-crash-rates/README.md) | crash_costs.csv; waymo_rates.csv. San Francisco injuries: the study's Table 4, 0.31 against 1.27 | 2026-12-28 | TODO |
| $19.40 an hour | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | Personal travel | 2026-12-28 | TODO |
| California barred Waymo from freeways in November 2026 | [Policy proposals](../../questions/autonomous-vehicle-policy/README.md) | Bottom line and its sources | 2026-12-28 | TODO |
