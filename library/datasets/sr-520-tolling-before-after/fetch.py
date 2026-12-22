"""Download two WSDOT presentations on SR 520 tolling and read their traffic charts.

Needs PyMuPDF (python -m pip install pymupdf). Run from the repository folder:

    python library/datasets/sr-520-tolling-before-after/fetch.py

Saves the PDFs in raw/ (Git ignores it) and writes quarter_hour_volumes.csv and
five_minute_travel_times.csv from the charts' line drawings, turning heights into vehicles an hour or minutes with the axis
labels. daily_change.csv is typed in
from the bullet points; this script checks that those figures are still on the slide.
"""
import csv
import re
import urllib.request
from pathlib import Path

import pymupdf

HERE = Path(__file__).parent
URLS = {"wsdot-2012-05-03.pdf": "https://www.washingtonpolicy.org/library/docLib/craig-stone-bellevue-wpc-5-3-12.pdf",
        "wsdot-2013-01-28.pdf": "https://clerk.seattle.gov/~public/meetingrecords/2013/cbriefing20130128_4a.pdf"}
# file, page, road, direction, period after tolling (all "before" lines: weekdays Oct. 29-Nov. 18 and Nov. 26-Dec. 16, 2011)
CHARTS = [("wsdot-2012-05-03.pdf", 13, "SR 520", "Westbound", "March 2012"),
          ("wsdot-2012-05-03.pdf", 15, "SR 520", "Eastbound", "March 2012"),
          ("wsdot-2012-05-03.pdf", 17, "I-90", "Westbound", "March 2012"),
          ("wsdot-2013-01-28.pdf", 7, "I-90", "Westbound", "March to November 2012")]

TIMES = [("wsdot-2012-05-03.pdf", 14, "Redmond to Seattle via SR 520", "March 2012"),
         ("wsdot-2012-05-03.pdf", 16, "Seattle to Redmond via SR 520", "March 2012"),
         ("wsdot-2012-05-03.pdf", 18, "Issaquah to Seattle via I-90", "March 2012"),
         ("wsdot-2013-01-28.pdf", 8, "Issaquah to Seattle via I-90", "March to November 2012")]


def get(name):
    path = HERE / "raw" / name
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(URLS[name], headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
            path.write_bytes(r.read())
    return pymupdf.open(path)


def lines(page):
    """Two lists of 96 values: the dark (before) and green (after) average lines, in vehicles an hour."""
    ticks = [(int(w[4]), (w[1] + w[3]) / 2) for w in page.get_text("words")
             if re.fullmatch(r"\d{1,2}?[05]00|0", w[4]) and w[0] < 130 and w[1] > 60]
    n = len(ticks)
    mx, my = sum(y for _, y in ticks) / n, sum(v for v, _ in ticks) / n
    slope = sum((y - mx) * (v - my) for v, y in ticks) / sum((y - mx) ** 2 for _, y in ticks)
    assert max(abs(my + slope * (y - mx) - v) for v, y in ticks) < 40, "axis labels don't line up"
    out = []
    for g in page.get_drawings():
        if g["type"] == "s" and len(g["items"]) == 95:
            ys = [g["items"][0][1].y] + [it[2].y for it in g["items"]]
            out.append([my + slope * (y - mx) for y in ys])
    assert len(out) == 2
    return out


def time_lines(page):
    """Before and after average minutes at 288 five-minute points; each line is drawn in two pieces, grey before, red after."""
    ticks = [(int(w[4]), (w[1] + w[3]) / 2) for w in page.get_text("words") if re.fullmatch(r"[1-7]?0", w[4]) and w[0] < 115 and w[1] > 60]
    n = len(ticks)
    mx, my = sum(y for _, y in ticks) / n, sum(v for v, _ in ticks) / n
    slope = sum((y - mx) * (v - my) for v, y in ticks) / sum((y - mx) ** 2 for _, y in ticks)
    assert n == 8 and max(abs(my + slope * (y - mx) - v) for v, y in ticks) < 0.5, "axis labels don't line up"
    out = {"before": {}, "after": {}}
    for g in page.get_drawings():
        if g["type"] == "s" and len(g["items"]) in (200, 87):
            ps = [g["items"][0][1]] + [it[2] for it in g["items"]]
            for q in ps:
                out["after" if g["color"][0] > 0.6 else "before"][round(q.x, 1)] = my + slope * (q.y - mx)
    lines_ = [[v for _, v in sorted(out[k].items())] for k in ("before", "after")]
    assert all(len(x) == 288 for x in lines_), [len(x) for x in lines_]
    return lines_


def main():
    rows = []
    for name, page, trip, after in TIMES:
        a, b = time_lines(get(name)[page - 1])
        rows += [[trip, after, f"{k // 12:02d}:{k % 12 * 5:02d}", f"{a[k]:.1f}", f"{b[k]:.1f}"] for k in range(288)]
    with open(HERE / "five_minute_travel_times.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["trip", "after_period", "time", "before_minutes", "after_minutes"])
        w.writerows(rows)
    rows = []
    for name, page, road, way, after in CHARTS:
        a, b = lines(get(name)[page - 1])
        for k in range(96):
            rows.append([road, way, after, f"{k // 4:02d}:{k % 4 * 15:02d}", round(a[k]), round(b[k])])
    with open(HERE / "quarter_hour_volumes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["road", "direction", "after_period", "time", "before_vehicles_per_hour", "after_vehicles_per_hour"])
        w.writerows(rows)
    slide = get("wsdot-2013-01-28.pdf")[5].get_text()
    with open(HERE / "daily_change.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pct, n = abs(int(r["change_pct"])), f"{abs(int(r['change_vehicles_per_day'])):,}"
            assert f"{pct}% ({n} vehicles)" in " ".join(slide.split()), r
    print(f"Wrote {len(rows)} rows; daily_change.csv matches the slide")


if __name__ == "__main__":
    main()
