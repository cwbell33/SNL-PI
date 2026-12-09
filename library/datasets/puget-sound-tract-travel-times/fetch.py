"""Download the road network and transit schedules that compute.py routes on.

Standard library only. Run from the repository folder:

    python library/datasets/puget-sound-tract-travel-times/fetch.py

It downloads into raw/ next to this file (Git ignores raw/; about 450 MB):
- washington-latest.osm.pbf: OpenStreetMap for Washington state, from Geofabrik
  (about 370 MB). OpenStreetMap data is under the Open Database License (ODbL).
- gtfs_<agency>.zip: each transit agency's published schedule (GTFS).

Downloading the transit feeds means accepting each agency's terms of use (see the
README). The files stay on your computer; only travel times computed from them are
committed, with the credits the agencies require.

It writes feeds.csv (committed): each file's address, size, SHA-256 checksum,
download date and, for transit feeds, the first and last service dates. A rerun
with newer schedules gives slightly different times; compare checksums to see
whether the inputs changed.
"""
import csv
import datetime as dt
import hashlib
import io
import shutil
import ssl
import subprocess
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
HEADERS = {"User-Agent": "snl-policy-institute-data-script"}
OSM = ("osm", "https://download.geofabrik.de/north-america/us/washington-latest.osm.pbf",
       "washington-latest.osm.pbf")
# Agency GTFS feeds serving King, Pierce and Snohomish counties, as listed on Sound Transit's
# open transit data downloads page and King County Metro's developer page (retrieved 2026-12-08).
GTFS = {
    "king_county_metro": "https://metro.kingcounty.gov/GTFS/google_transit.zip",
    "sound_transit": "https://www.soundtransit.org/GTFS-rail/40_gtfs.zip",
    "community_transit": "https://www.soundtransit.org/GTFS-CT/current.zip",
    "pierce_transit": "https://www.soundtransit.org/GTFS-PT/gtfs.zip",
    "everett_transit": "http://everett.prod.mapstrat.com/current/google_transit.zip",
    "washington_state_ferries": "https://business.wsdot.wa.gov/Transit/csv_files/wsf/google_transit.zip",
    "seattle_monorail": "https://raw.githubusercontent.com/Seattle-Monorail-Services/gtfs/main/96_gtfs.zip",
}


def download(url, dest, refresh):
    if dest.exists() and dest.stat().st_size > 0 and not refresh:
        return
    print(f"Downloading {url}")
    part = dest.with_name(dest.name + ".part")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=600) as r,                 open(part, "wb") as f:
            shutil.copyfileobj(r, f)
    except urllib.error.URLError as e:
        if not isinstance(e.reason, ssl.SSLCertVerificationError):
            raise
        # Some servers (metro.kingcounty.gov in December 2026) don't send their full certificate chain.
        # Python can't fetch the missing link itself, but curl with the operating system's certificate
        # store can. Certificates are still checked.
        print("  Python could not verify the certificate; retrying with curl")
        subprocess.run(["curl", "-sSfL", "-A", HEADERS["User-Agent"], "-o", str(part), url], check=True)
    part.replace(dest)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def service_dates(path):
    """First and last service dates in a GTFS zip, from calendar.txt and calendar_dates.txt."""
    dates = []
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        if "calendar.txt" in names:
            for row in csv.DictReader(io.TextIOWrapper(z.open("calendar.txt"), encoding="utf-8-sig")):
                dates += [row["start_date"].strip(), row["end_date"].strip()]
        if "calendar_dates.txt" in names:
            for row in csv.DictReader(io.TextIOWrapper(z.open("calendar_dates.txt"), encoding="utf-8-sig")):
                if row.get("exception_type", "").strip() == "1":
                    dates.append(row["date"].strip())
    dates = [d for d in dates if len(d) == 8]
    fmt = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    return (fmt(min(dates)), fmt(max(dates))) if dates else ("", "")


def main(refresh=False):
    RAW.mkdir(exist_ok=True)
    today = dt.date.today().isoformat()
    rows = []
    items = [OSM] + [(name, url, f"gtfs_{name}.zip") for name, url in GTFS.items()]
    for name, url, filename in items:
        dest = RAW / filename
        download(url, dest, refresh)
        first, last = ("", "") if name == "osm" else service_dates(dest)
        modified = dt.date.fromtimestamp(dest.stat().st_mtime).isoformat()
        rows.append({"source": name, "url": url, "file": filename, "bytes": dest.stat().st_size,
                     "sha256": sha256(dest), "downloaded": modified, "service_start": first, "service_end": last})
        print(f"  {filename}: {dest.stat().st_size:,} bytes" + (f", service {first} to {last}" if first else ""))
    with (HERE / "feeds.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote feeds.csv ({today})")


if __name__ == "__main__":
    import sys
    main(refresh="--refresh" in sys.argv)
