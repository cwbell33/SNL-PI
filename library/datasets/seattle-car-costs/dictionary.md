# Data dictionary

## costs.csv

46 rows, one per price or rate.

| Column | Meaning |
| --- | --- |
| key | Short name that scripts use |
| topic | insurance, apartment parking, street parking, car taxes or gas |
| measure | What the price is |
| value | Dollars, or a share where the unit says so (0.1 is 10%) |
| unit | Unit of the value |
| place | Where it applies |
| year | Year or month it applies to; undated if the page gives none |
| note | What to know before using it |
| kind | insurance regulators, insurance shopping site, apartment company, parking company, press, research group or government |
| source_url | The page it came from |
| page_says | Words copied from that page, for checking |

"What insured drivers spend" is all premiums divided by cars with liability insurance (the report's average expenditure).

## garage_prices.csv

One row per area and survey year. `pay_lots_with_a_monthly_price` counts lots and garages that post one. `average_dollars_a_month` is averaged over those lots, in dollars of that year. `lowest` and `highest` are single lots.

## parking_at_work.csv

One row per group and survey year, weighted with the survey's person weights. `free_parking`, `discounted_parking` and `neither` are shares of workers who answered. "Usually drive to work" means a household vehicle is their usual way there.

## home_garages.csv

One row per type of home in the Seattle-Tacoma-Bellevue metro area. `garage_or_carport_share` is the share whose home includes one on the property. `low` and `high` are a 95% range from the survey's replicate weights.

## gas_prices.csv

One row per year. `us`, `washington` and `seattle` are dollars a gallon for regular gas, taxes included, averaged over the weeks surveyed. `weeks` counts them and `last_week` is the latest. `seattle_over_us` is Seattle's price divided by the US price.

## car_tab_schedule.csv

`year_of_service` 1 is a new car; 13 means 13 or more. `share_of_list_price` is the part of the original list price that Sound Transit's car tab tax applies to.

## car_ages.csv

One row per place and survey year, weighted with the survey's household weights. `average_age` is survey year less model year. "1980 or earlier" counts as 1980. `average_share_of_list_price_taxed` applies the tab schedule to each car, taking a car's age plus one as its year of service.
