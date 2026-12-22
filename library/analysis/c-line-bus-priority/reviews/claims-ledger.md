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
| C1 | Minutes lost, costs of each fix, rider hours from the model | README.md, Sources row 1 | [puget-sound-bus-route-market-share](../puget-sound-bus-route-market-share/README.md) | cline_stretches.csv; cline_costs.csv; cline_package.csv |  |  | TODO | TODO |  | TODO |
| C2 | Riders on board by stop, 2026 | README.md, Sources row 2 | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) | departingLoad, tripBoardings, period 261 |  |  | TODO | TODO |  | TODO |
| C3 | Rainier Ave S cost and time savings; candidate corridors | README.md, Sources row 3 | Seattle Department of Transportation memo to the Mayor on Executive Order 2026-01, 17 April 2026, https://publicola.com/wp-content/uploads/2026/04/EO-Denny-Implementation-Memo-04_17_2026_Final.pdf | Appendix C |  |  | TODO | TODO |  | TODO |
| C4 | Denny Way bus lane results | README.md, Sources row 4 | Seattle Department of Transportation, 9 December 2026, https://sdotblog.seattle.gov/2026/12/09/denny-way-bus-lane-travel-data/ | Travel times |  |  | TODO | TODO |  | TODO |
| C5 | West Seattle Link due to open in 2035, not 2032 | README.md, Sources row 5 | Sound Transit, 13 August 2026, https://content.govdelivery.com/accounts/WASOUND/bulletins/424e15a | Opening date |  |  | TODO | TODO |  | TODO |
| C6 | West Seattle bus routes not changed until Ballard Link opens in 2039 | README.md, Sources row 6 | Seattle Transit Blog, 17 December 2024, https://seattletransitblog.com/2024/12/17/ridership-patterns-for-rapidride-h-line/ | July 2024 town hall |  |  | TODO | TODO |  | TODO |
| C7 | Ramp and exit lane lengths | README.md, Sources row 7 | OpenStreetMap contributors (ODbL), https://www.openstreetmap.org | ramp_sketch.py in the market share analysis |  |  | TODO | TODO |  | TODO |
| C8 | Optimal strategies assignment | README.md, Sources row 8 | Spiess and Florian (1989), https://doi.org/10.1016/0191-2615(89)90034-9 | TODO page (paper not opened) |  |  | TODO | TODO |  | TODO |
| C9 | 3rd Ave has boarding through all doors | README.md, Sources row 8 | TODO: from a search summary, not opened | TODO |  |  | TODO | TODO |  | TODO |

## Sample

No sample drawn yet.
