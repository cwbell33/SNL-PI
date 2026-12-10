"""Say which of the results page's sources have changed in the library since they were uploaded.

The page (page/) is a Claude artifact whose tables and quoted figures are read from copies of
library files uploaded to it; sources.csv lists each copy with the SHA-256 of the file as
uploaded. Run from the repository folder (Python 3.9+, no other packages):

    python library/visualizations/puget-sound-commute-model-results/check_sources.py

It prints each source as unchanged, changed (re-upload it and point the page at the new copy)
or missing, and exits with status 1 if any changed or are missing.
"""
import csv
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent.parent


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    stale = 0
    with open(HERE / "sources.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            path = ROOT / r["library_file"]
            if not path.exists():
                state = "missing"
            elif sha256(path) == r["uploaded_sha256"]:
                state = "unchanged"
            else:
                state = "changed"
            stale += state != "unchanged"
            print(f"{state:<10} {r['page_id']:<22} {r['library_file']}")
    print(f"{stale} source(s) to re-upload" if stale else "All sources match the uploaded copies")
    sys.exit(1 if stale else 0)


if __name__ == "__main__":
    main()
