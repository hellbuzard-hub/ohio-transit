"""Where the line runs in the middle of I-71 (the last 13 miles before the Turnpike), the roads and the river that cross the highway: which pass under it and which go over it, so the 3D doesn't draw them level across the lanes.
Under: the bridges that carry I-71 (work/line-engineer/bridges_carrying_i71.csv, Ohio's bridge list). Everything else that crosses goes over on its own old bridge.
A road that passes under lies 6.9 m below our rail: 1.45 m of bridge, 4.9 m (16 ft) of room, half a meter from our rail down to the lanes. From there it climbs or falls to the real ground as gently as the hills allow. The slope and the 16 ft are guesses; the real roads are there, their exact heights are not in our data.
Run from work/lead/world, after build_world.py index: python3 i71_crossings.py      A few seconds. Adds "cross" to web/data/land/index.js: under: ["under", m, east, north, direction east, direction north, half width of the road, half length of the bridge along the line, name, [road height against our rail every 10 m to one side], [to the other side]]; over: ["over", m, east, north, direction east, direction north, lanes, name]."""
import csv, json, math, os, re
import numpy as np, shapely
from shapely.geometry import LineString, Point
import build_world as B, port_way, truck_roads as T
LOW, SLOPES, FAR = -6.9, (.05, .06, .07, .08, .09, .10), 260
D = T.load("first"); s, E, N, Z, M = D["s"], D["E"], D["N"], D["Z"], D["M"]; wild = port_way.grounds(B.H); k0 = int(np.searchsorted(M, 213.9)); L = LineString(np.column_stack([E[k0:], N[k0:]])); at = lambda m, v: float(np.interp(m, s, v)); near = Point(E[k0 + 200], N[k0 + 200]).buffer(20000)
carry = [(float(np.interp(float(r["i71_mile"]) - 4.03, M, s)), float(r["length_ft"]) * .3048, r["crosses"], r["under"]) for r in csv.DictReader(open(os.path.join(B.W, "line-engineer", "bridges_carrying_i71.csv"), encoding="utf-8")) if r["kind"] == "bridge" and float(r["i71_mile"]) > 218]          # I-71's milepost is 4.03 above our mile here
hits = {}
def cross(g, key, lanes, water):
    for p in shapely.get_parts(shapely.intersection(g, L)):
        q = p if p.geom_type == "Point" else p.interpolate(.5, normalized=True); m = at(0, s) + k0 * B.STEP + L.project(q); u = g.project(q); a, b = [np.array(g.interpolate(min(max(u + v, 0), g.length)).coords[0]) for v in (-25, 25)]; d = (b - a) / np.hypot(*(b - a)); t = np.array([at(m + 5, E) - at(m - 5, E), at(m + 5, N) - at(m - 5, N)]); t /= np.hypot(*t)
        if abs(d @ t) < .8: hits.setdefault(key, []).append((m, q.x, q.y, *(d if d @ np.array([t[1], -t[0]]) > 0 else -d), lanes, water, float(np.sqrt(1 - (d @ t) ** 2))))          # the direction points to the right side of the line
for r in D["roads"]:
    if r[1] in ("IR", "US", "SR", "CR", "TR", "MR") and not (r[1] == "IR" and r[2] == "71") and r[6].intersects(L): cross(r[6], (r[1], r[2], r[3]), r[4], False)
for nm, g in D["streams"]:
    if "River" in nm and g.intersects(L): cross(g, ("river", "", nm), 0, True)
OUT = []; used = set()
for (kind, num, nm), v in sorted(hits.items(), key=lambda q: q[1][0][0]):
    m = float(np.mean([q[0] for q in v])); c = min(carry, key=lambda q: abs(q[0] - m)); under = abs(c[0] - m) < 260 and (num.lstrip('0') in [w.lstrip('0') for w in re.findall(r'\d+', c[2])] or nm.strip().upper() in c[2] or ' River' in nm and c[3] == 'water');          # the bridge list must name the road itself
    e, n = [float(np.mean([q[j] for q in v])) for j in (1, 2)]; d = np.mean([q[3:5] for q in v], 0); d /= np.hypot(*d); lanes, water, sn = v[0][5], v[0][6], float(np.mean([q[7] for q in v])); name = f"I-{num}" if kind == "IR" else f"State Route {num}" if kind == "SR" else nm.strip()
    if water and not under: continue
    e, n = at(m, E), at(m, N); h = at(m, Z)
    if not under: OUT.append(["over", round(m), round(e, 1), round(n, 1), round(float(d[0]), 4), round(float(d[1]), 4), int(max(2, lanes)), name]); print(f"over   {m:8.0f} mile {at(m, M):.2f} {name} ({lanes:.0f} lanes)"); continue
    used.add(c[2]); spread = max(q[0] for q in v) - min(q[0] for q in v); hw = 7.0 if water else (2 * lanes if kind == "IR" else lanes) * 1.83 + (6.5 if kind == "IR" else 1.6) + spread * sn / 2; low = min(LOW, wild(e, n) - h) if water else LOW; best = None
    for sl in SLOPES:
        P = []
        for sd in (1, -1):
            p, z = [], low
            for u in range(0, FAR, 10):
                g = wild(e + d[0] * u * sd, n + d[1] * u * sd) - h
                if u > 30 / sn: z = min(max(g, z - sl * 10), z + sl * 10)
                p.append(round(z, 2))
                if u > 70 and abs(z - g) < .05: break
            P.append((p, abs(z - g) < .05))
        best = P
        if P[0][1] and P[1][1]: break
    hl = (hw + 20) / sn + 2;          # web/real/land.js digs a floor 10 m wider than the road and needs one more row of 10 m for the bank
    OUT.append(["under", round(m), round(e, 1), round(n, 1), round(float(d[0]), 4), round(float(d[1]), 4), round(hw, 1), round(hl, 1), name, best[0][0], best[1][0], int(water)]); print(f"under  {m:8.0f} mile {at(m, M):.2f} {name} ({lanes:.0f} lanes), {math.degrees(math.asin(sn)):.0f} degrees; Ohio's bridge {c[2]} is {c[1]:.0f} m long, ours {2 * hl:.0f} m; slope {sl * 100:.0f}%, meets the ground after {len(best[0][0]) * 10 - 10} and {len(best[1][0]) * 10 - 10} m{'' if best[0][1] and best[1][1] else ' NOT MET'}")
print("bridges of I-71 with nothing found under them:", [q[2:] for q in carry if q[2] not in used]); J = os.path.join(B.OUT, "index.js"); LA = json.loads(open(J, encoding="utf-8").read()[len("window.LANDS = "):-2]); LA["first"]["cross"] = OUT
open(J, "w", encoding="utf-8", newline="\n").write("window.LANDS = " + json.dumps(LA, ensure_ascii=False, separators=(",", ":")) + ";\n"); print(len(OUT), "crossings; index.js", os.path.getsize(J) // 1000, "kB")
