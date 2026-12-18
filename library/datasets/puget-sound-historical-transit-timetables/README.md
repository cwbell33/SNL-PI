---
title: Archived transit timetables (GTFS) for the Seattle area, early 2016 and fall 2019 (Transitland feed archive)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: TODO
# retrieved: YYYY-MM-DD
retrieved: TODO
data_dictionary: TODO
cleaning_script: fetch.py
---

## Summary

Archived transit timetables (GTFS) for the Seattle area at two earlier times, to rebuild the transit network as it was when commuters answered the Census surveys: early 2016 (for CTPP 2012-2016) and fall 2019 (for CTPP 2017-2021). `fetch.py` names the exact archived version of each agency's feed (King County Metro, Sound Transit, Pierce Transit, Community Transit, Everett Transit, Washington State Ferries) and the Wednesday used, and writes `feeds_2016/feeds.csv` and `feeds_2019/feeds.csv` for `transit_assign.py --feeds-dir`.

**Status: not downloaded yet.** The files come from [Transitland's feed archive](https://www.transit.land/plans-pricing), which has Metro's feed since February 2016 and the other agencies' from July 2016 or earlier. A free Transitland API key can list the archived versions (that is how the versions in `fetch.py` were chosen) but gets HTTP 401 on the download itself: downloading archived feeds needs the Hobbyist/Academic plan (free, by application, non-commercial, 500 historical feeds a month) or Transitland+ ($125 a month, 10 historical feeds included, then $3 each). Early 2016 is covered for Metro, Sound Transit and Everett Transit only; Pierce Transit, Community Transit and the ferries start in July 2016, so September 2016 is used for them. Sound Transit's 2016 feed also holds its express buses, which the other agencies' feeds already hold, so `fetch.py` cuts it to rail.

**Limits:**
- The files are not committed (raw/): the agencies' terms don't clearly allow republishing them; King County Metro's terms of use are at https://kingcounty.gov/en/dept/metro/rider-tools/mobile-and-web-apps.
- Two snapshots, not the whole period each survey covers; a CTPP release averages five years of commuting.
- The Seattle Monorail has no archive before 2021 and is left out.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Which archived feed versions exist and their service dates | Transitland REST API, feeds/<id>/feed_versions, https://transit.land/api/v2/rest | earliest_calendar_date, latest_calendar_date, sha1 | 2026-12-12 | TODO |
| Downloading archived feeds needs a paid or application-based plan | Transitland, Plans and Pricing, https://www.transit.land/plans-pricing | Feed Archive section | 2026-12-12 | TODO |
