"""Gets I-71's real mile markers (longitude, latitude) from Ohio DOT's public map server.

Run: python3 fetch_mileposts.py      Writes i71_mileposts.csv next to this file.
Source: Ohio DOT, State Milepost layer,
        https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/State_Milepost/MapServer/0
"""
import csv, json, os, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/State_Milepost/MapServer/0/query?"
q = {"f": "json", "outSR": 4326, "where": "RTE_NUMBER='00071' OR RTE_NUMBER='71'", "outFields": "*", "returnGeometry": "true"}
with urllib.request.urlopen(URL + urllib.parse.urlencode(q), timeout=90) as r:
    d = json.load(r)
if "error" in d:
    raise SystemExit(d["error"])
rows = {}
for f in d["features"]:
    a = f["attributes"]
    pts = f["geometry"].get("points") or [[f["geometry"]["x"], f["geometry"]["y"]]]
    if a["ROUTE_CODE"] not in ("IR", "I", None) and "IR" not in (a["NLF_ID"] or ""):
        continue
    rows.setdefault(round(a["MILEPOST"], 1), []).append((pts[0][0], pts[0][1], a["COUNTY"], a["NLF_ID"]))
with open(os.path.join(HERE, "i71_mileposts.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h)
    w.writerow(["mile", "lon", "lat", "county", "nlf_id"])
    for m in sorted(rows):
        x = sum(p[0] for p in rows[m]) / len(rows[m])
        y = sum(p[1] for p in rows[m]) / len(rows[m])
        w.writerow([m, round(x, 6), round(y, 6), rows[m][0][2], rows[m][0][3]])
print(len(d["features"]), "records,", len(rows), "mile markers, from", min(rows), "to", max(rows))
