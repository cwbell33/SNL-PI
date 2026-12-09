# First rough estimate (draft)

**Status:** drafted by an AI agent (Claude Code) for cwbell33 to review; last updated 2026-12-08 (see "Changes" at the end). **This is not a finding.** Every input comes from a source in [literature.md](literature.md) or a cataloged dataset, with page numbers. Missing inputs are left as gaps, not guessed. It uses simple arithmetic that looks at housing alone and holds everything else fixed (a partial-equilibrium estimate), so read the caveats before quoting any number.

## Summary

- **If the cut were permanent,** a typical project's numbers point to about **0.6% to 2.3% more housing** over a decade, and average rents about **0.5% to 3.6% lower**, worth about **$33 million to $215 million a year** to Seattle renters (Steps 1-4). Treat this as a ceiling.
- **But the cut is temporary.** Research on temporary incentives says it would mostly bring projects forward rather than add them, followed by a lull (Step 6). The City's 2024 model also shows most projects falling short of the returns investors need even without the fee (caveat 2). So the lasting effect may be close to zero, though homes could arrive sooner.
- **On revenue,** projects already in the permit pipeline ("vested") owe about $173 million in MHA payments. Depending on how many would have been built anyway, the 80% cut means anything from **losing about $138 million to gaining about $35 million** (Step 5). Combining recent permit records with the supply elasticities of Step 2 gives a narrower figure: **a loss of about $20 million to $49 million, for about 60 to 700 more homes within two years** (a projection, not the City's list). New projects that move their applications into the window cost roughly **$9 to $10 million per 1,000 homes** on top (Step 6).
- **Cost against benefit for vested projects:** the extra homes would save Seattle renters about **$0.8 million to $16 million a year**, against a one-time loss of **$20 million to $49 million**. That repays itself in about **3 to 24 years**, if the homes are additional for that long and not just earlier (Step 7).
- **Different people benefit.** Lower rents reach all renters; MHA money funds income-restricted homes for lower-income households (Step 7).
- **The biggest unknowns:** how many vested projects would proceed anyway, how many homes the cut adds rather than moves earlier, and whether the market recovers during the window.

**Figure 1** shows how the steps connect, from the fee to rents, with the two qualifications: [figure-1-fee-to-rents.svg](figure-1-fee-to-rents.svg). Both figures are drawn by [figures.py](figures.py) from the cataloged datasets, so rerunning it after a data refresh updates them.

## Key numbers

| Figure | Value | Where it comes from | How sure |
| --- | --- | --- | --- |
| MHA fee as a share of a home's cost | About 3% for a typical Medium-area project; 2% to 7.6% across areas and tiers | City's 2025 evaluation, pp. 34-37; checked against the code (Step 1) | Fairly sure: the City's own 2024 figures |
| More housing if the cut were permanent | +0.6% to +2.3% over about a decade (typical Medium-area project) | Step 2: supply elasticities from Baum-Snow and Han (2024) and Saiz (2010) | Low. A ceiling for a temporary cut |
| Lower average rents if the cut were permanent | 0.5% to 3.6% | Step 3: Mense (2025) | Low |
| Total rent paid in Seattle | $6.0 billion a year ($5.8 to $6.3 billion, 90% range) | Census ACS 2025, table B25065 (Step 4) | High |
| Yearly rent savings if the cut were permanent | $33 million to $215 million | Steps 3-4 | Low. A ceiling |
| Homes in vested projects the 80% cut covers | 10,474 | Bill's fiscal note (Step 5) | High: the City's count |
| MHA payments those projects owe | About $173 million | Bill's fiscal note (Step 5) | High: the City's count |
| One-time revenue effect of the 80% cut | From −$138 million to +$35 million | Step 5 | Bounds; the truth lies between |
| Share of today's waiting homes likely to get a permit within two years, with no fee cut | 15% to 36% | Step 5; SDCI open permit data, past rates by size and age | Low: a projection, and not the City's list |
| Share proceeding with the cut (*w*), from supply elasticities | 16% to 43% | Step 5; vested.py | Low: elasticities built for decade-long, permanent changes |
| More vested homes permitted within two years because of the cut | About 60 to 700 | Step 5; vested.py | Low |
| Revenue effect of the 80% cut on vested projects | A loss of about $20 million to $49 million | Step 5; vested.py | Low |
| Revenue given up per extra home | About $67,000 to $340,000 | Step 5; vested.py | Low |
| Affordable homes those dollars equal | $138 million ≈ 440 to 1,700 homes; $35 million ≈ 110 to 440 | Step 5; City's 2025 evaluation | Low: two very different costs per home |
| Revenue cost of pulling new projects into the window | About $9 to $10 million per 1,000 homes | Step 6; fiscal note average of about $16,000 per home | The rate is fairly sure; how many homes would move is unknown |
| Homes in applications for new housing, 2025 | 4,205, against about 8,800 to 19,600 a year in 2012-2022 | SDCI open permit data (Step 6) | High: City records |

## Data used

Every dataset here is cataloged in `library/datasets/`, with a script to refresh it:

- [Seattle housing units permitted by year, 2012-2025](../../datasets/seattle-housing-permits-bps/README.md) (Census Building Permits Survey)
- [Seattle housing stock, tenure and rent, 2024-2025](../../datasets/seattle-acs-housing-profile/README.md) (Census ACS, tables DP04 and B25065)
- [Seattle MHA payment rates by zone and fee area](../../datasets/seattle-mha-residential-fee-rates/README.md) (SDCI, and the code's own tables)
- [Tables from the City's 2025 MHA evaluation](../../datasets/seattle-mha-evaluation-2025-tables/README.md) (fees, costs, prices, developer returns, affordable units)
- [Seattle new-housing building permits by month, 2012 onward](../../datasets/seattle-new-housing-permits-monthly-sdci/README.md) (SDCI open data; the baseline for Step 6, and the waiting-application rates in Step 5)
- [Washington tax-credit affordable project costs, fiscal year 2025](../../datasets/wa-lihtc-project-costs-fy2025/README.md) (state Housing Finance Commission; building costs in Step 5)

## Step 1. How big is the MHA fee compared with the price of a home?

**How the fee is set.** A project pays a fee for each square foot it builds. The rate depends on two things:
- **Its fee area.** Map A in the code divides the city into Low, Medium and High fee areas.
- **Its MHA tier,** shown by a suffix on the zone's name. When MHA began, the City allowed more building in many zones and labeled each by how big the change was. **(M)** is the mildest, roughly one more story, and covers 78% of the rezoned land. **(M1)** moved land up one zoning category (20%), and **(M2)** two or more (2%) (Krimmel and Wang, 2023, Furman Center copy pp. 7-8). Bigger changes pay higher rates.

The City's 2025 evaluation (BERK and Heartland) lists 2024 MHA fees per square foot of building, and their share of total development cost. Pages: low-rise p. 34, mid-rise p. 35, high-rise p. 36. These pages are inferred from the order of the file's contents; confirm against the PDF.

| Fee area | M tier | M1 tier | M2 tier |
| --- | --- | --- | --- |
| Low | $9.80 (2.0%) | $15.75 (3.2%) | $17.50 (3.5%) |
| Medium | $18.55 (3.2%) | $28.01 (4.9%) | $31.16 (5.4%) |
| High | $29.06 (4.8%) | $41.66 (6.9%) | $45.66 (7.6%) |

Each cell is the 2024 fee per square foot, with its share of the total cost of building the City's example low-rise project in brackets. Mid-rise shares are similar, and the downtown high-rise example is 4%.

**Checked against the code.** The code sets each fee in SMC 23.58C.040, Table B, and raises it every March 1 from 2024 by the rise in Seattle housing costs (the Consumer Price Index for shelter). Eight of these nine 2024 fees equal the code's amount times about 1.06, the March 2024 adjustment. Two small exceptions, neither of which changes the shares above (details and a re-check script in the [fee-rates dataset](../../datasets/seattle-mha-residential-fee-rates/README.md)):
- **Medium area, M tier:** the code as published says $17.25, which would give about $18.28 in 2024, not $18.55. The City's construction department and this evaluation both use $17.51. The share of cost would be 3.2% either way. TODO: ask SDCI which amount governs.
- **High area, M2 tier:** $45.66 is about $0.20 below the $45.86 the adjustment implies, probably rounding or a typo in the report. The share stays 7.6%.

**2026 rates.** The City's construction department lists the residential rates in effect from March 1, 2026, outside downtown. They're adjusted each March by inflation (SDCI, "Mandatory Housing Affordability (MHA) Program" page; see Sources):

| Fee area | M tier | M1 tier | M2 tier |
| --- | --- | --- | --- |
| Low | $10.78 | $17.33 | $19.26 |
| Medium | $20.41 | $30.81 | $34.28 |
| High | $31.97 | $45.83 | $50.46 |

That's about 10% above the 2024 figures; for example, Medium M is $20.41 against $18.55. There are no 2026 price or cost figures to set them against, so the shares below use the City's 2024 fees, costs and prices together, which keeps them consistent. If prices rose less than 10% since 2024, today's shares are slightly higher.

**Check against prices:** low-rise sale prices in 2024 were $516, $576 and $617 per square foot in the Low, Medium and High areas (p. 37). As a share of sale price, the fee is 1.9% (Low, M), 3.2% (Medium, M) and 7.4% (High, M2), close to its share of cost. So below, **the fee is about 2% to 7.6% of a home's price, and about 3% for a typical project in a Medium area.**

## Step 2. How much does construction respond to the fee?

Think of the fee as money taken off the price a builder gets for each home. Then:

> % change in housing built ≈ supply elasticity × (fee's share of price) × (% change in fee)

A *supply elasticity* says how strongly building responds to price: at 0.3, a 1% higher price for builders brings about 0.3% more homes over time. Two estimates from the bibliography bracket the answer:

- **0.3:** Baum-Snow and Han (2024), the U.S. neighborhood average for homes.
- **0.88:** Saiz (2010), the Seattle-Bellevue-Everett metro figure (Table VI).

**The question's first answer: a 1% increase in MHA fees reduces housing built by roughly 0.01% to 0.03% for a typical Medium-area project.** Across all fee areas and tiers the range is 0.006% to 0.07%. In plain terms: the fee is only about 3% of a home's price, so even a big change in the fee moves the price builders get, and so building, only a little.

**For the Accelerator's cuts**, confirmed in CB 121334, new SMC 23.58C.060: 80% for already-vested projects and 60% for new projects filed before January 1, 2028. Each row below turns the cut into the same thing as a higher price for the builder: cutting a fee worth 3.2% of the price by 60% is like raising that price by about 1.9%.

| Case | Like raising the builder's price by | More homes at 0.3 | More homes at 0.88 |
| --- | --- | --- | --- |
| 60% cut, Low area, M | 1.2% | +0.4% | +1.1% |
| 60% cut, Medium area, M | 1.9% | +0.6% | +1.7% |
| 60% cut, High area, M2 | 4.6% | +1.4% | +4.0% |
| 80% cut, Low area, M | 1.6% | +0.5% | +1.4% |
| 80% cut, Medium area, M | 2.6% | +0.8% | +2.3% |
| 80% cut, High area, M2 | 6.1% | +1.8% | +5.4% |

These are long-run responses, over roughly a decade, **if the cut were permanent**. Step 6 explains why a temporary cut adds less.

## Step 3. How much would rents change?

Mense (2025): a 1% increase in a year's new supply lowers average rents by about 0.19% in the short run. The paper measures it against the yearly *flow* of new homes, which is how it's used here (literature.md, entry 15).

**Converting between the two.** Step 2 gives a change in the housing *stock*, all the homes in the city, over about a decade. Mense measures the *flow*, the new homes finished each year, so the stock change must be turned into a flow change first.

- **How fast Seattle builds** (two independent Census sources agree):
  - *Building permits* (Census Building Permits Survey, annual place file for Seattle; see Sources; yearly counts in the [Seattle permits dataset](../../datasets/seattle-housing-permits-bps/README.md)): Seattle permitted about **8,100 homes a year from 2012 to 2025**, or 2.0% of its 408,579 homes. From 2023 to 2025 it averaged **5,200**, or 1.3%.
  - *Year built* (ACS 2025 1-year, DP04): 80,332 homes were built 2010-2019, about 8,000 a year. Another 28,988 were built 2020 or later, about 4,800 to 5,300 a year. This is self-reported and counts only buildings still standing.
  - So **1.2% to 2.0% of the stock a year.** Permits count homes authorized, not completed, so some may never be built.
- **The conversion:** over a decade Seattle adds about 12% to 20% of its stock, so a change in the stock is 5 to 8 times larger as a share of new construction.

> % change in yearly new supply ≈ % change in stock ÷ (10 × yearly build rate)

**Result, for a typical Medium-area project applied citywide:**
- A stock change of +0.6% to +2.3% means **2.9% to 18.8% more new homes a year** over the decade.
- With Mense's estimate, **average rents would be about 0.5% to 3.6% lower** than otherwise.
- Applying the High-area M2 fee share citywide would overstate the effect, because that tier covers only some areas.

**How much to trust this range:**
- Mense is a short-run estimate from Germany, applied here year by year.
- **It may understate the effect in Seattle.** Germany's new homes average 0.48% of the stock a year; Seattle's are 1.2% to 2.0%, 2.5 to 4 times as many. If rents respond to the number of homes added relative to all homes, a 1% rise in Seattle's yearly flow adds more homes than in Germany, and lowers rents more. The paper's own model also gives larger effects (0.44% for new owner-occupied homes, 0.79% for new rentals, against 0.19%). So the range above is more likely too low than too high. It isn't adjusted, because the paper doesn't say which reading transfers.
- It assumes the extra homes arrive evenly over the decade.
- Over the longer run, people moving in would dampen the effect.
- Anenberg and Kung (2020) imply smaller effects; Auckland implies larger ones for large, sustained supply increases.

## Step 4. Total rent paid

**Total rent paid in Seattle** = aggregate gross rent × 12 = $501,951,500 × 12 ≈ **$6.0 billion a year** (Census ACS 2025 1-year, table B25065). The Census margin of error is ±$21.3 million a month, so the true total is very likely (90% confidence) between $5.8 and $6.3 billion a year.

- **What it counts:** the monthly gross rent (rent plus utilities the renter pays) of all 220,273 ± 7,744 rented homes paying cash rent, added up.
- **Check:** divided by those homes, it gives an average of about $2,279 a month, above the $2,120 median, as expected when some rents are much higher than the rest.

**Rent savings, if the Step 3 range holds:** 0.5% to 3.6% of $6.0 billion is about **$33 million to $215 million a year** for Seattle renters as a whole.

## Step 5. The affordable-housing money given up

From the bill's fiscal note (Legistar attachment, Section 3d):

- **The vested cohort the 80% cut applies to:**
  - 144 applications (3,117 homes) were ready to issue (in SDCI's terms, ready except for payment of final permit fees), with about $49 million in potential MHA payments. After the cut, they would pay about $9.8 million.
  - 205 vested applications (7,357 homes) are in earlier review, with about $124 million in potential payments.
  - Together that's about **$173 million** in potential payments. At 20%, the City would collect about $35 million.
- **The revenue the City actually gives up depends on which projects would have been built anyway.**
  - For each project that would have gone ahead without the cut, the City loses 80% of its fee.
  - For each project the cut makes feasible, the City *gains* 20% of a fee it would otherwise never have collected, plus sales tax (the note estimates $7.8 million for the ready-to-issue cohort).
  - The fiscal note says it's "unknown how many of these projects would proceed." Some predate the pandemic and may be abandoned; others "may no longer be feasible, even with an MHA-R reduction."
- **Two simple bounds:**
  - *If every vested project would have been built anyway:* the City gives up about $138 million (80% of $173 million) and gains no extra homes. That is the opponents' case.
  - *If none would have been built without the cut:* the City gains about $35 million in fees it otherwise wouldn't collect, plus up to 10,474 homes. That is the supporters' case.
  - The truth lies between. The 2024 City model suggests few projects were feasible even without MHA (caveat 2), which points away from the first bound but doesn't show the cut is enough to reach the second.
- **A rough baseline from past waiting lists.** The City's permit data shows what happened to new-housing applications that were waiting for a permit on December 1 of past years ([dataset](../../datasets/seattle-new-housing-permits-monthly-sdci/README.md), `pipeline_outcomes.csv`). The share of waiting homes with a permit two years later:

  | Waiting on December 1 of | All new housing | Permits with 20 or more homes |
  | --- | --- | --- |
  | 2016-2018 | 75% to 82% | 73% to 82% |
  | 2019-2020 | 62% to 63% | 60% to 61% |
  | 2021 | 44% | 41% |
  | 2022-2024 | 20% to 27% | 16% to 24% |

  - **The formula.** Call the share that proceeds without the cut *a*, and with it *w*. The revenue effect is $173 million × (0.2 × *w* − *a*), assuming fees are spread like homes and ignoring sales tax.
  - **Age and size change the rate a lot.** For applications waiting December 2022-2024, across both size groups:

    | Time waiting since filing | Share with a permit two years later |
    | --- | --- |
    | Under 1 year | 12% to 64% |
    | 1 to 3 years | 16% to 30% |
    | 3 years or more | 6% to 23% |

  - **So the rates are weighted by what is waiting now.** On 2026-12-08, open applications held 20,747 homes: 1,759 filed within the year, 5,484 waiting 1 to 3 years and 13,504 waiting 3 years or more. Each size and age group gets the rate of the same group in December 2022, 2023 and 2024:

    | Rates of the group waiting in | Homes with a permit within two years | Share (*a*) |
    | --- | --- | --- |
    | December 2022 | about 7,400 | 36% |
    | December 2023 | about 4,600 | 22% |
    | December 2024 | about 3,800 | 18% |

    Applying the rates only to applications still open, rather than also to unexpired withdrawn ones as the past groups were counted, gives as low as 15%. The script is `project.py` in the [dataset](../../datasets/seattle-new-housing-permits-monthly-sdci/README.md).
  - **Estimating *w* from the supply elasticities.** Step 2's elasticities say how much more gets built when builders net more per home. Cutting a typical Medium-area fee by 80% is like a 2.6% higher price. With elasticities of 0.3 (Baum-Snow and Han) and 0.88 (Saiz), and Step 3's conversion from all homes to new construction, that is **3.8% to 18.8% more new construction**. So *w* = *a* × 1.038 to *a* × 1.188 (script: [vested.py](vested.py)).

    | Without the cut (*a*) | With the cut (*w*) | More homes within two years | City revenue effect |
    | --- | --- | --- | --- |
    | 15% | 15.6% to 17.8% | 60 to 295 | −$21 million to −$20 million |
    | 36% | 37.4% to 42.8% | 145 to 708 | −$49 million to −$47 million |

  - **Result:** the City **loses about $20 million to $49 million** and gets about **60 to 700 more homes**, or about $67,000 to $340,000 of MHA revenue given up per extra home. For comparison, MHA spends about $80,000 to $313,000 per income-restricted home (below), though those are a different kind of home. The answer depends far more on *a* than on the elasticity. Without the cut, *a* means about 1,600 to 3,700 of the 10,474 homes would get permits anyway.
  - **Breaking even would need *w* to be five times *a*,** which takes an elasticity of about 19 to 31, many times either study's. Without using elasticities at all (*w* anywhere from *a* to 100%), the range was a $49 million loss to a $9 million gain.
  - **Other fee areas change little.** With the lowest and highest fee shares, revenue stays between about −$50 million and −$18 million; extra homes range from about 40 to 1,700.
  - **How far to trust *w*.** The elasticities describe all housing responding over about a decade to a lasting price change. Here the change is temporary, with a deadline, for projects already planned. Research on temporary incentives says timing can respond much more strongly (Step 6), which would raise *w*. The City's model says most projects fall short even without the fee (caveat 2), which would hold *w* down. Baum-Snow and Han also find only about half of their response is new construction, which would lower the low end.
  - **It could fall outside that range.** We don't know the vested projects' ages. If they are mostly one age group, the rates by age above allow a loss of about $8 million to $88 million.
  - **Most of today's waiting homes are old, large projects.** Permits with 20 or more homes waiting 3 years or more are 60% of the total, and many may be abandoned.
  - **This projects past rates forward; it is not a model of the vested projects.** It covers all new housing, not only projects that owe MHA. The City's cohort has 3,117 homes ready to issue, but the public data showed only 1,583 with that status on 2026-12-07.
  - **It may be too low** for the vested projects: some applications counted as waiting were probably already abandoned, and some owners may have held back recently in hope of a cut.
  - **It may be too high:** a permit isn't a built home.
  - **It moves with the market.** At 2021's 44% (all new housing), the City would lose at least $41 million however many projects the cut brought in.
- **Ongoing revenue:** the 2027-2028 Proposed Budget projects about $20 million a year of MHA revenue through 2030 (fiscal note, Section 3d.d).
- **Opponents' figure:** "more than $241 million" appeared on news-aggregator sites in early December 2026. It isn't in the bill's fiscal note, the City's records, or the Urbanist's July 2026 coverage (checked 2026-12-05). Treat it as unverified, and use the fiscal note's $173 million unless its source turns up.
- **Affordable homes per MHA dollar.** The City's 2025 evaluation gives two very different answers:
  - **The design assumption (2016):** one affordable home per **$80,000** of MHA money, assuming it's paired with tax credits and no other public funds (p. 69, footnote 39).
  - **The evaluation's own estimate:** MHA's share of funding in the projects it supported equals about **829 homes** for $259 million awarded, or about **$313,000 per home** (Exhibit 62, p. 71). The report's text says "roughly 724 units," but its table says 806 rental plus 23 ownership. Only the table matches its stated total of 1,233 homes including on-site units, so this file uses the table.
  - The evaluation adds that "it is likely that many would have been built" without MHA money, because other funding exists (p. 71).
- **What a home costs to build, affordable against market-rate.**

  | | Affordable | Market-rate |
  | --- | --- | --- |
  | Basis | Certified final costs, 8 new Seattle tax-credit projects, fiscal year 2025 | City's 2024 model, mid-rise, Medium area |
  | Per square foot | $488 (median) | $623 |
  | Per home | $391,931 (median; $341,000 to $522,000) | about $505,000 at 810 sq ft (our illustration) |

  Sources: [state cost data](../../datasets/wa-lihtc-project-costs-fy2025/README.md) (Washington State Housing Finance Commission, PDF pp. 9, 12) and the City's evaluation, p. 35. The 810 square feet is the median size implied for the Seattle affordable projects.
  - **Affordable homes don't look more expensive to build, but this isn't like-for-like.** The affordable square footage includes parking and common areas (pp. 5-6); TODO confirm what the City's model counts. The affordable costs were mostly set a few years before 2024. Land deals, fees, reserves and unit mix can differ.
  - **For the lost revenue:** $20 million to $49 million would pay the whole cost of only about 50 to 125 affordable homes. It supports more because other money covers much of each project: statewide, local funds were 11% of the funding in these projects (p. 11).
  - **Reading of the City's $313,000:** if the evaluation split homes in proportion to funding, as it appears to, then $313,000 is close to the average full cost of a home in those projects. TODO confirm the method.
- **The revenue bounds in homes:**
  - The $138 million loss in the "all would have been built anyway" bound equals roughly **440 to 1,700** affordable homes not funded. The low end uses the evaluation's $313,000; the high end uses the $80,000 design assumption.
  - The $35 million gain in the opposite bound equals roughly **110 to 440** extra affordable homes funded.
  - These are proportional equivalents, not a count of buildings.
- **Cross-check on Step 2:** the 10,474 vested homes equal about 2.6% of Seattle's 408,579 homes. If every one were built because of the cut, that would be the most the vested category could add. It's the same order as Step 2's long-run range of 0.6% to 2.3% for a typical project.

## Step 6. A temporary cut: more homes, or earlier homes?

Steps 2-4 treat the cut as permanent, but the Accelerator ends: new projects must apply before January 1, 2028, and every project must pass its first foundation inspection, which shows construction has really started, by a deadline (within two years for vested projects, three years from application for new ones). This step asks what research on *temporary* incentives says about that. The studies are in [literature.md](literature.md), section F2. None measures a housing fee cut, so they show the direction, not the size.

**What the research says**

- **Theory: mostly a shift in timing.** House and Shapiro (2008) show that for long-lived investments, a temporary discount mainly moves projects that would have happened later into the discount window. Afterward, investment goes back to normal, and the shortfall is spread over many years rather than arriving as a sharp drop. Buildings last for decades, so this applies strongly. The authors also note that projects with long lead times, like buildings, respond more slowly.
- **Pull-forward is real.** The 2009 Cash for Clunkers program mostly moved car purchases a few months earlier: most of the extra sales were offset within 10 months (Mian and Sufi, 2012). The temporary first-time homebuyer credit pulled home purchases forward by several years, without an immediate reversal (Berger, Turner and Zwick, 2020).
- **A deadline raises the cost of waiting.** Seattle-area evidence shows landowners hold off building when waiting has value (Cunningham, 2007). A discount that expires makes waiting costlier, so it should speed up projects that are being held back.
- **A nearby deadline (context only).** Before Portland's inclusionary rules took effect in February 2017, about 19,000 homes were vested in under a year, which the city called "4-5 years' worth" of the apartments it needed. Eighteen months later, 8,294 of those homes were still in permitting (Portland Housing Bureau, 2018). A deadline can move filings far more than construction.

**What that means for the Accelerator**

1. **The two groups behave differently.**
   - *Vested projects* (10,474 homes, about two years of Seattle's 2023-2025 permitting): these are already planned. The 80% cut and two-year foundation deadline mostly decide whether stalled projects restart, and when. Projects that would have started anyway get a discount without adding homes. That's the range in Step 5.
   - *New projects* (60% cut for complete applications before January 1, 2028): the research predicts a rush of applications before the deadline and fewer for some years after. Mostly, homes would come earlier rather than in addition.
2. **Earlier homes still lower rents, but only for a while.** Homes that arrive sooner lower rents sooner, as in Step 3. But the lasting gain in the housing stock is much smaller than Step 2's 0.6% to 2.3%, which assumes a permanent cut. **Read Steps 2-4 as an upper bound for a temporary cut.** How much smaller isn't known.
3. **A revenue cost the fiscal note doesn't count.** A new project that moves its application from after the window into it pays 40% of the fee instead of 100%. The fiscal note's vested figures average about $16,000 of MHA payment per home ($49 million for 3,117 homes; $124 million for 7,357). At that rate, **every 1,000 homes pulled forward costs the City roughly $9 to $10 million.** How many would move is unknown. TODO.
4. **The foundation deadlines matter.** Portland shows vesting isn't building. The Accelerator ties the discount to a passed foundation inspection, which should limit discounts on projects that never start. The bill's yearly reports (June 2027-2030, Section 9) will show how many vested projects make it.

**What would measure it:** application counts in the months around January 1, 2028, and the share of vested projects that pass their foundation inspection in time. The baseline is cataloged: [Seattle new-housing building permits by month](../../datasets/seattle-new-housing-permits-monthly-sdci/README.md), from the City's open data. It shows how low the starting point is:
- Applications for new housing added 4,205 homes in 2025, against about 8,800 to 19,600 a year in 2012-2022.
- Large projects (20 or more homes) fell to 24 permits with 2,325 homes in 2025, and 8 permits with 903 homes in January-November 2026.
- So even a modest rush before the deadline would stand out. Rerun its script monthly to extend the series.

**Figure 2** shows the same series by year and project size: [figure-2-permit-applications.svg](figure-2-permit-applications.svg).

## Step 7. Putting it together (read with the caveats)

These figures do not settle the question:

- **Rent savings versus revenue:** under a *permanent* cut, the rent savings ($33-215 million a year, recurring) compare with a one-time revenue effect that ranges from a loss of about $138 million to a gain of about $35 million (Step 5), plus the cost of pulling new projects into the window (Step 6). Which end applies depends on how many vested projects would have been built anyway; recent permit records and the supply elasticities point to a loss of about $20 million to $49 million, as a rough guide (Step 5).
- **For the temporary cut actually proposed,** Step 6 and caveat 2 suggest the lasting savings are much smaller, possibly near zero, though earlier homes would lower rents for a while.
- **Different people benefit.** Rent savings are spread across all renters, while MHA revenue funds income-restricted homes for lower-income households.
- **The decision depends on both:** how likely the market is to recover during the window, and how the Council weighs broad savings against targeted help.

### Rent savings against lost revenue, vested projects only

Script: [vested.py](vested.py). The low case uses the low share without the cut (15%), the low elasticity and the weaker rent response; the high case uses the high ones.

| | Low case | High case |
| --- | --- | --- |
| Extra homes (Step 5) | about 60 | about 700 |
| Fall in average rents | 0.014% | 0.27% |
| **Rent savings, all Seattle renters, per year** | **$0.8 million** | **$16 million** |
| **MHA revenue lost, one time** | **$21 million** | **$47 million** |
| Years of savings to equal the loss | 24 | 3 |

**How long the savings last decides it.** Value of the savings today, discounted at 3% a year, divided by the revenue lost:

| The homes stay extra for | Low case | High case |
| --- | --- | --- |
| 5 years | 0.2 | 1.6 |
| 10 years | 0.4 | 3.0 |
| 30 years | 0.8 | 6.8 |

Above 1, rent savings exceed the revenue lost. At 7% the figures run from 0.2 to 4.3. The discount rates are illustrations, not taken from a source.

- **Rent response used:** a lasting 1% more homes lowers average rents 0.95% to 1.58%, which is Step 3's method (Mense's 0.19% spread over a decade of building).
- **Mense read literally gives more, for a short time:** treating the extra homes as a share of one year's building gives about $4 million to $83 million in each of the two years they arrive. The study doesn't say how long that lasts, so it isn't used above.
- **Anenberg and Kung (2020) would give less:** they find rents barely respond to supply.
- **Not counted: the income-restricted homes the lost money would fund,** about 65 to 600 of them. If every one were additional, the net change in homes would run from about 200 fewer to 550 more, and the rent savings could vanish or reverse in the low case. The City says many would likely be built anyway (p. 71). Their tenants' below-market rents aren't counted either.
- **Not counted:** sales tax on extra construction (small), and the 60% cut for new projects.
- **This compares money moving between groups,** not the full gain to society. Lower rents come largely out of landlords' income; MHA payments come out of developers' budgets.

### Weighing a rent dollar against an affordable home

A dollar of lower rent is mostly money moving from landlords to renters of all incomes. An affordable home moves it to a lower-income household. How much more that counts is a **values choice**, so this shows the break-even rather than choosing.

**If every dollar counts the same,** lower rent largely cancels out: landlords lose what renters gain. The real gain is from homes the fee was blocking, roughly **$0.6 million to $7 million, once**. This is our approximation: 60 to 700 homes, each worth about 60% of the average fee of $16,500 more than it costs to build.

**Break-even:** what each affordable home would need to save its tenant, a month, to match the yearly rent savings above. The number of homes is what the lost revenue would support (script: [vested.py](vested.py)).

| Rent case | Affordable homes supported | Tenant's dollar counts the same | Tenant's dollar counts 2.4 times |
| --- | --- | --- | --- |
| Low | 260 | $270 | $120 |
| Low | 65 | $1,070 | $450 |
| High | 600 | $2,320 | $980 |
| High | 150 | $9,080 | $3,820 |

- **The 2.4** is the UK Treasury's weighting formula, (typical income ÷ group income) to the power 1.25 (Green Book 2026, chapter 7), with the affordable tenant assumed to earn **half** what a typical renter does. TODO: source both incomes. The Green Book compares equivalised incomes against the national median, so this is an adaptation.
- **Reading it:** in the low case the affordable homes very likely do more good. In the high case they can if the money supports many homes; if it supports only 150, the saving needed exceeds Seattle's median rent of $2,120.
- **Assumes both benefits last equally long.** Affordable rents are restricted for a long period, while extra market homes may only arrive early.
- **Ignores:** whether the affordable homes would exist anyway (the City says many likely would), their own effect on other rents, and that people often value a particular home below the same amount in cash.
- **A fuller method to apply next:** the marginal value of public funds, which divides what beneficiaries would pay for a policy by its net cost to government (Hendren and Sprung-Keyser, 2020; [literature.md](literature.md), entry 24). TODO.

## Caveats (read before quoting any number)

1. **The cut is temporary.** Steps 2-4 use long-run elasticities for permanent changes. A temporary cut mostly moves projects earlier, and adds few new ones, unless it pushes marginal projects over the line. Step 6 sets out the research.
2. **Projects may not clear the threshold in 2024.** The City's model shows returns far below what investors need, even without MHA. For example:
   - Low-rise, Medium area: 0% without MHA, versus −4% with the M fee (Exhibit 51, p. 62).
   - Mid-rise, Medium area: 4% versus 3% (Exhibit 52, p. 63).
   - Developers typically need 15% or more (p. 38).

   Even an 80% cut doesn't reach that in the 2024 model. The City says MHA fees caused only about −1 point of a −22 point fall in a townhome project's return from 2019 to 2024, while construction costs ("hard costs") caused −28 (pp. 40-41). So **the near-term effect may be close to zero unless the market recovers during the window.** That's the City's "fees matter at the margins" point.
3. **Location versus total.** Krimmel and Wang found MHA mostly moved building to nearby non-MHA blocks rather than reducing it. A cut may partly move building back into MHA zones rather than add homes.
4. **The elasticities are not Seattle-in-2026 estimates.** Saiz is a long-run figure for the whole metro area; Baum-Snow and Han is an average across U.S. neighborhoods. Using the fee's share of cost as its share of price is an approximation.
5. **Government and consultant reports are context, not a model** (AGENTS.md). The City report supplies fee levels and prices (facts), not the elasticities.

## What would make this a finding

- **Get the City's list** of the 349 vested applications, to match them to past waiting applications by age and status (Step 5).
- **Track the bill:** terms confirmed on 2026-12-05. Watch for amendments and the committee vote date.
- **Choose and justify** one elasticity, or present both.
- **Size the timing shift** in Step 6: how many homes move earlier versus how many are added.
- **Have a member check every input** against the source.
- **Send it to a skeptic reviewer.** The strongest counterarguments are caveats 2 and 3.

## Changes

Dated record of what changed and why, newest first.

- **2026-12-08, weighing who gains:** added to Step 7 a break-even between rent savings and affordable homes. No earlier figures changed.
- **2026-12-08, building costs:** added to Step 5 what affordable and market-rate homes cost to build, with a new state dataset. No earlier figures changed.
- **2026-12-08, cost-benefit:** added to Step 7 the rent savings from the extra vested homes against the MHA revenue lost (vested.py). No earlier figures changed.
- **2026-12-08, *w* from supply elasticities:** estimated the share proceeding with the cut (vested.py). The narrower revenue figure is now a loss of $20 million to $49 million; the small possible gain relied on letting *w* run to 100%. Outer bounds unchanged.
- **2026-12-08, weighted by today's applications:** the narrower revenue range is now −$49 million to +$9 million (past rates by size and age, applied to the applications waiting on 2026-12-08). It replaces −$37 million to +$7 million, which used one pooled rate. Outer bounds unchanged.
- **2026-12-08, baseline by age:** added to Step 5 the same shares split by time since filing. The −$37 million to +$7 million range holds only if the vested projects look like the whole waiting list.
- **2026-12-08, baseline for vested projects:** added to Step 5 how often waiting new-housing applications got a permit within two years, from SDCI open data. The outer revenue bounds are unchanged; the narrower range is new.
- **2026-12-07, Mense full text:** read the full paper. It confirms the 0.19% is per 1% of the yearly flow, as used in Step 3. Added a caveat to Step 3 that the rent range may understate the effect in Seattle. No figures changed.
- **2026-12-07, figures and plain language:** added Figures 1 and 2 (drawn by figures.py), explained fee areas, MHA tiers and other terms in plain words, and used "homes" throughout. No figures changed.
- **2026-12-07, restructure:** added the Summary and Key numbers sections, and moved the comparison to the end as Step 7 (it was Step 4b, before the steps it compares). No figures changed.
- **2026-12-07, temporary cut:** added Step 6, with research on temporary incentives and deadlines (literature.md, section F2), and the Seattle permit baseline dataset. Steps 2-4 are now labeled a ceiling for a temporary cut.
- **2026-12-07, fees checked against the code:** compared the City evaluation's 2024 fees with SMC 23.58C.040, Table B (Step 1). One open discrepancy (Medium area, M tier: $17.25 in the code, $17.51 at SDCI) doesn't change the estimate.
- **2026-12-07, total rent:** Step 4 now uses Census table B25065 (aggregate gross rent), $6.0 billion a year. The earlier draft multiplied rented homes by the *median* rent ($5.6 billion), because the table couldn't be retrieved on 2026-12-05; the actual total is about 7.5% higher. The rent savings range moved from $31-200 million to $33-215 million a year.
- **2026-12-04 to 2026-12-05, first drafts:**
  - Step 5 switched to the bill's fiscal note, replacing a rough first ceiling of $13-18 million a year in lost revenue.
  - The build rate in Step 3 was confirmed with Census permit data.
  - The bill's terms were confirmed against the full text of CB 121334.
  - Added the 2026 fee rates and affordable homes per dollar.
