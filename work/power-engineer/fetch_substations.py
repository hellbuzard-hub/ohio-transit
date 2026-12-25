"""Finds the big grid substations near I-71, from OpenStreetMap.

Run: python3 work/power-engineer/fetch_substations.py      Needs numpy and a network. About a minute.
Source: OpenStreetMap, through the public Overpass service (https://overpass-api.de). Map data (c) OpenStreetMap contributors.
        Volunteers mapped these, so a substation can be missing or carry the wrong voltage. Check each one with its utility
        before it goes into a plan.
Writes: data/substations_raw.json   everything Overpass returned
        data/substations_near.csv   substations of 138,000 volts or more within 3 miles of I-71, with the nearest mile marker
"""
import csv
import json
import math
import os
import time
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "substations_raw.json")
OUT = os.path.join(HERE, "data", "substations_near.csv")
QUERY = """[out:json][timeout:120];
(node["power"="substation"](39.0,-84.75,41.6,-81.45);
 way["power"="substation"](39.0,-84.75,41.6,-81.45);
 relation["power"="substation"](39.0,-84.75,41.6,-81.45););
out center tags;"""

if not os.path.exists(RAW):
    for host in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            req = urllib.request.Request(host, data=urllib.parse.urlencode({"data": QUERY}).encode(), headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(req, timeout=180) as r:
                raw = r.read()
            json.loads(raw)
            open(RAW, "wb").write(raw)
            print("fetched from", host)
            break
        except Exception as err:
            print("failed at", host, str(err)[:100])
            time.sleep(5)
    else:
        raise SystemExit("no answer from Overpass")

els = json.load(open(RAW, encoding="utf-8"))["elements"]
A = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape_copy.json"))))
FT_LAT = 364_567.0
k = FT_LAT * math.cos(math.radians(40.2))
rows = []
for e in els:
    tags = e.get("tags", {})
    lat = e.get("lat", (e.get("center") or {}).get("lat"))
    lon = e.get("lon", (e.get("center") or {}).get("lon"))
    if lat is None:
        continue
    volts = [int(v) for v in tags.get("voltage", "").replace(",", ";").split(";") if v.strip().isdigit()]
    if not volts or max(volts) < 138000:
        continue
    dx, dy = (A[:, 1] - lon) * k, (A[:, 2] - lat) * FT_LAT
    d = np.hypot(dx, dy)
    j = int(d.argmin())
    if d[j] / 5280 > 3.0:
        continue
    rows.append([round(float(A[j, 0]), 1), round(float(d[j]) / 5280, 2), tags.get("name", ""), max(volts) // 1000,
                 ";".join(str(v // 1000) for v in sorted(set(volts), reverse=True)), tags.get("operator", ""),
                 round(lon, 5), round(lat, 5), f"https://www.openstreetmap.org/{e['type']}/{e['id']}"])
rows.sort()
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["i71_mile", "miles_from_i71", "name", "top_kv", "all_kv", "operator", "lon", "lat", "osm_link"])
    w.writerows(rows)
print(len(els), "substations in the box,", len(rows), "of 138 kV or more within 3 miles of I-71")
for r in rows:
    print(f"  mile {r[0]:5.1f}  {r[1]:4.2f} mi off  {r[3]:3d} kV  {r[2][:34]:34s} {r[5][:28]}")
