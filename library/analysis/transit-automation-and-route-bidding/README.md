---
title: "What could driverless buses and route bidding save here, and could private express buses pay their way?"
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
code: [options.py, chart.py]
---

## Bottom line

- **The driver is about 37% of what a Metro bus costs to run,** roughly $100 of the $271 for each hour in service. If one remote worker could watch five buses, the same budget would buy about 40% more service. That is before paying for the driving equipment and software.
- **Agencies that hire contractors for some buses pay about 28% less for those hours.** The range is wide, and the contracted buses are often smaller. Community Transit's contracted commuter buses cost 10% more.
- **The two savings overlap.** Part of what contractors save is probably on driver pay, which going driverless would remove anyway. Don't add them.
- **No Metro route covers its costs from fares, even without a driver.** Bidders would need public money on every route.
- **Private express buses need fares of about $6 to $8 without a driver,** if nearly full. Today's ST Express fare is $3. Driverless vans might do it for $3 to $8.
- **Automation saves little on Link's operating bill.** Drivers are about 7% of it.
- **How sure we are:** high on today's costs. Low on driverless costs. We found no US agency running full-size buses without a driver.

## Question

How much of the cost of transit here is the driver, how much could bidding out routes save, and which services could run without a subsidy?

## Finding

![Cost of an hour of Metro bus service, today and without a driver](figure-bus-hour.png)

**1. The driver's share of running costs, 2025**

| Service | Cost per hour in service | Driver, pay and benefits | Share |
| --- | --- | --- | --- |
| King County Metro bus | $271 | $100 | 37% |
| Pierce Transit bus | $222 | $83 | 37% |
| Community Transit bus | $275 | $93 | 34% |
| Everett Transit bus | $214 | $81 | 38% |
| Sound Transit express bus | $338 | $101 | 30% |
| Link light rail, per car | $660 | $49 | 7% |

**2. What the same Metro bus budget could buy, by how many buses one remote worker watches**

| Buses per remote worker | 10% of service driverless | Half | All |
| --- | --- | --- | --- |
| 1 | 0% more service | 0% | 0% |
| 3 | 3% | 14% | 33% |
| 5 | 3% | 17% | 42% |
| 10 | 3% | 20% | 50% |

- **The equipment has to cost less than about $210,000 a year for each bus** Metro owns, at one worker per five buses. That covers sensors, software fees and upkeep. Otherwise nothing is saved.
- **A staff member on board erases the saving.** Someone may be needed to help riders who use wheelchairs.
- **Pilots cost far more than this.** Singapore's cancelled contract was about S$8.1 million for six buses over three years. That is about S$450,000 per bus a year, buses included.

**3. Hiring contractors.** 26 pairs of services at US agencies that do both, at least 20,000 hours each.

| | Contractor's cost per vehicle hour, against the agency's own |
| --- | --- |
| Middle pair | 28% less |
| Middle half of pairs | 53% to 15% less |
| Pairs where the contractor costs less | 23 of 26 |
| King County Metro (dial-a-ride buses) | 28% less |
| Community Transit (commuter buses) | 10% more |

**4. Could routes pay for themselves?** Of 122 Metro routes, using fall 2024 weekday rides. The best, route 8, carries about 43 rides an hour.

| Cost to cover, per vehicle hour | Rides an hour needed at 88 cents a ride, today's average | At $3 from every rider | Routes that reach it at $3 |
| --- | --- | --- | --- |
| All costs, with a driver: $245 | 278 | 82 | 0 |
| All costs, driverless: $172 | 196 | 57 | 0 |
| On-street costs only, driverless: $102 | 116 | 34 | 9 |

**5. Fare a private express would need from each rider**

| Service | With a driver | Driverless |
| --- | --- | --- |
| ST Express as it runs now, 15 rides an hour | $18.21 | $13.88 |
| Rush-hour bus, 40 riders, empty trip back | $10.54 | $8.04 |
| Rush-hour bus, 55 riders, empty trip back | $7.67 | $5.84 |
| Van with 8 riders, at Waymo's estimated cost per mile | | $4.06 |
| Van with 8 riders, at twice that cost | | $8.12 |
| Van with 12 riders, at one to two times that cost | | $2.71 to $5.41 |

- **Private express works best where riders or employers will pay well above today's fare.**
- **Five vans replace one full bus.** That matters for traffic if they are half empty.

## Data

- [Bus costs, drivers and contractors, 2025](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md)
- [Metro rides and hours by route](../../datasets/king-county-metro-route-ridership/README.md), fall 2024
- [Average fares](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md), 2025
- [Robotaxi cost estimates](../../datasets/robotaxi-cost-estimates/README.md)
- [Driverless projects and studies](../../datasets/driverless-transit-and-route-bidding-evidence/README.md)

## Method

- **Driver's cost** = wages, paid time off and a share of vehicle-operations benefits.
- **Driverless cost** = today's cost, less the driver, plus one remote worker at a driver's pay for every 1, 3, 5 or 10 buses. Those ratios are what-ifs, not measurements.
- **More service** = the saving, spent on more hours at the new lower cost.
- **Contractors** are compared within the same agency and vehicle type, by hours the vehicle is out. This includes trips from the garage.
- **On-street costs** = running and maintaining vehicles. They leave out buildings and administration.
- **Express bus fare** = cost of 1.5 hours of bus time, divided by riders. The 1.5 hours is our guess.
- **Van fare** = 28 miles, divided by riders. That is 14 miles out, the average ST Express ride, and 14 back empty. The $1.16 a mile is our estimate for a Waymo car. A van would cost more, so we also show double.

## Limitations

- **The contractor comparison isn't a fair test.** Agencies tend to contract out smaller buses, suburban routes and night service. It can't show what the same route would cost.
- **Buying buses, chargers and garages is left out.** More service needs more of them.
- **Remote staffing for buses is unknown.** We found no measured ratio from a transit agency.
- **Private firms may cost less than Metro.** Table 5 uses public costs for buses.
- **We don't count new riders or fares** from the added service.
- **Weekday rides from 2024 are matched with 2025 costs.**
- **Link's table covers driver pay only.** Full automation could also allow shorter, more frequent trains and smaller stations. We didn't test that.

## How to rerun this

From the repository folder, about 15 seconds in all:

1. `python library/datasets/ntd-bus-costs-drivers-and-contractors/fetch.py`
2. `python library/analysis/transit-automation-and-route-bidding/options.py`
3. `python library/analysis/transit-automation-and-route-bidding/chart.py`

It writes driver_share.csv, same_budget.csv, same_agency.csv, route_break_even.csv, routes.csv and express_break_even_fare.csv.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Costs, driver pay, hours, contractors | [Dataset](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md) | bus_costs_2025.csv | 2026-12-29 | TODO |
| Rides and hours by Metro route | [Dataset](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_ridership.csv | 2026-12-29 | TODO |
| Average revenue per ride, 88 cents | [Dataset](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md) | fares_and_costs.csv, Metro bus, 2025 | 2026-12-29 | TODO |
| Adult fare of $3 | [Dataset](../../datasets/puget-sound-transit-fares-2025/README.md) | metro_adult, express_adult | 2026-12-29 | TODO |
| Waymo car, $1.16 per mile driven | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) | Starting points table | 2026-12-29 | TODO |
| Singapore's contract | [Dataset](../../datasets/driverless-transit-and-route-bidding-evidence/README.md) | projects.csv | 2026-12-29 | TODO |
| Staff must help riders who use wheelchairs with ramps and securement | 49 CFR 37.165(f): https://www.law.cornell.edu/cfr/text/49/37.165 | Paragraph (f) | 2026-12-29 | TODO |
