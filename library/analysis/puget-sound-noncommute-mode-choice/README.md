---
title: Car or transit for trips other than commuting? A mode-choice model from the PSRC household travel survey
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
framework: Logit mode choice (random utility), car against transit for individual trips
framework_source: McFadden, D. (1974), "Conditional logit analysis of qualitative choice behavior", in P. Zarembka (ed.), Frontiers in Econometrics, Academic Press; Ben-Akiva, M. and Lerman, S. R. (1985), Discrete Choice Analysis: Theory and Application to Travel Demand, MIT Press
code: [build_trips.py]
---

## Bottom line

- **Question:** How do trips other than commuting (shopping, errands, meals, social trips, school and business trips; about three quarters of transit trips) choose between car and transit, and how does that depend on waiting and walking at the trip's time of day and on owning a car?
- **Answer so far:** **Not fitted yet.** The estimation file is built: 61,531 weekday car and transit trips from the PSRC household travel survey (5,033 on transit), each with the transit trip its two tracts have at the trip's time of day, drive time, destination and origin tract features, and household vehicles and income. Households with no vehicle make 71% of their trips (2,191 of 3,074) by transit, against 5% for households with a vehicle; the commute model has no variable for this.
- **How sure we are:** Not applicable until the model is fitted.
- **Still open:** The fit itself (pooled, with car availability, by purpose, and within tract pairs across times of day), its validation on held-out survey waves, and the use of it in the off-peak estimate.

## Finding

Work in progress. **Built so far** ([build_trips.py](build_trips.py); counts by step in [sample_summary.csv](sample_summary.csv)): the sample, from 229,253 survey trips: weekdays only (184,514), car or transit with ride hail left out (135,900), neither end the workplace (106,100), both ends in the model's tracts (94,556), different tracts (83,686), over 1.5 miles (65,254), not the 2021 wave (61,531 trips, 5,033 on transit; 2,495 of the trips, all in 2025, have no survey weight). Each trip's transit trip comes from a transit network built from the timetable trips of its own part of the day (`transit_assign.py --window`): early 5:00-6:44, peak 6:45-8:44, midday, PM 15:00-18:29, evening 18:30-21:59, night 22:00-4:59. The network finds a transit option for 4,814 of the 5,033 transit trips (96%) and for 48,861 of the 61,531 trips. Transit's share of trips is 11% early, 10% in the peak, 7% midday, 9% in the PM peak, 7% in the evening and 9% at night.

Decisions made at the start (to be revisited): restricting to trips over 1.5 miles stands in for leaving walk and bike out; the 2021 wave is dropped; ride hail is left out; car is not removed from households without a vehicle (they make 2,753 trips by car, as passengers or otherwise), vehicles enter as a variable.

## Local fit

TODO: held-out waves and surveyed shares by purpose and by period.

## Limitations

- Off-peak drive times are free flow; only the peak and PM periods carry the road model's 7-8 a.m. congestion delay.
- Transit times are tract to tract averages, so access to the trip's actual stops is approximate.
- A household sample: 68% of tract pairs with a transit trip have only one.
- Trips are the survey's records, not boardings.

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Survey trips, households, modes, purposes, tracts, vehicles | [psrc-household-travel-survey](../../datasets/psrc-household-travel-survey/README.md) (PSRC) | trips.csv, households.csv | 2026-12-13 | TODO |
| Transit trips by part of the day | [Transit map](../../maps/puget-sound-commute-transit-routes/README.md) | transit_assign.py --window --skims | 2026-12-13 | TODO |
| Drive times and congestion delay | [Travel times](../../datasets/puget-sound-tract-travel-times/README.md), [road map](../../maps/puget-sound-commute-road-volumes/README.md) | car_min; car_skims | 2026-12-13 | TODO |
