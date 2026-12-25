"""Gets the height of the ground under the farmland route round Columbus, every 0.1 mile, so the digging and filling can be counted.

Run: python3 work/line-engineer/fetch_ground.py       Needs numpy and a network. About 3 minutes. Saves as it goes; run again to fill gaps.
Source: US Geological Survey 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer
Writes: data/bypass_ground.csv   route_mile, lon, lat, ground_ft
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "bypass_ground.csv")
URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"
P = np.array(json.load(open(os.path.join(HERE, "data", "bypass_line.json")))["points"])
miles = np.round(np.arange(0, P[-1, 0], 0.1), 2)
key = lambda m: f"{m:.2f}"
done = {}
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT)):
        m = float(r["route_mile"])
        if abs(float(r["lon"]) - np.interp(m, P[:, 0], P[:, 1])) < 2e-5:          # only keep heights that belong to this route
            done[key(m)] = r
todo = [m for m in miles if key(m) not in done]
print(len(miles), "points,", len(todo), "to fetch")
for i in range(0, len(todo), 60):
    part = todo[i:i + 60]
    pts = [[float(np.interp(m, P[:, 0], P[:, 1])), float(np.interp(m, P[:, 0], P[:, 2]))] for m in part]
    q = {"geometry": json.dumps({"points": pts, "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true", "f": "json"}
    for attempt in range(4):
        try:
            d = json.load(urllib.request.urlopen(URL, data=urllib.parse.urlencode(q).encode(), timeout=180))
            for s in d["samples"]:
                m = part[s["locationId"]]
                if s["value"] not in ("NoData", None, ""):
                    done[key(m)] = {"route_mile": key(m), "lon": f"{pts[s['locationId']][0]:.6f}", "lat": f"{pts[s['locationId']][1]:.6f}", "ground_ft": f"{float(s['value']) / 0.3048:.1f}"}
            break
        except Exception as e:
            print("  try again:", str(e)[:80])
            time.sleep(4)
    with open(OUT, "w", newline="") as h:
        w = csv.DictWriter(h, ["route_mile", "lon", "lat", "ground_ft"])
        w.writeheader()
        w.writerows(sorted(done.values(), key=lambda r: float(r["route_mile"])))
print("saved", len(done), "of", len(miles))
