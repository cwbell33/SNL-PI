---
title: Route 62 street by street, where riders lose time and which fixes would pay off, 2026
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
topic: transportation
level: city
kind: descriptive
code: [street_inventory.py, value.py, diagram.py]
---

## Bottom line

- **Question:** Why is Route 62 slow and late between downtown and Wallingford, and what is worth fixing?
- **Answer so far:** No single choke point explains it. The best cheap fix is having nine signals on Dexter Ave, at the Fremont Bridge and on Stone Way hold a green for buses. We tested that in a [street simulation](../route-62-simulation/README.md), which replaces the signal estimates on this page. The case for new bus lanes here is weaker than we first said.
- **How sure we are:** Low. Benefits and costs are so close that a modest error in either flips the answer.
- **Corrected 2026-12-21:** City records show bus lanes already on parts of Blanchard, Lenora and the way to the Fremont Bridge from the north. We had missed them. Details are under "What each fix is worth".
- **Still open:** Where exactly buses wait. That needs Metro's bus location records or time on the street.

## Finding

![Map of Route 62 with rider hours lost, cost and value of five fixes](where_and_what.png)

### What slows it down

[stretches.csv](stretches.csv) has each stretch. In the afternoon, northbound:

| Stretch | Minutes lost | Of that, boarding | Signals | Bus lane today |
| --- | --- | --- | --- | --- |
| 3rd Ave & Union St to Dexter & Roy | 3.9 | 1.4 | 18 | Rush hours on most of Blanchard and Lenora; a short piece on Dexter |
| Dexter & Roy to N 35th & Fremont | 3.8 | 1.5 | 4 | Short pieces near the bridge |
| N 35th & Fremont to N 45th & Stone Way | 3.8 | 1.4 | 6 | None northbound; about 160 feet westbound on N 35th St |

- **About a third is people getting on and off,** by our estimate. Bus lanes do not fix that. Traffic and signals are the likely cause of the rest.
- **Bridge openings are not the main daily slowdown.** The timetable's slowest hours from Dexter to Fremont are 4 to 6 p.m., reported to be when the bridge stays closed to boats. That points to queues of cars. Openings probably still make buses late at other times.
- **Most of Dexter has no room for a bus lane.** It has one lane each way with bike lanes. Most stops are already islands that let the bus stay in its lane. The wider ends, near Denny Way and near the bridge, are where a lane could fit.
- **Bus lanes stop short of the bridge,** by about 620 feet on the north side and 370 feet on the south, according to Seattle Transit Blog in December 2025.

### What each fix is worth

**Corrected 2026-12-21, existing bus lanes:** the table's bus lane rows assume there are none today. [City records](../../datasets/seattle-signals-bus-lanes-counts-route-62/README.md) show otherwise, so treat these values as too high until they are redone:

- **Blanchard St, 3rd Ave to about 8th Ave, and Lenora St, 4th to 6th Ave:** bus and turn lanes from 6 to 9 a.m. and 3 to 7 p.m. Parts of Lenora have them all day. What is left to add is mostly midday hours.
- **Toward the Fremont Bridge from the north:** bus and turn lanes at all hours on Fremont Pl and the 3400 block of Fremont Ave, installed in August 2025. N 35th St has a short one too.

**Signal rows:** these assumed a quarter of the lost time is recovered. The [simulation](../route-62-simulation/README.md) tests signals directly; use it instead.

**Corrected 2026-12-21, boarding:** the shared project first showed $1.05 per dollar. That borrowed Route 62's boarding share for the C Line and Route 40; their own is higher.

| Fix | Cost to build (range) | Value less cost, 30 years at 7% | Value per $1 |
| --- | --- | --- | --- |
| Dexter Ave, Mercer St to the bridge: signal priority | $1.0 million ($0.4 to $1.7 million) | +$0.1 million | $1.10 |
| Fremont Bridge: bus lanes on both approaches | $1.7 million ($0.8 to $3.3 million) | +$0.2 million | $1.08 |
| Fremont and Stone Way: signal priority, fewer stops | $1.7 million ($0.6 to $3.3 million) | $0 | $1.00 |
| Dexter Ave, Denny Way to Mercer St: bus lanes | $2.2 million ($0.9 to $3.6 million) | −$0.9 million | $0.67 |
| Blanchard and Lenora: bus lanes, counting Route 62 only | $2.7 million ($1.7 to $3.7 million) | −$1.2 million | $0.63 |
| **Blanchard and Lenora: one project for Routes 62 and 40 and the C Line** | same | **−$0.3 million** | **$0.91** |

- We assume bus lanes recover half of the lost time that is not boarding, and signals and stops a quarter.
- All five, without sharing: $9.3 million to build, and $1.9 million more than they return. If we recover half again as much time, they come out $3.0 million ahead; if half as much, $6.7 million behind. [value_cases.csv](value_cases.csv) has the range.
- **Over half the bridge benefit goes to Routes 31, 32 and 40.** Route 62 is 44% of it.

### What to do

1. **Have nine signals hold a green for buses.** The [simulation](../route-62-simulation/README.md) names them and gives the cost and value.
2. **Fit that into work already planned for Dexter Ave.** The City's 2026 draft levy plan has a signal at Dexter & John in advance design and lists Dexter for safety work. Sharing that work should cost less than a separate project.
3. **Do not lead with bus lanes at the Fremont Bridge, or on Blanchard and Lenora, until their value is redone.** Part of each is already built. Longer hours on Blanchard and Lenora would be the cheap version, since it needs mainly signs. The figures in [joint_blanchard_lenora.csv](joint_blanchard_lenora.csv) also assume no lanes today.
4. **Do not lead with bus lanes on Dexter from Denny Way to Mercer St.** They lose money unless about 75% of the time is recovered.

## Limitations

- **Delay is only known between timetable checkpoints.** Metro spreads scheduled time evenly between them, so the split between the bridge and the rest of Dexter is approximate.
- **Boarding is estimated,** at 3 seconds a rider and 10 seconds a stop. These are our assumptions. With quicker boarding on the C Line and Route 40, the shared project returns $1.04 per dollar.
- **Costs are ours,** from a few Seattle projects, not from engineers.
- **Not counted:** fewer late buses, new riders, longer walks if stops are removed, delay to drivers, lost parking.
- **Bus-hour savings are real only if Metro shortens its timetable.**
- **Signals and lanes come from OpenStreetMap,** which volunteers edit. Its bus-lane data may be out of date after the Route 40 project.
- **The map and value tables have not been redrawn** since the bus lane correction.
- **Ballard Link and later route changes** could change who uses these streets.

**To rerun:** the scripts in [bus-delay-candidates](../bus-delay-candidates/README.md), then `street_inventory.py`, `value.py` and `diagram.py` (under a minute).

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Minutes and rider hours lost | [bus-delay-candidates](../bus-delay-candidates/README.md) | lost_time.py | 2026-12-21 | TODO |
| Riders getting on and off by stop | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) | Route 62, period 261 | 2026-12-21 | TODO |
| Signals, lanes and streets | © OpenStreetMap contributors, https://www.openstreetmap.org/copyright | Map data along the route | 2026-12-21 | TODO |
| Gaps in bus lanes at the Fremont Bridge | Seattle Transit Blog, 22 December 2025, https://seattletransitblog.com/2025/12/22/the-fremont-bridge-should-be-car-free/ | Article text | 2026-12-21 | TODO |
| Dexter Ave in the levy plan | Seattle Department of Transportation, Draft 2026 Seattle Transportation Levy Delivery Plan, 30 January 2026, https://westseattleblog-assets.s3.amazonaws.com/uploads/2026/02/draft2026sdotlevyplan.pdf | Pages 7 and 8 | 2026-12-21 | TODO |
| No transit project for Route 62 in the levy | Seattle Transit Blog, 24 March 2025, https://seattletransitblog.com/2025/03/24/ridership-patterns-for-king-county-metro-route-62/ | Article text | 2026-12-21 | TODO |
| Unit costs; Blanchard and Lenora as a candidate corridor | [cline_cost_comparables.csv](../puget-sound-bus-route-market-share/cline_cost_comparables.csv) and SDOT memo, 17 April 2026, https://publicola.com/wp-content/uploads/2026/04/EO-Denny-Implementation-Memo-04_17_2026_Final.pdf | Appendix C | 2026-12-21 | TODO |
| Bridge closed to boats 4 to 6 p.m. on weekdays | TODO: MyNorthwest, from a search summary, not opened, https://mynorthwest.com/?p=20421 | TODO | 2026-12-21 | TODO |
| Most Dexter stops are islands (10 of 12) | TODO: National Association of City Transportation Officials, from a search summary; the page refused us, https://nacto.org/latest/dexter-avenue-bus-island-seattle/ | TODO | 2026-12-21 | TODO |
