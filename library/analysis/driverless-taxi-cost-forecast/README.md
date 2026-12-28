---
title: "What a driverless taxi could cost to run by 2035: three what-if paths, and what each one depends on"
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
kind: applied
framework: "Learning curves (Wright's law): a cost falls by a fixed percent each time total output doubles"
framework_source: "Nagy, Farmer, Bui and Trancik, Statistical Basis for Predicting Technological Progress, PLoS ONE 8(2), 2013: https://pmc.ncbi.nlm.nih.gov/articles/PMC3585312/"
code: [forecast.mjs, chart.py]
---

## Bottom line

- **Question:** How far could the cost of a driverless taxi fall by 2035, and is that down to scale, technology or experience?
- **Answer so far:** From about $1.16 per mile driven today to $0.88 in our middle path. The slow path rises to $1.22 and the fast path falls to $0.50.
- **What can improve:** 11 of the calculator's 16 assumptions. Four depend mostly on scale, three on technology and four on operating experience. The other five depend on riders, wages, competition or lawmakers.
- **The catch:** The two that scale should help most, rides per car and empty miles, have not improved as Waymo grew.
- **How sure we are:** Low. Only two of the improvement rates are measured, and one of those could be chance.

## Finding

![Chart: cost per mile driven, 2026 to 2035, on three paths](forecast.png)

| Path | 2026 | 2030 | 2035 | A 4.3-mile ride in 2035 |
| --- | --- | --- | --- | --- |
| Slow | $1.16 | $1.18 | $1.22 | $10.25 |
| Middle | $1.16 | $0.99 | $0.88 | $6.75 |
| Fast | $1.16 | $0.73 | $0.50 | $3.68 |

Costs are per mile driven, empty miles included, in today's dollars. A ride costs $9.58 to provide now. Every year is in [forecast.csv](forecast.csv). You can change the paths in the [calculator's forecast tab](../../visualizations/driverless-taxi-cost-calculator/README.md).

**Published forecasts are near the middle and slow paths:** $0.99 in 2028 (Morgan Stanley), under $1 in 2035 (Goldman Sachs), and about $1.30 in 2035 (McKinsey and Boston Consulting Group). They count costs differently, so this is a loose comparison.

### Which assumptions can improve

The sorting is our judgment.

| Assumption | Mostly depends on | Evidence so far |
| --- | --- | --- |
| Rides per car per day | Scale | **No gain.** About 24 in May 2025, 19 to 23 in March 2026, 19 in December 2026 |
| Empty miles | Scale | **No gain.** 44% in July 2025, 41% in April 2026, 49% in September 2026 |
| Price of the car | Scale | Measured on other cars: 7% cheaper per doubling for hybrids, 23% for electric cars |
| Parking, depots, everything else | Scale | None found |
| Years before replacement | Technology | None found |
| Miles before it wears out | Technology | None found. One study assumes 400,000 |
| Charging, repairs, battery | Technology | None found for taxis |
| Insurance | Experience | Waymo's claims per mile fell about 10% per doubling of miles, but this could be chance |
| Cars per remote worker | Experience | One count only: about 43 |
| Rides between cleanings | Experience | None found |
| Price of one cleaning | Experience | None found. Wages push the other way |
| Trip length, cost of a remote post, profit, two government fees | None of the three | Riders, wages, competition, lawmakers |

- **Rides and empty miles:** a peer-reviewed simulation says scale should help. When trips doubled, the empty share fell from 10.7% to 7.3%, and trips per car rose a little, from 35.9 to 37.1. Waymo's record doesn't show it yet. One possible reason is that it spent 2026 entering new cities, where cars start out less busy. We have not tested that.
- **Insurance:** in Waymo's first 25.3 million miles, Swiss Re counted seven property damage claims and two injury claims. In the next 195.4 million it counted 38 and 10. If nothing had changed, a gap at least this big would still turn up about 25% of the time for damage and 41% for injuries. Swiss Re also warns that newer cities may differ.

### What moves the answer

Change in the cost of a 2035 ride if only one thing moved:

| | Slow | Middle | Fast |
| --- | --- | --- | --- |
| Cheaper car | $0.69 less | $1.47 less | $2.04 less |
| Cheaper insurance | None | $1.10 less | $1.52 less |
| Rides per day | $1.47 more | None | $1.64 less |
| Longer-lasting cars | None | None | $1.02 less |
| Cheaper depots, charging, cleaning | None | None | $0.88 less |
| More cars per remote worker | None | $0.17 less | $0.35 less |
| Empty miles | $0.02 more | $0.09 less | $0.15 less |

These overlap, so they don't add up. Changing one thing in the middle path:

| Middle path, but | Per mile driven in 2035 | Per ride |
| --- | --- | --- |
| As is | $0.88 | $6.75 |
| 24 rides a day, as in May 2025 | $0.74 | $5.66 |
| 16 rides a day, as Morgan Stanley expects | $1.01 | $7.73 |
| Insurance never gets cheaper | $1.02 | $7.84 |
| Only a fifth as many cars (70,000) | $0.98 | $7.49 |
| 30% of miles empty | $1.07 | $6.54 |

**Watch the last row.** Fewer empty miles make each ride cheaper but each mile driven look dearer, because fixed costs spread over fewer miles. Compare rides, not just miles.

## How it works

1. **Start** from the calculator's "Waymo today" settings.
2. **Grow the fleet** by the same percent each year, from about 8,000 US driverless taxis now. That is Waymo's 7,000 plus our allowance of 1,000 for others.
3. **Lower costs with each doubling.** Car, remote staff and depot costs follow the fleet. Insurance follows total miles, starting from Waymo's 420 million.
4. **Only the added cost of the car learns.** The $38,000 base car stays put, since it is already mass-produced. The other $87,000 falls.
5. **Rides, empty miles and car life** move in a straight line to a 2035 value.

| Setting | Slow | Middle | Fast | Where from |
| --- | --- | --- | --- | --- |
| US fleet in 2035 | 175,000 | 350,000 | 700,000 | Boston Consulting Group; half and double are ours |
| Added car cost, drop per doubling | 7% | 15% | 23% | Hybrids; midpoint; electric cars |
| Insurance, drop per doubling | 0% | 10% | 15% | No gain; Waymo's claims; our guess |
| Remote staff, drop per doubling | 0% | 5% | 10% | Our guess |
| Depots, charging, cleaning, drop per doubling | 0% | 0% | 5% | Our guess. Starting values already assume a mature service |
| Rides per day in 2035 | 16 | 19 | 24 | Morgan Stanley; Waymo now; Waymo, May 2025 |
| Empty miles in 2035 | 49% | 44% | 41% | Waymo in California: worst month, 15-month average, best month |
| Years a car lasts in 2035 | 5 | 5 | 7, or 400,000 miles | Morgan Stanley, implied; our guess, capped by a UC Davis study |

**Why learning curves?** A study of 62 technologies compared six rules for predicting costs, and this one forecast best, though only narrowly. Its errors still grow the further out you look.

**Rebuild:** `node library/analysis/driverless-taxi-cost-forecast/forecast.mjs`, then `python library/analysis/driverless-taxi-cost-forecast/chart.py`.

## Local fit

- **Nothing here is measured in Seattle.** Hills, rain and a new market could mean fewer rides per car and higher costs at first.
- **Timing for policy:** in the middle path, a ride costs about 30% less to provide by 2035. If fares follow, expect more trips, which strengthens the case for a [road fee](../../questions/robotaxi-congestion-charge-and-shuttles/README.md) before then.
- **Two of the 16 are government fees.** Neither gets better or worse with scale. They are choices.
- **Seattle could ask for evidence.** Rides per car, empty miles and remote staffing decide much of this forecast. California already requires monthly trip and mileage reports.

## Limitations

- **These are what-ifs, not odds.** The slow and fast paths are not limits.
- **The rates are borrowed.** The two car studies measured prices of ordinary cars, not the sensors and computers on a robotaxi. We found no measured rate for those.
- **One learner.** The forecast treats the whole US industry as one company that shares everything. Separate companies would learn more slowly. The "fifth as many cars" row gives a feel for that.
- **Claims are not premiums.** We assume insurance falls as fast as claims. Insurers may not agree, and one bad crash could reverse it.
- **It can't be tested against the past.** No company has published its costs, so there is no record to check the method on.
- **Same gaps as the calculator:** no company overhead, research, interest or depot construction, and [starting values](../../visualizations/driverless-taxi-cost-calculator/README.md) that are mostly outside estimates.
- **Costs, not fares.** Competition decides what riders pay.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Learning rates, Waymo's claims, fleet, rides and miles, the simulation, the fleet forecast, the base car | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | improvement.csv, each row's `source_url` | 2026-12-28 | TODO |
| Published cost forecasts; Morgan Stanley's 16 rides a day; 400,000 miles | [Dataset](../../datasets/robotaxi-cost-estimates/README.md) | estimates.csv, assumptions.csv | 2026-12-28 | TODO |
| Empty miles by month; California requires the reports | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-27 | TODO |
| Today's settings | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) | "Waymo today, roughly" | 2026-12-28 | TODO |
| Wright's law forecast best of six rules on 62 technologies; errors grow with time | Nagy and others, PLoS ONE 8(2), 2013: https://pmc.ncbi.nlm.nih.gov/articles/PMC3585312/ | Abstract | 2026-12-28 | TODO |
| Newer cities may have different claim rates | Swiss Re (2026; done with Waymo): https://www.swissre.com/dam/jcr:4383f392-74c4-4aea-930e-2b452fb5ccfd/Waymo%20Driver_Brochure.pdf | Page 26 | 2026-12-28 | TODO |
