---
title: Live positions of buses on Routes 62, 40, 31, 32 and the C Line, King County Metro, December 2026
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
topic: transportation
level: city
license: TODO we have not found redistribution terms for Metro's live feed; the recording stays in raw/ until confirmed
retrieved: 2026-12-21
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Where each bus on five routes was, about every 30 seconds, from King County Metro's public live feed. We record it because Metro's timetable only shows planned times. It covers buses, not drivers or riders.

**The recording is not committed.** Run `python library/datasets/route-62-live-bus-positions/fetch.py 3` to record the next three hours to `raw/positions.csv`. The feed holds only the present moment, so a past day cannot be downloaded again.

## Limits

- Recording began on the afternoon of Monday, 21 December 2026 and is set to run to about 10 a.m. the next day. Christmas week traffic is not typical.
- Times between reports have to be estimated.

Used by: [Can signals make Route 62 faster cheaply?](../../analysis/route-62-simulation/README.md)

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Bus positions | King County Metro, live vehicle positions, https://s3.amazonaws.com/kcm-alerts-realtime-prod/vehiclepositions_pb.json | entity.vehicle | 2026-12-21 | TODO |
