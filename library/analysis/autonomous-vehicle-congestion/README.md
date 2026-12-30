---
title: What driverless cars could do to Puget Sound rush-hour traffic, and what fees would change
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Drivers choosing route, departure time and whether to drive on a congested road network (user equilibrium, Cook and Li 2025), with driverless cars represented as in Childress et al. (2015) and fees set at the delay each car causes others, as in Simoni et al. (2019)
framework_source: Childress, S. et al. (2015), Transportation Research Record 2493, 99-106, http://psrc.github.io/attachments/2014/TRB-2015-Automated-Vehicles-Rev2.pdf ; Simoni, M. et al. (2019), Transportation Research Part C 98, 167-185, https://arxiv.org/abs/1803.10872 ; Cook, C. and Li, P. (2025), working paper, https://www.cody-cook.com/papers/dynamic_tolling.pdf
code: [scenarios.py, tables.py, shuttles.py, buses.py, transit.py, chart.py, chart_points.py, verify.py, verify_transit.py]
---

## Bottom line

- **Question:** If driverless cars spread here, would weekday-morning traffic get worse? Could closer following make up for it? What would a fee do?
- **Answer so far:** Without a fee, worse in every driverless case we ran. If robotaxis were 30% of cars, hours lost to traffic would rise about 46%. If every car were driverless, about 64%. Even roads that carried 50% more cars wouldn't cancel that, because easier and faster driving draws more of it.
- **What a fee does:** Charging each car for the delay it causes, empty miles included, brings delay below today's in both cases. If every car is driverless, that means 22% below today's level while people still make 93% as many car commutes.
- **What it does to transit:** Without a fee, transit loses about 2% of its morning commuters if robotaxis are 30% of cars, and 13% if every car is driverless. A fee roughly halves the loss but doesn't end it.
- **How sure we are:** Medium that unpriced driverless cars add delay, since empty miles alone are enough to do it. Low on the percentages. These are "what if" cases, not forecasts.
- **What it leaves out:** crashes. Fewer crashes would save lives, and clear some delay this model can't see.
- **Still open:** Afternoons and evenings, when robotaxis are likely busiest. Also how many people would switch, and at what fare.

![Change in delay by case](figure-delay.png)

[Try your own settings in the app](../../visualizations/driverless-car-scenario-app/README.md): a smaller, faster copy of this model with a map and a table of popular trips.

## Scope

Weekdays, 5 to 10 a.m., in King, Pierce and Snohomish counties. We take our [model of tolls and diversion](../i5-i90-toll-diversion/README.md), which is matched to today's traffic, and change three things:

| Change | Setting | Basis |
| --- | --- | --- |
| **Empty miles** | 45% of robotaxi miles; 18% for privately owned cars | [Waymo's California reports](../../datasets/waymo-california-monthly-miles/README.md); an experiment that gave California households a chauffeur |
| **An easier ride** | A minute riding weighs 65% of a minute driving | The Puget Sound Regional Council's (PSRC) own test |
| **How many cars a road can carry** | The same as today, or 30% or 50% more | PSRC tested 30%. One simulation found 63% on freeways if every car communicates |

How many cars are driverless is something we set, not something we predict. A "fee" is the delay one more car causes everyone else on each road at each time, valued in dollars. It is capped at $1 a mile.

## Finding

**1. Empty miles do most of the damage from robotaxis.** Cutting them from 45% to 20% of miles removes more than half of the added delay ([results.csv](results.csv)). Changes are against today:

| Case | Miles driven | Hours of delay | Car commutes | Slowest trip, Federal Way to Seattle |
| --- | --- | --- | --- | --- |
| Today | | | | 58 min |
| Robotaxis are 5% of cars | +4% | +8% | -1% | 59 min |
| Robotaxis are 30% of cars | +21% | +46% | -7% | 65 min |
| ... with 20% of miles empty, not 45% | +9% | +19% | -1% | 61 min |
| Every car is driverless | +25% | +64% | -2% | 69 min |

**2. Roads that carry more cars fill up again.** With every car driverless:

| Roads carry | Miles driven | Hours of delay | Car commutes | Slowest trip, Federal Way to Seattle |
| --- | --- | --- | --- | --- |
| The same as today | +25% | +64% | -2% | 69 min |
| 30% more | +36% | +50% | +7% | 63 min |
| 50% more | +41% | +40% | +11% | 59 min |

More people would be traveling, and at better times, so added capacity is worth something even where delay doesn't fall. But it doesn't fix congestion. We found no break-even point up to 50%. Only without empty miles did it come close: +10%, with roads carrying 30% more.

**3. A fee works, and what it covers matters** ([fees.csv](fees.csv)). Delay is against today. Money is per morning, against the same case without a fee.

| Case | Who pays, and where | Hours of delay | On highways | On streets | Fees from commuters | Net gain |
| --- | --- | --- | --- | --- | --- | --- |
| Robotaxis 30% | No fee | +46% | +35% | +60% | | |
| | Robotaxis, all roads | -5% | -8% | 0% | $0.6 million | $0.5 million |
| | Every car, highways only | +5% | -47% | +75% | $1.4 million | $0.7 million |
| All driverless | No fee | +64% | +49% | +83% | | |
| | Every car, highways only | +23% | -38% | +105% | $1.3 million | $0.4 million |
| | Every car, all roads | -22% | -34% | -6% | $3.0 million | $0.9 million |
| All driverless, roads carry 30% more | Every car, all roads | -28% | -36% | -18% | $3.1 million | $0.9 million |

- **A fee on robotaxis alone can hold the line while they are a minority.** It must cover empty miles.
- **A fee on highways alone pushes traffic onto streets.** Highways clear, but street delay climbs. Streets are where people walk, bike and wait for buses.
- **Today's cars would benefit from a fee too.** Delay falling below today's shows what pricing does, not what driverless cars do.
- **A small average fee does a lot.** On all roads it averages about 18 cents a mile if every car is driverless, because most miles cost others little. The worst roads reach the $1 cap.

**4. Commuters lose unless the money comes back.** With every car driverless and paying, commuters are $2.4 million a morning worse off before the $3.0 million is spent. The fee is about the same per commuter in poorer and richer neighborhoods ($3.40 in the lowest fifth, $3.19 in the highest), so it takes a bigger share of a lower income. If the money were shared equally among car commuters, the average commuter in every fifth would gain ([by_income.csv](by_income.csv)). That leaves out the cost of collection.

**5. Transit loses riders in almost every case, and slower buses cost money** ([transit.csv](transit.csv)). This is today's network, on the January 2027 timetables, run just as often. Changes are against today, when about 80,100 commuters take transit each morning. Money is per year of weekday mornings. Rows may not add up exactly because of rounding.

| Case | Bus travel time | Transit commuters | ... from driving's appeal | ... from bus speeds | Cost to keep service | Fares | New charge |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Robotaxis 5%,** no fee | +0.3% | -220 (-0.3%) | -60 | -170 | +$0.6 million | -$0.1 million | |
| 100 points | +0.2% | -220 (-0.3%) | -110 | -120 | +$0.5 million | -$0.1 million | $2 million |
| All roads, exact fee | 0.0% | -160 (-0.2%) | -160 | +10 | $0 | -$0.1 million | $21 million |
| **Robotaxis 30%,** no fee | +1.6% | -1,640 (-2.1%) | -780 | -870 | +$3.6 million | -$0.7 million | |
| 100 points | +1.4% | -1,620 (-2.0%) | -1,020 | -610 | +$3.1 million | -$0.7 million | $22 million |
| 300 points | +1.2% | -1,560 (-1.9%) | -1,090 | -470 | +$2.6 million | -$0.7 million | $46 million |
| Highways and main streets | +0.3% | -920 (-1.1%) | -880 | -40 | +$0.6 million | -$0.4 million | $118 million |
| All roads, by percent of capacity | +0.3% | -840 (-1.0%) | -690 | -150 | +$0.6 million | -$0.4 million | $155 million |
| All roads, by seconds lost | 0.0% | -690 (-0.9%) | -740 | +50 | -$0.1 million | -$0.3 million | $149 million |
| All roads, exact fee | 0.0% | -690 (-0.9%) | -730 | +40 | $0 | -$0.3 million | $155 million |
| Every car pays, highways only | +0.8% | +210 (+0.3%) | +60 | +150 | +$1.7 million | +$0.1 million | $354 million |
| **All driverless,** no fee | +2.2% | -10,400 (-13.0%) | -9,190 | -1,220 | +$4.9 million | -$4.7 million | |
| Every car pays, highways only | +1.4% | -7,800 (-9.7%) | -7,630 | -170 | +$3.2 million | -$3.6 million | $330 million |
| Every car pays, all roads | -0.5% | -4,740 (-5.9%) | -5,290 | +550 | -$1.1 million | -$2.2 million | $752 million |

- **Points barely help buses.** They push robotaxis onto the streets buses use. Charging all roads keeps buses at today's speed.
- **A robotaxi fee doesn't win all the riders back.** Some people still prefer an easier ride to the bus.
- **Highway fees split transit.** With every car paying at 30% robotaxis, buses get faster in Pierce County (-1.2%), where many run on I-5. King County Metro's get slower (+1.4%), because more run on streets.
- **Averages hide the worst routes.** At 30% with no fee, Community Transit's 532 and Pierce Transit's 590 each take about 5 minutes longer ([transit_routes.csv](transit_routes.csv)).
- **Fares are a small part of this.** Transit here takes in about $1.03 a ride, against $192 to $291 to run a bus for an hour.

**How much could this be off?** Bus timetables add about one minute for each minute of delay our model gives cars (0.98, 95% interval 0.84 to 1.11). But timetables stay slow after 8:30 a.m., when the model's traffic eases. From before 5:15 a.m. to the peak, they add 7.8 minutes a trip, and the model's traffic adds 2.5. The rest is boarding, or traffic we miss ([timetable_check.csv](timetable_check.csv)). So we also ran half the effect, and an upper bound that blames traffic for all of it ([transit_range.csv](transit_range.csv)):

| Case | Bus travel time | Transit commuters | Yearly cost to keep service |
| --- | --- | --- | --- |
| Robotaxis 30%, no fee | +0.8% to +4.9% | -1,220 to -3,290 | $1.8 million to $11.0 million |
| Robotaxis 30%, all roads, exact fee | 0.0% | -600 to -710 | about $0 |
| All driverless, no fee | +1.1% to +6.7% | -9,810 to -12,640 | $2.4 million to $15.1 million |

**6. Charging robotaxis at bottleneck points works much worse than charging by the mile.** We put a point on the costliest road stretch, set its price at the delay caused over the next 0.75 miles each way, and repeated for 100 and 300 points ([points.csv](points.csv)). Only robotaxis pay. Delay is against today.

| Robotaxis | Where they pay | Hours of delay | On highways | On streets | Fees from commuters |
| --- | --- | --- | --- | --- | --- |
| 30% of cars | Nowhere | +46% | +35% | +60% | |
| | 100 points | +32% | +4% | +69% | $89,000 |
| | 300 points | +23% | -2% | +56% | $183,000 |
| | Every mile of highways and main streets | +4% | -7% | +20% | $471,000 |
| | Every mile of every road | -5% | -8% | 0% | $621,000 |
| 5% of cars | Nowhere | +8% | +6% | +10% | |
| | 100 points | +5% | +1% | +11% | $8,000 |
| | Every mile of every road | -1% | -1% | -1% | $84,000 |

![Delay on highways and streets by charging design](figure-points.png)

- **Robotaxis go around the points.** With robotaxis at 30%, the 100 points would collect about $876,000 a morning if nobody changed route or time. They collect a tenth of that.
- **The model may overstate this.** Its drivers know every price and detour. A company's routing software would come close.
- **"Main streets"** are roads OpenStreetMap calls trunk, primary or secondary. With highways, they are about half of road miles here and 89% of the delay cost.

**7. A simple price table on all roads works, if it follows slowdown rather than percent of capacity.** Robotaxis are 30% of cars. Prices step from free to $1 a mile (`BY_PERCENT_FULL` and `BY_SECONDS_LOST` in scenarios.py).

| Price set by | Hours of delay, against today | On highways | On streets | Fees from commuters |
| --- | --- | --- | --- | --- |
| Percent of capacity | +5% | +6% | +3% | $622,000 |
| Seconds lost per mile, against an empty road | -5% | -9% | -1% | $597,000 |
| The exact delay caused | -5% | -8% | 0% | $621,000 |

Our highway stretches are tuned to match real travel times, so two that are equally full can be slowed very differently. On average the percent table misses the delay cost by 15 cents a mile, and the slowdown table by 5. The match is partly built in: in this model, delay caused is proportional to slowdown.

**8. The delay saved supports a small subsidy for shared rides** ([shuttles.csv](shuttles.csv)). One average morning car commute costs others about $6 in delay, or $10 without the $1-a-mile cap ([delay_per_car.csv](delay_per_car.csv)). If 49% of riders would have driven alone, as surveyed King County vanpool riders say, a van of 8 to 12 saves $2.15 to $2.39 per rider. On a full 22-mile trip at the cap it saves $8.03 to $8.95. This ignores new drivers filling the space, so it is an upper bound. The 20% case in the table is our own low case.

What this means for policy is in [Could robotaxis pay a live congestion charge that funds shared rides?](../../questions/robotaxi-congestion-charge-and-shuttles/README.md)

## What would change the answer

Each test changes one setting where every car is driverless, roads carry what they do today and there is no fee.

| Test | Miles driven | Hours of delay |
| --- | --- | --- |
| Main case | +25% | +64% |
| Riding feels no easier than driving | +14% | +28% |
| No empty miles | +9% | +27% |
| An easier ride brings no extra commutes by car | +21% | +39% |
| It brings twice as many | +30% | +92% |

The direction never changes. The size does, by a factor of three. Whether riding really feels easier is disputed: one review argues that time may be worth no less in a driverless car than when driving.

## Does this match PSRC's own test?

PSRC ran driverless-car cases through its regional model in 2015, for whole days. We ran the nearest matches, without empty miles, since PSRC left those out:

| Case | Our miles | PSRC's miles | Our delay | PSRC's delay |
| --- | --- | --- | --- | --- |
| Roads carry 30% more, nothing else changes | +7% | +4% | -11% | -17% |
| Roads carry 30% more, and riding is easier for everyone | +17% | +20% | +10% | +18% |

The two models agree on direction and roughly on size. This is not independent proof, because several of our settings come from PSRC's test. PSRC also cut parking costs in the second case, and added capacity only to freeways and major arterials.

## How the model works

- Drivers are split into two groups, people driving and people riding. Each picks the best route, departure time and whether to go by car, given travel times, tolls and fees.
- Empty miles are added along the rider's own route. Really they would be elsewhere, often near busy pickup areas.
- An easier ride makes people choose driving more often, but a quarter as strongly as a lower toll would. We chose that so the added commute driving (about 12% before traffic slows it) is near the growth PSRC found.
- Other traffic, such as errands and deliveries, gets the same share of driverless cars. It grows by 15% when all of it is driverless, from PSRC's test. It doesn't react to fees or traffic.
- The model repeats 22 times or more, until total delay moves by less than about 1% between rounds.

**Transit** is worked out afterward, from each case's saved traffic. `buses.py` lays 6,100 bus trips on the model's roads (94% of route length matches). `transit.py` adds the traffic delay to each stretch, and our [commute mode-choice model](../puget-sound-commute-mode-choice/README.md) predicts who still rides. Riders keep today's route. Extra bus hours are priced at each agency's average cost in 2024, and lost rides at the region's average fare ([federal data](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md)).

To rerun, after the [toll model](../i5-i90-toll-diversion/README.md) and its files: `scenarios.py all` (about four hours), `scenarios.py report`, `shuttles.py`, `buses.py`, `transit.py` (about ten minutes), `chart.py`, `chart_points.py`, `verify.py` and `verify_transit.py`. `verify.py` checks that the fee equals the measured delay, that the slowdown table stays near the exact fee, that no road is charged twice by the points, that splitting identical drivers changes nothing, and that riders pay for empty miles. `verify_transit.py` checks one bus line by hand, that slower buses never gain riders, and reports how strongly riders react (1% more riding time, about 0.5% fewer riders).

## Local fit

- **Suits the region.** Commutes, roads, travel times and traffic counts are local, and the "easier ride" setting comes from the region's own planning agency.
- **Does not suit it as well.** Empty miles come from California, where Waymo is still growing fast. The privately owned setting comes from 43 households in the Sacramento area, who knew they were in an experiment.

## Limitations

- **Morning commutes only.** Homes and jobs stay put. Longer commutes from farther out, which PSRC's model shows, are missing.
- **Transit counts commuters only,** on weekday mornings. Errands, school trips and afternoons are left out, so the real losses are larger.
- **Bus lanes aren't mapped.** Our road data doesn't mark them. We rely on timetables, which already reflect today's bus lanes on average, so routes with their own lane are overstated and others understated.
- **Service stays the same.** If agencies cut trips instead of paying for longer ones, more riders would leave.
- **Average costs and fares.** One more rush-hour bus likely costs more than average. Employer passes mean fares may not fall as soon as riders do.
- **No robotaxi fares.** We assume robotaxi riders weigh only time and fees. A high fare would discourage trips. A low one could draw more people off transit.
- **No sharing.** Each commuting car carries the same number of people as today.
- **A fee this precise doesn't exist.** Real fees would be simpler and do less.
- **The response to tolls comes from one case,** SR 520 in 2011 and 2012.
- **Traffic slows smoothly as roads fill.** The model has no stop-and-go waves, which driverless cars could calm.

## Disclosure

An AI assistant built this analysis and wrote this page. No person has reviewed it.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| 44% of Waymo's California miles had no passenger, July 2025 to September 2026 | [Our dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv, empty_share | 2026-12-27 | TODO |
| PSRC's settings (65% weight on time, 30% more capacity) and results | Childress et al. (2015): http://psrc.github.io/attachments/2014/TRB-2015-Automated-Vehicles-Rev2.pdf | Scenario table and Table 2 | 2026-12-27 | TODO |
| Fares per ride and cost per bus hour, 2024 | [Our dataset](../../datasets/ntd-puget-sound-transit-fares-and-costs/README.md) | fares_and_costs.csv: buses and trains of five agencies; buses only for cost | 2026-12-28 | TODO |
| Bus routes and timetables for January 13, 2027 | [Our dataset](../../datasets/puget-sound-tract-travel-times/README.md). Transit scheduling, geographic, and real-time data provided by permission of King County; other data from Community Transit, Pierce Transit and Everett Transit | feeds.csv | 2026-12-08 | TODO |
| Households with a chauffeur drove 60% more; 48% of the increase was empty miles | Harb et al. (2022): https://www.escholarship.org/uc/item/79g921rp | Results | 2026-12-27 | TODO |
| 49% of surveyed vanpool riders would otherwise drive alone (not a random sample) | King County Auditor, June 11, 2024: https://cdn.kingcounty.gov/-/media/king-county/independent/governance-and-leadership/government-oversight/auditors-office/reports/audits/2024/vanpool/vanpool-2024.pdf | Highlights page and note 3 | 2026-12-28 | TODO |
| Freeways carry about 63% more if every car communicates | Liu, Xiao, Kan, Shladover et al. (2018): https://escholarship.org/uc/item/8pw857gb | Findings | 2026-12-27 | TODO |
| Fees set at the delay caused, tested with driverless cars in Austin | Simoni et al. (2019): https://arxiv.org/abs/1803.10872 | Abstract and results | 2026-12-27 | TODO |
| Riding may be worth no less than driving | Rashidi, Waller and Axhausen (2020), Transport Policy 95, 30-36: https://econpapers.repec.org/RePEc:eee:trapol:v:95:y:2020:i:c:p:30-36 | Abstract | 2026-12-27 | TODO |
