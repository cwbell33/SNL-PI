---
title: What would congestion pricing on I-5 and I-90 do for traffic, and who would gain?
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
queue: foundational
# required for urgent and upcoming (bill: urgent only)
bill:
deciding_body:
next_date:
---

## Bottom line

- **Question:** If I-5 and I-90 had congestion tolls, on some lanes or all of them, how much time would drivers save, what would it be worth, and who would gain or lose?
- **Answer so far:** [Our model of tolling every general lane](../../analysis/i5-i90-full-congestion-pricing/README.md) cuts the peak drive from Federal Way to Seattle from 61 to about 27 minutes, and from Issaquah to Seattle from 28 to about 17. Today's drivers gain about $10 and $3 a trip once toll revenue is counted, or as little as $2.60 and $0.60 if delay there isn't mostly queueing. Before the revenue is spent, most drivers lose.
- **Where drivers would go:** [Our diversion model](../../analysis/i5-i90-toll-diversion/README.md) has about 15% leaving I-5 and I-90 on weekday mornings. About two thirds of them take other roads, a third stop driving the trip, and few switch to transit. SR 509, SR 520 and SR 99 get about 5% to 6% busier. The driving time added on other roads is about a sixth of what comes off the tolled ones, so tolling still comes out ahead, by about $1.29 a morning for each driver using these highways today. That is lower than the figures above because most drivers use only part of the corridor, and because this model has roads slowing gradually instead of queueing.
- **What tolling only some lanes does:** Far less. In our model, tolling a quarter of the lanes gets about a quarter of the gain. The closest published evidence is a study of I-405, which finds that turning its carpool lanes into toll lanes was worth about $121 per potential driver per year, with the lowest-income quarter gaining most. Turning regular lanes into toll lanes was worth much less, about $16.
- **How sure we are:** Medium that tolls varying through the peak would clear most of the delay on fully priced highways. Low on the net gain and the dollar amounts. The I-405 study is local and detailed, but it is a working paper that has not been published in a journal, and it covers southbound mornings only. Another working paper, on different express lanes, found they left drivers worse off.
- **What the traffic shows:** I-5's carpool lanes are already slow at rush hour, so converting only those lanes has little spare room to fill. I-90's carpool lanes run near full speed and carry far fewer people than its regular lanes, so they have more.
- **Still open:** Whether I-5 and I-90 traffic behaves like I-405's, what happens in the afternoon, and how lower-income drivers in particular would respond.

## Scope

Weekday peak traffic on I-5 and I-90 in the Seattle area. Three options, matched to the [legal findings](../interstate-congestion-pricing-legal-authority/README.md): convert the HOV lane; convert the HOV lane and one regular lane; price every lane. **The focus is now on pricing every lane**, with the other two as comparisons. Outcomes are travel time, traffic volume, toll revenue, and gains and losses by income. A downtown cordon charge is out of scope for now.

## Local relevance

WSDOT's October 2026 tolling assessment estimates revenue for toll lanes on I-5 and I-90. It is a revenue screening. It does not put a value on drivers' time or show who gains and loses, which is the gap this question would fill.

## Existing work

**Recommended framework: a departure-time model with a separate model of the road.** Drivers choose when to leave, and which lanes to use, by weighing the toll, the time spent driving, and arriving early or late. Traffic speed then responds to how many cars are on the road. Vickrey (1969) started this approach. Kreindler (2024) is a recent peer-reviewed version, tested with an experiment in Bangalore. Cook and Li (2025) apply it to I-405, which gives us driver preferences measured here rather than borrowed from elsewhere.

| Study | Published | What it found | Fit here |
| --- | --- | --- | --- |
| Cook and Li (2025), I-405 toll lanes | Working paper | HOV to toll: +$121 per potential driver per year. Regular to toll: +$16. Drivers value an hour of travel at $24.91 on average | Best fit: same region, same type of road, same type of toll. Not peer reviewed |
| Kreindler (2024), Bangalore | *Econometrica* | Ideal peak tolls would cut travel time a little and bring small gains, because traffic there slows in a straight line as density rises | Peer-reviewed method. City streets, not a freeway |
| Hall (2018) | *Journal of Public Economics* | Pricing some lanes can leave every driver better off, even before spending the revenue, if queues cut how many cars a road can carry | Matches the some-lanes option. Rests on a disputed assumption, below |
| Hall (2021) | *Journal of the European Economic Association* | Pricing half the lanes helps every driver, worth up to $1,740 per road user per year | As above. Built on survey and travel time data from elsewhere |
| Brent and Gross (2018), SR 167 toll lanes | *Journal of Regional Science* | A 10% higher toll cut use by 1.6%. Drivers valued reliable trips more than faster ones | Local check on how drivers respond to tolls |
| Mattia (2022), express lanes | Working paper | The express lane left drivers worse off by $25.68 a year. Median value of time: $17.42 an hour | Competing result, same type of model |

We read the main sections of Cook and Li but not its appendices, and only the abstracts of the others (plus the introduction of Anderson and Davis, below). Vickrey (1969) is cited through Cook and Li. TODO: read the Hall papers in full; the free copies would not download.

**Where the studies disagree**

- **Does congestion cut how many cars a road can carry?** Hall's largest gains depend on it. Anderson and Davis (2020) tested three California freeway bottlenecks and found no drop. If I-5 shows no drop, the gains from pricing would be smaller than Hall's.
- **Do toll lanes help on balance?** Cook and Li say yes, and Mattia says no.
- **Toll lanes against ordinary lanes.** In Cook and Li's results, I-405 with toll lanes ($527 per driver per year) does about as well as I-405 with no special lanes at all ($531). Most of the gain from converting HOV lanes comes from filling lanes that were underused. A fast, nearly empty HOV lane has more to gain than a full one, and [I-5's HOV lanes are often slow](../interstate-congestion-pricing-legal-authority/README.md), so I-5 may gain less than I-405 did.

**Where the I-405 study may not fit I-5 and I-90**

- It covers southbound mornings, 5 to 11 a.m., in 2019, before remote work spread.
- It treats every choice other than I-405 as one fixed option. I-5 has Link light rail beside it, city streets to divert to, and reversible express lanes. I-90 has SR 520, which is already tolled.
- It holds the number of potential drivers fixed. Over time, faster roads can draw more driving.
- It does not test pricing every lane. That is an extension we would be adding, with no free lane left on the highway.
- Its toll records came from WSDOT under a data agreement, so we can use its published results but can't re-estimate driver preferences.

## What the traffic shows

Figures are for 2024, from [WSDOT's dashboard](../../datasets/wsdot-corridor-performance-puget-sound/README.md). Times are averages at the slowest five minutes of the peak.

| Commute | At the speed limit | Regular lanes | Carpool lane | Carpool lane at 45 mph or more |
| --- | --- | --- | --- | --- |
| I-5, Federal Way to Seattle, morning | 23 min | 61 min | 44 min | 26% of the peak hour |
| I-5, Everett to Seattle, morning | 24 min | 50 min | 37 min | 58% |
| I-5, Seattle to Everett, evening | 23 min | 46 min | 40 min | 31% |
| I-5, Seattle to Federal Way, evening | 22 min | 44 min | 35 min | 34% |
| I-90, Issaquah to Seattle, morning | 16 min (carpool 14) | 28 min | 15 min | 98% |
| I-90, Seattle to Issaquah, evening | 16 min (carpool 14) | 20 min | 15 min | 95% |

The state's standard is 45 mph for 90% of the peak hour. All four I-5 commutes miss it, and both I-90 commutes meet it.

- **I-90 looks like the better place to convert only the carpool lane.** On the floating bridge, WSDOT's chart shows about 4,200 people in the carpool lane during the two peaks, against about 10,400 in an average regular lane. The chart is blank for that lane in 2021 and 2022, so its sensor may have had problems.
- **On I-5, converting only the carpool lane adds little room.** The lane is already slow, so the room would have to come from somewhere else: a three-person carpool minimum, a second toll lane, or better enforcement. WSDOT put violations at about 30% of carpool lane users in 2023.
- **Congested parts of I-5 carry fewer cars.** While congested in 2024, southbound I-5 averaged 61% of its highest flow at I-90, 87% at Northgate and 81% near Sea-Tac Airport. I-90 at Issaquah showed no loss.

**What this doesn't settle.** The I-5 flow figures fit Hall's idea that queues cut what a road can carry, but they don't prove it. A sensor sitting inside a queue also reads low when the real bottleneck is farther ahead. The I-90 interchange figure also dropped sharply from 75% in 2023, which could be a sensor change. Telling these apart needs sensor-level data.

## Evidence that would answer it

In this order, so that a poor fit shows up before we rely on the model:

1. **Get sensor-level data for I-5 and I-90.** Set aside for now: we modelled without it, using the published figures above. It is still what would narrow the answer most. Speeds and volumes by lane need WSDOT's detector data, which generally requires a data use agreement. TODO: request one, or request reports from WSDOT's TRACFLOW site.
2. **Test the fit.** Estimate how speed falls as traffic thickens on I-5 and I-90, compare it with the I-405 curve, and check whether flow drops once queues form.
3. **Reproduce I-405.** Partly done. A simpler model using their driver preferences comes within 20 to 110 minutes of how long three of four I-405 commutes stay slow, and within 5 on the fourth. But it turns more of each toll dollar into gain than their results do, for reasons we haven't settled.
4. **Run the options** on I-5 and I-90, using low, middle and high values of time. Done for [every lane and for a quarter of lanes](../../analysis/i5-i90-full-congestion-pricing/README.md). Converting the carpool lane is not modelled.
5. **Add diversion.** Done for [weekday mornings](../../analysis/i5-i90-toll-diversion/README.md), linking tolls to this library's [mode-choice](../../analysis/puget-sound-commute-mode-choice/README.md) and [road](../../maps/puget-sound-commute-road-volumes/README.md) models. Drivers' response is set from [SR 520's first tolls](../../datasets/sr-520-tolling-before-after/README.md). Afternoons and freight are not modelled.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Converting I-405's HOV lanes to toll lanes was worth $121 per potential driver per year and converting regular lanes $16, including toll revenue; the lowest income quarter got 33% and 46% of the gains | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Page 4; Table 2, page 31 | 2026-12-22 | TODO |
| I-405 with toll lanes scores $527 per driver per year, with all regular lanes $531 and with HOV lanes $406 | Same paper | Table 2(a), page 31, net welfare row | 2026-12-22 | TODO |
| The average I-405 driver would pay $24.91 to save an hour of travel time; the 5th and 95th percentiles are $16.75 and $47.32 | Same paper | Pages 3 and 25 | 2026-12-22 | TODO |
| The I-405 model covers southbound mornings, 5 to 11 a.m., in 2019; it holds potential drivers and the option of not using I-405 fixed; toll data came from WSDOT | Same paper | Sections 3, 6 and 7.1, including notes 41, 43 and 44 | 2026-12-22 | TODO |
| In Bangalore, ideal peak tolls would bring a small cut in travel times and small gains, because of the shape of the congestion effect | Kreindler, "Peak-Hour Road Congestion Pricing", Econometrica 92(4), 2024, 1233-1268: https://doi.org/10.3982/ECTA18422 (abstract read in the January 2022 draft: https://matthewturner.org/ec2410/readings/Kreindler_unp_2022.pdf) | Abstract | 2026-12-22 | TODO |
| A toll on some lanes can make all drivers better off before the revenue is used, in a model where extra traffic also reduces throughput | Hall, "Pareto improvements from Lexus Lanes", Journal of Public Economics 158, 2018, 113-125: https://doi.org/10.1016/j.jpubeco.2018.01.003 | Abstract | 2026-12-22 | TODO |
| Tolls on half the lanes help all drivers, with gains up to $1,740 per road user per year | Hall, "Can Tolling Help Everyone?", Journal of the European Economic Association 19(1), 2021, 441-474: https://doi.org/10.1093/jeea/jvz082 | Abstract | 2026-12-22 | TODO |
| On SR 167, a 10% higher toll cut use by 1.6%, and drivers mainly valued reliability over time savings | Brent and Gross, "Dynamic road pricing and the value of time and reliability", Journal of Regional Science 58(2), 2018, 330-349 (abstract read in the June 2017 working paper: https://www.danielbrent.com/assets/papers/brent_gross_dynamic_pricing_wp.pdf) | Abstract | 2026-12-22 | TODO |
| Express lanes lowered welfare by $25.68 a year; the median value of time was $17.42 an hour | Mattia, "The Value of Time: Evidence from Traffic Congestion and Express Lanes", working paper: https://www.carloalberto.org/wp-content/uploads/2023/01/Mattia_JMP_VOT.pdf | Abstract | 2026-12-22 | TODO |
| Three California highway bottlenecks showed no fall in capacity when queues formed, in contrast to most earlier studies | Anderson and Davis, "An empirical test of hypercongestion in highway bottlenecks", Journal of Public Economics 187, 2020, 104197: https://faculty.haas.berkeley.edu/ldavis/Anderson%20and%20Davis%20JPubec%202020.pdf | Abstract and introduction | 2026-12-22 | TODO |
| In 2024 the I-5 carpool lanes held 45 mph for 26% to 58% of the peak hour and I-90's for 95% to 98%; travel times by lane; flow while congested | WSDOT Multimodal Mobility Dashboard, in our dataset [wsdot-corridor-performance-puget-sound](../../datasets/wsdot-corridor-performance-puget-sound/README.md) | hov_reliability.csv, travel_times.csv and flow_in_congestion.csv, 2024 | 2026-12-22 | TODO |
| People carried on the I-90 floating bridge in the 2024 peaks: about 4,200 in the carpool lane and 10,400 in an average regular lane (read from the chart) | WSDOT, HOV person throughput: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/hov-performance-cps/throughput.htm | Yearly chart, corridor I-90 | 2026-12-22 | TODO |
| About 30% of I-5 carpool lane users are violators, based on WSDOT observations | WSDOT, I-5 HOV Interim Report, June 2023: https://wsdot.wa.gov/sites/default/files/2023-06/I-5-HOV-Interim-Report-June2023.pdf | I-5 HOV Background Memo, page 11, Enforcement Challenges | 2026-12-22 | TODO |
| Outside users will generally need an agreement for WSDOT's freeway detector files | WSDOT, Traffic Data Archive Folder Structure: https://data.wsdot.wa.gov/traffic/ | First paragraph | 2026-12-22 | TODO |
| WSDOT's assessment is a revenue and feasibility screening of toll lanes | WSDOT, Statewide Strategic Long-Range Tolling Feasibility Assessment, October 1, 2026: https://wsdot.wa.gov/sites/default/files/2026-09/Tolling-Report-StatewideStrategicTollingFeasibilityAssessment-October2026.pdf | Pages 5 to 8 | 2026-12-22 | TODO |
