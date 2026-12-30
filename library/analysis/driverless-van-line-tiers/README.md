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
code: [vans.py, pods.py, chart.py]
---

## Bottom line

- **The vans are a good idea. The many tiers aren't,** in our tests on a busy line (RapidRide E Line) and a quieter one (Route 270).
- **The quieter line gains more.** On Route 270 in the morning rush, vans would cut the average trip from 31 minutes to 24, for today's operating cost. On the E Line they'd cut it from 26 to 22.
- **Most of the gain on Route 270 is waiting.** A van would come about every 3 minutes, against a bus every 15.
- **Off-peak, vans could also save money.** At midday on Route 270, half of today's cost would still give shorter trips than today: 23 minutes against 27.
- **Extra tiers beat one tier in only 2 of 23 cases,** by half a minute or less. A van with few people aboard already skips most stops.
- **It hinges on cheap vans.** We guess $40 an hour each. In the busiest hours vans lose their edge over driverless buses at somewhere between $50 and $70.
- **Four-seat pods like Zoox's work best as rush-hour helpers.** Half the vans plus hired pods gave about the same trip times as a full set of vans. Pods alone ran out of seats in Route 270's evening rush, unless they were very cheap.
- **How sure we are:** medium on tiers, because the result held when we changed our assumptions. Low on van costs, which are our guess. Route 270 is too new to have its own rider counts.

## Question

If driverless vans ran a fixed line like a bus, would splitting them into many tiers, each with its own stops, get riders there faster? Does the answer change on a quieter line?

## Finding

![Average waiting and riding time on two lines, by type of service](figure-tiers.png)

### A quieter line: Route 270, University District to Bellevue

![Where the vehicles would be on Route 270 at one moment, today and with vans](figure-route-270.png)

All at today's operating cost, unless noted:

| When and where | Service | Minutes between | Wait | Ride | Total, minutes |
| --- | --- | --- | --- | --- | --- |
| Morning rush to Bellevue | Today's buses | 15 | 7.7 | 23.0 | 30.8 |
| | Driverless buses | 9 | 4.5 | 22.5 | 27.1 |
| | **Vans, 1 tier** | 3 | 2.1 | 22.0 | **24.1** |
| Evening rush to the U District | Today's buses | 15 | 7.7 | 25.2 | 32.9 |
| | Driverless buses | 9 | 4.5 | 24.5 | 29.0 |
| | **Vans, 1 tier** | 3 | 2.0 | 23.6 | **25.6** |
| Midday to Bellevue | Today's buses | 15 | 7.6 | 19.7 | 27.3 |
| | Driverless buses | 9 | 4.5 | 19.2 | 23.6 |
| | **Vans, 1 tier** | 3 | 2.0 | 18.6 | **20.5** |
| | Vans at half the cost | 7 | 4.1 | 18.9 | 23.0 |

- **Buses here have room to spare.** Route 271, which the 270 partly replaced, crossed the lake with 11 to 25 people on an average weekday bus from 5 a.m. to 7 p.m. An average Metro bus has about 43 seats.
- **The evening rush is the hard part.** Half the budget isn't enough then: vans fill up and leave people behind. The 270 also has 4 buses an hour where the 271 had about 5, so its evening buses may run fuller.
- **The ride barely changes.** The lake crossing is already nonstop, and few people use the stops on Bellevue Way. There is little left for an express to skip.
- **It takes more vehicles.** About 18 to 22 vans would run at rush hour, against 4 or 5 buses.

### A busy line: the E Line, rush hour to downtown

| Service | Tiers | Vehicles an hour | Wait | Ride | Total, minutes | Stops per trip |
| --- | --- | --- | --- | --- | --- | --- |
| Today's buses | 1 | 10 | 3.6 | 22.5 | 26.0 | 26 |
| Driverless buses | 1 | 18 | 2.5 | 21.7 | 24.2 | 20 |
| **Vans, 1 tier** | 1 | 49 | 1.3 | 20.5 | **21.8** | 11 |
| Vans, plus 2 downtown expresses | 3 | 51 | 1.4 | 20.5 | 22.0 | 10 |
| Vans, plus 4 downtown expresses | 5 | 52 | 1.4 | 20.6 | 22.0 | 10 |
| Vans, nonstop between 3 zones | 6 | 82 | 2.6 | 20.1 | 22.7 | 7 |
| Vans, nonstop between 5 zones | 15 | 100 | 4.3 | 20.0 | 24.3 | 6 |

With one tier, a van stops only where someone wants on or off. Vans still bunch, but one comes about every 74 seconds.

**Why tiers don't pay**

- **There isn't much stop time left to save.** Even 15 nonstop tiers cut the E Line ride by half a minute. They add 3 minutes of waiting.
- **Most of the ride is traffic and signals.** Cutting driving time 20% with bus lanes and signals saves vans about 4 minutes on either line. That beats any tier plan, and costs less to run.

### Smaller still: 4-seat pods that also give private rides

What if pods like Zoox's gave private rides most of the day and joined the line at rush hour? Average trip in minutes, all at today's operating cost:

| When and where | Today's buses | Vans only | Half the vans, plus pods at $22 | Pods only at $22 | Pods only at $12 |
| --- | --- | --- | --- | --- | --- |
| E Line, morning rush | 26.0 | 21.8 | 21.2 | 21.5 | **19.9** |
| E Line, midday | 20.0 | 15.8 | 15.3 | 14.7 | **14.1** |
| Route 270, morning rush | 30.8 | 24.1 | 23.8 | 23.4 | **22.4** |
| Route 270, evening rush | 32.9 | 25.6 | 26.0 | 34.8 | **23.8** |
| Route 270, midday | 27.3 | 20.5 | 20.2 | 19.6 | **18.9** |

- **The mix halves the vans an agency must buy.** In Route 270's evening rush, about 10 vans and 20 hired pods do the work of 22 vans. The pods earn their keep on private rides the rest of the day.
- **Pods have to be paid what they'd earn elsewhere.** Running one on the line costs about $12 an hour. But private rides are busy at rush hour too. In Chicago, Uber and Lyft carry about 32% more rides at 8 a.m. than in an average weekday hour, and 43% more at 5 p.m. We estimate $22 an hour to match that income.
- **Four seats are the weak point at rush hour.** At $22, pods alone can't carry Route 270's evening riders. At $30, they also fail in both morning rushes (pods.csv).
- **On the line itself, pods do best at quiet times,** the reverse of the plan. Small vehicles suit few riders.

**Could a congestion charge on private rides help?** Yes, because it lowers what a pod gives up by working the line. The price to hire one at 5 p.m., if pods on the line are exempt:

| Charge on private robotaxis | Price to hire a pod, an hour | Route 270, evening rush, pods only |
| --- | --- | --- |
| None | $23 | Leaves people behind |
| 25 cents a mile, our [proposal's](../../questions/robotaxi-congestion-charge-and-shuttles/README.md) top price | $19 to $21 | Borderline: 25.1 minutes at $18, but crowded at $20 |
| $1 a mile | $14 to $16 | Works: 24.0 to 24.4 minutes |

- **The mix of vans and pods gains less.** It already works at $22, and each $2 off saves riders about 20 seconds.
- **The exemption matters more than the price.** A pod on the line drives about 17 miles an hour, against 9 for private rides. Charged 25 cents a mile, it would pay about $4.25 an hour. That would wipe out the discount.
- **The proposal now exempts it.** As of December 30, 2026, any vehicle running a public route under contract is free of the charge. Before, only buses, vanpools and large shuttles were.
- **This isn't a reason for a $1 charge by itself.** We chose 25 cents after counting [safety](../robotaxi-safety-vs-delay/README.md). We haven't added this benefit to that comparison.

**What Zoox can't do yet.** These look like early limits, not permanent ones, but we found no dates for lifting them. Its December 2026 application to carry paying riders in San Francisco rules out things this needs:

| Need | Zoox's plan |
| --- | --- |
| Crossing SR 520 | Only roads posted at 45 mph or less, though the vehicle can reach 75. Zoox says its federal exemption sets this limit. We didn't find it in the published notice |
| Running in all weather | Not in heavy rain, snow or ice |
| Strangers sharing a pod | No shared rides |
| Wheelchair users | Directed to other companies with accessible vehicles. Folding wheelchairs can ride |

Wheelchair access is the hardest one, because it takes a legal answer as well as a better vehicle. Federal rules say new vehicles that a transit agency buys or leases for a fixed route must be accessible, and companies it hires must meet the agency's standard. `TODO`: a lawyer should say whether accessible vans on the same line would be enough.

### When does it change?

Total minutes in the morning rush, with a minute of waiting counted as two:

| What if | E Line: today | Driverless buses | Vans, 1 tier | Vans, 3 tiers | Route 270: today | Driverless buses | Vans, 1 tier | Vans, 3 tiers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base case | 29.6 | 26.6 | **23.0** | 23.4 | 38.5 | 31.6 | **26.2** | 26.8 |
| Half again as many riders | 31.1 | 27.0 | 24.2 | **24.0** | 38.8 | 32.0 | **26.3** | 27.2 |
| 40% fewer riders | 28.9 | 26.1 | **22.4** | 22.7 | 37.8 | 30.9 | **25.6** | 27.0 |
| Each stop costs 40 seconds | 30.8 | 27.2 | **21.5** | 21.7 | 39.2 | 31.7 | **25.6** | 27.0 |
| Traffic is much less predictable | 30.6 | 27.4 | **23.2** | 23.3 | 39.0 | 32.2 | **26.4** | 27.9 |
| Vans can't pass each other | 29.6 | 26.8 | **23.4** | 23.6 | 38.5 | 31.7 | **26.1** | 27.6 |
| Bus lanes and signals cut driving time 20% | 25.7 | 22.9 | **19.3** | 19.4 | 34.3 | 27.2 | **21.7** | 22.4 |
| Vans cost $25 an hour | 29.6 | 26.6 | **21.8** | 21.9 | 38.5 | 31.6 | **24.7** | 25.2 |
| Vans cost $60 an hour | 29.6 | 26.6 | 26.0 | **25.5** | 38.5 | 31.6 | **28.1** | 29.9 |
| Vans have 20 seats, $50 an hour | 29.6 | 26.6 | **23.7** | 24.2 | 38.5 | 31.6 | **27.0** | 28.6 |

- **Tiers come out ahead only on the E Line when vans are crowded:** with half again as many riders, or with fewer, costlier vans. The first is within the random error.
- **What vans can cost.** On the E Line, vans beat driverless buses at $60 an hour and lose at $70. On Route 270 that holds up to $70 in the morning, but only $50 in the evening rush. Past that, vans leave people behind (van_price.csv).

**Our reading:** quieter all-day lines are the better place to try vans, with bigger buses kept for crowded hours. We didn't test that mix.

**Changed on 2026-12-29:** the first version guessed 800 riders an hour on the E Line. Stop counts show about 450. That moved the E Line totals by up to a minute, and vans now hold up at $60 an hour there. The main result on tiers didn't change.

## Data

- [Stops and schedules](../../datasets/king-county-metro-stops-and-schedules/README.md), December 2026
- Riders by stop, from [Seattle Transit Blog's ridership tool](https://seattletransitridership.com), which republishes the agencies' automatic counts. E Line and Route 271: August 30, 2025 to March 27, 2026. Route 249: March 29 to August 29, 2025. The site states no terms for reusing the data, so the files aren't committed. They're described in a dataset [still in review](https://github.com/cwbell33/SNL-PI/pull/45).
- [Bus costs](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md), 2025, and [value of travel time](../../datasets/usdot-value-of-travel-time/README.md)

## Method

1. **Riders on the E Line:** counts of people getting on and off at each stop. We raise rush-hour counts 22%, because the busiest hour has 10 buses and the 5 to 9 a.m. average is about 8.
2. **Riders on Route 270:** it opened August 29, 2026, so it has no counts yet. We use Route 271 from the U District to Bellevue, which it replaced, and Route 249, which used Bellevue Way until then, for trips between there and downtown Bellevue. We apply the same 22%. People who stayed on the 271 past Bellevue count as getting off or on there.
3. **Who goes where:** counts don't say. We assume everyone aboard is equally likely to get off at each stop, in proportion to the count there.
4. **Driving time:** Metro's schedule, less time spent at stops, varied at random by trip.
5. **Stops:** 20 seconds each, plus 2 seconds a rider on a bus and 3 on a van. Our guesses.
6. **Riders take the first vehicle** that serves their trip and has room.
7. **Cost per vehicle hour, on the street only:** $174 for today's bus and $102 for a driverless one. A van is $40: $18 for remote staff, at one per five vans, and about $22 for other running costs, twice our robotaxi figure. Every trip out also pays for the trip back.
8. **Same budget:** each plan runs as many vehicles as today's cost allows. The script searches for each plan's best mix of tiers.
9. **Pods:** 4 seats, no standing, and the same stop times as a van. "Half the vans" means 23 an hour on the E Line and 9 on Route 270. Pods get the rest of the budget.
    - **$12 an hour:** the robotaxi's 72 cents a mile, at 17 miles an hour.
    - **$22 an hour:** 19 rides a day, or about 1.1 an hour at rush hour. Each brings in $19.79 and costs about $1.72 for energy, wear and cleaning. Add about $2.60 an hour for the same costs on the line.
    - **$30 an hour:** the $12, plus one remote worker for every five pods, as for vans.
10. **With a charge:** the low and high prices assume either that companies absorb it or that riders pay it. If riders pay, 21% of private rides go away at 25 cents and 33% at $1, from our [charge estimates](../robotaxi-charge-revenue/README.md) for morning commutes. pods.py prints the prices.
11. **Average of 40 simulated runs.** The random error is about 0.2 to 0.3 minutes, and more where vans overflow.

## Local fit

- **The framework transfers.** It was built for one busy corridor with many stops, which is what the E Line is. Route 270 is a looser fit: about 3 of its 8 miles run nonstop over the lake.
- **It agrees with earlier work.** Huang, Kockelman and Truong simulated a 5-mile corridor. Smaller driverless vehicles cut waiting and cut total costs by up to 3.1%, though the smallest, with 5 seats, weren't always best.
- **Others found small gains from skipping stops.** Mei and others report savings of up to 8%, mostly with high demand.

## Limitations

- **Route 270's riders are borrowed from other routes.** It runs less often than the 271 did and uses a different street. Real counts could differ.
- **More frequent service would draw more riders.** We hold riders fixed, which understates crowding and benefits.
- **Our buses bunch less than real ones.** Metro says 26% of weekday E Line trips miss their spacing target. We likely understate what vans would gain on the E Line.
- **The vans and garages aren't counted.** The E Line would need about 80 vans running, against 18 buses today. Neither is the driving equipment.
- **Pod prices are guesses.** Zoox publishes no costs. The $22 mixes Waymo's rides per car with a fare from Morgan Stanley and Chicago's hours. A Seattle company could ask for much more, or less.
- **Strangers may not want to share a small pod.** In Chicago, 5.5% of riders agreed to share in 2025.
- **Tolls aren't counted.** `TODO`: check whether vans on SR 520 would be exempt.
- **Traffic isn't modeled.** Fifty vans an hour each way would add to Aurora Avenue and 3rd Avenue, where other bus lines also stop.
- **Bus costs are averages for all Metro buses.** The E Line's 60-foot buses likely cost more, which would favor vans.
- **An app that sorts riders at the curb** might do better than fixed tiers. We didn't test it.
- **Wheelchair users** need ramps, space and perhaps a helper. Our vans don't account for that.

## How to rerun this

From the repository folder, about two and a half minutes in all. The second step downloads the rider counts if they aren't there:

1. `python library/datasets/king-county-metro-stops-and-schedules/fetch.py`
2. `python library/analysis/driverless-van-line-tiers/vans.py`
3. `python library/analysis/driverless-van-line-tiers/pods.py`, about a minute more
4. `python library/analysis/driverless-van-line-tiers/chart.py`

It writes tiers.csv, what_ifs.csv, van_price.csv, pods.csv and pod_price.csv.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stops, distances, times, buses an hour | [Dataset](../../datasets/king-county-metro-stops-and-schedules/README.md) | stops.csv and trips_by_hour.csv | 2026-12-29 | TODO |
| 26% of weekday E Line trips miss their spacing target | [Dataset](../../datasets/king-county-metro-route-ridership/README.md) | metro_route_reliability.csv | 2026-12-29 | TODO |
| Riders on and off by stop, E Line and Routes 271 and 249; 11 to 25 people aboard Route 271 at the lake | Seattle Transit Blog ridership tool: https://seattletransitridership.com | CSV download by stop, service changes 253 and 251; departingLoad after Clyde Hill's NE 8th St & 92nd Ave NE | 2026-12-29 | TODO |
| Route 270 opened August 29, 2026, replacing part of Route 271 | King County Metro: https://kingcounty.gov/en/dept/metro/routes-and-service/service-change | New Route 270; revised Route 249; deleted Route 271 | 2026-12-29 | TODO |
| Metro buses average 43 seats | [Dataset](../../datasets/ntd-bus-costs-drivers-and-contractors/README.md) | seats_2025.csv, King County, bus, run by the agency | 2026-12-29 | TODO |
| Bus cost per hour, with and without a driver | [Analysis](../transit-automation-and-route-bidding/README.md) | route_break_even.csv, on-street costs | 2026-12-29 | TODO |
| Robotaxi running cost, 72 cents a mile without the car | [Analysis](../cost-per-seat-by-mode/README.md) | Method | 2026-12-29 | TODO |
| Waiting valued at twice riding | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | $38.80 and $19.40 an hour | 2026-12-29 | TODO |
| Skip-stop service: savings up to 8% | Mei, Gu, Cassidy and Fan: https://arxiv.org/pdf/2011.12674 | Abstract | 2026-12-29 | TODO |
| Smaller driverless vehicles: costs down up to 3.1%, less waiting | Huang, Kockelman and Truong (2021), authors' copy: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB21savcorridorsizingofvehiclesyantao.pdf | Abstract | 2026-12-29 | TODO |
| Zoox's San Francisco plan: roads posted at 45 mph or less; no heavy rain, snow or ice; no shared rides; wheelchair users directed to other companies; folding wheelchairs can ride | Zoox, Advice Letter 1 to the California Public Utilities Commission, December 18, 2026: https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/consumer-protection-and-enforcement-division/documents/tlab/av-programs/zoox-advice-letter-001---driverless-deployment-application.pdf | Operating limits; passenger safety plan, on shared rides and wheelchair-accessible vehicles | 2026-12-29 | TODO |
| Zoox: four seats, top speed 75 mph | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | vehicles.csv | 2026-12-29 | TODO |
| New vehicles for a public fixed route must be accessible; contractors must meet the agency's standard | 49 CFR 37.71 and 37.23: https://www.law.cornell.edu/cfr/text/49/37.71 and https://www.law.cornell.edu/cfr/text/49/37.23 | Paragraph (a) of each | 2026-12-29 | TODO |
| Uber and Lyft rides by hour; 5.5% agreed to share | [Dataset](../../datasets/chicago-pooled-rides/README.md) | by_hour.csv, Monday to Friday; by_year.csv | 2026-12-29 | TODO |
| 19 rides a day per car; $19.79 a ride | [Analysis](../driverless-taxi-cost-outlook/README.md) | The assumptions; fare table, 2025 | 2026-12-29 | TODO |
| Charge of 10 to 25 cents; robotaxi commutes lost: 21% at 25 cents, 33% at $1; who is exempt | [Proposal](../../questions/robotaxi-congestion-charge-and-shuttles/README.md) and [analysis](../robotaxi-charge-revenue/README.md) | Proposal steps 3 and 4; table by price | 2026-12-30 | TODO |
