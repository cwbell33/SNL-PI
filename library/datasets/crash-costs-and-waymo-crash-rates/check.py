"""Re-checks the numbers typed into crash_costs.csv and waymo_rates.csv against their sources. About 10 seconds. Needs pdftotext.

    python library/datasets/crash-costs-and-waymo-crash-rates/check.py
"""
import csv
import html
import re
import subprocess
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
URLS = {
    "nc.pdf": "https://connect.ncdot.gov/resources/safety/Documents/Crash%20Data%20and%20Information/2024%20Crash%20Costs.pdf",
    "iihs.pdf": "https://www.iihs.org/api/datastoredocument/bibliography/2374",
    "waymo.html": "https://waymo.com/safety/impact/",
}


def text(name):
    f = RAW / name
    if not f.exists():
        RAW.mkdir(exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(URLS[name], headers={"User-Agent": "Mozilla/5.0 (compatible; research)"}), timeout=60) as r:
            f.write_bytes(r.read())
    if name.endswith(".pdf"):
        t = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True, check=True).stdout
    else:
        t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", f.read_text(encoding="utf-8"))))
    return re.sub(r"\s+", " ", t)


def rows(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


if __name__ == "__main__":
    bad = 0

    def see(label, pattern, t):
        global bad
        ok = re.search(pattern, t) is not None
        bad += not ok
        print("ok     " if ok else "MISSING", label)

    nc, iihs, waymo = text("nc.pdf"), text("iihs.pdf"), text("waymo.html")
    label = {"fatal": "Fatal Crash", "serious_injury": "A Injury Crash", "minor_injury": "B Injury Crash", "possible_injury": "C Injury Crash", "no_injury": "Property Damage Only Crash"}
    for r in rows("crash_costs.csv"):
        see(r["worst_injury"], label[r["worst_injury"]] + r" \$" + f"{int(r['dollars_per_crash_2024']):,}", nc)
    start = {"all": "Total", "none": "None", "nonfatal injury": "Nonfatal injury", "fatal": "Fatal"}
    for r in rows("waymo_rates.csv"):
        a, b = r["waymo_per_million_miles"], r["human_per_million_miles"]
        if r["source"] == "Waymo":
            see("Waymo, " + r["worst_injury"], re.escape(f"All Locations {a} {b}"), waymo)
        elif r["place"] == "all":
            tail = rf" {r['ratio']} \({r['ratio_low']}, {r['ratio_high']}\)" if r["ratio_low"] else " 0.00"
            see("IIHS, " + r["worst_injury"], rf"{start[r['worst_injury']]} {r['waymo_crashes']} {a} [\d,]+ {b}{tail}", iihs)
        else:
            see("IIHS, " + r["place"], rf"{r['place']} Waymo [\d. ]*?{a.rstrip('0')}0? ", iihs)
    print(f"{bad} missing" if bad else "All found")
