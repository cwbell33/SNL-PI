"""Re-check the tables transcribed from Sound Transit's Second Downtown Tunnel Feasibility Assessment (December 2025) and two
board presentations.

Run from the repository folder:

    python library/datasets/sound-transit-second-downtown-tunnel-assessment/check.py            # internal checks only
    python library/datasets/sound-transit-second-downtown-tunnel-assessment/check.py --download # also download the three PDFs
                                                                                                 # to raw/ and look for each row

Internal checks: each alternative's cost components add up to its total, low and high, within $0.1 billion (Sound Transit's
own stub-end table adds to $17.5 billion against its stated $17.4 billion low total); each headway limit matches its trains per
hour (60 / headway).

With --download (about 14 MB, public documents from soundtransit.org): the PDFs go to raw/ (not committed), their text is
extracted (needs the pypdf package; the only step that is not standard library) and each row's check_text is searched for on
the PDF page it cites, ignoring spaces and line breaks.
"""
import csv
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
BASE = "https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2025/"
DOCS = {
    "report": ("Report%20-%20Second%20Downtown%20Tunnel%20Feasibility%20Assessment%20-%2012-11-25.pdf",
               "report-second-downtown-tunnel-feasibility-assessment-2025-12-11.pdf"),
    "deck_2025_12": ("Presentation%20-%20Downtown%20Tunnel%20Analysis%20-%2012-11-25.pdf",
                     "presentation-downtown-tunnel-analysis-2025-12-11.pdf"),
    "deck_2025_08": ("Presentation%20-%20System%20Performance%20and%20ST3%20Policies%20Review%20-%2008-07-25.pdf",
                     "presentation-system-performance-st3-policies-2025-08-07.pdf"),
}
TABLES = ["headway_limits.csv", "service_plans.csv", "alternative_costs.csv", "parameters.csv"]


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def internal():
    bad = 0
    parts = defaultdict(lambda: [0.0, 0.0])
    totals = {}
    for r in read("alternative_costs.csv"):
        lo, hi = float(r["low_billion_2025"]), float(r["high_billion_2025"])
        if r["component"] == "Total":
            totals[r["alternative"]] = (lo, hi)
        else:
            parts[r["alternative"]][0] += lo
            parts[r["alternative"]][1] += hi
    for a, (lo, hi) in totals.items():
        if abs(parts[a][0] - lo) > 0.101 or abs(parts[a][1] - hi) > 0.101:
            print(f"{a}: components add to {parts[a][0]:.2f} to {parts[a][1]:.2f}, total {lo} to {hi}")
            bad += 1
    for r in read("headway_limits.csv"):
        if abs(60 / float(r["min_combined_headway_min"]) - float(r["max_trains_per_hour"])) > 0.01:
            print(f"headway and trains per hour disagree: {r['location']}")
            bad += 1
    return bad


def download():
    from pypdf import PdfReader
    RAW.mkdir(exist_ok=True)
    text = {}
    for key, (url, name) in DOCS.items():
        path = RAW / name
        if not path.exists():
            print("downloading", name)
            urllib.request.urlretrieve(BASE + url, path)
        text[key] = ["".join((p.extract_text() or "").split()) for p in PdfReader(path).pages]
    bad = 0
    for t in TABLES:
        for r in read(t):
            page = text[r["document"]][int(r["pdf_page"]) - 1]
            if "".join(r["check_text"].split()) not in page:
                print(f"{t}: not found on {r['document']} PDF page {r['pdf_page']}: {r['check_text']}")
                bad += 1
    return bad


def main():
    bad = internal()
    if "--download" in sys.argv:
        bad += download()
    print("all checks passed" if not bad else f"{bad} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
