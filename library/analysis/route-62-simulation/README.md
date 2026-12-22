---
title: Can signals make Route 62 faster cheaply? A street simulation from Denny Way to N 45th St, 2026
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
topic: transportation
level: city
kind: descriptive
code: [network.py, simulate.py, compare.py, value.py, chart.py]
---

## Bottom line

- **Question:** What cheap changes to signals and stops would speed up Route 62, once we simulate the signals and traffic instead of assuming a saving?
- **Answer so far:** Have nine signals hold a green a few seconds longer for an approaching bus. That saves about 0.9 minutes a trip, with no measurable delay to drivers. Moving three stops past their signals may bring it to about 1.1 minutes.
- **What it is worth:** Holding greens would cost an estimated $0.9 to $1.7 million and return $2.20 to $4.10 per dollar over 30 years.
- **How sure we are:** Medium that holding greens beats the other signal changes we tried. Low on the exact minutes: the City's signal timings are not public, and our simulated buses run faster than real ones.
- **Still open:** The City's real timings, and more real bus trips to check against.

## Finding

![Minutes saved for Route 62 and delay added for drivers under eight changes](what_works.png)

**Hold greens, but do not cut cross streets short.** Many bus priority systems do both. In our simulation, cutting short at the same nine signals saves the bus no clear extra time and costs drivers about 220 hours of delay a weekday.

**Leave Fremont's two signals alone.** Priority at N 34th St and Fremont Pl causes most of the harm to drivers (about 540 hours a weekday when tested alone) and saves Route 62 little. We also found no clear gain at Mercer St and Denny Way.

| Change | Minutes saved per trip | Rider hours saved a weekday, Routes 62, 31, 32 and 40 | Driver hours added a weekday |
| --- | --- | --- | --- |
| **Hold greens at 9 signals** | 0.9 | 34 | None measurable |
| **Hold greens and move 3 stops** | 1.1 | 42 | None measurable |
| The same, with boarding a third faster (assumed) | 1.7 | 67 | None measurable |
| Hold greens and cut cross streets short, 9 signals | 1.0 | 38 | 224 |
| Hold and cut short, all 14 signals | 1.4 | 55 | 710 |
| Remove one stop each way on Stone Way | 0.1, within the noise | 4 | None measurable |
| Sensors at the two fixed-time signals | None | None | None clear |

A simulated trip takes 17 to 21 minutes today, so 1.1 minutes is about 6%. [results.csv](results.csv) has each route, direction and part of the day.

![Map of the nine signals and three stops](where.png)

### What it would cost and return

| Holding greens at 9 signals | Low cost | High cost |
| --- | --- | --- |
| Cost to build | $0.9 million | $1.7 million |
| Value to riders and Metro, 30 years at 7% | $4.6 million | $4.6 million |
| Value per $1 | $4.10 | $2.20 |
| Value per $1, riders' time only | $2.60 | $1.40 |

- **Metro's part of the value is real only if it shortens the timetable.** The last row leaves it out.
- **We have no price for moving a stop.** The three moves add about $1.0 million in value, so they pay only if each costs under about $0.3 million. That gain is uncertain.
- We do not count the small time savings the simulation shows for drivers.

### Does the answer depend on our guesses?

| Test | Minutes saved by holding greens |
| --- | --- |
| Main case | 0.9 |
| Only the 7 runs not used to choose the signals | 1.0 |
| Longer signal cycles today | 1.1 |
| Buses noticed only 10 seconds away, as with older equipment | 0.7 |

None of these showed measurable harm to drivers.

### What to do

1. **Ask the City for the timing plans at these nine signals.** This is the largest gap in our work.
2. **Try holding greens first, switched on and off by week,** and measure buses and cars. Portland tested its system this way.
3. **Move the three stops when the street is already being rebuilt:** northbound at Roy St and N 40th St, southbound at Aloha St.
4. **Do not pay for cutting cross streets short, or for priority at Fremont's two signals.**

## How we did it

- **Streets:** lanes, turn lanes and signals from OpenStreetMap, with bus lanes corrected from City records.
- **Traffic:** 89 City counts by direction. Trips are the likeliest set that matches the counts. By the usual engineering test (GEH under 5), 89% to 90% of counts match; 85% is the common standard.
- **Signals:** our own controller. It sets the cycle from traffic, leaves time to walk across, and gives unused side-street green back to the main street where the City lists sensors.
- **Buses:** Routes 62, 31, 32 and 40 at their scheduled times, with counted riders at each stop.
- **Runs:** three hours of the day, 12 runs each. Every option gets the same cars, buses and signal starting points.
- **Holding a green:** the signal follows a bus from 90 seconds away, guesses its time at the stop, and holds up to 15 seconds.

### Check against real buses

[check.csv](check.csv) compares the simulation stretch by stretch.

- **It runs fast.** Simulated trips are 8% to 18% quicker than the timetable. Stretches are within half a minute in 13 of 27 cases and within a minute in 19.
- **Stone Way is the weakest part:** 0.8 to 2.1 minutes too fast in each case. We are probably missing delay there.
- **Real evening buses were slower still:** about 21 minutes northbound against 19 simulated, and 22 southbound against 17.5. That rests on 3 to 6 buses per stretch, all on Monday, 21 December 2026.

## Limitations

- **Signal timings are ours, not the City's.** So are the order of greens at the bridge and how signals line up with each other.
- **Bridge openings are not simulated.** Neither are crashes, deliveries or parking.
- **Downtown is left out.** Nothing south of Denny Way is tested.
- **Few real buses so far,** from Christmas week, and none yet from the morning or midday.
- **Each rush hour stands for its whole period.** That overstates driver delay in quieter hours.
- **Older counts:** some date from 2015 to 2021, scaled to recent levels.
- **Costs are ours:** $0.1 million a signal at the low end, the City's budget for a whole corridor at the high end.
- **Boarding a third faster is an assumption,** not a tested project.
- **The ranges on the chart cover chance between runs only,** not errors in the model.

**To rerun:** `fetch.py` in the two datasets below, `street_inventory.py` in [route-62-walkthrough](../route-62-walkthrough/README.md), then `network.py`, `simulate.py buses`, `simulate.py test 1 12`, `compare.py`, `value.py` and `chart.py`. The full test takes over half an hour on a fast computer.

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Signals, bus lanes and traffic counts | [seattle-signals-bus-lanes-counts-route-62](../../datasets/seattle-signals-bus-lanes-counts-route-62/README.md) | signals.csv, bus_lanes.csv, traffic_counts.csv | 2026-12-21 | TODO |
| Real bus times | [route-62-live-bus-positions](../../datasets/route-62-live-bus-positions/README.md) | raw/positions.csv | 2026-12-21 | TODO |
| Riders by stop | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) | Routes 62, 31, 32, 40, period 261 | 2026-12-21 | TODO |
| Scheduled times and trips | [bus-delay-candidates](../bus-delay-candidates/README.md) | lost_time.py | 2026-12-21 | TODO |
| Streets, lanes and signal places | © OpenStreetMap contributors, https://www.openstreetmap.org/copyright | Map data along the route | 2026-12-21 | TODO |
| Simulation software | Eclipse SUMO 1.29, https://eclipse.dev/sumo/ | Program | 2026-12-21 | TODO |
| Following buses early; on and off field test | Cesme and others, 2025, Transportation Research Record, https://doi.org/10.1177/03611981251337467 | Portland field test | 2026-12-21 | TODO |
| How trips are estimated from counts | Van Zuylen and Willumsen, 1980, Transportation Research Part B. TODO: paper not opened | TODO | TODO | TODO |
| Cycle length ranges | Seattle Department of Transportation, Pedestrian Signal Timing Policy, January 2021. TODO: from a search summary; the document refused us, https://seattle.gov/Documents/Departments/SDOT/TechnologyProgram/Pedestrian_Signal_Timing_Policy_January_2021_signed.pdf | TODO | 2026-12-21 | TODO |
| GEH under 5 at 85% of counts as a common standard | TODO: source to add | TODO | TODO | TODO |
| Unit costs | [cline_cost_comparables.csv](../puget-sound-bus-route-market-share/cline_cost_comparables.csv) | SDOT memo rows | 2026-12-21 | TODO |
| Value of riders' time and bus hours | [route-62-walkthrough](../route-62-walkthrough/README.md) | value.py | 2026-12-21 | TODO |
