# Data dictionary: seattle_acs_housing_profile.csv

Long format: one row per year and variable, for Seattle city, Washington. Values are American Community Survey 1-year estimates from data profile table DP04 (Selected Housing Characteristics) and detailed table B25065 (Aggregate Gross Rent).

| Column | Meaning |
| --- | --- |
| year | ACS 1-year release (survey year) |
| variable | Census variable code, without the E/M suffix. The table is the part before the underscore. |
| label | Plain-language name of the variable |
| estimate | ACS estimate: housing units, or dollars per month for median and aggregate gross rent |
| margin_of_error | 90% margin of error, in the same units; the true value is within estimate ± margin of error with 90% confidence |

**Variables**

| Code | Label |
| --- | --- |
| DP04_0001 | Total housing units |
| DP04_0017 | Housing units built 2020 or later |
| DP04_0018 | Housing units built 2010 to 2019 |
| DP04_0046 | Owner-occupied housing units |
| DP04_0047 | Renter-occupied housing units |
| DP04_0126 | Occupied units paying rent |
| DP04_0134 | Median gross rent (dollars per month) |
| B25065_001 | Aggregate gross rent: the sum of monthly gross rents of all renter-occupied units paying cash rent (dollars per month) |

**Notes**

- Year built is reported by survey respondents and counts only housing still standing.
- Year-to-year changes smaller than the margins of error are not meaningful. For example, total housing units fell from 411,671 in 2024 to 408,579 in 2025, a change within the margins of error.
- Gross rent includes contract rent plus utilities and fuels where the renter pays them.
- Aggregate gross rent is a monthly total; multiply by 12 for a yearly figure. Divided by units paying rent (DP04_0126), it gives the average (mean) gross rent: about $2,279 a month in 2025, above the $2,120 median, as expected when some rents are much higher than the rest.
- To add a variable, add its code and label under its table in `TABLES` in fetch.py; to add a year, add it to `YEARS`.
