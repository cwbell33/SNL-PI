"""Download Seattle's Mandatory Housing Affordability (MHA) payment rates.

Standard library only. Run from the repository folder:

    python library/datasets/seattle-mha-residential-fee-rates/fetch.py

Reads the rate tables on the Seattle Department of Construction and Inspections
(SDCI) MHA program page and writes mha_payment_rates.csv next to this file, in
long format: one row per program, area, zone or tier, and rate column. The page
adds a column each year when rates are adjusted for inflation on March 1, so the
long format keeps working as columns are added.
"""
import csv
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

URL = "https://www.seattle.gov/sdci/codes/codes-we-enforce-(a-z)/mandatory-housing-affordability-(mha)-program"
OUT = Path(__file__).with_name("mha_payment_rates.csv")


class Tables(HTMLParser):
    """Collect every <table> as a list of rows of cell text."""

    def __init__(self):
        super().__init__()
        self.tables, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if any(self.row):
                self.tables[-1].append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def dollars(text):
    """'$20.41' -> 20.41; 'N/A' or blank -> ''. Accepts a decimal comma typo such as '$19,64'."""
    text = text.replace("$", "").strip()
    if re.fullmatch(r"\d+,\d{2}", text):
        text = text.replace(",", ".")
    text = text.replace(",", "")
    try:
        return f"{float(text):.2f}"
    except ValueError:
        return ""


def main():
    request = urllib.request.Request(URL, headers={"User-Agent": "snl-policy-institute-data-script"})
    with urllib.request.urlopen(request, timeout=60) as response:
        parser = Tables()
        parser.feed(response.read().decode("utf-8", "replace"))
    rows = []
    for table in parser.tables:
        if not table or "MHA" not in table[0][0]:
            continue
        program = "MHA-R" if "MHA-R" in table[0][0] else "MHA-C"
        rate_sets = table[0][1:]
        group = "Zones listed by name"
        for cells in table[1:]:
            if len(cells) == 1:
                group = cells[0]
                continue
            for rate_set, value in zip(rate_sets, cells[1:]):
                rows.append({"program": program, "area_group": group, "zone_or_tier": cells[0],
                             "rate_set": rate_set, "dollars_per_sq_ft": dollars(value), "as_shown": value})
    if not rows:
        sys.exit("No MHA rate tables found; the page layout may have changed")
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows from {len(parser.tables)} tables to {OUT.name}")


if __name__ == "__main__":
    main()
