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
- **Answer so far:** On cost, the likeliest first step is **going from two cars to one**. Most one-car homes would keep theirs. For apartment homes paying $220 a month to park, it's about a tie. Few would save money by buying a self-driving car.
- **For parking policy:** Most homes with a second car are houses, where parking is mostly free. Charging for apartment parking won't reach them.
- **For policy:** Fewer cars doesn't mean less driving. The cars people would drop carry few miles, and each mile in a robotaxi puts 1.3 to 1.9 miles on the road.
- **How sure we are:** Low to medium. This compares costs. It doesn't predict behavior, and no paid driverless service runs here yet.
- **Not ready yet:** These are directions to test, not recommendations. The next steps below say what is missing.

## Finding

### What each household is likely to do

| Household | Share of Seattle | Likely choice | Why |
| --- | --- | --- | --- |
| Two or more cars | 36% | Drop the least-used car | Rides beat it below 1,600 miles a year at Waymo's fare, or 4,900 at our 2035 cost |
| One car, free parking | 45%, with the row below | Keep it | Their cars average about 7,500 miles a year, well above either point |
| One car, paid apartment parking | Unknown | Close to a tie at our 2035 cost | At $220 a month, rides win below 8,000 miles a year. One-car apartment homes average about 8,300. At $150, keeping the car wins |
| No car | 19% | Ride more, and take transit a bit less | Transit is far cheaper, so they would pay for speed, late nights and bad weather |
| Drives a lot, values time highly | Part of the first two groups | Buy a self-driving car at the next replacement | It costs about $550 more a year than a new car at Seattle prices, and buys back time |

**How big could the first group be?** Nationally, 28% of least-used second cars go under 1,600 miles a year, and 55% under 4,900. If Seattle's are alike, that is about 36,000 homes at Waymo's fare and 71,000 at our 2035 cost. Those are ceilings on cost alone, not forecasts.

### Houses and apartments are different

Our $220 parking price is for apartments. At a house, the curb is usually free, so giving up a car saves little or nothing on parking.

| | Houses and townhouses | Apartments and condos |
| --- | --- | --- |
| Share of homes with two or more cars | 79% | 20% |
| Share of homes with one car | 33% | 67% |
| Miles a year, one-car homes | 6,800 (5,100 to 8,800) | 8,300 (6,500 to 10,200) |
| Parking saved by giving up a car | About $0. A street permit, where needed, is $4 a month | $220 a month at the middle posted price, if they rent a space |
| Rides win below, at our 2035 cost | 4,900 miles a year | 8,000 miles a year, if they pay $220 |

- **The likeliest cars to go are at houses, and parking prices barely touch them.** They would go because they are driven little, not because of parking.
- **Paid parking matters most for one-car apartment homes.** The average one would need to pay about $240 a month before rides won at our 2035 cost. The mileage range is wide, so treat $220 as a tie.
- **Free curb parking also has a cost.** The city carries it, not the household. To reach houses, a parking charge would have to include the curb.

### How much curb does each home have?

| | Legal curb spaces per home | Cars per home |
| --- | --- | --- |
| House | 1.9 | 1.9 |
| Townhouse | 0.4 | 1.4 |
| Duplex, triplex or fourplex | 0.65 | 1.3 |

- **An average house has room at the curb for every car it owns.** That helps explain why keeping a second car is cheap there. Townhouse curbs hold about 3 in 10 of their cars.
- **It varies.** About 23% of houses have little or no legal space in front, and 25% have three or more.
- **A street driveway takes away about one public space.** So a garage reached from the street adds less parking than it seems.
- **This is our count from city maps,** by the city's parking study rules. A photo check suggests it runs somewhat low. It doesn't say how many spaces are taken.

### Is a garage free?

Not quite. Its cost is what the space could be instead, such as a small rental home (an ADU). County records show 27% of Seattle houses with a detached garage, 44% with an attached or basement one, 5% with only a carport and 24% with none.

What a converted garage would leave the owner each month, before income tax:

| Rent | Costs $100,000 to convert | $200,000 | $300,000 |
| --- | --- | --- | --- |
| $1,250 | $340 | -$200 | -$740 |
| $1,650 (city survey's middle, 2022) | $620 | **$80** | -$460 |
| $2,000 | $860 | $330 | -$210 |

- **In the middle case, about $80 a month.** It ranges from nothing, since nobody has to convert at a loss, to about $860. Garage builders quote $100,000 to $325,000.
- **The rents may be too high for a garage.** The middle detached garage is 300 square feet. The middle ADU in the city's survey is 750.
- **This cost comes from keeping the garage, not the car.** The city asks for no parking with an ADU, so an owner can convert and park on the street. It counts toward giving up a car only where the curb is full. Then the middle case would work like paying $80 a month to park.
- **Curbs had room in most of the areas the city studied.** Weekday use was 56% overall in a 2018 report, but 78% in its southeast area.
- **If many garages became homes, curbs would fill.** In the city's 2022 survey, 52% of ADUs had residents who usually parked at least one car on the street.

Our assumptions: 30% of rent goes to property tax, upkeep, insurance and empty months, and the conversion is paid off over 30 years at 5% above inflation. At 3% the middle case is $310; at 7% it's a loss of $180.

### What a car costs in Seattle

- **Insurance: about $1,700 a year.** That is our estimate, likely $1,600 to $1,850. Washington drivers spend about the US average, but Seattle quotes run 15% to 30% above the state's.
- **Parking: from almost nothing to $3,300 a year.** At a house, a street permit costs $95 for two years, where one is needed. The middle apartment building charges $220 a month. Central Seattle garages averaged $271 in 2022.
- **Gas: about 30% above the US average.** It averaged $5.10 a gallon in 2026, against $3.83 nationally. At 2024 prices, which match our spending data, that adds about 4 cents a mile.
- **Car tabs: about $290 a year for a typical car, and $595 for a new one.** The US average is about $130. Most of the gap is Sound Transit's tax, which falls as a car ages.
- **Sales tax: 11.05% on a car,** about $4,350 on an average new one. Average US sales tax is 7.53%.

| Average car, 7,500 miles a year | Dollars a year |
| --- | --- |
| At US prices | 5,490 |
| Seattle insurance | +260 |
| Seattle gas | +280 |
| Seattle car tabs | +170 |
| Seattle sales tax, spread out | +90 |
| **At Seattle prices** | **6,280** |

- **A new car costs about $1,600 more a year here:** $14,400 against $12,900, at 15,000 miles. A Cybercab costs about $800 more, because it needs no gas and is cheaper to insure and tax. That narrows its gap with a new car from about $1,350 to $550.
- **Parking still matters most.** Everything local above adds about $790 a year. For apartment homes that pay it, $220 a month to park adds $2,640. That is the middle of 26 randomly drawn Seattle apartment buildings. Half of the prices run from $150 to about $240, and downtown costs more.

### Why change would be slow

- **Owning is sticky.** Once you have a car, one more mile costs about 28 cents, against $1.14 to $2.98 in a robotaxi. People will probably decide when a car dies, a lease ends or they move.
- **The rival to a car is transit plus some rides.** Take one adult in a one-car home who drives 7,500 miles a year. For the same money they could buy a transit pass and take 22% of those miles by robotaxi at Waymo's fare, or 58% at our 2035 cost. If they pay $220 a month to park, that rises to 34% and 89%. Transit would have to cover the rest.
- **Rideshare didn't end ownership.** After Uber and Lyft arrived, vehicles per person rose 0.7% in US urban areas. Drivers buying cars may explain part of that.

### What it could mean for Seattle's streets

- **Fewer parked cars, about as much driving.** Just over half of least-used second cars go under 4,900 miles, but they carry only 11% of those cars' miles.
- **More miles for each trip.** Robotaxis drive between riders. By Waymo's California record, each mile aboard means 1.3 miles on the road for an 11.5-mile trip, and 1.9 for a 4.3-mile one.
- **Owned self-driving cars could add more.** Sacramento households given chauffeurs to mimic owning one traveled 60% more miles and took 70% fewer transit trips.

### What would shift the choice

Miles a year below which rides beat keeping the average car. A higher number means more homes could drop a car. The 20-cent fee is a what-if per mile, empty miles included.

| What changes | At Waymo's fare | At our 2035 cost |
| --- | --- | --- |
| Nothing | 1,600 | 4,900 |
| Parking costs $150 a month | 2,200 | 7,000 |
| Parking costs $220 a month | 2,500 | 8,000 |
| 20-cent fee on robotaxis only | 1,400 | 3,800 |
| The same fee on all driving | 1,500 | 4,600 |
| Parking at $220 and fee on all driving | 2,500 | 7,400 |

- **A fee on robotaxis alone nudges people to keep their cars.** Charging all driving mostly avoids that.
- **Parking costs move the choice the other way, but only for homes that pay them.** Seattle has required larger apartment buildings to charge for parking apart from rent since May 2018. Many people still park free somewhere: 48% of Seattle residents who drive to work could do so there in 2023. We don't know how many pay at home. Five of the 63 ordinary apartment buildings we sampled have no parking at all.

## What we don't know

| Unknown | Why it matters | How to find out |
| --- | --- | --- |
| What people will do, not just what is cheapest | Everything above rests on cost | Too early to see in other cities: [Waymo is under 1% of trips](../waymo-share-of-trips/README.md) in Phoenix and San Francisco. Read studies of how households choose cars; check those cities again as Waymo grows |
| Fares and waits in Seattle | They set which homes switch first | Ask companies for plans now; require trip data after launch |
| How far each Seattle car goes | Our local figure is an average, and the second-car spread is national | More of the regional travel survey, or state odometer records if they exist |
| What a garage-sized home really costs and rents for | It sets what a house's garage is worth | City permit records for garage conversions; rents of small ADUs |
| How full residential curbs are | We counted the spaces, not the cars in them | Overnight counts on a random set of our block fronts |
| Who pays to park at home | It moves the choice more than a fee. We now have posted prices, but not how many renters take a space | Phone the 25 sampled buildings that don't post a price; ask how many spaces are rented; city permit data |
| What owning a self-driving car will cost here | Resale value and insurance are guesses | Track Cybercab resale and the first insurance quotes |
| Who gains and who is left out | Car-free homes, disabled people and lower-income areas could win or lose | Break results down by income, age and disability |
| How many miles owned cars would drive empty | It decides whether owned cars need rules too | One small experiment exists; ask for data from Texas and Florida |

## Next steps toward policy recommendations

1. **Finish the local numbers.** Insurance, parking, gas and car taxes are in. Find out how many renters pay for a space. Split results by income and household type.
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
| Make more parking pay its own way, curbs included (new) | It moves the choice far more than a 20-cent fee, but apartment parking alone misses most homes with a second car | Who pays at home now, how full curbs are, and who would be hurt | Seattle |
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
- **Some costs are still national:** repairs, loan interest, car prices and wear. The parking price is the middle of 26 posted prices; the true middle is likely between $150 and $235. We used the same costs for first and second cars. An old, paid-off second car costs less to keep than our average, so fewer homes would drop one.
- **Home types are averages too.** Some houses have no curb space, and many condo owners bought their parking space with the home. The survey can't tell first cars from second ones.
- **The garage table is a sketch.** It leaves out resale value, tax breaks, losing storage, and being a landlord.
- **The car tab figure rests on a guess.** We assumed the typical Seattle car listed for $30,000 when new. At $20,000 to $40,000, tabs run about $250 to $340. Its age comes from the regional survey.
- **Tax gaps are approximate.** The US tab figure divides what states collect, trucks included, by all cars. The US sales tax figure is for all goods, and some states tax cars differently. We left out trade-ins, which can lower the tax.
- **Taxes will move.** Seattle's rate on cars rises to 11.16% on January 1, 2027. Sound Transit says part of its car tab tax expires in 2028, taking it from 1.1% to 0.8%.
- **Gas prices swing.** Seattle's ran from 20% to 40% above the US average in 2021 to 2025. At 2026 prices the extra would be about 7 cents a mile, not 4.
- **The insurance estimate is rough.** It assumes Seattle drivers pay more than the state by the same share as their quotes.
- **The transit example is for one adult.** Families need more passes. It also assumes transit can make the other trips.
- **The fee test holds everything else still.** It leaves out faster roads and how fee money is spent.

To try your own numbers, use the "Own or ride" tab of the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md). It starts from national car costs, with a button for Seattle costs and others for parking. This write-up is its "What it means" tab.

To rerun: `node library/analysis/seattle-household-car-choices/choices.mjs`. Tables: [households.csv](households.csv), [by_home_type.csv](by_home_type.csv), [garage_option.csv](garage_option.csv), [transit_plus_rides.csv](transit_plus_rides.csv), [tipping_points.csv](tipping_points.csv), [local_car_costs.csv](local_car_costs.csv), [seattle_extra.csv](seattle_extra.csv).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Method; private cars stay cheapest for about two thirds of UK cars (42.4% self-driving and 24.8% ordinary) | Wadud and Mattioli (2021), authors' copy: https://eprints.whiterose.ac.uk/177373/1/OvS_paper_TRA_accepted.pdf | Base case, fuel-burning cars | 2026-12-28 | TODO |
| Seattle households by cars owned; parking rule; chauffeur test; rideshare and ownership | [Dataset](../../datasets/car-ownership-facts/README.md) | facts.csv, each row's `source_url` | 2026-12-28 | TODO |
| What apartment buildings charge for parking | [Dataset](../../datasets/seattle-apartment-parking-prices/README.md) | summary.csv and parking_prices.csv | 2026-12-28 | TODO |
| Homes by type and cars owned; cars per home; houses with a garage | [Dataset](../../datasets/seattle-homes-and-cars/README.md) | homes_and_cars.csv, cars_per_home.csv and garages.csv | 2026-12-28 | TODO |
| Curb spaces by kind of home | [Dataset](../../datasets/seattle-curb-spaces-by-home/README.md) | by_home.csv, by_lot.csv and driveways.csv | 2026-12-28 | TODO |
| ADU rents and building costs; street parking use; parking rules for ADUs | [Dataset](../../datasets/seattle-adu-costs-and-rents/README.md) | facts.csv | 2026-12-28 | TODO |
| Insurance, gas and car taxes in Seattle; street permit; garage prices; age of Seattle's cars; who parks free at work | [Dataset](../../datasets/seattle-car-costs/README.md) | costs.csv, gas_prices.csv, car_tab_schedule.csv, car_ages.csv, garage_prices.csv, parking_at_work.csv | 2026-12-28 | TODO |
| Miles a year per car in Seattle, and by home type | [Dataset](../../datasets/psrc-household-travel-survey/README.md) | car_miles_by_household.csv and car_miles_by_home_type.csv | 2026-12-28 | TODO |
| How far second cars go, nationally | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | share_by_annual_miles.csv | 2026-12-28 | TODO |
| Cost of the average car, rides and a transit pass | [Analysis](../driverless-fleet-vs-ownership/README.md) | yearly_cost.csv | 2026-12-28 | TODO |
| Extra cost of a self-driving car | [Analysis](../private-self-driving-car-cost/README.md) | line_by_line.csv | 2026-12-28 | TODO |
| Empty miles | [Calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) and [forecast](../driverless-taxi-cost-forecast/README.md) | model.js, forecast.js | 2026-12-28 | TODO |
| Local rideshare charges frozen; policy options and their numbers; who can act | [Policy question](../../questions/autonomous-vehicle-policy/README.md) | Proposed policies and its sources table | 2026-12-28 | TODO |
| Cases the traffic model has run | [Analysis](../autonomous-vehicle-congestion/README.md) | Finding | 2026-12-28 | TODO |
