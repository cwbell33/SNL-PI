---
title: "Five fixes to speed up the RapidRide C Line: a draft recommendation"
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
framework: Benefit-cost analysis of riders' time saved, on routes from frequency-based transit assignment with optimal strategies
framework_source: Spiess, H. and Florian, M. (1989), "Optimal strategies: A new assignment model for transit networks", Transportation Research Part B 23(2), 83-102
code: [npv.py, counted_riders_check.py, diagrams.py]
---

## Bottom line

- **Question:** Which small street fixes on the C Line's route are worth their cost?
- **Answer so far:** Start with 3rd Ave. Signal changes there would cost about $3.4 million and be worth about $3.5 million more than they cost. Study a buses-first signal at the West Seattle Bridge before building it. The other three do not pay for themselves.
- **How sure we are:** Low to medium. Costs are our estimates from similar projects, and how much time each fix would recover is an assumption.
- **Still open:** How much time each fix really recovers, what an engineer says about the bridge signal, and what happens to West Seattle's buses after light rail opens.

**This is a draft for review, not a position of the institute.**

**Corrected 2026-12-21.** The first draft counted the time riders spend getting on and off as time these fixes could recover. They cannot. Taking it off lowers all five together from +$7.4 million to −$2.8 million, and 3rd Ave from +$8.2 million to +$3.5 million. The advice on Avalon Way, Westlake Ave and Blanchard and Lenora changed as a result.

**Also corrected 2026-12-21.** We had missed that most of Blanchard and Lenora already has bus and turn lanes from 6 to 9 a.m. and 3 to 7 p.m., by City records. Our value for that fix, and so for all five together, is too high; we have not recalculated it. That fix already cost more than it returned, so the advice stands.

## Recommendation

1. **Fix 3rd Ave first.** The City and Metro should pay for signal changes and faster boarding between Columbia St and Virginia St. It helps 15 other Metro routes as well as the C Line, and pays off if it recovers a little over a quarter of the time lost there to traffic and signals. At our high cost of $12.2 million it would lose about $7.4 million at half recovered, so scope it tightly.
2. **Study a buses-first signal at the West Seattle Bridge exit to SR 99.** Build it only if the study finds it safe and able to recover about 40% of the time buses lose there northbound. Little of that loss is boarding, so the correction barely changes it.
3. **Do not build Avalon Way, Westlake Ave or Blanchard and Lenora for this reason alone.** At half the lost time recovered they cost more than they return, even at our low cost. Most of the time lost there is boarding. Blanchard and Lenora already have rush-hour bus lanes, so the open question there is longer hours, not new lanes.
4. **Do not widen the ramp to SR 99.** It would return about 16 cents per dollar.

## Finding

### Where the time goes

![Minutes the C Line loses on each stretch, by direction and time of day](where_time_is_lost.png)

A northbound trip loses 5.6 minutes in the morning and 8.2 in the afternoon between Avalon Way and South Lake Union, compared with late-evening trips. This includes boarding. In the morning, half of that is on the way from Avalon Way over the bridge and SR 99 to the waterfront.

### What each fix is worth

![Net present value of each fix if a quarter, half or three quarters of the lost time is recovered](net_value.png)

| Fix | Cost to build: middle (low to high) | Net value, half recovered | Return per dollar | Pays off if it recovers |
| --- | --- | --- | --- | --- |
| 3rd Ave: signals and faster boarding | $3.4 million ($1.1 to $12.2 million) | +$3.5 million | $1.82 | 27% |
| Bridge: buses-first signal, northbound | $3.5 million ($1.5 to $7.0 million) | +$0.9 million | $1.22 | 41% |
| Avalon Way: queue jumps and short bus lanes | $2.3 million ($0.9 to $4.5 million) | −$1.9 million | $0.28 | cannot |
| Westlake Ave: finish and enforce bus lanes | $3.0 million ($1.7 to $4.3 million) | −$3.2 million | $0.15 | cannot |
| Blanchard and Lenora: bus priority | $2.5 million ($1.7 to $3.3 million) | −$2.2 million | $0.30 | cannot |
| **All five** | **$14.7 million ($6.8 to $31.4 million)** | **−$2.8 million** | **$0.84** | **60%** |
| Widen the ramp instead of the signal | $26 million ($18 to $38 million) | −$25 million | $0.16 | cannot |

Net value is benefits minus building and upkeep costs, over 30 years at a 7% discount rate. It counts every bus that uses the street, not only the C Line. The other columns use the middle cost. "Recovered" means a share of the lost time that is not boarding.

Boarding is an estimated 6% of the riders' time lost at the bridge, 43% on 3rd Ave, 57% on Blanchard and Lenora, 69% on Avalon Way and 89% on Westlake Ave, counting all buses ([boarding_share.csv](boarding_share.csv)). Any gain from faster boarding on 3rd Ave itself is not counted.

### How the bridge signal would work

![Drawing of buses waiting in the ramp queue today, and going first with a signal](how_the_signal_works.png)

The bridge's bus lane runs beside the exit lane, then ends where the ramp to northbound SR 99 begins. Buses join the car queue on a one-lane ramp of about 2,400 feet. A signal would hold cars on the exit lane for a short time so buses go first onto a clear ramp. The [map of the site](../puget-sound-bus-route-market-share/ramp_sketch.png) shows where.

We infer the queue from the timetable and the lane layout; we have not measured it. We found no signal like this in a similar place.

### What changes the answer

Net value of all five fixes and of the first two, at the middle cost with half the lost time recovered, unless stated:

| Case | All five | 3rd Ave and bridge signal |
| --- | --- | --- |
| **Main case** | **−$2.8 million** | **+$4.4 million** |
| Only a quarter of the lost time recovered | −$10.3 million | −$1.9 million |
| High cost | −$23.0 million | −$10.5 million |
| Low cost | +$6.6 million | +$9.6 million |
| West Seattle buses change in 2035, when light rail is due | −$4.6 million | +$2.9 million |
| Buses unchanged for 30 years | +$1.5 million | +$8.0 million |
| Riders from our travel model instead of counts | +$1.3 million | +$7.9 million |
| 3.1% discount rate | +$1.8 million | +$9.1 million |
| Boarding is quicker: 1.5 seconds a rider, not 3 | +$1.2 million | +$6.6 million |
| Boarding not taken off (the first draft) | +$7.4 million | +$9.4 million |

**Light rail matters most for the bridge.** Sound Transit now expects to open West Seattle Link in 2035. A county adviser said in 2024 that West Seattle's bus routes would not be changed until Ballard Link opens, then expected in 2039. We use 2039 and count nothing for the bridge or Avalon Way after it.

### Strongest counterargument

3rd Ave already has bus lanes and boarding through all doors. The time left, after boarding, may be hard to recover. If signals give back only a quarter of it, the top recommendation falls just short of paying. A trial on a few blocks, timed before and after, would settle this cheaply.

## Local fit

- **Similar work here has saved time.** The Rainier Ave S bus lane cut transit travel time by 11% to 17% for about $5.8 million, and SDOT reports faster eastbound trips after the Denny Way bus lanes.
- **The City is already considering two of these.** An April 2026 SDOT memo lists Westlake Ave and Lenora and Blanchard among candidate transit corridors.
- **The value to other routes is checked against counts.** Riders counted on board give 284 hours saved a weekday, against 406 from our travel model ([counted_riders_check.csv](counted_riders_check.csv)). We use the counts.

## Limitations

- **The share of time recovered is assumed,** not predicted. We take off boarding time first.
- **Boarding time is estimated,** not measured: 3 seconds for each rider getting on or off and 10 seconds for each stop made. These are our assumptions, and the result is sensitive to them.
- **Costs are ours,** from similar projects, not an engineer or agency. The method is in the [market share analysis](../puget-sound-bus-route-market-share/README.md) under "What would the fixes cost?".
- **Other buses are assumed to lose as much time as the C Line** on the same street. The other routes' own timetables were not checked.
- **Avalon Way's value includes a few blocks near the waterfront** that its fix would not touch, so it is somewhat too high.
- **Route 121 is missing** from the rider counts, which makes the counted benefits slightly low.
- **Left out:** delay to drivers, weekends, reliability, and growth in riders. Delay to drivers could be large at the bridge.
- **The 2039 date is second-hand,** from a 2024 blog report of a public meeting. No bus plan has been adopted that we found.

**To rerun:** run the market share analysis through `cline_costs.py`, then `counted_riders_check.py`, `npv.py` and `diagrams.py` here (about a minute). Results are in [npv.csv](npv.csv) and [npv_package.csv](npv_package.csv).

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Minutes lost, costs of each fix, rider hours from the model | [puget-sound-bus-route-market-share](../puget-sound-bus-route-market-share/README.md) | cline_stretches.csv; cline_costs.csv; cline_package.csv | 2026-12-21 | TODO |
| Riders on board by stop, 2026 | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) | departingLoad, tripBoardings, period 261 | 2026-12-21 | TODO |
| Rainier Ave S cost and time savings; candidate corridors | Seattle Department of Transportation memo to the Mayor on Executive Order 2026-01, 17 April 2026, https://publicola.com/wp-content/uploads/2026/04/EO-Denny-Implementation-Memo-04_17_2026_Final.pdf | Appendix C | 2026-12-21 | TODO |
| Denny Way bus lane results | Seattle Department of Transportation, 9 December 2026, https://sdotblog.seattle.gov/2026/12/09/denny-way-bus-lane-travel-data/ | Travel times | 2026-12-21 | TODO |
| West Seattle Link due to open in 2035, not 2032 | Sound Transit, 13 August 2026, https://content.govdelivery.com/accounts/WASOUND/bulletins/424e15a | Opening date | 2026-12-21 | TODO |
| West Seattle bus routes not changed until Ballard Link opens in 2039 | Seattle Transit Blog, 17 December 2024, https://seattletransitblog.com/2024/12/17/ridership-patterns-for-rapidride-h-line/ | July 2024 town hall | 2026-12-21 | TODO |
| Bus lanes already on Blanchard and Lenora, and their hours | Seattle Department of Transportation, Transit Lanes, https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Transit_Lanes/FeatureServer/1 | BlockName, ClassAndTiming, GPRestrictedTimes | 2026-12-21 | TODO |
| Ramp and exit lane lengths | OpenStreetMap contributors (ODbL), https://www.openstreetmap.org | ramp_sketch.py in the market share analysis | 2026-12-21 | TODO |
| 3rd Ave has boarding through all doors | TODO: from a search summary, not opened | TODO | 2026-12-21 | TODO |
| Optimal strategies assignment | Spiess and Florian (1989), https://doi.org/10.1016/0191-2615(89)90034-9 | TODO page (paper not opened) | 2026-12-21 | TODO |
