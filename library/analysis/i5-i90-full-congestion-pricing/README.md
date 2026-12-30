---
title: Pricing every general lane of I-5 and I-90 by time of day: a model of travel times, tolls and who gains
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Bottleneck model of departure times (Vickrey 1969), with discrete choice of departure time and trip as in Kreindler (2024) and Cook and Li (2025)
framework_source: Kreindler, G. (2024), "Peak-Hour Road Congestion Pricing", Econometrica 92(4), 1233-1268, https://doi.org/10.3982/ECTA18422 ; Cook, C. and Li, P. (2025), "Value Pricing or Lexus Lanes?", working paper, https://www.cody-cook.com/papers/dynamic_tolling.pdf
code: [model.py, chart.py, rerouting.py]
---

## Bottom line

- **Question:** If every general lane of I-5 and I-90 had a toll that rose and fell through the peak, how fast would trips be, what would the toll be, and who would gain?
- **Answer so far:** In the model, the peak drive from Federal Way to Seattle falls from 61 minutes to about 27, with tolls that top out near $19 for the whole trip and average $11. Issaquah to Seattle falls from 28 minutes to about 17, with a top toll near $7. Counting the toll money as a benefit, today's drivers come out ahead by about $10 a trip on that I-5 commute and $3 on I-90. If delay on these roads isn't mostly queueing, the gains are much smaller, as low as $2.60 and $0.60, and the I-5 peak only falls to about 46 minutes. None of this counts delay on the roads diverted drivers would use. [A later model does](../i5-i90-toll-diversion/README.md), and finds that driving time added on other roads is only about a sixth of what comes off the tolled ones.
- **Who gains:** Before the money is spent, most drivers lose: 63% on that I-5 commute and 85% on I-90. If the money were shared equally among today's drivers, every group gains in the main case, including those who value time least. What happens to the revenue decides whether this is fair.
- **How sure we are:** Medium that varying tolls would clear most of the delay on the highways themselves. Low on the net gain and the dollar amounts. The model matches 2024 travel times because we fitted it to them. It misses how long the slow period lasts by 43 minutes on average, which we did not fit.
- **Biggest risk:** Traffic moving to other roads if tolls are badly designed. If drivers changed only their route, a flat $0.49 a mile would cut I-5 traffic by 61% and raise SR 99's by 87%. That is a worst case. With these time-varying tolls, the later model has about 10% of drivers moving to other roads.
- **Still open:** How speeds on I-5 respond to traffic, which needs WSDOT's sensor data.

![Trip times and tolls by departure time](figure-profiles.png)

## Scope

"Full" pricing here means a toll on **every general lane**, with no free lane beside it. Toll lanes next to free lanes appear only as a comparison. Carpool lanes are left out: we don't model who uses them or whether they would be tolled. Whether any of this is legal is covered in [a separate entry](../../questions/interstate-congestion-pricing-legal-authority/README.md): it would need federal permission and a state law.

## Finding

Tolls are chosen, in half-hour steps, to give the largest net gain. All money is in 2024 dollars, per one-way weekday trip along the whole commute ([results.csv](results.csv)).

| Commute | Peak minutes, 2024 | Peak minutes, tolled | Highest toll | Average toll | Drivers leaving the highway | Net gain per current driver |
| --- | --- | --- | --- | --- | --- | --- |
| I-5, Federal Way to Seattle, a.m. | 61 | 27 | $19.26 | $11.31 | 9% | $9.59 |
| I-5, Everett to Seattle, a.m. | 50 | 27 | $13.85 | $8.14 | 10% | $6.39 |
| I-5, Seattle to Everett, p.m. | 46 | 26 | $12.36 | $7.32 | 10% | $5.66 |
| I-5, Seattle to Federal Way, p.m. | 44 | 25 | $11.86 | $7.03 | 10% | $5.41 |
| I-5, Everett to Seattle, p.m. | 51 | 27 | $14.24 | $8.41 | 10% | $6.63 |
| I-5, Federal Way to Seattle, p.m. | 32 | 24 | $5.66 | $3.35 | 10% | $2.10 |
| I-90, Issaquah to Seattle, a.m. | 28 | 17 | $6.75 | $4.04 | 9% | $2.82 |
| I-90, Issaquah to Seattle, p.m. | 27 | 17 | $6.32 | $3.75 | 9% | $2.56 |
| I-90, Seattle to Issaquah, p.m. | 20 | 16 | $3.11 | $1.78 | 9% | $0.85 |

These are the main case. [How far they could be off](#what-would-change-the-answer) is below.

**Varying the toll matters.** One flat toll over the same hours gets 66% to 76% of the gain, but drives off two to four times as many drivers (16% to 38%). A toll that varies mostly moves trips to other times. A flat one mostly removes them.

**Pricing every lane does far more than pricing some.** Tolling a quarter of the lanes gets 19% to 26% of the gain, and the free lanes stay as slow as before.

**Live tolls beat a fixed schedule on bad days.** On a day as bad as the worst one in 20, a schedule set for an average day cuts the I-5 peak from 85 to 52 minutes. Tolls that adjust to that day cut it to 27, for about twice the gain. This is the difference between SR 520's posted schedule and I-405's live prices. The model assumes drivers know the day's traffic and tolls before leaving, so it flatters live tolls.

**Who gains and loses** ([by_value_of_time.csv](by_value_of_time.csv)). Gain per trip on two morning commutes, by how much drivers would pay to save an hour:

| Drivers' value of an hour | I-5 from Federal Way, before revenue | With equal shares of revenue | I-90 from Issaquah, before revenue | With equal shares of revenue |
| --- | --- | --- | --- | --- |
| Lowest fifth, about $20 | -$4.23 | $6.04 | -$1.87 | $1.80 |
| Second, $25 | -$2.36 | $7.91 | -$1.37 | $2.30 |
| Middle, $29 | -$0.83 | $9.44 | -$0.95 | $2.73 |
| Fourth, $35 | $0.83 | $11.10 | -$0.45 | $3.22 |
| Highest, $44 | $3.20 | $13.47 | $0.39 | $4.07 |

Value of time rises with income but is not the same thing, so read this as a rough guide to income, not a measure of it. The rebate assumes nothing is lost to collection costs, which we haven't estimated.

## What would change the answer

Each test refits the model to 2024, then finds new tolls ([sensitivity.csv](sensitivity.csv)). Net gain per current driver, per trip:

| Test | I-5, Federal Way to Seattle, a.m. | I-90, Issaquah to Seattle, a.m. |
| --- | --- | --- |
| Main case | $9.59 | $2.82 |
| **No queue: delay rises steeply with traffic** | $6.07 | $1.76 |
| **No queue: delay rises in step with traffic** | $2.64 | $0.64 |
| Drivers cover half the corridor | $4.73 | $1.27 |
| Time worth $20 an hour (USDOT) | $6.18 | $1.73 |
| Time worth $40 an hour | $14.71 | $3.81 |
| Being early or late costs twice as much | $9.93 | $2.65 |
| Ideal arrival times half as spread out | $8.11 | $2.68 |
| Queues cut what the road carries by 10% | $10.69 | $3.17 |
| Drivers half as ready to leave the highway | $9.01 | $2.69 |
| Leaving as easy as changing departure time | $10.99 | $3.30 |
| The alternative trip takes no time | $7.82 | $2.50 |

**How the road behaves matters most.** In the main case, drivers now lose time in a queue. A toll replaces the wait, so nearly every dollar collected is a dollar of time saved. If instead speed falls gradually as traffic builds, as Kreindler measured on Bangalore's streets, clearing delay means removing cars: 36% leave I-5 rather than 9%, and the gain falls by almost three quarters.

Which is right here? We fitted all three kinds of road to peak travel time only, then compared how long nine I-5 and I-405 commutes stay under 36 mph ([road_model_check.csv](road_model_check.csv)):

| Road model | Average miss | Average error (too long or too short) |
| --- | --- | --- |
| Queue behind a bottleneck (main case) | 43 minutes | 11 too long |
| No queue, steep | 48 minutes | 24 too long |
| No queue, gradual | 74 minutes | 65 too long |

That favours the queue and leans against the gradual version. It can't separate the queue from the steep version. A caution in the other direction: in Cook and Li's I-405 results, tolling some regular lanes turned $62 of tolls into $16 of net gain. Our main case turns a far larger share of tolls into gain (about 96% on the first I-5 commute with a quarter of lanes tolled). Our main case may be too generous.

## Where diverted drivers go

**This section came first, and is now a set of bounds.** Our [diversion model](../i5-i90-toll-diversion/README.md) puts tolls, departure times, transit and every road together. It has about 15% of drivers leaving I-5 and I-90 on weekday mornings, two thirds of them for other roads.

**The worst case is severe.** Our regional [road model](../../maps/puget-sound-commute-road-volumes/README.md) can show what happens if everyone still drives at the same hour and changes only their route. With a flat toll of $0.49 a mile on all of I-5 and I-90 in the three counties, from 7 to 8 a.m. ([rerouting.csv](rerouting.csv)):

| Road | Change in traffic (vehicle-kilometres) |
| --- | --- |
| I-5 | -61% |
| I-90 | -45% |
| SR 99 | +87% |
| SR 509 | +72% |
| SR 167 | +28% |
| SR 522 | +26% |
| SR 520 | +19% |
| I-405 | +11% |
| Other streets | +9% |
| Total driving time, all roads | +6% |

This overstates diversion, for three reasons. It ignores the option that matters most in our main model, leaving earlier or later. It tolls stretches and directions that aren't congested. And the road model shows far less delay on I-5 than WSDOT measures, so tolled drivers get little time back for their money. On SR 520, tolling every lane cut traffic by 36%, even with I-90 free nearby.

It still shows the main risk. A toll set too high, too flat, or on uncongested stretches would send traffic to SR 99 and other streets. The 9% to 10% leaving in our main case depends on tolls that vary by time and on I-5 drivers getting a much faster trip.


**The break-even test.** Drivers who leave the highway may slow down everyone wherever they end up. For the net gain to vanish, each one would have to add this much total delay for other people:

| Road model | I-5, Federal Way to Seattle, a.m. | I-90, Issaquah to Seattle, a.m. |
| --- | --- | --- |
| Queue (main case) | 204 minutes | 61 minutes |
| No queue, steep | 41 minutes | 16 minutes |
| No queue, gradual | 14 minutes | 5 minutes |

For scale, our [commute model](../puget-sound-commute-mode-choice/README.md) puts the delay one peak-hour car trip causes others at about 15.5 minutes. So the main case survives diversion if only about 9% leave and they cause delay near that average. Cars pushed onto streets that are already full would cause more. In the gradual case it could wipe out the gain, most easily on I-90.

## How the model works

1. **The road.** Each commute is one stretch with a bottleneck. Below capacity (1,658 cars per lane an hour), speed follows the curve Cook and Li measured on I-405. Above it, a queue forms.
2. **Drivers.** Each has an ideal arrival time and a value of time, and picks a five-minute departure slot or stays off the highway. They weigh driving time, arriving early or late, and the toll. The weights are Cook and Li's I-405 estimates, converted from 2019 to 2024 dollars.
3. **How readily drivers leave.** Set so that a toll like SR 520's first-year average ($2.59) cuts traffic by the 36% seen there. SR 520 has I-90 as a free alternative, and I-5 has nothing as close, so this probably overstates how many would leave I-5. The 36% is for the whole day. [WSDOT's charts](../../datasets/sr-520-tolling-before-after/README.md) show about 26% from 5 to 10 a.m., another reason to think this overstates leaving. Making drivers half as ready to leave changes the gain little ($9.01 against $9.59).
4. **Fitting.** For each commute we set the number of potential drivers and the average ideal arrival time to match WSDOT's 2024 peak travel time and the middle of the slow period ([baseline_fit.csv](baseline_fit.csv)).
5. **Tolls.** Chosen to maximize drivers' gains plus toll revenue.

To rerun: `python library/analysis/i5-i90-full-congestion-pricing/model.py`, then `chart.py`. It takes about two minutes. `rerouting.py` needs the road model's large files first; its first lines say how.

## Local fit

- **Suits the region.** Driver preferences come from I-405, and the response to tolling every lane comes from SR 520, so both key inputs were measured here.
- **Doubtful fit.** I-405's speed curve and southbound-morning preferences are applied to I-5, I-90 and evening trips without a test. Evening trips home may be more flexible, or less.

## Limitations

- **The gains are not regional totals.** They are per driver, per trip along the whole commute. Adding them up needs lane-by-lane volumes we don't have. The model also keeps the I-5 morning slow period going about 75 minutes too long on both commutes, so it likely has too many cars there.
- **Many drivers use only part of a corridor.** Their tolls and gains would be smaller, as the half-corridor test shows.
- **The other options stay as they are.** Buses, Link, carpool lanes and other roads don't get faster or slower in the main model, and nobody moves home or changes jobs.
- **Not counted:** collection costs, crashes, emissions, freight, and reliability on ordinary days. Freight and reliability would probably add to the gain, and collection costs would reduce it.
- **Our own assumptions, not sourced:** half of potential drivers use the highway today (Cook and Li found 46% to 55% on I-405), the alternative trip takes halfway between open-road and peak time, and the shape of the two no-queue roads. The stress tests vary each of them, and the shape of the road matters by far the most.
- **The main source for driver preferences is a working paper,** not yet peer reviewed, with wide error ranges.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Peak travel times in 2024, and how often each commute is slower than 36 mph by time of day | WSDOT Multimodal Mobility Dashboard, in our dataset [wsdot-corridor-performance-puget-sound](../../datasets/wsdot-corridor-performance-puget-sound/README.md) | travel_times.csv and severe_congestion.csv, 2024 | 2026-12-22 | TODO |
| Driver preferences: price -0.878 per dollar, travel time -21.877, early -4.428 and late -5.924 per hour; ideal arrival times spread by 1.152 hours | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Table A.2, appendix page 10 | 2026-12-22 | TODO |
| Value of an hour's travel: mean $24.91, 5th and 95th percentiles $16.75 and $47.32, in 2019 | Same paper | Page 3 | 2026-12-22 | TODO |
| I-405's speed curve: jam speed 7.567 mph, free-flow 63.932 mph, critical density 26.194 | Same paper | Equation 7; Table A.4, appendix page 12 | 2026-12-22 | TODO |
| 46% to 55% of potential drivers use I-405; tolling some regular lanes raised $62 per driver per year and gained $16 net | Same paper | Table 2, page 31 | 2026-12-22 | TODO |
| Traffic on SR 520 fell about 36% when tolling began in December 2011; weekday rates in the first fiscal year ran from $1.60 to $3.50 (ten daytime periods averaging $2.59) | Stantec for WSDOT, SR 520 Bridge Traffic and Revenue Study, Fall 2025 Report, January 26, 2026: https://wsdot.wa.gov/sites/default/files/2026-11/Toll-SR520Bridge-TrafficRevenue-Study-2026.pdf | Section 2.3.1, page 2-3; Table 2-2, fiscal 2012 row | 2026-12-22 | TODO |
| In Bangalore, delay rises in a straight line with traffic density, which keeps the gains from peak tolls small | Kreindler, "Peak-Hour Road Congestion Pricing", Econometrica 92(4), 2024 (read in the January 2022 draft: https://matthewturner.org/ec2410/readings/Kreindler_unp_2022.pdf) | Introduction; Figure 4 | 2026-12-22 | TODO |
| Drivers choose departure times against a queue at a bottleneck | Vickrey, "Congestion Theory and Transport Investment", American Economic Review 59(2), 1969, 251-260 | TODO page (not opened by our agent; cited through Kreindler) | TODO | TODO |
| Consumer prices averaged 229.594 in 2012, 255.657 in 2019, 304.702 in 2023 and 313.689 in 2024 | US Bureau of Labor Statistics, CPI-U, series CPIAUCNS on FRED: https://fred.stlouisfed.org/series/CPIAUCNS | Mean of the 12 months | 2026-12-22 | TODO |
| USDOT values an hour of personal travel at $19.40 (2023 dollars) | Our dataset [usdot-value-of-travel-time](../../datasets/usdot-value-of-travel-time/README.md) | Personal travel | 2026-12-22 | TODO |
| Traffic by road with and without a toll, 7 to 8 a.m., if drivers change only their route | This analysis: rerouting.py, from the [road model](../../maps/puget-sound-commute-road-volumes/README.md) | rerouting.csv | 2026-12-22 | TODO |
| One more peak-hour car trip adds about 15.5 minutes of delay for others | Our [commute mode-choice analysis](../puget-sound-commute-mode-choice/README.md) | commute_externality.csv, all car commuters | 2026-12-22 | TODO |
