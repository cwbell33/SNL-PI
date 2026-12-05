# Data dictionary: seattle_permits_bps.csv

One row per calendar year, 2012-2025, for the City of Seattle (Census place "Seattle", state 53). Counts are new privately owned housing units authorized by building permits, as estimated by the Census Bureau, including imputation for months a jurisdiction didn't report.

| Column | Meaning | Units |
| --- | --- | --- |
| year | Calendar year of permit authorization | year |
| bldgs_1_unit | Buildings with one housing unit (detached or attached) | buildings |
| units_1_unit | Housing units in one-unit buildings | units |
| bldgs_2_unit | Buildings with two units | buildings |
| units_2_unit | Units in two-unit buildings | units |
| bldgs_3_4_unit | Buildings with three or four units | buildings |
| units_3_4_unit | Units in three- and four-unit buildings | units |
| bldgs_5_plus | Buildings with five or more units | buildings |
| units_5_plus | Units in buildings with five or more units | units |
| units_total | Sum of the four units columns (computed by fetch.py) | units |

**Notes**

- Permits are authorizations, not starts or completions. Some permitted units are never built, and timing differs from construction.
- The source files also report construction value and a "reported only" set of columns; fetch.py keeps the imputed estimates only.
- Accessory dwelling units may be counted differently from other units; see the Census Bureau's survey documentation before analyzing small buildings.
