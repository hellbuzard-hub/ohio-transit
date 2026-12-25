"""State outlines round the line to the sea, small enough for a phone. Data: US Census Bureau cartographic boundaries, 10m, as packed by us-atlas 3
(https://github.com/topojson/us-atlas). Run: python3 -I work/lead/sea_map/states.py   Writes states.json here: {"OH": [[[lon, lat], ...], ...], ...}, cut to the window below."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(H, "data", "states-10m.json"), encoding="utf-8")); WIN = (-85.3, 36.9, -73.4, 42.55); tol = .012
FIPS = {"39": "OH", "42": "PA", "54": "WV", "24": "MD", "10": "DE", "34": "NJ", "36": "NY", "51": "VA", "11": "DC", "09": "CT", "21": "KY", "18": "IN", "26": "MI", "25": "MA", "50": "VT"}; sx, sy = T["transform"]["scale"]; tx, ty = T["transform"]["translate"]
def arc(i):
    a = T["arcs"][i if i >= 0 else ~i]; x = y = 0; out = []
    for d in a: x += d[0]; y += d[1]; out.append((x * sx + tx, y * sy + ty))
    return out if i >= 0 else out[::-1]
def ring(ids):
    out = []
    for i in ids: q = arc(i); out += q[1:] if out else q
    return out
def thin(p, e):                                                                      # Douglas and Peucker: drop points that lie within e of a straight line
    if len(p) < 3: return p
    (x1, y1), (x2, y2) = p[0], p[-1]; dx, dy = x2 - x1, y2 - y1; n = math.hypot(dx, dy) or 1e-9; far = max(range(1, len(p) - 1), key=lambda i: abs((p[i][0] - x1) * dy - (p[i][1] - y1) * dx) / n if n > 1e-8 else math.dist(p[i], p[0])); d = abs((p[far][0] - x1) * dy - (p[far][1] - y1) * dx) / n if n > 1e-8 else math.dist(p[far], p[0])
    return thin(p[:far + 1], e)[:-1] + thin(p[far:], e) if d > e else [p[0], p[-1]]
def clip(p):                                                                         # cut to the window, one side at a time (Sutherland and Hodgman)
    for axis, lim, sign in ((0, WIN[0], 1), (0, WIN[2], -1), (1, WIN[1], 1), (1, WIN[3], -1)):
        out = []
        for a, b in zip(p, p[1:] + p[:1]):
            ia, ib = (a[axis] - lim) * sign >= 0, (b[axis] - lim) * sign >= 0
            if ia: out.append(a)
            if ia != ib: u = (lim - a[axis]) / (b[axis] - a[axis]); out.append((a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
        p = out
        if not p: return []
    return p
area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
out = {}
for g in T["objects"]["states"]["geometries"]:
    k = FIPS.get(g["id"])
    if not k: continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]; keep = []
    for poly in polys:
        p = ring(poly[0]); half = len(p) // 2; p = thin(p[:half + 1], tol)[:-1] + thin(p[half:], tol); p = clip(p[:-1])
        if len(p) > 3 and area(p) > .004: keep.append([[round(x, 3), round(y, 3)] for x, y in p])
    if keep: out[k] = keep
json.dump(out, open(os.path.join(H, "states.json"), "w"), separators=(",", ":")); print({k: [len(p) for p in v] for k, v in out.items()}, os.path.getsize(os.path.join(H, "states.json")), "bytes")
