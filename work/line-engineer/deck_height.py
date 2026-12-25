"""TRIED AND NOT USED. On five bridges with a known height it was right on two and wrong by about 10 ft on three, so its answer proves nothing.
The bridge at mile 155.06 stays "no height on record" in every table until someone measures it.

Estimates the height of one bridge that has no height on record (State Route 314 over I-71, mile 155.06).

How: the ground model shows the crossing road's banks at both ends of the bridge, which sit at deck level, and the I-71 lanes below.
     Deck level less lane level = clear height + depth of the beams. The same sum on newer bridges with a known height gives the depth of the beams.
Run: python3 work/line-engineer/deck_height.py       Needs numpy and a network. About 3 minutes.
Sources: USGS 3D Elevation Program (as in fetch_ground.py); ODOT road inventory for the line of the crossing road.
Writes: data/deck_height.csv. This is an estimate, good to about a foot. It does not replace a tape measure.
"""
import csv
import json
import math
import os
import statistics
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROAD = "https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0/query"
GROUND = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"
FT = 364567.0
C = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape.json"))))
N = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape_N.json"))))


def post(url, q):
    return json.load(urllib.request.urlopen(url, data=urllib.parse.urlencode(q).encode(), timeout=170))


def heights(pts):
    d = post(GROUND, {"geometry": json.dumps({"points": pts, "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true", "f": "json"})
    out = [None] * len(pts)
    for s in d["samples"]:
        if s["value"] not in ("NoData", "", None):
            out[s["locationId"]] = float(s["value"]) / 0.3048
    return out


def one(lon, lat, mile):
    k = math.cos(math.radians(lat))
    loc = lambda P: np.column_stack([(P[:, 0] - lon) * k * FT, (P[:, 1] - lat) * FT])
    q = {"geometry": f"{lon - .003},{lat - .003},{lon + .003},{lat + .003}", "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outSR": 4326, "outFields": "NLF_ID,ROUTE_TYPE", "returnGeometry": "true", "f": "json"}
    best = None
    main = loc(C[:, 1:3])
    i = int(np.hypot(*main.T).argmin())
    along = main[min(i + 3, len(main) - 1)] - main[max(i - 3, 0)]
    along = along / np.hypot(*along)                          # which way I-71 runs here
    for f in post(ROAD, q)["features"]:
        if f["attributes"]["ROUTE_TYPE"] not in ("SR", "US", "CR", "TR", "MR"):
            continue
        for part in f["geometry"]["paths"]:
            P = loc(np.array([p[:2] for p in part]))
            for a, b in zip(P[:-1], P[1:]):
                t = np.clip(-(a @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)
                d = np.hypot(*(a + t * (b - a)))
                if abs((b - a) @ along) > 0.75 * np.hypot(*(b - a)):
                    continue                                  # runs beside I-71, does not cross it
                if best is None or d < best[0]:
                    best = (d, P)
    if best is None or best[0] > 60:
        raise ValueError("no crossing road found in the road file")
    P = best[1]
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    j = int(np.hypot(*P.T).argmin())
    fine = np.arange(0, seg[-1], 5.0)
    X = np.column_stack([np.interp(fine, seg, P[:, i]) for i in (0, 1)])
    mid = int(np.hypot(*X.T).argmin())
    back = lambda v: [lon + v[0] / k / FT, lat + v[1] / FT]
    off = [d for d in range(-300, 301, 15)]
    road = [back(X[min(max(mid + int(d / 5), 0), len(X) - 1)]) for d in off]
    lanes = []
    for d in (-.045, -.038, -.030, .030, .038, .045):                                             # 160 to 240 ft up and down I-71, clear of the bridge itself
        p = [float(np.interp(mile + d, C[:, 0], C[:, j])) for j in (1, 2)]
        q = min(((x, y) for x, y in N[:, 1:3]), key=lambda v: (v[0] - p[0]) ** 2 + (v[1] - p[1]) ** 2)
        lanes += [p, list(q)]
    h = heights(road + lanes)
    return off, h[:len(road)], [v for v in h[len(road):] if v is not None]


if __name__ == "__main__":
    B = {float(r["i71_mile"]): r for r in csv.DictReader(open(os.path.join(HERE, "from_helper", "bridges_over.csv"), encoding="utf-8")) if r["passes_over"].startswith("I-71 main")}
    pick = [155.06] + [m for m in sorted(B) if 139 < m < 231 and B[m]["year_built"] and int(float(B[m]["year_built"])) >= 1995 and B[m]["lowest_height_ft"] and B[m]["kind"] == "road"][:9]
    rows, depth = [], []
    for m in pick:
        r = B[m]
        try:
            off, h, lanes = one(float(r["lon"]), float(r["lat"]), m)
        except Exception as e:
            print(m, "skipped:", str(e)[:80])
            continue
        west, east = [[v for d, v in zip(off, h) if v is not None and lo <= d <= hi] for lo, hi in ((-300, -120), (120, 300))]
        low = statistics.median(lanes)
        deck = (max(west) + max(east)) / 2                                                       # the banks' tops, just past the ends of the bridge
        known = float(r["lowest_height_ft"]) if r["lowest_height_ft"] else None
        up = deck - low
        rows.append({"i71_mile": m, "bridge": r["on_top"], "built": r["year_built"], "deck_over_lanes_ft": round(up, 1), "height_on_record_ft": known or "", "beams_ft": round(up - known, 1) if known else ""})
        if known:
            depth.append(up - known)
        print(rows[-1])
    beams = statistics.median(depth)
    up = rows[0]["deck_over_lanes_ft"]
    est = (up - max(depth), up - beams, up - min(depth))
    print(f"beams and bank error on {len(depth)} known bridges: {min(depth):.1f} to {max(depth):.1f} ft, middle {beams:.1f}")
    print("NOT USED: the test on known bridges failed, see the top of this file.")
    print(f"SR 314 at mile 155.06: about {est[1]:.1f} ft clear (between {est[0]:.1f} and {est[2]:.1f}); the line needs 14.7 ft")
    with open(os.path.join(HERE, "data", "deck_height.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
