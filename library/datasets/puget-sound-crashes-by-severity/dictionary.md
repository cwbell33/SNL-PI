# Data dictionary

## crashes.csv

| Column | Meaning |
| --- | --- |
| county, year | Where and when |
| roads | all, or state routes only (interstates and state highways) |
| fatal | Crashes that killed someone |
| serious_injury | Crashes whose worst injury was a suspected serious one |
| minor_injury | Worst injury was a suspected minor one |
| possible_injury | Worst was a possible injury |
| no_injury | No apparent injury |
| all_crashes | All reported crashes |

## serious_crash_vehicles.csv

| Column | Meaning |
| --- | --- |
| county, year | Where and when |
| fatal_crashes, serious_injury_crashes | As above |
| vehicles_in_them | Vehicles involved in those two kinds of crash together |
| people_killed, people_seriously_injured | People, not crashes |
