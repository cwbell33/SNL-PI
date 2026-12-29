---
title: "What US bus agencies spend on drivers, and what contracted bus service costs, 2025 (National Transit Database)"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: "Public domain (U.S. government work)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-29
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Bus operating costs, driver pay, hours and rides for 432 US agencies in 2025, split by whether the agency or a contractor runs the service. Also driver jobs, seats and vehicle miles at the five Puget Sound agencies.

**What it shows:** drivers' pay and benefits are about 37% of what a King County Metro bus costs to run. For Link light rail it is about 7%.

To rebuild it: `python library/datasets/ntd-bus-costs-drivers-and-contractors/fetch.py`, about 10 seconds. The script also checks 12 local rows against our [older dataset](../ntd-puget-sound-transit-fares-and-costs/README.md), built from a different federal table. All 12 match. It checks revenue miles for all 21 rows of the seats table against that federal table too, and they match.

**Limits:**

- **Benefits for drivers are our estimate.** Agencies report benefits for all vehicle-operations staff together. We split them by share of pay.
- **Contractors don't report driver pay,** so their driver share is unknown.
- **Buying buses and garages is left out.**
- **Seats are averages,** weighted by how far each group of vehicles ran in 2025.
- **"Agency" includes one agency hiring another.** Sound Transit's express buses are run by Metro and Pierce Transit.

Used by: [driverless buses and route bidding](../../analysis/transit-automation-and-route-bidding/README.md) and [cost per seat by mode](../../analysis/cost-per-seat-by-mode/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Operating costs and driver pay | FTA, 2025 NTD Annual Data, Operating Expenses: https://data.transportation.gov/resource/4ucy-dac3.json | Fields named in fetch.py | 2026-12-29 | TODO |
| Hours, rides and vehicles | FTA, 2025 NTD Annual Data, Service: https://data.transportation.gov/resource/74ek-quhs.json | time_period = Annual Total | 2026-12-29 | TODO |
| Seats and standing room | FTA, 2025 NTD Annual Data, Revenue Vehicle Inventory: https://data.transportation.gov/resource/ifzt-j53d.json | seating_capacity, standing_capacity, total_miles_on_active_vehicles | 2026-12-29 | TODO |
| Revenue miles, second table | FTA, 2022 - 2025 NTD Annual Data, Metrics: https://data.transportation.gov/resource/ekg5-frzt.json | vehicle_revenue_miles | 2026-12-29 | TODO |
| Driver jobs | FTA, 2025 NTD Annual Data, Transit Agency Employees: https://data.transportation.gov/resource/j8v2-2v4r.json | Fields named in fetch.py | 2026-12-29 | TODO |
| Who runs Sound Transit's express buses | FTA, 2025 NTD Annual Data, Contractual Relationships: https://data.transportation.gov/resource/wfxt-cwgv.json | ntd_id 00040 | 2026-12-29 | TODO |
