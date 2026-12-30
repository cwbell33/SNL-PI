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
code: [route44.py, chart.py, switch.py, chart_switch.py]
---

## Bottom line

- **Yes for a trial that adds vans to today's buses. Not yet for replacing them.** Route 44 runs from Ballard to the University District.
- **The streets fit.** Every street on the route is posted at 25 or 30 mph, under the 45 mph limit Zoox now works within.
- **On paper, vans win.** For today's operating cost, 12-seat vans would cut the average evening trip to Ballard from 19 minutes to 15. A van would come every 2 minutes, against a bus every 10.
- **The evening rush leaves little room for error.** Vans start losing to driverless buses if they cost $60 an hour instead of $40, or if ridership grows by half. Four-seat pods can't carry the evening rush alone.
- **A first step:** keep every bus and add 8 vans an hour in the evening rush. We estimate that saves riders about 2 minutes each, for about $410 an hour.
- **The end goal a member proposed works for most of the day:** a van every 10 minutes and pods for everyone else. Outside the evening rush, it costs 20 to 30% less than today's buses, and trips are 5 to 6 minutes shorter. In the evening rush it needs about 80 pods and costs 40% more, so we'd run more vans then.
- **Starting with pods works if the buses stay.** Without buses, vans cost less once about 50 to 130 people an hour are aboard at the busiest point. Route 44 has about 260 in the evening rush, so it would need vans from the first day the buses left.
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

**5. The end goal: a van every 10 minutes all day, and pods for the rest.** No buses. A member proposed this on December 30, 2026. We picked enough pods that no more than about 1 van in 10 fills up along the way:

| Period, one direction | Pods an hour | Pods on the road | Average trip, today → plan | Operating cost an hour, today → plan |
| --- | --- | --- | --- | --- |
| Morning rush to the U District | 30 | 31 | 19.6 → 14.7 | $1,247 → $925 |
| Midday to the U District | 25 | 27 | 19.9 → 14.2 | $1,095 → $861 |
| **Evening rush to Ballard** | **70** | **81** | 19.4 → 13.1 | **$1,459 → $2,054** |
| After 7 p.m. to Ballard | 15 | 15 | 19.0 → 12.7 | $810 → $580 |

- **From 5 a.m. to 10 p.m. it comes out about even:** $18,800 a weekday against $19,800 for the buses, in these directions (day.csv). That charges every hour at its period's busiest-hour cost, so both totals run high.
- **The schedule isn't what makes it work. The pods are.** Six vans an hour have 72 seats, and the evening rush has about 260 people aboard at the busiest point. With 40 pods, the average wait is 12 minutes. With 60 it's under 2.
- **A full van is an access problem.** Most pods can't take wheelchairs, so a rider who needs the van could be passed by. With 60 pods in the evening, about 1 van in 3 fills up. Vans should hold their wheelchair space open.
- **Vans every 10 minutes nearly match today's buses.** At a few busy hours there are 7 buses an hour now, not 6.

**Ways to fix the evening rush to Ballard:**

| Vans an hour | Pods an hour | Average trip | Vans that fill up | Cost an hour |
| --- | --- | --- | --- | --- |
| Today's 6 buses | | 19.4 | | $1,459 |
| 6 | 60 | 13.6 | 35% | $1,816 |
| 6 | 70 | 13.1 | 11% | $2,054 |
| 6, with 20 seats | 50 | 14.2 | 19% | $1,578 |
| 12 | 40 | 14.1 | 53% | $1,614 |
| **18** | **20** | **14.8** | 67% | **$1,414** |

- **More vans is the only fix here that costs no more than today.** With 18 vans, one comes about every 3 minutes, so a full one matters less.
- **Cheaper pods would also do it.** At 70 pods an hour, the price would have to fall from $22 to about $15. A 25¢-a-mile congestion charge alone gets it to [$19 to $21](../driverless-van-line-tiers/README.md).
- **The 20-seat van is priced like a 12-seat one,** which may be too kind.
- **If ridership grew by half,** the evening rush would need about 110 pods an hour.

**6. Starting with pods and switching to vans as the line fills.** With no buses, we found the fewest pods or vans that give trips as good as driverless buses would at today's budget:

![Cost of pods and vans on Route 44 as ridership grows](figure-switch.png)

Today's buses against each option, one direction. Trips are average minutes, wait plus ride:

| Route 44 | People aboard an hour, busiest point | Today's buses | Pods alone | Vans alone |
| --- | --- | --- | --- | --- |
| Morning rush to the U District | 130 | 6 an hour, 19.6 min, $1,247 | 38 an hour, 14.9 min, $855 | **14 an hour, 16.7 min, $626** |
| Midday to the U District | 111 | 5 an hour, 19.9 min, $1,095 | 34 an hour, 14.4 min, $810 | **12 an hour, 16.3 min, $564** |
| Evening rush to Ballard | 260 | 6 an hour, 19.4 min, $1,459 | 72 an hour, 13.6 min, $1,832 | **24 an hour, 15.6 min, $1,211** |
| After 7 p.m. to Ballard | 79 | 4 an hour, 19.0 min, $810 | 24 an hour, 12.6 min, $533 | **10 an hour, 14.0 min, $433** |

![Today's buses against pods or vans, by cost and trip time](figure-status-quo.png)

- **Either option beats today's trip at every time of day.** Vans also cost less each time. Pods cost more than today's buses only in the evening rush.
- **Today's buses have two real advantages:** they work now, and they have room to spare if ridership grows. The savings also rest on our price guesses and leave out the cost of buying vehicles.
- **The switch point is about 50 people an hour with basic waits, and about 130 if we want waits near 2 minutes.** That's 20 to 40 pods an hour. Below it, pods cost less because riders need frequent service, not seats.
- **One van replaces about 3 pods** on a busy line.
- **It depends on prices.** If vans cost $60 an hour, or pods $15, the two cost about the same at every ridership above 100. Vans win when they cost less than about 2.7 times as much as a pod.
- **Full pods are the wrong signal.** Most pods fill up somewhere along the way even when waits are short. Watch waits instead: add vans when one rider in ten waits more than 7 minutes, or when an hour needs more than about 30 pods.

**With today's buses still running, pods are a reasonable start.** In the evening rush, 16 pods or 8 vans an hour cut the trip by the same 2 minutes for the same cost (part 4). The buses carry the crowd and take wheelchairs. Pods only have to shorten the wait.

**Switch when the buses start to leave.** The first row is today's service, with a 19.4-minute trip. The others give a trip as good as driverless buses would, 14 to 16 minutes (bus_phase_out.csv):

| Buses left an hour | Pods needed | Vans needed | Total cost, with pods | Total cost, with vans |
| --- | --- | --- | --- | --- |
| **6, nothing added (today)** | 0 | 0 | $1,459 | $1,459 |
| 6 | 28 | 12 | $2,096 | $1,967 |
| 4 | 46 | 16 | $2,074 | $1,712 |
| 2 | 58 | 21 | $1,926 | $1,497 |
| 0 | 72 | 24 | $1,832 | $1,211 |

- **Each bus removed takes about 7 pods to replace, or 2 vans.** With pods, removing buses saves little.
- **Pods exist now, and vans mostly don't.** Every vehicle giving public driverless rides in [our US list](../../datasets/robotaxi-companies-and-city-rollouts/README.md) is car-sized. The one shuttle on it, from Holon, is only announced.
- **The cost of pods first falls on wheelchair users.** They'd still wait for the bus while everyone else waits less. Adding even a few accessible vans early would narrow that gap.

## Data

- [Stops and schedules](../../datasets/king-county-metro-stops-and-schedules/README.md), December 2026
- Riders by stop, August 30, 2025 to March 27, 2026, from [Seattle Transit Blog's ridership tool](https://seattletransitridership.com). The site states no terms for reusing the data, so the file isn't committed. It averages 6,592 weekday riders.
- [Uber and Lyft rides by hour](../../datasets/chicago-pooled-rides/README.md), which set the pod price

## Method

The simulator, costs and assumptions are the same as in our [test on two other lines](../driverless-van-line-tiers/README.md). For Route 44:

1. **The counts and timetable list the same 27 stops each way,** so no matching was needed.
2. **Busiest hour:** the average hour of the rush, raised 22%, the same step as for the E Line.
3. **Half the vans** means 14 an hour.
4. **A van every 10 minutes:** 6 vans an hour, with pods spread evenly between them. After 7 p.m. we use the average of 4 buses an hour and cut 5 p.m. driving times by 20%, to match the timetable.
5. **Pods or vans:** we count riding minutes plus twice the waiting minutes. Today's buses score about 25, and driverless buses about 20, which is our basic standard. The stricter one is 17. In both, no more than one rider in ten waits over 7 minutes. We scaled the evening rush up and down to test other ridership.
6. **The trial** adds vehicles to today's schedule. Riders take whichever comes first and has room.

## Local fit

- **The framework transfers.** Route 44 is one busy corridor with stops close together, which is what it was built for.
- **What differs:** many people get on and off all along the line, instead of heading to one downtown.

## Limitations

- **The counts end before the latest service changes.** Riders may have shifted since March 2026.
- **The 22% step is borrowed.** We have no riders by hour for this route. A sharper peak would hurt vans.
- **Costs are Metro's bus average.** Route 44 uses electric trolley buses. Federal data puts them at $268 an hour in service, close to $271 for other buses. Vans wouldn't use the wires, and we haven't counted that.
- **Traffic and curb space aren't modeled.** Six vans and 70 pods an hour is more than one vehicle a minute at every stop, against a bus every 10 minutes. We haven't checked that the stops can hold them.
- **Only one direction is tested at each time of day.** We chose the busier one in each rush. Pods also have to get back.
- **Riders are held fixed.** Better service would draw more.
- **Real buses are less regular than ours.** Metro says 12% of weekday Route 44 trips run late.
- **Vehicles and garages aren't counted.**

## How to rerun this

From the repository folder, about a minute and a half in all:

1. `python library/datasets/king-county-metro-stops-and-schedules/fetch.py`
2. `python library/analysis/route-44-driverless-test/route44.py`
3. `python library/analysis/route-44-driverless-test/switch.py`
4. `python library/analysis/route-44-driverless-test/chart.py`
5. `python library/analysis/route-44-driverless-test/chart_switch.py`

It writes riders.csv, same_budget.csv, with_pods.csv, trial.csv, every_ten_minutes.csv, day.csv, switch_point.csv, bus_phase_out.csv and today.csv.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stops, times, buses an hour | [Dataset](../../datasets/king-county-metro-stops-and-schedules/README.md) | stops.csv and trips_by_hour.csv, route 44 | 2026-12-30 | TODO |
| Riders on and off by stop; 6,592 weekday riders | Seattle Transit Blog ridership tool: https://seattletransitridership.com | Route 44, service change 253 | 2026-12-30 | TODO |
| Posted speeds: 25 mph, and 30 on Montlake Boulevard | City of Seattle, Seattle Streets: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Seattle_Streets_1/FeatureServer/0 | SPEEDLIMIT for NW and N Market, N and NE 45th, N 46th, 15th Ave NE, NE Pacific, 32nd Ave NW, NW 54th and Montlake Blvd NE, along the route | 2026-12-30 | TODO |
| Route 44 is a trolley route | Seattle Department of Transportation: https://seattle.gov/transportation/projects-and-programs/programs/transit-program/transit-plus-multimodal-corridor-program/route-44---transit-plus | Project overview | 2026-12-30 | TODO |
| Vehicles giving public driverless rides | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | vehicles.csv | 2026-12-28 | TODO |
| 12% of weekday trips late | [Dataset](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_reliability.csv | 2026-12-30 | TODO |
| Trolley and other bus cost per hour in service | [Dataset](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md) | bus_costs_2025.csv, King County, TB and MB: operating_cost over revenue_hours | 2026-12-30 | TODO |
| Zoox's 45 mph limit and wheelchair policy; van and pod costs | [Analysis](../driverless-van-line-tiers/README.md) | Method and Sources | 2026-12-30 | TODO |
