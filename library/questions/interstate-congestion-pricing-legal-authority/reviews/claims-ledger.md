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
| C1 | Only the Legislature may authorize tolls on eligible toll facilities, unless it delegates that power; toll revenue must be spent on the facility where it was collected | README.md, Sources row 1 | RCW 47.56.820: https://app.leg.wa.gov/RCW/default.aspx?cite=47.56.820 | Subsections (1) and (2) |  |  | TODO | TODO |  | TODO |
| C2 | Eligible toll facilities are parts of the state highway system specifically identified by the Legislature | README.md, Sources row 2 | RCW 47.56.810: https://app.leg.wa.gov/RCW/default.aspx?cite=47.56.810 | Subsection (1) |  |  | TODO | TODO |  | TODO |
| C3 | The Transportation Commission sets toll rates, which may vary by time of day and traffic conditions | README.md, Sources row 3 | RCW 47.56.850: https://app.leg.wa.gov/RCW/default.aspx?cite=47.56.850 | Subsections (1) and (4) |  |  | TODO | TODO |  | TODO |
| C4 | State revenue intended for highway purposes must be used only for them; the listed purposes include roads, bridges and ferries | README.md, Sources row 4 | Washington State Constitution, Article II, section 40: https://leg.wa.gov/media/o3fg0ey1/washington-state-constitution.pdf | Article II, section 40 (page 32) |  |  | TODO | TODO |  | TODO |
| C5 | Express toll lanes are authorized on I-405 between Lynnwood and Tukwila | README.md, Sources row 5 | RCW 47.56.880: https://app.leg.wa.gov/RCW/default.aspx?cite=47.56.880 | Subsection (1) |  |  | TODO | TODO |  | TODO |
| C6 | A transportation benefit district may toll city streets and county roads, but a toll on a state route must first be authorized by the Legislature | README.md, Sources row 6 | RCW 36.73.040: https://app.leg.wa.gov/RCW/default.aspx?cite=36.73.040 | Subsection (3)(d) |  |  | TODO | TODO |  | TODO |
| C7 | A transportation benefit district's tolls need approval from a majority of its voters | README.md, Sources row 7 | RCW 36.73.065: https://app.leg.wa.gov/RCW/default.aspx?cite=36.73.065 | Subsection (1) |  |  | TODO | TODO |  | TODO |
| C8 | Highways built under the federal highway aid law must be free of tolls, apart from exceptions | README.md, Sources row 8 | 23 U.S.C. 301: https://www.law.cornell.edu/uscode/text/23/301 | Full section |  |  | TODO | TODO |  | TODO |
| C9 | The Congestion Relief Program allows interstate tolls as part of a funded project, in at most 10 urbanized areas of over 1 million people, with grants of at least $10 million, a federal share of at most 80%, and state authority to charge the toll; states, metropolitan planning organizations and cities may apply, and planning is eligible | README.md, Sources row 9 | 23 U.S.C. 129(d): https://www.law.cornell.edu/uscode/text/23/129 | Subsection (d), paragraphs (1), (4), (5) and (6) |  |  | TODO | TODO |  | TODO |
| C10 | Applications for the Congestion Relief Program close January 19, 2027; a construction-only request involving tolls needs toll authority before the grant money is received | README.md, Sources row 10 | Federal Highway Administration notice FHWA-CRPP-27-001, Amendment 2: https://simpler.grants.gov/opportunity/4753e9d8-19e6-4e98-b14f-57547c00bddf | Closing date on the listing; "Use of Tolling" in the Amendment 2 PDF |  |  | TODO | TODO |  | TODO |
| C11 | H.R. 8870 would end the Congestion Relief Program | README.md, Sources row 11 | International Bridge, Tunnel and Turnpike Association: https://www.ibtta.org/insights/iija-reauthorization-house-transportation-and-infrastructure-committee-bill-build-america | "Elimination of the Congestion Relief Program" |  |  | TODO | TODO |  | TODO |
| C12 | Federal highway programs were extended through March 19, 2027 | README.md, Sources row 12 | TheTrucker.com: https://www.thetrucker.com/trucking-news/the-nation/federal-surface-transportation-programs-extended-through-march-19 | Opening paragraphs |  |  | TODO | TODO |  | TODO |
| C13 | The Value Pricing Pilot Program may have up to 15 participating governments, and allows interstate tolls as part of a value pricing program | README.md, Sources row 13 | Public Law 102-240, section 1012(b), as amended, printed as a note to 23 U.S.C. 149: https://www.law.cornell.edu/uscode/text/23/149 | "Value Pricing Pilot Program" note, paragraphs (1) and (4) |  |  | TODO | TODO |  | TODO |
| C14 | New York City's program runs under a Value Pricing Pilot Program agreement; a federal district court ruled in March 2026 that ending it was unlawful and that the program can cover cordon pricing; other challenges were pending; Washington was among the states with active agreements as of May 2022 | README.md, Sources row 14 | Congressional Research Service IF12929, April 15, 2026: https://www.everycrsreport.com/reports/IF12929.html | "Value Pricing Pilot Program" and "Legal Issues" |  |  | TODO | TODO |  | TODO |
| C15 | A pilot program lets up to three states toll an interstate facility to pay for rebuilding it | README.md, Sources row 15 | Public Law 105-178, section 1216(b), as amended, printed as a note to 23 U.S.C. 129: https://www.law.cornell.edu/uscode/text/23/129 | "Interstate System Reconstruction and Rehabilitation Pilot Program" note, paragraphs (1) and (2) |  |  | TODO | TODO |  | TODO |
| C16 | HOV lanes may be opened to toll-paying vehicles if the operator shows the lane is not already degraded; degraded means failing to average 45 mph for 90% of the time in weekday peak hours over 180 days; fixes include raising the occupancy requirement | README.md, Sources row 16 | 23 U.S.C. 166: https://www.law.cornell.edu/uscode/text/23/166 | Subsections (b)(4), (c), (d)(1) and (d)(2) |  |  | TODO | TODO |  | TODO |
| C17 | The general tolling law lets interstate projects that add or rebuild lanes charge tolls only if the number of toll-free non-HOV lanes does not fall, and separately lists converting an HOV lane to a toll facility | README.md, Sources row 17 | 23 U.S.C. 129(a): https://www.law.cornell.edu/uscode/text/23/129 | Subsection (a)(1)(C), (G) and (H) |  |  | TODO | TODO |  | TODO |
| C18 | In 2024, seven of ten monitored HOV commutes missed the 45 mph, 90% standard, including I-5 in both directions between Seattle and Everett and between Seattle and Federal Way | README.md, Sources row 18 | WSDOT Multimodal Mobility Dashboard, HOV reliability: https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/hov-performance-cps/reliability.htm | 2024 results paragraph and list |  |  | TODO | TODO |  | TODO |
| C19 | WSDOT's assessment is a pre-planning screening, not a recommendation; no toll authorization exists for candidates not already tolled; converting existing lanes would need special federal approval | README.md, Sources row 19 | WSDOT, Statewide Strategic Long-Range Tolling Feasibility Assessment, October 1, 2026: https://wsdot.wa.gov/sites/default/files/2026-09/Tolling-Report-StatewideStrategicTollingFeasibilityAssessment-October2026.pdf | Page 7, ES.4; page 18, section 6 |  |  | TODO | TODO |  | TODO |
| C20 | Fiscal year 2035 revenue after operating costs: $8 to $77 million (I-5 Tukwila to Lynnwood, HOV lane) and $26 to $179 million (HOV lane plus one regular lane); cars with three or more people travel free in both | README.md, Sources row 20 | WSDOT, Statewide Strategic Long-Range Tolling Feasibility Assessment, October 1, 2026: https://wsdot.wa.gov/sites/default/files/2026-09/Tolling-Report-StatewideStrategicTollingFeasibilityAssessment-October2026.pdf | Pages 59 and 63 |  |  | TODO | TODO |  | TODO |
| C21 | Fiscal year 2035 revenue after operating costs: $1 to $24 million (I-90, I-5 to Issaquah) and $101 to $139 million (I-90 floating bridge, same toll all day); the Issaquah page describes both adding a lane and converting HOV lanes | README.md, Sources row 21 | WSDOT, Statewide Strategic Long-Range Tolling Feasibility Assessment, October 1, 2026: https://wsdot.wa.gov/sites/default/files/2026-09/Tolling-Report-StatewideStrategicTollingFeasibilityAssessment-October2026.pdf | Pages 57 and 29 |  |  | TODO | TODO |  | TODO |
| C22 | None of the 286 bills prefiled for 2027 had an official description about authorizing or banning tolls on I-5, I-90 or I-405 | README.md, Sources row 22 | Washington State Legislature web services: https://wslwebservices.leg.wa.gov/LegislationService.asmx | GetPreFiledLegislationInfo, then GetLegislation for each bill (LongDescription and LegalTitle) |  |  | TODO | TODO |  | TODO |

## Sample

No sample drawn yet.
