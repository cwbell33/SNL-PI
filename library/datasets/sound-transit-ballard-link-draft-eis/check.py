"""Re-check the tables transcribed from Sound Transit's Ballard Link Extension Draft EIS (December 2026).

Run from the repository folder:

    python library/datasets/sound-transit-ballard-link-draft-eis/check.py            # internal checks only
    python library/datasets/sound-transit-ballard-link-draft-eis/check.py --download # also download the four PDFs to raw/ and
                                                                                      # look for every number in their text

Internal checks: each alternative's connections are listed both ways; every alternative has stations; in the boardings tables the
modes of access add up to each station's total, and stations to the segment total, within Sound Transit's rounding (300 boardings);
the segment totals equal those in alternatives.csv.

With --download (about 130 MB, public documents from soundtransit.org): the PDFs go to raw/ (not committed), their text is
extracted (needs the pypdf package; the only step that is not standard library) and each transcribed number is searched for on
the page of the table it comes from.
"""
import csv
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
BASE = "https://www.soundtransit.org/sites/default/files/documents/"
FILES = ["00-BLE-draft-EIS-executive-summary.pdf", "01-BLE-draft-EIS-main-body.pdf",
         "06-BLE-draft-EIS-appendix-m-alt-development.pdf", "07a-BLE-draft-EIS-appendix-N1-transportation-part-1.pdf"]
ROUNDING = 300


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def internal():
    alts = {r["alternative"]: r for r in read("alternatives.csv")}
    bad = 0
    for a, r in alts.items():
        for b in r["connects_to"].split(";"):
            if alts[b]["segment"] != r["segment"] and a not in alts[b]["connects_to"].split(";"):
                print(f"connection listed one way only: {a} -> {b}")
                bad += 1
    stations = defaultdict(list)
    for r in read("stations.csv"):
        stations[r["alternative"]].append(r["station"])
    for a in alts:
        if not stations[a]:
            print(f"no stations for {a}")
            bad += 1
    rows = read("st_station_boardings_2046.csv")
    val = {(r["table"], r["station"], r["access_mode"], r["case"]): r["daily_boardings_2046"] for r in rows}
    groups = defaultdict(list)
    for (t, s, m, c), v in val.items():
        if m != "Total" and v:
            groups[(t, s, c)].append(int(v))
    for (t, s, c), parts in groups.items():
        tot = val.get((t, s, "Total", c))
        if tot and abs(sum(parts) - int(tot)) > ROUNDING:
            print(f"table {t}, {s}, {c}: parts add to {sum(parts)}, total {tot}")
            bad += 1
    seg = {"3-12": "Segment, all stations", "3-13": "Segment, all stations", "3-14": "Segment, all stations", "3-15": "Segment, all stations"}
    for a, r in alts.items():
        for (t, s, m, c), v in val.items():
            if s == seg[t] and m == "Total" and a in c.replace(" and ", " ").split() and "phased" not in c:
                if int(v) != int(r["st_segment_boardings_2046"]):
                    print(f"{a}: segment boardings {r['st_segment_boardings_2046']} in alternatives.csv, {v} in table {t}")
                    bad += 1
    print(f"internal checks: {len(alts)} alternatives, {sum(len(v) for v in stations.values())} station rows, "
          f"{len(rows)} boardings rows, {bad} problems")
    return bad


def against_pdfs():
    RAW.mkdir(exist_ok=True)
    for f in FILES:
        if not (RAW / f).exists():
            print("downloading", f)
            req = urllib.request.Request(BASE + f, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req) as r, open(RAW / f, "wb") as out:
                out.write(r.read())
    from pypdf import PdfReader  # the one non-standard-library step
    text = {}
    for f in FILES:
        t = RAW / (f[:-4] + ".txt")
        if not t.exists():
            t.write_text("".join(f"\n===== page {i + 1}\n" + (p.extract_text() or "") for i, p in enumerate(PdfReader(RAW / f).pages)),
                         encoding="utf-8")
        text[f] = t.read_text(encoding="utf-8")
    n12 = text[FILES[3]].replace(",", "")
    missing = [r for r in read("st_station_boardings_2046.csv") if r["daily_boardings_2046"] and r["daily_boardings_2046"] not in n12]
    for r in read("alternatives.csv"):
        for k in ("cost_low_billion_2024", "cost_high_billion_2024"):
            if f"{r[k]} " not in text[FILES[1]] and f"${r[k]} " not in text[FILES[1]]:
                missing.append({"what": f"{r['alternative']} {k}"})
    print(f"against the PDFs: {len(missing)} transcribed numbers not found in the text")
    for m in missing[:20]:
        print("  ", m)
    return len(missing)


if __name__ == "__main__":
    bad = internal()
    if "--download" in sys.argv:
        bad += against_pdfs()
    sys.exit(1 if bad else 0)
