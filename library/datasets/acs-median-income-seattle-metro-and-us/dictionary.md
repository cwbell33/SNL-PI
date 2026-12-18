# Data dictionary: income.csv

Median household income (table B19013) and median earnings of workers (table B20002) for the Seattle-Tacoma-Bellevue, WA metropolitan area (King, Pierce and Snohomish counties) and the United States, ACS 2020-2024 5-year estimates. 8 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| acs_period | The five years pooled | years |
| geography | Seattle-Tacoma-Bellevue, WA Metro Area (CBSA 42660) or United States | text |
| variable | Census variable: B19013_001 median household income; B20002_001 median earnings of workers with earnings; _002 male; _003 female | code |
| measure | Name of the variable | text |
| dollars_2024 | Estimate, in 2024 inflation-adjusted dollars | dollars a year |
| margin_of_error | 90% margin of error as published | dollars |

- **Earnings** (B20002) are the past 12 months' median earnings of civilian workers 16 and over with earnings, full-time or not, from wages, salary and self-employment; **household income** (B19013) is the median over all households, from every source.
- **Ratio:** the metro area's median household income is 1.427 times the nation's ($115,177 against $80,734); median worker earnings, 1.379 times ($63,627 against $46,151).
- **Not a wage rate:** neither is an hourly wage; USDOT converts household income to an hourly rate by dividing by 2,080 hours.
- **Missing values:** none.
