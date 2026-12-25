"""Counts the miles of street in every 0.2 mile square east of Columbus. Many streets close together means houses, so the route keeps away.

Run: python3 work/line-engineer/fetch_streets.py       Needs numpy and a network. About 2 minutes. Keeps only the totals, not the streets.
Source: Ohio DOT road inventory, https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
Writes: data/bypass_streets.npy   miles of public road in each square (rows run south to north, columns west to east)
"""
import json
import math
import os
import time
import urllib.parse
import urllib.request

import numpy as np

import bypass as b

URL = "https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0/query"
grid = np.zeros((b.H, b.W), dtype=np.float32)
LON1, LAT1 = b.ll(b.W * b.STEP, b.H * b.STEP)
rows = 0
for south in np.arange(b.LAT0, LAT1, 0.07):                       # strips, so no single answer is large
    start = 0
    while True:
        q = {"where": "CARDINALITY_CD <> 'N' OR CARDINALITY_CD IS NULL", "geometry": f"{b.LON0},{south},{LON1},{south + .07}", "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outSR": 4326,
             "spatialRel": "esriSpatialRelIntersects", "outFields": "ROUTE_TYPE", "returnGeometry": "true", "maxAllowableOffset": 0.0003, "geometryPrecision": 5, "f": "json", "resultOffset": start}
        for attempt in range(4):
            try:
                d = json.load(urllib.request.urlopen(URL, data=urllib.parse.urlencode(q).encode(), timeout=150))
                break
            except Exception as e:
                print("  try again:", str(e)[:80])
                time.sleep(3)
        if "error" in d:
            raise SystemExit(str(d["error"]))
        for f in d["features"]:
            for part in f.get("geometry", {}).get("paths", []):
                p = np.array([b.xy(*c[:2]) for c in part])
                for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
                    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.04))
                    t = (np.arange(n) + .5) / n
                    mid = (y0 + t * (y1 - y0)) / b.KY + b.LAT0
                    ok = (mid >= south) & (mid < south + .07)          # a road that crosses two strips is counted once
                    i, j = ((y0 + t * (y1 - y0)) / b.STEP).astype(int), ((x0 + t * (x1 - x0)) / b.STEP).astype(int)
                    ok &= (i >= 0) & (i < b.H) & (j >= 0) & (j < b.W)
                    np.add.at(grid, (i[ok], j[ok]), math.hypot(x1 - x0, y1 - y0) / n)
        rows += len(d["features"])
        start += len(d["features"])
        if not d.get("exceededTransferLimit") or not d["features"]:
            break
    print(f"{south:.2f} done, {rows} road records so far", flush=True)
np.save(os.path.join(b.HERE, "data", "bypass_streets.npy"), grid)
print("squares:", grid.size, "| no road:", int((grid == 0).sum()), "| over 0.35 mile of road (street grid):", int((grid > .35).sum()), "| total miles", round(float(grid.sum())))
