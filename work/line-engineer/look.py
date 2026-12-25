"""Saves an aerial photo of I-71 at a given highway mile, so a person can check a spot by eye.

Run: python3 work/line-engineer/look.py 150.0 out.png [feet_across=300] [pixels=700]
The photo is square, north up, centred between the two roadways. A white bar at the bottom left is 100 ft long.
Photos: Ohio Statewide Imagery Program, https://maps.ohio.gov/image/rest/services/osip_most_current/ImageServer
"""
import json
import math
import os
import sys
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
C = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape.json"))))
N = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape_N.json"))))
FT_LAT = 364_567.0


def middle(m):
    """Point half way between the northbound line at mile m and the nearest point of the southbound line."""
    lon, lat = np.interp(m, C[:, 0], C[:, 1]), np.interp(m, C[:, 0], C[:, 2])
    k = math.cos(math.radians(lat))
    X, Y = (N[:, 1] - lon) * k * FT_LAT, (N[:, 2] - lat) * FT_LAT
    sx, sy = np.diff(X), np.diff(Y)
    t = np.clip(-(X[:-1] * sx + Y[:-1] * sy) / np.maximum(sx * sx + sy * sy, 1e-9), 0, 1)
    px, py = X[:-1] + t * sx, Y[:-1] + t * sy
    j = int(np.hypot(px, py).argmin())
    return lon + px[j] / 2 / k / FT_LAT, lat + py[j] / 2 / FT_LAT


def photo(lon, lat, side_ft, px, fmt="png"):
    R = 6378137.0
    x, y = math.radians(lon) * R, math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R
    h = side_ft / 2 * 0.3048 / math.cos(math.radians(lat))
    q = dict(bbox=f"{x-h},{y-h},{x+h},{y+h}", bboxSR=3857, imageSR=3857, size=f"{px},{px}", format=fmt,
             interpolation="RSP_BilinearInterpolation", f="image")
    u = "https://maps.ohio.gov/image/rest/services/osip_most_current/ImageServer/exportImage?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(u, timeout=90) as r:
        return r.read()


if __name__ == "__main__":
    m, out = float(sys.argv[1]), sys.argv[2]
    side = float(sys.argv[3]) if len(sys.argv) > 3 else 300
    px = int(sys.argv[4]) if len(sys.argv) > 4 else 700
    lon, lat = middle(m)
    open(out, "wb").write(photo(lon, lat, side, px, "jpgpng"))
    print(f"mile {m}: {lon:.6f}, {lat:.6f}, {side:.0f} ft across, {px} px, {side/px:.2f} ft per pixel -> {out}")
