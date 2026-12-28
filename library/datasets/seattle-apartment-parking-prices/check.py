"""Open every page marked as read in parking_prices.csv and look for the words copied from it.

Run from the repository folder (Python 3, standard library): python library/datasets/seattle-apartment-parking-prices/check.py
Greystar pages keep prices in the data behind their fee calculator, so there the script looks for the two dollar amounts.
Rows marked "search excerpt only" are listed for a person to open: those sites refuse scripts, or the page is gone."""
import csv
import html
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).parent / "parking_prices.csv", encoding="utf-8")))
plain = lambda t: re.sub(r"[\s|\u200b\u2060]", "", html.unescape(re.sub(r"<!--.*?-->|<[^>]+>", "", t))).lower()  # spaces and tags ignored


def look(r, again=True):
    try:
        page = urllib.request.urlopen(urllib.request.Request(r["source_url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("utf-8", "replace")
    except Exception as e:
        return look(r, False) if again else f"could not open ({e})"  # one retry, for slow pages
    if "greystar.com" in r["source_url"]:
        low, high, page = r["price_low"], r["price_high"], page.replace("\\", "")
        want = f'"amount":{low},' if low == high else f'"minAmount":{low},"maxAmount":{high},'
        return "found" if any("arking" in page[max(0, m.start() - 600):m.start()] for m in re.finditer(re.escape(want), page)) else "NOT FOUND"
    return "found" if plain(r["source_says"]) in plain(page) else "NOT FOUND"


todo = [r for r in rows if "read" in r["evidence"] and r["source_says"]]
with ThreadPoolExecutor(8) as pool:
    results = list(pool.map(look, todo))
for r, x in zip(todo, results):
    print(f"{x:10} {r['building']}: {r['source_says']}")
priced = [x for r, x in zip(todo, results) if r["outcome"] == "price"]
print(f"\n{results.count('found')} of {len(todo)} found; of the {len(priced)} with a price, {priced.count('found')} found")
print("For a person to open:")
for r in rows:
    if "excerpt" in r["evidence"] and r["outcome"] == "price":
        print(f"  {r['building']}: {r['source_says']}  {r['source_url']}")
