---
title: "Which Metro routes should switch to driverless vans, and which should keep standard buses?"
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Transit corridor design that weighs riders' waiting and riding time against operating cost, tested by simulation on each route
framework_source: Huang, Kockelman and Truong (2021), Journal of Advanced Transportation, 5577500 (size and frequency of driverless vehicles on a bus corridor); Mei, Gu, Cassidy and Fan (corridor simulation, arXiv 2011.12674)
code: [simulate.py, plan.py, map.py, model_data.py]
---

## Bottom line

- **Switch quiet routes first and busy ones last.** For the same trip time, vans need few extra vehicles on quiet routes. On busy ones they need two or three for each bus.
- **At our guess of $40 an hour, vans beat today's buses on all 98 routes we could test.** The driver is most of the reason. So no route would keep standard buses.
- **We'd plan as if vans cost twice that.** At $80, standard buses stay on 17% of today's bus hours, mostly rush hours on busy routes. The plan costs 29% less than today to run on the street, and trips are about 1 minute shorter.
- **Third Avenue is a second reason to keep some standard buses.** All vans would take its busiest stop from 76 vehicles an hour to about 204. The cautious plan takes it to 88.
- **How sure we are:** medium on the order of the routes. Low on the savings, which rest on a guessed van price and leave out buying vehicles.

## Question

If each King County Metro route kept today's path and stops, which vehicle would give the same trip time for the least money?

## Finding

![Metro routes, by when to switch to vans](figure-map.png)

**1. The order.** For each route we found the van price at which a standard bus with a driver becomes cheaper, for a trip as good as today's. The higher the price, the safer the switch. The order doesn't depend on our van price.

| Group | Standard buses win if vans cost more than | Routes | Share of bus hours | Weekday riders |
| --- | --- | --- | --- | --- |
| **Switch first** | $120 to $174 an hour | 59 | 46% | 95,000 |
| **Switch next** | $90 to $119 | 25 | 32% | 91,000 |
| **Switch last** | $61 to $89 | 14 | 22% | 79,000 |

- **Switch first, most riders:** A Line, 45, 2, 75, 65, 67, 50.
- **Switch next, most riders:** 36, 4, G Line, 60, 106, 160, F Line, 70, B Line.
- **Switch last:** E Line, 7, D Line, 40, H Line, C Line, 62, 8, 44, 256, 102, 322, 17, 57. Most are Metro's busiest. The others carry full rush-hour trips.
- **Route 44 is in the last group.** Its evening rush makes it a hard place to replace buses. It can still host a [trial that adds vans](../route-44-driverless-test/README.md). Routes 45, 65, 67 and 75 serve some of the same area and would be easier to switch fully.
- **Eleven routes use highways or fast roads.** They'd wait until driverless vehicles are cleared for those speeds.

The full list is in [order.csv](order.csv).

**2. The same trip time as today,** on an average weekday from 5 a.m. to 10 p.m.:

| Plan | Van price | Cost on the street | Against today | Average trip, minutes | Vehicles running at the busiest time |
| --- | --- | --- | --- | --- | --- |
| Today | | $1,201,000 | | 21.3 | 561 buses |
| All vans | $40 | $441,000 | 63% less | 19.7 | 1,082 vans |
| **Cautious: keep standard buses where they'd win at $80** | $40 | $524,000 | 56% less | 20.3 | 208 buses, 596 vans |
| **The same cautious plan** | **$80** | **$847,000** | **29% less** | 20.3 | 208 buses, 596 vans |
| Cheapest choice | $120 | $1,085,000 | 10% less | 21.0 | 392 buses, 305 vans |

"On the street" is about two thirds of Metro's operating cost per bus hour. Garages, planning and other costs come on top and wouldn't fall as fast.

**3. A better trip: as good as running buses twice as often.** The average trip falls from 21.3 minutes to about 17.

- **At $40 a van, it costs half of today's budget.** It takes about 1,350 vans and 77 pods at the busiest time.
- **At $80 a van, it costs the same as today.** That may be the strongest case for vans: much better service for the same money, even if our price is off by half.
- **Pods earn a place on only 6% of bus hours,** mostly quiet ones. There, riders need frequency more than seats.

**4. If standard buses can drive themselves too,** they'd win much more often. A driverless standard bus costs about $102 an hour:

| Van price | Share of bus hours where a driverless standard bus is cheapest |
| --- | --- |
| $40 | 5% |
| $60 | 37% |
| $80 | 64% |
| $100 | 95% |

So don't buy vans for the busy routes until it's clear which comes first, cheap vans or driverless full-size buses.

**5. Downtown.** From 5 to 6 p.m., 4 stops see more than 60 buses an hour today, all on Third Avenue. With all vans, 31 stops would. With the cautious plan, 10 would (stops.csv).

**6. A 3D model of the plan.** [model/](model/index.html) shows the 98 routes on a relief map, with vehicles moving on the weekday timetable. You can switch between today, the van plan, all vans and twice the service, and change the van price. It's a simulation, not live bus positions. Seen from a copy of the library, the buildings appear only after rebuilding them.

Its numbers differ a little from the tables above, because it moves each vehicle separately. From 5 a.m. to 10 p.m., its costs are within 1% for today, 4% for the cautious plan at $80 and 7% for all vans at $40. Vans take the same scheduled time as buses in the model, though our simulation has them riding a little faster.

## Data

- [Terrain, water and buildings](../../datasets/king-county-3d-map-layers/README.md) for the 3D model.
- [Metro's timetable](../../datasets/king-county-metro-stops-and-schedules/README.md), December 2026. The scripts read the full download in its raw folder.
- Riders by stop and part of the day, from [Seattle Transit Blog's ridership tool](https://seattletransitridership.com): March 28 to August 28, 2026 for most routes. The site states no terms for sharing the data, so the files aren't committed.

**What's covered:** 98 routes, about 266,000 weekday riders and 81% of Metro's weekday bus hours. Left out are trips after 10 p.m. and before 5 a.m., routes too new for counts (including the 270), shuttles, a few route directions whose stops changed, and Sound Transit routes.

## Method

1. **Same simulator, costs and assumptions** as our [test on two lines](../driverless-van-line-tiers/README.md): 12-seat vans at $40 an hour, standard buses at $174, pods at $22.
2. **684 cases:** each route, direction and part of the weekday. We use the most common version of the route and its busiest hour.
3. **Riders:** counts by stop. Where the school-year total is higher than the newest one, we scale up to it. We raise rush-hour averages 22% for the busiest hour.
4. **Trip time** is riding minutes plus twice the waiting minutes, within 0.3 minutes. One rider in ten can't wait noticeably longer than today.
5. **We find the fewest vans that match,** never fewer than today's buses, so wheelchair users shouldn't wait longer, if vans keep their space open. For the better trip we also try vans as often as today's buses, with pods for the rest.
6. **Each part of the day is charged at its busiest hour's ratio** of van cost to bus cost.

## Local fit

- **The framework transfers best to busy city routes** with many stops. It fits long routes with few riders less well.
- **It agrees with our closer look at Route 44** and with earlier studies: smaller vehicles suit quiet lines, larger ones busy lines.

## Limitations

- **The van price is our guess.** No agency has quoted one. The order of routes doesn't depend on it, but the savings do.
- **Buying vehicles isn't counted.** The all-vans plan runs nearly twice as many vehicles as today. `TODO`: van and bus purchase prices.
- **Riders are assumed to arrive at random.** On routes with a bus every half hour, many probably check the schedule. That would overstate the gain from running more often on quiet routes.
- **Riders are held fixed.** Better service would draw more, and busy routes would need more seats.
- **Traffic and curb space aren't modeled,** beyond counting vehicles at stops.
- **Each direction pays only for its own trips.** Empty trips back in the rush aren't counted, for buses or vans.
- **No one gets laid off in our plan,** so savings would arrive only as fast as drivers retire or leave. See the [transit proposal](../../questions/driverless-transit-and-route-bidding/README.md).
- **Routes stay as they are.** Cheap vans might justify different routes. We haven't tested that.

## How to rerun this

From the repository folder, about 3 minutes in all:

1. `python library/datasets/king-county-metro-stops-and-schedules/fetch.py`
2. Download the rider counts into `library/datasets/puget-sound-bus-route-ridership-stb/raw/`. The script for this is in a separate draft that isn't in the library yet (`TODO`: link it once merged).
3. `python library/analysis/driverless-network-plan/simulate.py`
4. `python library/analysis/driverless-network-plan/plan.py`
5. `python library/analysis/driverless-network-plan/map.py`
6. For the 3D model: `python library/datasets/king-county-3d-map-layers/fetch.py`, then `python library/analysis/driverless-network-plan/model_data.py`
7. To see it: `python -m http.server --directory library/analysis/driverless-network-plan/model`, then open http://localhost:8000

It writes order.csv, routes.csv, summary.csv and stops.csv. The results for each case go in the raw folder and aren't committed, because they hold rider counts by route. The 3D model shows riders only in rough steps.

Transit scheduling, geographic, and real-time data provided by permission of King County.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Routes, stops, trip times, buses an hour | King County Metro timetable data: https://metro.kingcounty.gov/GTFS/google_transit.zip | Version FAL26-161.8: trips, stop_times, stops, shapes | 2026-12-29 | TODO |
| Riders on and off by stop and part of the day | Seattle Transit Blog ridership tool: https://seattletransitridership.com | Each Metro route's newest period | 2026-12-27 | TODO |
| Costs per vehicle hour, stop times, van and pod assumptions | [Analysis](../driverless-van-line-tiers/README.md) | Method and Sources | 2026-12-30 | TODO |
| Metro's operating cost, $271 a bus hour in service | [Dataset](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md) | bus_costs_2025.csv, King County, MB | 2026-12-30 | TODO |
