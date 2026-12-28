---
title: "What would pooling robotaxi rides save, and what would it cost riders?"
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
framework: Dynamic ride-sharing by a robotaxi fleet, each request placed in the car that can take it for the least added time within limits on waiting and detours (Fagnant and Kockelman 2015; Alonso-Mora et al. 2017)
framework_source: Fagnant, D. and Kockelman, K. (2015), Dynamic Ride-Sharing and Fleet Sizing for a System of Shared Autonomous Vehicles in Austin, Texas, https://www.caee.utexas.edu/prof/kockelman/public_html/TRB15SAVswithDRSinAustin.pdf ; Alonso-Mora, J. et al. (2017), PNAS 114(3), 462-467, https://pmc.ncbi.nlm.nih.gov/articles/PMC5255617/
code: [simulate.py, tradeoff.py]
---

## Bottom line

- **Question:** If strangers share robotaxis, how much empty driving and parking goes away, and what do riders give up?
- **Answer so far:** If every rider accepted sharing, about 25% fewer miles and a third fewer cars to park. Each ride would take about 2 minutes longer on average, or about 4 if detours run as long as Chicago's really do.
- **The catch is uptake.** If a quarter of riders accept, miles fall only 3% to 4%. In Chicago, 5.5% of Uber and Lyft riders agreed to share in 2025.
- **Parking and empty miles trade against each other.** Sending idle cars to lots frees the curb but adds 18% more miles. Pooling more than pays that back.
- **How sure we are:** Medium on the direction and that uptake decides it. Low on the exact numbers, which come from a simulation simpler than real service.

![Left: miles driven per ride and cars needed, riding alone or pooled, with cars parked at the curb or in lots. Right: how the savings depend on how many riders accept sharing](pooling.svg)

## Finding

### If everyone shares

A simulated weekday with 20,000 rides inside Seattle, about what Waymo carries in San Francisco now. No ride may run more than 5 minutes long.

| | Alone | Pooled | Change |
| --- | --- | --- | --- |
| Miles driven per ride | 4.0 | 3.0 | -25% |
| Empty miles per ride | 0.52 | 0.37 | -29% |
| Share of miles that are empty | 12.8% | 12.2% | Almost none |
| Cars needed | 1,818 | 1,222 | -33% |
| Cars parked at midday | 1,561 | 1,017 | -35% |
| Average wait, minutes | 3.1 | 3.6 | +0.5 |
| Average ride, minutes | 11.6 | 12.9 | +1.3 |

- **Most of the saving is not deadheading.** It comes from two parties using the same miles. The *share* of miles that are empty hardly moves, so a city should track empty miles per ride, not just the empty share.
- **Longer detours buy more.** With a 10-minute limit and up to three parties, miles fall 37% and cars 46%, and rides run 2.9 minutes longer.
- **Scale helps.** At 5,000 rides a day, pooling cuts miles 16%. At 125,000, about a tenth of Seattle's trips by vehicle, it cuts 34%.

### If only some share

| Riders who accept | Miles | Cars |
| --- | --- | --- |
| 10% | -1% | -2% |
| 25% | -3% | -5% |
| 50% | -10% | -15% |
| 100% | -25% | -33% |

Both riders have to say yes, so halving the takers cuts the savings by more than half. The Austin study found the same.

**What riders really do,** in [Chicago's trip records](../../datasets/chicago-pooled-rides/README.md):

- **Few agree:** 15.8% in 2019 and 5.5% in 2025, even at a 63% discount for those matched.
- **Matched rides took 5 to 6 minutes longer** than riding alone between the same areas. Our simulation says 2, so real pooling is slower than ours.

### Parking against empty miles

| All with 20,000 rides | Miles per ride | Curb spaces used at midday |
| --- | --- | --- |
| Alone, waiting at the curb | 4.0 | 1,561 |
| Alone, waiting in 25 lots | 4.7 (+18%) | 0 |
| Pooled, waiting in lots | 3.4 (-15%) | 0 |

- **Keeping idle cars off the street costs about 9 extra miles a day for each curb space freed.** More lots would lower that.
- **Pooling plus lots beats riding alone on both counts.** But riders wait about 1.6 minutes more and ride 1.4 minutes more.
- **The bigger parking prize is household cars.** One robotaxi serves many trips, pooled or not. Pooling only shrinks the robotaxi fleet's own parking.

### Is it worth it?

Per ride, if everyone shares:

| | |
| --- | --- |
| Running cost saved, at $1.16 a mile | $1.16 |
| Riders' time lost, with our simulated delays | $0.97 |
| Riders' time lost, with Chicago's real delays | $1.70 to $2.05 |

- **On money and time alone, pooling is close to a wash, or a loss.** That fits how few people choose it. It also leaves out any discomfort with sharing a small car with strangers.
- **Traffic tips the balance.** Each ride saves about one mile. A road charge of roughly 55 to 90 cents a mile would close the gap. Our [rush-hour model](../autonomous-vehicle-congestion/README.md) puts the cost of a mile that high only on the most crowded roads at the worst times.

### How this fits with other research

| Study | Finding |
| --- | --- |
| Austin, 2015 | Robotaxis added 8.7% more travel riding alone, 4.5% with sharing. Only 11% of trips were shared |
| Minneapolis-St. Paul, 2020 | Sharing cut robotaxi miles 17% and empty miles 26%. Banning curb waiting added 8% more miles |
| New York taxis, 2017 | 3,000 cars that hold four could serve 98% of taxi trips, with 2.7-minute waits and 2.3-minute delays |
| San Francisco Bay Area, 2026 | Sending idle cars around to find riders raised empty driving about 75%, with or without pooling. Push pooling harder and miles can rise |

## What this means for policy

- **Don't count on pooling to fix congestion by itself.** At the uptake we see in Chicago, it does almost nothing.
- **A per-mile charge that counts empty miles rewards it automatically.** Two parties split one charge, and the company saves on every empty mile it avoids.
- **Aim it at crowded places and times:** rush hour, downtown, the airport, stadiums and light rail stations, where many people go the same way and matches need little detour.
- **Curb rules should come with places to wait.** Banning idle robotaxis from the curb without nearby lots or charging sites adds driving.
- **Ask companies to report** pooled requests, matches, extra minutes and empty miles per ride.

## Method and assumptions

1. **Trips:** drawn from 9,475 surveyed trips by car, transit, Uber, Lyft or taxi inside Seattle in 2023 and 2025, with their real times of day. Exact addresses are random street corners in the right census tract.
2. **Travel times:** the city's street network, slowed to match what surveyed drivers reported.
3. **Service:** the company picks the car that adds the least driving and delay. Riders should wait under 10 minutes. The fleet grows until roughly 95% do, then stays fixed for the day we measure.
4. **Pooling:** at most two parties at once, unless noted. Stops take 1 minute to board and half a minute to get out.
5. **Lots:** 25, placed close to where rides end.
6. **Value of time:** $19.40 an hour riding and $38.80 waiting, the federal figures, with 1.3 people per ride. A robotaxi costs $1.16 a mile to run.

**Checks:** with nobody sharing, miles with riders match the trips' own length. No pooled ride ran past its limit. Three random days gave the same savings within 1 point for miles and 2 for cars. Changing how fast the fleet grows, or how much delay counts, moved them by 2 points or less.

## Local fit

The method was built for Austin and New York. To check that it suits Seattle:

- **Trips and streets are Seattle's own.** Routes on our network average 3.66 miles, against 3.38 reported for the same surveyed car trips.
- **Speeds are fitted** to 6,951 surveyed car trips. Reported times equal 5 minutes plus 1.5 times free-flowing driving time. We use the 1.5 and leave out the 5, which likely covers walking, parking and rounding.
- **Results fall in the published range.** Our 25% cut in miles is above Minneapolis-St. Paul's 17%, whose rules on detours were stricter.
- **Matching is close to real life; delay isn't.** 63% of our sharers are matched, against 56% to 66% in Chicago. Chicago's matched riders lose about three times as many minutes.
- **Not tested:** hills, bridge openings and Seattle riders' own willingness to share.

## Limitations

- **This is a best case for empty miles.** Our cars wait still between rides. Real Waymos in California drove 1.75 miles between trips for each ride, plus 1 mile to the pickup, in April to June 2026. Applying our savings to those miles gives 19% to 27% fewer in all, with 39% to 45% still empty.
- **Our fleet sizes are too high to use as forecasts.** Real Waymos do more rides each than ours. Use the percentages.
- **Same trips either way.** Cheaper pooled rides could draw people from buses and trains, and that would cancel some of the savings.
- **Trips inside Seattle only.** Trips to the airport and suburbs are longer and may pool better.
- **Traffic doesn't change** by hour or with the number of robotaxis. No charging, cleaning or breakdowns.
- **Everyone who accepts sharing gets the same limit.** Real riders differ.

## Open questions

- **How big a discount gets most riders to share?** Chicago suggests price alone may not do it. Separate compartments might. `TODO`: we have no evidence on that.
- **Will Waymo, Zoox or Tesla offer pooled rides here?** We searched and found no announcement.
- **How much would rush-hour delay fall?** Our traffic model could test it.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Trips inside Seattle, people per ride | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | seattle_trips.py | 2026-12-28 | TODO |
| Streets | [Dataset](../../datasets/seattle-street-network/README.md) | corners.csv, streets.csv | 2026-12-28 | TODO |
| How many Chicago riders share, delay and discount | [Dataset](../../datasets/chicago-pooled-rides/README.md) | by_year.csv, same_trips.csv | 2026-12-28 | TODO |
| Waymo's empty miles | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv, April to June 2026 | 2026-12-28 | TODO |
| Waymo trips a day in San Francisco | [Analysis](../waymo-share-of-trips/README.md) | san_francisco_share.csv | 2026-12-28 | TODO |
| $1.16 a mile | [Analysis](../driverless-taxi-cost-forecast/README.md) | Bottom line | 2026-12-28 | TODO |
| Value of travel time | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | value_of_travel_time.csv | 2026-12-28 | TODO |
| Austin: 4.49% and 8.68% extra travel, 11% of trips shared, savings roughly quadratic in the share willing | Fagnant and Kockelman 2015: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB15SAVswithDRSinAustin.pdf | Results table and text below it | 2026-12-28 | TODO |
| Minneapolis-St. Paul: 17%, 26% and 8% | Yan, Kockelman and Gurumurthy 2020: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB21MSPSAVs.pdf | Abstract | 2026-12-28 | TODO |
| New York: 3,000 cars that hold four, 98% of trips, 2.7-minute wait, 2.3-minute delay | Alonso-Mora et al. 2017: https://pmc.ncbi.nlm.nih.gov/articles/PMC5255617/ | Results. The abstract pairs 98% with 2.8 and 3.5 minutes | 2026-12-28 | TODO |
| Bay Area: repositioning raised empty driving 75% without pooling and 77% with it | Laarabi et al. 2026, Smart Cities 9(4), 62: https://www.mdpi.com/2624-6511/9/4/62 | Table 1 and discussion | 2026-12-28 | TODO |
