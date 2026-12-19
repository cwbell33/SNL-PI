"""Re-check the 2046 Sound Transit network tables against the documents they were transcribed from.

Run from the repository folder:

    python library/datasets/sound-transit-2046-network/check.py            # internal checks only
    python library/datasets/sound-transit-2046-network/check.py --download # also download the five PDFs to raw/ and look for
                                                                           # each project row on its page

Internal checks: every station belongs to a project in projects.csv (or to its line, for Everett Link); station orders run
1, 2, 3... within each project. With --download (about 8 MB, public documents from soundtransit.org; needs the pypdf package),
each projects.csv row with a document and pdf_page is searched for its check_text, ignoring spaces and line breaks. Rows taken
from Sound Transit's web pages (web_source) can't be re-checked by script: a person opens the page.
"""
import csv
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
DOCS = {
    "resolution": ("https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2026/Resolution%20R2026-11.pdf", "resolution-r2026-11.pdf"),
    "folio_s1": ("https://www.soundtransit.org/sites/default/files/documents/stride-s1-folio.pdf", "stride-s1-folio.pdf"),
    "folio_s2": ("https://www.soundtransit.org/sites/default/files/documents/stride-s2-folio.pdf", "stride-s2-folio.pdf"),
    "folio_s3": ("https://www.soundtransit.org/sites/default/files/documents/stride-s3-folio.pdf", "stride-s3-folio.pdf"),
    "presentation": ("https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/ActiveDocuments/Presentation%20-%20Enterprise%20Initiative%20and%20Proposed%20ST3%20System%20Plan%20Update%2005-07-26.pdf",
                     "presentation-st3-plan-update-2026-05-07.pdf"),
}


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def internal():
    bad = 0
    projects = {r["project"] for r in read("projects.csv")}
    orders = defaultdict(list)
    for r in read("stations.csv"):
        if r["project"] not in projects and not any(p.startswith(r["project"]) for p in projects):
            print("station's project not in projects.csv:", r["project"])
            bad += 1
        orders[r["project"]].append(int(r["order"]))
    for p, o in orders.items():
        if sorted(o) != list(range(1, len(o) + 1)):
            print("station order not 1..n:", p)
            bad += 1
    return bad


def download():
    from pypdf import PdfReader
    RAW.mkdir(exist_ok=True)
    text = {}
    for key, (url, name) in DOCS.items():
        if not (RAW / name).exists():
            print("downloading", name)
            urllib.request.urlretrieve(url, RAW / name)
        text[key] = ["".join((p.extract_text() or "").split()) for p in PdfReader(RAW / name).pages]
    bad = 0
    for r in read("projects.csv"):
        if r["document"] in text and r["pdf_page"]:
            if "".join(r["check_text"].split()) not in text[r["document"]][int(r["pdf_page"]) - 1]:
                print(f"not found on {r['document']} PDF page {r['pdf_page']}: {r['check_text']}")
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
