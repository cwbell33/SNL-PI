"""Download King County Metro's 2025 System Evaluation and extract Table 18 (average
weekday rides and platform hours by route, fall 2023 and fall 2024).

Needs Python 3.8+ and pypdf (python -m pip install pypdf cryptography). Run from the
repository folder:

    python library/datasets/king-county-metro-route-ridership/fetch.py

The report (about 12.5 MB) is saved in raw/ (Git ignores raw/; PDFs are never committed).
Writes metro_route_ridership.csv next to this file. Run it again to check the committed
file against the report: it prints any difference.

Source: King County Metro, "2025 System Evaluation", Appendix G, Table 18,
https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/2025/system-evaluation.pdf
"""
import csv
import re
import shutil
import sys
import urllib.request
from pathlib import Path

try:
    import pypdf
except ImportError:
    sys.exit("This script needs pypdf: python -m pip install pypdf cryptography")

URL = ("https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/"
       "2025/system-evaluation.pdf")
HERE = Path(__file__).parent
PDF = HERE / "raw" / "system-evaluation-2025.pdf"
OUT = HERE / "metro_route_ridership.csv"
NUM = r"(N/A|-?[\d,]+)"
ROW = re.compile(rf"^(\d{{1,3}}|[A-H] Line) {NUM} {NUM} {NUM} {NUM} {NUM} {NUM}$")
FIELDS = ["route", "rides_fall_2023", "rides_fall_2024", "change_in_rides", "platform_hours_fall_2023",
          "platform_hours_fall_2024", "change_in_platform_hours"]


def main():
    PDF.parent.mkdir(exist_ok=True)
    if not PDF.exists():
        print(f"Downloading {URL}")
        req = urllib.request.Request(URL, headers={"User-Agent": "snl-policy-institute-data-script"})
        with urllib.request.urlopen(req, timeout=300) as r, open(PDF, "wb") as f:
            shutil.copyfileobj(r, f)
    reader = pypdf.PdfReader(str(PDF))
    rows, in_table = [], False
    for page in reader.pages:
        text = page.extract_text() or ""
        if "Table 18" in text or "Route-Level Ridership and Hours continued" in text:
            in_table = True
        elif in_table and "Appendix H" in text:
            break
        if not in_table:
            continue
        for line in text.splitlines():
            m = ROW.match(line.strip())
            if m:
                vals = [v.replace(",", "") for v in m.groups()[1:]]
                rows.append(dict(zip(FIELDS, [m.group(1)] + ["" if v == "N/A" else v for v in vals])))
    if not rows:
        sys.exit("Table 18 not found; the report's layout may have changed")
    old = list(csv.DictReader(open(OUT, newline="", encoding="utf-8"))) if OUT.exists() else None
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} routes to {OUT.name}")
    if old is not None:
        print("Matches the previous file" if old == rows else "Differs from the previous file: check the change")


if __name__ == "__main__":
    main()
