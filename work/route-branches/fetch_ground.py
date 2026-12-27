"""Ground heights in fine detail, a dot every 90 ft or so, within 2.3 miles of the rough path of each branch. Saved square by square in data/parts, so a stopped fetch picks up where it was.
Run: python3 work/route-branches/fetch_ground.py toledo | dayton      Source: USGS 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from geo import *
from fetch_coarse import square
TILE, PX = .1, 400; PD = D("parts"); name = lambda t: os.path.join(PD, f"g_{t[0]}_{t[1]}.npy")
def squares(b, wide=2.3):
    r = json.load(open(D(f"coarse_path_{b}.json"))); F = Flat(b); L = shapely.union_all([LineString(F.pts(q["line"])) for q in (r[:1] if b == "toledo" else r[-5:-3] + r[3:5])]).buffer(wide); x0, y0, x1, y1 = L.bounds; (a0, b0), (a1, b1) = F.ll(x0, y0), F.ll(x1, y1); out = []
    for i in range(int(np.floor(a0 / TILE)), int(np.floor(a1 / TILE)) + 1):
        for j in range(int(np.floor(b0 / TILE)), int(np.floor(b1 / TILE)) + 1):
            (u0, v0), (u1, v1) = F.xy(i * TILE, j * TILE), F.xy((i + 1) * TILE, (j + 1) * TILE)
            if L.intersects(shapely.box(u0, v0, u1, v1)): out.append((i, j))
    return out
def get(t):
    if os.path.exists(name(t)): return 0
    p = TILE / PX; x0, y0 = t[0] * TILE - 2 * p, t[1] * TILE - 2 * p; w = PX + 4; a = square(x0, y0, x0 + w * p, y0 + w * p, w, w); np.save(name(t), np.round(np.where(a > -500, a / .3048, 0) * 10).astype(np.int16)); return 1
class Ground:
    """height in feet anywhere inside the fetched squares; blank outside"""
    def __init__(self): self.t = {}
    def at(self, lon, lat):
        lon, lat = np.asarray(lon, float), np.asarray(lat, float); sh = lon.shape; lon, lat = lon.ravel(), lat.ravel(); out = np.full(len(lon), np.nan); tx, ty = np.floor(lon / TILE).astype(int), np.floor(lat / TILE).astype(int); p = TILE / PX; key = tx * 10000 + ty
        for k in np.unique(key):
            u = np.flatnonzero(key == k); t = (int(tx[u[0]]), int(ty[u[0]]))
            if t not in self.t: self.t[t] = np.load(name(t)).astype(np.float32) / 10 if os.path.exists(name(t)) else None
            a = self.t[t]
            if a is None: continue
            x0, y1 = t[0] * TILE - 2 * p, t[1] * TILE - 2 * p + (PX + 4) * p; r, c = (y1 - lat[u]) / p - .5, (lon[u] - x0) / p - .5; r0, c0 = np.clip(r.astype(int), 0, PX + 2), np.clip(c.astype(int), 0, PX + 2); fr, fc = r - r0, c - c0; out[u] = a[r0, c0] * (1 - fr) * (1 - fc) + a[r0 + 1, c0] * fr * (1 - fc) + a[r0, c0 + 1] * (1 - fr) * fc + a[r0 + 1, c0 + 1] * fr * fc
        return out.reshape(sh)
if __name__ == "__main__":
    t0 = time.time(); S = squares(sys.argv[1]); left = [t for t in S if not os.path.exists(name(t))]; print(len(S), "squares,", len(left), "to fetch", flush=True)
    with ThreadPoolExecutor(3) as ex:
        for n, _ in enumerate(ex.map(get, left)):
            if n % 10 == 9: print(f"  {n + 1} of {len(left)}, {time.time() - t0:.0f} s", flush=True)
    print(f"done, {time.time() - t0:.0f} s")
