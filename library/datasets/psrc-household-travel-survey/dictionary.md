# Data dictionary: PSRC Household Travel Survey (trips, persons, households)

Downloaded by [fetch.py](fetch.py) into `raw/` (not committed). Each row of `trips.csv`, `persons.csv` and `households.csv` is one survey record; the three link by `household_id` and `person_id`. Blank means no value (not asked, not applicable, or not released). Many text fields use the survey's own answer labels, including `Missing Response`, `Not offered` and `Prefer not to answer`; the `values.csv` lookup lists the labels for coded fields. Surveys: 2017, 2019, 2021, 2023 and 2025 (`survey_year`). Weights differ by table; 12,861 trip records, all in 2025, have none (see Limits in the README).

## trips.csv (229,253 rows; one trip record; the table also has linked-trip fields, which were not downloaded)

| Column | Meaning | Units or values |
| --- | --- | --- |
| trip_id, household_id, person_id, pernum, tripnum, daynum | Identifiers: trip, household, person, person number in household, trip number on the day, survey day number | integers |
| survey_year | Survey wave | 2017, 2019, 2021, 2023, 2025 |
| travel_dow | Day of the week of the trip | text |
| depart_time_hour, depart_time_minute | Departure time | 0-23, 0-59 |
| arrival_time_hour, arrival_time_minute | Arrival time | 0-23, 0-59 |
| duration_minutes | Trip duration | minutes |
| distance_miles | Trip distance (the codebook says trips recorded in the online survey are straight-line distances) | miles |
| origin_purpose, dest_purpose | Purpose at each end, in detail | text |
| origin_purpose_cat, dest_purpose_cat | Purpose grouped (Home, Work, Work-related, School, Shopping, Meal, Social/Recreation, Escort, Personal Business/Errand/Appointment, Other, and others) | text |
| origin_purpose_cat_5, dest_purpose_cat_5 | Purpose grouped into five categories | text |
| dest_is_home, dest_is_work | Whether the destination is the traveller's home or workplace | text |
| mode_1 to mode_4 | Modes used, in order | text |
| mode_class, mode_class_5 | Primary mode (Walk, Bike, Drive SOV, Drive HOV2, Drive HOV3+, Transit, Ride Hail, School Bus, Micromobility, Other) and a five-way grouping | text |
| driver | Driver or passenger on a car trip | text |
| mode_acc, mode_egr | How the traveller got to and from transit (walked, drove and parked, dropped off, transferred, and so on) | text |
| transit_quality_flag | PSRC's quality flag on transit trips | text |
| origin_county, dest_county | County at each end | text |
| origin_tract_2010, origin_tract_2020, dest_tract_2010, dest_tract_2020 | Census tract (11-digit GEOID) of each end, under the 2010 and 2020 definitions | text |
| o_in_region, d_in_region | Whether the end is inside the PSRC planning area | text |
| trip_weight | PSRC's trip weight | number; blank for 12,861 trips, all in the 2025 wave |

Not downloaded: exact origin and destination coordinates, zip codes and time stamps (the portal's public tables hold only tracts).

## persons.csv (29,179 rows; one person)

| Column | Meaning | Units or values |
| --- | --- | --- |
| person_id, household_id, pernum, survey_year | Identifiers and survey wave | |
| employment, paid_work, work_from_home, telecommute_freq, commute_freq | Employment status, whether the person works for pay, works from home, and how often they commute | text |
| work_mode | Typical means of getting to work | text |
| work_county, work_tract_2020, work_in_region | Where the person works | county, 11-digit tract, text |
| can_drive, transit_freq | Whether the person drives; how often they used transit in the last 30 days | text |
| commute_subsidy_1 to _7, _996, _998 | Benefits the employer provides (1 free transit pass, 2 discounted transit pass, 3 free parking, 4 discounted parking, 5 compressed week, 6 flextime, 7 work from home; 996 none; 998 don't know) | checkbox text |
| commute_subsidy_use_1 to _4 | Which of benefits 1 to 4 the person uses | checkbox text |
| commute_subsidy_parking, commute_subsidy_transit | PSRC's summary: parking benefit; transit benefit (`Offered, and I use`, `Offered, but I don't use`, `Not offered`, `Missing Response`) | text |
| num_trips | Trips the person reported | count |
| person_weight | PSRC's person weight | number |

Not downloaded: age, gender, race, ethnicity, sexuality, disability, education, industry and other personal fields, and school location.

## households.csv (14,890 rows; one household)

| Column | Meaning | Units or values |
| --- | --- | --- |
| household_id, survey_year | Identifier and survey wave | |
| home_county, home_tract_2020, home_in_region | Where the household lives | county, 11-digit tract, text |
| hhincome_broad | Household income, broad categories (the codebook labels them 2020) | text |
| hhsize, numworkers, numadults, vehicle_count | Household size, workers, adults, vehicles | text |
| res_type, rent_own | Type of residence; rent or own | text |
| hh_weight | PSRC's household weight | number |

## variables.csv and values.csv

`variables.csv` (328 rows) is PSRC's list of survey variables and which table each belongs to (`hh`, `person`, `day`, `trip`, `vehicle` flags), with description, type and, for derived variables, logic. `values.csv` (9,448 rows) gives the label of every coded value (`table_`, `variable`, `value`, `label`).

## Summary tables committed here

- [trips_by_year_and_mode.csv](trips_by_year_and_mode.csv): trips by survey year and primary mode (counts under 10 shown `<10`).
- [transit_trips_by_hour.csv](transit_trips_by_hour.csv): share of transit trips starting in each hour, for trips with a workplace at either end and all others, pooled over the five waves, weighted by `trip_weight`; and the number of trips behind each hour.
- [transit_trips_by_period.csv](transit_trips_by_period.csv): the same in the timetable's parts of the day (early 5:00-6:44, peak 6:45-8:44, midday 8:45-14:59, PM 15:00-18:29, evening 18:30-21:59, night 22:00-4:59).
- [ride_hail_trips.csv](ride_hail_trips.csv): length and time of Uber, Lyft and taxi trips, by where they start and survey years, weighted by `trip_weight`; and the number of trips and households behind each row. Made by `trip_length.py`. Seattle means King County census tracts 1 to 121.
- [transit_trip_length.csv](transit_trip_length.csv): the same for bus and train trips in 2023 and 2025, by year, by bus or train, and by where they start. A trip with a transfer counts once. Ferries, paratransit and private shuttles are left out. Made by `trip_length.py`.
- [car_miles_by_household.csv](car_miles_by_household.csv): miles a year in household cars, 2023, for Seattle and the rest of the region, by number of cars owned, with a 95% range (`low`, `high`) for miles per car. Seattle means the household's home city. Made by `car_miles.py`.
- [car_miles_by_home_type.csv](car_miles_by_home_type.csv): the same for Seattle only, split into houses and townhouses against apartments and condos. Homes that gave no type are left out. Made by `car_miles.py`.
- [seattle_trips_by_hour.csv](seattle_trips_by_hour.csv): people's trips that start and end in Seattle, by starting hour and kind of travel, on an average weekday in 2023 and 2025. Weighted by `trip_weight` and rounded to 100. Made by `seattle_trips.py`.
