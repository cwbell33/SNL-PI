---
title: "What driverless cars could mean for Seattle households: likely choices, open questions and next steps"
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
framework: "Cheapest-option comparison: for each household, the yearly cost of keeping a car against giving it up"
framework_source: "Wadud and Mattioli, Fully automated vehicles: A cost-based analysis of the share of ownership and mobility services, and its socio-economic determinants, Transportation Research Part A 151, 2021: https://eprints.whiterose.ac.uk/177373/1/OvS_paper_TRA_accepted.pdf"
code: [choices.mjs]
---

## Bottom line

- **Question:** As driverless cars spread, what are Seattle households likely to do, and what does that mean for policy?
- **Answer so far:** On cost, the likeliest first step is **going from two cars to one**. Most one-car homes would keep theirs, unless they pay for parking. Few would save money by buying a self-driving car.
- **For policy:** Fewer cars doesn't mean less driving. The cars people would drop carry few miles, and each mile in a robotaxi puts 1.3 to 1.9 miles on the road.
- **How sure we are:** Low to medium. This compares costs. It doesn't predict behavior, and no paid driverless service runs here yet.
- **Not ready yet:** These are directions to test, not recommendations. The next steps below say what is missing.

## Finding

### What each household is likely to do

| Household | Share of Seattle | Likely choice | Why |
| --- | --- | --- | --- |
| Two or more cars | 36% | Drop the least-used car | Rides beat it below 1,400 miles a year at Waymo's fare, or 4,400 at our 2035 cost |
| One car | 45% | Mostly keep it, unless they pay for parking | Their cars average about 7,500 miles a year, well above either point. At $230 a month for parking, it's a toss-up at our 2035 cost |
| No car | 19% | Ride more, and take transit a bit less | Transit is far cheaper, so they would pay for speed, late nights and bad weather |
| Drives a lot, values time highly | Part of the first two groups | Buy a self-driving car at the next replacement | It costs about $1,350 more a year than a new car, and buys back time |

**How big could the first group be?** Nationally, about a quarter of least-used second cars go under 1,400 miles a year, and half under 4,400. If Seattle's are alike, that is about 35,000 homes at Waymo's fare and 67,000 at our 2035 cost. Those are ceilings on cost alone, not forecasts.

### What a car costs in Seattle

- **Insurance: about $1,700 a year.** That is our estimate, likely $1,600 to $1,850. Washington drivers spend about the US average, but Seattle quotes run 15% to 30% above the state's.
- **Parking: from almost nothing to $3,300 a year.** A street permit costs $95 for two years, where one is needed. Five apartment buildings charge $200 to $275 a month. Central Seattle garages averaged $271 in 2022.
- **So parking matters more.** Local insurance adds about $260 a year to the national average we used before. Paying $230 a month to park adds $2,760.

### Why change would be slow

- **Owning is sticky.** Once you have a car, one more mile costs about 24 cents, against $1.14 to $2.98 in a robotaxi. People will probably decide when a car dies, a lease ends or they move.
- **The rival to a car is transit plus some rides.** Take one adult in a one-car home who drives 7,500 miles a year. For the same money they could buy a transit pass and take 20% of those miles by robotaxi at Waymo's fare, or 52% at our 2035 cost. If they pay $230 a month to park, that rises to 32% and 84%. Transit would have to cover the rest.
- **Rideshare didn't end ownership.** After Uber and Lyft arrived, vehicles per person rose 0.7% in US urban areas. Drivers buying cars may explain part of that.

### What it could mean for Seattle's streets

- **Fewer parked cars, about as much driving.** Half of the least-used second cars go under 4,400 miles, but they carry only 10% of those cars' miles.
- **More miles for each trip.** Robotaxis drive between riders. By Waymo's California record, each mile aboard means 1.3 miles on the road for an 11.5-mile trip, and 1.9 for a 4.3-mile one.
- **Owned self-driving cars could add more.** Sacramento households given chauffeurs to mimic owning one traveled 60% more miles and took 70% fewer transit trips.

### What would shift the choice

Miles a year below which rides beat keeping the average car. A higher number means more homes could drop a car. The 20-cent fee is a what-if per mile, empty miles included.

| What changes | At Waymo's fare | At our 2035 cost |
| --- | --- | --- |
| Nothing | 1,400 | 4,400 |
| Parking costs $230 a month | 2,400 | 7,500 |
| 20-cent fee on robotaxis only | 1,300 | 3,400 |
| The same fee on all driving | 1,400 | 4,100 |
| Parking charge and fee on all driving | 2,400 | 7,000 |

- **A fee on robotaxis alone nudges people to keep their cars.** Charging all driving mostly avoids that.
- **Parking costs move the choice the other way.** Seattle has required larger apartment buildings to charge for parking apart from rent since May 2018. Many people still park free somewhere: 48% of Seattle residents who drive to work could do so there in 2023. We don't know how many pay at home.

## What we don't know

| Unknown | Why it matters | How to find out |
| --- | --- | --- |
| What people will do, not just what is cheapest | Everything above rests on cost | Compare car registrations before and after Waymo in Phoenix and San Francisco; read studies of how households choose cars |
| Fares and waits in Seattle | They set which homes switch first | Ask companies for plans now; require trip data after launch |
| How far each Seattle car goes | Our local figure is an average, and the second-car spread is national | More of the regional travel survey, or state odometer records if they exist |
| Who pays to park at home | It moves the choice more than a fee. We found prices at only five buildings | A survey of apartment buildings; city permit data |
| What owning a self-driving car will cost here | Resale value and insurance are guesses | Track Cybercab resale and the first insurance quotes |
| Who gains and who is left out | Car-free homes, disabled people and lower-income areas could win or lose | Break results down by income, age and disability |
| How many miles owned cars would drive empty | It decides whether owned cars need rules too | One small experiment exists; ask for data from Texas and Florida |

## Next steps toward policy recommendations

1. **Finish the local numbers.** Insurance and parking are in. Add gas and local taxes, and survey more apartment buildings on parking. Split results by income and household type.
2. **Check the cost story against behavior.** Look at cities where Waymo has run longest, and at published models of car ownership.
3. **Run a mixed future in our traffic model.** It has tested robotaxis at 30% of cars, and every car driverless. It has not tested some robotaxis alongside some privately owned self-driving cars.
4. **Test each policy on both questions.** What does it do to household choices, and what does it do to traffic, transit and lower-income homes?
5. **Settle who can act.** Seattle controls curbs and its own parking rules. Mileage fees need the Legislature. The state has frozen local rideshare charges at their January 2022 rates.
6. **Write a short brief, then have people check it.** A member opens every source, someone argues the other side, and a named member signs it.

**Before we recommend anything, we'd want:** the main result to hold with local costs, at least one real city that points the same way, and a clear answer on who pays.

## Where the evidence points so far

Directions to test. Several are already options in our [policy proposal](../../questions/autonomous-vehicle-policy/README.md), and its number is shown.

| Direction | Why | What is missing | Who decides |
| --- | --- | --- | --- |
| Charge for all driving at busy times, not only robotaxis (7) | A robotaxi-only fee favors keeping a car and misses owned self-driving cars | The right fee, and how to protect lower-income drivers | Legislature |
| Keep buses and trains fast (9) | Living without a car depends on transit covering most miles | Which routes matter most to homes that could drop a car | Seattle, King County Metro, Sound Transit |
| Make more parking pay its own way (new) | It moves the choice far more than a 20-cent fee | Who pays at home now, and who would be hurt | Seattle |
| Require trip, empty-mile and fare data (5) | Most unknowns above can't be settled without it | Whether the state will let cities ask | Legislature |
| Make sure rides reach people who don't drive (11, 13) | 19% of homes have no car | Who they are and what they need | Legislature, Seattle |

## Local fit

Wadud and Mattioli compared the cost of each option for thousands of UK cars and counted which was cheapest. We do a simpler version for household types, with local transit fares, local household counts and local miles.

- **Their result points the same way.** Once self-driving is common, private cars, ordinary or self-driving, stay cheapest for about two thirds of UK cars. They count the value of time; our table does not.
- **Seattle cars go less far.** They average about 6,700 miles a year, by our reading of the 2023 regional survey. The likely range is 5,900 to 7,600. The national average is 11,300. That makes rides more competitive here, but not enough to flip the average car.

## Limitations

- **Cheapest is not the same as chosen.** Waiting, child seats, cargo, ski trips and the comfort of your own car are not priced. Most favor owning.
- **"Our 2035 cost" is a cost, not a fare.** It is the middle path of our [forecast](../driverless-taxi-cost-forecast/README.md) and leaves out profit and company overhead. Real fares would be higher, so fewer cars would be dropped.
- **Local miles are probably low.** The survey's weights cover Monday to Thursday, and people forget trips. The national figure comes from traffic counts, so the two don't compare exactly.
- **Only insurance and parking are local.** Other costs of the average car are national. The parking price comes from five buildings, three with one owner. We used the same costs for first and second cars. An old, paid-off second car costs less to keep than our average, so fewer homes would drop one.
- **The insurance estimate is rough.** It assumes Seattle drivers pay more than the state by the same share as their quotes.
- **The transit example is for one adult.** Families need more passes. It also assumes transit can make the other trips.
- **The fee test holds everything else still.** It leaves out faster roads and how fee money is spent.

To try your own numbers, use the "Own or ride" tab of the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md). It starts from national car costs, with buttons for local insurance and parking. This write-up is its "What it means" tab.

To rerun: `node library/analysis/seattle-household-car-choices/choices.mjs`. Tables: [households.csv](households.csv), [transit_plus_rides.csv](transit_plus_rides.csv), [tipping_points.csv](tipping_points.csv).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Method; private cars stay cheapest for about two thirds of UK cars (42.4% self-driving and 24.8% ordinary) | Wadud and Mattioli (2021), authors' copy: https://eprints.whiterose.ac.uk/177373/1/OvS_paper_TRA_accepted.pdf | Base case, fuel-burning cars | 2026-12-28 | TODO |
| Seattle households by cars owned; parking rule; chauffeur test; rideshare and ownership | [Dataset](../../datasets/car-ownership-facts/README.md) | facts.csv, each row's `source_url` | 2026-12-28 | TODO |
| Insurance and parking costs in Seattle; who parks free at work | [Dataset](../../datasets/seattle-car-insurance-and-parking-costs/README.md) | costs.csv, garage_prices.csv, parking_at_work.csv | 2026-12-28 | TODO |
| Miles a year per car in Seattle | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | car_miles_by_household.csv | 2026-12-28 | TODO |
| How far second cars go, nationally | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | share_by_annual_miles.csv | 2026-12-28 | TODO |
| Cost of the average car, rides and a transit pass | [Analysis](../driverless-fleet-vs-ownership/README.md) | yearly_cost.csv | 2026-12-28 | TODO |
| Extra cost of a self-driving car | [Analysis](../private-self-driving-car-cost/README.md) | line_by_line.csv | 2026-12-28 | TODO |
| Empty miles | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) and [forecast](../driverless-taxi-cost-forecast/README.md) | model.js, forecast.js | 2026-12-28 | TODO |
| Local rideshare charges frozen; policy options and their numbers; who can act | [Policy question](../../questions/autonomous-vehicle-policy/README.md) | Proposed policies and its sources table | 2026-12-28 | TODO |
| Cases the traffic model has run | [Analysis](../autonomous-vehicle-congestion/README.md) | Finding | 2026-12-28 | TODO |
