"""A plain map of any stretch, to look at the route by eye: towns, lakes, parks, roads, every house, the first sketch and the shifted line.
Run: python3 work/route-own/look_map.py <from route mile> <to> <out.svg>     then bash work/lead/shot.sh out.svg out.png 1300 1000"""
import sys
from base import *
import hits
from review import fine
a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; src = sys.argv[4] if len(sys.argv) > 4 else D("line.json")
s = np.arange(a, b + .01, .1); lo, la = ll(np.r_[s, s, s], np.r_[s * 0 - 1.2, s * 0, s * 0 + 2.4]); x0, x1, y0, y1 = lo.min() - .01, lo.max() + .01, la.min() - .008, la.max() + .008; Wd = 1300; k = Wd / ((x1 - x0) * KX); Ht = (y1 - y0) * KY * k
X = lambda lon: (np.asarray(lon) - x0) * KX * k; Y = lambda lat: (y1 - np.asarray(lat)) * KY * k; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {Ht:.0f}" width="{Wd}" height="{Ht:.0f}" font-family="Arial"><rect width="100%" height="100%" fill="#fff"/>']
box = lambda r: any(x0 - .05 < p[0] < x1 + .05 and y0 - .05 < p[1] < y1 + .05 for q in r for p in q)
def ring(r, fill, stroke="none", op=1): o.append(f'<path d="{"".join("M" + "L".join(f"{X(p[0]):.0f},{Y(p[1]):.0f}" for p in q) + "Z" for q in r)}" fill="{fill}" stroke="{stroke}" fill-opacity="{op}" fill-rule="evenodd"/>')
def way(p, c, w, dash=""): o.append(f'<polyline points="{" ".join(f"{X(q[0]):.1f},{Y(q[1]):.1f}" for q in p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def word(lon, lat, t, c="#000", z=13): o.append(f'<text x="{float(X(lon)):.0f}" y="{float(Y(lat)):.0f}" font-size="{z}" fill="{c}">{t}</text>')
B = hits.B
for r in B["urban"]: 
    if box(r["rings"]): ring(r["rings"], "#f3d9b8", op=.5)
for r in B["towns"]:
    if box(r["rings"]): ring(r["rings"], "#e8a87c", "#c0392b", .35)
for r in B["parks"]:
    if box(r["rings"]): ring(r["rings"], "#8fd08f", op=.7)
for r in B["lakes"]:
    if box(r["rings"]): ring(r["rings"], "#4a90d9" if r["FTYPE"] != 466 else "#9cc")
for x in json.load(open(D("roads.json"))) + json.load(open(D("roads_farm.json"))):
    for p in x[7]:
        if any(x0 < q[0] < x1 and y0 < q[1] < y1 for q in p): way(p, "#111" if "IR" in (x[1] or "") else "#777" if x[1] in ("US", "SR") else "#c4c4c4", 3 if "IR" in (x[1] or "") else 1.4 if x[1] in ("US", "SR") else .8)
for r in B["scenic"]:
    for p in r["paths"]:
        if any(x0 < q[0] < x1 and y0 < q[1] < y1 for q in p): way(p, "#1a5fb4", 2.5)
for r in B["rails"]:
    for p in r["paths"]:
        if any(x0 < q[0] < x1 and y0 < q[1] < y1 for q in p): way(p, "#8e44ad", 1.4, "6 3")
z = np.load(D("homes.npz")); g = (z["lon"] > x0) & (z["lon"] < x1) & (z["lat"] > y0) & (z["lat"] < y1)
o.append("".join(f'<circle cx="{p:.1f}" cy="{q:.1f}" r="1.3" fill="{"#d33" if h else "#555"}"/>' for p, q, h in zip(X(z["lon"][g]), Y(z["lat"][g]), z["home"][g])))
for r in B["towns"]:
    if box(r["rings"]): q = max(r["rings"], key=len); c = np.mean([p[:2] for p in q], axis=0); word(c[0], c[1], r["CORPORATION_NAME"].title(), "#8a2b1a", 15)
for r in B["air"]:
    if x0 < r["x"] < x1 and y0 < r["y"] < y1: word(r["x"], r["y"], "+ " + str(r["AIRPORT_NAME"]), "#06c")
way(list(zip(*ll(s, 1.0))), "#e67e22", 2, "8 6")
for f in json.load(open(os.path.join(LE, "route.geojson"), encoding="utf-8"))["features"]:             # the old plan's way round Columbus, dashed grey
    if f["properties"].get("cross_section") == "farmland" and f["properties"].get("base_plan"): way(f["geometry"]["coordinates"], "#333", 2, "3 5")
J = json.load(open(src))
if "kind" in J:
    q = np.array(J["s"]); q = (q >= a - 1) & (q <= b + 1); kd = np.array(J["kind"])[q]; lo, la = np.array(J["lon"])[q], np.array(J["lat"])[q]; e = np.r_[0, np.flatnonzero(kd[1:] != kd[:-1]) + 1, len(kd)]
    for u, w in zip(e[:-1], e[1:]): way(list(zip(lo[u:w + 1], la[u:w + 1])), "#00f" if kd[u] == "own" else "#0a7", 3)
else:
    for p, c in ((J["a"]["-1"], "#00f"), (J["b"]["-1"], "#00f"), (J["c"], "#00f")): t, m = fine(np.array(p["s"]), np.array(p["n"])); t_ = (t >= a - 1) & (t <= b + 1); way(list(zip(*ll(t[t_], m[t_]))), c, 3)
for m in range(int(a), int(b) + 1): lo, la = ll(m, 0.0); word(lo, la, str(m), "#000", 14)
o.append("</svg>"); open(out, "w", encoding="utf-8").write("".join(o)); print(out, f"{Wd} x {Ht:.0f}")
