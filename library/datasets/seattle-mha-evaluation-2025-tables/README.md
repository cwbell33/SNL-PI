---
title: MHA example-project costs, fees, prices, developer returns and affordable units, from the City's 2025 evaluation
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: city
license: Public law or public record (figures from the City of Seattle's 2025 MHA evaluation, prepared for the City by BERK; cited facts, with pages in the data dictionary)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-04
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

Three tables from the City of Seattle's March 2025 evaluation of Mandatory Housing Affordability, by BERK Consulting and Heartland:

- **Costs, fees and prices** per square foot for the report's example low-rise, mid-rise and high-rise projects, by MHA fee area, for 2019 and 2024 (pp. 34-37). In 2024, a Medium-area (M) fee was $18.55, or 3.2% of total development cost.
- **Developer returns** (modeled internal rate of return) with and without MHA, and for paying versus building on site (Exhibits 51-53).
- **Affordable units** in projects funded with MHA money by award year, 2017-2023, with the report's estimate of how many MHA money paid for (Exhibits 59 and 62).

**How it was made:** the report is a PDF, so the tables were transcribed by hand. Every value was matched, in order, against text extracted from the PDF on 2026-12-04 and 2026-12-05. `python library/datasets/seattle-mha-evaluation-2025-tables/check.py` re-checks the tables' internal consistency and lists known errors in the report itself (see dictionary.md). The PDF isn't stored here; get it from the City at the link below.

**Context only:** this is a consultant report for the City, so per AGENTS.md it gives context and cannot be the basis for a transferred model. The fee levels and prices are factual inputs; the developer returns are the consultants' modeling.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md) (fee shares in estimate.md, Step 1; returns in caveat 2; units per dollar in Step 5).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Example-project costs, MHA fees and sale prices by fee area, 2019 and 2024 | BERK Consulting and Heartland (2025). Seattle Mandatory Housing Affordability Five Year Evaluation. https://seattle.gov/documents/Departments/OPCD/SeattlePlan/MHA5YearEvaluationBERK2025.pdf | Cost and revenue tables, pp. 34-37 | 2026-12-04 | TODO |
| Modeled developer returns with and without MHA | Same report | Exhibits 51-53, pp. 62-63 | 2026-12-04 | TODO |
| Affordable units in MHA-supported projects and the share attributable to MHA funds, 2017-2023 | Same report | Exhibit 59, p. 69; Exhibit 62, p. 71 | 2026-12-04 | TODO |
