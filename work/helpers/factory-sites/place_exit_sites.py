"""Where no site is listed, put the point on the main local road beside the I-71 exit, not on the freeway itself.

Run: python3 place_exit_sites.py     (needs the internet; asks OpenStreetMap for the exit and the roads around it)
Writes raw/exit_points.json. A point on the freeway makes the drive-time tool count one direction only.
Source: OpenStreetMap through https://overpass-api.de (map data (c) OpenStreetMap contributors).
"""
import csv, json, os, urllib.parse, urllib.request
from geo import load_i71, nearest_on_i71, miles

HERE = os.path.dirname(os.path.abspath(__file__))
line = load_i71()
posts = {round(float(r["mile"])): r for r in csv.DictReader(open(os.path.join(HERE, "i71_mileposts.csv"), encoding="utf-8"))}
out = {}
for p in csv.DictReader(open(os.path.join(HERE, "sites_pick.csv"), encoding="utf-8")):
    if p["id8"]:
        continue
    m = posts[int(p["at_mile"])]
    lat, lon = float(m["lat"]), float(m["lon"])
    q = f"""[out:json][timeout:60];
node["highway"="motorway_junction"](around:3000,{lat},{lon})->.j;
way(around.j:900)["highway"~"^(primary|secondary|tertiary|trunk)$"];
out tags geom; .j out;"""
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "ohio-freight-study-script"})
    d = json.load(urllib.request.urlopen(req, timeout=90))
    nodes = [e for e in d["elements"] if e["type"] == "node"]
    exits = sorted({e["tags"].get("ref", "?") for e in nodes})
    exit_mile = sum(nearest_on_i71(line, e["lon"], e["lat"])[0] for e in nodes) / len(nodes)
    best = None
    for w in (e for e in d["elements"] if e["type"] == "way"):
        for g in w["geometry"]:
            mile, off = nearest_on_i71(line, g["lon"], g["lat"])
            # want a spot on the cross road a quarter to half a mile from the freeway, right at the exit
            if abs(mile - exit_mile) <= 0.7 and 0.25 <= off <= 0.5 and (best is None or abs(off - 0.35) < abs(best["miles_from_i71"] - 0.35)):
                best = {"lat": round(g["lat"], 5), "lon": round(g["lon"], 5), "i71_mile": round(mile, 1), "miles_from_i71": round(off, 2),
                        "road": w["tags"].get("ref") or w["tags"].get("name"), "road_name": w["tags"].get("name"), "exits_found": exits}
    out[p["key"]] = best
    print(p["key"], best)
with open(os.path.join(HERE, "raw", "exit_points.json"), "w", encoding="utf-8") as h:
    json.dump(out, h, indent=1)
