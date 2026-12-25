"""Ground heights along two lines one mile to each side of I-71, every 0.1 mile, for the parts of the first line that run in the highway's middle.
Run: python3 work/lead/worries/fetch_side.py     Needs a network. A few minutes; saves as it goes, run again to fill gaps.
Source: US Geological Survey 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer (the same service work/line-engineer/fetch_ground.py used)
Writes: side_ground.csv   side, route_mile, lon, lat, ground_ft   (route_mile as in work/lead/power_route/data/i71_grade.csv; side = west or east)"""
import csv, json, math, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "side_ground.csv"); OFF = 1.0
URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"
R = list(csv.DictReader(open(os.path.join(H, "..", "power_route", "data", "i71_grade.csv")))); mi, lon, lat = (np.array([float(r[k]) for r in R]) for k in ("mile", "lon", "lat"))
kx = 69.17 * math.cos(math.radians(40.2)); x, y = lon * kx, lat * 69.0; k = np.hanning(43); k /= k.sum()      # miles; the direction is smoothed over about 4 miles so the side line has no kinks
sm = lambda v: np.convolve(np.pad(v, 21, mode="reflect", reflect_type="odd"), k, "valid"); sx, sy = sm(x), sm(y); tx, ty = np.gradient(sx), np.gradient(sy); L = np.hypot(tx, ty); nx, ny = -ty / L, tx / L       # left of travel, going north: west
want = [(s, i) for s, sg in (("west", 1), ("east", -1)) for i in range(len(mi)) if mi[i] <= 68.3 or mi[i] >= 134.8]; at = lambda s, i: ((sx[i] + (1 if s == "west" else -1) * OFF * nx[i]) / kx, (sy[i] + (1 if s == "west" else -1) * OFF * ny[i]) / 69.0)
done = {}
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT)): done[r["side"], r["route_mile"]] = r
todo = [(s, i) for s, i in want if (s, f"{mi[i]:.1f}") not in done]; print(len(want), "points,", len(todo), "to fetch", flush=True)
def get(part):
    pts = [at(s, i) for s, i in part]; q = {"geometry": json.dumps({"points": [list(map(float, p)) for p in pts], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true", "f": "json"}
    for _ in range(4):
        try:
            d = json.load(urllib.request.urlopen(URL, data=urllib.parse.urlencode(q).encode(), timeout=180)); out = []
            for z in d["samples"]:
                if z["value"] not in ("NoData", None, ""): j = z["locationId"]; s, i = part[j]; out.append(dict(side=s, route_mile=f"{mi[i]:.1f}", lon=f"{pts[j][0]:.6f}", lat=f"{pts[j][1]:.6f}", ground_ft=f"{float(z['value']) / .3048:.1f}"))
            return out
        except Exception as e: print("  try again:", str(e)[:80], flush=True); time.sleep(4)
    return []
parts = [todo[i:i + 60] for i in range(0, len(todo), 60)]
with ThreadPoolExecutor(3) as ex:
    for n, got in enumerate(ex.map(get, parts)):
        for r in got: done[r["side"], r["route_mile"]] = r
        if n % 6 == 5 or n == len(parts) - 1:
            with open(OUT, "w", newline="") as f: w = csv.DictWriter(f, ["side", "route_mile", "lon", "lat", "ground_ft"]); w.writeheader(); w.writerows(sorted(done.values(), key=lambda r: (r["side"], float(r["route_mile"]))))
            print("saved", len(done), "of", len(want), flush=True)
