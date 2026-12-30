# Data dictionary

Three tables, transcribed on 2026-12-28. A blank cell means we did not find it, not that the answer is no.

**In all three**

| Column | Meaning | Units |
| --- | --- | --- |
| source_kind | Who says it: `regulator` or `government` (public record), `company` (the company about itself), `press` (news or tracker site), `analyst estimate, via press` | text |
| source_url | The page the row's main fact came from | web address |
| page_says | A few words copied from that page. `check.py` looks for them | text |

**vehicles.csv**: one row per company and vehicle, 19 rows

| Column | Meaning | Units |
| --- | --- | --- |
| developer | Company that makes the self-driving system | text |
| vehicle | Model | text |
| vehicle_maker | Who builds the car, and where if found | text |
| rider_seats | Most riders at once | people |
| can_a_person_drive_it | Whether it has a steering wheel and pedals. Our reading from the vehicle type for ordinary car models | yes/no |
| us_stage | How far along it is in the US | text |
| ride_apps | Where a rider books it | text |
| note | Limits and dates | text |

**cities.csv**: one row per company and US city, 30 rows

| Column | Meaning | Units |
| --- | --- | --- |
| city, company | Metro area and operator | text |
| public_rides_since | First public rides. For the Bay Area and Los Angeles (Waymo), the day anyone could join | date, or year-month |
| who_can_ride | Anyone, people let in gradually, or only through another app | text |
| driver | Whether a person is in the car to watch or drive | text |
| area_sq_mi, area_as_of | Service area and the date of that figure. Most predate later growth | square miles; date |
| airport | Whether it serves the main airport | text |
| who_runs_the_depot | Who charges, cleans and repairs the cars | text |
| note | Limits | text |

**figures.csv**: one number per row, 49 rows

| Column | Meaning | Units |
| --- | --- | --- |
| topic | fleet, operations, fare, vehicle cost, running cost, company money, order | text |
| company, item | Who and what the number is about | text |
| value, unit | The number | as given in `unit` |
| place, as_of | Where and when it applied | text; date or period |
| basis | How the number was produced: a state register, a price study, one price check, a company statement, an estimate | text |
| note | Limits, including "over", "nearly" and similar words | text |
