# Data dictionary: household income and size by tract

ACS 5-year estimates for 2020-2024 for the 863 census tracts in King, Pierce and Snohomish counties, by where households live.

## household_income_size.csv

One row per tract (863 rows). An empty cell means the Census Bureau published no estimate or margin for it.

| Column | Meaning | Units |
| --- | --- | --- |
| acs_period | ACS 5-year period | years |
| tract | 11-digit tract GEOID | GEOID |
| county | King, Pierce or Snohomish | name |
| households | Estimated households, B19001_001. Estimates of 1 to 9 are shown as `<10` (data policy) | households |
| median_household_income | Median household income in the past 12 months, B19013_001E. 250001 means $250,000 or more | 2024 dollars |
| median_household_income_moe | 90% margin of error, B19013_001M | 2024 dollars |
| average_household_size | Average household size of occupied housing units, B25010_001E | people |
| average_household_size_moe | 90% margin of error, B25010_001M | people |
| pct_households_under_50k | Households with income under $50,000 (B19001_002 to _010) as a percent of all households. Empty where there are fewer than 10 households | percent |
| pct_households_150k_or_more | Households with income of $150,000 or more (B19001_016 and _017) as a percent of all households. Empty where there are fewer than 10 households | percent |

## Left out

The individual income brackets (fetch.py reads them and keeps the two shares), and household size by owner and renter. Margins of error for the two shares are not computed.

## Check against a second source

The household-weighted median of the tract medians is $119,384. The Seattle-Tacoma-Bellevue metro area (the same three counties) has a published median household income of $115,177 in the same ACS release ([acs-median-income-seattle-metro-and-us](../acs-median-income-seattle-metro-and-us/README.md)). A median of tract medians is not the regional median, so a gap of a few percent is expected. The bracket counts add up to the table's total in every tract (fetch.py stops if they don't).
