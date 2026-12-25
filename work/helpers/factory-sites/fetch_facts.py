"""Step 2. For each place in sites_pick.csv, download the facts and keep them in raw/.

Run: python3 fetch_facts.py [what] [picks]   what = listing, labor, jobs, power or all; add "picks" to skip the spare sites
     Run place_exit_sites.py first. The labor and jobs reports take about half a minute a point.
Needs the internet. Skips anything already saved, so it is safe to run again after a break.
  raw/points.csv            key, name, lat, lon, I-71 mile, miles off I-71
  raw/listing_<key>.json    the state listing: acres, zoning, power, water, sewer, gas, rail
  raw/labor_<key>.json      people and labor force inside a 45-minute drive (Applied Geographic Solutions 2026)
  raw/jobs_<key>.json       jobs inside a 45-minute drive, with factory jobs
  raw/power_<key>.json      high-voltage power lines within 5 miles (federal HIFLD map layer, last edited 2023)
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
import zp
from geo import load_i71, nearest_on_i71, xy
import math

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
WHAT = sys.argv[1] if len(sys.argv) > 1 else "all"
HIFLD = "https://services1.arcgis.com/Hp6G80Pky0om7QvQ/arcgis/rest/services/Electric_Power_Transmission_Lines/FeatureServer/0/query?"
line = load_i71()
posts = {round(float(r["mile"])): r for r in csv.DictReader(open(os.path.join(HERE, "i71_mileposts.csv"), encoding="utf-8"))}
near = {r["site_id"][:8]: r for r in csv.DictReader(open(os.path.join(RAW, "near_i71.csv"), encoding="utf-8"))}
auth = {r["site_id"][:8]: r for r in csv.DictReader(open(os.path.join(RAW, "siteohio_24.csv"), encoding="utf-8"))}


def have(name):
    return os.path.exists(os.path.join(RAW, name))


def save(name, obj):
    with open(os.path.join(RAW, name), "w", encoding="utf-8") as h:
        json.dump(obj, h, indent=1)


EXITS = json.load(open(os.path.join(RAW, "exit_points.json"), encoding="utf-8"))
ONLY_PICKS = "picks" in sys.argv
points = []
for p in csv.DictReader(open(os.path.join(HERE, "sites_pick.csv"), encoding="utf-8")):
    if p["id8"]:
        r = near.get(p["id8"]) or auth[p["id8"]]
        lat, lon, name, sid = float(r["lat"]), float(r["lon"]), r["name"], r["site_id"]
    else:                                   # no listing: put the point on the highway mile marker by the exit
        m = EXITS[p["key"]]                # a spot on the cross road by the exit, from place_exit_sites.py
        lat, lon, name, sid = m["lat"], m["lon"], "", ""
    mile, off = nearest_on_i71(line, lon, lat)
    points.append({"key": p["key"], "pick": p["pick"], "name": name, "site_id": sid, "lat": lat, "lon": lon,
                   "i71_mile": round(mile, 1), "miles_from_i71": round(off, 2), "note": p["note"]})
with open(os.path.join(RAW, "points.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, fieldnames=list(points[0]))
    w.writeheader()
    w.writerows(points)


def seg_miles(px, py, path):
    best = 1e9
    pts = [xy(x, y) for x, y in path]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L)) if L else 0.0
        best = min(best, math.hypot(px - (x1 + t * dx), py - (y1 + t * dy)))
    return best


for p in points:
    k = p["key"]
    if ONLY_PICKS and p["pick"] != "yes":
        continue
    if WHAT in ("all", "listing") and p["site_id"] and not have(f"listing_{k}.json"):
        d = zp.listing(p["site_id"])
        attrs = [{"group": g["groupName"], "name": a["attributeName"], "value": a["value"], "label": a["label"],
                  "suffix": (a.get("suffix") or "").strip()} for g in d["siteAttributes"] if g["groupName"] != "Broker Contact"
                 for a in g["attributes"] if a["value"] not in (None, "")]
        det = {x: d["details"].get(x) for x in ("name", "street1", "cityName", "countyName", "zipcode", "minSize", "maxSize",
                                                  "dateAdded", "dateModified", "description", "isFeatured", "lat", "lng")}
        save(f"listing_{k}.json", {"link": zp.page_url(p["site_id"]), "details": det, "attributes": attrs,
                                   "papers": [a["label"] for a in d.get("attachments", [])]})
        print("listing", k)
    for what, kind, keep in (("labor", 2, ("POPCY", "LBFCYLBF2", "LBFCYEMPL", "LBFCYUNEM")),
                             ("jobs", 1, ("BUSCYEMP", "EMPCYMANUF", "BUSCYEST"))):
        if WHAT in ("all", what) and not have(f"{what}_{k}.json"):
            try:
                d = zp.drive_time_report(kind, p["lat"], p["lon"], 45)
                row = d["data"][0]
                save(f"{what}_{k}.json", {"minutes": 45, "lat": p["lat"], "lon": p["lon"], **{x: row[x] for x in keep},
                                          "source": "Applied Geographic Solutions 2026 through https://properties.zoomprospector.com/OHIO"})
                print(what, k, {x: row[x] for x in keep}, flush=True)
            except Exception as e:
                print(what, k, "FAILED", e)
    if WHAT in ("all", "power") and not have(f"power_{k}.json"):
        q = {"where": "1=1", "geometry": f"{p['lon']},{p['lat']}", "geometryType": "esriGeometryPoint", "inSR": 4326,
             "spatialRel": "esriSpatialRelIntersects", "distance": 5, "units": "esriSRUnit_StatuteMile", "outSR": 4326,
             "outFields": "VOLTAGE,VOLT_CLASS,OWNER,STATUS,SUB_1,SUB_2", "returnGeometry": "true", "geometryPrecision": 4, "f": "json"}
        try:
            with urllib.request.urlopen(HIFLD + urllib.parse.urlencode(q), timeout=120) as r:
                d = json.load(r)
            px, py = xy(p["lon"], p["lat"])
            lines = []
            for f in d.get("features", []):
                a = f["attributes"]
                dist = min(seg_miles(px, py, path) for path in f["geometry"]["paths"])
                lines.append({"miles": round(dist, 2), "kv": a["VOLTAGE"], "class": a["VOLT_CLASS"], "owner": a["OWNER"],
                              "status": a["STATUS"], "from": a["SUB_1"], "to": a["SUB_2"]})
            lines.sort(key=lambda x: x["miles"])
            save(f"power_{k}.json", {"within_miles": 5, "lines": lines[:12], "count": len(lines),
                                     "source": "HIFLD Electric Power Transmission Lines, " + HIFLD.split("/query")[0]})
            print("power", k, len(lines), lines[:2])
        except Exception as e:
            print("power", k, "FAILED", e)
print("done:", len(points), "points")
