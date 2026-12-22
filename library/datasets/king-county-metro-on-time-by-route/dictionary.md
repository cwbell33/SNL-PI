# Data dictionary

Weekdays, December 2025 to November 2026, King County Metro routes. RapidRide lines cover all days, because the dashboard has no weekday filter for them.

| Column | Meaning | Units |
| --- | --- | --- |
| route | Route number or RapidRide line, as the dashboard names it (routes ending in E are as printed) | text |
| direction | Compass direction | text |
| time_period | Part of the day | text |
| month | Month (on_time_by_route_month.csv only) | text |
| measure | `on-time` or, for RapidRide, `headway adherence` (share of buses spaced close enough to schedule) | text |
| on_time_pct | Share of measured arrivals on time, or spaced within tolerance | percent |
| late_pct | Share of measured arrivals late; blank for RapidRide | percent |
| early_pct | Share of measured arrivals early; blank for RapidRide | percent |

- Metro counts a bus as on time from 1.5 minutes early to 5.5 minutes late (2025 System Evaluation, Appendix A). We assume the dashboard uses the same limits (`TODO` confirm on its Terms and Definitions page).
- on_time_by_route.csv and on_time_by_route_direction_time.csv pool the 12 months. Metro's service computes the pooled share.
