"""Fetch every road crossing the Columbus & Ohio River Rail Road (CUOH) reports to the
Federal Railroad Administration, with the trains a day the railroad itself declares there.

Source: FRA Crossing Inventory, U.S. DOT open data, data set m2f8-22s6
https://data.transportation.gov/Railroads/Crossing-Inventory-Data-Form-71-Current/m2f8-22s6
Run: python3 work/build-planner/fetch_crossings.py      (needs the internet; writes data/cuoh_crossings.csv)
"""
import csv
import json
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["crossingid", "revisiondate", "railroadsubdivision", "railroadmilepostnumber", "nearesttimetablestation", "countyname", "cityname",
          "highwayname", "crossingtype", "crossingposition", "crossingclosed", "totaldaylightthrutrains", "totalnighttimethrutrains",
          "totalswitchingtrains", "maximumtimetablespeed", "numberofmaintracks", "othertrack", "countroadwaygatearms",
          "countflashinglightpair", "latitude", "longitude"]
q = {"$select": ",".join(FIELDS), "$where": "railroadcode='CUOH' AND statename='OHIO'", "$limit": "5000", "$order": "railroadsubdivision,railroadmilepostnumber"}
url = "https://data.transportation.gov/resource/m2f8-22s6.json?" + urllib.parse.urlencode(q)
req = urllib.request.Request(url, headers={"User-Agent": "generic-client"})
rows = json.load(urllib.request.urlopen(req, timeout=60))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
out = os.path.join(HERE, "data", "cuoh_crossings.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, FIELDS)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in FIELDS})
print(f"{len(rows)} crossings saved to {out}")
