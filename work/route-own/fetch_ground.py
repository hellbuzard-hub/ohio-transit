"""Ground heights for the whole strip beside I-71, 2.2 miles west to 3 miles east, so a route can be moved without asking the server again.
Run: python3 work/route-own/fetch_ground.py       Needs a network. About three minutes. Saves as it goes; run again to fill gaps.
Source: US Geological Survey, 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer (the service work/line-engineer/fetch_ground.py used), read as a picture with a dot every 80 ft or so.
Writes: data/ground.npz   s, n, ground_ft[s, n]: a height every tenth of a mile along and every 106 ft across (NaN where not asked for)"""
import json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from base import *
U = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"; TILE, PX = .1, 400
s = np.round(np.arange(0, 227.05, .1), 1); n = np.round(np.arange(-2.2, 3.001, .02), 2); OUT = D("ground.npz")
SS, NN = np.meshgrid(s, n, indexing="ij"); want = np.where((SS <= 74) | ((SS >= 126) & (SS <= 218)), True, (abs(NN) <= .6) & (SS < 126))          # half a mile each side is enough round Columbus
lon, lat = ll(SS, NN); G = np.full(SS.shape, np.nan, np.float32)
if os.path.exists(OUT):
    z = np.load(OUT)
    if z["ground_ft"].shape == (len(s), len(n)): G = z["ground_ft"].copy()
tx, ty = np.floor(lon / TILE).astype(int), np.floor(lat / TILE).astype(int); left = sorted({(int(a), int(b)) for a, b in zip(tx[want & np.isnan(G)], ty[want & np.isnan(G)])}); print(len(left), "squares to fetch", flush=True)
def get(t):
    p = TILE / PX; x0, y0 = t[0] * TILE - 2 * p, t[1] * TILE - 2 * p; w = PX + 4; q = {"bbox": f"{x0:.6f},{y0:.6f},{x0 + w * p:.6f},{y0 + w * p:.6f}", "bboxSR": 4326, "imageSR": 4326, "size": f"{w},{w}", "format": "bsq", "pixelType": "F32", "interpolation": "RSP_BilinearInterpolation", "adjustAspectRatio": "false", "f": "image"}
    for k in range(4):
        try:
            b = urllib.request.urlopen(U, data=urllib.parse.urlencode(q).encode(), timeout=120).read(); a = np.frombuffer(b[:w * w * 4], dtype="<f4").reshape(w, w)
            if a.min() < -500 or a.max() > 2000: raise ValueError("odd heights")
            return t, x0, y0 + w * p, a.copy()
        except Exception as e: print("  try again:", str(e)[:70], flush=True); time.sleep(3)
    return t, None, None, None
with ThreadPoolExecutor(3) as ex:
    for c, (t, x0, y1, a) in enumerate(ex.map(get, left)):
        if a is None: continue
        i, j = np.nonzero((tx == t[0]) & (ty == t[1]) & want); u = (y1 - lat[i, j]) / (TILE / PX) - .5; v = (lon[i, j] - x0) / (TILE / PX) - .5; u0, v0 = np.clip(u.astype(int), 0, PX + 2), np.clip(v.astype(int), 0, PX + 2); fu, fv = u - u0, v - v0
        G[i, j] = (a[u0, v0] * (1 - fu) * (1 - fv) + a[u0 + 1, v0] * fu * (1 - fv) + a[u0, v0 + 1] * (1 - fu) * fv + a[u0 + 1, v0 + 1] * fu * fv) / .3048
        if c % 20 == 19 or c == len(left) - 1:
            np.savez_compressed(OUT, s=s, n=n, ground_ft=G); print(f"{c + 1} of {len(left)} squares; {np.isnan(G[want]).mean():.0%} of the strip still blank", flush=True)
