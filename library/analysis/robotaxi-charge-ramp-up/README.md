---
title: "How high should a live robotaxi charge start, so it doesn't sink robotaxis or transit?"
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
framework: Drivers choosing route, departure time and whether to drive on a congested road network (user equilibrium, Cook and Li 2025), with driverless cars represented as in Childress et al. (2015) and fees set at the delay each car causes others, as in Simoni et al. (2019)
framework_source: Childress, S. et al. (2015), Transportation Research Record 2493, 99-106, http://psrc.github.io/attachments/2014/TRB-2015-Automated-Vehicles-Rev2.pdf ; Simoni, M. et al. (2019), Transportation Research Part C 98, 167-185, https://arxiv.org/abs/1803.10872 ; Cook, C. and Li, P. (2025), working paper, https://www.cody-cook.com/papers/dynamic_tolling.pdf
code: [run.mjs]
---

## Bottom line

- **The proposal uses a live price of 10 to 25 cents a mile.** In our model that removes 62 to 71% of the rush-hour delay robotaxis add. It costs them 18 to 21% of their morning commutes.
- **A $1 top removes all of the added delay,** but costs 29 to 33% of commutes, the most of any price here. Once [crashes are counted](../robotaxi-safety-vs-delay/README.md), it comes out behind 25 cents.
- **A 50-cent top is close to $1.** With the 10-cent minimum it leaves delay about where it is today, and costs 25 to 28% of commutes.
- **A low top rate gives up no money.** At every size we tested, 25 cents raised more from morning commutes than $1 did, with or without a minimum.
- **A 10-cent minimum keeps the money.** A price that is free on clear roads averages about 11 cents a mile in rush hour and 5 cents just after it. Never going below 10 cents costs 3 to 5 more commutes in a hundred, and [raises far more over a full day](../robotaxi-charge-revenue/README.md).
- **Transit barely changes at these sizes.** With robotaxis at 10% of car trips or fewer, every case is within 130 of 80,100 morning riders. That is too small for the model to tell from zero.
- **Robotaxis can measure highways early, but not streets.** They need to be about 2% of traffic before they pass most slow streets often enough.
- **How sure we are:** medium that a low start gets most of the benefit. Low on the exact percentages, because robotaxi fares aren't in the model.

## Question

A member proposed a live charge on robotaxis only, priced from the speeds the cars themselves record. How high should it start, so that it doesn't kill robotaxi or transit ridership in the short run?

## Finding

Weekday mornings in King, Pierce and Snohomish counties. The price follows our [table by seconds lost per mile](../../questions/robotaxi-congestion-charge-and-shuttles/README.md), but stops at the top rate shown. All roads, empty miles included.

| Top rate per mile | Delay against today, robotaxis 2% of car trips | 5% | 10% | 30% | Robotaxi commutes lost |
| --- | --- | --- | --- | --- | --- |
| No charge | +3% | +8% | +15% | +47% | |
| Flat 10 cents, all hours and roads | +2% | +5% | +10% | +28% | 13 to 14% |
| Live, up to 25 cents | +1% | +3% | +5% | +15% | 15 to 16% |
| Live, up to 50 cents | 0% | +1% | +1% | +2% | 21 to 23% |
| Live, up to $1 | 0% | -1% | -2% | -5% | 25 to 28% |
| **Live, 10 to 25 cents (the proposal)** | **+1%** | **+2%** | **+5%** | **+14%** | **18 to 21%** |
| Live, 10 to 50 cents | 0% | 0% | 0% | +1% | 25 to 28% |
| Live, 10 cents to $1 | 0% | -1% | -2% | -7% | 29 to 33% |

**1. Live pricing beats a flat charge.** Going from a flat 10 cents to a live price of up to 25 cents loses about two more commutes in a hundred, and removes far more delay. The live price is free where traffic flows.

**2. "Lost" means fewer than without a charge.** It doesn't mean fewer than the year before. A growing service would still grow, more slowly.

**3. On a typical ride, 25 cents is small.** A 4.3-mile ride takes about 7.8 miles of driving, counting empty miles. If every mile cost the top rate, that adds $1.95 to a fare of about $21, or 9%. At 50 cents it is 19%, and at $1 it is 37%.

**4. Robotaxis can measure their own traffic, up to a point.** This is the share of 7 to 9 a.m. delay on roads that at least three robotaxis would pass every 15 minutes:

| Robotaxis as a share of traffic | Highways | Streets |
| --- | --- | --- |
| 0.25% | 84% | 0% |
| 0.5% | 97% | 14% |
| 1% | 100% | 51% |
| 2% | 100% | 93% |
| 5% | 100% | 100% |

Three passes is our choice, not a standard. It assumes robotaxis are spread like other cars. Real fleets bunch up in busy districts, so coverage would be better there and worse elsewhere.

## Data

No new data. The model's inputs are in the [scenario app](../../visualizations/driverless-car-scenario-app/README.md), which describes its sources.

## Method

`run.mjs` runs the app's small copy of our [traffic model](../autonomous-vehicle-congestion/README.md) for 32 cases, with the app's usual robotaxi settings: 45% of miles empty, and riding counted as 35% easier than driving. Results are in `top_price.csv`, `average_price.csv` (what robotaxis pay per mile driven, by time) and `readings.csv`.

Check against the full model: with robotaxis at 30% and a $1 top, the full model gives -5.2% delay and this one -5.4%. The full model has no runs with a lower top rate, so those rows are unchecked.

## Local fit

The model uses this region's commuters, roads and transit, and its fit to local traffic and trips is reported in the [full analysis](../autonomous-vehicle-congestion/README.md). Its response to a robotaxi charge can't be checked here, because no robotaxi carries paying riders in the region yet.

## Limitations

- **Fares aren't in the model.** Riders respond to the charge on top of a normal car commute. We don't know how much Seattle riders would cut back.
- **Morning commutes only.** They are longer than most robotaxi rides, so they pay more of the charge. Loss across all rides is probably smaller.
- **The no-charge case has no fees at all.** Today's rideshare charges add about 70 cents a ride in Seattle, so the flat 10 cents would cost fewer rides than shown when it replaces them.
- **Riders can't switch to Uber or Lyft in the model.** In life some would, which would lose more robotaxi rides and save less traffic.
- **Transit results are weak.** The app misses the full model by about 470 riders on average. Cheap fares could pull more riders off transit than shown.
- **Prices are assumed to be known and steady for each half hour.** Real ones would lag.

## How to rerun this

`node library/analysis/robotaxi-charge-ramp-up/run.mjs` takes about a minute and a half and needs nothing outside this repository.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Delay, commutes and payments by top rate | This analysis | top_price.csv | 2026-12-28 | TODO |
| Share of delay robotaxis would pass often enough to measure | This analysis | readings.csv | 2026-12-28 | TODO |
| 80,100 morning transit riders; the app's average miss | [Scenario app](../../visualizations/driverless-car-scenario-app/README.md) | "How close it is to the full model" | 2026-12-28 | TODO |
| -5.2% delay in the full model | [Traffic model](../autonomous-vehicle-congestion/README.md) | results.csv, taxi30_seconds_lost | 2026-12-28 | TODO |
| Fare of about $21 for a 4.3-mile ride | [Fleets or owned cars](../driverless-fleet-vs-ownership/README.md) | "What Uber and Lyft cost in Seattle"; Waymo's Las Vegas rate | 2026-12-28 | TODO |
| Today's charges of about 70 cents a ride | [Policy proposals](../../questions/autonomous-vehicle-policy/README.md) | "Why 10 cents" | 2026-12-28 | TODO |
