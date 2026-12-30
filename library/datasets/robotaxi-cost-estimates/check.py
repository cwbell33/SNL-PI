"""Re-check the four tables against their sources. Needs Python and, for PDFs, pymupdf.

    python library/datasets/robotaxi-cost-estimates/check.py

Every row carries a source_url and page_says, a few words copied from that page. This script downloads each page once
(kept in raw/, which git ignores; delete raw/ to download again) and looks for those words. It cannot tell whether the row reads the page
correctly: a person has to. Pages change and some sites refuse downloads, so a miss means "look again", not "wrong".
"""
import csv
import hashlib
import html
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
TABLES = ["estimates.csv", "assumptions.csv", "comparisons.csv", "improvement.csv"]


def plain(text):
    text = html.unescape(text).translate({0x200b: None, 0xfeff: None, 0x2019: "'", 0x2018: "'", 0x201c: '"', 0x201d: '"', 0xa0: " ", 0xad: None,
                                          0x2010: "-", 0x2011: "-"})
    return re.sub(r"\s+", " ", text).lower()


def page(url):
    """The page's words, or None if it could not be downloaded."""
    path = HERE / "raw" / hashlib.sha1(url.encode()).hexdigest()
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            data = urllib.request.urlopen(req, timeout=40).read()
        except OSError as e:
            return None, str(e)[:60]
        path.write_bytes(data)
    data = path.read_bytes()
    if data[:4] == b"%PDF":
        import pymupdf
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            return plain(" ".join(p.get_text() for p in doc)), ""
    text = data.decode("utf-8", "replace")
    if "Checking your browser" in text:
        return None, "asks for a browser"
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    return plain(re.sub(r"<!--.*?-->", "", text, flags=re.S)), ""


def main():
    (HERE / "raw").mkdir(exist_ok=True)
    rows = [(t, n, r) for t in TABLES for n, r in enumerate(csv.DictReader(open(HERE / t, encoding="utf-8", newline="")), 2)]
    urls = sorted({r["source_url"] for _, _, r in rows})
    with ThreadPoolExecutor(8) as pool:
        pages = dict(zip(urls, pool.map(page, urls)))
    found, missing = 0, 0
    for t, n, r in rows:
        text, why = pages[r["source_url"]]
        if text is None:
            continue
        # tags can split a sentence, so compare with tags dropped, both joined and spaced
        want = plain(r["page_says"])
        views = (plain(re.sub(r"<[^>]*>", "", text)), plain(re.sub(r"<[^>]*>", " ", text)))
        if any(want in v for v in views):
            found += 1
        else:
            missing += 1
            print(f"NOT FOUND {t} line {n}: \"{r['page_says']}\" in {r['source_url']}")
    for u in urls:
        if pages[u][0] is None:
            print(f"NOT DOWNLOADED ({pages[u][1]}): {u}, {sum(r['source_url'] == u for _, _, r in rows)} rows")
    print(f"{len(rows)} rows, {len(urls)} pages: {found} found, {missing} not found, {len(rows) - found - missing} on pages that did not download")


if __name__ == "__main__":
    main()
