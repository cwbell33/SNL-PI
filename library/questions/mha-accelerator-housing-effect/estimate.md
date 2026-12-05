# First rough estimate (draft)

**Status, 2026-12-04.** Drafted by an AI agent (Claude Code) for cwbell33 to review. This is not a finding. Every input comes from a source in [literature.md](literature.md), with page numbers. Inputs we don't have yet are left as gaps, not guessed. It uses simple partial-equilibrium arithmetic, so read the caveats before quoting any number.

## Step 1. How big is the MHA fee compared with the price of a home?

The City's 2025 evaluation (BERK and Heartland) lists 2024 MHA fees per square foot of building, and their share of total development cost. Pages: low-rise p. 34, mid-rise p. 35, high-rise p. 36. These pages are inferred from the order of the file's contents; confirm against the PDF.

| Fee area | M tier | M1 tier | M2 tier |
| --- | --- | --- | --- |
| Low | $9.80 (2.0%) | $15.75 (3.2%) | $17.50 (3.5%) |
| Medium | $18.55 (3.2%) | $28.01 (4.9%) | $31.16 (5.4%) |
| High | $29.06 (4.8%) | $41.66 (6.9%) | $45.66 (7.6%) |

Percentages are the fee's share of total development cost for the City's example low-rise project. Mid-rise shares are similar, and the downtown high-rise example is 4%.

**Check against prices:** low-rise sale prices in 2024 were $516, $576 and $617 per square foot in the Low, Medium and High areas (p. 37). As a share of sale price, the fee is 1.9% (Low, M), 3.2% (Medium, M) and 7.4% (High, M2), close to its share of cost. So below, **the fee is about 2% to 7.6% of a home's price, and about 3% for a typical project in a Medium area.**

## Step 2. How much does construction respond to the fee?

Treat the fee as a cut in the price the builder receives. Then:

> % change in housing built ≈ supply elasticity × (fee's share of price) × (% change in fee)

Two supply elasticities from the bibliography bracket the answer:

- **0.3:** Baum-Snow and Han (2024), the U.S. neighborhood average for housing units.
- **0.88:** Saiz (2010), the Seattle-Bellevue-Everett metro figure (Table VI).

**The question's first answer: a 1% increase in MHA fees reduces housing built by roughly 0.01% to 0.03% for a typical Medium-area project.** Across all fee areas and tiers the range is 0.006% to 0.07%.

**For the Accelerator's reported cuts** (60% or 80%; TODO confirm in the bill text):

| Case | Price-equivalent change | More housing at 0.3 | More housing at 0.88 |
| --- | --- | --- | --- |
| 60% cut, Low area, M | 1.2% | +0.4% | +1.1% |
| 60% cut, Medium area, M | 1.9% | +0.6% | +1.7% |
| 60% cut, High area, M2 | 4.6% | +1.4% | +4.0% |
| 80% cut, Low area, M | 1.6% | +0.5% | +1.4% |
| 80% cut, Medium area, M | 2.6% | +0.8% | +2.3% |
| 80% cut, High area, M2 | 6.1% | +1.8% | +5.4% |

These are long-run responses, over roughly a decade, **if the cut were permanent**. See the caveats.

## Step 3. How much would rents change?

Mense (2025): a 1% increase in a year's new supply lowers average rents by about 0.19% in the short run.

- **Illustrative result:** if the Medium-area figures above (+0.6% to +2.3%) are read as the change in yearly new supply, rents would be **about 0.1% to 0.4% lower**.
- **That's probably an understatement.** Step 2 gives a change in the housing *stock*, while Mense measures the yearly *flow* of new homes. A given change in the stock is a larger percentage of the flow.
- **To fix the units:** TODO add Seattle's annual new housing as a share of its stock (Census, City permit data).
- **Range across studies:** Anenberg and Kung (2020) imply smaller effects; Auckland implies larger ones for large, sustained supply increases.

## Step 4. Total rent paid

Total rent effect ≈ rent change × number of renter households × average rent × 12.

TODO: Seattle renter households and median rent, from the Census American Community Survey (latest 1-year or 5-year table). Not filled in, so no total is given yet.

## Step 5. Compare with the affordable-housing money given up

- **Revenue:** the City budget office projects MHA payments at about $22 million a year (pp. 3, 66).
- **A rough ceiling on revenue lost:** a 60% to 80% cut on that base is about **$13 million to $18 million a year**. The cut applies only to qualifying projects, and any extra projects it brings would still pay the reduced fee.
- **Opponents' figure:** "more than $241 million" (news reports, unverified). TODO: find its source and method.
- **Affordable units per dollar:** TODO, from the City's Section 5 (pp. 62-70) and the Soltas (2024) method.

## Caveats (read before quoting any number)

1. **The cut is temporary.** The reported terms are two years to start construction, or vesting by the end of next year. Steps 2-3 use long-run elasticities for permanent changes. A temporary cut mostly moves projects earlier, and adds few new ones, unless it pushes marginal projects over the line.
2. **Projects may not clear the threshold in 2024.** The City's model shows returns far below what investors need, even without MHA. For example:
   - Low-rise, Medium area: 0% without MHA, versus −4% with the M fee (Exhibit 51, p. 62).
   - Mid-rise, Medium area: 4% versus 3% (Exhibit 52, p. 63).
   - Developers typically need 15% or more (p. 38).

   Even an 80% cut doesn't reach that in the 2024 model. The City says MHA fees caused only about −1 point of a −22 point fall in a townhome project's return from 2019 to 2024, while hard costs caused −28 (pp. 40-41). So **the near-term effect may be close to zero unless the market recovers during the window.** That's the City's "fees matter at the margins" point.
3. **Location versus total.** Krimmel and Wang found MHA mostly moved building to nearby non-MHA blocks rather than reducing it. A cut may partly move building back into MHA zones rather than add homes.
4. **The elasticities are not Seattle-in-2026 estimates.** Saiz is a long-run metro figure; Baum-Snow and Han is a national neighborhood average. Using the fee's share of cost as its share of price is an approximation.
5. **Government and consultant reports are context, not a model** (AGENTS.md). The City report supplies fee levels and prices (facts), not the elasticities.

## What would make this a finding

- **Confirm the bill:** cut sizes, eligibility and dates.
- **Fill the TODO data:** Seattle's construction-to-stock ratio, renter households and median rent.
- **Choose and justify** one elasticity, or present both.
- **Have a member check every input** against the source.
- **Send it to a skeptic reviewer.** The strongest counterarguments are caveats 2 and 3.
