---
title: "What it costs to own a self-driving car, line by line, against a standard new car"
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: "Total cost of ownership: every yearly cost of a car, with and without self-driving"
framework_source: "Wadud, Fully automated vehicles: A cost of ownership analysis to inform early adoption, Transportation Research Part A 101, 2017: https://eprints.whiterose.ac.uk/id/eprint/115936/1/TCO-accept%20manuscript-TRA.pdf"
code: [cost.mjs, chart.py]
---

## Bottom line

- **Question:** What does it cost to own a self-driving car, and which assumptions separate it from a standard new car?
- **Answer so far:** About 10% more. At 15,000 miles a year we estimate **$14,200 for a Tesla Cybercab** against **$12,900 for the average new car**, or 95 cents a mile against 86.
- **What drives the gap:** The $299 monthly subscription adds $3,600 a year. Cheaper charging, insurance, interest and repairs give back about $2,500 of it.
- **The range is wide:** $9,300 to $16,800. Resale value and the subscription matter most, and nobody knows the resale value.
- **How sure we are:** Low. The first private Cybercabs were delivered in December 2026. None can be used in Washington.

## Finding

### The assumptions, side by side

![Chart: the yearly cost of a standard new car, then what each cost line adds or takes away to reach a Tesla Cybercab and a standard car with self-driving added](where_the_difference_comes_from.png)

Costs per year at 15,000 miles, over five years. This is how AAA counts a standard new car.

| Cost | Standard new car | Tesla Cybercab, middle case | Difference | What we assume for the Cybercab |
| --- | --- | --- | --- | --- |
| Value lost | $4,422 | $4,609 | +$187 | It costs less ($29,990 against $39,376) but loses value faster: 77% in five years, not 56% |
| Loan interest | $1,184 | $902 | −$282 | Same rate as AAA's, on a lower price |
| Taxes and registration | $802 | $836 | +$34 | Same rate, plus Washington's $225 a year for electric cars |
| Insurance | $2,098 | $1,558 | −$540 | 20% off for self-driving, and a cheaper car to insure |
| Fuel or charging | $2,595 | $1,114 | −$1,481 | Fast charging at 45 cents a kilowatt-hour; the Cybercab can't use ordinary home chargers |
| Repairs and tires | $1,755 | $1,602 | −$153 | Same as AAA's electric medium sedan |
| Subscription | $0 | $3,588 | +$3,588 | $299 a month. The car won't drive without it |
| **Total** | **$12,856** | **$14,208** | **+$1,353** | |

### Which assumptions matter most

Each row changes one assumption and holds the rest at the middle case.

| Assumption | If it goes well | If it goes badly |
| --- | --- | --- |
| Subscription | −$2,208: drops to $115 a month, the level Tesla's chief executive says it should be | No change: we have no basis for a higher price, but Tesla can raise it with a month's notice |
| Value lost | −$1,241: holds value like an average new car | +$1,389: worth nothing after five years |
| Charging | −$668: home charging becomes possible | +$236: the car uses more power than claimed |
| Insurance | −$584: half price | +$756: no cut, plus the extra AAA found for an electric sedan |
| Repairs and tires | −$200 | +$182 |

- **If everything goes well,** a Cybercab costs $9,300 a year, or 62 cents a mile. If everything goes badly, $16,800, or $1.12.
- **The two cars cost the same** at a subscription of about $186 a month.

### Compared with which standard car?

The average new car is bigger and pricier than a two-seat Cybercab. Against a smaller car, the gap grows.

| Standard new car | Cost a year at 15,000 miles | A Cybercab costs |
| --- | --- | --- |
| Small sedan | $9,260 | $4,900 more |
| Gasoline medium sedan | $10,575 | $3,600 more |
| Average new car | $12,863 | $1,300 more |
| Electric medium sedan | $13,665 | $500 more |

### A five-seat car that drives itself

A Cybercab can't replace a family car. So we also priced a standard new car with self-driving added. **No one sells one yet.** The added price comes from Wadud's 2017 study.

| Case | Added price | Cost a year | Against the standard car |
| --- | --- | --- | --- |
| Low: half-price insurance | $5,800 | $12,500 | $300 less |
| Middle: 20% off insurance | $16,600 | $15,200 | $2,400 more |
| High: equipment worthless after five years, $115 a month | $21,800 | $20,100 | $7,200 more |

Most of the extra is the equipment losing value. The low case shows it could cost no more than a standard car if the price falls.

### Is it worth the extra?

- **It buys back time.** 15,000 miles is about 514 hours behind the wheel. At the federal $19.40 an hour, that is $10,000 a year.
- **The Cybercab's extra cost pays off** if riding is at least 14% less of a burden than driving. For the five-seat car, the bar is 24%. Wadud assumed 40%, and tested 25% and 60%. We use 30% elsewhere, and that figure is disputed.
- **People with long drives and high pay gain most.** In Wadud's UK study, only the best-off fifth of households came out ahead at first, even counting time.
- **Driving less makes it worse.** At 5,000 miles a year the Cybercab costs $2,400 more, because the subscription is the same however little you drive.
- **Self-driving may add miles.** In a Sacramento test, households with a chauffeur traveled 60% more miles. That many more in a Cybercab would add about $2,500 a year.

## Local fit

Wadud adds up every yearly cost of a car, then changes the lines self-driving affects. We keep his method and use US prices. A later study of UK cars (Wadud and Mattioli, 2021) found that once self-driving is common, a private self-driving car would be the cheapest choice for 42% of cars, counting time, and an ordinary car for 25%.

- **Charging at home would be cheap in Seattle.** At City Light's 13 cents a kilowatt-hour, a Cybercab would cost about 2 cents a mile, against 7 at a fast charger.
- **Washington's electric car fees are included.** Seattle's sales tax and car tab taxes are not; we use AAA's national average for both cars. Neither are Seattle's higher insurance and gas prices. With all of them, a new car costs about $14,400 a year and the middle Cybercab $15,000, so the gap shrinks from about $1,350 to $550 ([worked out here](../seattle-household-car-choices/README.md)).
- **The Cybercab can't be used here.** Private owners are limited to areas Tesla approves, reported in Texas and Florida.

## Limitations

- **This corrects our earlier figure.** We first put a Cybercab at 85 cents a mile, about the same as a new car. That gave it an average car's resale value, and charging and repair rates from a fleet study. This version uses electric cars' resale record and what owners can buy today.
- **Resale is the biggest unknown.** Tesla must agree in writing before an owner sells, and can buy the car back at a value it sets. Electric cars' past losses may partly reflect tax credits and price cuts.
- **We found no insurance quote for a car with no driver.** The 20% cut is Wadud's assumption. The 50% cut is what one insurer offers on miles driven by Tesla's supervised software, using Tesla's data.
- **The added price for a five-seat car is old.** It is a forecast in 2015-16 prices, not adjusted for inflation. Technology costs may also have fallen since.
- **We assume no subscription for the five-seat car** in the low and middle cases, because the added price covers its software. A maker could charge one anyway.
- **The Cybercab's power use is a claim** we read from Wikipedia. The fast-charging price is a news site's assumption.
- **AAA's electric car figures came through news sites,** not from AAA directly.
- **We assume a loan for both cars.** The first buyer paid cash.
- **Left out:** cleaning, trips to a charger, parking saved, rides for people who can't drive, and income from paying riders, which Tesla does not allow yet.

To try your own numbers, use the "Buy self-driving?" tab of the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md). To compare owning with taxis and transit, see [fleets or cars of our own](../driverless-fleet-vs-ownership/README.md).

To rerun: `node library/analysis/private-self-driving-car-cost/cost.mjs`, then `python library/analysis/private-self-driving-car-cost/chart.py`. Tables: [line_by_line.csv](line_by_line.csv), [by_miles.csv](by_miles.csv), [what_matters.csv](what_matters.csv).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Method; added price, insurance cut, fuel saving and time assumptions; who gains | Wadud (2017), authors' copy: https://eprints.whiterose.ac.uk/id/eprint/115936/1/TCO-accept%20manuscript-TRA.pdf | Sections 3.4 to 3.8 and 4, Table 7 | 2026-12-28 | TODO |
| Private self-driving cars cheapest for 42% of UK cars, ordinary cars for 25% | Wadud and Mattioli (2021), authors' copy: https://eprints.whiterose.ac.uk/177373/1/OvS_paper_TRA_accepted.pdf | Base case results, fuel-burning cars | 2026-12-28 | TODO |
| New car costs; Cybercab price, terms and power use; resale losses; insurance offers; Washington fees; Seattle electricity; chauffeur test | [Dataset](../../datasets/car-ownership-facts/README.md) | facts.csv, each row's `source_url` | 2026-12-28 | TODO |
| Cybercab areas for private owners: Texas and Florida cities | Beinsure: https://beinsure.com/news/tesla-cybercab-fsd-tap-to-drive-update-planned/ | List of cities | 2026-12-28 | TODO |
| Average speed by car, 29.2 miles an hour | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | driving_speed.csv | 2026-12-28 | TODO |
| An hour of personal travel is worth $19.40 | [Dataset](../../datasets/usdot-value-of-travel-time/README.md) | value_of_travel_time.csv | 2026-12-28 | TODO |
| 30% less burden, and that it is disputed | [Policy question](../../questions/autonomous-vehicle-policy/README.md), citing Huda, Currie and Kamruzzaman (2023) | Its sources table | 2026-12-28 | TODO |
