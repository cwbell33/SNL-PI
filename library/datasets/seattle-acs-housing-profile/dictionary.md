# Data dictionary: seattle_acs_housing_profile.csv

Long format: one row per year and variable, for Seattle city, Washington. Values are American Community Survey 1-year estimates from data profile table DP04 (Selected Housing Characteristics).

| Column | Meaning |
| --- | --- |
| year | ACS 1-year release (survey year) |
| variable | Census variable code in table DP04, without the E/M suffix |
| label | Plain-language name of the variable |
| estimate | ACS estimate (housing units, or dollars per month for median gross rent) |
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

**Notes**

- Year built is reported by survey respondents and counts only housing still standing.
- Year-to-year changes smaller than the margins of error are not meaningful. For example, total housing units fell from 411,671 in 2024 to 408,579 in 2025, a change within the margins of error.
- Gross rent includes contract rent plus utilities and fuels where the renter pays them.
- To add a variable, add its DP04 code and label to `VARIABLES` in fetch.py; to add a year, add it to `YEARS`.
