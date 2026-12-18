---
title: Did commuters respond to service changes? The same tract pairs in CTPP 2012-2016 and 2017-2021, against approximate old transit networks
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
kind: descriptive
code: [build_period_networks.py, panel_fit.py]
---

## Bottom line

- **Question:** When a pair of places gains or loses transit service, does it gain or lose transit commuters? The cross-section model cannot say, because downtown differs from the suburbs in many ways at once; comparing a pair with itself over time can.
- **Answer so far:** A little, and much less than the cross-section says. Across 4,882 pairs of tract groups that appear in both CTPP 2012-2016 and 2017-2021, with approximate old transit networks, off-peak waiting at the trip's weakest leg and walking have clear negative effects (-0.012 and -0.014 per minute, intervals excluding zero); morning waiting (-0.004, SE 0.007), riding time (-0.16 per log unit, SE 0.11) and boardings (-0.07, SE 0.05) are not distinguishable from zero. These are 8% to 32% of the cross-section values. Applied to today's commuters, doubling frequency all day would raise the transit share by about 14% (3.8% from morning waits, 9.4% from off-peak), against 57% from the cross-section weights and 15% from its within-destination version ([panel_responses.csv](panel_responses.csv)).
- **How sure we are:** Low to medium. The old networks are approximations built from Metro's route-level hours (not timetables), the pairs are a selected subset, and mismeasured service changes pull every estimate toward zero, so these are probably lower bounds on the true effects. The cross-section values are probably upper bounds. The truth for all-day frequency is likely between +14% and +57%, nearer the lower end; two methods that avoid the destination problem (within-destination and panel) agree on about +15%.
- **Still open:** Real timetables for 2016 and 2019 (Transitland's archive needs a plan upgrade), a CTPP release after 2017-2021, driving time (not identified here), and money (fares, parking).

## Finding

**Data.** CTPP workers by mode between tracts for 2012-2016 (2010 tracts) and 2017-2021 (2020 tracts), matched by label ([dataset](../../datasets/ctpp-tract-to-tract-commute-modes/README.md)) and placed on common geography by grouping tracts that share land ([crosswalk](../../datasets/puget-sound-tract-crosswalk-2010-2020/README.md)): 22,388 pairs of groups appear in both, and 4,882 have transit riders and a transit trip on foot in both periods (103,000 and 107,000 transit workers). Their transit share of car and transit workers went from 35.0% to 36.2%.

**Approximate old networks** ([build_period_networks.py](build_period_networks.py)). Today's timetable with each Metro route's trips scaled by its weekday platform hours in the period over its hours in fall 2024 ([route history](../../datasets/king-county-metro-route-ridership/README.md), from Metro's System Evaluations): fall 2015 and 2016 for 2012-2016, falls 2017 to 2020 for 2017-2021. Routes with no hours in a period are dropped (26 and 17 of 109); the median ratio of hours to fall 2024 is 0.83 and 0.97. Link: only Westlake to SeaTac/Airport in the earlier period, plus Capitol Hill, the University of Washington and Angle Lake in the later (the extensions of 2016); the 2 Line in neither. Other agencies keep today's service.

**Model** ([panel_fit.py](panel_fit.py)). A conditional logit with a baseline for each pair: the split of a pair's transit commuters between the two periods depends on the change in its transit trip (log riding minutes, morning waiting, off-peak waiting at the weakest leg, walking, boardings), a shift common to all pairs (the pandemic and everything else), and the change in the pair's car and transit workers. A second version lets the shift differ by destination, so a downtown tract is compared with itself. Standard errors resample origin groups (150 draws).

| Weight (per unit) | Cross-section model (job density only) | Panel, common shift | Panel, shift for each destination |
| --- | --- | --- | --- |
| ln(riding minutes) | -1.135 | -0.162 (SE 0.106) | -0.179 (SE 0.115) |
| Morning waiting (minute) | -0.0489 | -0.004 (SE 0.007) | -0.002 (SE 0.008) |
| Off-peak waiting, weakest leg (minute) | -0.0386 | **-0.0123 (SE 0.0037)** | **-0.0104 (SE 0.0039)** |
| Walking (minute) | -0.0482 | **-0.0138 (SE 0.0057)** | **-0.0127 (SE 0.0063)** |
| Boardings | -0.017 | -0.070 (SE 0.051) | -0.066 (SE 0.056) |

*Update, same day:* adding distance to downtown and jobs in the work tract to the cross-section model moved its weights toward the panel's (riding -0.80, morning waiting -0.038, walking -0.025, off-peak -0.005) and cut its all-day-frequency response from +57% to +25%; the panel's is +12% on the same base ([MODEL_REVIEW.md](../puget-sound-commute-mode-choice/MODEL_REVIEW.md)). The tables here compare with the model before that refit.

Change in the region's transit share (7.97%) from changing every trip ([panel_responses.csv](panel_responses.csv); the constant is moved to keep the base share):

| Change | Cross-section | Within-destination version | Panel weights |
| --- | --- | --- | --- |
| Riding 10% faster | +8.6% | +2.9% | +1.3% |
| Morning waits halved | +28% | +15% | +3.8% |
| Off-peak waits halved | +21% | -0.3% | +9.4% |
| Both halved (frequency doubled all day) | +57% | +15% | +13.6% |
| Walking halved | +30% | +6.4% | +10.7% |

**Reading.** The panel finds off-peak service and walking matter even within a pair over time, which the within-destination cross-section did not, while morning waiting and riding time barely move. That fits the idea that consistent all-day service, not peak frequency, is what keeps commuters riding; but the evidence is one comparison with approximate service changes. For all-day frequency the two methods that remove destination effects agree.

## Local fit

The analysis applies the cross-section model's own features to a within-pair comparison. The weights here are not comparable one to one with the cross-section's, which mixes between-pair and within-pair differences, but the response table translates both into the same units.

## Limitations

- **Approximate networks, not timetables.** Hours are not frequency (span and route length also move them); a route's path is today's, so a route that moved is mismeasured; routes that no longer exist cannot be added; Metro only. Mismeasured changes in service pull the weights toward zero.
- **Restructured routes** (for example the 48, cut in March 2016) are not removed or flagged here.
- **A selected sample.** Only pairs that appear in both releases, have transit riders in at least one period and a transit trip in both. Small flows are withheld in CTPP.
- **The pandemic is inside 2017-2021.** The common shift and the destination-specific shift absorb what moves all pairs or all pairs to a destination, not changes that differ by pair.
- **Driving time and money** do not change in this panel and have no weight.
- **No checks of the networks against real timetables** exist (the archives need a paid plan).

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Workers by means of transportation between tract pairs, 2012-2016 and 2017-2021 | [ctpp-tract-to-tract-commute-modes](../../datasets/ctpp-tract-to-tract-commute-modes/README.md) (Census CTPP) | A302103 (2012-2016), B302103 (2017-2021) | 2026-12-12 | TODO |
| Tracts of 2010 and 2020 that share land | [puget-sound-tract-crosswalk-2010-2020](../../datasets/puget-sound-tract-crosswalk-2010-2020/README.md) (Census relationship file) | tract_groups.csv | 2026-12-12 | TODO |
| Metro route-level weekday platform hours, fall 2015 to 2020, and fall 2024 | [king-county-metro-route-ridership](../../datasets/king-county-metro-route-ridership/README.md) (Metro System Evaluations 2016-2022, 2025) | metro_route_history.csv; metro_route_ridership.csv | 2026-12-12 | TODO |
| Today's timetables and the network built from them | [Transit map](../../maps/puget-sound-commute-transit-routes/README.md) | transit_assign.py --more-service, --keep-stops | 2026-12-12 | TODO |
| The cross-section model's features and weights | [Mode-choice model](../puget-sound-commute-mode-choice/MODEL_REVIEW.md) | log_model_parameters.csv | 2026-12-12 | TODO |
