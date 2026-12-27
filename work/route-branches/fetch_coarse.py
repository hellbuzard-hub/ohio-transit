"""A coarse height map of all the land either branch could use, a dot about every 270 ft, for the first search. Run: python3 work/route-branches/fetch_coarse.py     Writes data/coarse_<branch>.npz (lon, lat, ground_ft)
Source: US Geological Survey, 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"""
import time, urllib.parse, urllib.request
import numpy as np
from net import *
U = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
def square(x0, y0, x1, y1, w, h):
    q = {"bbox": f"{x0:.6f},{y0:.6f},{x1:.6f},{y1:.6f}", "bboxSR": 4326, "imageSR": 4326, "size": f"{w},{h}", "format": "bsq", "pixelType": "F32", "interpolation": "RSP_BilinearInterpolation", "adjustAspectRatio": "false", "f": "image"}
    for k in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(U, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"}), timeout=110).read(); a = np.frombuffer(b[:w * h * 4], dtype="<f4").reshape(h, w)
            if a.max() > 3000: raise ValueError("odd heights")
            return a.copy()
        except Exception as e: print("  try again:", str(e)[:80], flush=True); time.sleep(3)
    raise SystemExit("no heights")
if __name__ == "__main__":
    for nm, (x0, x1, y0, y1) in {"dayton": (-84.30, -83.45, 39.50, 39.85), "toledo": (-83.72, -81.70, 40.98, 41.68)}.items():
        if os.path.exists(D(f"coarse_{nm}.npz")): continue
        P = .00075; W_, H_ = int(round((x1 - x0) / P)), int(round((y1 - y0) / P)); G = np.full((H_, W_), np.nan, np.float32); t = time.time()
        for i in range(0, H_, 500):
            for j in range(0, W_, 700): h, w = min(500, H_ - i), min(700, W_ - j); G[i:i + h, j:j + w] = square(x0 + j * P, y1 - (i + h) * P, x0 + (j + w) * P, y1 - i * P, w, h)
        G[G < -500] = np.nan; np.savez_compressed(D(f"coarse_{nm}.npz"), lon=x0 + (np.arange(W_) + .5) * P, lat=y1 - (np.arange(H_) + .5) * P, ground_ft=G / .3048); print(nm, G.shape, f"{np.nanmin(G) / .3048:.0f} to {np.nanmax(G) / .3048:.0f} ft, blank {np.isnan(G).mean():.1%}, {time.time() - t:.0f} s", flush=True)
