---
title: Could robotaxis pay a live congestion charge that funds shared rides?
type: question
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
# queue: urgent | upcoming | foundational
queue: upcoming
# required for urgent and upcoming (bill: urgent only)
bill:
deciding_body: Washington State Legislature
next_date: 2027-01-11
---

## Bottom line

- **Question:** Could the region charge only robotaxis, live, for passing the spots that cause backups, and spend the money on shared shuttles? Is that possible, legal and technically hard?
- **Possible and useful?** Yes, but charge for every mile, not at set points. In our model, robotaxis drove around the points and onto streets. A hundred points kept about a quarter of the benefit of charging everywhere. Charging every mile of highways and main streets kept about four-fifths.
- **What should set the price?** How much traffic has slowed, not how full the road is. A simple table based on slowdown, on all roads, worked as well as exact pricing. The same idea based on percent of capacity left about 5% more delay than today, because it underprices backed-up highways.
- **What about buses?** Without a charge, robotaxis at 30% of cars slow today's buses by about 1.6% and cost transit about 1,600 morning commuters (2%). Charging every road keeps buses at today's speed and cuts that loss by more than half. A hundred points barely help.
- **Legal?** Not today. It needs a new state law. A per-mile tax on the companies looks easier than tolls at points, and its money can be more flexible.
- **Technically hard?** Less than charging ordinary cars, because each company already knows where every car is. The hard parts are live delay data on city streets, checking the companies' reports, and setting prices people can trust.
- **Fund shared rides?** Yes, if they carry people who would have driven, at rush hour. Delay savings justify about $2 a rider on an average trip and up to about $9 on the worst highway trips. That fits vanpools. It doesn't cover door-to-door shuttles, which cost Metro $15 to $41 a ride at rush hour in 2023.
- **How sure we are:** High that state law must change. Medium that points work worse than miles. Low on the dollar amounts.
- **Still open:** A lawyer's reading of the federal toll rules, what a system would cost to run, and afternoon traffic.

The date above is the first day of the 2027 session, not a hearing.

## Scope

A charge on robotaxi companies that changes with traffic, and what to spend it on. It builds on our [proposed driverless-car policies](../autonomous-vehicle-policy/README.md), mainly policies 5, 6 and 15. This is a reading of statutes, not legal advice.

## Would it work?

We tested this in our [rush-hour traffic model](../../analysis/autonomous-vehicle-congestion/README.md), with robotaxis at 30% of cars. Each price is the delay one more car causes others there, at that time, up to $1 a mile. Only robotaxis pay.

![Delay on highways and streets by charging design](../../analysis/autonomous-vehicle-congestion/figure-points.png)

| Where robotaxis pay | Delay, against today | On streets | Paid per morning |
| --- | --- | --- | --- |
| Nowhere | +46% | +60% | $0 |
| 100 worst points | +32% | +69% | $89,000 |
| 300 worst points | +23% | +56% | $183,000 |
| Every mile of highways and main streets | +4% | +20% | $471,000 |
| Every mile of every road | -5% | 0% | $621,000 |

- **Points get dodged.** If nobody had changed route or time, the 100 points would have collected about $876,000 a morning. They collected a tenth of that. Highways cleared, but streets got worse than with no charge. Points may still work where there is no way around, such as a bridge. We did not test that.
- **Smaller streets matter.** Leaving them out sends cars there, so we suggest charging on all roads.
- **At 5% of cars, charging every mile roughly cancels the added delay:** +8% becomes -1%. A hundred points only bring it to +5%.
- **Real cities have been less encouraging.** New York's 2019 fee on taxi and rideshare trips cut trips 11%, but traffic speeds barely changed. A study of Chicago's fee also found little relief. Both were flat fees per trip that ignored empty miles, time spent in traffic and, in New York, time of day. Ours differs on all of these, but it has not been proven on real streets.
- **Live prices help most on bad days.** In [earlier work](../../analysis/i5-i90-full-congestion-pricing/README.md), live tolls beat a fixed schedule by about two to one on the worst days. That model assumes drivers know the price beforehand. A robotaxi company could.

## What should set the price?

A member asked whether the rate could cover all roads and rise with traffic as a percent of each road's capacity. We tested that, and a version based on slowdown. Both use simple steps, with robotaxis at 30% of cars.

| Rate per mile | By percent of capacity | By seconds lost per mile, against an empty road | On a 60 mph highway, about |
| --- | --- | --- | --- |
| Lowest | Free below 50% | Free below 2 | Over 58 mph |
| | 5 cents from 50%, 15 cents from 70% | 10 cents from 2 | 55 to 58 mph |
| | 30 cents from 90% | 25 cents from 6 | 48 to 55 mph |
| | 55 cents from 100% | 55 cents from 15 | 40 to 48 mph |
| Highest | $1 from 120% | $1 from 30 | Under 40 mph |

| Result | Delay, against today | On highways | On streets | Paid per morning |
| --- | --- | --- | --- | --- |
| No charge | +46% | +35% | +60% | $0 |
| Percent of capacity | +5% | +6% | +3% | $622,000 |
| Seconds lost | -5% | -9% | -1% | $597,000 |
| Exact delay cost, for comparison | -5% | -8% | 0% | $621,000 |

- **Percent of capacity works on streets, but misses highway backups.** In our model, some highway stretches are badly slowed while they still look less than full on paper, because the trouble is at a bottleneck nearby.
- **On a real road, it can also point the wrong way.** Once traffic breaks down, fewer cars get through. The same count can mean a free-flowing road or a jam. A price based on counts could fall just when it should peak.
- **Slowdown is easier to measure.** It needs travel times, not an agreed capacity for every street.
- **This test favors the slowdown table.** In our model, the delay a car causes is always proportional to the slowdown. Real roads are messier. Better capacity figures for each bottleneck would also help the percent version.
- **Before using it:** count normal waits at red lights as part of an empty road's travel time. Smooth the readings, so prices don't jump on a few seconds of noise. Set the steps again from local data.

## What happens to today's buses, and to revenue?

We ran today's transit network (January 2027 timetables, same number of trips) through each case. Figures are against today, for weekday mornings, over 250 workdays. The [analysis](../../analysis/autonomous-vehicle-congestion/README.md) has every case, including all cars driverless.

| Case | Bus travel time | Transit commuters, of 80,100 | Extra cost to run the same buses | Fares lost | Charge collected |
| --- | --- | --- | --- | --- | --- |
| **Robotaxis 5% of cars,** no charge | +0.3% | -220 | $0.6 million | $0.1 million | $0 |
| 100 points | +0.2% | -220 | $0.5 million | $0.1 million | $2 million |
| Every road | 0.0% | -160 | $0 | $0.1 million | $21 million |
| **Robotaxis 30% of cars,** no charge | +1.6% | -1,640 | $3.6 million | $0.7 million | $0 |
| 100 points | +1.4% | -1,620 | $3.1 million | $0.7 million | $22 million |
| 300 points | +1.2% | -1,560 | $2.6 million | $0.7 million | $46 million |
| Highways and main streets | +0.3% | -920 | $0.6 million | $0.4 million | $118 million |
| Every road, by percent of capacity | +0.3% | -840 | $0.6 million | $0.4 million | $155 million |
| Every road, by seconds lost | 0.0% | -690 | saves $0.1 million | $0.3 million | $149 million |

- **Buses suffer most on streets,** which is where points send robotaxis.
- **The charge is far larger than transit's losses.** At 5% of cars, the $21 million would buy about 83,000 bus hours at Metro's average cost, or 2% of Metro's yearly bus service. The $118 million would buy about 14%. That is only a sense of scale: Metro would need the buses and drivers, and the law must allow it.
- **A charge alone doesn't bring back every rider.** Some people still prefer a car they don't have to drive. Faster or more frequent buses would have to do the rest.
- **These losses are likely low.** They count morning commuters only. Our model also has less slowing than bus timetables show. In our upper-bound test, robotaxis at 30% with no charge slow buses by 4.9%, cost 3,300 commuters and add $11 million a year in bus costs. A charge on every road still holds buses near today's speed.
- **Robotaxi fares aren't in the model.** Cheap rides would pull more people off transit.

## Is it legal?

| Issue | What we found | What it means |
| --- | --- | --- |
| **City or county acting alone** | State law bars local taxes, fees or charges on rideshare companies, beyond those frozen at January 2022 rates | Seattle can't do this if robotaxi companies count as rideshare companies, which is unsettled. A state law should settle it |
| **Tolls at points on highways** | Only the Legislature can authorize a toll, facility by facility. Federal law keeps federally aided highways toll-free, with exceptions | Slow, and needs federal permission on I-5, I-90 and I-405 |
| **A per-mile tax on the companies** | Congress's research service describes tolls as charges on specific segments, and mileage charges as applying on any road. Oregon has long taxed trucking companies for using its highways | Probably the better route. `TODO`: we found no ruling on whether a mileage charge that is higher on busy interstates counts as a toll |
| **Charging only robotaxis** | A federal appeals court let Rhode Island toll only tractor-trailers in 2024, because the state had studies showing they did most of the bridge damage. It struck down caps on what a truck could pay in a day | A narrow charge can survive if evidence backs it. That is harder while robotaxis are a small part of traffic. The ruling isn't binding here |
| **Trips to the airport** | Federal law bars state and local charges on passengers traveling in interstate commerce by motor carrier | `TODO`: ask a lawyer whether airport trips need an exemption |
| **A new federal law** | The House's SELF DRIVE Act, as introduced, would limit some state rules on driverless cars but leaves "congestion management" to states and cities | It doesn't mention taxes or fees. It lapses in early January 2027 unless passed |
| **A bill filed for 2027** | House Bill 1002 would let any charge based on miles driven on highways pay only for highway purposes | It could block spending on transit, credits or shuttles, but not the charge itself. `TODO`: whether it covers city streets and a tax on companies |

**Last session's robotaxi bill would have blocked this.** SB 6243 barred local taxes and fees aimed at driverless cars, and allowed only what rideshare companies already pay.

**Consider charging every ride-hailing car, not just robotaxis.** An Uber driving empty takes the same road space. Charging only robotaxis would push riders toward human-driven cars, and gives up some of the safety benefit. It is also harder to defend in court.

**Elsewhere:** a Washington, D.C. bill would charge robotaxis by the mile. It started at 15 cents, was cut to 7.5, and stalled on a 3-3 committee vote in November 2026. It is a flat rate, not a live one. We found no place that charges robotaxis live.

## Is it technically hard?

| Piece | Where it stands | Difficulty |
| --- | --- | --- |
| Knowing where each car went | Companies already track every car. The state would need logs of miles by road and time, with and without a passenger, and the right to audit them | Low |
| Highway traffic data | The state already updates I-405 toll prices every few minutes from traffic counts and speeds | Low |
| Main streets with signals | Seattle measured travel times on Mercer Street with Bluetooth sensors. `TODO`: how much of the city has live data | **Medium.** May need purchased GPS data |
| Sending prices to companies | Seattle built a feed that tells robotaxis about emergency scenes every five minutes. It uses a common city data format, and was still being tested in early 2026 | Low to medium |
| Separating backup from its cause | A signal, a crash or a bus stop can cause delay that no robotaxi made. The price should reflect what one more car adds, not how slow the road is | **Medium to high** |
| Trust | Companies would report their own miles. Prices could swing, or be gamed | **Medium** |

No roadside equipment is needed if companies report miles. Singapore, which is fitting satellite units in every car, said in February 2026 that it won't charge by distance any time soon. Doing this for a few company fleets is a much smaller job.

**Suggested rules:** update prices every five to fifteen minutes, cap them, and fix the price of a trip when it is booked. Include empty miles. Publish every price. Start with a posted schedule, then go live.

## Starting it without sinking robotaxis or transit

**The price: live, 10 cents a mile on clear roads and 25 cents on slow ones.** A member chose it on December 28, 2026, over a $1 ceiling, after [safety was counted](../../analysis/robotaxi-safety-vs-delay/README.md).

| Stage | Price per mile | Starts |
| --- | --- | --- |
| 1 | 10 cents everywhere | First paid ride |
| 2 | Live. 25 cents where a mile takes at least 6 seconds longer than on an empty road, which is under about 55 mph on a 60 mph highway. 10 cents everywhere else | Robotaxis reach about 2% of miles driven |

- **It is the best balance we tested.** Counting time, trips and crashes, a 25-cent ceiling comes out ahead of 20, 35 and 50 cents and $1 when robotaxis are 5% of car trips. At 30%, 35 cents is slightly better. Anything from 20 to 35 cents is close.
- **It removes about two-thirds of the delay robotaxis add.** In our [ramp-up test](../../analysis/robotaxi-charge-ramp-up/README.md) with robotaxis at 5% of car trips, morning delay ends about 2% above today, instead of 8%.
- **It is easier on robotaxis than a higher ceiling.** They lose 21% of the morning commutes they would have had with no charge, against 33% at $1. Under the flat 10 cents they lose 14%.
- **It raises as much.** About [$137 million a year](../../analysis/robotaxi-charge-revenue/README.md) if robotaxis were 5% of driving, against $141 million at $1.
- **What we give up:** some delay stays, and it grows with the fleet. At 30% of car trips, morning delay would be about 14% above today. Look at the ceiling again as robotaxis pass 5% of car trips, or if their safety on highways turns out worse than on streets.

**Two warnings to watch when it goes live.** The numbers are our judgment, for members to set.

- **Robotaxis:** rush-hour rides fall 10% or more below what off-peak growth would predict. The state could then go back to the flat 10 cents for a while.
- **Transit:** rides on frequent routes where robotaxis run fall 5% or more compared with similar routes where they don't. Here the answer is more bus service and bus lanes, **not a lower charge**. Cheaper robotaxis would pull more riders away.

**Protect transit directly.** Pay for its losses first. Give credits for robotaxi rides that connect to a station. Waymo already offers $2.85 in the Bay Area for paired trips. Across studies, ride-hailing's average effect on transit is close to zero, but single studies range from a 39% loss to a 146% gain. So measure it here.

**Limit the rate, not a company's total bill.** The Rhode Island ruling below struck down caps on what a truck could pay.

### Using the robotaxis' own speeds

They are good sensors, but the company paying the bill would be reporting the numbers that set it. Fast reports would mean a smaller bill.

1. **The state sets the price, not the company.** Companies send speeds by road every few minutes, leaving out stops for pickups and parking.
2. **Check against others:** the state's highway traffic feed, live bus positions, and Waze's free program for cities. Use the outside figure where they disagree, and fine false reports.
3. **Until robotaxis are about 2% of traffic, don't rely on them for streets.** At 0.5% they would pass often enough to cover 97% of highway delay, but only 14% of street delay. Fill in with typical speeds by time of day.
4. **Practice first.** Publish live prices for six months before charging them.
5. **Lock the rider's price at booking.**

## Can the money fund shared rides?

**Legally, it depends on the form of the charge.**

- **Toll money is locked in.** State law keeps it on the toll road where it was collected.
- **A tax can be flexible.** The state constitution reserves vehicle license fees, gas taxes and other revenue "intended to be used for highway purposes" for roads. It exempts taxes "not levied primarily for highway purposes." The state Supreme Court has treated transit as a nonhighway purpose. So the law should say from the start that the tax is for general transportation.
- **Lawmakers have already tried a split.** A 2025 bill to charge drivers by the mile kept the main fee for highways, and added a separate 10% charge for transit, rail, walking and biking.
- **Pay for rides delivered, by open contract.** The constitution limits gifts of public money to private companies.

**How much money?** These cover weekday-morning commutes only, before collection costs, over 250 workdays:

| Case | A year |
| --- | --- |
| Robotaxis are 5% of cars, every road charged | About $21 million |
| Robotaxis are 30%, highways and main streets charged | About $118 million |
| Robotaxis are 30%, every road charged | About $155 million |
| For scale: a flat 15 cents a mile on all of Waymo's September 2026 driving in California, over a year | About $24 million |

Early years would bring far less. On our middle forecast, a charge at all hours raises [about $4 million in 2030 and $34 million in 2035](../../analysis/robotaxi-charge-revenue/README.md), enough for 3.4% more Metro service. Our 5% case has robotaxis making about 47,000 commutes each morning, close to the number of trips Waymo made per day in all of California in September 2026.

**What is a shared ride worth?** Each solo driver who switches saves others the delay that car would have caused, about $6 on an average morning commute ($10 without the $1-a-mile limit). The van adds one vehicle back. About half of King County vanpool riders say they would otherwise drive alone. That gives:

| Trip | Most a delay saving can justify, per rider (8 to 12 riders) |
| --- | --- |
| Average morning commute | $2.15 to $2.39 |
| Federal Way to Seattle at the worst time | $8.03 to $8.95 |
| Average commute, but only 1 rider in 5 would have driven | $0.44 to $0.69 |

These are upper bounds: some of the freed road space fills with new drivers.

**What do shared rides cost here?**

| Service | Cost per ride |
| --- | --- |
| Metro vanpool (a rider drives) | $6.60 to operate in 2025. With vans and administration, about $12 in 2024 |
| Metro bus, 2025 (run by Metro) | $10.59 |
| Metro Flex on-demand vans, weekday peaks, spring 2023 | $14.52 to $40.78 |
| Los Angeles on-demand vans, 2023 | About $39, against $11 for the buses they replaced |

- **Vanpools are the best fit.** Fares, often paid by employers, covered about three-fifths of the full cost in 2024, so a small subsidy goes further. But surveyed riders are mostly higher-income, so lower-income riders would need extra help.
- **Door-to-door shuttles don't pay for themselves in saved delay.** They may still be worth funding for people with few options, but that is a different goal. Metro planned to end its Juanita service after five years because it missed its targets.
- **Shared rides can take riders from transit.** In a 2017 Boston survey, 41% of rideshare passengers would otherwise have used transit, and 40% a car or taxi.
- **A driverless shared van could change this,** since a paid driver is a large cost. We have no local cost data. `TODO`

**The charge does most of the work, not the shuttles.** Metro's vanpools carried 1.6 million rides in 2025. Doubling that would take roughly 1,500 cars off the road each morning, out of about 960,000 car commutes.

## Suggested design

Options for members to debate, drafted by an AI assistant.

1. **A state tax on driverless ride companies, by the mile, empty miles included.** Members could include Uber and Lyft rides too. Our [policy proposals](../autonomous-vehicle-policy/README.md) leave them on today's flat charge.
2. **Cover all roads, and set the rate by how much traffic has slowed.** Charge 10 cents a mile on clear roads and 25 cents on slow ones. In our test, 59% of morning commuter miles were on roads clear enough to pay only the minimum. If live data on small streets is missing at first, use typical speeds by time of day there.
3. **Charge per car, not per passenger, with no discount for sharing.** Riders who share already split one charge. Few do today: 5.5% of Uber and Lyft riders in Chicago [agreed to share](../../analysis/pooled-robotaxi-tradeoffs/README.md) in 2025. New York gave shared trips a lower fee, and an early analysis found their use rose compared with trips outside the zone.
4. **Exempt true group transport:** buses, vanpools and large shuttles, as I-405's toll lanes already do for the first two. **Also exempt any vehicle, whatever its size, while it runs a public route for a transit agency.**
    - **Why:** a four-seat pod could give private rides and join a bus line at rush hour. The charge makes that cheaper, by lowering what private rides earn. Without the exemption, a pod would pay more on the line than off it, [wiping out that gain](../../analysis/driverless-van-line-tiers/README.md).
    - **What still pays:** private rides, and empty miles between them and the route.
    - **How to keep it honest:** the exemption needs a contract with the agency. The agency's own schedule and vehicle records decide which miles count, not the company's report.
    - Added December 30, 2026, at a member's request.
5. **Pay a set amount per rider carried at rush hour on the busiest routes.** Open it to any operator: vanpools, employer shuttles, private vans or driverless ones. Pay more for wheelchair users and lower-income riders.
6. **Don't pay for trips that duplicate frequent buses or light rail.**
7. **Cover transit's losses first, and don't tie all the money to shuttles.** Slower buses cost agencies up to about $11 million a year in our worst robotaxi test. Beyond that, good shuttle projects may run out before the money does. Bus lanes, bus service and credits for lower-income travelers are also sound uses.
8. **Phase it in, on robotaxis only.** Start at a flat 10 cents. At about 2% of miles, go live, at 10 cents on clear roads and 25 on slow ones. Decide on privately owned driverless cars when driverless cars reach about 10%. A charge on robotaxis alone can't fix traffic that others cause.

## Local relevance

Robotaxis can't carry paying passengers here yet, so a charge could be in place before the service starts. That is easier than adding one later. As of December 27, 2026, no prefiled bill's official description mentions autonomous vehicles.

## Existing work

- [Try your own settings in the app](../../visualizations/driverless-car-scenario-app/README.md), with a map and popular trips
- [What driverless cars could do to rush-hour traffic](../../analysis/autonomous-vehicle-congestion/README.md): the model, the tables and the shuttle arithmetic.
- [How should driverless cars be regulated?](../autonomous-vehicle-policy/README.md)
- [Driverless vans and pods on a bus line](../../analysis/driverless-van-line-tiers/README.md): how the charge changes the price of rush-hour help.
- [Who should run driverless transit here?](../driverless-transit-and-route-bidding/README.md)
- [Can Washington legally put congestion pricing on I-5, I-90 and I-405?](../interstate-congestion-pricing-legal-authority/README.md)
- [What it costs to run each Metro service](../../datasets/ntd-king-county-metro-cost-per-hour/README.md)

## Evidence that would answer it

1. A transportation lawyer's view on the open rows in the legal table, and on whether the state constitution would let this tax fund shared rides.
2. How many Seattle main streets have live speed data today. `TODO`
3. What it would cost to run and audit the system. `TODO`
4. A survey of who would ride a subsidized commuter shuttle, and how they travel now.
5. How much Seattle riders cut back when robotaxi fares rise. `TODO`
6. Bus ridership and travel times before and after robotaxis arrive, route by route, from Metro and Sound Transit. `TODO`
7. Model runs for the afternoon, when robotaxis are likely busiest, and for charges at bridges only.

## Disclosure

An AI assistant drafted this entry. No person has checked the sources or endorsed the proposals.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

An AI assistant opened these. Rows marked secondary come from news or other reporting, not the original.

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Delay, street delay and payments by charging design | [Our analysis](../../analysis/autonomous-vehicle-congestion/README.md) | results.csv and fees.csv, taxi5 and taxi30 rows | 2026-12-28 | TODO |
| Bus times, transit riders, bus costs and fares by case; range | [Our analysis](../../analysis/autonomous-vehicle-congestion/README.md) | Finding 5; transit.csv and transit_range.csv | 2026-12-28 | TODO |
| $254 a bus hour and 3.44 million bus hours at Metro in 2024 | [Our dataset](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md) | fares_and_costs.csv: bus and trolleybus rows | 2026-12-28 | TODO |
| Money by year and price, with and without a 10-cent minimum | [Our revenue analysis](../../analysis/robotaxi-charge-revenue/README.md) | by_year.csv and by_size.csv | 2026-12-28 | TODO |
| Rides, delay and speed coverage by top rate | [Our ramp-up test](../../analysis/robotaxi-charge-ramp-up/README.md) | top_price.csv; readings.csv | 2026-12-28 | TODO |
| Ride-hailing's effect on transit: average near zero, from -38.9% to +146% | Hall, review citing Cairncross et al. (2026), a meta-analysis: https://jhall.github.io/documents/ride-hailing_and_urban_transportation.pdf | Page 5 of the PDF | 2026-12-28 | TODO |
| Waymo's $2.85 credit for paired trips | Interchange UK (secondary): https://www.interchange-uk.com/news/waymo-expands-bay-area-scheme-rewarding-journeys-that-combine-robotaxis-and-public-transport | Article | 2026-12-28 | TODO |
| Live highway traffic, bus position and Waze feeds exist | WSDOT: https://wsdot.wa.gov/traffic/api/ ; Sound Transit: https://www.soundtransit.org/help-contacts/business-information/open-transit-data-otd/otd-downloads ; Waymo on Waze for Cities being free: https://waymo.com/blog/2026/04/partnering-with-waze-to-help-cities-patch-their-potholes/ | Traffic Flow; Vehicle positions feed; first section | 2026-12-28 | TODO |
| Price tables and their results | [Our analysis](../../analysis/autonomous-vehicle-congestion/README.md) | Finding 7; results.csv and fees.csv, taxi30_percent_full and taxi30_seconds_lost | 2026-12-28 | TODO |
| The same traffic count can occur at two speeds, and fewer cars get through once a queue forms | TU Delft course text: https://ocw.tudelft.nl/wp-content/uploads/Chapter-4.-Fundamental-diagrams.pdf ; Jin, Gan and Lebacque (2013): https://arxiv.org/pdf/1310.2660 | Section 4.1.1, speed as a function of flow; abstract and introduction | 2026-12-28 | TODO |
| About $876,000 a morning if nobody had changed route or time | [Our analysis](../../analysis/autonomous-vehicle-congestion/README.md) | Finding 6; prices at the 100 points times robotaxi traffic there without a charge | 2026-12-28 | TODO |
| New York 2019 surcharge: trips down 11%, speeds virtually unchanged | NYU Tandon on Li and Vignon (2024), Transportation Research Part A (secondary): https://engineering.nyu.edu/news/nycs-ride-hailing-fee-failed-ease-manhattan-traffic-new-nyu-tandon-study-reveals | News release | 2026-12-28 | TODO |
| Chicago's fee cut rideshare demand but only marginally eased congestion | Liang et al.: https://ar5iv.labs.arxiv.org/html/2207.01793 | Abstract | 2026-12-28 | TODO |
| Live tolls beat a schedule on bad days | [Our analysis](../../analysis/i5-i90-full-congestion-pricing/README.md) | "Live tolls beat a fixed schedule on bad days" | 2026-12-28 | TODO |
| State preempts local taxes and fees on rideshare companies; existing ones frozen | RCW 46.72B.190: https://app.leg.wa.gov/rcw/default.aspx?cite=46.72B.190 | Subsections (1) and (2) | 2026-12-28 | TODO |
| Only the Legislature authorizes tolls; toll money stays on the facility | RCW 47.56.820: https://app.leg.wa.gov/rcw/default.aspx?cite=47.56.820 | Subsections (1) and (2) | 2026-12-28 | TODO |
| Federally aided highways must be free of tolls, with exceptions | 23 U.S.C. 301: https://www.law.cornell.edu/uscode/text/23/301 | Full section | 2026-12-28 | TODO |
| Mileage charges cover any road, tolls cover specific segments; both can price congestion | Congressional Research Service R44910: https://www.everycrsreport.com/reports/R44910.html | Vehicle miles traveled charges | 2026-12-28 | TODO |
| Oregon taxes carriers for the use of its highways, at rates set by weight | ORS 825.474: https://oregon.public.law/statutes/ors_825.474 | Subsections (1) and (2) | 2026-12-28 | TODO |
| Truck-only tolls upheld as fairly based; caps struck down | American Trucking Associations v. Rhode Island Turnpike and Bridge Authority, First Circuit, December 6, 2024: https://www.govinfo.gov/content/pkg/USCOURTS-ca1-22-01796/pdf/USCOURTS-ca1-22-01796-0.pdf | Pages 41 to 52 | 2026-12-28 | TODO |
| No state or local charge on passengers in interstate commerce by motor carrier | 49 U.S.C. 14505: https://www.law.cornell.edu/uscode/text/49/14505 | Full section | 2026-12-28 | TODO |
| SB 6243 and H.R. 7390 | [Our policy entry](../autonomous-vehicle-policy/README.md) | Sources table | 2026-12-28 | TODO |
| D.C. bill: 15 cents a mile cut to 7.5; committee deadlocked 3-3 | WTOP, November 12, 2026 (secondary): https://wtop.com/local/2026/11/future-of-robotaxis-in-dc-faces-crucial-vote | Article text | 2026-12-28 | TODO |
| I-405 prices update every few minutes from car counts and speeds; transit and vanpools free | WSDOT: https://wsdot.wa.gov/travel/roads-bridges/toll-roads-bridges-tunnels/i-405-express-toll-lanes | "How do tolls keep traffic moving?" and "Vanpools and transit" | 2026-12-28 | TODO |
| Mercer Street travel times measured by Bluetooth | SDOT, 2015: https://sdotblog.seattle.gov/2015/03/20/managing-traffic-with-updated-traffic-signals-and-information-systems-on-mercer-corridor | Post text | 2026-12-28 | TODO |
| Seattle emergency feed published every five minutes in the Mobility Data Specification; testing in early 2026 | University of Washington for SDOT, 2026: https://www.seattle.gov/documents/Departments/SDOT/ProjectsAndPrograms/Autonomous%20Vehicles/2026_University_of_Washington_Sustainable_Transportation_Lab_Report%20on_SDOT_Digital_Conflict_Area_Awareness_Management_Program.pdf | Pages 17 to 19 | 2026-12-28 | TODO |
| Singapore: distance charging not any time soon | AsiaOne, February 3, 2026 (secondary): https://www.asiaone.com/singapore/vehicles-cars-obu-erp-electronic-road-pricing-on-board-unit | Article text | 2026-12-28 | TODO |
| Highway-purpose limit and its exception for taxes not levied primarily for highways; limits on gifts of public money | Washington State Constitution: https://leg.wa.gov/media/o3fg0ey1/washington-state-constitution.pdf | Article II, section 40; Article VIII, sections 5 and 7 | 2026-12-28 | TODO |
| Light rail treated as a nonhighway purpose | Freeman v. State (2013): https://www.courts.wa.gov/opinions/pdf/872678.pdf | Article II, section 40 discussion; the parties did not dispute it | 2026-12-28 | TODO |
| 2025 road usage bill: fee for highways, separate 10% for other modes | HB 1921 bill analysis: https://lawfilesext.leg.wa.gov/biennium/2025-26/Pdf/Bill%20Reports/House/1921%20HBA%20TR%2025.pdf | Brief summary | 2026-12-28 | TODO |
| Waymo's California miles and trips, September 2026 | [Our dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv: 13.1 million miles, 1.53 million trips | 2026-12-28 | TODO |
| Delay one car causes, and most subsidy per rider | [Our analysis](../../analysis/autonomous-vehicle-congestion/README.md) | delay_per_car.csv and shuttles.csv | 2026-12-28 | TODO |
| 49% of surveyed vanpool riders would drive alone; most were higher-income; 97% had an employer subsidy (not a random sample) | King County Auditor, June 11, 2024: https://cdn.kingcounty.gov/-/media/king-county/independent/governance-and-leadership/government-oversight/auditors-office/reports/audits/2024/vanpool/vanpool-2024.pdf | Highlights page, exhibits B and D, note 3 | 2026-12-28 | TODO |
| Vanpool fares brought in $10.2 million of $16.5 million in costs, for 1.4 million rides, in 2024 | King County Metro, 2024 Rates of Fare report: https://cdn.kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/2024/2024-rates-of-fare-for-transit.pdf | Section B, page 5: operating, capital and administrative costs | 2026-12-28 | TODO |
| Vanpool $6.60 and bus $10.59 a ride, 1.58 million vanpool rides, 2025 | [Our dataset](../../datasets/ntd-king-county-metro-cost-per-hour/README.md) | cost_per_hour.csv: total operating expenses over unlinked passenger trips | 2026-12-28 | TODO |
| Metro Flex $14.52 to $40.78 a ride at weekday peaks | King County Metro, 2023 System Evaluation: https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/2023/system-evaluation.pdf | Table 6 | 2026-12-28 | TODO |
| Los Angeles on-demand vans about $39 a trip against $11 | LA Metro board report 2023-0376: https://datamade-metro-pdf-merger.s3.amazonaws.com/2023-0376.pdf | Cost-Effectiveness | 2026-12-28 | TODO |
| Metro planned to end the Juanita on-demand service | King County Council budget staff report, October 14, 2025: https://aqua.kingcounty.gov/council/agendas/Budget_TPLSR/20251014-Panel1-Packet.pdf | Question 2, service and ridership | 2026-12-28 | TODO |
| Boston rideshare riders: 41% would have used transit, 40% a vehicle | Gehrke, Felix and Reardon (2019): https://stevenrgehrke.com/wp-content/uploads/2023/10/Gehrke2019_Substitution-of-ride-hailing-services-for-more-sustainable-travel-options-in-the-greater-boston-region.pdf | Table 1 | 2026-12-28 | TODO |
| New York's lower fee for shared trips; their use rose relative to outside the zone | Stanford thesis: https://purl.stanford.edu/gg066cy0440 | Abstract | 2026-12-28 | TODO |
| What the SELF DRIVE Act leaves to states | Government Publishing Office, H.R. 7390 as introduced: https://www.govinfo.gov/content/pkg/BILLS-119hr7390ih/xhtml/BILLS-119hr7390ih.html | "Federal preemption for automated driving systems" | 2026-12-28 | TODO |
| House Bill 1002 | Washington Legislature: https://lawfilesext.leg.wa.gov/biennium/2027-28/Htm/Bills/House%20Bills/1002.htm | Sections 1 and 2 | 2026-12-28 | TODO |
| How many Chicago riders share | [Analysis](../../analysis/pooled-robotaxi-tradeoffs/README.md) | Finding | 2026-12-28 | TODO |
