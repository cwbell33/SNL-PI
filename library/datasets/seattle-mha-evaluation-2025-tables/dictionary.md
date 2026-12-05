# Data dictionary: tables from the City of Seattle's 2025 MHA five-year evaluation

Three files, transcribed from BERK Consulting and Heartland, "Seattle Mandatory Housing Affordability Five Year Evaluation" (March 2025). The figures describe the report's *example projects* (a six-unit townhouse project, a mid-rise rental building and a downtown high-rise), not averages of real projects.

## costs_fees_prices.csv

| Column | Meaning |
| --- | --- |
| building_type | low-rise townhouse, mid-rise, or high-rise (DMR 280, a downtown zone) |
| fee_area | MHA fee area: Low, Medium or High; "Downtown DMR 280" for the high-rise |
| year | 2019 or 2024, the two points the report models |
| item | Cost component (land, soft cost, hard cost, financing cost), total development cost, MHA fee for the (M), (M1) or (M2) tier, or sale price (low-rise only) |
| dollars_per_sq_ft | Dollars per square foot of building |
| share_of_tdc_pct | The item's share of total development cost, as printed (blank where the report doesn't give one) |
| report_page | Page of the report, inferred from where the table sits in the PDF (confirm against the PDF) |

## developer_returns_irr.csv

| Column | Meaning |
| --- | --- |
| building_type, fee_area, year | As above |
| scenario | "no MHA", "MHA payment" for a tier (paying the fee), or "MHA performance" (building affordable units on site) |
| irr_pct | Modeled internal rate of return to the developer, in percent. The report notes developers typically need 15% or more (p. 38) |
| report_exhibit, report_page | Exhibit 51 (low-rise, p. 62), 52 (mid-rise, p. 63) or 53 (high-rise, p. 63; the report's title calls it mid-rise) |

## affordable_units_by_award_year.csv

| Column | Meaning |
| --- | --- |
| award_year | Year the Office of Housing awarded MHA funds, 2017-2023 |
| tenure | rental or ownership |
| units_in_mha_supported_projects | All income-restricted units in projects that received any MHA funds (Exhibit 59, p. 69) |
| units_attributable_to_mha_funds | The report's proportional estimate of the units MHA money paid for (Exhibit 62, p. 71) |
| units_attributable_to_other_city_funds | Same, for other City funds (rental only) |
| units_attributable_to_non_city_funds | Same, for non-City funds |

## Known issues in the source

- **Low-rise cost shares:** the low-rise table prints soft- and hard-cost shares identical to the mid-rise table's. They don't match its own dollar figures; for example, the Medium-area 2019 hard cost is $255 of $426, or 60%, but the report prints 66%. The dollar figures add up to the totals and are kept as printed. check.py reports these as notes. The MHA fee shares are consistent.
- **Funding shares round:** shares by funding source can differ from the project totals by one unit because of the report's rounding.
- **Text versus table:** the report's text gives "roughly 724" MHA-attributable rental units, while its Exhibit 62 table gives 806. The table's figures match its stated combined total of 1,233, so these files use the table.
