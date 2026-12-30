"""Download the figures behind WSDOT's Multimodal Mobility Dashboard charts
for I-5, I-90 and I-405, and write four tidy CSV files.

Run from the repository folder:
    python library/datasets/wsdot-corridor-performance-puget-sound/fetch.py

Standard library only. No key needed. Takes about a minute. The charts are on
Tableau Public, whose ordinary data download returns one selection at a time,
so the script asks for each corridor by name.
"""
import csv
import io
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://public.tableau.com/views/"
ROUTE_FIELD = "Commute (CommuteRoute.shp)"

TIMES = {
    "I-5": ("CCR-CPS-I5-CommuteTimes_15785868016020/CCR-CPS-I5-CommuteTimes",
            ["I-5 Everett to Seattle", "I-5 Seattle to Everett",
             "I-5 Federal Way to Seattle", "I-5 Seattle to Federal Way"]),
    "I-90": ("CCR-CPS-I90-CommuteTimes/CCR-CPS-I90-CommuteTimes",
             ["I-90 Issaquah to Seattle", "I-90 Seattle to Issaquah"]),
    "I-405": ("CCR-CPS-I405-CommuteTimes/CCR-CPS-I405-CommuteTimes",
              ["I-405 Lynnwood to Bellevue", "I-405 Bellevue to Lynnwood",
               "I-405 Tukwila to Bellevue", "I-405 Bellevue to Tukwila"]),
}
RELIABILITY = "MMR-HOV-Reliability/MMR-HOV-Reliability"
# Only the southbound and westbound charts offer their figures for download.
FLOW = {
    "I-5": ("CCR-CPS-I5-SBWBThroughputProductivity_15786111960270/CCR-CPS-I5-SBWBThroughput",
            ["Southbound I-5 at I-90 (MP164)", "Southbound I-5 at NE 103rd Street (MP172)",
             "Southbound I-5 at S 188th Street (MP153)"]),
    "I-90": ("CCR-CPS-I90-SBWBThroughputProductivity/CCR-CPS-I90-SBWBThroughput",
             ["Westbound I-90 at SR 900 (MP16.5)"]),
    "I-405": ("CCR-CPS-I405-SBWBThroughputProductivity/CCR-CPS-I405-SBWBThroughput",
              ["Southbound I-405 at SR 169 (MP4)"]),
}
# Share of weekdays on which the trip averaged under 36 mph, by time of day.
SEVERE = {hw: (f"CCR-CPS-{hw.replace('-', '')}-Severe/CCR-CPS-{hw.replace('-', '')}-Severe", commutes)
          for hw, (_, commutes) in TIMES.items()}


def download(view, **filters):
    query = urllib.parse.urlencode({":showVizHome": "no", **filters},
                                   quote_via=urllib.parse.quote)
    with urllib.request.urlopen(f"{BASE}{view}.csv?{query}", timeout=50) as reply:
        return list(csv.DictReader(io.StringIO(reply.read().decode("utf-8-sig"))))


def write(name, header, rows):
    rows = sorted(set(rows))
    if not rows:
        raise SystemExit(f"{name}: no rows came back. WSDOT may have renamed the chart.")
    with open(HERE / name, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)
    print(f"{name}: {len(rows)} rows, years {min(r[0] for r in rows)} to {max(r[0] for r in rows)}")


def main():
    with ThreadPoolExecutor(6) as pool:
        times = [(hw, c, pool.submit(download, v, **{ROUTE_FIELD: c}))
                 for hw, (v, cs) in TIMES.items() for c in cs]
        flow = [(hw, loc, pool.submit(download, v, LocName=loc))
                for hw, (v, ls) in FLOW.items() for loc in ls]
        severe = [(hw, c, pool.submit(download, v, Commute1=c)) for hw, (v, cs) in SEVERE.items() for c in cs]
        rel = pool.submit(download, RELIABILITY)

    rows = []
    for hw, commute, job in times:
        got = job.result()
        if not got:
            raise SystemExit(f"No travel times came back for {commute}.")
        for d in got:
            variant = d.get("Route") or d.get(ROUTE_FIELD) or commute
            note = variant.split(" - ", 1)[1] if " - " in variant else ""
            rows.append((d["Year"], hw, commute, d["Commute"], d["Corridor Type"], note,
                         d["Average travel time at peak"], d["Reliable"],
                         d["Travel time at posted speed"],
                         d["Travel time at maximum throughput speed"]))
    write("travel_times.csv", ["year", "highway", "commute", "time_of_day", "lane_type", "lane_note",
                               "average_peak_minutes", "p95_peak_minutes",
                               "posted_speed_minutes", "max_throughput_speed_minutes"], rows)

    write("hov_reliability.csv", ["year", "commute", "time_of_day", "pct_of_peak_hour_at_45mph", "met_standard"],
          [(d["Year of Year"], d["Commute"], d["Time of Day"],
            d["HOV Reliability"].rstrip("%"), d["Met"].lower()) for d in rel.result()])

    rows = []
    for hw, loc, job in flow:
        got = [d for d in job.result() if d["Graph"]]
        if not got:
            raise SystemExit(f"No flow figures came back for {loc}.")
        rows += [(d["Year"], hw, loc, d["Minute of Time"], d["Graph"].rstrip("%")) for d in got]
    write("flow_in_congestion.csv", ["year", "highway", "location", "time", "pct_of_highest_flow"], rows)

    rows = []
    for hw, commute, job in severe:
        got = [d for d in job.result() if d["Cong36"]]
        if not got:
            print(f"No slow-traffic figures came back for {commute}.")
        for d in got:
            clock = d["Minute of Tstamp"].split(" at ")[1].replace("\u202f", " ")
            rows.append((d["Year"], hw, commute, datetime.strptime(clock, "%I:%M %p").strftime("%H:%M"),
                         f"{100 * float(d['Cong36']):.1f}"))
    write("severe_congestion.csv", ["year", "highway", "commute", "time", "pct_of_weekdays_under_36mph"], rows)


if __name__ == "__main__":
    main()
