# Data dictionary

Every table has the same last four columns:
- `document`: `report` (the feasibility assessment), `deck_2025_12` (the December 2025 presentation) or `deck_2025_08` (the August 2025 presentation).
- `printed_page`: the page or slide number printed on the document.
- `pdf_page`: the page in the PDF file, counting from 1. `check.py` searches this page.
- `check_text`: a short phrase from that page, which `check.py` looks for, ignoring spaces and line breaks.

Blank means the document does not give the figure.

## headway_limits.csv

| Column | Meaning |
| --- | --- |
| location | Where the limit applies |
| condition | Today's infrastructure, or what the forecast needs |
| min_combined_headway_min | Shortest time between trains of all lines together, minutes |
| max_trains_per_hour | 60 divided by that headway, in one direction |
| min_headway_per_line_min | With three lines sharing the section, each line's shortest headway, minutes |
| reason | What sets the limit, in the document's words where possible |

Quirk: the first row comes from the report's own summary of a 2013 memo. We have not seen that memo.

## service_plans.csv

| Column | Meaning |
| --- | --- |
| plan | The service plan |
| line | Line name |
| from_station, to_station | Ends of the line |
| downtown_tunnel | `existing`, `new` (the second tunnel) or `stub` (a separate Westlake–Ballard tunnel) |
| peak_headway_min, offpeak_headway_min | Minutes between trains |

Quirks:
- For the stub end, the report gives no headway for the 1 Line. The 6 minutes for the Ballard line is the headway its maintenance study assumed.
- The 5-minute peak in Table 2-2 of the Ballard Link Draft EIS differs from the 6 minutes here. We give the 6 minutes in Sound Transit's later documents.

## alternative_costs.csv

| Column | Meaning |
| --- | --- |
| alternative | 1A, 1B (interlining) or 2 (stub end) |
| component | A row of the cost table; `Total` is the table's total |
| low_billion_2025, high_billion_2025 | Billions of 2025 dollars, optimistic and pessimistic |

Quirks:
- The report gives no cost for alternative 1C, which it calls fatally flawed.
- The stub end's low components add to $17.5 billion against a printed total of $17.4 billion.

## parameters.csv

| Column | Meaning |
| --- | --- |
| item | Name |
| value | Number |
| unit | Unit and what it covers |
