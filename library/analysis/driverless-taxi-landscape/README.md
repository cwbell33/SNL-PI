---
title: "Driverless taxis today: who runs them, in what cars, where, and at what cost"
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
# kind: applied (uses an established framework) | descriptive
kind: descriptive
code: [summary.py]
---

## Bottom line

- **Question:** Which driverless taxis exist or are close, who is behind them, and how are they rolling out in other cities?
- **Answer so far:** Four companies carry the US public with nobody driving: Waymo (15 metro areas), Tesla (eight cities), and Zoox and Motional (Las Vegas). Zoox also gives free rides to a waitlist in San Francisco. Waymo is far ahead on rides.
- **What a ride costs:** About the same as Uber, sometimes much more or less. Waymo averaged 13% to 27% above UberX in the Bay Area. On one recent Dallas trip it was 41% below.
- **What it costs to run:** Not public. No company reports its cost per mile, and the outside estimates conflict.
- **How sure we are:** High on who operates where. Medium on fares. Low on costs.
- **Seattle:** Waymo is testing here with a person behind the wheel. State law does not yet allow driverless service.

As of December 28, 2026. Every number is in the [dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) with its source. This describes the industry; it does not recommend anything.

## Finding

### The three to know first

| | Waymo (Alphabet) | Tesla | Zoox (Amazon) |
| --- | --- | --- | --- |
| Cars in service | Jaguar I-PACE; Ojai, an electric van | Model Y; Cybercab | Its own four-seat pod |
| Next cars | Hyundai IONIQ 5; Toyota bZ4X (Japan first) | None found | None found |
| Riders at once | 4 | Model Y 4, Cybercab 2 | 4, facing each other |
| Steering wheel | Yes | Cybercab: no | No |
| How it senses | Cameras, radar and lidar (laser ranging) | Cameras only | Cameras, radar, lidar, heat-sensing cameras |
| US driverless service | 15 metro areas | 8 cities in Texas and Florida | Las Vegas; free waitlist in San Francisco |
| Scale | Over 7,000 vehicles; 925,000 rides in a week | Fleet not disclosed; nearly 2 million driverless miles in total by September 30 | Not disclosed |
| How you book | Its app; Uber in Austin and Atlanta; Lyft too in Nashville | Its app | Its app; Uber in Las Vegas |
| Trips | Between most places in its zone | Between most places in its zone | Between fixed stops |

- **Waymo drives more miles in a week than Tesla had driven without a person in the car in total by the end of September.** Waymo reports over 7 million miles a week.
- **Tesla's Bay Area service is not driverless.** An employee drives every ride. Some Austin cars also still carry a safety monitor.
- **Two of the cars have no steering wheel.** Zoox has a federal exemption for up to 2,500 vehicles a year. Tesla certified the Cybercab itself, and federal regulators are auditing that.

**The one public count:** Texas lists vehicles each company may run without a driver. On October 29, 2026: Waymo 1,259, Tesla 1,080, Avride 344, Zoox 63, Nuro 47, May Mobility 22, MOIA 12. Being listed does not mean being on the road.

### Everyone else, and who is partnered with whom

Most other companies supply only the driving system. A carmaker builds the car, and Uber or Lyft finds the riders.

| Driving system | Car | Booked through | Where it stands |
| --- | --- | --- | --- |
| Motional (Hyundai) | Hyundai IONIQ 5 | Uber | Driverless in Las Vegas since December 2, 2026 |
| Avride (Nebius) | Hyundai IONIQ 5 | Uber | Dallas, person behind the wheel. Driverless expected in 2027 |
| May Mobility | Toyota Sienna; VW ID. Buzz next | Lyft; Uber planned | Small Atlanta service with an operator aboard. Arlington, Texas targeted for 2027 |
| Nuro | Lucid Gravity | Uber (planned) | Testing without a driver. Bay Area planned for early 2027, Houston mid-2027 |
| MOIA (Volkswagen) | VW ID. Buzz | Uber (planned) | Testing in Los Angeles |
| Rivian | Rivian R2 | Uber (planned) | San Francisco and Miami planned for 2028 |
| Mobileye | Not named | Lyft (planned) | Dallas, planned for as soon as 2026. We found no launch |
| Holon (Benteler) | Its own shuttle | Lyft (planned) | US start was planned for late 2026. We found no launch |
| Tensor | Its own car, for private owners | Lyft (planned) | Announced |

- **Uber is partnered with nearly everyone.** It has agreed to buy at least 35,000 Lucid cars and expects to buy 10,000 Rivians. It expects about 700 driverless cars on its app worldwide by the end of 2026.
- **NVIDIA supplies computers and sensor designs** that carmakers can build on. Stellantis, Lucid and Mercedes-Benz have signed up.
- **Abroad:** Apollo Go (Baidu), Pony.ai and WeRide run driverless service in China, and some do in the Gulf. Wayve runs rides on Uber in London with a licensed driver aboard. We did not catalog these.

### How a city rollout works

**1. Test, then open in steps.** Waymo has mapped a city with people driving, then tested with a person behind the wheel, then let employees ride alone, then the public. Most new cities start by letting people in gradually. Miami, Dallas and Houston took about three to six months to open to everyone.

**2. Start small.** Waymo's 2026 cities opened with about 24 to 60 square miles. Seattle has about 84 square miles of land. Its oldest markets are far larger, about 315 square miles in Phoenix. Tesla's zones vary from about 59 square miles in Miami to 443 in Austin.

**3. Hand the depot to someone else.** Waymo keeps the driving. Partners charge, clean and repair the cars.

| City | Who runs Waymo's depots |
| --- | --- |
| Phoenix, Miami | Moove |
| Dallas | Avis |
| San Diego | Element |
| Nashville | Flexdrive, owned by Lyft |
| Austin, Atlanta | Uber |

Nashville's depot is 80,000 square feet, with dozens of chargers and more than 70 new full-time jobs this year.

**4. Keep a few people on call.** In February Waymo had about 70 remote helpers on duty for over 3,000 vehicles, roughly one for every 43. About half of its helpers are in the Philippines. Waymo says they give advice and do not drive. Tesla told a US senator that its remote staff can drive a car at up to 10 miles per hour.

**5. Add airports late, and freeways carefully.** Waymo serves six airports, three of them for limited riders only. Zoox serves Las Vegas's. Tesla's driverless cars serve none.

**6. Expect interruptions.**
- **Freeways:** Waymo stopped driverless freeway rides everywhere in November 2026, after California barred it from freeways over cars entering construction zones.
- **Weather:** It paused Atlanta and San Antonio after flooding, and San Francisco ahead of a November storm. It says it may limit or pause service in severe winter weather.

**Still missing: wheelchair access.** We found no US driverless taxi that takes a rider seated in a wheelchair. Waymo offers vans with human drivers in some cities.

### What riders pay

| Trip | Driverless | UberX, before tip | Difference |
| --- | --- | --- | --- |
| Bay Area average, late 2025 | Waymo $19.69 | $17.47 | +13% |
| Bay Area average, spring 2026 | Waymo $23.24 | $18.32 | +27% |
| Phoenix, one 4.5-mile trip | Waymo $13.45 | $8.80 | +53% |
| Las Vegas, one trip, August 2026 | Zoox $21.07 | $18.74 | +12% |
| Dallas, one 3.7-mile trip, December 2026 | Waymo $8.18 | $13.95 | −41% |
| Dallas, same trip | Tesla Cybercab $7.84 | $13.95 | −44% |

- **Only the Bay Area rows come from a large sample.** The rest are single trips, and app prices change constantly.
- **A driverless car has no driver to tip,** which narrows the gap where it costs more.
- **Rides matched through Uber or Lyft cost the same** as the ride you asked for.
- **Low prices may not last.** These companies are still spending heavily to grow, so fares may not reflect costs.

### What it costs the companies

| Item | Figure | Whose number |
| --- | --- | --- |
| Finished Waymo Jaguar | About $200,000 | Morgan Stanley estimate |
| Finished Waymo Ojai | About $125,000 | Morgan Stanley estimate; other outlets go far lower |
| Tesla Cybercab, sold for personal use | $29,990, plus $299 a month | Tesla's price, not its cost |
| Running a Waymo | $1.43 a mile | Morgan Stanley estimate, late 2025 |
| Running a Tesla robotaxi | $0.81 a mile | Morgan Stanley estimate, late 2025 |
| Alphabet's "Other Bets", which include Waymo | $372 million in sales and a $2.05 billion loss, July to September 2026 | Company accounts, reported in the press |

- **Other estimates and forecasts,** with the assumptions behind them, are in [what rides cost now and could cost later](../driverless-taxi-cost-outlook/README.md).
- **Waymo is not reported alone,** so we can't say what it loses.
- **How hard the cars work:** Waymo's totals come to about 19 rides and 143 miles per vehicle per day. That is our arithmetic from "over" and "more than" figures, so it is rough.
- **Empty miles are a real cost.** In California, 48% of Waymo's miles from July to September 2026 had no passenger. The average trip was 4.3 miles. See [Waymo's California reports](../../datasets/waymo-california-monthly-miles/README.md).

## Local fit

- **Seattle is on Waymo's "Up Next" list with no date.** It has tested here with drivers since September 2025. A 2026 state bill to allow driverless service did not leave committee.
- **Closest comparisons:** none is close. Most are in the Sun Belt. Denver, open since September, is the one to watch for snow. We found no public results for rain and hills like Seattle's.
- **What a launch would likely need,** going by other cities: a small first zone, a depot with heavy electrical service, and a decision on airport access.

For what this could mean for policy, see [how the region should regulate driverless cars](../../questions/autonomous-vehicle-policy/README.md).

## Limitations

- **It will date quickly.** Check the source before quoting a city or fleet number.
- **Many facts come from news and tracker sites,** not from the companies or regulators. The dataset marks which.
- **Cost figures are estimates by people outside the companies,** read in press reports. We have not seen the underlying work or what it includes.
- **We did not compare safety.** The policy question covers what is known.
- **Smaller testers are left out.** California alone lists more than 20 companies with testing permits.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

Numbers in the tables above are in the dataset, one source per row. The rest are here.

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Vehicles, cities, fares, costs, fleet counts, orders | [Dataset](../../datasets/robotaxi-companies-and-city-rollouts/README.md) | vehicles.csv, cities.csv, figures.csv, each row's `source_url` | 2026-12-28 | TODO |
| Waymo's usual steps for opening a city | TechCrunch (secondary): https://techcrunch.com/2024/12/05/waymo-outsources-fleet-operations-to-african-fintech-moove-in-phoenix-and-miami | Article, December 5, 2024 | 2026-12-28 | TODO |
| Freeway rides stopped in all markets; California's reasons | Al Jazeera (secondary): https://www.aljazeera.com/news/2026/11/18/waymo-suspends-driverless-freeway-rides-across-us-after-california-ban | Article | 2026-12-28 | TODO |
| Pauses for flooding and the November storm | Robotaxi Atlas (secondary): https://www.robotaxiatlas.com/safety/ | Recalls, pauses and investigations | 2026-12-28 | TODO |
| Waymo may limit or pause service in severe winter weather | Waymo: https://waymo.com/blog/2026/11/winter-weather-preparedness/ | Post | 2026-12-28 | TODO |
| Airports served; wheelchair access | Robotaxi Atlas (secondary): https://www.robotaxiatlas.com/airports/ and https://www.robotaxiatlas.com/accessibility/ | Table; text | 2026-12-28 | TODO |
| Avride driverless in 2027; about 700 vehicles by year-end | Uber, Q3 2026 prepared remarks: https://s23.q4cdn.com/407969754/files/doc_earnings/2026/q3/transcript/Uber-Q3-26-Prepared-Remarks.pdf | "Autonomous vehicles" section | 2026-12-28 | TODO |
| NVIDIA's platform and the carmakers using it | NVIDIA: https://nvidianews.nvidia.com/news/nvidia-uber-robotaxi | Release, October 28, 2025 | 2026-12-28 | TODO |
| Seattle testing and the 2026 state bill | GeekWire (secondary): https://www.geekwire.com/2026/this-is-way-mo-fun-boxy-baby-blue-ojai-spotted-in-seattle-adding-to-robotaxi-test-fleet/ | Article, August 2026 | 2026-12-28 | TODO |
| Seattle's land area | US Census Bureau, 2020 Gazetteer, Washington places: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_gaz_place_53.txt | Seattle city, ALAND_SQMI | 2026-12-28 | TODO |
| Seattle is "Up Next" | Waymo: https://waymo.com/rides/ | City list | 2026-12-28 | TODO |
| Companies with California testing permits | California DMV: https://www.dmv.ca.gov/portal/vehicle-industry-services/autonomous-vehicles/autonomous-vehicle-testing-permit-holders/ | Permit holder lists | 2026-12-28 | TODO |
| Waymo's California empty miles and trip length | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv, July to September 2026 | 2026-12-27 | TODO |
