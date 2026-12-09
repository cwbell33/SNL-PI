# Data dictionary

Both files are totals computed by the City's own data service from its "Building Permits" dataset (SDCI, dataset 76t5-zqzr). No individual permit, address or contractor is stored here.

**What counts as new housing:** permits with permit type "Building", work type "New", and at least one housing unit added (`permittypemapped = 'Building'`, `permittypedesc = 'New'`, `housingunitsadded > 0`).
- **Left out:** additions and alterations that add homes, changes of use, and demolitions.
- **A project can have more than one permit.** For example, a townhouse group may file one per building, so permits are not projects.
- **Units are gross:** homes added, before subtracting any removed.

## permits_by_month.csv

One row per month, date basis and project size, from January 2012 to the last complete month before the script ran.

| Column | Meaning |
| --- | --- |
| year | Calendar year of the month, for filtering |
| month | Calendar month, `YYYY-MM` |
| date_basis | `applied`: counted in the month SDCI accepted the application as a complete submittal (the City's `applieddate`). `issued`: counted in the month SDCI issued the permit (`issueddate`). |
| size_class | Homes added by the single permit: `1-4 homes`, `5-19 homes` or `20 or more homes` |
| permits | Number of permits |
| homes | Housing units added by those permits |

## pipeline_snapshot.csv

Applications for new housing accepted since January 1, 2015 that had no issue date on the day the script ran, by current status. Rerunning replaces it; earlier snapshots stay in the history.

| Column | Meaning |
| --- | --- |
| as_of | Date the script ran |
| status | SDCI's current status (`statuscurrent`), such as "Corrections Required", "Ready for Issuance", "Withdrawn" or "Canceled" |
| applications | Number of permit applications with that status |
| homes | Housing units those applications would add |
| earliest_applied | Earliest application date among them |

## pipeline_outcomes.csv

Written by `outcomes.py`. For December 1 of each year from 2016 to 2024: the applications for new housing still waiting for a permit that day, and how many had one 24 months later. Applications accepted since January 1, 2012.

| Column | Meaning |
| --- | --- |
| as_of | The past day on which the applications were waiting |
| stage | `ready to issue`: SDCI's `readytoissuedate` was before that day. `earlier review`: all others |
| size_class | `all sizes`, or `20 or more homes` on one permit (a subset of all sizes) |
| waiting_since_applied | Time since the application was accepted: `under 1 year`, `1 to 3 years`, `3 years or more`, or `any age` (the total of the three) |
| applications, homes | Waiting applications and the homes they would add |
| applications_issued_in_24_months, homes_issued_in_24_months | Those with an issue date within the next 24 months |

- **Some "waiting" applications were already dead.** The City records no withdrawal or cancellation date, so an unissued application counts as waiting unless its expiration date had passed. That pushes the shares down.
- **A permit is not a finished home.**
- **`ready to issue` is thin in early years** (almost none before 2019), perhaps because the field wasn't filled in then. TODO confirm with SDCI.

## pipeline_current.csv

Written by `project.py`: applications for new housing accepted since January 1, 2012 that had no permit and had not expired on the day it ran. Rerunning replaces it.

| Column | Meaning |
| --- | --- |
| as_of | Date the script ran |
| stage | `ready to issue`: has a `readytoissuedate`. `earlier review`: all others |
| size_class | `under 20 homes` or `20 or more homes` on one permit |
| waiting_since_applied | As in pipeline_outcomes.csv |
| status_group | `open`, or `withdrawn or canceled` |
| applications, homes | Applications and the homes they would add |

`project.py` multiplies these by the past rates in pipeline_outcomes.csv and prints the result. The projection is not saved as data.

## Notes

- **The City's counts run higher than the Census Building Permits Survey in most years.** For homes on issued permits, 2023-2025 totals 17,931 here against 15,560 in the Census series (`seattle-housing-permits-bps`). The yearly pattern matches: both fall sharply after 2022.
  - The two count differently. The Census figure is units authorized, with estimates for missing reports. This one is gross units added on issued "New" permits.
  - Use this file for month-to-month timing, and the Census series for yearly totals that compare across cities.
- **"Applied" is the closest field to the bill's "complete building permit application."** The City describes `applieddate` as the date SDCI "accepted the application as a complete submittal." CB 121334 doesn't define the term by reference to this field. TODO: a member confirms it's the right match.
- **The series can't tell which permits are subject to MHA.** The City's `zoning` field is mostly blank and carries no MHA suffix, so these are all new-housing permits citywide. Most new housing in Seattle is in zones that carry MHA, but not all.
- **Applications include projects later withdrawn or canceled.** For example, the snapshot of 2026-12-07 shows 7,495 homes in withdrawn applications filed since 2015.
- **The most recent months may grow** as late records are entered. Rerun the script before comparing them.
