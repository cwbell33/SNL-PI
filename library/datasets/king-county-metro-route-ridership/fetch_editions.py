"""Download King County Metro's System Evaluations for 2016 to 2022 (raw/, not committed).

Run from the repository folder: python library/datasets/king-county-metro-route-ridership/fetch_editions.py
Source: https://kingcounty.gov/en/dept/metro/about/data-and-reports (System Evaluation, one PDF a year). Each edition's appendix has
route-level rides and, in some, platform hours. parse_editions.py reads them.
"""
import shutil
import subprocess
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
BASE = "https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/{y}/system-evaluation.pdf"
YEARS = range(2016, 2023)


def main():
    (HERE / "raw").mkdir(exist_ok=True)
    for y in YEARS:
        path = HERE / "raw" / f"system-evaluation-{y}.pdf"
        if path.exists():
            continue
        url = BASE.format(y=y)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "snl-policy-institute-data-script"})
            with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
                shutil.copyfileobj(r, f)
        except Exception:  # King County's server may send an incomplete certificate chain: fall back to the system curl
            subprocess.run(["curl", "-sSL", "-o", str(path), url], check=True)
        print(f"{y}: {path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
