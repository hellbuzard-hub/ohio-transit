"""Audit 11: trucks a day on I-71 by the state's own road table (Ohio Department of Transportation, Road Inventory), weighted by length, against 15,462 in work/inventor/report.md.
Run: python -B trucks.py    Reads one public table; sends no names."""
import json, os, urllib.parse, urllib.request
B = "https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0/query"
def ask(**k):
    q = B + "?" + urllib.parse.urlencode(dict(f="json", returnGeometry="false", **k)); return json.loads(urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "python-urllib"}), timeout=50).read().decode("utf-8"))
rows, at = [], 0
while True:
    d = ask(where="ROUTE_TYPE='IR' AND ROUTE_NBR LIKE '%071'", outFields="COUNTY_CD,NLF_ID,SEGMENT_LENGTH_NBR,ADT_TRUCK_NBR,ADT_TOTAL_NBR,ADT_YEAR_NBR", resultOffset=at, resultRecordCount=1000, orderByFields="OBJECTID"); f = [x["attributes"] for x in d.get("features", [])]
    if not f and "error" in d: print("error", d["error"]); break
    rows += f; at += len(f)
    if len(f) < 1000: break
print(len(rows), "pieces of road; years", sorted({r["ADT_YEAR_NBR"] for r in rows if r["ADT_YEAR_NBR"]})); out = {}
for r in rows:
    if r["ADT_TRUCK_NBR"] and r["SEGMENT_LENGTH_NBR"]: a = out.setdefault((r["COUNTY_CD"], str(r["NLF_ID"])[-1:]), [0, 0, 0]); a[0] += r["SEGMENT_LENGTH_NBR"]; a[1] += r["SEGMENT_LENGTH_NBR"] * r["ADT_TRUCK_NBR"]; a[2] += r["SEGMENT_LENGTH_NBR"] * r["ADT_TOTAL_NBR"]
for k, a in sorted(out.items()): print(k, f"{a[0]:7.2f} miles  {a[1] / a[0]:8,.0f} trucks  {a[2] / a[0]:9,.0f} in all")
MID = ("CLI", "GRE", "FAY", "MAD", "PIC", "DEL", "MRW", "RIC", "ASD", "WAY"); m = [a for (c, d), a in out.items() if c in MID]; F = [a for (c, d), a in out.items() if c in MID + ("FRA",)]
for n, s in (("Clinton to Wayne without Franklin", m), ("with Franklin", F)): L = sum(a[0] for a in s); print(f"{n}: {L:.0f} miles, {sum(a[1] for a in s) / L:,.0f} trucks a day on an average mile")
