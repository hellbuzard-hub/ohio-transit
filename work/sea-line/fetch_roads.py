"""Gets road shapes and ground heights for each way from Columbus to the sea, and saves them in data/. Needs a network; sea.py does not.

Run: python3 work/sea-line/fetch_roads.py            Saves after every request, so it can be stopped and run again.
Sources (small JSON queries, nothing else sent but points and road numbers)
  Road shapes: OpenStreetMap through the public OSRM router, https://router.project-osrm.org
  Heights:     US Geological Survey 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer
Writes: data/road_<name>.json (miles, lon, lat, road number) and data/height_<name>.csv (mile, lon, lat, feet), a point every quarter mile
"""
import csv
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(HERE, "data", n)
STEP = 0.25
RICK = (-82.955, 39.815)                                                   # Rickenbacker, south of Columbus
OHIO70, PIKE, CARLISLE = (-82.228169, 39.944008), (-78.622106, 40.018557), (-77.590177, 40.166467)          # points on the eastbound lanes themselves, so no detours
WAYS = {                                                                   # lon, lat of points the route must pass
    "nj_i70_i76_i78": [RICK, OHIO70, PIKE, CARLISLE, (-76.679379, 40.372823), (-76.008519, 40.553034), (-74.155, 40.68)],
    "nj_i70_i76_i95": [RICK, OHIO70, PIKE, CARLISLE, (-74.155, 40.68)],
    "nj_i80": [RICK, (-82.362486, 40.811585), (-81.196092, 41.106033), (-77.793012, 40.972403), (-74.155, 40.68)],
    "philadelphia": [RICK, OHIO70, PIKE, CARLISLE, (-75.14, 39.90)],
    "baltimore_i70": [RICK, OHIO70, PIKE, (-77.152138, 39.36098), (-76.54, 39.255)],
    "baltimore_i68": [RICK, OHIO70, (-80.13881, 39.893792), (-78.466722, 39.678036), (-77.152136, 39.360981), (-76.54, 39.255)],
    "norfolk_i64": [RICK, (-82.618277, 39.054249), (-76.88831, 37.462996), (-76.33, 36.89)],
    "savannah": [RICK, (-81.14, 32.13)],
    "charleston": [RICK, (-79.93, 32.83)],
}


def ask(url, data=None, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": "python-urllib"}), timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print("   again:", str(e)[:70]); time.sleep(3 + 4 * k)
    raise SystemExit("no answer from " + url[:60])


def far(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * k, a[1] - b[1]) * 69.05


def road(name, pts):
    f = D(f"road_{name}.json")
    if os.path.exists(f):
        return json.load(open(f))
    head = lambda a, b: round(math.degrees(math.atan2((b[0] - a[0]) * math.cos(math.radians(a[1])), b[1] - a[1]))) % 360
    face = [""] + [f"{head(pts[i - 1], pts[i + 1])},75" for i in range(1, len(pts) - 1)] + [""]      # each middle point must be passed heading for the sea, so it lands on the right side of the highway
    u = "https://router.project-osrm.org/route/v1/driving/" + ";".join(f"{x},{y}" for x, y in pts) + "?overview=false&steps=true&geometries=geojson&bearings=" + ";".join(face)
    r = ask(u)["routes"][0]
    out, m = [], 0.0
    for leg in r["legs"]:
        for s in leg["steps"]:
            c = s["geometry"]["coordinates"]
            for i, p in enumerate(c):
                if out and i == 0 and p == out[-1][1:3]:
                    continue
                m += far(out[-1][1:3], p) if out else 0
                out.append([round(m, 4), p[0], p[1], s.get("ref") or s.get("name") or ""])
    k = r["distance"] / 1609.344 / m                                        # settle to the router's own miles
    out = [[round(a * k, 4), x, y, n] for a, x, y, n in out]
    d = {"name": name, "miles": r["distance"] / 1609.344, "drive_hours": r["duration"] / 3600, "points": out}
    json.dump(d, open(f, "w"), separators=(",", ":"))
    print(f"{name}: {d['miles']:.0f} miles, {len(out)} points")
    return d


def at(P, m, j=[0]):
    lo, hi = 0, len(P) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if P[mid][0] <= m: lo = mid
        else: hi = mid
    a, b = P[lo], P[hi]; t = 0 if b[0] == a[0] else (m - a[0]) / (b[0] - a[0])
    return round(a[1] + t * (b[1] - a[1]), 6), round(a[2] + t * (b[2] - a[2]), 6)


def heights(name, d):
    f = D(f"height_{name}.csv"); have = {}
    if os.path.exists(f):
        for r in csv.DictReader(open(f)): have[r["mile"]] = r
    want = [f"{i * STEP:.2f}" for i in range(int(d["miles"] / STEP) + 1)]
    todo = [m for m in want if m not in have]
    parts = [todo[i:i + 80] for i in range(0, len(todo), 80)]

    def one(part):
        pts = [at(d["points"], float(m)) for m in part]
        q = {"geometry": json.dumps({"points": pts, "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true", "interpolation": "RSP_BilinearInterpolation", "f": "json"}
        s = ask("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples", urllib.parse.urlencode(q).encode()).get("samples", [])
        return [(part[x["locationId"]], pts[x["locationId"]], x["value"]) for x in s if x["value"] not in ("NoData", None, "")]

    with ThreadPoolExecutor(4) as pool:
        for got in pool.map(one, parts):
            for m, p, v in got: have[m] = {"mile": m, "lon": p[0], "lat": p[1], "feet": f"{float(v) / 0.3048:.1f}"}
            with open(f, "w", newline="") as h:
                w = csv.DictWriter(h, ["mile", "lon", "lat", "feet"]); w.writeheader(); w.writerows(sorted(have.values(), key=lambda r: float(r["mile"])))
    print(f"  {name}: {len(have)} of {len(want)} heights"); sys.stdout.flush()


if __name__ == "__main__":
    only = sys.argv[1:]
    for n, p in WAYS.items():
        if only and n not in only: continue
        d = road(n, p)
        if n not in ("savannah", "charleston"): heights(n, d)
