"""Download the City's records of traffic signals, bus lanes and traffic counts around Route 62, downtown to Wallingford.

    python library/datasets/seattle-signals-bus-lanes-counts-route-62/fetch.py

Reads three public layers from the City of Seattle's map service (no key). Keeps the records inside one box and the fields listed in
dictionary.md. Writes signals.csv, bus_lanes.csv and traffic_counts.csv.
"""
import csv
import datetime
import json
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SERVICE = "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/"
BOX = "-122.3560,47.6080,-122.3310,47.6630"  # west, south, east, north
LAYERS = {
    "signals": ("Traffic_Signal_Assemblies_CDL/FeatureServer/0", "1=1",
                "UNITID,UNITDESC,CURRENT_STATUS,SIGNAL_TYPE,HALFSIGNALYN,LTPROTECTEDYN,DETDEVSTOPBARYN,DETDEVADVANCEDYN,DETDEVSYSTEMYN,COMCONNTYPECD,SYSCONTROLTYPECD,PE_MODELTYPE,LASTSIGNALOPTDT"),
    "bus_lanes": ("Transit_Lanes/FeatureServer/1", "1=1",
                  "SegKey,LaneKey,BlockName,Side,TrafficDirection,Start,End_,Length,OfficialClass,ClassAndTiming,GPRestrictedTimes,Alignment,FieldDate,InstallationDate,RemovalDate,Status"),
    "traffic_counts": ("Traffic_Studies/FeatureServer/0", "START_DATE > DATE '2015-01-01' AND STUDY_TYPE='VOLUME COUNT'",
                       "STUDY_ID,O_STREET,X_STREET,DIR_FROM_CROSS_STREET,STUDY_DIRFLOW,START_DATE,STUDY_AMPK,STUDY_PMPK,STUDY_AWDT"),
}
DATES = {"LASTSIGNALOPTDT", "FieldDate", "InstallationDate", "RemovalDate", "START_DATE"}


def clean(k, v):
    if v is None:
        return ""
    if k in DATES:
        return datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc).date().isoformat()
    return " ".join(v.split()) if isinstance(v, str) else v


def middle(g):
    c = g["coordinates"]
    while isinstance(c[0], list) and isinstance(c[0][0], list):
        c = c[0]
    return c[len(c) // 2] if isinstance(c[0], list) else c


def main():
    for name, (layer, where, fields) in LAYERS.items():
        rows = []
        while True:
            r = urllib.parse.urlencode({"f": "geojson", "where": where, "outFields": fields, "geometry": BOX, "geometryType": "esriGeometryEnvelope",
                                        "inSR": 4326, "outSR": 4326, "orderByFields": "OBJECTID", "resultOffset": len(rows), "resultRecordCount": 1000})
            d = json.load(urllib.request.urlopen(SERVICE + layer + "/query?" + r, timeout=90))
            if "features" not in d:
                raise SystemExit(f"{name}: {d}")
            rows += d["features"]
            if len(d["features"]) < 1000:
                break
        cols = fields.split(",")
        with open(HERE / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(cols + ["lon", "lat"])
            for x in rows:
                p = x["properties"]
                at = [round(v, 6) for v in middle(x["geometry"])[:2]] if x.get("geometry") else ["", ""]
                w.writerow([clean(c, p[c]) for c in cols] + at)
        print(name, len(rows))


if __name__ == "__main__":
    main()
