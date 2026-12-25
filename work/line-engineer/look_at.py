"""Saves an air photo of any spot in Ohio, with the planned farmland route drawn on it in red if it passes.

Run: python3 work/line-engineer/look_at.py -82.71 40.11 out.svg [feet across=16000] [px=900]      Needs numpy and a network.
Source: the State of Ohio's own air photos (OGRIP), the same service look.py uses.
"""
import base64
import json
import math
import os
import sys
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "look.py"), encoding="utf-8").read()
URL = next(w for w in src.replace("'", '"').split('"') if w.startswith("http") and "exportImage" in w or w.startswith("http") and "/export" in w)
lon, lat = float(sys.argv[1]), float(sys.argv[2])
out = sys.argv[3]
feet = float(sys.argv[4]) if len(sys.argv) > 4 else 16000
px = int(sys.argv[5]) if len(sys.argv) > 5 else 900
dlat = feet / 364500 / 2
dlon = dlat / math.cos(math.radians(lat))
box = (lon - dlon, lat - dlat, lon + dlon, lat + dlat)
q = {"bbox": ",".join(map(str, box)), "bboxSR": 4326, "imageSR": 4326, "size": f"{px},{px}", "format": "jpg", "f": "image"}
img = urllib.request.urlopen(URL.split("?")[0] + "?" + urllib.parse.urlencode(q), timeout=120).read()
P = np.array(json.load(open(os.path.join(HERE, "data", "bypass_line.json")))["points"])
x, y = (P[:, 1] - box[0]) / (2 * dlon) * px, (box[3] - P[:, 2]) / (2 * dlat) * px
near = (x > -px) & (x < 2 * px) & (y > -px) & (y < 2 * px)
line = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(x[near], y[near]))
open(out, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 {px} {px}"><image width="{px}" height="{px}" href="data:image/jpeg;base64,{base64.b64encode(img).decode()}"/>'
                     f'<polyline points="{line}" fill="none" stroke="red" stroke-width="3"/></svg>')
print(f"{feet:.0f} ft across, {feet / px:.1f} ft a pixel, {len(img)} bytes of photo, saved {out}")
