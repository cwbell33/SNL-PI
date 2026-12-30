# Data dictionary

## share_by_annual_miles.csv

30 rows: three groups of cars, ten mileages each. Everything is weighted to the country.

| Column | Meaning |
| --- | --- |
| group | All cars, cars in metro areas of 1 million or more people, or the least-used car in homes with two or more |
| cars_in_survey | Cars in the survey in this group, unweighted |
| average_miles | Average miles a year for the group |
| under_miles | The mileage the next columns refer to |
| share_of_cars | Share of the group's cars driven fewer miles than that in a year, 0 to 1 |
| share_low, share_high | 95% interval for share_of_cars, from resampling whole households 500 times |
| share_of_miles | Share of the group's total miles that those cars drive, 0 to 1 |

## trips_per_person.csv

Trips a day per person aged 5 and up, by any means of travel, including walking.

## driving_speed.csv

One row: trips by a household driver in a car, van, SUV or pickup.

| Column | Meaning |
| --- | --- |
| trips_in_survey | Trips counted, unweighted |
| average_miles | Average miles per trip |
| average_minutes | Average minutes per trip |
| miles_per_hour | Average miles divided by average time |
