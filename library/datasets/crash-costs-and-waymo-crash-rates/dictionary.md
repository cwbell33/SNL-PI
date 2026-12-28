# Data dictionary

## crash_costs.csv

| Column | Meaning |
| --- | --- |
| worst_injury | The worst injury in the crash, in the same groups as the [local crash counts](../puget-sound-crashes-by-severity/README.md) |
| dollars_per_crash_2024 | Medical care, lost work, property damage and lost quality of life for everyone in the crash |

## waymo_rates.csv

| Column | Meaning |
| --- | --- |
| source | IIHS (independent) or Waymo (the company) |
| place | City, or all |
| worst_injury | Which crashes are counted |
| waymo_crashes | Number of Waymo crashes counted |
| waymo_per_million_miles, human_per_million_miles | Times a vehicle was in such a crash, per million miles driven. Waymo's miles include empty ones |
| ratio | Waymo's rate as a share of people's. 0.19 means 81% lower |
| ratio_low, ratio_high | 95% confidence interval |
