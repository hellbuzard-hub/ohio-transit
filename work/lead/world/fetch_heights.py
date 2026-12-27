"""Ground heights for the 3D world: a height every 50 m on the same 1 km tiles build_world.py uses, about a mile to each side of the line.
Run: python3 work/lead/world/fetch_heights.py first | toledo | dayton       Saves as it goes; run again to fill what is missing.
Source, public, read only: U.S. Geological Survey, 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer
Writes data/heights_<line>.npz: tiles (n, 2), h (n, 21, 21) in meters."""
import os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import build_world as BW
U = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"; SQ, PX = .1, 400
def get(t):
    p = SQ / PX; x0, y0 = t[0] * SQ - 2 * p, t[1] * SQ - 2 * p; w = PX + 4; q = {"bbox": f"{x0:.6f},{y0:.6f},{x0 + w * p:.6f},{y0 + w * p:.6f}", "bboxSR": 4326, "imageSR": 4326, "size": f"{w},{w}", "format": "bsq", "pixelType": "F32", "interpolation": "RSP_BilinearInterpolation", "adjustAspectRatio": "false", "f": "image"}
    for k in range(4):
        try:
            a = np.frombuffer(urllib.request.urlopen(urllib.request.Request(U, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"}), timeout=60).read()[:w * w * 4], dtype="<f4").reshape(w, w)
            if a.min() < -500 or a.max() > 2000: raise ValueError("odd heights")
            return t, x0, y0 + w * p, a.copy()
        except Exception as e: print("  again:", str(e)[:70], flush=True); time.sleep(2 + 2 * k)
    return t, None, None, None
def main(name):
    T = BW.line_of(name); I, J, _ = BW.tiles_of(T); g = np.arange(21) * 50.0; e = (I[:, None, None] * BW.TILE + g[None, None, :]).repeat(21, 1); n = (J[:, None, None] * BW.TILE + g[None, :, None]).repeat(21, 2); lon, lat = BW.inv(e, n); H = np.full(e.shape, np.nan, np.float32); f = os.path.join(BW.H, "data", f"heights_{name}.npz")
    if os.path.exists(f):
        z = np.load(f); at = {tuple(t): k for k, t in enumerate(z["tiles"])}
        for k, t in enumerate(zip(I, J)):
            if t in at: H[k] = z["h"][at[t]]
    tx, ty = np.floor(lon / SQ).astype(int), np.floor(lat / SQ).astype(int); m = np.isnan(H); left = sorted({(int(a), int(b)) for a, b in zip(tx[m], ty[m])}); print(f"{name}: {len(I)} tiles, {len(left)} squares to fetch", flush=True); t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        for c, (t, x0, y1, a) in enumerate(ex.map(get, left)):
            if a is None: continue
            w = np.nonzero((tx == t[0]) & (ty == t[1])); u = (y1 - lat[w]) / (SQ / PX) - .5; v = (lon[w] - x0) / (SQ / PX) - .5; a0, b0 = np.clip(u.astype(int), 0, PX + 2), np.clip(v.astype(int), 0, PX + 2); p, q = u - a0, v - b0
            H[w] = a[a0, b0] * (1 - p) * (1 - q) + a[a0 + 1, b0] * p * (1 - q) + a[a0, b0 + 1] * (1 - p) * q + a[a0 + 1, b0 + 1] * p * q
            if c % 15 == 14 or c == len(left) - 1: np.savez_compressed(f, tiles=np.column_stack([I, J]), h=H); print(f"  {c + 1} of {len(left)}, {time.time() - t0:.0f} s, {np.isnan(H).mean():.0%} still blank", flush=True)
if __name__ == "__main__": main(sys.argv[1])
