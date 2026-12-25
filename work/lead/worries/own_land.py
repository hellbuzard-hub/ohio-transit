"""ChatGPT's strongest advice: take the line out of the middle of I-71. Here it is, priced on real ground with the line engineer's own prices.
The line runs about a mile east of I-71 on its own land from Mason to near Brunswick, joins the farmland route round Columbus that is already in the plan, and only
the last 13 miles, where towns fill both sides, stay in the middle. The Little Miami gorge keeps its bridge.
Run: python3 work/lead/worries/own_land.py    Needs side_ground.csv (fetch_side.py). Writes own_land.json. Good to about half a mile: nobody has walked it."""
import contextlib, csv, io, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); LE = os.path.join(W, "line-engineer"); sys.path.insert(0, LE); sys.dont_write_bytecode = True
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import costs as C, farmland as F
c = C.c; ROWS = list(csv.DictReader(open(os.path.join(H, "side_ground.csv")))); G = {s: np.array([[float(r["route_mile"]), float(r["ground_ft"])] for r in ROWS if r["side"] == s]) for s in ("west", "east")}
COL = c.bypass_miles(); GORGE = (34.2, 36.1); IN_AT = 218.0                                       # I-71 miles. The gorge keeps the plan's own bridge; from mile 218 towns fill both sides (my reading of the map)
to71 = lambda m: m + 26.5 if m <= 68.3 else m - 134.8 + 139.2                                       # route mile to I-71 mile
base_rows = F.crossings(); per_mile = {k: sum((r["what"], r["fix"]) == k for r in base_rows) / COL for k in (("road", "road over"), ("road", "closed"), ("road", "line over"), ("railroad", "line over"), ("stream", "bridge"), ("stream", "culvert"))}
BANK_MAX = 50                                                                                        # ft: a taller bank is built as a bridge on legs. 28 round Columbus, where the ground is flat; railroads in hills build banks of 50 ft and more (guess)
def ground(side, a, b, grade, v):
    """the cheapest rail height at every tenth of a mile, cutting through hills and filling valleys, never steeper than `grade`. Dynamic programming on a 1.5 ft grid, 100 ft up or down from the smoothed ground"""
    g = G[side]; m = np.array([to71(x) for x in g[:, 0]]); g = g[(m >= a) & (m < b)][:, 1]; n = len(g); st = 1.5; J = np.arange(-80, 81) * st; k = np.hanning(33); k /= k.sum(); mid = np.convolve(np.pad(g, 16, mode="edge"), k, "valid"); mid = np.round(mid / st) * st
    area = lambda d: F.BED_FT * d + F.SLOPE * d * d; land = 528 / 43560 * v["land"] * v["land_times"]
    def price(h): d = np.abs(h); wide = np.maximum(0, F.BED_FT + 2 * F.SLOPE * d - 120); return np.where(h > BANK_MAX, 528 * 40 * v["bridge"], area(d) * 528 / 27 * v["move_earth"] + wide * land)
    L = [price(mid[i] + J - 2.5 - g[i]) for i in range(n)]; best = L[0].copy(); come = []; reach = grade * 528
    for i in range(1, n):
        dz = mid[i] - mid[i - 1]; lo = np.ceil((dz + J[0] * 0 - reach) / st).astype(int); hi = np.floor((dz + reach) / st).astype(int); c_ = np.full(len(J), np.inf); w = np.zeros(len(J), int)          # height j now, j + o before: |mid + J[j] - midprev - J[j + o]| <= reach
        for o in range(lo, hi + 1):
            q = np.full(len(J), np.inf); s_ = slice(max(0, -o), min(len(J), len(J) - o)); q[s_] = best[max(0, o):len(J) + min(0, o)]; t_ = q < c_; c_[t_] = q[t_]; w[t_] = o
        best = c_ + L[i]; come.append(w)
    j = int(best.argmin()); z = [mid[-1] + J[j]]
    for i in range(n - 1, 0, -1): j += come[i - 1][j]; z.append(mid[i - 1] + J[j])
    z = np.array(z[::-1]); h = z - 2.5 - g; tall = h > BANK_MAX; cut = float(area(np.maximum(-h, 0)).sum() * 528 / 27); fill = float(area(np.where(tall, 0, np.maximum(h, 0))).sum() * 528 / 27); assert abs(np.diff(z)).max() <= reach + 1e-6
    return dict(miles=n / 10, cy=cut + fill if False else max(cut, fill), cut=cut, fill=fill, viaduct=float(tall.sum() * 528), deepest=float(-h.min()), highest=float(h.max()), steepest=float(100 * abs(np.diff(z)).max() / 528), extra_acres=float(np.maximum(0, F.BED_FT + 2 * F.SLOPE * abs(np.where(tall, 0, h)) - 120).sum() * 528 / 43560), z=z)
PARTS = [(26.5, GORGE[0]), (GORGE[1], 94.8), (139.2, IN_AT)]
def cost(side, grade, v):
    gs = [ground(side, a, b, grade, v) for a, b in PARTS]; mi = sum(g["miles"] for g in gs); cy = sum(g["cy"] for g in gs); via = sum(g["viaduct"] for g in gs); f = {k: x * mi for k, x in per_mile.items()}
    d = mi * sum(C.open_ground(v, cy / mi).values()) + f["road", "road over"] * C.road_over(v) + f["road", "closed"] * .25 * v["local_road"] * (.2 if v is C.V[0] else 1 if v is C.V[1] else 2) + f["road", "line over"] * 250 * 40 * v["bridge_over_traffic"] + f["railroad", "line over"] * 120 * 40 * v["bridge_over_traffic"] + f["stream", "bridge"] * 105 * 40 * v["bridge"] + f["stream", "culvert"] * 800 * v["culvert"] + via * 40 * v["bridge"] + sum(g["extra_acres"] for g in gs) * v["land"] * v["land_times"]
    return C.all_in(d, v, highway=False), mi, cy, via, gs
if __name__ == "__main__":
    three = C.three; base = [sum(p[2][i] for p in C.base_plan()) for i in range(3)]; print("the plan today, 227 miles, $ million:", [round(x / 1e6) for x in base]); R = dict(plan=[round(x / 1e6) for x in base])
    for side in ("east", "west"):
        for grade in (.015, .02, .03):
            t = [cost(side, grade, v)[0] for v in C.V]; _, mi, cy, via, gs = cost(side, grade, C.V[1])
            stay = [s for s in c.STRETCHES if s[3]]; keep = [0, 0, 0]
            for i, v in enumerate(C.V):
                for s in stay:
                    a, b = max(s[0], IN_AT), s[1]
                    if s[2] == "river bridge": keep[i] += C.stretch_cost(s, v)
                    elif b > a: keep[i] += C.stretch_cost((a, b, s[2], s[3], s[4]), v)
                keep[i] += C.farm_cost(v) + C.all_in(2 * C.flyover(v), v) + C.all_in(4 * C.farm_exit(v), v, False)          # round Columbus as today; into the middle near Brunswick and out at the end; all four port exits on our own land
            tot = [a + b for a, b in zip(t, keep)]; R[f"{side}, {grade:.1%}"] = dict(total=[round(x / 1e6) for x in tot], own_miles=round(mi, 1), per_mile=[round(x / mi / 1e6, 1) for x in t], cy_a_mile=round(cy / mi), long_bridge_ft=round(via), acres=round(mi * 120 * 5280 / 43560 + sum(g["extra_acres"] for g in gs)), deepest_cut=round(max(g["deepest"] for g in gs)), highest_bank=round(max(g["highest"] for g in gs)), steepest=[round(g["steepest"], 2) for g in gs], by_part=[dict(miles=round(g["miles"], 1), cy_a_mile=round(g["cy"] / g["miles"]), long_bridge_ft=round(g["viaduct"])) for g in gs])
            q = R[f"{side}, {grade:.1%}"]; print(f"{side}, no steeper than {grade:.1%}: {q['total']} $ million in all; {mi:.0f} miles on our own land at {q['per_mile']} a mile; {cy / mi / 1e3:.0f} thousand cubic yards a mile, {via:,.0f} ft of long bridges, deepest cut {q['deepest_cut']} ft, {q['acres']:,} acres", flush=True)
    json.dump(R, open(os.path.join(H, "own_land.json"), "w", encoding="utf-8", newline="\n"), indent=1)
