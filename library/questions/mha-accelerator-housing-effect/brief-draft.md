# Seattle's MHA Accelerator: what a temporary fee cut would and wouldn't do

**Draft, not released.** Written by an AI agent (Claude Code) on 2026-12-08 for cwbell33 to rewrite and own. No person has checked the numbers, and this isn't a position of the institute. Details and method: [estimate.md](estimate.md).

Council Bill 121334, Housing, Arts, and Civil Rights Committee. TODO: next committee date (news reports say 2026-12-17; no official agenda lists it).

## Recommendation

TODO: the owner writes this. Points the evidence supports:

- **Neither side's headline is likely.** The 80% cut for vested projects costs money and adds some homes, but far less of either than the extremes.
- **Get the City's list before voting:** the permit numbers of the 349 vested applications would show how old they are and how many have stalled.
- **Measure it as it runs,** using the bill's yearly reports (June 2027-2030, Section 9).

## Mission goal

Housing: more homes, sooner, at lower rents. The question is whether a temporary cut in Mandatory Housing Affordability (MHA) fees builds enough to be worth the affordable-housing money it gives up.

## What the bill does

- **Vested projects** (already in the permit pipeline) pay 20% of the normal fee.
- **New projects** filed before January 1, 2028 pay 40%, with rules on unit mix and location.
- **Both must pass a foundation inspection on time,** or pay the full fee.

## Evidence

**1. The fee is small next to a home's price:** about 3% for a typical project. Even a *permanent* cut would add only about 0.6% to 2.3% more homes over a decade and lower rents 0.5% to 3.6% ($33 million to $215 million a year). Treat that as a ceiling.

**2. This cut is temporary, so it mostly moves projects earlier.** Research on temporary incentives finds a rush, then a lull. New projects that move into the window cost the City about $9 to $10 million per 1,000 homes.

**3. Most projects don't pencil out even without the fee.** In the City's 2024 model, returns without MHA were 0% to 4% in Medium-area examples, against the 15% or more developers need.

**4. For vested projects, the City likely loses $20 million to $49 million and gets 60 to 700 more homes within two years.** They owe $173 million in fees.

- **Without the cut,** about 15% to 36% would get permits anyway, judging by what happened to similar applications.
- **With the cut,** standard estimates of how building responds to price raise that only to about 16% to 43%.
- **The outer limits** are a $138 million loss (all would have been built anyway) and a $35 million gain (none would).

This uses all new housing, not the City's list. Newer or older projects could fall outside the range, and a market recovery would raise the loss.

**5. Rent savings could repay that, but only if the homes are truly extra.** The added homes would save renters about $0.8 million to $16 million a year, taking 3 to 24 years to equal the loss. If they are only built earlier, the savings stop sooner. Lower rents reach all renters; MHA money serves lower-income households.

**6. The lost money matters for affordable homes.** A new one in Seattle costs about $392,000 to build (a market-rate home of the same size: about $505,000, measured differently). With other funding covering much of the cost, $20 million to $49 million could support about 65 to 600 affordable homes. Point 5 doesn't count them.

**7. Building has slowed sharply:** about 5,200 homes permitted a year in 2023-2025, against 9,600 in 2015-2022. Peer cities slowed too.

## Strongest counterargument

TODO: the owner picks one.

- **Against the cut:** about 1,600 to 3,700 vested homes would likely be permitted anyway and still get the discount. A study of Seattle (Krimmel and Wang, 2023) found MHA shifted building between blocks rather than reducing it overall.
- **For the cut:** 2025 had the fewest homes permitted since at least 2012. A stalled project pays no fee at all, and the foundation deadlines limit discounts to projects that actually start.

## Limits

- **Rough arithmetic, not a Seattle study.** It borrows estimates from other places and times, including German rents.
- **The response to the cut is the weakest step.** The estimates describe decade-long reactions to lasting price changes, not a temporary cut with a deadline.
- **Still unmeasured:** how many vested projects would proceed anyway, and how many homes are added rather than moved earlier.

## Corrections

None. This is a first draft.

## Disclosure

The owner, cwbell33, testified in support of the Housing Accelerator at the 2026-12-03 public hearing, arguing that MHA fees do little if projects are not built and are one of several factors that raise housing costs.

## Sources

<!-- Every number above is in estimate.md, with the page, table or field. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| About 15% to 36% of homes in today's waiting applications would get a permit within two years, at past rates by size and age; above 70% of waiting homes did in 2016-2018 | City of Seattle open data, Building Permits (SDCI), https://data.seattle.gov/d/76t5-zqzr; library/datasets/seattle-new-housing-permits-monthly-sdci | project.py output; pipeline_current.csv and pipeline_outcomes.csv | 2026-12-08 | TODO |
| With the cut, 16% to 43% would proceed; the City loses about $20 million to $49 million for about 60 to 700 more homes | Our calculation from the rows above and below: vested.py; Baum-Snow and Han (2024); Saiz (2010); fiscal note | vested.py output | 2026-12-08 | TODO |
| For vested projects, rent savings of about $0.8 million to $16 million a year, taking 3 to 24 years to equal the revenue lost | Our calculation: vested.py; Mense (2025); ACS 2025 B25065 and DP04; fiscal note | vested.py output | 2026-12-08 | TODO |
| Median cost of $391,931 a unit for eight new tax-credit projects in Seattle; about $505,000 for a market-rate home of the same size (our illustration from $623 a square foot) | Washington State Housing Finance Commission cost report, December 2025: https://wshfc.org/sites/default/files/2026-04/20251219BlacklineWSHFCCostDataReportFY2024-25.pdf; BERK Consulting and Heartland (2025); library/datasets/wa-lihtc-project-costs-fy2025 | State report PDF pp. 9, 12; City evaluation p. 35 | 2026-12-08 | TODO |
| Terms of the fee reduction: 20% or 40% of the normal fee, eligibility and foundation deadline | CB 121334, full text, new Section 23.58C.060 (Legistar attachment "Full Text: CB 121334") | Section 6, subsections A-C | TODO | TODO |
| Vested projects: 3,117 ready-to-issue homes ($49 million) and 7,357 in earlier review ($124 million); yearly reports June 2027-2030 | CB 121334 Summary and Fiscal Note (Legistar attachment); CB 121334 full text | Fiscal note Section 3d.a; bill Section 9 | TODO | TODO |
| MHA fee is about 3% of cost for a typical Medium-area project, 2% to 7.6% across areas and tiers | BERK Consulting and Heartland (2025). Seattle MHA Five Year Evaluation. https://seattle.gov/documents/Departments/OPCD/SeattlePlan/MHA5YearEvaluationBERK2025.pdf | pp. 34-37 | TODO | TODO |
| 2024 returns without MHA: 0% (Medium low-rise), 4% (Medium mid-rise); developers need 15% or more | Same report | Exhibit 51, p. 62; Exhibit 52, p. 63; p. 38 | TODO | TODO |
| $313,000 or $80,000 of MHA money per affordable home, so $20 million to $49 million is about 65 to 600 homes | Same report | Exhibit 62, p. 71; p. 69, footnote 39 | TODO | TODO |
| Seattle production slowed in line with 13 peer cities | Same report | pp. 1-2 | TODO | TODO |
| Supply elasticities of 0.3 (U.S. neighborhoods) and 0.88 (Seattle metro) | Baum-Snow, N. and Han, L. (2024), Journal of Political Economy 132(6); Saiz, A. (2010), Quarterly Journal of Economics 125(3) | See literature.md, entries 10 and 11 | TODO | TODO |
| 1% more new supply a year lowers average rents about 0.19% | Mense, A. (2025), Journal of Political Economy Macroeconomics 3(1). https://researchonline.lse.ac.uk/id/eprint/127192 | See literature.md, entry 15 | TODO | TODO |
| Seattle renters pay about $6.0 billion a year in gross rent | U.S. Census Bureau, ACS 2025 1-year, table B25065, Seattle city; library/datasets/seattle-acs-housing-profile | B25065_001E | 2026-12-07 | TODO |
| Temporary incentives mostly move activity earlier | House and Shapiro (2008); Mian, A. and Sufi, A. (2012), QJE 127(3); Berger, Turner and Zwick (2020), Journal of Finance 75(1) | See literature.md, entries 19-21 | TODO | TODO |
| No overall decline in Seattle housing production after MHA; building shifted away from MHA blocks | Krimmel, J. and Wang, B. (2023), Cityscape 25(2). https://furmancenter.org/files/publications/Upzoning_with_Strings_Attached_508.pdf | Furman Center copy pp. 5, 13, 14, 18 | TODO | TODO |
| Seattle permitted about 5,200 homes a year in 2023-2025 and about 9,600 in 2015-2022; 4,366 in 2025, the fewest of 2012-2025 | U.S. Census Bureau, Building Permits Survey, annual place files; library/datasets/seattle-housing-permits-bps | Row "Seattle", units columns | TODO | TODO |
| The committee held a public hearing on 2026-12-03, where the owner testified | Seattle Channel video, Housing, Arts, and Civil Rights Committee, 2026-12-03: https://www.seattlechannel.org/mayor-and-council/city-council/2026-2027-housing-arts-and-civil-rights?videoid=x192719 | TODO timestamp | TODO | TODO |
