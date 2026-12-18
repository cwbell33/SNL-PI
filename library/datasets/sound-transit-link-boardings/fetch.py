"""Download Sound Transit's Link boardings spreadsheets and write them as CSV.

Run from the repository folder (standard library only):

    python library/datasets/sound-transit-link-boardings/fetch.py

Downloads two small spreadsheets that Sound Transit links from its "Breaking records in 2026" page
(https://www.soundtransit.org/system-expansion-progress-report/breaking-records-2026) into raw/ (not committed), reads them
(an .xlsx file is a zip of XML) and writes:
- link_boardings_monthly.csv: Link (1 and 2 Lines) boardings each month on weekdays, Saturdays and Sundays, with the number of
  Monday-to-Friday days in the month and the average weekday that gives;
- two_line_only_stations_monthly.csv: boardings each month at the twelve stations served only by the 2 Line (Downtown Redmond to
  Judkins Park), all days.
"""
import calendar
import csv
import datetime as dt
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
BASE = "https://www.soundtransit.org/sites/default/files/documents/"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def sheet_rows(path):
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for r in root.iter(f"{{{NS['m']}}}row"):
        vals = []
        for c in r.findall("m:c", NS):
            v = c.find("m:v", NS)
            if v is None:
                vals.append("")
            elif c.get("t") == "s":
                vals.append(shared[int(v.text)])
            else:
                vals.append(v.text)
        rows.append(vals)
    return rows


def month_of(serial):
    """Excel date serial (1900 system) to the first of its month."""
    d = dt.date(1899, 12, 30) + dt.timedelta(days=int(float(serial)))
    return d.year, d.month


def weekdays(year, month):
    return sum(1 for k in range(1, calendar.monthrange(year, month)[1] + 1) if dt.date(year, month, k).weekday() < 5)


def main():
    RAW.mkdir(exist_ok=True)
    for name in ("link-boarding.xlsx", "2-line-boarding.xlsx"):
        urllib.request.urlretrieve(BASE + name, RAW / name)
    rows = sheet_rows(RAW / "link-boarding.xlsx")
    assert rows[0] == ["Day", "Weekday", "Saturday", "Sunday", "Total"], f"layout changed: {rows[0]}"
    with open(HERE / "link_boardings_monthly.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "month", "weekday_boardings", "saturday_boardings", "sunday_boardings", "total_boardings",
                    "monday_to_friday_days", "average_weekday_boardings"])
        for r in rows[1:]:
            y, m = month_of(r[0])
            n = weekdays(y, m)
            w.writerow([y, m, int(float(r[1])), int(float(r[2])), int(float(r[3])), int(float(r[4])), n, round(int(float(r[1])) / n)])
    rows = sheet_rows(RAW / "2-line-boarding.xlsx")
    assert rows[0] == ["Month", "Monthly ridership actual"], f"layout changed: {rows[0]}"
    with open(HERE / "two_line_only_stations_monthly.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "month", "boardings", "days_in_month", "average_daily_boardings"])
        for r in rows[1:]:
            y, m = month_of(r[0])
            days = calendar.monthrange(y, m)[1]
            w.writerow([y, m, int(float(r[1])), days, round(int(float(r[1])) / days)])
    print("wrote link_boardings_monthly.csv and two_line_only_stations_monthly.csv")


if __name__ == "__main__":
    main()
