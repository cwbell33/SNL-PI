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
| C1 | Change in SR 520 and I-90 traffic from 5 to 10 a.m. after tolls began, and travel times before | README.md, Sources row 1 | WSDOT presentations, in our dataset [sr-520-tolling-before-after](../../datasets/sr-520-tolling-before-after/README.md) | quarter_hour_volumes.csv; five_minute_travel_times.csv | key |  | TODO | TODO |  | TODO |
| C2 | Peak travel times in 2024, and how often each commute is slower than 36 mph | README.md, Sources row 2 | WSDOT Multimodal Mobility Dashboard, in our dataset [wsdot-corridor-performance-puget-sound](../../datasets/wsdot-corridor-performance-puget-sound/README.md) | travel_times.csv and severe_congestion.csv, 2024 | key |  | TODO | TODO |  | TODO |
| C3 | Daily traffic on ten major roads in 2025 | README.md, Sources row 3 | WSDOT, in our dataset [wsdot-traffic-counts-puget-sound](../../datasets/wsdot-traffic-counts-puget-sound/README.md) | Annual average daily traffic, 2025 |  |  | TODO | TODO |  | TODO |
| C4 | The SR 520 bridge carries about 79,000 vehicles on an average weekday (fiscal 2025) | README.md, Sources row 4 | Stantec for WSDOT, SR 520 Bridge Traffic and Revenue Study, Fall 2025 Report, January 26, 2026: https://wsdot.wa.gov/sites/default/files/2026-11/Toll-SR520Bridge-TrafficRevenue-Study-2026.pdf | Section 3.2.1, page 3-2 |  |  | TODO | TODO |  | TODO |
| C5 | SR 520 weekday toll rates in 2012 ($1.60 to $3.50) and from July 2023 to August 2024 ($2.50 to $4.50) | README.md, Sources row 5 | Stantec for WSDOT, SR 520 Bridge Traffic and Revenue Study, Fall 2025 Report, January 26, 2026: https://wsdot.wa.gov/sites/default/files/2026-11/Toll-SR520Bridge-TrafficRevenue-Study-2026.pdf | Table 2-2 |  |  | TODO | TODO |  | TODO |
| C6 | SR 99 tunnel weekday morning tolls of $1.20 to $1.80 from July 2022 | README.md, Sources row 6 | Washington State Transportation Commission, WSR 22-07-078, amending WAC 468-270-073: https://lawfilesext.leg.wa.gov/Law/WSR/2022/07/22-07-078.htm | Table 7b |  |  | TODO | TODO |  | TODO |
| C7 | Driver preferences: price -0.878 per dollar, travel time -21.877, early -4.428 and late -5.924 per hour | README.md, Sources row 7 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Table A.2, appendix page 10 | key |  | TODO | TODO |  | TODO |
| C8 | Commuters between census tracts, 2024 | README.md, Sources row 8 | Census LODES, in our dataset [puget-sound-commute-flows-lodes](../../datasets/puget-sound-commute-flows-lodes/README.md) | 2024 flows |  |  | TODO | TODO |  | TODO |
| C9 | When commuters leave home, 2020 to 2024 | README.md, Sources row 9 | Census ACS table B08302, in our dataset [puget-sound-tract-departure-times](../../datasets/puget-sound-tract-departure-times/README.md) | B08302 by tract |  |  | TODO | TODO |  | TODO |
| C10 | Median household income by tract | README.md, Sources row 10 | Census ACS, in our dataset [puget-sound-tract-household-income-size](../../datasets/puget-sound-tract-household-income-size/README.md) | median_household_income |  |  | TODO | TODO |  | TODO |
| C11 | Who drives or takes transit, and how that shifts with driving time | README.md, Sources row 11 | Our [commute mode-choice analysis](../puget-sound-commute-mode-choice/README.md) | log_model_parameters.csv, ln_car_min |  |  | TODO | TODO |  | TODO |
| C12 | Tolls by time of day, and the earlier model's results | README.md, Sources row 12 | Our [analysis of pricing every lane](../i5-i90-full-congestion-pricing/README.md) | profiles.csv; Finding and What would change the answer | key |  | TODO | TODO |  | TODO |
| C13 | Consumer prices averaged 229.594 in 2012, 255.657 in 2019 and 313.689 in 2024 | README.md, Sources row 13 | US Bureau of Labor Statistics, CPI-U, series CPIAUCNS on FRED: https://fred.stlouisfed.org/series/CPIAUCNS | Mean of the 12 months |  |  | TODO | TODO |  | TODO |

## Sample

No sample drawn yet.
