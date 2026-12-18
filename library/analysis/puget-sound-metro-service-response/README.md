---
title: Does ridership respond to more bus service as the model says? King County Metro routes, fall 2023 to fall 2024, against the mode-choice model
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
# kind: applied (uses an established framework) | descriptive
kind: descriptive
code: [service_response.py]
---

## Bottom line

- **Question:** When Metro adds service to a route, do riders respond about as much as the mode-choice model says? This is a check on the model's weight on waiting, which the commute data could not pin down.
- **Answer so far:** Yes, within what this check can see. Across 109 to 118 Metro routes, a 1% change in platform hours from fall 2023 to fall 2024 went with a 0.6% to 1.2% change in weekday rides ([observed_elasticity.csv](observed_elasticity.csv)). For 20 routes, adding a quarter more trips raises the model's morning boardings on the route by a median of 0.9 (waiting weighs 0.9 minutes of riding), 1.0 (1.5) or 1.3 (2.6) percent per percent of trips added ([model_elasticity.csv](model_elasticity.csv)). All three sit in or near the observed range, so this check cannot tell the three apart.
- **How sure we are:** Low. Platform hours change for reasons other than frequency (longer hours, new coverage, restructured routes), the observed numbers include a recovery trend the regression only absorbs as a constant, and the model's route response is mostly riders switching from other routes. No person has checked it.
- **Still open:** A cleaner test needs frequency by route over time (past timetables), which we do not have; and a comparison with published service elasticities, which I have not opened.

## Finding

**Observed.** [observed_elasticity.csv](observed_elasticity.csv) regresses the log change in a route's average weekday rides on the log change in its platform hours, with a constant for growth common to all routes, using the 2025 System Evaluation's fall 2023 and fall 2024 figures ([dataset](../../datasets/king-county-metro-route-ridership/README.md)). 95% intervals resample routes.

| Routes | Number | Rides per percent of hours | 95% interval |
| --- | --- | --- | --- |
| All with both years | 118 | 1.02 | 0.58 to 1.45 |
| All, weighted by fall 2023 rides | 118 | 1.23 | 0.64 to 1.50 |
| Hours changed by under 50% | 109 | 0.62 | 0.33 to 0.95 |
| Same, weighted by fall 2023 rides | 109 | 0.71 | 0.44 to 0.99 |
| Same, fall 2023 rides over 1,000 | 57 | 0.88 | 0.51 to 1.28 |

Routes whose hours changed by half or more (for example routes 3 and 4, down 57% and up 87%) look like restructured routes, though I have not checked each one, and the estimate depends on keeping them or not.

**Model.** For 20 of the busiest Metro routes in the model, `service_response.py` adds a quarter more trips all day, reruns the mode-choice model, assigns the riders to the network and reads the route's morning boardings. The mode-choice model is the ACS-fitted one with the waiting weight set by hand to W minutes of riding and the constant moved to keep the base number of transit commuters fixed ([scenario.py](../puget-sound-commute-mode-choice/scenario.py) `--wait=W`). Elasticity is ln(boardings after / before) / ln(1.25).

| Waiting weight W | Median | Middle half of routes | Added boardings that are new transit commuters |
| --- | --- | --- | --- |
| 0.9 (the ACS fit) | 0.91 | 0.60 to 1.42 | 9% |
| 1.5 (CTPP, quickest paths) | 0.96 | 0.78 to 1.40 | 16% |
| 2.6 (CTPP, doubled path weights) | 1.28 | 0.91 to 1.58 | 26% |

Routes range from 0.4 to 2.8; routes 128 and 150 respond the most.

## Local fit

The observed 0.6 to 1.2 is for Metro routes in 2023 and 2024; the model numbers are for the same Metro routes with the 2027 timetable the network is built on. Both are weekday figures, but the model's are for the 6:45 to 8:45 a.m. commute and the observed are all-day rides.

## Limitations

- **Platform hours are not frequency.** They also move with span of service, route length, layover and coverage, so the observed elasticity is for all service changes together and mixes in growth. It is better read as an upper bound on frequency alone.
- **Most of the model's route response is riders switching from other routes.** Only 9% to 26% of the added boardings are new transit commuters, because the network assigns every rider to a single quickest path and a better route attracts riders from neighbours. The observed route changes also include switching, but not necessarily in the same amount.
- **The check cannot tell the waiting weights apart.** All three give a median within or just above the observed range. It does not support the doubled weight (2.6) over 0.9, or the reverse.
- **Different people and times.** Observed rides are all day and all riders; modelled boardings are morning commuters.
- **Model weights other than waiting are held at the ACS fit** and not refitted for each waiting weight.
- **Paths are chosen on the clock** in this check (the network's default), not on the model's cost as in the [route ranking](../puget-sound-transit-service-priorities/README.md) now; at the highest weight that overstates how much riders switch routes. Not rerun with the consistent paths.
- **Observed regression is across routes of different sizes**, with bootstrap intervals that treat routes as independent.

## Update: the log-time model, two versions (2026-12-12)

[service_response_log.py](service_response_log.py) reruns the check for the rebuilt model ([review](../puget-sound-commute-mode-choice/MODEL_REVIEW.md)) with two sets of coefficients: the main weights, and weights that can only come from differences between pairs sharing a work tract. For 20 busy routes with a quarter more trips at every time of day ([model_elasticity_log.csv](model_elasticity_log.csv)): median route elasticity 1.11 (middle half 0.95 to 1.79) with the main weights, 0.95 (0.65 to 1.72) with the within-destination ones; Metro's observed figure is 0.6 to 1.2 (from higher and lower platform hours, which are not only frequency). Both are in range, so **the route data cannot tell the versions apart**: most of a route's extra boardings are riders switching from other routes (new transit commuters are 21% and 9% of the added boardings), which the mode-choice weights barely affect. Paths are chosen on the clock here as above.

**Rerun 2026-12-17 with household income and size added to the main model** ([MODEL_REVIEW.md](../puget-sound-commute-mode-choice/MODEL_REVIEW.md), section 12): the main weights now give a median route elasticity of 0.99 instead of 1.11, still inside Metro's observed 0.6 to 1.2. The within-destination column is unchanged (it uses the earlier coefficients).

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Average weekday rides and platform hours by route, fall 2023 and fall 2024 | King County Metro, "2025 System Evaluation" (copied in the [route ridership dataset](../../datasets/king-county-metro-route-ridership/README.md)) | Appendix G, Table 18 | 2026-12-09 | TODO |
| Model route boardings and rider response | This repository's [mode-choice model](../puget-sound-commute-mode-choice/README.md) and [transit map](../../maps/puget-sound-commute-transit-routes/README.md) | `scenario.py --wait=W`, `transit_assign.py --more-service` | 2026-12-12 | TODO |
