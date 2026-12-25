"""Does the line hold with the new freight: the steel, the train yard, the iron and the sea line? Traffic engineer, December 25, 2026.
Run from anywhere: python3 work/traffic-new/traffic_new.py     about 5 minutes, 2 processes at most. Writes traffic_new.json and nets/.
Reads every time, never copies: work/mega-5000/flows.csv and sites.geojson (new projects), work/factory-planner/mega_flows.csv and demand.csv
(freight already counted), work/traffic-engineer/traffic.c (stops, city sizes), work/line-engineer/route.geojson (the first line),
work/lead/power_route/data/i71_grade.csv (its hills), work/swarm-control/swarm_sim.py (the stopping rule), work/lead/ten/load.json (the sheet's first run, flat ground),
spec/numbers.json (only to show the sheet's value next to mine).
The model is traffic_new.c, a changed copy of the traffic engineer's traffic.c. Build: bash ../lead/cc.sh traffic_new.c traffic_new.js

Settings, from work/lead/ten/load.py: cars lock only in port, groups leave every 10 minutes, 26.5 s between strings, nobody catches up on the move.
Guesses, marked here once: rush hour 2.5 times the average (traffic.c); 2 hours at a stand, stands 85% used (port-engineer); 10% of cars in the shop;
30% of sea boxes stop at Rickenbacker and 70% ride on by the old pattern (the lead); a sea car drops its box and goes straight back;
which paths cross at a junction comes from map directions, with the port in the widest gap; the sea line comes in from the Zanesville side.
Hills are known only on the first line. The loop is run as if flat."""
import contextlib, csv, io, json, math, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True                                            # leaves nothing in other folders
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(ME); NETS = os.path.join(ME, "nets"); os.makedirs(NETS, exist_ok=True)
P = ThreadPoolExecutor(2); T0 = time.time(); OUT = {}; USED, SHOP = .85, .90
rows = lambda *p: list(csv.DictReader(open(os.path.join(W, *p), encoding="utf-8")))
load = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8"))

# ---- the old pattern: city sizes and tracks, read out of the traffic engineer's own file ----
C = open(os.path.join(W, "traffic-engineer", "traffic.c"), encoding="utf-8").read()
nums = lambda n: [float(v) for v in re.search(n + r"\[HUBS\] = \{(.*?)\}", C, re.S).group(1).split(",")]
HUB = re.findall(r'"([^"]+)"', re.search(r"HUB\[HUBS\] = \{(.*?)\};", C, re.S).group(1)); PULL, LON, LAT = nums("PULL"), nums("LON"), nums("LAT")
LEG = [tuple(float(v) for v in x.split(",")) + (0.0,) * (5 - len(x.split(","))) for x in re.findall(r"\{(\d+,\d+,[\d.,]+)\}", C.split("LEG[LEGS] = {")[1].split("};")[0])]
def ways():
    """shortest miles and the next town on the way, on the traffic engineer's 20 towns"""
    n = len(HUB); D = [[0 if i == j else 1e9 for j in range(n)] for i in range(n)]; N = [[j for j in range(n)] for i in range(n)]
    for a, b, mi, lk, _ in LEG: D[int(a)][int(b)] = D[int(b)][int(a)] = mi + lk
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j] - 1e-9: D[i][j] = D[i][k] + D[k][j]; N[i][j] = N[i][k]
    return D, N
DIST, NEXT = ways()
def old_pattern():
    n = len(HUB); big = [p > .6 for p in PULL]; w = {(HUB[i], HUB[j]): PULL[i] * PULL[j] / DIST[i][j] ** .7 * (.8 if big[i] else 1.2) * (1.2 if big[j] else .8) for i in range(n) for j in range(n) if i != j and DIST[i][j] >= 40}
    return {k: v / sum(w.values()) for k, v in w.items()}
OLD = old_pattern()

# ---- the first line, mile by mile, and its stops ----
G = load("line-engineer", "route.geojson")["features"]; PATH, FIRST = [], 0.0
for f in sorted((x for x in G if x["properties"]["layer"] == "stretch" and x["properties"]["base_plan"]), key=lambda x: (x["properties"]["from_i71_mile"], x["properties"]["cross_section"] == "farmland")):
    c = f["geometry"]["coordinates"]; seg = [math.hypot((b[0] - a[0]) * 69.172 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 69) for a, b in zip(c, c[1:])]
    for a, b, s in zip(c, c[1:], seg): s *= f["properties"]["miles"] / sum(seg); PATH.append((FIRST, s, a, b)); FIRST += s
def where(lon, lat):
    """nearest point of the line: (mile from the south end, miles off)"""
    best = (1e9, 0); kx = 69.172 * math.cos(math.radians(lat))
    for s0, s, a, b in PATH:
        ax, ay, dx, dy = (a[0] - lon) * kx, (a[1] - lat) * 69, (b[0] - a[0]) * kx, (b[1] - a[1]) * 69; t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy + 1e-12))); d = math.hypot(ax + t * dx, ay + t * dy)
        if d < best[0]: best = (d, s0 + t * s)
    return best[1], best[0]
def point_at(mi): return next((a[0] + (mi - s0) / s * (b[0] - a[0]), a[1] + (mi - s0) / s * (b[1] - a[1])) for s0, s, a, b in PATH if s0 <= mi <= s0 + s)
pt = {f["properties"]["name"].split(" ")[0].strip(","): f["geometry"]["coordinates"] for f in G if f["properties"]["layer"] == "point"}
RICK, NEWA, JEFF, SEA = "Columbus South", "Columbus North", "Jeffersonville", "Sea line"                    # the model's names: Rickenbacker is Columbus South, New Albany is Columbus North
STOP = {"South end": 0.0, JEFF: where(*pt[JEFF])[0], RICK: where(*pt["Rickenbacker"])[0], NEWA: where(*pt["Intel"])[0], "Mansfield": where(*pt["Mansfield"])[0], "North end": FIRST}
LL = {h: (LON[i], LAT[i]) for i, h in enumerate(HUB)}; LL.update({"South end": pt["South"], "North end": pt["North"], SEA: (-82.0, 39.944)})
SITES = {f["properties"]["name"]: f["geometry"]["coordinates"] for f in load("mega-5000", "sites.geojson")["features"]}
WORDS = {"Jeffersonville": JEFF, "New Albany": NEWA, "Rickenbacker": RICK, "Lordstown": "Lordstown", "Lorain": "Elyria-Lorain", "Mansfield": "Mansfield"}; NEW = rows("mega-5000", "flows.csv")
def place_sites():
    """each project site joins the nearest stop within 8 miles, or gets a stop of its own (sites within 10 miles share one). Off the first line: the nearest town on the loop"""
    put, loose, groups = {}, [], []
    for n in sorted({r[k] for r in NEW for k in ("from", "to")}):
        if n in SITES:
            mi, off = where(*SITES[n]); near = min(STOP, key=lambda s: abs(STOP[s] - mi))
            if off >= 15: put[n] = min(HUB, key=lambda h: math.hypot((LL[h][0] - SITES[n][0]) * .76, LL[h][1] - SITES[n][1]))
            elif abs(STOP[near] - mi) <= 8: put[n] = near
            else: loose.append((mi, n))
        else:
            hit = [v for k, v in WORDS.items() if k in n]
            if not hit: raise SystemExit(f"can't place {n}")
            put[n] = hit[0]
    for mi, n in sorted(loose):
        if groups and mi - groups[-1][0][0] <= 10: groups[-1].append((mi, n))
        else: groups.append([(mi, n)])
    for g in groups:
        nm = " and ".join(dict.fromkeys(x.split(",")[-1].strip() if "," in x else x.split(" ")[-1] for _, x in g)); STOP[nm] = sum(x for x, _ in g) / len(g); LL[nm] = point_at(STOP[nm]); put.update({n: nm for _, n in g})
    return put
PUT = place_sites(); ORDER = sorted(STOP, key=STOP.get)

# ---- hills: swarm-control's stopping rule on the real ground ----
sys.path.insert(0, os.path.join(W, "swarm-control"))
with contextlib.redirect_stdout(io.StringIO()): import swarm_sim as SC
Z = np.array([float(x["height_m"]) * 3.28084 for x in rows("lead", "power_route", "data", "i71_grade.csv")]); SLOPE = np.append((Z[1:] - Z[:-1]) / 528, 0); SPEEDS = np.array([45, 40, 35, 30, 25, 20.])
def gap_ft(mph, slope_at, n):
    """feet a string must keep behind the one in front: a motor that runs away for half a second or a slow brake, then 0.045 g plus the ground ahead (swarm_sim.py, curve)"""
    v = mph * SC.MPH; run = 4 * SC.MOTOR / (SC.CAR + SC.BOX_E) * SC.G * SC.WATCH_S; worst = np.zeros(n)
    for x0, v0 in ((v * SC.WATCH_S + run * SC.WATCH_S / 2 + (v + run) * SC.BRAKE_S, v + run), (v * SC.SLOW_S, v)):
        x = np.full(n, x0); vv = np.full(n, v0 * v0)
        while (vv > 0).any(): a = np.maximum((SC.PLAN_G + SC.ROLL + slope_at(x)) * SC.G, .05); step = np.minimum(26.4, np.maximum(vv, 0) / (2 * a)); x += step; vv = vv - 2 * a * step; vv[vv < 1e-6] = 0
        worst = np.maximum(worst, x)
    return worst + SC.MARGIN
MILE = np.arange(len(Z)) * 528.0; ahead = lambda way: lambda x: way * SLOPE[np.clip(((MILE + way * x) / 528).astype(int), 0, len(Z) - 1)]
GAPS = {way: np.array([gap_ft(v, ahead(way), len(Z)) for v in SPEEDS]) for way in (1, -1)}
STEP = .02; X = np.arange(0, 226.9, STEP); END = float(X[-1]); FTS = SPEEDS * SC.MPH; SLOWING, SPEEDING = SC.SOFT_G * SC.G, 1.0      # ft/s2: gentle slowing (swarm_sim.py), and getting from 30 back to 45 mph (guess, a full car on the flat; faster downhill)
def speeds(zones):
    """ft/s at every point, in the order travelled. zones: (from, to, mph), miles from where the trip starts. The car slows before the zone, not in it"""
    v2 = np.full(len(X), 66.0 ** 2)
    for a, b, mph in zones: u2 = (mph * SC.MPH) ** 2; v2 = np.minimum(v2, np.where(X < a, u2 + 2 * SLOWING * (a - X) * 5280, np.where(X > b, u2 + 2 * SPEEDING * (X - b) * 5280, u2)))
    return np.sqrt(v2)
def spacing(way, zones, cars=10):
    """seconds from nose to nose at every point: the time it takes to roll the gap needed there plus the length of the string ahead. Also the minutes the zones cost"""
    v = speeds(zones); mi = X if way == 1 else END - X; k = np.clip(np.round(mi * 10).astype(int), 0, len(Z) - 1); f = np.clip((45 - v / SC.MPH) / 5, 0, 4.999); i = f.astype(int); j = np.arange(len(X)); g = GAPS[way][:, k]
    need = g[i, j] * (1 - f + i) + g[i + 1, j] * (f - i) + cars * 43.67; T = np.concatenate(([0], np.cumsum(STEP * 5280 / v))); d = np.arange(len(X) + 1) * STEP * 5280
    return np.interp(np.minimum(d[:-1] + need, d[-1]), d, T) - T[:-1], (T - d / 66) / 60
def slow_spots(way, mph=30.0, limit=60):
    """where 45 mph takes more than `limit` seconds of track for a string of 10: the best place to hold `mph` instead"""
    h, _ = spacing(way, []); spots, out = [], []
    for x in X[h > limit]:
        if spots and x - spots[-1][1] < 1: spots[-1][1] = x
        else: spots.append([x, x])
    for a, b in spots:
        near = (X >= a - 3) & (X <= b + 2); best = min((round(spacing(way, [(s, e, mph)])[0][near].max()), spacing(way, [(s, e, mph)])[1][-1], s, e) for s in np.arange(round(a, 1) - .6, a + .21, .1) for e in np.arange(max(s + .1, round(b, 1) - .4), b + .51, .1)); out.append((float(best[2]), float(best[3]), mph))
    return out
SPOTS = {way: slow_spots(way) for way in (1, -1)}                          # the rule: 30 mph here, 45 everywhere else
ROOM = {(way, slow): (spacing(way, SPOTS[way] if slow else [], 10), spacing(way, SPOTS[way] if slow else [], 1)[0]) for way in (1, -1) for slow in (False, True)}
def hill(a, b, slow=False):
    """the worst spot on the way from mile a to mile b: how far apart strings must run there"""
    way = 1 if b > a else -1; (h, lost), h1 = ROOM[way, slow]; p, q = (a, b) if way == 1 else (END - a, END - b); I = np.flatnonzero((X >= p) & (X <= q)); j = I[h[I].argmax()]; car = (h[j] - h1[j]) / 9
    return dict(every_s=float(h[j]), gap_s=float(h[j] - 10 * car), mph=float(43.67 / car / SC.MPH), at=float(max(0, X[j] - p)), mile=round(float(X[j] if way == 1 else END - X[j]), 1), lost_min=float(lost[min(I[-1] + 1, len(lost) - 1)] - lost[I[0]]))

# ---- the freight ----
ends = {"Cleveland": "North end", "Cincinnati": "South end"}; ON = {"Cleveland", "Mansfield", NEWA, RICK, JEFF, "Cincinnati"}; BIG, NAMED = rows("factory-planner", "mega_flows.csv"), rows("factory-planner", "demand.csv")
KIND = ["old pattern", "steel mill and what feeds it", "chips, named shippers, other new projects", "sea line", "off trains at Rickenbacker"]
def freight(first, col="boxes_likely", old=0, big=True, named=False, longer=False):
    """(from, to, boxes a day, hours, kind). first: only trips with both ends on the first line. hours: 0 = the usual rush, 1 = even, 100+h = all in hour h"""
    out, e = [], (lambda h: ends.get(h, h)) if first else (lambda h: h); ok = lambda *t: not first or all(x in ON for x in t)
    out += [(e(a), e(b), old * s, 0, 0) for (a, b), s in OLD.items() if old and ok(a, b)]
    if not big: return out
    out += [(e(r["from"]), e(r["to"]), float(r["boxes_per_day"]) * 350 / 300, 0, 1 if r["project"] == "steel" else 2) for r in BIG if ok(r["from"], r["to"])]
    out += [(e(r["from"]), e(r["to"]), float(r["boxes_per_day"]), 0, 2) for r in NAMED if named and ok(r["from"], r["to"])]
    for r in NEW:
        a, b = PUT[r["from"]], PUT[r["to"]]
        if a != b and float(r[col]) > 0 and (not first or (a in STOP and b in STOP)): out.append((a, b, float(r[col]), 0, 1 if JEFF in (a, b) else 4 if a == RICK and "train" in r["what"] else 2))
    if longer:                                                              # the lead's log, December 25: a second train yard (half of Ohio's sea boxes) and the mill at full size (work/mega-5000/mega5000.py)
        J = load("mega-5000", "mega5000.json"); each = J["import_boxes_a_person"] / 300
        for t, s in (("Cleveland", .1), ("Cincinnati", .1), ("Mansfield", 0)): n = J["people_near"][t] * each * (.5 - s); out += [(RICK, e(t), n, 0, 4), (e(t), RICK, n * .3, 0, 4)]
        coil = [(r["to"], float(r["boxes_per_day"]) * 350 / 300) for r in BIG if "coil" in r["what"] and r["from"] == JEFF]; tot = sum(n for _, n in coil); take = lambda w, c: sum(float(r[c]) for r in NEW if w in r["what"])
        more = tot * .7 / .4 - tot - take("steel coil for", "boxes_likely"); iron = take("iron briq", "boxes_high") - take("iron briq", "boxes_likely"); scrap = [r for r in NEW if "steel scrap" in r["what"]]; left = J["mill_at_its_top_adds"][0] - more - iron
        out += [(JEFF, e(t), more * n / tot, 0, 1) for t, n in coil if ok(t)] + [(PUT[r["from"]], JEFF, left * float(r["boxes_likely"]) / take("steel scrap", "boxes_likely"), 0, 1) for r in scrap] + ([] if first else [("Elyria-Lorain", JEFF, iron, 0, 1)])
    return out
def full_list():
    """the lead's whole list (work/lead/settle6/total.py, 4,679 a day) on the first line alone. A trip that starts or ends on the loop joins or leaves where its shortest way meets the first line.
    The 1,858 boxes on the old pattern (1,240 trucks, 400 Amazon, 218 Whirlpool) all get both ends on the first line. In life about a third would, so this is the heavy side"""
    new5 = load("mega-5000", "mega5000.json"); out = []; lost = 0
    def clip(a, b):
        if a in STOP and a not in HUB or b in STOP and b not in HUB:             # a new stop on the first line: only the other end may need moving
            join = lambda h, o: h if h in STOP else ends.get(min(ON, key=lambda x: DIST[HUB.index(h)][HUB.index(x)]), min(ON, key=lambda x: DIST[HUB.index(h)][HUB.index(x)])); return join(a, b), join(b, a)
        i, j = HUB.index(a), HUB.index(b); way = [i]
        while i != j: i = NEXT[i][j]; way.append(i)
        on = [ends.get(HUB[k], HUB[k]) for k in way if HUB[k] in ON]; return (on[0], on[-1]) if len(on) > 1 else (None, None)
    whitelist = [f for f in OLD if f[0] in ON and f[1] in ON]; tot = sum(OLD[f] for f in whitelist); boxes = 1640 + 218; out += [(ends.get(a, a), ends.get(b, b), boxes * OLD[a, b] / tot, 0, 0) for a, b in whitelist]
    for a, b, n, h, k in freight(False, named=True, longer=True) + [("Sandusky-Norwalk", RICK, new5["washers_with_two_ends"], 0, 2)]:
        p, q = clip(a, b)
        if p and p != q: out.append((p, q, n, h, k))
        else: lost += n
    return out, lost
def sea(n, stop=.3, hours=0):
    w = {b: s for (a, b), s in OLD.items() if a == RICK}; return [(SEA, RICK, n * stop, hours, 3)] + [(SEA, b, n * (1 - stop) * s / sum(w.values()), hours, 3) for b, s in w.items()]
def hours(fl, kind, h): return [(a, b, n, h if k == kind else s, k) for a, b, n, s, k in fl]

# ---- write a net, run the model ----
def net(name, flows, whole, hills=None, over=()):
    """hills: None = flat, 45 = the real hills at 45 mph, "slow" = 30 mph at the slow spots. over: paths at a stop with a bridge of their own, (stop, one side, other side)"""
    hubs = (HUB + [s for s in ORDER if s not in HUB]) if whole else list(ORDER); legs = []; withsea = any(SEA in f[:2] for f in flows)
    if whole:
        spine = {(0, 2), (2, 3), (3, 4), (4, 5), (5, 6)}; legs = [(HUB[int(a)], HUB[int(b)], mi, lk, int(pos), 0) for a, b, mi, lk, pos in LEG if (int(a), int(b)) not in spine]
        lk = lambda p, q: next(l for l in LEG if (l[0], l[1]) == (p, q))[3]; legs += [("Cleveland", "North end", 0, lk(0, 2), 1, 1), ("South end", "Cincinnati", 0, lk(5, 6), 2, 1)]    # borrowed track past each end of the first line
    legs += [(a, b, STOP[b] - STOP[a], 0, 0, 1) for a, b in zip(ORDER, ORDER[1:])]
    if withsea: hubs.append(SEA); legs.append((SEA, RICK, 1, 0, 0, 0))
    ix = {h: i for i, h in enumerate(hubs)}; path = os.path.join(NETS, name + ".net")
    with open(path, "w", newline="\n", encoding="utf-8") as f:
        for h in hubs: f.write(f"H {LL[h][0]} {LL[h][1]} {1 if h == SEA else 2 if h == RICK else 0} {h}\n")
        for a, b, mi, lk_, pos, first in legs: f.write(f"L {ix[a]} {ix[b]} {mi!r} {lk_!r} {pos} {first}\n")
        for a, b, n, sh, kind in flows: f.write(f"F {ix[a]} {ix[b]} {n!r} {sh} 2 2 {kind}\n")
        for i, l in enumerate(legs):
            if hills and l[5] and l[2] > 0:
                for d, (a, b) in enumerate(((l[0], l[1]), (l[1], l[0]))): q = hill(STOP[a], STOP[b], hills == "slow"); f.write(f"G {i} {d} {q['gap_s']:.2f} {q['at']:.2f} {q['mph']:.2f} {q['lost_min']:.3f}\n")
        for h, a, b in over:
            leg = lambda t: next(i for i, l in enumerate(legs) if {l[0], l[1]} == {h, t}); f.write(f"X {ix[h]} {leg(a)} {leg(b)}\nX {ix[h]} {leg(b)} {leg(a)}\n")
    return os.path.join("nets", name + ".net"), legs
RUNS = 0
def sim(**k):
    global RUNS; RUNS += 1; r = subprocess.run(["node", "traffic_new.js"] + [f"{a}={b}" for a, b in k.items()], capture_output=True, text=True, cwd=ME)
    if r.returncode or not r.stdout: raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout)
many = lambda js: list(P.map(lambda k: sim(**k), js)); mean = lambda rs, k: sum(r[k] for r in rs) / len(rs)
days = lambda n, fleet, S=range(1, 5), **k: many([dict(dict(net=n, days=1, fleet=fleet, seed=s), **k) for s in S])
TEN, FIX, SAME8 = {}, dict(slot=20, byexit=1), range(11, 19)               # no fix: groups every 10 minutes. The fix: every 20, sorted by where they turn off. The 8 days of work/lead/ten/load.py
def look(rs):
    """what the runs say, one day each: averages, and the worst for waits"""
    n = len(rs); av = lambda i, w, k: sum(r[w][i][k] for r in rs) / n; hourly = lambda i, w, k: [sum(r[w][i][k][h] for r in rs) / n for h in range(24)]; H, L = {}, []
    for i, h in enumerate(rs[0]["hubs"]):
        s = hourly(i, "hubs", "slides"); H[h["name"]] = dict(out=round(h["out"]), into=round(h["in"]), stands=round(av(i, "hubs", "stands") / USED), slides_busiest_hour=round(max(s)), hour=s.index(max(s)), wait=round(av(i, "hubs", "wait"), 1), longest=round(max(r["hubs"][i]["longest"] for r in rs), 1))
    for i, l in enumerate(rs[0]["legs"]): q = hourly(i, "legs", "room"); L.append(dict(track=f"{l['from']} > {l['to']}", room=round(max(q), 3), hour=q.index(max(q)), cars=round(av(i, "legs", "cars")), hill_wait=round(av(i, "legs", "hill_wait"), 1), hill_longest=round(max(r["legs"][i]["hill_longest"] for r in rs), 1)))
    j = max((h for h in H if h != SEA), key=lambda h: H[h]["longest"]); hw = max(L, key=lambda x: x["hill_longest"]); kinds = [[sum(r["cls"][c][x] for r in rs) for x in (0, 1)] for c in range(5)]
    return dict(boxes=round(rs[0]["boxes"]), cars=round(rs[0]["fleet"]), on_time=round(mean(rs, "within_hour"), 4), worst_day=round(min(r["within_hour"] for r in rs), 4), days=n, hours_a_box=round(mean(rs, "hours"), 3), empty=round(mean(rs, "empty"), 3), empty_own_cars=round(mean(rs, "empty_own"), 3), string=round(mean(rs, "string"), 1),
                junction=dict(name=j, wait=H[j]["wait"], longest=H[j]["longest"]), rickenbacker=[H[RICK]["wait"], H[RICK]["longest"]], busiest=max(L, key=lambda x: x["room"]), hill=dict(track=hw["track"], wait=hw["hill_wait"], longest=hw["hill_longest"]), stands=sum(h["stands"] for q, h in H.items() if q != SEA), sea_cars=max(r["sea_cars"] for r in rs),
                on_time_by_kind={KIND[c]: round(ok / q, 3) for c, (q, ok) in enumerate(kinds) if q}, stops={q: h for q, h in H.items() if q != SEA}, tracks=sorted(L, key=lambda x: -x["room"])[:5])
name = lambda legs, t: f"{legs[t[0]][t[1]]} > {legs[t[0]][1 - t[1]]}"
def track(legs, a, b): i = next(i for i, l in enumerate(legs) if {l[0], l[1]} == {a, b}); return i, 0 if legs[i][0] == a else 1
def shut(n, legs, fleet, t, S=SAME8, **k):
    """one track shut from 8 to 10 am, the busiest time"""
    b = days(n, fleet, S, blockh=2, blockat=8, blockleg=t[0], blockdir=t[1], **k); return dict(track=name(legs, t), average=round(mean(b, "within_hour"), 4), worst=round(min(r["within_hour"] for r in b), 4), days=len(b), cars=round(fleet))
def worst_tracks(n, legs, fleet, **k):
    """the three first-line tracks that hurt most when shut, by 2 days each"""
    t = [(i, d) for i, l in enumerate(legs) if l[5] and l[2] > 0 for d in (0, 1)]; r = many([dict(net=n, days=1, fleet=fleet, seed=s, blockh=2, blockat=8, blockleg=i, blockdir=d, **k) for i, d in t for s in (11, 12)])
    return [t[q] for q in sorted(range(len(t)), key=lambda q: r[2 * q]["within_hour"] + r[2 * q + 1]["within_hour"])[:3]]
def worst_shut(n, legs, fleet, ts, **k): return min((shut(n, legs, fleet, t, **k) for t in ts), key=lambda z: z["average"])
def every_track(n, legs, fleet, **k):
    """every first-line track shut in turn, both ways, 8 days each: the lowest average, and the worst single day on any of them"""
    r = [shut(n, legs, fleet, (i, d), **k) for i, l in enumerate(legs) if l[5] and l[2] > 0 for d in (0, 1)]; a, w = (min(r, key=lambda z: z[x]) for x in ("average", "worst")); return dict(cars=round(fleet), tracks=len(r), lowest_average=a, worst_single_day=w)
def cars_needed(n, legs, own, **k):
    """the fewest cars that give 97% on a normal day and, with any of the three worst tracks shut, within half a point of what a far bigger fleet gives. own: boxes a day that ride on Ohio's cars"""
    W3 = worst_tracks(n, legs, round(own * .42), **k); S4 = range(11, 15); most = [shut(n, legs, round(own * .65), t, S4, **k)["average"] for t in W3]
    for x in (.30, .33, .36, .39, .42, .45, .48, .51, .55, .60):
        f = round(own * x / 20) * 20; ok = mean(days(n, f, **k), "within_hour")
        if ok >= .97 and all(shut(n, legs, f, t, S4, **k)["average"] >= m - .005 for t, m in zip(W3, most)): break
    return dict(working=f, owned=round(f / SHOP), normal=round(ok, 4), shut=worst_shut(n, legs, f, W3, **k), shut_with_far_more_cars=worst_shut(n, legs, round(own * .65), W3, **k)["average"])
def say(nm, q): print(f"  {nm:58s} {q['on_time']:6.1%} {q['worst_day']:6.1%} | {q['junction']['name'][:15]:15s} {q['junction']['wait']:5.1f} {q['junction']['longest']:5.0f} | {q['busiest']['track'][:32]:32s} {q['busiest']['room']:4.0%} | {q['hill']['wait']:4.1f} {q['hill']['longest']:4.0f} | {q['stands']:5,d} {q['empty']:4.0%} {q['hours_a_box']:.2f}", flush=True)
HEAD = f"  {'':58s} {'avg':>6s} {'worst':>6s} | {'junction: average, longest min':27s} | {'busiest track, room used at peak':37s} | {'hill, min':9s} | stands empty hours a box"
pc = lambda z: f"{z['average']:.1%} ({z['worst']:.1%})"

if __name__ == "__main__":
    # 1. checks
    LEAD = load("lead", "ten", "load.json"); ORIG = os.path.join("nets", "check_original.net")
    with open(os.path.join(ME, ORIG), "w", newline="\n") as f:
        for i, h in enumerate(HUB): f.write(f"H {LON[i]} {LAT[i]} {2 if h == RICK else 0} {h}\n")
        for q, l in enumerate(LEG): f.write(f"L {int(l[0])} {int(l[1])} {l[2]} {l[3]} {int(l[4])} {int(3 <= q <= 7)}\n")
        for (a, b), s in OLD.items(): f.write(f"F {HUB.index(a)} {HUB.index(b)} {s * 10000!r} 0 2 2 0\n")
    a = json.loads(subprocess.run(["node", "traffic.js", "boxes=10000", "days=1", "fleet=3900", "slot=10", "GAP=26.5", "chaseto=0.000001", "seed=1"], capture_output=True, text=True, cwd=os.path.join(W, "traffic-engineer")).stdout); b = sim(net=ORIG, days=1, fleet=3900, flat=0, seed=1)
    same = all(a[k] == b[k] for k in ("within_hour", "locked", "string", "drag", "empty", "hours", "line_mi", "stands_by_hub", "worst_late_h", "peak_moving", "done")); gaps = [gap_ft(45, lambda x: 0 * x + s, 1)[0] / 66 for s in (0, -.03)]; theirs = [(SC.curve(4 * SC.MOTOR, SC.PLAN_G, s, 45 * SC.MPH)[0][-1] + SC.MARGIN) / 66 for s in (0, -.03)]
    off = [abs(abs(STOP[PUT[r["from"]]] - STOP[PUT[r["to"]]]) - float(r["first_line_miles"])) for r in NEW if PUT[r["from"]] in STOP and PUT[r["to"]] in STOP]
    OUT["checks"] = dict(copy_equals_original=same, gap_flat_s=round(gaps[0], 1), gap_down_3pct_s=round(gaps[1], 1), swarm_controls_own=[round(x, 1) for x in theirs], trip_miles_off=dict(average=round(sum(off) / len(off), 1), most=round(max(off), 1)))
    print(f"CHECKS  my copy gives the original's numbers: {same}.  Gap {gaps[0]:.1f} s flat, {gaps[1]:.1f} s down 3% (swarm-control's own: {theirs[0]:.1f}, {theirs[1]:.1f}).  Trip miles against flows.csv: {sum(off) / len(off):.1f} off on average, {max(off):.1f} at most (sites moved to stops)")
    if not same: raise SystemExit("the copy no longer gives the original's numbers: stop")
    # 2. the hills and the rule
    pairs = [(x, y) for a, b in zip(ORDER, ORDER[1:]) for x, y in ((a, b), (b, a))]; OUT["hills"] = [dict(track=f"{x} > {y}", at_45=hill(STOP[x], STOP[y]), with_rule=hill(STOP[x], STOP[y], True)) for x, y in pairs]
    OUT["rule"] = dict(mph=30, north=[[round(a, 1), round(b, 1)] for a, b, _ in SPOTS[1]], south=[[round(END - a, 1), round(END - b, 1)] for a, b, _ in SPOTS[-1]], miles_from="the south end, by Mason", minutes_end_to_end=[round(sum(hill(STOP[a], STOP[b], True)["lost_min"] for a, b in w), 1) for w in (list(zip(ORDER, ORDER[1:])), [(b, a) for a, b in zip(ORDER, ORDER[1:])])])
    print(f"\nTHE RULE  30 mph going north at miles {OUT['rule']['north']}, going south at {OUT['rule']['south']}; slow down before the spot. End to end it costs {OUT['rule']['minutes_end_to_end']} min north, south\n  seconds from nose to nose for strings of 10, and the gap from tail to nose:")
    for h in OUT["hills"]: print(f"  {h['track']:36s} 45 mph: every {h['at_45']['every_s']:3.0f} s, gap {h['at_45']['gap_s']:4.1f} (mile {h['at_45']['mile']:5.1f})   with the rule: every {h['with_rule']['every_s']:3.0f} s, gap {h['with_rule']['gap_s']:4.1f}")
    # 3. the sheet's own shut-track numbers, on real hills
    print("\nONE TRACK SHUT 8 TO 10 AM, 8 days, share within an hour of plan: average (worst day)"); OUT["track_shut"] = {}; full, never = full_list(); own = sum(f[2] for f in full)
    for nm, fl, whole, cars, kinds in (("10,000 a day", freight(False, old=10000, big=False), True, 3900, 4), ("15,000 a day", freight(False, old=15000, big=False), True, 6600, 4), ("the full list on the first line alone", full, False, None, 3)):
        R = OUT["track_shut"][nm] = {}
        if whole: L = LEAD[nm.split(" ")[0].replace(",", "")]["blocked_day"][-1]; R["the sheet"] = dict(average=L[1], worst=L[2], cars=L[0]); n, legs = net("shut_flat", fl, True); R["flat, the old way to count junctions"] = shut(n, legs, cars, track(legs, RICK, NEWA), flat=0)
        else: n, legs = net("shut_full", fl, False, "slow"); c = OUT["full_list_cars"] = cars_needed(n, legs, own, **FIX); cars = c["working"]; R["boxes"] = round(own); R["boxes_that_never_touch_the_first_line"] = round(never)
        for tag, h, k in (("flat, the settled junction rule", None, TEN), ("real hills, no fix", 45, TEN), ("real hills, both fixes", "slow", FIX)):
            n, legs = net("shut_" + ("whole" if whole else "full") + "_" + str(h), fl, whole, h); RN = track(legs, RICK, NEWA); z = days(n, cars, range(1, 9), **k); R[tag] = dict(same_track=shut(n, legs, cars, RN, **k), worst_track=worst_shut(n, legs, cars, [RN] + worst_tracks(n, legs, cars, **k), **k), normal_day=round(mean(z, "within_hour"), 4), hours_a_box=round(mean(z, "hours"), 3))
        print(f"  {nm}, {cars:,} cars" + (f": the sheet {pc(R['the sheet'])}; my copy on the same terms {pc(R['flat, the old way to count junctions'])}" if whole else f", {own:,.0f} boxes ({never:.0f} more never touch it)"))
        for tag in list(R)[-3:]: x = R[tag]; print(f"      {tag:32s} Rickenbacker to New Albany shut: {pc(x['same_track'])}   the worst track shut, {x['worst_track']['track']}: {pc(x['worst_track'])}   normal day {x['normal_day']:.1%}, {x['hours_a_box']:.2f} h a box", flush=True)
        R["fixes_cost_min_a_box"] = round((R["real hills, both fixes"]["hours_a_box"] - R["real hills, no fix"]["hours_a_box"]) * 60, 1)
    n, _ = net("only_slower", freight(False, old=10000, big=False), True, "slow"); OUT["track_shut"]["slow_spots_alone_cost_min_a_box"] = round((mean(days(n, 3900, range(1, 9)), "hours") - OUT["track_shut"]["10,000 a day"]["real hills, no fix"]["hours_a_box"]) * 60, 1)
    print(f"  the two fixes cost an average trip {OUT['track_shut']['10,000 a day']['fixes_cost_min_a_box']} min at 10,000 a day, of which {OUT['track_shut']['slow_spots_alone_cost_min_a_box']} for the slow spots")
    # 4. the first line alone
    print("\nTHE FIRST LINE ALONE, 227 miles, on a normal day\n" + HEAD); OUT["first_line"] = {}
    for nm, fl, h, k in (("likely", freight(True, old=1640, named=True), 45, TEN), ("high", freight(True, "boxes_high", old=1640, named=True), 45, TEN), ("full list", full, "slow", FIX)):
        n, legs = net("first_" + nm.replace(" ", "_"), fl, False, h); B = sum(f[2] for f in fl); c = OUT["full_list_cars"] if nm == "full list" else cars_needed(n, legs, B, **k); q = look(days(n, c["working"], range(1, 9), **k)); q["cars_needed"] = c; q["by_kind"] = {KIND[z]: round(sum(f[2] for f in fl if f[4] == z)) for z in range(5)}; q["fixes"] = bool(k); OUT["first_line"][nm] = q
        say(f"{nm}, {B:,.0f} boxes, {c['working']:,} cars ({c['owned']:,} owned){', both fixes' if k else ''}", q); print(f"      with {c['shut']['track']} shut: {pc(c['shut'])}; with far more cars {c['shut_with_far_more_cars']:.1%}")
    LK = freight(True, old=1640, named=True); B = sum(f[2] for f in LK); w = sum(f[2] for f in LK if f[4] == 0); c = OUT["first_line"]["likely"]["cars"]
    q = OUT["first_line"]["the likely boxes, old pattern"] = look(days(net("first_old_pattern", [(a, b, m * B / w, 0, 0) for a, b, m, _, z in LK if z == 0], False, 45)[0], c, range(1, 9))); say(f"the same {B:,.0f} boxes spread by the old pattern, same cars", q)
    for x in (5, 8): q = OUT["first_line"][f"likely times {x}"] = look(days(net("first_grown", [(a, b, m * x, h, z) for a, b, m, h, z in LK], False, "slow")[0], B * x * .42, **FIX)); say(f"the likely boxes times {x}: {B * x:,.0f}, both fixes", q)
    OUT["lumps"] = {}; c = OUT["first_line"]["full list"]["cars"]
    for nm, fl in (("full list, every train box ready between 6 and 7 am", hours(full, 4, 106)), ("full list, train boxes let out evenly all day", hours(full, 4, 1)), ("full list, the mill ships evenly day and night", hours(full, 1, 1))): q = OUT["lumps"][nm] = look(days(net("lump", fl, False, "slow")[0], c, range(1, 9), **FIX)); say(nm, q)
    # 5. the whole line
    BASE, LIKE, HIGH = freight(False, old=10000, big=False), freight(False, old=10000), freight(False, "boxes_high", old=10000); WITHSEA = LIKE + sea(5000); W4 = {"10,000 on the old pattern": (BASE, 3900), "and the big flows": (LIKE, 4800), "and the big flows, high": (HIGH, 5200), "and 5,000 off the sea line": (WITHSEA, 4800)}
    print("\nTHE WHOLE LINE on a normal day\n" + HEAD); OUT["whole_line"] = {k: {} for k in W4}; NET = {}
    for tag, h, k in (("as asked, flat", None, TEN), ("real hills, no fix", 45, TEN), ("real hills, both fixes", "slow", FIX)):
        print(f"  {tag}:")
        for nm, (fl, cars) in W4.items(): NET[nm, tag] = net("whole_" + re.sub(r"\W+", "_", nm + " " + tag), fl, True, h); q = OUT["whole_line"][nm][tag] = look(days(NET[nm, tag][0], cars, **k)); say(f"{nm} ({q['boxes']:,}; {cars:,} cars)", q)
    print("  one change at a time, real hills:"); OUT["changes"] = {}; A, S_, FX = "and the big flows", "and 5,000 off the sea line", "real hills, both fixes"; NS = [(RICK, NEWA, JEFF)]; bridged = net("sea_flyover", WITHSEA, True, "slow", over=NS); night = net("sea_night", LIKE + sea(5000, hours=2), True, "slow")      # the sea run takes about 12 hours (work/sea-line/), so a box can be timed to come in at night: the rush 12 hours later
    for nm, n, cars, k in (("big flows: only 30 mph at the six spots", NET[A, FX][0], 4800, TEN), ("big flows: only groups every 20 minutes, sorted by exit", NET[A, "real hills, no fix"][0], 4800, FIX), ("sea line: groups every 30 minutes, sorted, and 30 mph", NET[S_, FX][0], 4800, dict(slot=30, byexit=1)), ("sea line: 30 mph and a flyover, groups every 10 minutes", bridged[0], 4800, TEN), ("sea line: both fixes and a flyover", bridged[0], 4800, FIX),
                             ("sea line: both fixes, sea boxes spread over 24 hours", net("sea_even", LIKE + sea(5000, hours=1), True, "slow")[0], 4800, FIX), ("sea line: both fixes, sea boxes come in at night", night[0], 4800, FIX), ("only 1,000 a day off the sea line, no fix", net("sea_1000", LIKE + sea(1000), True, 45)[0], 4800, TEN)): q = OUT["changes"][nm] = look(days(n, cars, **k)); say(nm, q)
    # 6. cars
    print("\nCARS for the whole line: 97% on a normal day, and enough that more cars stop helping when the worst track is shut"); OUT["cars"] = {}; mine = sum(f[2] for f in LIKE)
    for nm, (n, legs), b, k in (("10,000 on the old pattern", NET["10,000 on the old pattern", FX], 10000, FIX), (A, NET[A, FX], mine, FIX), ("and the big flows, high", NET["and the big flows, high", FX], sum(f[2] for f in HIGH), FIX), (S_, NET[S_, FX], mine, FIX), ("the sea line and a flyover", bridged, mine, FIX), ("the sea line, boxes in at night", night, mine, FIX)):
        c = OUT["cars"][nm] = cars_needed(n, legs, b, **k); print(f"  {nm:32s} {c['working']:,} working, {c['owned']:,} owned; {c['shut']['track']} shut: {pc(c['shut'])}, with far more cars {c['shut_with_far_more_cars']:.1%}", flush=True)
    print("\nEVERY TRACK on the first line shut in turn, both ways, 8 days each: the lowest average and the worst single day on any track"); OUT["every_track_shut"] = {}; B4 = "10,000 on the old pattern"
    for nm, (n, legs), c in (("10,000 a day, the plan's cars", NET[B4, FX], 3900), ("10,000 a day, more cars", NET[B4, FX], OUT["cars"][B4]["working"]), ("sea line, boxes in the usual rush", NET[S_, FX], OUT["cars"][S_]["working"]), ("sea line, boxes in at night", night, OUT["cars"]["the sea line, boxes in at night"]["working"])):
        e = OUT["every_track_shut"][nm] = every_track(n, legs, c, **FIX); print(f"  {nm:36s} {c:,} cars: lowest average {e['lowest_average']['average']:.1%} ({e['lowest_average']['track']}), worst single day {e['worst_single_day']['worst']:.1%} ({e['worst_single_day']['track']})", flush=True)
    # 7. stands
    print("\nSTANDS / boxes slid on or off in the busiest hour"); cols = [("first, likely", OUT["first_line"]["likely"]), ("first, high", OUT["first_line"]["high"]), ("first, full list", OUT["first_line"]["full list"]), ("10,000 as asked", OUT["whole_line"]["10,000 on the old pattern"]["as asked, flat"]), ("+ big flows", OUT["whole_line"][A][FX]), ("+ high", OUT["whole_line"]["and the big flows, high"][FX]), ("+ sea line", OUT["whole_line"][S_][FX]), ("sea, at night", OUT["changes"]["sea line: both fixes, sea boxes come in at night"])]
    print(f"  {'':18s}" + "".join(f"{c:>17s}" for c, _ in cols)); cell = lambda q, s: f"{q['stops'][s]['stands']:4d} / {q['stops'][s]['slides_busiest_hour']:3d}" if s in q["stops"] else "-"
    for s in sorted(OUT["whole_line"][S_][FX]["stops"], key=lambda s: -OUT["whole_line"][S_][FX]["stops"][s]["stands"]): print(f"  {s:18s}" + "".join(f"{cell(q, s):>17s}" for _, q in cols))
    print(f"  {'all stops':18s}" + "".join(f"{q['stands']:>17,d}" for _, q in cols) + f"     the sheet: {LEAD['10000']['stands']:,} at 10,000 a day"); OUT["stands"] = {c: {s: h["stands"] for s, h in q["stops"].items()} | {"all": q["stands"]} for c, q in cols}
    # 8. what the shared sheet should say, under its own names
    sheet = json.load(open(os.path.join(W, "..", "spec", "numbers.json"), encoding="utf-8")); TS, E4, b4 = OUT["track_shut"], OUT["every_track_shut"], OUT["whole_line"][B4][FX]; g = [h["with_rule"]["gap_s"] for h in OUT["hills"]]; plan, more = E4["10,000 a day, the plan's cars"], E4["10,000 a day, more cars"]
    OUT["for_the_sheet"] = {k: dict(value=v, low=lo, high=hi, on_the_sheet_when_run=sheet.get(k, {}).get("value"), why=why, source="work/traffic-new/traffic_new.py") for k, v, lo, hi, why in (
        ("cars_owned", OUT["cars"][B4]["owned"], None, None, f"10,000 a day on real hills with both rules. With 3,900 working, a day with {plan['worst_single_day']['track']} shut falls to {plan['worst_single_day']['worst']:.1%}. With {more['cars']:,} working no track has a day under {more['worst_single_day']['worst']:.1%}. 10% in the shop is a guess"),
        ("group_min", 20, None, None, "groups leave every 20 minutes, sorted by where they turn off"), ("hill_slow_mph", 30, None, None, "at the six spots in `rule`, slowing down before each"),
        ("switch_gap_s", 26.5, 26.5, 71, f"flat ground only. On the first line each track has its own (`hills`): {min(g):.0f} to {max(g):.0f} s with the 30 mph spots"),
        ("on_time_normal", round(TS["10,000 a day"]["real hills, both fixes"]["normal_day"], 3), None, None, "10,000 a day, real hills, both rules"), ("on_time_track_shut", round(plan["lowest_average"]["average"], 3), round(plan["worst_single_day"]["worst"], 3), None, f"10,000 a day, real hills, both rules, 3,900 cars, the worst of {plan['tracks']} tracks; low is the worst single day"),
        ("junction_wait_min", b4["rickenbacker"][0], None, b4["junction"]["longest"], "Rickenbacker, both rules; high is the longest wait at any junction"))}
    OUT["guesses"] = ["the rush hour: 2.5 times the average", "2 hours at a stand, stands 85% used", "10% of cars in the shop", "30% of sea boxes stop at Rickenbacker, 70% ride on by the old pattern", "a sea car drops its box and goes straight back empty", "which paths cross at a junction: map directions, the port in the widest gap, all on one level", "the sea line joins from the Zanesville side", "trips from the loop join the first line where their shortest way meets it (the full list only)", "most of the box counts themselves: see the source files"]
    OUT["left_out"] = ["breakdowns, snow and wind", "hills on the loop: no heights yet, run as flat", "climbs are run at 45 mph; the sheet has a full car at 33 mph up a 3% hill (spec/check.py)", "a queue so long it blocks the next junction", "running round a shut track, or past it on the other one", "the cars the sea line needs outside Ohio"]
    OUT["seconds"], OUT["simulated_days"] = round(time.time() - T0), RUNS; json.dump(OUT, open(os.path.join(ME, "traffic_new.json"), "w"), indent=1); print(f"\n{RUNS} simulated days in {time.time() - T0:.0f} seconds, 2 at a time")
