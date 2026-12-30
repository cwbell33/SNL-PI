---
title: "Would Route 44 be a good first line for driverless vans and pods?"
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Transit corridor design that weighs riders' waiting and riding time against operating cost, tested by simulation
framework_source: Mei, Gu, Cassidy and Fan (skip-stop service on a corridor, arXiv 2011.12674); Huang, Kockelman and Truong (2021), Journal of Advanced Transportation, 5577500 (size and frequency of driverless vehicles on a bus corridor)
code: [route44.py, chart.py]
---

## Bottom line

- **Yes for a trial that adds vans to today's buses. Not yet for replacing them.** Route 44 runs from Ballard to the University District.
- **The streets fit.** Every street on the route is posted at 25 or 30 mph, under the 45 mph limit Zoox now works within.
- **On paper, vans win.** For today's operating cost, 12-seat vans would cut the average evening trip to Ballard from 19 minutes to 15. A van would come every 2 minutes, against a bus every 10.
- **The evening rush leaves little room for error.** Vans start losing to driverless buses if they cost $60 an hour instead of $40, or if ridership grows by half. Four-seat pods can't carry the evening rush alone.
- **A first step:** keep every bus and add 8 vans an hour in the evening rush. We estimate that saves riders about 2 minutes each, for about $410 an hour.
- **How sure we are:** medium that size matters in the evening rush. Low on costs, which are our guesses.

## Question

Could King County Metro's Route 44 be the first line to try driverless vans and pods on, and how should the trial work?

## Finding

![Average waiting and riding time on Route 44, by type of service](figure-route-44.png)

**1. Who rides, and when**

| Busiest hour | Riders an hour | Buses an hour | Most aboard, per bus |
| --- | --- | --- | --- |
| Morning rush to the U District | 209 | 6 | 22 |
| Midday to the U District | 189 | 5 | 22 |
| **Evening rush to Ballard** | **452** | 6 | **43** |

The evening rush sets how many seats the line needs. Buses are fullest just west of the U District.

**2. At today's operating cost,** average minutes per trip:

| Service | Morning rush | Midday | Evening rush |
| --- | --- | --- | --- |
| Today's buses | 19.6 | 19.9 | 19.4 |
| Driverless buses | 17.1 | 16.8 | 16.8 |
| **Vans** | 14.6 | 14.2 | **14.6** |
| Half the vans, plus pods | 13.9 | 13.7 | 14.7 |
| Pods only | **13.5** | **13.1** | 25.0 |
| Vans at half the cost | 16.7 | 16.5 | 53.3 |

- **Half the money would still beat today's trip in the morning and at midday.** In the evening rush it would leave most riders behind.
- **Extra tiers don't help here either.** Three tiers were slightly slower than one at all three times.
- **It takes many vehicles.** About 37 vans would run in the evening rush, against 8 buses.

**3. What could go wrong in the evening rush.** Average minutes per trip:

| What if | Today's buses | Driverless buses | Vans |
| --- | --- | --- | --- |
| Base case | 19.4 | 16.8 | **14.6** |
| Vans cost $50 an hour | 19.4 | 16.8 | **16.2** |
| Vans cost $60 an hour | 19.4 | **16.8** | 27.2 |
| Half again as many riders | 27.0 | **17.1** | 24.3 |
| 40% fewer riders | 19.0 | 16.4 | **14.1** |
| Vans can't pass each other | 19.4 | 16.8 | **14.6** |
| Bus lanes and signals cut driving time 20% | 17.3 | 14.6 | **12.3** |

Faster service usually draws more riders, so the crowding case is a real risk.

**4. A trial that keeps every bus.** Evening rush to Ballard:

| Added each hour | Wait | Total, minutes | Extra vehicles running | Extra cost an hour |
| --- | --- | --- | --- | --- |
| Nothing | 5.3 | 19.4 | | |
| 4 vans | 4.6 | 18.4 | 5 | $205 |
| **8 vans** | 3.9 | **17.3** | 10 | **$410** |
| 12 vans | 3.2 | 16.3 | 15 | $610 |
| 16 pods | 4.0 | 17.3 | 19 | $414 |

- **Eight vans would cost about $420,000 a year to run,** for four hours each weekday. That leaves out the vehicles, staff on board at first, and planning.
- **Pods buy about the same time for the same money,** if one can be hired for $22 an hour. But today they can't take most wheelchairs, so vans should come first.
- **If the trial fails, riders still have today's service.**

## Data

- [Stops and schedules](../../datasets/king-county-metro-stops-and-schedules/README.md), December 2026
- Riders by stop, August 30, 2025 to March 27, 2026, from [Seattle Transit Blog's ridership tool](https://seattletransitridership.com). The site states no terms for reusing the data, so the file isn't committed. It averages 6,592 weekday riders.
- [Uber and Lyft rides by hour](../../datasets/chicago-pooled-rides/README.md), which set the pod price

## Method

The simulator, costs and assumptions are the same as in our [test on two other lines](../driverless-van-line-tiers/README.md). For Route 44:

1. **The counts and timetable list the same 27 stops each way,** so no matching was needed.
2. **Busiest hour:** the average hour of the rush, raised 22%, the same step as for the E Line.
3. **Half the vans** means 14 an hour.
4. **The trial** adds vehicles to today's schedule. Riders take whichever comes first and has room.

## Local fit

- **The framework transfers.** Route 44 is one busy corridor with stops close together, which is what it was built for.
- **What differs:** many people get on and off all along the line, instead of heading to one downtown.

## Limitations

- **The counts end before the latest service changes.** Riders may have shifted since March 2026.
- **The 22% step is borrowed.** We have no riders by hour for this route. A sharper peak would hurt vans.
- **Costs are Metro's bus average.** Route 44 uses electric trolley buses. Federal data puts them at $268 an hour in service, close to $271 for other buses. Vans wouldn't use the wires, and we haven't counted that.
- **Traffic isn't modeled.** Thirty vans an hour each way would add to 45th and Market streets. With 8 it matters less.
- **Riders are held fixed.** Better service would draw more.
- **Real buses are less regular than ours.** Metro says 12% of weekday Route 44 trips run late.
- **Vehicles, garages and curb space aren't counted.**

## How to rerun this

From the repository folder, about 30 seconds in all:

1. `python library/datasets/king-county-metro-stops-and-schedules/fetch.py`
2. `python library/analysis/route-44-driverless-test/route44.py`
3. `python library/analysis/route-44-driverless-test/chart.py`

It writes riders.csv, same_budget.csv, with_pods.csv and trial.csv.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stops, times, buses an hour | [Dataset](../../datasets/king-county-metro-stops-and-schedules/README.md) | stops.csv and trips_by_hour.csv, route 44 | 2026-12-30 | TODO |
| Riders on and off by stop; 6,592 weekday riders | Seattle Transit Blog ridership tool: https://seattletransitridership.com | Route 44, service change 253 | 2026-12-30 | TODO |
| Posted speeds: 25 mph, and 30 on Montlake Boulevard | City of Seattle, Seattle Streets: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Seattle_Streets_1/FeatureServer/0 | SPEEDLIMIT for NW and N Market, N and NE 45th, N 46th, 15th Ave NE, NE Pacific, 32nd Ave NW, NW 54th and Montlake Blvd NE, along the route | 2026-12-30 | TODO |
| Route 44 is a trolley route | Seattle Department of Transportation: https://seattle.gov/transportation/projects-and-programs/programs/transit-program/transit-plus-multimodal-corridor-program/route-44---transit-plus | Project overview | 2026-12-30 | TODO |
| 12% of weekday trips late | [Dataset](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_reliability.csv | 2026-12-30 | TODO |
| Trolley and other bus cost per hour in service | [Dataset](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md) | bus_costs_2025.csv, King County, TB and MB: operating_cost over revenue_hours | 2026-12-30 | TODO |
| Zoox's 45 mph limit and wheelchair policy; van and pod costs | [Analysis](../driverless-van-line-tiers/README.md) | Method and Sources | 2026-12-30 | TODO |
