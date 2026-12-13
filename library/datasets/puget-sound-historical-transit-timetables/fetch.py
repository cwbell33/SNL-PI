"""Download archived transit timetables (GTFS) for the Seattle area for two earlier periods, from Transitland's feed archive.

Standard library only. Needs a free Transitland API key in the environment variable TRANSITLAND_API_KEY (see README); never write
the key into a file. Run from the repository folder:

    python library/datasets/puget-sound-historical-transit-timetables/fetch.py

For each period it downloads one archived version of each agency's feed (VERSIONS below; the sha1 is the archive's id for the
file and is checked after download), then writes feeds_<period>/feeds.csv in the layout transit_assign.py --feeds-dir reads, with
the downloaded zips under feeds_<period>/raw/ (not committed: the agencies' terms don't clearly allow republishing their feeds).
Sound Transit's 2016 feed holds its express buses too, which King County Metro's, Pierce Transit's and Community Transit's
feeds already hold, so it is cut down to rail (GTFS route types 0, 1 and 2: Link and Sounder), as the current network uses it.
service_date is the Wednesday the network is built for, which can differ by agency where an archive starts later.
"""
import csv
import hashlib
import io
import os
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://transit.land/api/v2/rest"
# period -> agency source name -> (Transitland feed, archived version sha1, service date used, version's service start and end)
VERSIONS = {
    "2016": {
        "king_county_metro": ("f-c23-metrokingcounty", "1bd8a3c10b4439e4377b9986dc3e7c56cc4c7e28", "2016-03-09", "2016-03-04", "2016-06-17"),
        "sound_transit": ("f-c23-soundtransit", "01df3dd9c0961cf472ec10f2cbda852100eb4278", "2016-03-09", "2015-09-26", "2016-03-11"),
        "pierce_transit": ("f-c22-piercetransit~soundtransit", "5ee5209638c7d878b1b558b67e3013cccba8fb09", "2016-09-14", "2016-09-01", "2017-03-11"),
        "community_transit": ("f-c29-communitytransit", "3b5a08f44dcf8f9518d54490a1613c663046ffb6", "2016-09-14", "2016-09-11", "2016-10-31"),
        "everett_transit": ("f-c290-everetttransit", "7ef2b8f795ea71bb70a94b39dd0353e110881b7b", "2016-03-09", "2016-02-21", "2016-08-20"),
        "washington_state_ferries": ("f-c28-washingtonstateferries", "88d8d5ccfe184060085a57c2fb381ae3a824055e", "2016-09-14", "2016-09-08", "2017-01-07"),
    },
    "2019": {
        "king_county_metro": ("f-c23-metrokingcounty", "db2f6cf784beb9b0cf9ab2afc677c344be7b7790", "2019-10-16", "2019-10-07", "2020-03-20"),
        "sound_transit": ("f-c23-soundtransit", "6c12c0a07e7dee8257ee1625118c40b984357369", "2019-10-16", "2019-08-22", "2020-03-21"),
        "pierce_transit": ("f-c22-piercetransit~soundtransit", "b9e3f0dd9879d02e30d68b69e33ef8e35472f3cd", "2019-10-16", "2019-09-22", "2020-03-21"),
        "community_transit": ("f-c29-communitytransit", "59f65c7e306cce76f886a17c79cdc6288af992b1", "2019-10-16", "2019-07-15", "2019-12-07"),
        "everett_transit": ("f-c290-everetttransit", "485d73baeb20d8b8d6cf5f153b8ab39c71729d14", "2019-10-16", "2019-09-15", "2020-03-14"),
        "washington_state_ferries": ("f-c28-washingtonstateferries", "4d01809310c87e8e4414114b6a88c26dc99dbbd2", "2019-10-16", "2019-10-10", "2020-01-04"),
    },
}
RAIL_ONLY = {("2016", "sound_transit")}


def download(sha1):
    key = os.environ.get("TRANSITLAND_API_KEY", "").strip()
    if not key:
        sys.exit("Set the environment variable TRANSITLAND_API_KEY first (see README).")
    req = urllib.request.Request(f"{API}/feed_versions/{sha1}/download", headers={"apikey": key, "User-Agent": "snl-policy-institute-data-script"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


def rail_only(data):
    """The feed's zip cut down to routes of GTFS type 0, 1 or 2 and their trips and stop times."""
    zin = zipfile.ZipFile(io.BytesIO(data))

    def rows(name):
        with zin.open(name) as f:
            yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
    routes = [r for r in rows("routes.txt") if r.get("route_type", "") in ("0", "1", "2")]
    keep_routes = {r["route_id"] for r in routes}
    trips = [t for t in rows("trips.txt") if t["route_id"] in keep_routes]
    keep_trips = {t["trip_id"] for t in trips}
    out = io.BytesIO()

    def write(z, name, fields, items):
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(items)
        z.writestr(name, buf.getvalue())
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in ("routes.txt", "trips.txt", "stop_times.txt"):
            with zin.open(name) as f:
                fields = next(csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig", newline="")))
            if name == "routes.txt":
                write(zout, name, fields, routes)
            elif name == "trips.txt":
                write(zout, name, fields, trips)
            else:
                write(zout, name, fields, (r for r in rows(name) if r["trip_id"] in keep_trips))
        for name in ("stops.txt", "calendar.txt", "calendar_dates.txt", "agency.txt"):
            if name in zin.namelist():
                zout.writestr(name, zin.read(name))
    return out.getvalue()


def main():
    for period, agencies in VERSIONS.items():
        folder = HERE / f"feeds_{period}"
        (folder / "raw").mkdir(parents=True, exist_ok=True)
        rows = []
        for source, (feed, sha1, service_date, start, end) in agencies.items():
            name = f"gtfs_{source}.zip"
            path = folder / "raw" / name
            if not path.exists():
                data = download(sha1)
                if hashlib.sha1(data).hexdigest() != sha1:
                    sys.exit(f"{source} {period}: the downloaded file's sha1 is not the archive's id {sha1}")
                if (period, source) in RAIL_ONLY:
                    data = rail_only(data)
                path.write_bytes(data)
                print(f"{period} {source}: {len(data) / 1e6:.1f} MB", flush=True)
            data = path.read_bytes()
            rows.append({"source": source, "url": f"{API}/feed_versions/{sha1}/download", "file": name, "bytes": len(data),
                         "sha256": hashlib.sha256(data).hexdigest(), "transitland_feed": feed, "transitland_version_sha1": sha1,
                         "service_start": start, "service_end": end, "service_date": service_date})
        with open(folder / "feeds.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
