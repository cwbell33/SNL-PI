---
title: Development cost per unit of Washington tax-credit affordable projects, fiscal year 2025 (WSHFC)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: state
license: Public law or public record (cited source)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

What recent affordable-housing projects in Washington cost to build, per unit and per residential square foot, from certified final costs reported to the state. Eight are new buildings in Seattle: their median is **$391,931 a unit**, including land.

Typed in from the report; `python library/datasets/wa-lihtc-project-costs-fy2025/check.py` reproduces the report's medians.

**Limits:** tax-credit projects only; costs certified in one year, mostly set earlier; eight Seattle projects is a small group; square footage includes parking and common areas, so don't compare it with other per-square-foot figures without checking the basis.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| New-construction tax-credit projects in Seattle had a median cost of $391,931 a unit and $488 a residential square foot | Washington State Housing Finance Commission, Annual Affordable Housing Cost Data, December 2025: https://wshfc.org/sites/default/files/2026-04/20251219BlacklineWSHFCCostDataReportFY2024-25.pdf | "Costs by County and Construction Type - FY 2025", PDF page 9; Attachment A, PDF page 12 | 2026-12-08 | TODO |
| Costs include land and reserves; square footage includes common areas and parking | Same report | PDF pages 6-7 | 2026-12-08 | TODO |
| Local funds were 11.0% of the funding in the fiscal year 2025 projects, statewide | Same report | "Funding Sources in LIHTC Projects - FY 2025", PDF page 11 | 2026-12-08 | TODO |
