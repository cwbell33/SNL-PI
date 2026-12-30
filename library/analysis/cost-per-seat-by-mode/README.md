---
title: "What does it cost to run one seat, by car, robotaxi, van, bus and train?"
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
code: [seats.py, chart.py]
---

## Bottom line

- **Seats are cheapest where a rider does the driving:** about 8 cents a mile in a private car and 17 cents in a Metro vanpool.
- **The main buses and trains run 38 to 60 cents a seat-mile.** ST Express and Sounder are at 38 cents, Link at 45 and Metro buses at 60.
- **A robotaxi seat lands in the same range or above,** at 35 to 86 cents, depending on whose estimate you use.
- **Going driverless helps buses most.** It could cut a Metro seat from 60 to 43 cents and an ST Express seat from 38 to 29. Link would only fall from 45 to 42.
- **Empty seats matter as much as cost.** Metro buses fill 19% of their seat-miles over a full day, so each rider-mile costs $3.15. Link fills 35%, at $1.28.
- **How sure we are:** high on today's transit. Low on robotaxis and vans, which rest on outside estimates and guesses.

## Question

How does the operating cost of one seat compare across every mode in our driverless-vehicle work?

## Finding

![Operating cost per seat-mile and per rider-mile, by mode](figure-cost-per-seat.png)

A **seat-mile** is one seat moved one mile in service, full or empty. A **rider-mile** is one person moved one mile.

**Reported costs, 2025**

| Service | Seats | Cost per seat-mile | Seats filled, all day | Cost per rider-mile |
| --- | --- | --- | --- | --- |
| Metro vanpool | 7 | 17¢ | 53% | $0.31 |
| ST Express bus | 50 | 38¢ | 29% | $1.30 |
| Sounder train, per car | 145 | 38¢ | 21% | $1.83 |
| Community Transit bus | 50 | 39¢ | 11% | $3.57 |
| Link light rail, per car | 71 | 45¢ | 35% | $1.28 |
| Everett Transit bus | 34 | 55¢ | 13% | $4.16 |
| Pierce Transit bus | 35 | 56¢ | 20% | $2.84 |
| Metro bus | 43 | 60¢ | 19% | $3.15 |
| Metro dial-a-ride bus | 21 | 75¢ | 14% | $5.55 |
| Metro Access and other on-demand vans | 13 | 99¢ | 8% | $12.93 |
| Metro trolleybus | 40 | $1.02 | 20% | $5.03 |
| Seattle streetcar | 29 | $2.95 | 33% | $8.99 |
| Tacoma streetcar | 27 | $4.08 | 38% | $10.85 |

**Estimates and what-ifs**

| Service | Seats | Cost per seat-mile | Seats filled | Cost per rider-mile |
| --- | --- | --- | --- | --- |
| Average car, without buying it | 5 | 8¢ | 26% | $0.31 |
| Driverless express van, 8 riders, empty trip back | 12 | 12¢ to 24¢ | 67% | $0.18 to $0.36 |
| ST Express bus, driverless | 50 | 29¢ | 29% | $0.99 |
| Robotaxi, Waymo today (our estimate) | 4 | 35¢ | 32% | $1.07 |
| Robotaxi, matched to Morgan Stanley, 2035 | 4 | 42¢ | 32% | $1.28 |
| Metro bus, driverless | 43 | 43¢ | 19% | $2.22 |
| Link, driverless | 71 | 42¢ | 35% | $1.20 |
| Robotaxi with 2 seats, same cost per mile | 2 | 69¢ | 65% | $1.07 |
| Robotaxi, matched to Morgan Stanley, 2025 | 4 | 86¢ | 32% | $2.65 |
| Uber or Lyft, least the driver must be paid | 4 | 96¢ | 32% | $2.96 |

**What stands out**

- **Trains need standing room counted.** Link cars report room for 187 people standing. Per place, sitting or standing, Link costs 12 cents a mile. An ST Express bus costs 28 and a Metro bus 42.
- **Speed is part of why Metro costs more than ST Express.** Metro buses average about 11 miles an hour in service and ST Express about 18. Most costs build up by the hour.
- **A full robotaxi would match a full bus.** With four riders it costs 35 cents each a mile, close to a full ST Express bus at 38. But it takes about 13 robotaxis to replace one full bus.
- **Driverless vans look cheapest, on the weakest evidence.** Two-thirds full at rush hour is a guess. The transit figures cover all day, busy or not.

## Data

- [Costs, seats and miles by mode](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md), 2025
- [Robotaxi cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md), starting points
- [Car ownership facts](../../datasets/car-ownership-facts/README.md) and [Seattle car costs](../../datasets/seattle-car-costs/README.md)

## Method

- **Cost per seat-mile** = operating cost ÷ (miles in service × seats). Empty trips to the garage, and robotaxis' empty miles, add cost but no seat-miles.
- **Seats** are averaged over the fleet by how far each vehicle type ran.
- **Driverless buses and trains** drop the driver and add one remote worker, paid the same, for every five vehicles. This follows our [automation analysis](../transit-automation-and-route-bidding/README.md).
- **Robotaxis** use the calculator's insurance, remote staff, charging, repairs, cleaning and other costs. We take out the car's price, because transit's figures leave out buying buses.
- **Vans** use the robotaxi's running cost of 72 cents for each mile driven, or double that, with an empty trip back.
- **Cars** cost about 40 cents a mile over 11,300 miles a year: gas, repairs, insurance, tabs and loan interest at Seattle prices.
- **People per car or taxi ride:** 1.3, from trips inside Seattle in the regional travel survey.

## Limitations

- **Buying vehicles, tracks and garages is left out.** With the car's price, our Waymo figure rises from 35 to 56 cents a seat-mile, and the average car's from 8 to 13.
- **Uber and Lyft aren't quite comparable.** Drivers' pay has to cover the car. The app's share is extra.
- **Transit carries overhead that robotaxi estimates leave out,** such as company offices and research.
- **A car's driver works for free here.** So does a vanpool's.
- **Parking for the private car is left out.** It can cost more than everything else.
- **These are averages.** They don't show what one more rider or one more trip would cost.
- **Four riders in a robotaxi is a ceiling.** Few strangers share rides today.
- **Five seats in the average car is our assumption.**

## How to rerun this

From the repository folder, about 20 seconds in all:

1. `python library/datasets/ntd-bus-costs-drivers-and-contractors/fetch.py`
2. `python library/analysis/cost-per-seat-by-mode/seats.py`
3. `python library/analysis/cost-per-seat-by-mode/chart.py`

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Transit costs, miles, seats, driver pay | [Dataset](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md) | seats_2025.csv and bus_costs_2025.csv | 2026-12-29 | TODO |
| Robotaxi costs and empty miles | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) | app/model.js, starting points | 2026-12-29 | TODO |
| Waymo cars seat up to four riders | Waymo Help: https://support.google.com/waymo/answer/9059053?hl=en | "Seating capacity" | 2026-12-29 | TODO |
| Tesla's Cybercab has two seats | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | vehicles.csv | 2026-12-29 | TODO |
| Average car's costs at Seattle prices | [Analysis](../seattle-household-car-choices/README.md) | Rounded in the calculator's app/own.js | 2026-12-29 | TODO |
| Yearly spending on buying vehicles, taken out | [Dataset](../../datasets/car-ownership-facts/README.md) | facts.csv, bls_purchase and bls_vehicles | 2026-12-29 | TODO |
| Least a rideshare driver can be paid: $16.55 for 4.3 miles | [Analysis](../driverless-fleet-vs-ownership/README.md) | seattle_rideshare.csv | 2026-12-29 | TODO |
| 1.3 people per ride | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | seattle_trips.py | 2026-12-29 | TODO |
