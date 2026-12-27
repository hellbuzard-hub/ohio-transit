"""Road miles to Cleveland's yard, and to the spot by the Turnpike where the line was first drawn to end, from OpenStreetMap roads (https://router.project-osrm.org). Only the points below are sent.
Run: python3 work/lead/north_yard/road_miles.py     Writes road_miles.json. total.py and build_facts.py use these numbers."""
import json, os, time, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", ".."); J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8"))
YARD = next(q for q in J("lead", "north_yard", "yards_check.json") if q["yard"] == "North end")["lon_lat"]; OLD = [-81.81165, 41.3146]          # the old end: work/route-own/route_own.geojson
site = {q["properties"]["name"]: q["geometry"]["coordinates"] for q in J("mega-5000", "sites.geojson")["features"] if q["geometry"]["type"] == "Point"}; mill = next(v for k, v in site.items() if "Lorain" in k); roy = next(v for k, v in site.items() if "Royalton" in k)
ask = {"Public Square to the yard": ([-81.6937, 41.4995], YARD), "Public Square to the old end": ([-81.6937, 41.4995], OLD), "Lorain's iron to the yard": (mill, YARD), "Lorain's iron to the old end": (mill, OLD), "North Royalton to the yard": (roy, YARD)}
out = {}
for k, (a, b) in ask.items():
    q = urllib.request.Request(f"https://router.project-osrm.org/route/v1/driving/{a[0]},{a[1]};{b[0]},{b[1]}?overview=false", headers={"User-Agent": "python-urllib"}); r = json.load(urllib.request.urlopen(q, timeout=30)); out[k] = round(r["routes"][0]["distance"] / 1609.344, 1); print(f"  {k:32s} {out[k]}"); time.sleep(1)
json.dump(out | {"source": "https://router.project-osrm.org, December 26, 2026"}, open(os.path.join(H, "road_miles.json"), "w", encoding="utf-8", newline="\n"), indent=1)
