"""What grows or stands beside the line: woods, crops, pasture, water, towns, from the National Land Cover Database 2021 (U.S. Geological Survey and partners), 50 m to a cell, 1.6 miles to each side.
The realistic 3D world is planted from it, so a cart rides past real woods and real fields. Run: python3 work/lead/world/fetch_cover.py [first line | branches]
Source, public, read only: https://www.mrlc.gov/geoserver/mrlc_display/wms (layer NLCD_2021_Land_Cover_L48). Saved piece by piece: run again and it fetches only what is missing."""
import csv, json, math, os, struct, sys, time, urllib.request, zlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", ".."); OUT = os.path.join(H, "data"); os.makedirs(OUT, exist_ok=True)
CLASS = {(71, 107, 160): 11, (70, 107, 159): 11, (209, 221, 249): 12, (209, 222, 248): 12, (221, 201, 201): 21, (222, 197, 197): 21, (216, 147, 130): 22, (217, 146, 130): 22, (237, 0, 0): 23, (235, 0, 0): 23, (170, 0, 0): 24, (171, 0, 0): 24, (178, 173, 163): 31, (179, 172, 159): 31,
         (104, 170, 99): 41, (104, 171, 95): 41, (28, 99, 48): 42, (28, 95, 44): 42, (181, 201, 142): 43, (181, 197, 143): 43, (204, 186, 124): 52, (204, 184, 121): 52, (226, 226, 193): 71, (223, 223, 194): 71, (219, 216, 61): 81, (220, 217, 57): 81, (170, 112, 40): 82, (171, 108, 40): 82, (186, 216, 234): 90, (184, 217, 235): 90, (112, 163, 186): 95, (108, 159, 184): 95}
def png(b):
    """a plain reader for the pictures the map server sends: 8 bits, with a color table or in full color"""
    assert b[:8] == b"\x89PNG\r\n\x1a\n"; i, idat, pal = 8, b"", None
    while i < len(b):
        n, k = struct.unpack(">I4s", b[i:i + 8]); d = b[i + 8:i + 8 + n]; i += 12 + n
        if k == b"IHDR": w, h, depth, kind = struct.unpack(">IIBB", d[:10]); assert depth in (1, 2, 4, 8)
        elif k == b"PLTE": pal = np.frombuffer(d, np.uint8).reshape(-1, 3)
        elif k == b"IDAT": idat += d
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[kind]; raw = np.frombuffer(zlib.decompress(idat), np.uint8); row = (w * ch * depth + 7) // 8; bpp = max(1, ch * depth // 8); a = raw.reshape(h, row + 1); out = np.zeros((h, row), np.uint8)
    for y in range(h):
        f, x = a[y, 0], a[y, 1:].astype(int); up = out[y - 1].astype(int) if y else np.zeros(row, int); r = np.zeros(row, int)
        if f == 0: r = x
        elif f == 2: r = (x + up) & 255
        else:
            for q in range(row):
                l = r[q - bpp] if q >= bpp else 0; u = up[q]; c = up[q - bpp] if q >= bpp else 0
                if f == 1: p = l
                elif f == 3: p = (l + u) // 2
                else: e = l + u - c; pa, pb, pc = abs(e - l), abs(e - u), abs(e - c); p = l if pa <= pb and pa <= pc else u if pb <= pc else c
                r[q] = (x[q] + p) & 255
        out[y] = r
    if depth < 8: out = np.stack([(out >> s) & ((1 << depth) - 1) for s in range(8 - depth, -1, -depth)], -1).reshape(h, -1)[:, :w]
    return pal[out] if kind == 3 else np.repeat(out[..., None], 3, -1) if ch == 1 else out.reshape(h, w, ch)[..., :3]
def lines(which):
    if which == "first line": J = json.load(open(os.path.join(W, "route-own", "data", "line.json"))); return {"first": np.column_stack([J["lon"], J["lat"]])}
    G = json.load(open(os.path.join(W, "route-branches", "route_branches.geojson"), encoding="utf-8"))["features"]; return {next(k for k in ("toledo", "dayton") if k in f["properties"]["name"].lower()): np.array(f["geometry"]["coordinates"])[:, :2] for f in G if f["geometry"]["type"] == "LineString"}
def main(which):
    for name, P in lines(which).items():
        f = os.path.join(OUT, f"cover_{name}.npz"); have = dict(np.load(f)) if os.path.exists(f) else {}; ky = 110.95; kx = 111.32 * math.cos(math.radians(P[:, 1].mean())); d = np.r_[0, np.cumsum(np.hypot(np.diff(P[:, 0]) * kx, np.diff(P[:, 1]) * ky))]; parts = int(math.ceil(d[-1] / 8)); t0 = time.time(); bad = {}
        for k in range(parts):
            q = P[(d >= k * 8 - .2) & (d <= (k + 1) * 8 + .2)]; px, py = 2.7 / kx, 2.7 / ky; x0, x1, y0, y1 = q[:, 0].min() - px, q[:, 0].max() + px, q[:, 1].min() - py, q[:, 1].max() + py
            if f"a{k}" in have and np.abs(have[f"b{k}"] - np.array([x0, y0, x1, y1])).max() < .003: continue          # the line may have moved since
            nx, ny = int(round((x1 - x0) * kx / .05)), int(round((y1 - y0) * ky / .05))
            u = f"https://www.mrlc.gov/geoserver/mrlc_display/wms?service=WMS&version=1.1.1&request=GetMap&layers=NLCD_2021_Land_Cover_L48&styles=&srs=EPSG:4326&bbox={x0:.5f},{y0:.5f},{x1:.5f},{y1:.5f}&width={nx}&height={ny}&format=image/png"
            for go in range(4):
                try: rgb = png(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=40).read()); break
                except Exception as e: print("again", k, str(e)[:80]); time.sleep(2 + 3 * go)
            else: sys.exit("the map server did not answer; run again")
            key = rgb.astype(int) @ [65536, 256, 1]; cls = np.zeros(key.shape, np.uint8)
            for v in np.unique(key):
                c = (int(v) >> 16, int(v) >> 8 & 255, int(v) & 255); m = CLASS.get(c)
                if m is None:
                    if c != (255, 255, 255): bad[c] = bad.get(c, 0) + int((key == v).sum())
                    m = 0 if c == (255, 255, 255) else min(CLASS, key=lambda p: sum((a - b) ** 2 for a, b in zip(p, c))); m = CLASS.get(m, m)
                cls[key == v] = m
            have[f"a{k}"] = cls; have[f"b{k}"] = np.array([x0, y0, x1, y1]); np.savez_compressed(f, **have)
            if time.time() - t0 > 95: print(f"{name}: {k + 1} of {parts} pieces so far; run again"); return
        al = np.concatenate([have[f"a{k}"].ravel() for k in range(parts)]); print(f"{name}: {d[-1] / 1.609344:.1f} miles, {parts} pieces, {al.size:,} cells, {os.path.getsize(f) / 1e3:.0f} kB; crops {100 * (al == 82).mean():.0f}%, pasture {100 * (al == 81).mean():.0f}%, woods {100 * np.isin(al, (41, 42, 43, 90)).mean():.0f}%, built {100 * np.isin(al, (21, 22, 23, 24)).mean():.0f}%, water {100 * (al == 11).mean():.1f}%; colors not in the table: {bad}")
if __name__ == "__main__": main(" ".join(sys.argv[1:]) or "first line")
