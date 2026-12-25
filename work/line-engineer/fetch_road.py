"""Reads I-71's real road records from ODOT's public map server and keeps the rows we need in data/.

Run: python3 work/line-engineer/fetch_road.py        Needs only Python 3 and a network.
Source: Ohio DOT, Road Inventory and State Milepost layers,
        https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
"""
import csv
import json
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE = "https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/"
os.makedirs(DATA, exist_ok=True)


def ask(layer, **q):
    q = {"f": "json", "outSR": 4326, **q}
    url = BASE + layer + "/query?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(url, timeout=90) as r:
        d = json.load(r)
    if "error" in d:
        raise SystemExit(f"{layer}: {d['error']}")
    return d["features"]


COLS = ("COUNTY_CD CTL_BEGIN_NBR CTL_END_NBR STL_BEGIN_NBR STL_END_NBR SEGMENT_LENGTH_NBR AREA_CODE_NBR MEDIAN_TYPE_CD MEDIAN_WIDTH_NBR "
        "LANES_NBR LANE_WIDTH_NBR SURFACE_WIDTH_LEFT SURFACE_WIDTH_RIGHT ROADWAY_WIDTH SHOULDER_TOTAL_WIDTH_LT SHOULDER_TOTAL_WIDTH_RT "
        "SHOULDER_PVD_WIDTH_IN_LT SHOULDER_PVD_WIDTH_IN_RT SHOULDER_PVD_WIDTH_OUT_LT SHOULDER_PVD_WIDTH_OUT_RT SPEED_LIMIT_NBR "
        "ADT_TOTAL_NBR ADT_TRUCK_NBR ADT_YEAR_NBR OVERLAP_INDICATOR SEGMENT_DESCRIPTION_TXT").split()


def road(kind="C"):
    f = ask("Road_Inventory/MapServer/0", where=f"ROUTE_TYPE='IR' AND ROUTE_NBR='00071' AND CARDINALITY_CD='{kind}'",
            outFields=",".join(COLS), returnGeometry="false")
    rows = sorted((x["attributes"] for x in f), key=lambda a: a["STL_BEGIN_NBR"])
    with open(os.path.join(DATA, f"i71_road_{kind}.csv"), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, COLS)
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    for k in "CN":
        r = road(k)
        print(k, len(r), "rows, state log", r[0]["STL_BEGIN_NBR"], "to", r[-1]["STL_END_NBR"])
