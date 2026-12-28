# Data dictionary

## costs.csv

32 rows, one per price.

| Column | Meaning |
| --- | --- |
| key | Short name that scripts use |
| topic | insurance, apartment parking or street parking |
| measure | What the price is |
| value | Dollars |
| unit | Unit of the value |
| place | Where it applies |
| year | Year or month it applies to; undated if the page gives none |
| note | What to know before using it |
| kind | insurance regulators, insurance shopping site, apartment company, parking company, press or government |
| source_url | The page it came from |
| page_says | Words copied from that page, for checking |

"What insured drivers spend" is all premiums divided by cars with liability insurance (the report's average expenditure).

## garage_prices.csv

One row per area and survey year. `pay_lots_with_a_monthly_price` counts lots and garages that post one. `average_dollars_a_month` is averaged over those lots, in dollars of that year. `lowest` and `highest` are single lots.

## parking_at_work.csv

One row per group and survey year, weighted with the survey's person weights. `free_parking`, `discounted_parking` and `neither` are shares of workers who answered. "Usually drive to work" means a household vehicle is their usual way there.

## home_garages.csv

One row per type of home in the Seattle-Tacoma-Bellevue metro area. `garage_or_carport_share` is the share whose home includes one on the property. `low` and `high` are a 95% range from the survey's replicate weights.
