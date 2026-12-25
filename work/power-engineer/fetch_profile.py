"""Gets the height of I-71 every tenth of a mile, from the US Geological Survey's laser-measured ground model.

Run: python3 work/power-engineer/fetch_profile.py      Needs numpy and a network. About 10 minutes.
     It saves after every request, so it can be stopped and run again; it only asks for what is missing.

Sources
  Road shape: Ohio DOT road inventory, as saved by the line engineer (work/line-engineer/data/i71_shape.json,
              copied here as data/i71_shape_copy.json). Its "log mile" equals the highway mile marker within 5 ft.
  Heights:    USGS 3D Elevation Program, 1 meter grid,
              https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer
Writes: data/i71_profile_raw.csv   mile, lon, lat, elev_m   (raw: where the road is on a bridge this is the valley floor;
        profile.py cleans that up)
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "i71_profile_raw.csv")
URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"
STEP, BATCH = 0.1, 100

A = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape_copy.json"))))
keep = np.r_[True, np.diff(A[:, 0]) > 1e-9]          # drop repeated points where two road records meet
A = A[keep]
miles = np.round(np.arange(0, 248 + 1e-9, STEP), 1)
lon, lat = np.interp(miles, A[:, 0], A[:, 1]), np.interp(miles, A[:, 0], A[:, 2])

done = {}
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT)):
        done[float(r["mile"])] = r


def save():
    with open(OUT, "w", newline="") as h:
        w = csv.writer(h)
        w.writerow(["mile", "lon", "lat", "elev_m"])
        for m in sorted(done):
            r = done[m]
            w.writerow([r["mile"], r["lon"], r["lat"], r["elev_m"]])


todo = [i for i, m in enumerate(miles) if float(m) not in done]
print(len(miles), "points wanted,", len(todo), "still to fetch")
for s in range(0, len(todo), BATCH):
    idx = todo[s:s + BATCH]
    g = {"points": [[round(float(lon[i]), 6), round(float(lat[i]), 6)] for i in idx], "spatialReference": {"wkid": 4326}}
    q = {"geometry": json.dumps(g), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true",
         "interpolation": "RSP_BilinearInterpolation", "f": "json"}
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            got = d["samples"]
            break
        except Exception as err:                    # the server is slow and sometimes drops a request
            print("  retry", attempt + 1, str(err)[:80])
            time.sleep(5 + 10 * attempt)
    else:
        print("gave up on this batch; run the script again later")
        continue
    for smp in got:
        i = idx[smp["locationId"]]
        try:
            z = round(float(smp["value"]), 2)
        except (KeyError, ValueError):
            continue
        done[float(miles[i])] = {"mile": f"{miles[i]:.1f}", "lon": f"{lon[i]:.6f}", "lat": f"{lat[i]:.6f}", "elev_m": z}
    save()
    print(f"  {len(done)} of {len(miles)} saved")
    sys.stdout.flush()
print("done:", len(done), "points in", OUT)
