# Data dictionary

`projects.csv`: the 36 projects in Attachment A (page 12 of the PDF) of the Washington State Housing Finance Commission's December 2025 cost report. These are low-income housing tax credit projects whose certified final costs reached the Commission between July 1, 2024 and June 30, 2025. Typed in from the report on 2026-12-08.

| Column | Meaning |
| --- | --- |
| year | State fiscal year of the cost certification (2025). Not the year built |
| project | Project name as printed |
| state_trust_fund | `yes` if the project had state Housing Trust Fund money |
| city, county | As printed |
| construction | `new`, or `acquisition/rehab` |
| total_units | All units, including any manager and market-rate units (page 5) |
| cost_per_unit | Dollars: total residential project cost, including land and reserves, divided by total units (page 6) |
| cost_per_residential_sq_ft | Dollars per residential square foot. The square footage **includes common areas and parking**, not commercial space (page 5) |
| population_served | As printed |

## Notes

- **check.py** reproduces the report's medians on pages 7 and 9. Small differences are rounding: Seattle new construction is $391,930.50 against a printed $391,931, and median units 104.5 against 105.
- **No missing values.**
- **Left out:** the report's cost breakdown, funding sources and earlier years.
- **Quirks:** cost per square foot varies widely ($233 to $1,228 in Seattle new construction), probably from how parking and common space are counted. Prefer per unit.
- **Not year of construction:** the report says projects that applied in 2018 and 2022 took a median 26 and 30 months to finish (page 4), so these costs were largely set a few years before certification.
- **No second source checked.** TODO compare with the Seattle Office of Housing's investment report.
