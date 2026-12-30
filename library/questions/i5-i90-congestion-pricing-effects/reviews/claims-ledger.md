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
| C1 | Converting I-405's HOV lanes to toll lanes was worth $121 per potential driver per year and converting regular lanes $16, including toll revenue; the lowest income quarter got 33% and 46% of the gains | README.md, Sources row 1 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Page 4; Table 2, page 31 |  |  | TODO | TODO |  | TODO |
| C2 | I-405 with toll lanes scores $527 per driver per year, with all regular lanes $531 and with HOV lanes $406 | README.md, Sources row 2 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Table 2(a), page 31, net welfare row |  |  | TODO | TODO |  | TODO |
| C3 | The average I-405 driver would pay $24.91 to save an hour of travel time; the 5th and 95th percentiles are $16.75 and $47.32 | README.md, Sources row 3 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Pages 3 and 25 |  |  | TODO | TODO |  | TODO |
| C4 | The I-405 model covers southbound mornings, 5 to 11 a.m., in 2019; it holds potential drivers and the option of not using I-405 fixed; toll data came from WSDOT | README.md, Sources row 4 | Cook and Li, "Value Pricing or Lexus Lanes? The Distributional Effects of Dynamic Tolling", working paper, November 4, 2025: https://www.cody-cook.com/papers/dynamic_tolling.pdf | Sections 3, 6 and 7.1, including notes 41, 43 and 44 |  |  | TODO | TODO |  | TODO |
| C5 | In Bangalore, ideal peak tolls would bring a small cut in travel times and small gains, because of the shape of the congestion effect | README.md, Sources row 5 | Kreindler, "Peak-Hour Road Congestion Pricing", Econometrica 92(4), 2024, 1233-1268: https://doi.org/10.3982/ECTA18422 (abstract read in the January 2022 draft: https://matthewturner.org/ec2410/readings/Kreindler_unp_2022.pdf) | Abstract |  |  | TODO | TODO |  | TODO |
| C6 | A toll on some lanes can make all drivers better off before the revenue is used, in a model where extra traffic also reduces throughput | README.md, Sources row 6 | Hall, "Pareto improvements from Lexus Lanes", Journal of Public Economics 158, 2018, 113-125: https://doi.org/10.1016/j.jpubeco.2018.01.003 | Abstract |  |  | TODO | TODO |  | TODO |
| C7 | Tolls on half the lanes help all drivers, with gains up to $1,740 per road user per year | README.md, Sources row 7 | Hall, "Can Tolling Help Everyone?", Journal of the European Economic Association 19(1), 2021, 441-474: https://doi.org/10.1093/jeea/jvz082 | Abstract |  |  | TODO | TODO |  | TODO |
| C8 | On SR 167, a 10% higher toll cut use by 1.6%, and drivers mainly valued reliability over time savings | README.md, Sources row 8 | Brent and Gross, "Dynamic road pricing and the value of time and reliability", Journal of Regional Science 58(2), 2018, 330-349 (abstract read in the June 2017 working paper: https://www.danielbrent.com/assets/papers/brent_gross_dynamic_pricing_wp.pdf) | Abstract |  |  | TODO | TODO |  | TODO |
| C9 | Express lanes lowered welfare by $25.68 a year; the median value of time was $17.42 an hour | README.md, Sources row 9 | Mattia, "The Value of Time: Evidence from Traffic Congestion and Express Lanes", working paper: https://www.carloalberto.org/wp-content/uploads/2023/01/Mattia_JMP_VOT.pdf | Abstract |  |  | TODO | TODO |  | TODO |
| C10 | Three California highway bottlenecks showed no fall in capacity when queues formed, in contrast to most earlier studies | README.md, Sources row 10 | Anderson and Davis, "An empirical test of hypercongestion in highway bottlenecks", Journal of Public Economics 187, 2020, 104197: https://faculty.haas.berkeley.edu/ldavis/Anderson%20and%20Davis%20JPubec%202020.pdf | Abstract and introduction |  |  | TODO | TODO |  | TODO |
| C11 | In 2024 the I-5 carpool lanes held 45 mph for 26% to 58% of the peak hour and I-90's for 95% to 98%; travel times by lane; flow while congested | README.md, Sources row 11 | WSDOT Multimodal Mobility Dashboard, in our dataset [wsdot-corridor-performance-puget-sound](../../datasets/wsdot-corridor-performance-puget-sound/README.md) | hov_reliability.csv, travel_times.csv and flow_in_congestion.csv, 2024 |  |  | TODO | TODO |  | TODO |
| C12 | People carried on the I-90 floating bridge in the 2024 peaks: about 4,200 in the carpool lane and 10,400 in an average regular lane (read from the chart) | README.md, Sources row 12 | WSDOT, HOV person throughput: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/hov-performance-cps/throughput.htm | Yearly chart, corridor I-90 |  |  | TODO | TODO |  | TODO |
| C13 | About 30% of I-5 carpool lane users are violators, based on WSDOT observations | README.md, Sources row 13 | WSDOT, I-5 HOV Interim Report, June 2023: https://wsdot.wa.gov/sites/default/files/2023-06/I-5-HOV-Interim-Report-June2023.pdf | I-5 HOV Background Memo, page 11, Enforcement Challenges |  |  | TODO | TODO |  | TODO |
| C14 | Outside users will generally need an agreement for WSDOT's freeway detector files | README.md, Sources row 14 | WSDOT, Traffic Data Archive Folder Structure: https://data.wsdot.wa.gov/traffic/ | First paragraph |  |  | TODO | TODO |  | TODO |
| C15 | WSDOT's assessment is a revenue and feasibility screening of toll lanes | README.md, Sources row 15 | WSDOT, Statewide Strategic Long-Range Tolling Feasibility Assessment, October 1, 2026: https://wsdot.wa.gov/sites/default/files/2026-09/Tolling-Report-StatewideStrategicTollingFeasibilityAssessment-October2026.pdf | Pages 5 to 8 |  |  | TODO | TODO |  | TODO |

## Sample

No sample drawn yet.
