"""How far below the lanes does the middle of I-71 sit? Read from the US Geological Survey's laser-measured ground model.

At each spot it takes ground heights on a line square across the highway, every 3 ft, 66 ft each side of the middle.
Why: a bridge's listed height is measured from the lanes. Our rail sits in the middle, which is lower. This says how much lower.

Run: python3 work/line-engineer/median_depth.py 150 150.3 ...      (miles; with no miles it does the list in SPOTS)
     Needs numpy and a network. About 15 s for every 2 spots. Rows already saved are kept.
Source: USGS 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer
Writes: data/median_depth.csv   one row per spot: the heights across (ft, relative to the lower inside lane edge) and a summary
"""
import csv
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "median_depth.csv")
URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"
C = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape.json"))))
N = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape_N.json"))))
FT_LAT = 364_567.0
OFF = np.arange(-66, 66.1, 3.0)          # feet across, minus = toward the southbound road
M_FT = 3.280839895


def frame(m):
    """Middle point between the two roadways at mile m, and the unit vector pointing from southbound to northbound road."""
    lon, lat = np.interp(m, C[:, 0], C[:, 1]), np.interp(m, C[:, 0], C[:, 2])
    k = math.cos(math.radians(lat))
    X, Y = (N[:, 1] - lon) * k * FT_LAT, (N[:, 2] - lat) * FT_LAT
    sx, sy = np.diff(X), np.diff(Y)
    t = np.clip(-(X[:-1] * sx + Y[:-1] * sy) / np.maximum(sx * sx + sy * sy, 1e-9), 0, 1)
    px, py = X[:-1] + t * sx, Y[:-1] + t * sy
    j = int(np.hypot(px, py).argmin())
    gap = math.hypot(px[j], py[j])
    ux, uy = -px[j] / gap, -py[j] / gap                 # from the southbound line toward the northbound line
    return lon + px[j] / 2 / k / FT_LAT, lat + py[j] / 2 / FT_LAT, ux, uy, k, gap


def sample(points):
    g = {"points": [[round(x, 7), round(y, 7)] for x, y in points], "spatialReference": {"wkid": 4326}}
    q = {"geometry": json.dumps(g), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true",
         "interpolation": "RSP_BilinearInterpolation", "f": "json"}
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            z = [None] * len(points)
            for s in d["samples"]:
                try:
                    z[s["locationId"]] = float(s["value"]) * M_FT
                except (KeyError, ValueError):
                    pass
            return z
        except Exception as err:
            print("  retry", attempt + 1, str(err)[:80])
            time.sleep(4 + 8 * attempt)
    return [None] * len(points)


def summary(z, gap):
    """Lane edges are found as the two highest points 20 to 54 ft from the low point of the middle."""
    z = np.array([np.nan if v is None else v for v in z], float)
    mid = np.abs(OFF) <= 24
    if np.isnan(z[mid]).all():
        return None
    c = OFF[mid][np.nanargmin(z[mid])]                   # where the bottom of the middle is
    left, right = (OFF - c <= -20) & (OFF - c >= -54), (OFF - c >= 20) & (OFF - c <= 54)
    edge = min(np.nanmax(z[left]), np.nanmax(z[right]))  # the lower of the two inside roadway edges
    bottom = np.nanmin(z[mid])
    bench = [np.nanmean(z[(s * (OFF - c) >= 5) & (s * (OFF - c) <= 15)]) for s in (-1, 1)]   # ground where each track would go
    return c, edge, edge - bottom, edge - max(bench), edge - min(bench)


SPOTS = [22, 25, 30, 33, 38, 43, 48, 53, 58, 63, 67, 73, 78, 83, 88, 93, 96, 124, 128, 133, 138, 143, 148, 153, 158, 163, 168, 173, 178,
         183, 188, 193, 198, 203, 208, 213, 218, 223, 228, 232]

if __name__ == "__main__":
    miles = [float(a) for a in sys.argv[1:]] or [s + 0.31 for s in SPOTS]      # .31: away from the round-mile bridges
    done = {}
    if os.path.exists(OUT):
        done = {float(r["mile"]): r for r in csv.DictReader(open(OUT))}
    todo = [m for m in miles if m not in done]
    for i in range(0, len(todo), 2):
        part, pts, fr = todo[i:i + 2], [], []
        for m in part:
            lon, lat, ux, uy, k, gap = frame(m)
            fr.append((lon, lat, gap))
            pts += [(lon + o * ux / k / FT_LAT, lat + o * uy / FT_LAT) for o in OFF]
        z = sample(pts)
        for j, m in enumerate(part):
            zz = z[j * len(OFF):(j + 1) * len(OFF)]
            s = summary(zz, fr[j][2])
            if s is None:
                print(f"  mile {m}: no heights came back")
                continue
            c, edge, deep, bench_hi, bench_lo = s
            done[m] = {"mile": m, "lon": round(fr[j][0], 6), "lat": round(fr[j][1], 6), "low_point_offset_ft": c,
                       "bottom_below_lane_edge_ft": round(deep, 2), "track_ground_below_lane_edge_ft_higher_side": round(bench_hi, 2),
                       "track_ground_below_lane_edge_ft_lower_side": round(bench_lo, 2),
                       "profile_ft_rel_lane_edge": " ".join("" if v is None else f"{v - edge:.1f}" for v in zz)}
            print(f"  mile {m:7.2f}: bottom {deep:4.1f} ft below the lower inside lane edge; ground under the tracks {bench_hi:4.1f} to {bench_lo:4.1f} ft below")
        with open(OUT, "w", newline="") as h:
            w = csv.DictWriter(h, list(next(iter(done.values())).keys()))
            w.writeheader()
            w.writerows(done[k] for k in sorted(done))
    print(len(done), "spots saved in", OUT)
