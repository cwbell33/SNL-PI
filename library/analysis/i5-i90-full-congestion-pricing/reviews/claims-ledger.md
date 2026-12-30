# Claims ledger

One row per factual claim in this work. Any member can check a claim; you don't need to be the owner or a reviewer. Rows come from the `## Sources` table, added by `python tools/snl.py claims <folder>`; add rows by hand for claims in other files, such as notes or an estimate.

**To check a claim:**

1. Open the source yourself, at the page, table or field given.
2. Compare it with the claim. For numbers, check every digit.
3. Fill in your GitHub handle in "Checked by", the result, a short note saying where you found it, and the date (YYYY-MM-DD). Quote at most about 40 words.

**Results:**
- `supported`: the source says what the claim says.
- `partly`: some of it holds; say what doesn't.
- `unsupported`: the source doesn't say it.
- `unreachable`: you couldn't open the source; say why.

Anything other than `supported` goes back to the owner to fix the text or the source. Then the owner sets that row's "Checked by", "Result" and "Date" back to `TODO`, so someone checks it again.

A second check of the same claim is listed under "Other checks", below the table. A problem always stays on the claim's own row, so a later check can't clear it.

**Must check:**
- `key`: a claim in the bottom line or the key numbers. The owner marks these.
- `sample`: drawn at random when the claims review starts.

A claims review can pass only when every must-check claim is `supported`.

**Assistant pre-check:** an AI assistant may note where it thinks the source supports the claim, to help you find the place. It is not a check: open the source yourself. Assistants never fill "Checked by", "Result" or "Date".

## Claims

| ID | Claim | Where | Source | Page, table or field | Must check | Assistant pre-check | Checked by | Result | Note | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | Peak travel times in 2024, and how often each commute is slower than 36 mph by time of day | README.md, Sources row 1 | WSDOT Multimodal Mobility Dashboard, in our dataset [wsdot-corridor-performance-puget-sound](../../datasets/wsdot-corridor-performance-puget-sound/README.md) | travel_times.csv and severe_congestion.csv, 2024 | key |  | TODO | TODO |  | TODO |
| C2 | Driver preferences: price -0.878 per dollar, travel time -21.877, early -4.428 and late -5.924 per hour; ideal arrival times spread by 1.152 hours | README.md, Sources row 2 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Table A.2, appendix page 10 | key |  | TODO | TODO |  | TODO |
| C3 | Value of an hour's travel: mean $24.91, 5th and 95th percentiles $16.75 and $47.32, in 2019 | README.md, Sources row 3 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Page 3 |  |  | TODO | TODO |  | TODO |
| C4 | I-405's speed curve: jam speed 7.567 mph, free-flow 63.932 mph, critical density 26.194 | README.md, Sources row 4 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Equation 7; Table A.4, appendix page 12 |  |  | TODO | TODO |  | TODO |
| C5 | 46% to 55% of potential drivers use I-405; tolling some regular lanes raised $62 per driver per year and gained $16 net | README.md, Sources row 5 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Table 2, page 31 |  |  | TODO | TODO |  | TODO |
| C6 | Traffic on SR 520 fell about 36% when tolling began in December 2011; weekday rates in the first fiscal year ran from $1.60 to $3.50 (ten daytime periods averaging $2.59) | README.md, Sources row 6 | Stantec for WSDOT, SR 520 Bridge Traffic and Revenue Study, Fall 2025 Report, January 26, 2026: https://wsdot.wa.gov/sites/default/files/2026-11/Toll-SR520Bridge-TrafficRevenue-Study-2026.pdf | Section 2.3.1, page 2-3; Table 2-2, fiscal 2012 row | key |  | TODO | TODO |  | TODO |
| C7 | In Bangalore, delay rises in a straight line with traffic density, which keeps the gains from peak tolls small | README.md, Sources row 7 | Kreindler, "Peak-Hour Road Congestion Pricing", Econometrica 92(4), 2024 (read in the January 2022 draft: https://matthewturner.org/ec2410/readings/Kreindler_unp_2022.pdf) | Introduction; Figure 4 | key |  | TODO | TODO |  | TODO |
| C8 | Drivers choose departure times against a queue at a bottleneck | README.md, Sources row 8 | Vickrey, "Congestion Theory and Transport Investment", American Economic Review 59(2), 1969, 251-260 | TODO page (not opened by our agent; cited through Kreindler) |  |  | TODO | TODO |  | TODO |
| C9 | Consumer prices averaged 229.594 in 2012, 255.657 in 2019, 304.702 in 2023 and 313.689 in 2024 | README.md, Sources row 9 | US Bureau of Labor Statistics, CPI-U, series CPIAUCNS on FRED: https://fred.stlouisfed.org/series/CPIAUCNS | Mean of the 12 months |  |  | TODO | TODO |  | TODO |
| C10 | USDOT values an hour of personal travel at $19.40 (2023 dollars) | README.md, Sources row 10 | Our dataset [usdot-value-of-travel-time](../../datasets/usdot-value-of-travel-time/README.md) | Personal travel |  |  | TODO | TODO |  | TODO |
| C11 | Traffic by road with and without a toll, 7 to 8 a.m., if drivers change only their route | README.md, Sources row 11 | This analysis: rerouting.py, from the [road model](../../maps/puget-sound-commute-road-volumes/README.md) | rerouting.csv | key |  | TODO | TODO |  | TODO |
| C12 | One more peak-hour car trip adds about 15.5 minutes of delay for others | README.md, Sources row 12 | Our [commute mode-choice analysis](../puget-sound-commute-mode-choice/README.md) | commute_externality.csv, all car commuters |  |  | TODO | TODO |  | TODO |

## Sample

No sample drawn yet.
