# Data dictionary: mha_payment_rates.csv

Seattle's Mandatory Housing Affordability (MHA) payment-option rates, in dollars per square foot, as listed on the Seattle Department of Construction and Inspections MHA program page. Long format: one row per program, area group, zone or tier, and rate column.

| Column | Meaning |
| --- | --- |
| program | MHA-R (residential and live-work, SMC 23.58C) or MHA-C (commercial, SMC 23.58B) |
| area_group | "Zones listed by name" for zones the page lists individually (mostly downtown and South Lake Union), or the fee area: Low, Medium or High |
| zone_or_tier | The zone name (for example "DMC-145"), or, within a fee area, the MHA suffix tier: (M), (M1) or (M2) |
| rate_set | The column on the page: "Codified in 2023" (the rate in the code) or a year such as "2026" (the inflation-adjusted rate in effect from March 1 of that year) |
| dollars_per_sq_ft | The payment rate, in dollars per square foot; blank where the page shows N/A |
| as_shown | The value exactly as printed on the page |

# Data dictionary: smc_payment_amounts.csv

The residential (MHA-R) payment amounts as written in the Seattle Municipal Code, SMC 23.58C.040, before the yearly inflation adjustment. Copied from Municode's version dated Nov 30, 2026. One row per zone or fee-area tier.

| Column | Meaning |
| --- | --- |
| table | A (downtown, South Lake Union, SM-U 85 and SM-NG zones, listed by name) or B (everywhere else, by fee area and suffix tier) |
| area_group | "Zones listed by name" for Table A; Low, Medium or High fee area for Table B |
| zone_or_tier | The zone name as the code writes it, or the suffix tier: (M), (M1) or (M2) |
| dollars_per_sq_ft | The payment calculation amount, in dollars per square foot; blank where the code says "Not applicable" |
| as_shown | The value exactly as printed in the code |

`check_smc.py` re-checks this copy and compares it with `mha_payment_rates.csv`.

# Notes on both files

- The rate that applies to a project depends on the date it vested (SMC 23.76.026), its zone and suffix, and its fee area (Map A for SMC 23.58C.050).
- Rates adjust each March 1, starting in 2024, by the prior year's change in the Consumer Price Index for shelter in Seattle-Tacoma-Bellevue (SMC 23.58C.040.A.2). Re-run fetch.py after March 1 to add the new year's column.
- The two files disagree on seven residential amounts; see "Checked against the code itself" in README.md.
- The MHA-R fee-area rows are the ones used in the MHA Accelerator estimate. In 2026, Medium-area (M) zones pay $20.41 per square foot.
- Under CB 121334, eligible projects would pay 20% or 40% of these rates. That's not reflected here; this is the standard schedule.
