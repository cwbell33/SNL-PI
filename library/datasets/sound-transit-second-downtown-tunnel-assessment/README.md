---
title: Second downtown Seattle light rail tunnel: headway limits, stub and interlining costs, stub fleet (Sound Transit feasibility assessment, December 2025)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: Public law or public record (cited source)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-18
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

Figures from Sound Transit's study of whether the Ballard Link Extension could skip the new downtown tunnel between SODO and Westlake. The study, the "Second Downtown Tunnel Feasibility Assessment", was presented to the Executive Committee on 11 December 2025. Two board presentations add the service plans.

Files:
- [headway_limits.csv](headway_limits.csv): the shortest combined headway (and most trains an hour) in the existing downtown tunnel and the tunnels north of Westlake, today and as needed for the forecast.
- [service_plans.csv](service_plans.csv): each line's route and peak and off-peak headways: in 2026, under the ST3 plan, and for the stub end.
- [alternative_costs.csv](alternative_costs.csv): rough-order-of-magnitude cost of each alternative against the full Ballard Link project, low and high (Tables 7-1 to 7-3, 2025 dollars).
- [parameters.csv](parameters.csv): the allowance Sound Transit adds to theoretical headways; the stub line's fleet, maintenance site and staff cost; the minimum schedule delay; the project's cost range and 2046 trips.

What the study found, in brief:
- **Two limits of 3 minutes (20 trains an hour) apply today.** One is the existing downtown tunnel (fire and life safety, and reliability, in a 2013 memo the study summarises). The other is the ventilation zones in the tunnels from Capitol Hill to the University of Washington and from Roosevelt to the Maple Leaf portal.
- **Three lines need 2 minutes (30 trains an hour).** The forecast needs a train every 6 minutes on each line. Without upgrades to ventilation, traction power, platforms, crossovers and train control, three lines could run no more often than every 9 minutes each.
- **With the stub end, all three lines run north of Westlake.** The 1 Line from Tacoma would turn at the Northgate pocket track. The Ballard line (the "5 Line") would need its own maintenance facility, likely at Interbay, and 40 vehicles.
- **Savings against the full project:** $1.3 to 5 billion for interlining at grade, $0 to 4.5 billion grade-separated, and $0.3 to 4 billion for the stub end by its cost table (its summary says $0 to 4 billion). Each figure includes a delay of 2 to 4 years.

Limits:
- **A draft.** The report is revision 0, a board briefing "subject to ongoing internal quality review".
- **Costs** are rough orders of magnitude from conceptual design.
- **The simulations** of the stub end were incomplete when it was written.
- **Not stated anywhere in the study:** passenger capacity per train, peak loads, and the limit on how often trains can run through Rainier Valley.
- **A rounding gap:** Sound Transit's stub-end cost table adds to $17.5 billion against the low total of $17.4 billion it states. We transcribe the figures as printed.

Used by: [Link capacity scenarios](../../analysis/link-capacity-scenarios/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Headway limits, stub-end operation at Northgate, 25% practical allowance, alternative costs, stub fleet and maintenance site, schedule delay | Sound Transit, "Second Downtown Tunnel Feasibility Assessment", December 2025 (revision 0, 10 December 2025), https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2025/Report%20-%20Second%20Downtown%20Tunnel%20Feasibility%20Assessment%20-%2012-11-25.pdf | Pages v, vi, 15, 29, 30, 36 to 38; Appendix A p. 1 of 9; Appendix C pp. 2 to 6 (each row's printed_page and pdf_page) | 2026-12-18 | TODO |
| 2026 service; ST3 opening years; project cost $20.1 to 22.6 billion and 139,000 daily trips in 2046 | Sound Transit, "New Downtown Seattle Tunnel Analysis", Executive Committee, 11 December 2025, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2025/Presentation%20-%20Downtown%20Tunnel%20Analysis%20-%2012-11-25.pdf | Slides 6, 9, 11 | 2026-12-18 | TODO |
| ST3 lines every 6 minutes peak and 10 off-peak | Sound Transit, "Enterprise Initiative: System Performance and ST3 Policy Review", Executive Committee, 7 August 2025, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2025/Presentation%20-%20System%20Performance%20and%20ST3%20Policies%20Review%20-%2008-07-25.pdf | Slide 12 (PDF page 13) | 2026-12-18 | TODO |
