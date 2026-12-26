"""Prices the finished line with real counts, the own land beside I-71 and the farmland part round Columbus by one rule: the rail height at every tenth of a mile, the earth to move, and what happens at each road, railroad and stream it meets.
Run: python3 work/route-own/price_own.py       After line.py and review.py final. Writes data/price.json and crossings_own.csv.
Every unit price is the line engineer's (work/line-engineer/costs.py, with its links). The rule at crossings is the farmland's (work/line-engineer/farmland.py): no road ever meets the track at its own level.
  line over   four-lane roads, ramps where that is cheaper, and railroads: the line climbs over, rail 24 ft above a road, 30 ft 4 in above a railroad
  line under  a railroad on a bank 22 ft high or more: a new railroad bridge over the line, if that is cheaper than climbing (one is: the Indiana & Ohio Railway at true mile 66)
  road over   other public roads: a new road bridge, 23 ft 4 in clear above the rail. If the line runs high there it may pass over instead, whichever is cheaper
  closed      a small road (under 500 vehicles a day) with another crossing open within 0.7 mile, joined to it by a side road
Slopes: 2% at most; 1% at most for 0.3 mile each side of a stop or a factory park and at each rescue spur, where the switches are (rule 5 in work/swarm-control/rules.md; the 0.3 mile is work/traffic-own/own_profile.py's guess)"""
import contextlib, csv, io, sys
from base import *
sys.path.insert(0, LE); sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): import costs as C, farmland as F
c = C.c; J = json.load(open(D("line.json"))); MEET = json.load(open(D("meets.json"))); mile, s, kind = (np.array(J[k]) for k in ("mile", "s", "kind")); gm, gf = np.array(J["ground_mile"]), np.array(J["ground_ft"], float); GRADE, BANK_MAX, ST = .0199, 50, 1.5
UNDER_RAIL, UNDER_TIMES = 28.0, 2.5                                                                # under a railroad that lies on a bank: 21 ft clear (Ohio law), 5 ft of beams, 2 ft of track; 2.5 times the price of a bridge over, because its trains keep running (guess)
OVER_ROAD, OVER_RAIL, ROAD_H = 24.0, F.OVER_RAIL_FT, F.CLEAR_FT + F.BEAM_FT + 2.5                      # rail height over a road and a railroad; a road's height over the ground when it passes over a line lying 2.5 ft up
def runs(u): cuts = np.r_[0, np.flatnonzero(np.diff(u.astype(int))) + 1, len(u)]; return [(float(mile[a]), float(mile[b - 1])) for a, b in zip(cuts[:-1], cuts[1:]) if u[a]]
s_at = lambda m: float(np.interp(m, mile, s)); RUNS, PIECES = runs((kind == "own") | (kind == "farm")), runs(kind == "own"); FARM_ = (PIECES[1][1], PIECES[2][0])          # RUNS: land of our own without a break, before and after the river bridge; the rail height is found over a whole run. PIECES: the three parts beside I-71. FARM_: the part round Columbus between the last two
ZONES = [("own", *PIECES[0]), ("own", *PIECES[1]), ("farm", *FARM_), ("own", *PIECES[2])]; assert len(RUNS) == 2 and len(PIECES) == 3
LOW = 29.0                                                                                         # ft. The old height file lies this much too low outside the farmland: work/power-engineer/profile.py adds the heights up from slopes, and lost 29 ft where it held six steep steps in Cincinnati to 4%. Checked against the USGS at six spots
H71 = np.array([float(r["height_m"]) / .3048 for r in R]) + LOW * ((S < 68.3) | (S >= 134.8))
STOPS = {"South end": 0.0, "Clinton": 25.0, "Jeffersonville and Fayette": 40.5, "Morrow": 146.0, "Mansfield": 169.0, "Ashland and Medina": 189.0, "Rickenbacker": 79.8, "Intel": 114.6}      # route miles of the stops and parks. Two were moved off a valley: at 188.0 the line is up to 34 ft over one, at 189.0 it is near the ground. At Mansfield both 168.6 and 169.0 have a valley beside them: at 169.0 the track is 22 ft up, and only 168.7 to 168.9 is near the ground (2 to 13 ft), so the port belongs there
NEAR, FLAT = .3, .0099; JUNCTIONS = [float(np.interp(x, s, mile)) for x in STOPS.values()]
SPURS = [q["mile"] for q in json.load(open(D("spurs.json")))["spurs"] if q["kind"] != "middle"] if os.path.exists(D("spurs.json")) else []          # the rescue spurs spurs.py picked: their switch sits on 1% too
def merge(rows):
    """a divided road is two lines on the map, a double track is two, a stream may touch the line twice at one bend: count each place once"""
    out = []
    for r in rows:
        r = dict(r); r["n"] = 1
        if r["what"] == "road" and r["kind"] == "BK": r["what"], r["name"] = "path", r["name"].replace("BK", "bike path").strip()
        if r["what"] == "railroad" and r["name"].startswith("no owner"): r["what"], r["name"] = "old railroad bed", "old railroad bed, no owner on record"
        last = next((q for q in reversed(out) if q["what"] == r["what"] and r["mile"] - q["mile"] <= (.06 if q["name"][:9] == r["name"][:9] and r["what"] != "stream" or q["name"] == r["name"] != "unnamed" else .015)), None)
        if last is None: out.append(r)
        else:
            last["n"] += 1; last["cars"] = max(last["cars"] or 0, r["cars"] or 0) or None; last["lanes"] = max(last["lanes"] or 0, r["lanes"] or 0) or None
            if r["kind"] == "IR" and last["kind"] != "IR": last["kind"], last["name"], last["id"] = r["kind"], r["name"], r["id"]
    return out
MARSH = {k: sum(t[4] for t in json.load(open(D("review.json")))[q] if t[0] == "lake" and "swamp" in t[1]) for k, q in (("own", "touches"), ("farm", "touches_farmland"))}      # miles inside a mapped swamp
WATER = {"Big Darby Creek": 400, "Scioto River": 300, "Big Walnut Creek": 300, "Walnut Creek": 300}      # feet of bridge; other named streams 105. The three round Columbus: work/line-engineer/costs.py
X = merge(MEET); ROADS = [r for r in X if r["what"] == "road"]
for r in X:
    if r["what"] in ("railroad", "old railroad bed", "path"): r["fix"] = "line over"
    elif r["what"] == "stream": r["fix"] = "bridge" if r["name"] != "unnamed" else "culvert"
    elif r["kind"] == "IR" and "71" in r["name"]: r["fix"] = "flyover over I-71"
    elif (r["lanes"] or 2) >= 4: r["fix"] = "line over"
    else: r["fix"] = "over or under"
for r in sorted(ROADS, key=lambda r: r["cars"] if r["cars"] else 499):
    if r["fix"] == "over or under" and r["kind"] in ("TR", "CR", "MR") and (r["cars"] or 499) < 500 and any(o is not r and o["fix"] != "closed" and o["kind"] != "RA" and "IR 71" not in o["name"] and abs(o["mile"] - r["mile"]) <= .7 for o in ROADS): r["fix"] = "closed"
def under(v, dz):
    """a road bridge over the line when the rail there is dz ft above the ground: taller banks if the line runs high, less bank and a longer bridge if it runs in a cut"""
    dz = np.asarray(dz, float); return np.maximum(120, F.BED_FT + 4 * np.maximum(0, -dz) + 30) * 36 * v["bridge"] + 56000 * np.maximum(0, (ROAD_H + dz - 2.5) / ROAD_H) ** 2.5 * v["move_earth"] + 1500 / 5280 * v["local_road"]
def over(v, r):
    long = 250 if (r["lanes"] or 2) >= 4 and r["kind"] != "RA" else max(120, 60 / math.sin(math.radians(max(20, r["angle"])))); return long * 40 * v["bridge_over_traffic"]
AREA = lambda d: F.BED_FT * d + F.SLOPE * d * d
def nodes(a, b):
    """a spot every tenth of a mile from a to b, with one right at each joint"""
    k = [a] + [x for _, x, _ in ZONES if a + .01 < x < b - .01] + [b]; return np.concatenate([np.linspace(x, y, max(2, int(round((y - x) / .1))) + 1)[(1 if i else 0):] for i, (x, y) in enumerate(zip(k, k[1:]))])
def heights(at, v, z0=None, z1=None):
    """the cheapest rail height over the spots at (true miles, a tenth apart), crossings and all; the sum in work/lead/worries/own_land.py with the climbs over railroads and big roads added"""
    a, b, n = at[0], at[-1], len(at); step = (b - a) / (n - 1) * 5280; g = np.interp(at, gm, gf); J_ = np.arange(-90, 91) * ST; k = np.hanning(33); k /= k.sum(); mid = np.convolve(np.pad(g, 16, mode="edge"), k, "valid"); q = np.arange(n)
    if z0 is not None: mid += (z0 - mid[0]) * np.exp(-q / 12)
    if z1 is not None: mid += (z1 - mid[-1]) * np.exp(-q[::-1] / 12)
    mid = np.round(mid / ST) * ST; land = step / 43560 * v["land"] * v["land_times"]; reach = np.r_[0, GRADE * np.diff(at) * 5280]; between_ = (at[1:] + at[:-1]) / 2          # reach[i]: how much the rail may rise or fall from point i - 1 to point i
    for m, w in [(m, NEAR + .1) for m in JUNCTIONS] + [(m, .15) for m in SPURS]: u = np.abs(between_ - m) <= w; reach[1:][u] = FLAT * np.diff(at)[u] * 5280                      # a step is a tenth of a mile, so a little wider than 0.3
    def price(h): d = np.abs(h); return np.where(h > BANK_MAX, step * 40 * v["bridge"], AREA(d) * step / 27 * v["move_earth"] + np.maximum(0, F.BED_FT + 2 * F.SLOPE * d - 120) * land)
    L = [price(mid[i] + J_ - 2.5 - g[i]) for i in range(n)]; here = [(int(np.argmin(abs(at - r["mile"]))), r) for r in X if a <= r["mile"] <= b]
    for i, r in here:
        dz = mid[i] + J_ - (r.get("ground_ft") or g[i])
        if r["what"] == "railroad": L[i] = L[i] + np.where(dz >= OVER_RAIL, over(v, r), np.where((dz <= -UNDER_RAIL) & (mid[i] + J_ - g[max(0, i - 1):i + 2].min() >= -6), UNDER_TIMES * over(v, r), 1e11))
        elif r["what"] == "stream" and r["fix"] == "bridge": L[i] = np.where(dz >= 10, L[i], 1e11)
        elif r["fix"] in ("line over", "flyover over I-71") and r["what"] == "road": L[i] = np.where(dz >= OVER_ROAD, L[i], 1e11)
        elif r["fix"] == "over or under": L[i] = L[i] + np.where(dz >= OVER_ROAD, np.minimum(over(v, r), under(v, dz)), under(v, dz))
    best = np.where(abs(mid[0] + J_ - z0) <= .8, L[0], 1e12) if z0 is not None else L[0].copy(); come = []
    for i in range(1, n):
        dz = mid[i] - mid[i - 1]; lo, hi = math.ceil((dz - reach[i]) / ST), math.floor((dz + reach[i]) / ST); c_, w = np.full(len(J_), 1e13), np.zeros(len(J_), int)
        for o in range(lo, hi + 1): p = np.full(len(J_), 1e13); u = slice(max(0, -o), min(len(J_), len(J_) - o)); p[u] = best[max(0, o):len(J_) + min(0, o)]; t = p < c_; c_[t] = p[t]; w[t] = o
        best = c_ + L[i]; come.append(w)
    if z1 is not None: best = np.where(abs(mid[-1] + J_ - z1) <= .8, best, 1e13)
    j = int(best.argmin()); z = [mid[-1] + J_[j]]
    for i in range(n - 1, 0, -1): j += come[i - 1][j]; z.append(mid[i - 1] + J_[j])
    z = np.array(z[::-1]); return dict(at=at, g=g, z=z, h=z - 2.5 - g, step=step, cost=float(best.min()), here=[(float(z[i] - (r.get("ground_ft") or g[i])), r) for i, r in here])
def zone(p, k, a, b, last):
    """the part of a run from true mile a to b, with its own earth, land and crossings"""
    u = np.flatnonzero((p["at"] >= a - 1e-9) & ((p["at"] < b - 1e-9) | last)); at, g, z, h, step = p["at"][u], p["g"][u], p["z"][u], p["h"][u], p["step"]; tall = h > BANK_MAX; d = np.abs(np.where(tall, 0, h)); w = slice(u[0], u[-1] + 2)
    return dict(kind=k, at=at, g=g, z=z, h=h, step=step, miles=b - a, cut=float(AREA(np.maximum(-h, 0)).sum() * step / 27), fill=float(AREA(np.where(tall, 0, np.maximum(h, 0))).sum() * step / 27), long_ft=float(tall.sum() * step), acres=float(np.maximum(120, F.BED_FT + 2 * F.SLOPE * d).sum() * step / 43560), steepest=float((100 * abs(np.diff(p["z"][w])) / np.diff(p["at"][w]) / 5280).max()), here=[q for q in p["here"] if a <= q[1]["mile"] < b or (last and q[1]["mile"] >= b)])
def whole(v):
    """the rail height of the whole line on our own land, then the price of the part beside I-71 (own) and of the part round Columbus (farm)"""
    ends = [(None, float(np.interp(s_at(RUNS[0][1]), S, H71))), (float(np.interp(s_at(RUNS[1][0]), S, H71)), float(np.interp(s_at(RUNS[1][1]), S, H71)) + C.RISE)]          # the last run ends on top of the flyover over I-71's northbound lanes
    P = []
    for (a, b), z in zip(RUNS, ends): p = heights(nodes(a, b), v, *z); P += [zone(p, k, x, y, y == b) for k, x, y in ZONES if x >= a - 1e-9 and y <= b + 1e-9]
    assert len(P) == 4; out = dict(P=P, **{k: bill(v, [p for p in P if p["kind"] == k], k) for k in ("own", "farm")}); out["rows"] = sorted(out["own"]["rows"] + out["farm"]["rows"], key=lambda r: r["mile"]); return out
def bill(v, P, k):
    miles = sum(p["miles"] for p in P); cy = sum(max(p["cut"], p["fill"]) for p in P); og = C.open_ground(v, cy / miles); land = og.pop("land"); part = {n: x * miles for n, x in og.items()}; part["land"] = sum(p["acres"] for p in P) * v["land"] * v["land_times"]; part["long bridges over valleys"] = sum(p["long_ft"] for p in P) * 40 * v["bridge"]; q = {n: 0.0 for n in ("roads over", "roads closed", "line over roads", "over railroads and old beds", "stream bridges", "culverts")}; done = []
    for p in P:
        for dz, r in p["here"]:
            was = sum(q.values()); f = r["fix"]
            if f == "over or under": u, o = float(under(v, dz)), over(v, r); f = "line over" if dz >= OVER_ROAD and o < u else "road over"; q["line over roads" if f == "line over" else "roads over"] += o if f == "line over" else u
            elif f == "closed": q["roads closed"] += .25 * v["local_road"] * (.2 if v is C.V[0] else 1 if v is C.V[1] else 2)
            elif f == "line over":
                if r["what"] == "railroad" and dz < 0: f = "line under"
                q["line over roads" if r["what"] == "road" else "over railroads and old beds"] += over(v, r) * (UNDER_TIMES if f == "line under" else 1)
            elif f == "bridge": q["stream bridges"] += WATER.get(r["name"], 105) * 40 * v["bridge"]
            elif f == "culvert": q["culverts"] += 800 * v["culvert"]
            done.append({**r, "fix": f, "part": k, "rail_above_ground_ft": round(dz, 1), "direct": sum(q.values()) - was})
    q["bridges over marshes"] = MARSH[k] * 5280 * 40 * v["bridge"]
    part.update(q); return dict(P=P, miles=miles, cy=cy, part=part, rows=done, total=C.all_in(sum(part.values()), v, False))
def between(v, w, a, b):
    """all-in dollars for our own land from true mile a to b, beside I-71 or round Columbus, out of a priced line w = whole(v)"""
    og = C.open_ground(v, 0); d = 0
    for p in w["P"]:
        u = (p["at"] >= a) & (p["at"] < b); u[-1] = u[-1] and p["at"][-1] <= b
        if not u.any(): continue
        tall = p["h"] > BANK_MAX; x = AREA(np.abs(np.where(tall, 0, p["h"]))); k = u.sum() / len(u) * p["miles"]
        d += k * (og["track"] + og["fence and service road"] + og["signals, watch wire, gates"]) + max(p["cut"], p["fill"]) * v["move_earth"] * x[u].sum() / x.sum() + (tall & u).sum() * p["step"] * 40 * v["bridge"] + np.maximum(120, F.BED_FT + 2 * F.SLOPE * np.abs(np.where(tall, 0, p["h"])))[u].sum() * p["step"] / 43560 * v["land"] * v["land_times"]
    return C.all_in(d + sum(r["direct"] for r in w["rows"] if a <= r["mile"] < b), v, False)
NAMES_ = {"own": "own land beside I-71", "farm": "farmland round Columbus"}
def facts(T, k):
    """the numbers of one part, out of the three priced lines"""
    W1 = T[1][k]; P = W1["P"]; cnt = {}
    for r in W1["rows"]: cnt[r["what"], r["fix"]] = cnt.get((r["what"], r["fix"]), 0) + 1
    return dict(total=[t[k]["total"] for t in T], miles=W1["miles"], cy_a_mile=W1["cy"] / W1["miles"], long_ft=sum(p["long_ft"] for p in P), acres=sum(p["acres"] for p in P), deepest=max(float(-p["h"].min()) for p in P), highest=max(float(p["h"].max()) for p in P), steepest=max(p["steepest"] for p in P), count={f"{a}, {b}": n for (a, b), n in sorted(cnt.items())}, parts=[t[k]["part"] for t in T])
if __name__ == "__main__":
    T = [whole(v) for v in C.V]; W1 = T[1]; o, f_ = facts(T, "own"), facts(T, "farm")
    for k, q in (("own", o), ("farm", f_)):
        print(f"{NAMES_[k]}, {q['miles']:.1f} true miles: ${q['total'][0] / 1e6:,.0f} / {q['total'][1] / 1e6:,.0f} / {q['total'][2] / 1e6:,.0f}M, a mile {q['total'][0] / 1e6 / q['miles']:.1f} / {q['total'][1] / 1e6 / q['miles']:.1f} / {q['total'][2] / 1e6 / q['miles']:.1f}")
        print("  earth, cubic yards a mile", round(q["cy_a_mile"]), "| long bridges ft", round(q["long_ft"]), "| acres", round(q["acres"]), "| deepest cut", round(q["deepest"]), "highest bank", round(q["highest"]), "steepest %", round(q["steepest"], 2)); print("  what it meets:", q["count"]); print("  $M direct, likely:", {n: round(x / 1e6) for n, x in q["parts"][1].items()})
    with open(os.path.join(H, "crossings_own.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["route_mile", "miles_from_south_end", "what", "name", "lanes", "vehicles_a_day", "fix", "rail_above_ground_ft", "angle_degrees", "lon", "lat", "part"])
        for r in W1["rows"]: w.writerow([f"{s_at(r['mile']):.2f}", f"{r['mile']:.2f}", r["what"], " ".join(x for x in r["name"].split() if x != "None"), r["lanes"] or "", r["cars"] or "", r["fix"], r["rail_above_ground_ft"], r["angle"], r["lon"], r["lat"], {"own": "own land", "farm": "farmland"}[r["part"]]])
    both = dict(total=[a + b for a, b in zip(o["total"], f_["total"])], miles=o["miles"] + f_["miles"], long_ft=o["long_ft"] + f_["long_ft"], acres=o["acres"] + f_["acres"], deepest=max(o["deepest"], f_["deepest"]), highest=max(o["highest"], f_["highest"]), steepest=max(o["steepest"], f_["steepest"]), count={k: o["count"].get(k, 0) + f_["count"].get(k, 0) for k in sorted({*o["count"], *f_["count"]})})
    json.dump({"what_is_what": "the first keys are the own land beside I-71 only, as before; farmland is the part round Columbus; both adds the two", **o, "pieces": PIECES, "farmland": {**f_, "piece": FARM_}, "both": both, "rail": [[round(float(a), 2), round(float(g), 1), round(float(z), 1)] for p in W1["P"] for a, g, z in zip(p["at"], p["g"], p["z"])]}, open(D("price.json"), "w"), separators=(",", ":"))
