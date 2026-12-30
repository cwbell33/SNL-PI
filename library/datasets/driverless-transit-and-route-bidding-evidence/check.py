"""Re-opens every source in projects.csv and studies.csv and checks that it still says the words in page_says. About 10 seconds. Needs pdftotext and curl.

    python library/datasets/driverless-transit-and-route-bidding-evidence/check.py
"""
import csv
import html
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent


def page(url):
    raw = subprocess.run(["curl", "-sL", "-m", "45", "-A", "Mozilla/5.0 (compatible; research)", url], capture_output=True).stdout
    if raw[:4] == b"%PDF":
        return subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True).stdout.decode("utf-8", "replace")
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", raw.decode("utf-8", "replace"))))


def plain(t):
    return re.sub(r"\s+", " ", t.replace("\u2019", "'")).lower()


if __name__ == "__main__":
    rows = [(name, r) for name in ("projects.csv", "studies.csv") for r in csv.DictReader(open(HERE / name, encoding="utf-8"))]
    with ThreadPoolExecutor(6) as pool:
        pages = list(pool.map(lambda x: plain(page(x[1]["source"])), rows))
    found = [plain(r["page_says"]) in t for (_, r), t in zip(rows, pages)]
    for ok, (name, r) in zip(found, rows):
        print("ok     " if ok else "MISSING", name, r.get("service") or r.get("authors"))
    print(f"{sum(found)} of {len(rows)} found")
    raise SystemExit(not all(found))
