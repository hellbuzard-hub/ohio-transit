"""How flat is each site? Reads ground height from the USGS 3DEP map on a grid, writes mega_flat.json.
A cell counts as easy ground when the four corners of a 660 ft square (10 acres) differ by 15 ft or less (15 ft is a guess)."""
import json, math, urllib.parse, urllib.request
U = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"
S = {"Jeffersonville": (-83.600, 39.605), "Conesville": (-81.862, 40.180), "Conneaut": (-80.555, 41.945), "Haverhill": (-82.825, 38.590), "Piketon": (-83.000, 39.010), "Lorain": (-82.125, 41.450)}
N = 25; step = 660 / 5280; out = {}
for n, (x, y) in S.items():
    kx, ky = step / 69.17 / math.cos(math.radians(y)), step / 69.0
    pts = [[x + (i - N // 2) * kx, y + (j - N // 2) * ky] for j in range(N) for i in range(N)]; z = {}
    for a in range(0, len(pts), 125):
        g = {"points": pts[a:a + 125], "spatialReference": {"wkid": 4326}}
        q = urllib.parse.urlencode({"geometry": json.dumps(g), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true", "f": "json"}).encode()
        d = json.load(urllib.request.urlopen(urllib.request.Request(U, data=q, headers={"User-Agent": "Mozilla/5.0"}), timeout=40))
        for s in d.get("samples", []):
            try: z[a + s["locationId"]] = float(s["value"]) * 3.28084
            except ValueError: pass
    ok = tot = 0
    for j in range(N - 1):
        for i in range(N - 1):
            c = [z.get(j * N + i), z.get(j * N + i + 1), z.get((j + 1) * N + i), z.get((j + 1) * N + i + 1)]
            if None in c: continue
            tot += 1; ok += max(c) - min(c) <= 15
    v = sorted(z.values()); out[n] = {"cells": tot, "easy_pct": round(100 * ok / max(tot, 1)), "easy_acres_of_5760": ok * 10, "low_ft": round(v[0]), "high_ft": round(v[-1])}
    print(n, out[n], flush=True)
json.dump(out, open("work/factory-planner/mega_flat.json", "w"), indent=1)
