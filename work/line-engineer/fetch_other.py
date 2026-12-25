"""Reads the road records and center lines of I-270 (Columbus outer belt) and I-275 (Cincinnati outer belt) from ODOT.

Why: the middle of I-71 is full in both cities, so the line has to leave it. These are the state-owned ways round.
Run: python3 work/line-engineer/fetch_other.py        Needs only Python 3 and a network.
Source: https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
Writes: data/i270_road.csv, data/i275_road.csv (one row per stretch) and data/i270_shape.json, data/i275_shape.json ([mile, lon, lat])
"""
import csv
import json
import os

from fetch_road import COLS, DATA, ask

KEEP = [c for c in COLS]


def grab(route, tag):
    f = ask("Road_Inventory/MapServer/0", where=f"ROUTE_TYPE='IR' AND ROUTE_NBR='{route}' AND CARDINALITY_CD='C'",
            outFields=",".join(KEEP), returnGeometry="true", returnM="true")
    f.sort(key=lambda x: x["attributes"]["STL_BEGIN_NBR"])
    with open(os.path.join(DATA, f"{tag}_road.csv"), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, KEEP)
        w.writeheader()
        w.writerows(x["attributes"] for x in f)
    pts = []
    for x in f:
        a = x["attributes"]
        off = a["STL_BEGIN_NBR"] - a["CTL_BEGIN_NBR"]
        for path in x.get("geometry", {}).get("paths", []):
            for p in path:
                m = p[2] if len(p) > 2 and p[2] is not None else None
                pts.append([None if m is None else round(m + off, 4), round(p[0], 6), round(p[1], 6)])
    json.dump(pts, open(os.path.join(DATA, f"{tag}_shape.json"), "w"))
    return f, pts


if __name__ == "__main__":
    for route, tag in (("00270", "i270"), ("00275", "i275")):
        f, pts = grab(route, tag)
        a0, a1 = f[0]["attributes"], f[-1]["attributes"]
        print(tag, len(f), "rows, mile", a0["STL_BEGIN_NBR"], "to", a1["STL_END_NBR"], "| points", len(pts), pts[0], pts[-1])
