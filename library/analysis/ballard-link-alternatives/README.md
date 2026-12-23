---
title: Ballard Link alternatives: commuters served and time saved against cost (Sound Transit Draft EIS, December 2026)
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
framework: Logit mode choice and user benefit (the change in the log-sum) from our commute mode-choice model, run on the transit network with each alternative's stations added
framework_source: Small, K. A. and Rosen, H. S. (1981), "Applied welfare economics with discrete choice models", Econometrica 49(1), 105-130; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press
code: [build_lines.py, run_cases.py, compare.py, fullday_cases.py, fullday_compare.py, fullday_benefits.py, roi.py]
---

## Bottom line (updated 2026-12-21)

- **Question:** Sound Transit's Draft EIS for the Ballard Link Extension (December 2026; comments due 9 February 2027) offers several alternatives in each of four segments, with capital costs from $17.4 to $27.0 billion end to end. What does each buy in travel time for its cost, and what could make the project better value?
- **Answer:** On travel time, no version of Ballard Link comes near repaying its cost, and no realistic change to its cost or schedule alters that.
  - **The preferred line:** on Sound Transit's 2046 network, with PSRC's forecast of 2046 homes and jobs, it saves riders 14,764 hours a weekday and draws 80,900 boardings at its stations (85% of Sound Transit's forecast). At $27.68 an hour, 7% and 30 years, that returns 4.4 cents for each dollar of cost (benefit-cost ratio 0.044), or 16 cents with every favourable assumption together.
  - **Cost decides between alternatives.** The lowest-cost whole line, which merges the Denny and South Lake Union stations (DT-4), saves 11% fewer hours but costs $1.6 billion less. It returns the same 4.3 cents a dollar and loses $0.75 billion less in present value.
  - **Cheaper and faster is still far short.** A further 30% off capital, opening in 2039 instead of 2042, and denser zoning near the stations together raise DT-4 to 7.1 cents a dollar. It still loses $7.3 billion in present value.
  - **Buses do better per dollar.** Bus rapid transit on the RapidRide D Line (dedicated lanes from Market St to downtown, twice as often) returns 38 cents a dollar. It saves about a ninth of the preferred line's hours, for $0.17 to $0.34 billion, and could open around 2031. At-grade light rail on 15th Ave (the 2014 study's Corridor C) returns 6 cents.
  - **A longer life and car savings (2026-12-22)** add little at 7%: 100 years of operation and savings on driving and owning cars together raise the preferred line to 6.3 cents a dollar, and the DT-4 package to 10 cents. USDOT's residual-value method gives more, 10 cents for the preferred line alone, but values the line's remaining life at what it cost (see "A 100-year life and car savings").
  - **What travel time leaves out.** One leading study (Tsivanidis 2026, on Bogotá) finds travel-time calculations capture about half of the full benefit, the rest coming from homes and jobs moving near stations. Here, land near Link stations rose 11% within five years of opening and 19% later, and new building shifted toward stations ([station land value analysis](../link-station-home-prices/README.md)). Ballard Link's land value uplift is at most $2.5 to $4.5 billion. Neither closes a gap of about $10 billion.
- **How sure we are:** Medium on the size of the gap, low on choices between nearby station sites. The model carries 77% of Link's real riders and about half between Capitol Hill and Northgate, so benefits could be up to twice what we show; that is still far from break-even. Left out: car owners' money savings, safety, emissions, reliability, bus restructures, and the value of the housing itself.
- **Earlier results:** on today's network (2026-12-17 and 18), the choice of Chinatown-International District station mattered most through transfers, and the Prospect Street and 15th Avenue routes bought 3 to 4% more time saved for over $1 billion more (see "Finding" and "The full day").

## Recommendations (2026-12-21)

Sound Transit's Board kept Ballard Link in the updated ST3 plan it adopted on 28 May 2026, so these take the project as going ahead and aim to get the most from each dollar. Each is tied to a decision in front of Sound Transit, Seattle or the state.

1. **Choose the lowest-cost alternatives in the Draft EIS** (comments due 9 February 2027). In every comparison we ran, the difference between alternatives is decided by cost, not benefit. Merging Denny and South Lake Union (DT-4) is the cheapest whole line and improves the net present value by $0.75 billion; the extra $1.2 to $1.4 billion for the Prospect Street and 15th Avenue routes buys 3 to 4% more time saved. A shallow 5th Avenue Chinatown-International District station adds riders through an easier transfer, but the downtown route that comes with it (DT-3b) costs more than it adds: $0.37 billion less in present value.
2. **Cut capital cost through station design.** Stations are where expensive projects' costs go. The Transit Costs Project (NYU Marron Institute, 2023) recommends simple station boxes little larger than the platforms, stations as shallow as possible, cut-and-cover stations where the ground allows, standard designs repeated across projects, and permanent in-house engineering staff to direct consultants. Sound Transit says it has found $3 billion of savings on Ballard Link and is looking for more, and proposed Board direction in May 2026 asked for a report on delivery models, permitting and technology. Each 15% off capital raises the return by about 0.7 to 0.8 cents a dollar; 30% off saves $2.8 billion in present value on DT-4.
3. **Build faster, but for riders' sake, not the economics.** Opening in 2039 instead of 2042 brings benefits three years sooner but also brings costs sooner, so the return rises only from 4.3 to 4.7 cents and the present-value loss grows. Sound Transit's own list includes permitting reform; the Transit Costs Project adds accepting more surface disruption during construction. Sound Transit has also said that without about $1 billion more in savings or funding by 2030, service beyond Seattle Center could slip to around 2060.
4. **Build bus rapid transit on 15th Ave W and Elliott Ave now.** It is the best value we tested, and Ballard will wait until 2042 at the earliest for light rail. Even counting only the years until Ballard Link opens, it returns 26 cents a dollar, six times Ballard Link's. The dedicated lanes would take road space from cars and freight on a designated freight route, which our model does not count; that trade-off is the City's and King County Metro's to weigh.
5. **Upzone around the stations, including industrial land.** Seattle and the state control this. More homes and jobs near the stations raise Ballard Link's benefits by 7 to 9% in our tests, and the housing has value of its own that our travel model does not count. Seattle's draft industrial zoning keeps housing out of Smith Cove and Ballard's industrial side, and HB 1491 lets cities exclude industrial land from its station-area density.
6. **Use land value capture for funding, not to justify the project.** Value capture (listed among financing tools in proposed Board direction in May 2026) could raise part of the $2.5 to $4.5 billion uplift near Ballard's stations to close the funding gap. It moves money from landowners to the project rather than creating new benefits, so it changes who pays, not whether the project is worth its cost.

**Results behind these** ([roi_2046_lu46_vs_base_split.csv](roi_2046_lu46_vs_base_split.csv); 2046 homes and jobs, against the base with trains split by demand, 7% over 30 years):

| Option | Riders' hours saved per weekday | PV of benefits ($ billion) | PV of costs ($ billion) | NPV ($ billion) | Benefit-cost ratio |
| --- | --- | --- | --- | --- | --- |
| Preferred line | 14,764 | 0.47 | 10.70 | -10.23 | 0.044 |
| DT-4 (lowest-cost whole line) | 13,125 | 0.42 | 9.90 | -9.48 | 0.043 |
| DT-4, capital 15% lower | 13,125 | 0.42 | 8.50 | -8.08 | 0.050 |
| DT-4, capital 30% lower | 13,125 | 0.42 | 7.10 | -6.68 | 0.059 |
| DT-4, open 2039 | 13,125 | 0.52 | 10.93 | -10.41 | 0.047 |
| DT-4, zoning near stations [a] | 13,125 | 0.46 | 9.90 | -9.44 | 0.046 |
| DT-4, all three together | 13,125 | 0.56 | 7.86 | -7.29 | 0.071 |
| Bus rapid transit (D Line), 30 years | 1,687 | 0.11 | 0.30 | -0.19 | 0.38 |
| Bus rapid transit, only until Ballard Link opens (2031 to 2041) | 1,687 | 0.07 | 0.26 | -0.19 | 0.26 |
| At-grade light rail (Corridor C) | 1,961 | 0.06 | 1.06 | -1.00 | 0.060 |

[a] The preferred line's gain from the "added" zoning scenario (8.7% more riders' hours), applied to DT-4; DT-4 was not run with the zoning itself.

The 30% capital cut is a test of scale, not an estimate: we found no figure for what the Transit Costs Project's measures would save on Ballard Link.

## Finding

Each case adds the line to our transit network as a branch of the 1 Line. The 1 Line's trains from the south continue at SODO into the new tunnel, and the rest of the 1 Line keeps running north from SODO through today's tunnel, so service there is unchanged. The [commute mode-choice model](../puget-sound-commute-mode-choice/README.md) then compares each morning commute between tracts with and without the line.

**Measures:**
- New transit commuters.
- Net commuter hours saved each weekday morning: time gained minus time lost, in minutes of riding at each trip's length (the change in the log-sum, Small and Rosen 1981).
- Morning commuters boarding and leaving at each station.

Costs are the sum of the four segments' capital cost ranges ([Draft EIS Table 2-4](../../datasets/sound-transit-ballard-link-draft-eis/README.md), 2024 dollars). The EIS warns those ranges are not strictly additive; for the preferred line the sum, $19.0 to 21.5 billion, is close to its own end-to-end $19.1 to 21.5 billion.

| Case | Cost ($ billion, 2024) | Cost vs preferred | New transit commuters | Net hours saved per weekday morning | vs preferred |
| --- | --- | --- | --- | --- | --- |
| **Preferred** (CID-3, DT-3a, SIB-1, IBB-2b) | 19.0 to 21.5 | | 1,036 | 1,309 | |
| Elevated 14th Avenue, IBB-1a | 19.1 to 21.7 | +0.15 | 1,031 | 1,297 | -1% |
| Tunnel 14th Avenue, IBB-2a | 19.2 to 21.7 | +0.20 | 1,043 | 1,310 | 0% |
| Prospect St + elevated 14th Avenue, SIB-2 + IBB-1b | 20.2 to 23.1 | +1.40 | 1,080 | 1,346 | +3% |
| Prospect St + 15th Avenue moveable bridge, SIB-2 + IBB-3 | 20.0 to 22.8 | +1.15 | 1,083 | 1,356 | +4% |
| **Consolidated Denny/SLU, DT-4** (lowest cost) | 17.4 to 19.9 | **-1.60** | 1,037 | 1,343 | +3% |
| 4th Avenue shallow, CID-1a + DT-3b | 20.4 to 23.4 | +1.65 | 1,369 | 1,770 | +35% [a] |
| 4th Avenue deep, CID-1b + DT-3b | 20.5 to 23.4 | +1.70 | 1,331 | 1,735 | +33% [a] |
| 4th Avenue shallower, CID-1c + DT-3b | 20.4 to 23.3 | +1.60 | 1,369 | 1,770 | +35% [a][b] |
| 5th Avenue shallow, CID-2a + DT-3b | 19.6 to 22.5 | +0.80 | 1,366 | 1,777 | +36% [a] |
| 5th Avenue deep, CID-2b + DT-3b | 19.8 to 22.7 | +1.00 | 1,332 | 1,737 | +33% [a] |
| 5th Avenue diagonal, CID-2c + DT-3b | 19.4 to 22.2 | +0.55 | 1,366 | 1,777 | +36% [a][b] |
| CID-2a + DT-1 | 20.1 to 23.5 | +1.55 | 1,274 | 1,547 | +18% [a] |
| CID-2a + 6th Avenue/Mercer, DT-2 + SIB-3 | 22.8 to 26.2 | +4.25 | 1,303 | 1,686 | +29% [a] |
| Highest cost (CID-1a, DT-2, SIB-3, IBB-1a) | 23.7 to 27.3 | +5.25 | 1,294 | 1,648 | +26% [a] |

Diagnostic runs (not combinations the EIS studies) split the gap between the preferred route and the others:

| Diagnostic | New transit commuters | Net hours | vs preferred |
| --- | --- | --- | --- |
| Preferred CID-3 with DT-3b's downtown route | 1,283 | 1,665 | +27% |
| CID-2a with the preferred downtown route DT-3a | 1,101 | 1,407 | +7.5% |
| Preferred, without the 0.75-minute longer Westlake transfer | 1,047 | 1,326 | +1.3% |

[a] Most of this gap is the downtown route, not the Chinatown-ID station. DT-3b's Midtown Station (5th Avenue and Columbia Street) sits 190 m from the point that stands for a downtown tract with 46,000 jobs; DT-3a's Midtown Station (4th Avenue and James Street) is 510 m from it. Our tract geography cannot tell a 300 m station move from a real change in access, and Sound Transit's model, with smaller zones, ranks DT-3a's Midtown Station higher (20,200 daily boardings against 14,800). **We do not trust this part of the result.**

[b] We could not place CID-1c and CID-2c differently from CID-1a and CID-2a, and the EIS gives no figure for their extra transfer or access time, so the model treats each pair as the same station. Sound Transit forecasts CID-2c far below CID-2a (8,800 against 18,100 station boardings).

Files: [comparison.csv](comparison.csv), [cases.csv](cases.csv), and per case `results/scenario_<case>.csv` and `results/stations_<case>.csv`.

**Reading it.**

1. **Downtown (DT).**
   - Dropping the South Lake Union station (DT-4) costs our model nothing: the station's commuters walk to Denny or Westlake instead, and everyone riding through gains a minute. Sound Transit's forecast has the segment's project stations at 66,200 daily boardings against 72,300 (8% fewer), and the whole segment at 153,700 against 161,300. Both models say any loss is small next to a $1.6 billion saving.
   - DT-2 (6th Avenue and Mercer Street) is the dearest downtown route and does not beat DT-3b in our model.
2. **South Interbay and the Salmon Bay crossing (SIB, IBB).**
   - With the stations in the same places, a tunnel, a fixed bridge and a moveable bridge carry the same commuters; the moveable bridge's openings are not modelled.
   - The 15th Avenue routes (IBB-3 with its moveable bridge, and IBB-1b) only connect to SIB-2, which costs $1.1 to 1.4 billion more than SIB-1. SIB-2's Prospect Street station adds 3 to 4% in our model and nothing in Sound Transit's (3,400 boardings for every South Interbay alternative). The elevated 14th Avenue route with a fixed bridge (IBB-1a) connects to SIB-1 and costs about the same as the preferred tunnel; its fixed bridge falls short of the Coast Guard's preliminary 205-foot clearance (EIS p. 2-41).
   - 14th against 15th Avenue in Ballard is within 1% in our model and 4% in Sound Transit's. The two disagree on which is better, which is a sign the difference is below what either can measure.
3. **Chinatown-ID (CID).**
   - Held to the same downtown route, a shallow station on 5th Avenue (CID-2a) instead of Dearborn Street (CID-3) adds 65 commuters (6%) and 98 hours (7.5%) a morning. It also cuts the time lost by riders from the south, who in every alternative must change trains to reach today's tunnel: 761 hours lost against 838.
   - Sound Transit's forecast agrees on direction: its proposed station has 3,200 boardings with CID-3 and 18,100 with CID-2a, and it says the differences mostly reflect where people transfer.
   - Deep stations (CID-1b, CID-2b) add 1 to 2 minutes from street to platform (we use 1.5) and lose about 2% of hours against their shallow twins, and cost up to $0.2 billion more.
   - The 4th Avenue stations cost $0.7 to 1.1 billion more than the matching 5th Avenue ones (midpoints) (the 4th Avenue South Viaduct rebuild, and roughly 6 more years of construction) and gain no commuters over them in our model.

**Size.** Each morning the preferred line brings about 1,040 new transit commuters between tracts and saves about 1,300 net commuter hours (2,150 gained, 840 lost). These are a small part of what the line would carry, so they are for comparing alternatives, not for a benefit-cost ratio. Sound Transit forecasts 137,000 daily riders on the project in 2046 for all trips, and 15,000 more transit trips system-wide.

## The full day (2026-12-18)

The [full-day model](../puget-sound-full-day-model/README.md) adds trips other than commuting (from the PSRC household travel survey), every part of the weekday, and car ownership that responds to transit access. Each case's line is built into the network for all six parts of the day ([fullday_cases.py](fullday_cases.py), [fullday_compare.py](fullday_compare.py), [fullday_comparison.csv](fullday_comparison.csv)).

**Rerun 2026-12-18 with the full-day model's jurisdiction terms** (transit use outside Seattle lower than the other terms predict; see that model's README).
- More of the model's riders are now in Seattle, where the line runs. So every case gains riders and hours: the preferred line goes from 3,423 to 4,058 new trips, and from 2,953 to 3,865 net hours a weekday.
- The benefit-cost ratio goes from 0.009 to 0.012.
- The ranking of alternatives and the cost differences between them are unchanged.

New weekday transit trips use the main car-ownership setting; the range runs from no ownership response to the survey's full effect.

| Case | Cost vs preferred ($ billion) | New weekday transit trips (range) | vs preferred | Commutes / other trips | Households giving up a vehicle | Weekday boardings at the new stations |
| --- | --- | --- | --- | --- | --- | --- |
| **Preferred** (CID-3, DT-3a, SIB-1, IBB-2b) |  | 4,058 (4,027 to 4,165) |  | 1,122 / 2,936 | 147 | 29,004 |
| **DT-4**, consolidated Denny/SLU (lowest cost) | -1.60 | 3,879 (3,855 to 3,970) | -4% | 1,122 / 2,756 | 145 | 28,339 |
| SIB-2 + IBB-3, Prospect St and 15th Avenue bridge | +1.15 | 4,231 (4,195 to 4,353) | +4% | 1,176 / 3,055 | 166 | 29,529 |
| CID-2a + DT-3b | +0.80 | 5,005 (4,943 to 5,207) | +23% [a] | 1,503 / 3,502 | 218 | 33,364 |
| CID-2b + DT-3b (deep) | +1.00 | 4,778 (4,721 to 4,964) | +18% [a] | 1,464 / 3,314 | 204 | 32,562 |
| Diagnostic: CID-2a with the preferred downtown route |  | 4,357 (4,312 to 4,510) | +7% | 1,203 / 3,155 | 180 | 30,310 |
| Highest cost (CID-1a, DT-2, SIB-3, IBB-1a) | +5.25 | 4,730 (4,682 to 4,891) | +17% [a] | 1,420 / 3,311 | 191 | 30,834 |

[a] As in the morning-commute table, most of this is the Midtown station's position downtown, which our tract geography cannot be trusted on.

**Reading it.**

1. **Most of the line's riders already ride transit.** The preferred line carries about 29,000 boardings a weekday at its new stations but adds only about 4,100 transit trips. The rest move from buses and the existing tunnel. Sound Transit's forecast has the same shape: 137,000 riders on the project and 15,000 more trips system-wide in 2046.
2. **Trips other than commuting are nearly three quarters of the new riders** (2,936 of 4,058). This is why the full day changes the answer on DT-4: the morning commute model found no loss from merging the Denny and South Lake Union stations, but trips other than commutes lose 180 riders (6% of their gain). For $1.6 billion less, DT-4 still costs only 179 riders a weekday (4%) in our model; Sound Transit's forecast has its project stations 8% lower.
3. **The Prospect Street route** (SIB-2 with the 15th Avenue moveable bridge) adds 173 riders (4%) for $1.15 billion more.
4. **The Chinatown-ID station:** with the downtown route held the same, a shallow 5th Avenue station adds 7% (299 riders), about what the morning commute showed (7.5% of hours). The deep version (CID-2b) has 5% fewer new riders than the shallow one (4,778 against 5,005, both with DT-3b).
5. **Car ownership responds only a little.** 147 households give up a vehicle with the preferred line at the main setting, 618 at the high one. Their trips are a small part of any case's new riders: the range from no response to the full survey effect is -1% to +3% of the main figure.

**Time saved for all riders, against cost and net new trips** ([fullday_benefits.py](fullday_benefits.py), [fullday_benefits.csv](fullday_benefits.csv)).

Riders' net hours saved per weekday cover every commute and other trip the full-day model has today: time saved by people who already ride, half the gain of people who switch, and time lost where a trip gets worse ([benefits.py](../puget-sound-full-day-model/benefits.py); the log-sum measure, Small and Rosen 1981). The yearly value uses $27.68 an hour (USDOT's personal value scaled to Seattle incomes) and 250 weekdays. That figure leaves out weekends, drivers' time on less crowded roads, trips under 1.5 miles and any growth, so it understates a year.

| Case | Cost vs preferred ($ billion) | Net new weekday transit trips | Riders' net hours saved per weekday (commutes / other) | Value per year ($ million) | Capital cost per net new weekday trip ($ million) | Capital cost per weekday hour saved ($ million) |
| --- | --- | --- | --- | --- | --- | --- |
| **Preferred** |  | 4,058 | 3,865 (1,636 / 2,229) | 26.7 | 5.0 | 5.2 |
| **DT-4** (lowest cost) | -1.60 | 3,879 | 3,630 (1,651 / 1,979) | 25.1 | 4.8 | 5.1 |
| SIB-2 + IBB-3 | +1.15 | 4,231 | 3,967 (1,709 / 2,258) | 27.5 | 5.1 | 5.4 |
| CID-2a + DT-3b [a] | +0.80 | 5,005 | 4,968 (2,222 / 2,746) | 34.4 | 4.2 | 4.2 |
| CID-2b + DT-3b [a] | +1.00 | 4,778 | 4,680 (2,168 / 2,511) | 32.4 | 4.5 | 4.5 |
| Diagnostic: CID-2a with the preferred downtown route |  | 4,357 | 4,297 (1,769 / 2,527) | 29.7 |  |  |
| Highest cost [a] | +5.25 | 4,730 | 4,400 (2,066 / 2,334) | 30.4 | 5.4 | 5.8 |

- **Riders gain and lose.** The preferred line saves riders 7,400 hours a weekday and costs others 3,535, so the net is 3,865. Most of the loss is riders from the south, who in every case must change trains to reach today's tunnel. The Chinatown-ID stations with a transfer in the complex cut that loss to about 3,250.
- **DT-4** gives up 236 hours a weekday ($1.6 million a year) and 179 new trips for $1.6 billion less. The saving equals about 980 years of the lost value, before discounting.
- **SIB-2 + IBB-3** buys 102 more hours a weekday for $1.15 billion more, about 1,600 years of that extra value.
- **A shallow 5th Avenue Chinatown-ID station** with the preferred downtown route (diagnostic) adds 431 hours a weekday (11%) and 299 trips (7%). Our model can't price this combination, because the EIS pairs the 5th Avenue stations with DT-1, DT-2 or DT-3b, not DT-3a.
- **The whole line** costs about $5 million of capital per net new weekday transit trip and about $5 million per weekday hour saved, at today's trips. These are not benefit-cost ratios. Sound Transit's 2046 forecast has about 3.3 times our station boardings, and a year has weekends.

### Social return: net present value (2026-12-18)

[roi.py](roi.py) ([roi_main.csv](roi_main.csv), every setting in [roi.csv](roi.csv)) sets each case's long-run benefits to travellers against its capital and operating costs.

**Benefits**, per weekday at today's demand:
1. **Transit riders' time saved** (above): faster rides, fewer or easier transfers, shorter walks and waits, net of time lost.
2. **Drivers' time saved** on less crowded roads. Each car trip taken off the road saves the other vehicles that part of the day's marginal external delay (the road model's). This adds 136 hours a weekday for the preferred line (34 to 383 across the road model's low and high cases).
3. **Trips that did not happen before by any mode**, valued at their travel time times the value of time, as asked. The PSRC survey shows no more trips where transit access is better: -0.010 per unit of access, 95% interval -0.034 to +0.013 ([induced.py](../puget-sound-full-day-model/induced.py)). So the main case counts none. The high case uses the top of the interval at 66 minutes a trip, and it still comes out close to zero or negative for most cases, because the line makes transit access worse in some tracts (riders from the south must change trains).

Hours are worth $27.68, constant in real terms. A year is 250 weekdays (weekends are not modelled), or 308 weekday-equivalents with weekends (Metro's 2024 annual bus trips over its weekday rides, rough).

**Costs** (2024 dollars):
- **Capital:** the case's range (midpoint; low and high ends as settings), spread evenly over 2032 to 2041.
- **Operating:** $125 million a year from 2042 (the Draft EIS gives $120 to 130 million for the line, not by alternative).
- **Not included:** light rail vehicles (not in the EIS capital costs), changes to bus service, construction disruption, and any residual value after the analysis period.

**Discounting:** to 2026 at 7% real over 30 years of operation (main), with 3.1% and 60 years as settings. The 7% is USDOT's current rate (Benefit-Cost Analysis Guidance, 2026 update, Section 4.3, read 2026-12-22); its 2025 update had used 3.1%.

| Case | PV of benefits ($ billion) | PV of capital ($ billion) | PV of operating ($ billion) | NPV ($ billion) | Benefit-cost ratio | NPV vs preferred ($ billion) |
| --- | --- | --- | --- | --- | --- | --- |
| **Preferred** | 0.125 | 10.14 | 0.56 | -10.58 | 0.012 |  |
| **DT-4** (lowest cost) | 0.117 | 9.34 | 0.56 | -9.79 | 0.012 | **+0.79** |
| SIB-2 + IBB-3 | 0.128 | 10.72 | 0.56 | -11.15 | 0.011 | -0.57 |
| CID-2a + DT-3b [a] | 0.160 | 10.54 | 0.56 | -10.94 | 0.014 | -0.37 |
| CID-2b + DT-3b [a] | 0.151 | 10.64 | 0.56 | -11.05 | 0.013 | -0.47 |
| Highest cost [a] | 0.142 | 12.77 | 0.56 | -13.19 | 0.011 | -2.61 |

Settings for the preferred line, one at a time:

| Setting | PV of benefits ($ billion) | NPV ($ billion) | Benefit-cost ratio |
| --- | --- | --- | --- |
| Main | 0.125 | -10.58 | 0.012 |
| 3.1% discount rate | 0.339 | -15.94 | 0.021 |
| 60 years | 0.141 | -10.64 | 0.013 |
| With weekends | 0.154 | -10.55 | 0.014 |
| Sound Transit's 2046 demand (3.3 times ours) | 0.410 | -10.29 | 0.038 |
| Drivers high | 0.132 | -10.57 | 0.012 |
| All of the above favourable settings, and induced trips high | 1.832 | -15.06 | 0.108 |

At a lower discount rate the NPV falls further, even though benefits rise: the capital is spent sooner than the benefits arrive, so a lower rate raises the present value of the costs more.

**Reading it.**

1. **On time savings alone, none of the alternatives comes near repaying its cost.**
   - **Main setting:** riders' and drivers' time is worth about 1.2% of the capital and operating cost in present value.
   - **Most favourable settings together:** 11 to 16%.
   - **Break-even:** the preferred line would need about 344,000 net hours saved a weekday at today's scale to break even in the main setting, against the 4,000 we find. With the favourable settings it needs about 35,000 at today's scale, or 115,000 at 2046 demand.
2. **The choice between alternatives is decided by cost,** because their benefits differ by a few tens of millions of dollars in present value while their costs differ by hundreds of millions to billions:
   - **DT-4** raises the NPV by $0.79 billion against the preferred line.
   - **SIB-2 + IBB-3** lowers it by $0.57 billion.
   - **The highest-cost line** lowers it by $2.61 billion.
   - The Chinatown-ID alternatives that come with DT-3b lower it by $0.37 to 0.48 billion, even with the Midtown gain our model may overstate.
3. **Why the benefits are so small here, and what a full appraisal would add.** This measures what was asked: travel time for trips today. Each of these raises the benefits:
   - **Money:** car switchers' savings on driving and parking. The mode models have no money terms, so this is left out.
   - **Other effects:** safety, emissions and reliability.
   - **Land use:** housing and jobs drawn near the stations, and wider productivity effects.
   - **Buses:** savings from restructuring them around the line.
   - **Growth:** Sound Transit forecasts about 3.3 times our station boardings in 2046.
   - **The line structure:** in our network the line keeps today's 1 Line frequency, so riders from the south lose about 3,500 hours a day changing trains. Sound Transit's 2042 plan runs more trains. Whether the second tunnel allows more trains is set out in the next section.
   - **Short trips and walking,** which are left out.

   The NPV here is therefore a floor for this frame, not an appraisal of the project.

   **Checked against Link's real riders (2026-12-18).** The full-day model has 77% of Link's average weekday boardings in 2026 (66% with waits and walks weighted), while it overstates Metro's buses by 28% ([full-day model](../puget-sound-full-day-model/README.md#local-fit)). If the line's benefits are short by the same share, they are about 30 to 50% higher than shown.
   - **Station by station, the shortfall is largest exactly where the Ballard line would run.** The model has about half the riders between Capitol Hill and Northgate, and 82% downtown. The new line's stations are mostly ones people walk to, in dense neighbourhoods, plus Seattle Center's events.
   - **So its benefits could be up to about twice what we show.** That's a real correction, but still far from the 25 to 110 times needed to break even.

### Does the second tunnel add train capacity? (2026-12-18)

The largest benefit left out of the social return could be capacity in the downtown tunnel: if the existing tunnel limits how often trains can run, a second tunnel would let every line run more often. This section sets out Sound Transit's case and a member's argument against it. Nothing here is modelled yet.

**Sound Transit's case** (Draft EIS main body, section 1.2.2.2, p. 1-7; Appendix M, p. M2-3):
- In the ST3 plan, the 1 Line (Tacoma Dome to Ballard) runs through the new tunnel. The 2 Line (Mariner to Downtown Redmond) and the 3 Line (West Seattle to Everett) run through the existing one.
- Its reason: with every ST3 extension built, the existing tunnel "would not have enough capacity to reliably serve downtown because of operational headway (service frequency) requirements and future passenger volumes." Sound Transit studied this in 2013 and 2014, and again in 2025.
- The new line would run every 5 minutes at peak (Table 2-2, p. 2-46). That is 12 trains an hour, so three lines in one tunnel would mean 36.
- The EIS gives no figure for the existing tunnel's capacity.

**Sound Transit's later operating plan uses 6 minutes, not 5.** A Sound Transit board presentation from August 2025 ("System Performance and ST3 Policies Review", slide 12) says of the three lines: "All lines planned to run every 6 minutes peak, 10 minutes off-peak." The 2 Line and 3 Line together would give "combined 3-minute peak service" between Mariner and Chinatown-ID. That is 10 trains an hour per line and 30 in all: 20 through the existing tunnel and 10 through the new one. The EIS does not explain why its table differs. One possibility, not confirmed, is that some trains would run only between Ballard and SODO.

**The argument against.** Suppose the existing tunnel can take a train every 2 minutes (30 trains an hour). Suppose also that each of the three lines has a street-level section that limits it to 10 trains an hour, and those limits remain after ST3 is built. Then three lines fit in the existing tunnel at their own limits, and a second tunnel adds no trains anywhere.

**What it turns on:**
1. **Each line's limit.** The Ballard to Tacoma Dome line runs at street level on Martin Luther King Jr. Way. Secondary sources say SDOT has long treated a train every 6 minutes as the limit there, so that trains do not disrupt the traffic signal cycles and pedestrian crossings. The same sources say Link's own signals allow a train about every 90 seconds. If that is right, the 5-minute peak in the EIS table cannot run through Rainier Valley, with or without the new tunnel; Sound Transit's 2025 plan of 6 minutes is consistent with the limit. We have not found the limit in a Sound Transit or SDOT document. We have not checked the 2 Line's street-level crossings in Bel-Red, or whether the 3 Line has any.
2. **"Reliably."** Scheduling 30 trains an hour through a tunnel whose limit is 30 leaves no recovery margin. Trains that come off street sections arrive bunched, and the lines merge at junctions on both sides of downtown. The practical limit is therefore below the signal minimum. That could cut the scheduled service a little, but it does not by itself call for a second tunnel.
3. **Passenger volumes.** Trains cannot be longer than four cars (main body, p. 2-45), so once they are full, carrying more means running more trains. Sound Transit forecasts about 3.3 times our station boardings. At our demand, crowding would not be the binding limit.

**If the argument holds,** the second tunnel's benefits are:
- access to Ballard, which this analysis already measures
- a second route through downtown when the existing tunnel is closed, which helps only as far as trains can move between the tunnels
- shorter lines, which Sound Transit says run more reliably than one Everett to Tacoma Dome line

None of these looks large enough to change the result above. The largest gap would then be growth: at Sound Transit's 2046 demand the benefit-cost ratio is still about 0.04.

**What Sound Transit's 2025 tunnel study adds** ([second-tunnel dataset](../../datasets/sound-transit-second-downtown-tunnel-assessment/README.md); counted in [Link capacity scenarios](../link-capacity-scenarios/README.md)):
- **The existing tunnel allows a train every 3 minutes (20 an hour) today, not 2.** The ventilation zones in the tunnels from Capitol Hill to the University of Washington and from Roosevelt to the Maple Leaf portal set the same limit (report p. 30).
- **Three lines every 6 minutes need 2 minutes (30 an hour).** That requires upgrades. Without them, three lines could each run no more often than every 9 minutes (p. v).
- **The second tunnel's gain is south of downtown, not north of Westlake.** With it, the 2 and 3 Lines fill the 20 trains an hour north of Westlake. Today's 15 could reach 20 with a short-turn service in the core.
- TODO: a primary source for the Rainier Valley limit. We still have only secondary sources for 6 minutes.

**Station check, full day** ([fullday_stations_vs_sound_transit.csv](fullday_stations_vs_sound_transit.csv)). Weekday boardings at the nine new stations of the preferred line against Sound Transit's 2046 daily boardings:
- rank correlation 0.93
- ours is 30% of theirs in total, with today's homes, jobs and buses
- the ratio runs from 0.16 at the Chinatown-ID station and 0.22 at Midtown to 0.48 at Denny

**Why Sound Transit's forecast is 3.3 times ours (2026-12-18).** Our rough breakdown; the factors overlap and are not fitted:
1. **Our model undercounts today's Link riders**, roughly ×1.4 to 1.8. It has 73% of Sound Transit's October 2026 station boardings, and about 50 to 80% at walk-up stations in dense neighbourhoods like the Ballard line's ([full-day model](../puget-sound-full-day-model/README.md#local-fit)).
2. **Growth to 2046**, roughly ×1.3 to 1.5. PSRC's corridor forecast, cited in the EIS, has population up 63% and jobs up 51% from 2018 to 2050. We use today's homes and jobs.
3. **Pandemic recovery**, up to about ×1.45.
   - Sound Transit's forecasts come from its Incremental Ridership Model (2019), calibrated on 2019 data.
   - Its base case assumes recovery from pandemic-era travel reductions (Appendix N.1, p. 3-20). Its low case, with those reductions persisting and lower growth, has 578,000 system trips against 842,000, and 90,000 project riders against 137,000.
   - Our model uses the 2023 survey and 2024 counts.
4. **The 2046 network.**
   - The full ST3 system feeds the new stations, and the downtown stations count transfers between the two tunnels. The EIS attributes the differences between the Chinatown-ID options largely to where light rail transfers happen (p. 3-21).
   - The gap is 4.4 times at the three downtown stations (47,900 against 11,000), and 2.6 times at the six to the north.
   - Our network is today's, with no extensions and no bus restructure.

The first three multiply to about 2.6 to 3.9, so the network accounts for whatever is left. Neither forecast includes special events (p. 3-20). At Sound Transit's demand the preferred line's benefit-cost ratio is 0.038; its low case would put it near 0.025.

### Ballard Link on the 2046 network (2026-12-20)

The cases above are built on today's network. Sound Transit's forecast is for its 2046 network, so we rebuilt the preferred
alternative on that network too, against the same network without Ballard Link.

**The network** (`network_2046.py`, from the [2046 network dataset](../../datasets/sound-transit-2046-network/README.md); the transit
map's `--add-lines` option; today's 1 and 2 Lines, the N Line and the Link shuttles taken off):
- **Lines:**
  - 1 Line: Tacoma Dome to Northgate, with Graham Street
  - 2 Line: Downtown Redmond to Mariner
  - 3 Line: Alaska Junction to Everett Station
  - Stride S1, S2 and S3
- **Headways:** without Ballard, each Link line runs every 9 minutes at peak, the most three lines can share north of Westlake
  without the second tunnel or upgrades. Off-peak, every 10 minutes. Stride runs every 10 minutes at peak and 15 off-peak.
- **Run times:**
  - Where Link runs today, today's timetable. On new track, Sound Transit's published times. Our Everett-to-Westlake time is
    59.5 minutes, against Sound Transit's 60 to downtown.
  - West Seattle has no published time. It is taken at Tacoma Dome Link's speed: 9 minutes from Alaska Junction to SODO.
  - Stride S1 and S2 take today's ST Express 560 and 535 times, so they are probably a little slow.
- **Shared track:** where added Link lines run from the same station to the same next one, riders take whichever train comes
  first, so the wait pools all of them. Without this, three lines every 9 minutes would each be waited for as if alone, though
  together they run every 3. That would give Ballard a false waiting saving in today's tunnel.

**The cases** (preferred alternative's stations and running times; `lines/network_2046_<case>.csv`):

| Case | Line structure | Peak headway, each line |
| --- | --- | --- |
| base | no Ballard Link | 9 minutes |
| ballard | Sound Transit's plan: the 1 Line runs from SODO through the second tunnel to Ballard; the 2 and 3 Lines keep today's tunnel | 6 minutes |
| ballard_9min | the same lines | 9 minutes (separates the line from the extra trains the tunnel allows) |
| ballard_seattle_center | the funded first segment: the 1 Line ends at Seattle Center | 6 minutes |
| ballard_stub | a line from a new Westlake station to Ballard; the other three stay in today's tunnel and the 1 Line turns at Northgate | 9 minutes, stub every 6 |

**Results** (`fullday_2046.py`: the full-day model on each network, today's homes and jobs; [fullday_2046.csv](fullday_2046.csv),
[fullday_2046_lines.csv](fullday_2046_lines.csv), [fullday_2046_benefits.csv](fullday_2046_benefits.csv); `roi_2046.py`:
[roi_2046.csv](roi_2046.csv)). Main car-ownership setting. Ballard cases are against the 2046 base; the base is against today.

| Network | New weekday transit trips | Riders' net hours saved per weekday | Weekday boardings at the Ballard stations | NPV, 7%, 30 years | Benefit-cost ratio |
| --- | --- | --- | --- | --- | --- |
| base, against today | 20,500 | 24,400 | | | |
| ballard | 8,800 | 10,700 | 55,000 | -$10.4 billion | 0.032 |
| ballard_9min | 5,700 | 6,300 | 50,400 | -$10.5 billion | 0.019 |
| ballard_seattle_center | 6,600 | 7,700 | 44,300 | no cost published | |
| ballard_stub | 5,100 | 5,500 | 48,100 | -$10.0 billion | 0.017 |

- **The 2046 network more than doubles Ballard Link's value in our model:**
  - On today's network the preferred alternative saved 3,900 hours a weekday, drew 29,000 boardings at its stations and had a
    benefit-cost ratio of 0.012. On the 2046 network it saves 10,700 hours, draws 55,000 boardings and has a ratio of 0.032.
  - About 40% of the saving comes from the extra trains the second tunnel allows (every 6 minutes instead of 9 on all three
    lines), not from the line itself: the same line every 9 minutes saves 6,300 hours.
- **Still far from paying for itself:** break-even is about 344,000 net hours a weekday. With Sound Transit's 2046 demand at
  these stations (1.7 times ours) the ratio is 0.056. With every favourable setting together (3.1%, 60 years, weekends, 2046
  demand, drivers' high case) it is 0.17.
- **The gap to Sound Transit's forecast narrows:** we now have 55,000 weekday boardings at the nine stations against Sound
  Transit's 95,400 (58%), up from 30%. The rest is growth to 2046, pandemic recovery and the model's own undercount of Link
  riders (today's model has 73% of Sound Transit's October 2026 count).
- **Stub and Seattle Center:**
  - The stub saves half the hours of the full plan for a little less capital ($17.4 to $21.1 billion in the second-tunnel
    report, against $19.0 to $21.5 billion), so its NPV is slightly less negative and its ratio lower.
  - Seattle Center only saves 72% of the full line's hours, but no cost for that segment is in our documents (TODO).
- **The 2046 base against today:** weekday transit trips rise from 362,500 to 383,000 (+5.7%) and trips entering Link from
  118,800 to 192,200. Part of the Link rise is method, not network: shared-track waits are pooled on the 2046 network but not
  on today's (where the 1 and 2 Lines share the tunnel).

**With 2046 homes and jobs** (`fullday_2046.py --land-use=2046`, `roi_2046.py --land-use=2046`;
[fullday_2046_lu46.csv](fullday_2046_lu46.csv), [fullday_2046_lu46_benefits.csv](fullday_2046_lu46_benefits.csv),
[roi_2046_lu46.csv](roi_2046_lu46.csv)). The runs above use today's homes and jobs. These add PSRC's LUV-it growth to 2046 (the
[LUV-it dataset](../../datasets/psrc-luv-it-land-use-forecast/README.md); the full-day model's `landuse.py`): 26% more people,
31% more households and jobs, most of it in growth centres near high-capacity transit.

| Network | New weekday transit trips | Riders' net hours saved per weekday | Weekday boardings at the Ballard stations (Sound Transit's 2046) | NPV, 7%, 30 years | Benefit-cost ratio |
| --- | --- | --- | --- | --- | --- |
| base, against today's network | 29,200 | 34,500 | | | |
| ballard | 13,100 | 15,600 | 80,900 (95,400) | -$10.2 billion | 0.047 |
| ballard_9min | 8,900 | 9,900 | 74,500 (95,400) | -$10.4 billion | 0.030 |
| ballard_seattle_center | 10,200 | 11,600 | 67,200 (75,600) | no cost published | |
| ballard_stub | 7,600 | 8,500 | 70,000 (72,000) | -$9.9 billion | 0.027 |

- **The gap to Sound Transit's forecast is mostly closed.** With its 2046 network and PSRC's 2046 homes and jobs, our model has
  85% of Sound Transit's boardings at the nine stations (80,900 against 95,400), up from 30% on today's network and homes.
  The rest is within what pandemic recovery and our model's undercount of today's Link riders (73% of the October 2026 count)
  could explain.
- **Growth raises Ballard's value by about half again** (15,600 hours a weekday, against 10,700 on today's homes and jobs, and
  3,900 on today's network). It is still far from paying for itself: the ratio is 0.047, and 0.17 with every favourable setting.
- **Transit use grows faster than the population.** On today's network, 2046 homes and jobs alone raise weekday transit trips
  from 362,500 to 533,400 (+47%, against 26% more people): commutes grow 26% and other trips 29%, and the share
  going by transit rises (commutes 6.2% to 6.8%, other trips 4.0% to 4.7%) because the growth lands in dense places.
- **Trains fill sooner** (link capacity analysis): without Ballard, Beacon Hill to SODO is 122% full in the busiest hour, close
  to the crowded-car limit; with Sound Transit's plan, 90%, and the new tunnel 92%.
- **Limits of the land use:** PSRC's forecast is the region's adopted targets, not a market prediction, and it does not depend
  on whether Ballard Link is built. Car travel times are today's (no added congestion, which would favour transit). Commuting
  grows by scaling today's tract-to-tract flows, so places with few commuters today gain few new ones however much they grow.

**Against a base with trains split by demand** (`fullday_2046.py --against=base_split`, `roi_2046.py --against=base_split`;
[fullday_2046_vs_base_split_benefits.csv](fullday_2046_vs_base_split_benefits.csv),
[fullday_2046_lu46_vs_base_split_benefits.csv](fullday_2046_lu46_vs_base_split_benefits.csv), [roi_2046_vs_base_split.csv](roi_2046_vs_base_split.csv),
[roi_2046_lu46_vs_base_split.csv](roi_2046_lu46_vs_base_split.csv)). The even base (three lines every 9 minutes) overfills the
1 Line south of SODO, so Sound Transit couldn't run it as is. `base_split` gives the 20 trains an hour north of Westlake to the
1 Line every 6 minutes and the 2 and 3 Lines every 12 (plan G2 in the link capacity analysis); `ballard_stub_split` is the
stub with the same split.

| Case, against base_split | Hours saved per weekday, today's homes and jobs | Benefit-cost ratio | Hours saved, 2046 homes and jobs | Benefit-cost ratio |
| --- | --- | --- | --- | --- |
| ballard (Sound Transit's plan) | 9,800 | 0.029 | 14,800 | 0.044 |
| ballard_9min | 5,400 | 0.016 | 9,000 | 0.027 |
| ballard_seattle_center | 6,900 | no cost | 10,800 | no cost |
| ballard_stub | 4,500 | 0.014 | 7,500 | 0.024 |
| ballard_stub_split | 5,500 | 0.017 | 8,500 | 0.027 |

- **A fairer base lowers Ballard's benefit only a little,** by 5 to 8%: the split base saves riders slightly more time than the
  even one (35,400 hours a weekday against today's network, with 2046 homes and jobs, against 34,500), but most of what the
  second tunnel adds, more trains on the 2 and 3 Lines and a direct line to Ballard, remains.
- **On train capacity the split base does about as well as Sound Transit's plan** (link capacity analysis): with 2046 homes and
  jobs, Beacon Hill to SODO is 88% full on base_split and 90% with the tunnel; the cost is fuller 2 and 3 Line branches (east of
  downtown 73%, north of Northgate 70%). So the tunnel's case rests on travel time, not on room for riders at this demand.
- **The stub gains from the split too** (8,500 hours against 7,500 with 2046 homes and jobs), but remains the weakest option
  for its cost.

**Limits:**
- Buses are left as they are today, because which ones the new lines replace isn't in the documents.
- The planned garages at the new stations aren't in today's lot data, so Fife, South Federal Way and Everett draw few riders.
- The T Line extension to Tacoma Community College is left out: its stations have no names yet.
- The same $125 million a year to run every case, including the stub (the EIS gives no figure by alternative). Induced trips
  are left out, as in roi.py's main case.
- Pooling assumes riders take the first train to the next station even where lines later split; this slightly understates waits
  for riders going past a branch point.
- Only the preferred alternative has been run on the 2046 network.
- **Train capacity** ([link capacity analysis](../link-capacity-scenarios/README.md), "Capacity on the 2046 network"): in the
  no-Ballard base, three lines every 9 minutes overfill the 1 Line south of SODO even at today's homes and jobs (107% of
  capacity, Beacon Hill to SODO). Sound Transit's plan runs it every 6 (79%). So the base as built here is not one Sound Transit
  could run as is. Against a base with trains split by demand (above), Ballard's benefit is 5 to 8% lower.

### Zoning near the Ballard Link stations (2026-12-21)

**What Seattle plans.** No station-area rezone exists yet: the City's station area planning for Ballard Link "will start after
station locations are finalized". Current and draft policy points housing and jobs to different stations:
- **Smith Cove:** the draft BINMIC subarea plan (June 2026) would "Maintain Industry and Innovation zoning in the vicinity of the
  future Sound Transit light rail stations at Smith Cove and Ballard" (policy BLU 3.1), and "Residential uses are not
  permitted in the II zone". The 26-acre Interbay Armory site is to redevelop with industry (Comprehensive Plan LU 13.26).
- **Interbay (Dravus):** light industry, arts and indoor sports near the station (BLU 3.2); the One Seattle Plan designates a
  new Dravus Neighborhood Center next to it.
- **Ballard:** reclassified as a Regional Center; its subarea plan is due in 2028. Industrial land west of the station could
  change only with "no net-loss of industrial land" in the BINMIC (BLU 3.5).
- **Seattle Center:** the Uptown Regional Center is to be expanded to half a mile around the station; South Lake Union and
  Denny lie in Regional Centers already zoned for towers.
- **State law:** HB 1491 (Chapter 267, Laws of 2025) requires an average of at least 3.5 FAR for housing and mixed use within
  half a mile of a light rail station, at the City's next plan update or progress report after a station is funded or
  completed. Only the segment to Seattle Center is funded, and industrial lots allowing only caretaker housing may be
  excluded.

**Two scenarios** ([zoning_scenarios.py](zoning_scenarios.py), [zoning_scenarios.csv](zoning_scenarios.csv)). On top of PSRC's
2046 forecast, homes are added in the station areas (tracts within half a mile) of Ballard, Interbay, Seattle Center, South
Lake Union and Denny, and jobs near Smith Cove, Interbay and Ballard, enough to raise the station areas' share of the growth
within 2 miles by the 18 points measured after past openings ([station land value analysis](../link-station-home-prices/README.md)):
7,600 more households (12.6% more than PSRC's 2046 in those tracts) and 5,300 more jobs (20.5%). "Moved" takes them from the
other tracts within 2 miles (not from other station areas), keeping the region's totals; "added" adds them to the region.

**Results** (`fullday_2046.py --land-use=2046 --zoning=<moved|added> --cases=base_split,ballard --against=base_split`; both
networks carry the same zoning, so the difference is what Ballard Link is worth with it):

| 2046 homes and jobs | Riders' net hours saved per weekday | Weekday boardings at the Ballard stations | Benefit-cost ratio (7%, 30 years) |
| --- | --- | --- | --- |
| PSRC's forecast | 14,764 | 80,900 | 0.044 |
| Zoning, moved | 15,735 (+6.6%) | 84,800 | 0.047 |
| Zoning, added | 16,049 (+8.7%) | 86,600 | 0.048 |

- **Zoning on this scale adds 7% to 9% to Ballard Link's travel benefit,** far from Severen's finding that 10% more density
  near Los Angeles's stations would have doubled its benefits. His measure includes housing and location choices, and Los
  Angeles started from little transit; most of the homes here go to Uptown, South Lake Union and Denny, which frequent buses
  and nearby Link stations already serve, so a new line saves their residents less.
- **The housing itself is not valued here.** In "added", 7,600 homes the region would otherwise lack are worth something to
  the people who live in them; that is the land value and housing benefit (the station land value analysis gives a ceiling)
  and needs the spatial model, not this travel model.
- **Smith Cove and Interbay stay job stations** under current policy; their station areas get no homes in either scenario.

### Bus rapid transit instead (2026-12-21)

What would a much cheaper project buy? [brt_scenario.py](brt_scenario.py) upgrades the RapidRide D Line, which already runs from
Ballard down 15th Ave W and Elliott Ave W through Uptown to downtown, on the 2046 network with 2046 homes and jobs, against the
same base with trains split by demand:
- **Speed:** between NW Market St and downtown (5.8 miles), buses run all day at the speed they are scheduled at when traffic
  is lightest (trips leaving 22:00 to 06:00), as dedicated lanes and signal priority would allow: 10% less riding time there at
  the morning peak, 15% at midday and 18% in the afternoon peak (today's timetable).
- **Frequency:** twice today's trips at every time of day (about every 4 minutes at peak).
- **Costs** ([brt_costs.csv](brt_costs.csv)): capital $168 million to $337 million, the corridor's length at half to all of
  the RapidRide G Line's cost per mile ($133.4 million for 2.3 miles, FTA); running cost $9.8 million a year more (weekday bus
  hours from 174 to 319 at King County Metro's $271 an hour). Built 2028 to 2030 and open in 2031, as the G Line took three
  years from funding to service.

| 2046 homes and jobs, against base_split | Riders' net hours saved per weekday | New weekday transit trips | PV of benefits | PV of costs | Benefit-cost ratio (7%, 30 years) |
| --- | --- | --- | --- | --- | --- |
| Ballard Link (Sound Transit's plan) | 14,764 | 12,851 | $0.47 billion | $10.70 billion | 0.044 |
| Bus rapid transit (D Line) | 1,687 | 923 | $0.11 billion | $0.30 billion | 0.38 (0.31 to 0.49 over the capital range) |

- **Bus rapid transit returns about nine times as much per dollar,** but still not its cost in the main setting: 0.38, and
  0.31 on Ballard Link's later timing. With every favourable setting (3.1%, 60 years, weekends, drivers' high case) it reaches
  0.78; Ballard Link reaches 0.16.
- **It buys about a ninth of Ballard Link's benefit for about 1% of its capital** (2% in present value). Its gains are smaller because the D
  Line already exists: faster trips on one corridor and shorter waits, against Ballard Link's new connections to South Lake
  Union, Seattle Center and the Chinatown-International District and the extra trains the second tunnel allows on all lines.
- **Not counted:** dedicated lanes on 15th Ave W and Elliott Ave W would take road space from cars and freight on a
  designated freight corridor, which this model does not slow; the buses the doubled service needs (as Ballard Link's trains
  are not counted); and the reliability of buses in their own lanes, beyond the light-traffic timetable.

### At-grade light rail instead (2026-12-21)

[atgrade_scenario.py](atgrade_scenario.py) adds the 2014 Ballard to Downtown study's Corridor C ("15th Avenue/At-Grade", Sound
Transit and the City): light rail at grade in its own lane on 1st Ave, Elliott Ave W and 15th Ave W and NW, with a new movable
bridge over Salmon Bay, from 1st & Stewart to NW 85th St (6.3 miles, nine stations at the study's locations). It takes the
study's midpoint times (17 minutes from Market St to downtown, 4.5 more to NW 85th) and runs every 6 minutes at peak, 10
off-peak, on the 2046 network with 2046 homes and jobs, against the base with trains split by demand. Capital is the study's
$0.8 billion to $1.2 billion (its dollar year is not stated; Sound Transit's Hilltop Tacoma Link extension, $306.7 million for
2.4 miles at grade, gives the low end per mile); running cost is taken as Ballard Link's $125 million a year, as no figure for
the corridor exists.

| Against base_split | Riders' net hours saved per weekday | New weekday transit trips | Weekday boardings on the new line | Benefit-cost ratio (7%, 30 years) |
| --- | --- | --- | --- | --- |
| Ballard Link (Sound Transit's plan) | 14,764 | 12,851 | 80,900 at its stations | 0.044 |
| At-grade light rail (Corridor C) | 1,961 | 2,462 | 25,600 | 0.060 (0.055 to 0.066) |
| Bus rapid transit (D Line) | 1,687 | 923 | 50,400 on the D Line | 0.38 |

- **At-grade light rail does little better than Ballard Link per dollar, and far worse than bus rapid transit.** It draws
  riders (25,600 boardings, many of them from the D Line, which falls from 28,000 to 16,800), but saves them little time over
  the bus it duplicates, and it does not reach South Lake Union, Seattle Center's east side or a transfer inside the Link
  tunnel. With every favourable setting it reaches 0.11; built in 5 years, 0.065.
- **Its running cost outweighs its capital** in present value ($0.56 billion against $0.50 billion), and that running cost
  is borrowed from Ballard Link. Halving it would raise the ratio to about 0.08.
- **Not counted:** the study rated Corridor C the most disruptive to other modes, removing travel and transit lanes and limiting
  freight access through Belltown and Uptown, which this model does not slow; bridge openings off-peak; and the trains.

### A 100-year life and car savings (2026-12-22)

Two benefits the main setting leaves out, tested in [roi_2046.py](roi_2046.py) with car miles and cars from
[car_savings_2046.py](car_savings_2046.py) ([car_savings_2046_lu46_vs_base_split.csv](car_savings_2046_lu46_vs_base_split.csv)).

**A longer life.** Tunnels and stations last far longer than 30 years. USDOT's current guidance (2026 update) still recommends
no more than 30 years of operation, at 7%, and counts longer-lived assets through a "residual value": the capital cost
depreciated in a straight line over the asset's life, added to benefits at the end of year 30. We test both that and simply
running the appraisal for 100 years.

**Car savings.** In the model, the preferred line takes 22,500 car trips a weekday off the road (trips moved to transit, and
trips no longer made by households that give up a car), about 107,000 vehicle-miles, and leaves households with about 4,000
fewer cars (1,560 more households without one). At USDOT's $0.56 a mile (fuel, maintenance, tires and mileage depreciation)
the miles are worth $15.0 million a year; at AAA's 2024 insurance and finance costs ($3,047 a car a year) the cars are worth
$12.1 million a year. License, registration and taxes ($815 a car) are payments to government and are left out.

| Preferred line, against base_split | PV of benefits ($ billion) | NPV ($ billion) | Benefit-cost ratio |
| --- | --- | --- | --- |
| Main (30 years, 7%) | 0.47 | -10.23 | 0.044 |
| 100 years of operation | 0.54 | -10.24 | 0.050 |
| Residual value, 60-year life (USDOT method) | 0.92 | -9.78 | 0.086 |
| Residual value, 100-year life (USDOT method) | 1.10 | -9.60 | 0.103 |
| Car operating savings | 0.54 | -10.16 | 0.051 |
| Car operating and ownership savings | 0.60 | -10.11 | 0.056 |
| 100 years and car savings | 0.68 | -10.10 | 0.063 |
| Every favourable setting, 100 years and car savings | 3.83 | -13.35 | 0.223 |
| DT-4 with capital 30% lower, open 2039, zoning, 100 years and car savings | 0.81 | -7.15 | 0.102 |

**Reading it.**
- **Years after 30 add little at 7%.** A dollar of benefit in 2072 is worth 4.5 cents today, so 70 more years raise the
  benefits by 15%, and the running costs rise with them. At 3.1% they matter more, which is part of why the favourable
  setting reaches 0.22.
- **USDOT's residual value doubles the ratio, but flatters a project like this.** It values the line's remaining life at what
  the line cost, less wear. That is reasonable when benefits roughly match costs. Here the 100-year appraisal measures what
  the remaining life actually delivers, about $0.07 billion in present value, against $0.63 billion for the residual value.
  We treat the 100-year result as the better measure and the residual value as an upper bound.
- **Car savings add about a quarter to the benefits**, and are generous. The mode-choice model already weighs whatever
  drivers notice about the cost of driving when they choose transit, so part of these savings is already inside the
  time benefit. The extra benefit is the part drivers don't notice, such as wear and depreciation, which is somewhere
  between nothing and the full amount. Households giving up a car probably give up older cars than AAA's new-car figures.
  The trip lengths are also uncertain: they come from the change in transit riders between each pair of tracts, which
  varies between cases (6.4 miles for the preferred line, 3.2 for the 9-minute version).
- **Together they raise the preferred line from 4.4 to 6.3 cents per dollar.** With every favourable setting, 22 cents.

### Comparison with other studies (2026-12-20)

Economists who have valued urban transit put US rail well short of its cost, though usually not as far short as our 4 to 5
cents a dollar. Most of the difference is how costs and time are counted, not the model.

| Study | What it measured | Finding |
| --- | --- | --- |
| Severen (2023), *Review of Economics and Statistics* | Los Angeles Metro Rail, with a model of where people live and work | Commuting benefit of $94 million a year by 2000, 12% to 25% of annualised cost (95% range 2% to 64%); congestion, slow adoption and air pollution add at most about $300 million more |
| Winston and Maheshri (2007), *Journal of Urban Economics* | Each US rail system in 2000: riders' benefit and congestion relief against the agency's deficit | Every system except BART reduces welfare |
| Tsivanidis (2026), *American Economic Review* | Bogotá's TransMilenio bus rapid transit, whole-city model | Value-of-time calculations capture only 52% (54% in the 2023 draft) of the welfare gain; the system gained more than it cost |
| Anderson (2014), *American Economic Review* | Los Angeles's 2003 transit strike | Highway delay rose 47% when transit stopped; transit's net benefits are larger than believed |
| Flyvbjerg, Holm and Buhl (2005), *Journal of the American Planning Association* | Demand forecasts for 210 transport projects | Rail ridership forecasts too high for nine in ten projects, by 106% on average |

**Accounting.** roi.py discounts everything to today at 7%, with construction from 2032 and benefits only from 2042. Severen
compares one year's benefit with a yearly cost: capital as a 30-year loan at 6% or as 2.5% for ever, plus the operating subsidy.
In his accounting Ballard Link, on the 2046 network with 2046 homes and jobs and against the base with trains split by demand,
returns 6.6% (6% over 30 years) to 16.7% (2.5% for ever), against Los Angeles's 12% to 25%
([compare_studies.py](compare_studies.py), [comparison_with_studies.csv](comparison_with_studies.csv)). The stub returns 4.0% to
10.0%. The rest of the gap is plausible: Los Angeles's lines were its first rail ($8.7 billion for the system), while Ballard Link
is one extension, at about $20 billion, where Link and frequent buses already run.

**What each counts as a benefit:**

| | This analysis | Severen | Tsivanidis | Winston and Maheshri |
| --- | --- | --- | --- | --- |
| Riders' time and convenience | Yes, every trip purpose, all day | Commutes | Yes | From each system's demand curve |
| People moving home or job because of the line | No: homes and jobs are fixed (PSRC's forecast does not respond to the line) | Yes | Yes | No |
| Housing and labour markets responding | No | Yes | Yes | No |
| Productivity from density | No | Tested, small | Yes, a large share of what time savings miss | No |
| Road congestion relief | Yes, at each part of the day's average delay per car (2.5 minutes per new peak transit trip) | Upper bound | Tested, little change | Yes |
| Car ownership responding | Yes | No | No | No |
| Air pollution | No | Rough estimate | No | No |
| Cost of raising the subsidy through taxes | No | No | No | Yes (+10.2%) |

**Where this analysis is likely low:**
- **Relocation and density.** If Tsivanidis's share held here, the full benefit would be about twice the travel-time benefit:
  about 9% in roi.py's accounting, or about a third in Severen's low-cost one. Ballard Link is a much smaller change than
  TransMilenio was for Bogotá, so the share missed is likely smaller here.
- **Road relief.** Anderson's point is that transit riders tend to travel the most congested corridors, so taking one off the
  road saves more than the average delay this analysis uses. Five times our figure (447 drivers' hours a weekday) would add about 12% to the benefits.
- **Zoning.** Severen estimates that 10% more housing density near Los Angeles's stations would have doubled its benefits, and
  Tsivanidis that a well-targeted sale of building rights near stations would have raised the gains by 44% and repaid 6% to
  23% of construction. That last range is close to the land value estimate for Ballard Link in the
  [station land value analysis](../link-station-home-prices/README.md). This analysis takes homes and jobs as given, so it
  cannot value "Ballard Link plus rezoning".

**Where it is generous:** it adds no cost of raising taxes. Fares are left out on both sides (the running cost is gross of
fares, and riders' benefits are not net of them), where Severen nets fares out of the operating cost. Winston and Maheshri also leave out construction already paid for, which favours rail, and still find
losses.

### Metro appraisals in other countries (2026-12-22)

How do appraisals of metro lines elsewhere come out, and what do they do differently? Official business cases often come out
slightly positive. They don't measure travel time differently from us; they have cheaper construction, more riders, value
for crowding relief and gentler accounting. Studies made after opening find benefits lower than forecast.

| Project | Before or after building | Benefit-cost ratio | Discount rate, years | Riders | Cost |
| --- | --- | --- | --- | --- | --- |
| Ontario Line, Toronto (2019 business case) | Before | 0.76 to 0.88; 0.90 to 0.96 with private delivery | 3.5%, 60 | 389,000 boardings a day | C$9.5 to 11.4 billion, 15.5 km, 15 stations |
| Surrey Langley SkyTrain, Vancouver (2020 business case) | Before | 1.24 (Canada Line 1.25, Evergreen 1.27) | Not stated in the summary; 30 years | 62,000 weekday boardings | C$3.1 billion |
| Elizabeth line, London (sponsors' March 2020 estimate) | Before | 1.37 for transport; 1.88 with wider economic benefits | Not checked | Not checked | £18.8 billion funding package |
| Stockholm Metro, built in the 1950s (Börjesson, Jonsson and Lundberg 2014) | After | 6.5, against keeping trams | 4%, 50 | Not checked | About €0.1 billion per km (2009 prices) |
| Amsterdam North-South line (Brands, Dixit and van Oort 2020) | After | No ratio; about €22 million a year of travel benefits | None | 4% more transit riders network-wide | Not given in the paper |
| **Ballard Link, preferred line (this analysis)** | Before | **0.044** | 7%, 30 | 80,900 boardings at its stations | $19.0 to 21.5 billion, 9 new stations |

**How common is a positive result?** A review citing Chapman (2024) reports that 63% of 40 Swedish rail projects had a
positive net present value at completion or five years after opening, against 86% of road projects (we have read the review,
not Chapman's paper). Across 2,062 public projects, rail among them, Flyvbjerg and Bester (2021) find that appraisals
overstate benefit-cost ratios by 50 to 200%.

**What they do differently, roughly in order of how much it matters:**
1. **Cost.** The Ontario Line costs about C$0.6 to 0.8 billion a station; Ballard Link about $2.1 to 2.4 billion. Stockholm
   built for about €0.1 billion a km.
2. **Riders.** The Ontario Line forecasts nearly five times Ballard Link's boardings for about half its cost.
3. **Crowding and capacity.** Stockholm puts 80% of its benefits on capacity: the metro carried people the trams could not.
   The Ontario Line counts C$2.25 billion of crowding relief, 30% of its benefits. This analysis does not value crowding. For
   Ballard Link the gap is smaller than it might be, because splitting today's tunnel's trains by demand handles the 2046
   riders about as well as the second tunnel (see "Does the second tunnel add train capacity?"), but it is a real gap.
4. **Accounting.** At the Ontario Line's 3.5% over 60 years, Ballard Link's ratio is 0.098 instead of 0.044
   ([roi_2046_lu46_vs_base_split.csv](roi_2046_lu46_vs_base_split.csv)). Like us, the Ontario Line keeps the value of time
   flat and counts no value after its 60 years.
5. **Wider economic benefits.** They raise the Elizabeth line from 1.37 to 1.88 and Stockholm's traveller benefits by 48%.
   This analysis counts none (see "What each counts as a benefit" above).
6. **The comparison.** Stockholm was a city's first rapid transit, against trams. Ballard Link is measured against a 2046
   network where Link and frequent buses already run.

**The closest method to ours is Amsterdam's**, which measured the North-South line's direct travel benefits after it opened:
about 6,000 hours saved on a working day from 7am to 7pm, the same order as Ballard Link's 14,764 a weekday. Valued at Dutch
guidance's €7.62 an hour (against our $27.68), that is about €22 million a year. A new metro line in a city already well
served by transit yields modest travel-time benefits; our result is not an outlier in that respect.

**Not checked:** Infrastructure Australia's evaluation of Melbourne's Metro Tunnel refused our reader, and Sydney Metro's
business case summary was not opened. Search summaries give Melbourne 1.1 at 7% before wider economic benefits and 1.5 with
them, and Sydney 1.53. The UK appraisal rules behind the Elizabeth line figures were not read.

## Local fit

- **Station pattern matches Sound Transit's** ([stations_vs_sound_transit.csv](stations_vs_sound_transit.csv)). Morning commuters on and off at the nine new stations, preferred alternative, against Sound Transit's 2046 daily boardings (Appendix N.1, Tables 3-12 to 3-15):
  - rank correlation 0.95
  - ours is about 15% of theirs at most stations: Midtown 0.15, Westlake 0.17, South Lake Union 0.16, Seattle Center 0.16, Ballard 0.14
  - Denny is higher (0.30) and the Chinatown-ID station lower (0.06)
- **Differences between alternatives, segment by segment** ([segments_vs_sound_transit.csv](segments_vs_sound_transit.csv)):
  - Both models agree that CID-3 draws the fewest, that deep stations draw fewer than their shallow twins, and that the South Interbay and Interbay/Ballard alternatives differ little.
  - They disagree on the downtown routes: Sound Transit ranks DT-3a first and we rank it last, for the reason in note [a]. They also disagree on 14th against 15th Avenue.
- **The model** is the commute mode-choice model as adopted on 2026-12-17 (time in logs, fitted to CTPP tract-to-tract commuting and ACS tract shares; [review](../puget-sound-commute-mode-choice/MODEL_REVIEW.md)). Its weights on waiting against riding and on transfers fall within the range found in the Jakarta bus rapid transit expansion (review, section 13), the closest natural-experiment evidence to these choices about transfers and station depth.
- **The network without the line** reproduces the model's own base trips exactly: every one of 506,232 tract pairs has the same time.

## Where this stands (2026-12-18)

**Status:** every Draft EIS combination has been run through the morning commute model and the full-day model (rerun on 2026-12-18 with the full-day model's jurisdiction terms). The social return is computed, and the downtown-tunnel capacity question is set out. Not reviewed by a member. The EIS comment deadline is 9 February 2027.

**Run order** (from the repository folder):
1. `build_lines.py`: each case's stations and running times (`lines/`). Seconds.
2. `run_cases.py --workers=3`: the morning networks with each line (`transit_assign.py --new-line --skims`) and the commute model's scenario. About 15 minutes.
3. `compare.py`: the morning comparison tables. Seconds.
4. `fullday_cases.py --workers=4`: each case's other five part-of-day networks, the full-day model at three car-ownership settings, and routing of the main setting. About 10 minutes a case, so about 30 minutes for seven.
5. `fullday_compare.py`, then `fullday_benefits.py`, then `roi.py`. Seconds each; `roi.py` needs the full-day model's `induced.py` outputs.

**Inputs:**
- The EIS tables are committed in the Ballard Link Draft EIS dataset. Its PDFs (about 130 MB) are re-downloaded by `check.py --download`.
- Everything else comes from the full-day model and the transit map. See "Where this stands" in the full-day model's README for the raw inputs and how to rebuild them.

**Choices:**
- **The line:** a branch of the 1 Line at SODO. Trains from the south run onto it; the rest of the 1 Line keeps today's frequency north of SODO.
- **Running times:** a + d × 0.96 min/km, set so the preferred line takes 14 minutes from Westlake to Ballard.
- **Station extras:** 1.5 extra minutes at the deep Chinatown-ID stations, and 0.75 at the DT-3a and DT-4 Westlake transfer.
- **Social return:**
  - discounting: 7% (from secondary sources, TODO confirm in USDOT's guidance) and 3.1%
  - years: 30 and 60 of operation
  - value of time: $27.68 an hour
  - year: 250 weekdays
  - capital: spread evenly over 2032 to 2041
  - operating cost: $125 million a year

**Known weaknesses:**
- **Station placement at tract level is unreliable:** Midtown, 14th against 15th Avenue, and Smith Cove.
- **Today's homes and jobs only,** with no 2042 network: no West Seattle, Everett or Tacoma extensions, and no bus restructure.
- **The model undercounts walk-up Link riders,** so benefits may be up to about twice what is shown.
- **The social return counts only travel time.**

**Open TODOs:**
- A Ballard stub run (`--add-lines` can now build a standalone line).
- The 2046 network: the preferred alternative, Seattle Center only and a stub are run on it, with train capacity, on today's and on 2046 homes and jobs (PSRC LUV-it), against both an even and a split-by-demand base. Next: a base with trains split by demand (the 1 Line every 6, the 2 and 3 Lines every 12), the other alternatives on it, and a cost for Seattle Center only.
- A primary source for the tunnel and Rainier Valley headways (the tunnel's is now in the second-tunnel dataset).
- Growth paths in `roi.py`, and a housing and land-use benefit.
- Confirming USDOT's discount rate.

## Limitations

- **Tract geography.** Every home and job is placed at its tract's activity point, and walking is a straight line from it, 1.25 times longer, at 3.6 km/h. A station moving one to three blocks (Midtown, Ballard on 14th or 15th Avenue, Smith Cove on Galer or Prospect Street) can move a whole tract in or out of easy reach. This is the main reason our answers on station placement differ from Sound Transit's.
- **Morning commutes between tracts only,** with 2024 homes and jobs (LODES), 2020-2024 commuting shares (ACS) and January 2027 timetables. No trips to events, school or shopping; no 2042 growth or rezoning; no bus restructure around the new stations; no West Seattle, Everett or Tacoma Dome extensions. Absolute numbers are therefore far below Sound Transit's; the comparison between cases is the point.
- **Running times are estimated.** The EIS gives one figure for all alternatives (Westlake to Ballard, 14 minutes, Table 3-11). We fitted the 1 Line's speed between stops and set the time per stop so the preferred line matches that figure; alternatives then differ only by where their stations are and how many there are. A longer route between the same stations is not counted.
- **Station access and transfers.** Only what the EIS quantifies is modelled: 1 to 2 minutes extra at the deep Chinatown-ID stations (we use 1.5) and 0.5 to 1 minute longer Westlake transfers with DT-3a (we use 0.75). Otherwise a transfer is a walk between stations no more than 300 m apart, with no time for going up and down. The EIS says the 4th Avenue stations connect underground to today's southbound platform only, and the 5th Avenue stations to the northbound only; we do not separate directions.
- **Line structure is simplified.** The new line keeps today's 1 Line frequency, and the old tunnel keeps today's service. In 2042 Sound Transit plans a 3 Line from West Seattle and more frequent trains; shorter waits would shrink the time lost by riders who must change trains, in every alternative.
- **Costs.** Capital only, as ranges summed across segments. The cost of operating (EIS: $120 to 130 million a year, more with deep stations) and of extra vehicles is not included. Partner funding (the 4th Avenue Viaduct rebuild) is in the EIS figures.
- **Losses are counted.** The model's scenario script drops pairs that lose time, which suits small changes where losses are noise. Here the losses are real (riders from the south now change trains), so the net figure adds them back.

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Ontario Line: 15.5 km, 15 stations, 389,000 daily boardings; benefit-cost ratio 0.76 to 0.88 (0.90 to 0.96 with P3 delivery); 3.5% discount rate, 60 years, value of time $18.06 (2017) with no growth, no terminal value; crowding benefits $2,253.0 million of $7.4 billion; capital $9.5 to 11.4 billion | Metrolinx, Ontario Line Initial Business Case (July 2019), https://assets.metrolinx.com/image/upload/v1661253822/Documents/Metrolinx/click-here-to-view-the-ontario-line-initial-business-case.pdf | Summary table; Tables 21, 23 and 25 | 2026-12-22 | TODO |
| Surrey Langley SkyTrain: benefit-cost ratio 1.24 over 30 years (Canada Line 1.25, Evergreen 1.27); $3.1 billion; 62,000 average weekday boardings | TransLink, Surrey Langley SkyTrain Business Case Summary (January 2020), https://surreylangleyskytrain.gov.bc.ca/app/uploads/sites/938/2023/11/2020-01-surrey-langley-skytrain-business-case-summary.pdf | Benefit-Cost Analysis, p. 13; project description (62,000 boardings) | 2026-12-22 | TODO |
| Elizabeth line: transport benefit-cost ratio 1.37 (March 2020), 1.88 with wider economic benefits; £18.8 billion funding package | UK National Audit Office, Crossrail: a progress update, Summary (July 2021), https://www.nao.org.uk/wp-content/uploads/2021/07/Crossrail-a-progress-update-Summary.pdf | Key facts | 2026-12-22 | TODO |
| Stockholm Metro, ex-post: benefit-cost ratio 6.5 against a tram alternative; 80% of consumer surplus from capacity; 4%, 50 years; wider economic impacts add 48% to consumer surplus; cost 11 billion (2009) as an expert estimate, 0.1 billion a km | Börjesson, Jonsson and Lundberg, An ex-post CBA for the Stockholm Metro, CTS Working Paper 2013:34 (published in Transportation Research Part A 70, 2014), https://www.transportportal.se/swopec/CTS2013-34.pdf | Abstract; Section 3.2; Section 5.2, Table 3 | 2026-12-22 | TODO |
| Amsterdam North-South line, ex-post: 6,045 hours saved on a working day 7am to 7pm, at 7.62 an hour; 54,200 a day; about 22 million a year; 4% more ridership | Brands, Dixit and van Oort (2020), EJTIR 20(4), 335-353, https://journals.open.tudelft.nl/ejtir/article/view/4084 | Section 4.5, Table 1; Section 5 | 2026-12-22 | TODO |
| 63% of 40 Swedish rail projects and 86% of 98 road projects with positive NPV after opening (Chapman 2024b) | Review of project-level and aggregate evidence on transport infrastructure (2025), https://www.sciencedirect.com/org/science/article/pii/S014416472500008X | Search summary only; Chapman's paper not read | 2026-12-22 | TODO |
| Benefit-cost ratios overestimated by 50 to 200% across 2,062 projects | Flyvbjerg and Bester (2021), The Cost-Benefit Fallacy, Journal of Benefit-Cost Analysis, https://cambridge.org/core/journals/journal-of-benefit-cost-analysis/article/costbenefit-fallacy-why-costbenefit-analysis-is-broken-and-how-to-fix-it/608C8A0D37D38653846B9CF9DBC1DB49 | Abstract (search summary) | 2026-12-22 | TODO |
| USDOT benefit-cost guidance (2026 update): real discount rate 7% (Section 4.3); no more than 30 years of full operations (4.4); residual value as straight-line depreciation over useful life, added to benefits (6.3); occupancy 1.34 weekday peak, 1.41 off-peak (Table A-3); light-duty vehicle operating cost $0.56 a mile, 2024 dollars, excluding insurance, license, registration, taxes and finance (Table A-4). The 2025 update (November 2024) used 3.1% (Section 4.3) | USDOT, Benefit-Cost Analysis Guidance for Discretionary Grant Programs, 2026 Update (December 2025), https://www.transportation.gov/sites/dot.gov/files/2025-12/Benefit%20Cost%20Analysis%20Guidance%202026%20Update%20(Final).pdf; 2025 Update, https://www.transportation.gov/sites/dot.gov/files/2024-11/Benefit%20Cost%20Analysis%20Guidance%202025%20Update%20%28Final%29.pdf | Sections 4.3, 4.4, 6.3; Tables A-3, A-4 (read in the browser; the server refuses automated downloads) | 2026-12-22 | TODO |
| New-car ownership costs, 2024: insurance $1,715 a year, finance $1,332, license, registration and taxes $815, depreciation $4,680; fuel 14.90 cents a mile, maintenance, repair and tires 10.13 cents; five years and 75,000 miles | AAA, Your Driving Costs 2024 fact sheet, https://newsroom.aaa.com/wp-content/uploads/2024/09/YDC_Fact-Sheet-FINAL-9.2024.pdf | Category costs, page 1 | 2026-12-22 | TODO |
| Ballard Link: $3 billion of cost savings identified; Seattle Center segment funded, opening 2042 (from 2039); Market Street by 2042 if about $1 billion of savings or capacity by 2030 and funding by 2033, otherwise around 2060; permitting reform and longer bond terms among the tools | Sound Transit, "Next steps on the Ballard Link Extension" (31 July 2026), https://www.soundtransit.org/blog/platform/next-steps-ballard-link-extension | Whole post | 2026-12-21 | TODO |
| Proposed Board direction: a CEO report on delivery models, permitting reform, right-of-way, financing (including value capture) and technology such as automation; a plan with confirmed cost savings by 1 June 2027; a request for information on cost-saving or faster-delivery ideas before December 2026. These are proposed amendments; which were adopted is not checked | Sound Transit, Proposed Board member Amendments to Resolution No. R2026-11 (May 28, 2026 Board meeting), https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/ActiveDocuments/Proposed%20Board%20member%20Amendments%20to%20Resolution%20No.%20R2026-11.pdf | Amendment 2 (Section 8); Amendment 9; Attachment C, Sections 1 and 2 | 2026-12-21 | TODO |
| Station design recommendations: simple station boxes, stations as shallow as possible, cut-and-cover stations, standard designs, in-house staff; "expensive projects' costs are largely tied up in stations"; tolerating more surface disruption to build faster | Transit Costs Project, Transit Costs Project Final Report (NYU Marron Institute, updated 11 February 2023), https://transitcosts.com/Final-Report/ | Sections 2.3, 2.7 and 2.8 (HTML version) | 2026-12-21 | TODO |
| Corridor C: at-grade light rail on 1st Ave, Elliott Ave W and 15th Ave, 6.3 miles, nine station locations, 15 to 19 minutes Market St to downtown (+4 to 5 to NW 85th), $800 million to $1,200 million, 14,000 to 18,000 daily riders (2035), most disruptive to other modes | Sound Transit and City of Seattle, Ballard to Downtown Seattle Transit Expansion Study, Final Report (May 2014), https://www.seattle.gov/Documents/Departments/SDOT/About/DocumentLibrary/Reports/B2D_FinalReport%2005-16-14.pdf | Table 8-1; Level 2 evaluation results, pp. 61 to 62 | 2026-12-21 | TODO |
| Hilltop Tacoma Link extension: 2.4 miles, $306.7 million authorized | Sound Transit, Resolution R2026-17, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2026/Resolution%20R2026-17.pdf; opening (16 September 2023), https://www.soundtransit.org/get-to-know-us/news-events/news-releases/hilltop-tacoma-link-extension-service-to-begin-sept-16 | Resolution text; release | 2026-12-21 | TODO |
| RapidRide G Line: 2.3 miles, total project cost $133.4 million | Federal Transit Administration, "U.S. Department of Transportation Announces $59.9 Million Grant Award for Madison Street Bus Rapid Transit Project in Seattle, Washington" (9 August 2021), https://www.transit.dot.gov/about/news/us-department-transportation-announces-599-million-grant-award-madison-street-bus-rapid | page text | 2026-12-21 | TODO |
| D Line run times by time of day; trips per hour | King County Metro timetable feed (GTFS), via the [tract travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md) | stop_times.txt, route "D Line", Wednesday 13 January 2027 | 2026-12-08 | TODO |
| D Line travel time up to 5 minutes longer at the peak hour than at midday | Sound Transit and City of Seattle, Ballard to Downtown Seattle Transit Expansion Study, Final Report (May 2014), https://www.seattle.gov/Documents/Departments/SDOT/About/DocumentLibrary/Reports/B2D_FinalReport%2005-16-14.pdf | Section 3.6 | 2026-12-21 | TODO |
| King County Metro cost per bus hour | [NTD cost-per-hour dataset](../../datasets/ntd-king-county-metro-cost-per-hour/README.md) | cost_per_hour.csv, MB DO, 2025 | 2026-12-11 | TODO |
| No station area planning for Ballard Link until station locations are final | City of Seattle, Office of Planning and Community Development, Station Area Planning, https://www.seattle.gov/opcd/station-area-planning | "Ballard Link Extension Station Areas" | 2026-12-21 | TODO |
| Industry and Innovation zoning kept near the Smith Cove and Ballard stations; no housing in the II zone; Dravus uses; Armory industrial redevelopment; boundary changes with no net loss | City of Seattle, Ballard Interbay Northend Manufacturing and Industrial Center Subarea Plan (draft, June 2026), https://www.seattle.gov/documents/Departments/OPCD/OngoingInitiatives/IndustrialMaritimeStrategy/OPCDIndustrialMaritimeBallardInterbayNorthendMICSubareaPlan.pdf | Policies BLU 3.1 to 3.5 and their introduction; "Interbay Armory" | 2026-12-21 | TODO |
| Ballard reclassified as a Regional Center; Uptown Regional Center expanded to half a mile of the planned station | City of Seattle, One Seattle Plan Growth Strategy Summary (2024), https://www.seattle.gov/documents/Departments/OPCD/SeattlePlan/OneSeattlePlanGrowthStrategySummary2024.pdf | Pages 2 and 5 | 2026-12-21 | TODO |
| Ballard Regional Center plan in 2028; Uptown and South Lake Union in 2027; OPCD on the "tenuous timeline" of Ballard Link | Seattle Planning Commission, approved minutes of 10 September 2026, https://www.seattle.gov/documents/Departments/SeattlePlanningCommission/MinutesAndAgendas/2026-Minutes-and-Agendas/ApprovedSep10MeetingMinutes.pdf | Pages 4, 5 and 7 to 8 | 2026-12-21 | TODO |
| 3.5 FAR average within half a mile of light rail stations; compliance after a station is funded or completed; industrial lots may be excluded | Washington State Legislature, Final Bill Report, 3SHB 1491 (Chapter 267, Laws of 2025), https://lawfilesext.leg.wa.gov/biennium/2025-26/Pdf/Bill%20Reports/House/1491-S3%20HBR%20FBR%2025.pdf | "Station Area Designation", "Density Requirements", "Compliance" | 2026-12-21 | TODO |
| Los Angeles Metro Rail: $94 million a year in commuting benefits by 2000, 12% to 25% of annualised cost; capital $8.7 billion, annualised at 6% over 30 years or 2.5% for ever, plus a $162 million operating subsidy | Severen, C. (2023), "Commuting, Labor, and Housing Market Effects of Mass Transportation: Welfare and Identification", Review of Economics and Statistics 105(5), 1073-1091, https://econpapers.repec.org/RePEc:tpr:restat:v:105:y:2023:i:5:p:1073-1091; working paper, Federal Reserve Bank of Philadelphia WP 18-14 (revised September 2021), https://www.philadelphiafed.org/-/media/frbp/assets/working-papers/2018/wp18-14r.pdf | Abstract; working paper sections 1 and 7, pp. 2, 21 | 2026-12-20 | TODO |
| Every US rail system except BART reduces welfare; method (consumer surplus, agency deficit with depreciation, congestion savings, 10.2 cents per dollar cost of public funds) | Winston, C. and Maheshri, V. (2007), "On the social desirability of urban rail transit systems", Journal of Urban Economics 62(2), 362-382; Brookings copy, https://www.brookings.edu/wp-content/uploads/2016/06/08_rail_systems_winston.pdf | Abstract; section 4 and "Externalities" | 2026-12-20 | TODO |
| Value-of-time calculations capture 52% of TransMilenio's welfare gains (54% in the 2023 draft); gains net of costs; land value capture counterfactual (+44% welfare, 6% to 23% of capital costs) | Tsivanidis, N. (2026), "Evaluating the Impact of Urban Transit Infrastructure: Evidence from Bogotá's TransMilenio", American Economic Review 116(2), 418-63, https://www.aeaweb.org/doi/10.1257/aer.20190874; August 2023 draft | Abstract; draft section 1 | 2026-12-20 | TODO |
| Highway delay rose 47% when Los Angeles transit stopped; net benefits larger than believed | Anderson, M. L. (2014), "Subways, Strikes, and Slowdowns: The Impacts of Public Transit on Traffic Congestion", American Economic Review 104(9), https://escholarship.org/uc/item/3331j9pr | Abstract | 2026-12-20 | TODO |
| Rail passenger forecasts overestimated in nine of ten projects, by 106% on average | Flyvbjerg, B., Holm, M. S. and Buhl, S. L. (2005), "How (In)accurate Are Demand Forecasts in Public Works Projects? The Case of Transportation", Journal of the American Planning Association 71(2), 131-146, https://arxiv.org/abs/1303.6654 | Abstract | 2026-12-20 | TODO |
| Alternatives, stations, connections, capital costs, Sound Transit's 2046 boardings, Westlake to Ballard 14 minutes, deep-station and Westlake transfer times, 137,000 project riders and 15,000 more system trips, comment deadline | [Ballard Link Extension Draft EIS dataset](../../datasets/sound-transit-ballard-link-draft-eis/README.md) | alternatives.csv; stations.csv; st_station_boardings_2046.csv; the dataset's source rows | 2026-12-17 | TODO |
| Station locations | Draft EIS station descriptions placed on OpenStreetMap (dataset's locate_stations.py) | stations_located.csv | 2026-12-17 | TODO |
| Mode choice and commuter benefit | This repository: [commute mode-choice model](../puget-sound-commute-mode-choice/README.md), scenario_log.py | log_model_parameters.csv | 2026-12-17 | TODO |
| Network with the new line | This repository: [transit map](../../maps/puget-sound-commute-transit-routes/README.md), transit_assign.py --new-line | raw/transit_skims_ble_*.csv | 2026-12-17 | TODO |
| 1 Line scheduled times between stations | Sound Transit GTFS ([tract travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md)) | gtfs_sound_transit.zip, route 100479, stop_times.txt | 2026-12-08 | TODO |
| Jobs at downtown tract points | [LODES 2024 tracts](../../datasets/puget-sound-commute-flows-lodes/README.md) | tracts.csv: jobs_held_by_region_residents, lat, lon | 2026-12-09 | TODO |
| USDOT's current benefit-cost guidance uses a 7% real discount rate (OMB Circular A-94, reinstated in the 2025 update); 30-year analysis period in an application | Secondary sources only, seen in a search summary: USDOT, "BUILD Grants: Preparing a Benefit-Cost Analysis" (2 February 2026), https://www.transportation.gov/sites/dot.gov/files/2026-02/BUILD%20Grants%20Preparing%20a%20Benefit-Cost%20Analysis%202-2-26.pdf; Caltrans, Cal-B/C federal comparison of values (2026); Maine DOT BCA technical memorandum. USDOT's site refused our reader | TODO: open the USDOT guidance and confirm | 2026-12-18 | TODO |
| 3.1% real discount rate (sensitivity) | Minnesota DOT benefit-cost tables, Table A.1 (16 September 2024), https://dot.state.mn.us/planning/program/pdf/Table%20A.1%20SV%20L-ML-H%2016-Sep-2024.pdf (seen in a search summary only) | TODO | 2026-12-18 | TODO |
| ST3 line plan through the two tunnels; the existing tunnel would not reliably serve downtown with every extension built (studied 2013-14 and 2025); 5-minute peak trains; trains of up to four cars | [Ballard Link Draft EIS dataset](../../datasets/sound-transit-ballard-link-draft-eis/README.md) | Main body section 1.2.2.2, p. 1-7; Table 2-2, p. 2-46; p. 2-45; Appendix M, p. M2-3 | 2026-12-18 | TODO |
| The existing tunnel takes a train every 2 minutes; each line's street-level sections limit it to 10 trains an hour | A member's argument; no source yet | TODO | 2026-12-18 | TODO |
| After the 1 Line is split, all three lines planned to run every 6 minutes at peak and 10 off-peak; the 2 Line and 3 Line combined every 3 minutes between Mariner and Chinatown-ID | Sound Transit, "System Performance and ST3 Policies Review", board presentation, 7 August 2025, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2025/Presentation%20-%20System%20Performance%20and%20ST3%20Policies%20Review%20-%2008-07-25.pdf | Slide 12, "Link service design: Post-spine segmentation" | 2026-12-18 | TODO |
| SDOT has treated 6 minutes as the limit in Rainier Valley because of traffic signal cycles and pedestrian crossings; Link's signals allow trains about every 90 seconds | Secondary only, seen in a search summary: Seattle Transit Blog, "Automate Ballard Link", 25 February 2025, https://seattletransitblog.com/2025/02/25/automate-ballard-link/ | TODO: find a Sound Transit or SDOT document | 2026-12-18 | TODO |
| Construction from 2032, opening 2042; operating and maintenance $120 to 130 million a year | [Ballard Link Draft EIS dataset](../../datasets/sound-transit-ballard-link-draft-eis/README.md) | Fact sheet p. i; main body p. 2-53 | 2026-12-17 | TODO |
| King County Metro 2024 unlinked bus trips (motor bus directly operated and purchased, trolleybus) | [NTD King County Metro dataset](../../datasets/ntd-king-county-metro-cost-per-hour/README.md) | cost_per_hour.csv, unlinked_passenger_trips, 2024 | 2026-12-11 | TODO |
| Value of time $19.40 an hour for personal travel (2023 dollars), scaled to Seattle incomes as $27.68 | [USDOT value of travel time dataset](../../datasets/usdot-value-of-travel-time/README.md); scaling as in the [transit service priorities analysis](../puget-sound-transit-service-priorities/README.md) | value_of_travel_time.csv | 2026-12-10 | TODO |
| No more trips where transit access is better; 3.82 weekday trips per resident; 66-minute average weekday transit trip (2023) | [Full-day model](../puget-sound-full-day-model/README.md), induced.py, from the PSRC survey | induced_trip_parameters.csv; induced_trip_inputs.csv | 2026-12-18 | TODO |
| Marginal external delay of a car trip by part of the day | [Non-commute model](../puget-sound-noncommute-mode-choice/README.md) | noncommute_externality.csv | 2026-12-13 | TODO |
| Log-sum change as logit user benefit | Small, K. A. and Rosen, H. S. (1981), "Applied welfare economics with discrete choice models", Econometrica 49(1), 105-130 | TODO page (not opened by our agent) | 2026-12-17 | TODO |
| Logit mode choice | Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis, MIT Press | TODO page (not opened by our agent) | 2026-12-17 | TODO |
| Sound Transit's 2046 forecast: Incremental Ridership Model (2019), 2019 calibration data, base case assumes pandemic recovery; low case 578,000 system trips and 90,000 project riders; events excluded; Chinatown-ID differences from transfer locations | [Ballard Link Draft EIS dataset](../../datasets/sound-transit-ballard-link-draft-eis/README.md) | Appendix N.1, pp. 3-1, 3-20, 3-21 | 2026-12-18 | TODO |
