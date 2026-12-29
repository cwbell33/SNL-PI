---
title: "Could driverless vans run a bus line in many tiers, to cut stops and bunching?"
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
framework: Transit corridor design that weighs riders' waiting and riding time against operating cost, tested by simulation
framework_source: Mei, Gu, Cassidy and Fan (skip-stop service on a corridor, arXiv 2011.12674); Huang, Kockelman and Truong (2021), Journal of Advanced Transportation, 5577500 (size and frequency of driverless vehicles on a bus corridor)
code: [vans.py, chart.py]
---

## Bottom line

- **The vans are a good idea. The many tiers aren't,** in our test on the RapidRide E Line.
- **Vans that stop anywhere a rider asks** would cut the average trip from about 25 minutes to 21 at rush hour, for today's operating cost. Bigger driverless buses would get to about 24.
- **Adding tiers helped in only 2 of 14 cases,** both where vans were too full to carry everyone. Buses did better there. Two extra tiers did little harm. Fourteen gave back most of the gain, because riders wait for the right van.
- **Small vans already skip stops.** With few people aboard, a van stops about 17 times instead of 33. Each one is close to its own express.
- **Bunching stops mattering.** Vans still bunch, but one comes about every 72 seconds.
- **It hinges on cheap vans.** At rush hour, vans beat driverless buses at $40 an hour each and tie at $45. At $50 they can't carry everyone. At midday they win up to about $60.
- **How sure we are:** medium on tiers, because the result held up when we changed our assumptions. Low on van costs, which are our guess.

## Question

If driverless vans ran a fixed line like a bus, would splitting them into many tiers, each with its own stops, get riders there faster?

## Finding

![Average waiting and riding time on the E Line, by type of service](figure-tiers.png)

**Rush hour toward downtown, 800 riders an hour, all at today's operating cost**

| Service | Tiers | Vehicles an hour | Wait | Ride | Total, minutes | Stops per trip |
| --- | --- | --- | --- | --- | --- | --- |
| Today's buses | 1 | 10 | 3.4 | 21.8 | 25.2 | 33 |
| Driverless buses, every stop | 1 | 18 | 2.4 | 21.2 | 23.6 | 28 |
| **Vans, every stop** | 1 | 50 | 1.7 | 19.3 | **21.0** | 17 |
| Vans, plus 2 downtown expresses | 3 | 50 | 1.8 | 19.4 | 21.2 | 17 |
| Vans, plus 9 downtown expresses | 10 | 52 | 2.2 | 19.4 | 21.6 | 16 |
| Vans, nonstop between 3 zones | 5 | 68 | 4.0 | 18.7 | 22.7 | 12 |
| Vans, nonstop between 5 zones | 14 | 91 | 5.7 | 18.4 | 24.1 | 9 |

"Every stop" means a van stops only where someone wants on or off.

**Why tiers don't pay**

- **There isn't much stop time left to save.** Even 14 nonstop tiers cut the ride by only 1 minute. They add 4 minutes of waiting.
- **Most of the ride is traffic and signals.** Cutting driving time 20% with bus lanes and signals saves vans about 3.5 minutes. That beats any tier plan, and costs less to run.

**When does it change?** Total minutes, with a minute of waiting counted as two:

| What if | Today's buses | Driverless buses | Vans, every stop | Vans, 3 tiers | Vans, 5 tiers |
| --- | --- | --- | --- | --- | --- |
| Base case | 28.7 | 25.9 | **22.8** | 23.0 | 23.1 |
| Midday, 350 riders an hour | 30.5 | 26.4 | **22.2** | 22.4 | 22.5 |
| Twice the riders and buses | 26.4 | 24.4 | 21.8 | **21.7** | 22.0 |
| Each stop costs 40 seconds, not 20 | 29.5 | 27.3 | **21.1** | 21.5 | 21.6 |
| Traffic much less predictable | 29.9 | 26.4 | **22.7** | 23.2 | 23.0 |
| Vans can't pass each other | 28.7 | 26.1 | **23.5** | 23.6 | 23.8 |
| Bus lanes and signals cut driving time 20% | 25.3 | 22.5 | **19.1** | 19.8 | 19.9 |
| Three-quarters of riders go downtown | 36.4 | **31.3** | 52.4 | 35.2 | 37.7 |
| Vans cost $50 an hour | 28.7 | **25.9** | 36.6 | 31.7 | 36.9 |

- **Tiers get even with one tier on very busy lines,** at about 100 vans an hour.
- **Tiers help when vans are overfull,** by keeping long and short trips apart. But buses do better in those cases.
- **Big buses still win when seats run short.** At rush hour a driverless bus carries a place for about $1.36 an hour, and a van for about $3.33.

**Our reading:** use driverless buses at rush hour and vans for the rest of the day, all stopping on request. Keep separate express service for long trips where it can use a freeway. We didn't test that mix.

## Data

- [E Line stops and schedule](../../datasets/king-county-metro-e-line-stops/README.md), December 2026
- [Rides by Metro route](../../datasets/king-county-metro-route-ridership/README.md): 13,413 a weekday on the E Line, fall 2024
- [Time of day of US transit trips](../../datasets/nhts-2022-transit-time-of-day/README.md)
- [Bus costs](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md), 2025, and [value of travel time](../../datasets/usdot-value-of-travel-time/README.md)

## Method

1. **Riders:** 800 an hour toward downtown. That is 13,413 rides × 20% in the two busiest morning hours × 60% toward downtown (our guess) ÷ 2. They board evenly along the line. Half go downtown and half get off along the way, also our guesses.
2. **Driving time:** Metro's schedule, less time spent at stops, varied at random by trip.
3. **Stops:** 20 seconds each, plus 2 seconds a rider on a bus and 3 on a van. Our guesses.
4. **Riders take the first vehicle** that serves their trip and has room.
5. **Cost per vehicle hour, on the street only:** $174 for today's bus and $102 for a driverless one. A van is $40: $18 for remote staff, at one per five vans, and about $22 for other running costs, twice our robotaxi figure. Every trip out also pays for the trip back.
6. **Same budget:** each plan runs as many vehicles as today's cost allows. The script searches for each plan's best mix of tiers.
7. **Average of 24 simulated mornings.** The random error is about 0.2 minutes, and more where vans overflow.

**Check:** the simulated bus takes about 55 minutes end to end. The timetable says 54.

## Local fit

- **The framework transfers.** It was built for one busy corridor with many stops, which is what the E Line is.
- **It agrees with earlier work.** Huang, Kockelman and Truong simulated a 5-mile corridor. Smaller driverless vehicles cut waiting and cut total costs by up to 3.1%, though the smallest, with 5 seats, weren't always best.
- **Others found small gains from skipping stops.** Mei and others report savings of up to 8%, mostly with high demand.

## Limitations

- **We don't know where E Line riders get on and off.** Metro has the counts. Heavy crowding near downtown would hurt vans, as the table shows.
- **Our buses bunch less than real ones.** Metro says 26% of weekday E Line trips miss their spacing target. We likely understate what vans would gain.
- **The vans and garages aren't counted.** This plan needs about 80 vans running, against 18 buses today. Neither is the driving equipment.
- **Traffic isn't modeled.** Fifty vans an hour each way would add to Aurora Avenue and 3rd Avenue, where other bus lines also stop.
- **Bus costs are averages for all Metro buses.** The E Line's 60-foot buses likely cost more, which would favor vans.
- **An app that sorts riders at the curb** might do better than fixed tiers. We didn't test it.
- **Wheelchair users** need ramps, space and perhaps a helper. Our vans don't account for that.

## How to rerun this

From the repository folder, about 90 seconds in all:

1. `python library/datasets/king-county-metro-e-line-stops/fetch.py`
2. `python library/analysis/driverless-van-line-tiers/vans.py`
3. `python library/analysis/driverless-van-line-tiers/chart.py`

It writes tiers.csv, what_ifs.csv and van_price.csv.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stops, distances, times, buses an hour | [Dataset](../../datasets/king-county-metro-e-line-stops/README.md) | stops.csv and trips_by_hour.csv | 2026-12-29 | TODO |
| 13,413 weekday rides; 26% of trips miss their spacing target | [Dataset](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_ridership.csv and metro_route_reliability.csv | 2026-12-29 | TODO |
| 20% of transit trips start from 6:45 to 8:45 a.m. (range 13% to 28%) | [Dataset](../../datasets/nhts-2022-transit-time-of-day/README.md) | transit_window_share.csv, all trips | 2026-12-29 | TODO |
| Bus cost per hour, with and without a driver | [Analysis](../transit-automation-and-route-bidding/README.md) | route_break_even.csv, on-street costs | 2026-12-29 | TODO |
| Robotaxi running cost, 72 cents a mile without the car | [Analysis](../cost-per-seat-by-mode/README.md) | Method | 2026-12-29 | TODO |
| Waiting valued at twice riding | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | $38.80 and $19.40 an hour | 2026-12-29 | TODO |
| Skip-stop service: savings up to 8% | Mei, Gu, Cassidy and Fan: https://arxiv.org/pdf/2011.12674 | Abstract | 2026-12-29 | TODO |
| Smaller driverless vehicles: costs down up to 3.1%, less waiting | Huang, Kockelman and Truong (2021), authors' copy: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB21savcorridorsizingofvehiclesyantao.pdf | Abstract | 2026-12-29 | TODO |
