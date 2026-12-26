"""The first line's new height profile: 145 miles on its own land beside I-71, the rest as it was. One height every tenth of a mile, all 227 miles.
Run: python3 work/traffic-own/own_profile.py     (about 15 seconds)     Writes own_grade.csv and own_profile.json

Reads every time, copies nothing by hand: work/lead/worries/own_land.py (the lead's layout "east, 2.0%": ground, prices, earth sums), work/lead/worries/side_ground.csv (measured
ground a mile east), work/lead/power_route/data/i71_grade.csv (heights of the parts that stay). Which parts stay: work/lead/worries/steep.py.

own_land.py lays each piece by itself, to price it. A string has to run over all of them, so three things are repaired here, with the same method and the same prices:
  1. The pieces must meet. Laid one by one, they miss each other by up to 120 ft where the line goes back into the highway. Here the line takes 3 miles to move one mile
     sideways (guess, a gentle S), the ground there is blended from the two measured lines (guess: nobody has measured it), and the heights at both ends are tied.
     Where it goes back into the highway near Brunswick it first crosses the northbound lanes on a bridge, as high as the line engineer asks (costs.py, RISE).
  2. 2% must be 2% along the new line itself. A line a mile east is shorter on the inside of every curve, so a step of a tenth of an I-71 mile can be 350 ft long, not 528.
  3. Junctions sit on 1% or less (work/swarm-control/rules.md, rule 5): 0.3 mile each side of every stop on own land (0.3 is a guess).
Miles are the sheet's route miles from the south end by Mason, so every stop keeps its mile."""
import csv, json, math, os, sys
sys.dont_write_bytecode = True                                            # leaves nothing in other folders
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(ME); sys.path.insert(0, os.path.join(W, "lead", "worries"))
import own_land as O                                                      # the lead's own layout and prices. Nothing in it runs or writes on import
FT_M, CELL = 3.28084, 528.0                                               # 3.28084 as in traffic_new.py; one step of the profile, ft
TURN, FLAT, NEAR = 3.0, .01, .3                                           # miles to move a mile sideways (guess); the rule book's slope at a junction; miles each side of a stop (guess)
SIDE, GRADE = "east", .02
PARKS = {"Clinton County": 25.0, "Morrow County": 146.0, "Ashland and Medina Counties": 188.0}      # "parks" in factories_old_freight.json, the lead's file as it was; the new one has the same miles; the fourth sits at the mill's stop. Checked below
ROWS = list(csv.DictReader(open(os.path.join(W, "lead", "power_route", "data", "i71_grade.csv"), encoding="utf-8"))); N = len(ROWS); MILE = np.round(np.arange(N) * .1, 1)
OLD_Z = np.array([float(r["height_m"]) * FT_M for r in ROWS]); LON0, LAT0 = (np.array([float(r[k]) for r in ROWS]) for k in ("lon", "lat"))
E = np.full((3, N), np.nan)                                               # the line a mile east: ground ft, lon, lat
for r in csv.DictReader(open(os.path.join(W, "lead", "worries", "side_ground.csv"), encoding="utf-8")):
    if r["side"] == SIDE: E[:, round(float(r["route_mile"]) * 10)] = float(r["ground_ft"]), float(r["lon"]), float(r["lat"])
m71 = np.array([O.to71(m) for m in MILE]); PIECE = [np.flatnonzero((m71 >= a) & (m71 < b) & ((MILE < 68.3) if b < 100 else (MILE >= 134.8))) for a, b in O.PARTS]; OWN = np.zeros(N, bool)
for p in PIECE: OWN[p] = True
NAME = np.where(OWN, "own land", np.where(MILE < 20, "river bridge", np.where(MILE < 140, "farmland round Columbus", "in the middle, near Cleveland")))

# ---- where the line runs: a mile east, and an S back to the old line at each end of a piece ----
def share():
    """how far the line has moved back to the old one: 0 = a mile east, 1 = on it"""
    w = np.zeros(N); s = lambda t: (1 - np.cos(np.pi * np.clip(t, 0, 1))) / 2
    for p in PIECE:
        if p[0] > 0: w[p] = np.maximum(w[p], s(1 - (MILE[p] - MILE[p[0] - 1]) / TURN))
        if p[-1] < N - 1: w[p] = np.maximum(w[p], s(1 - (MILE[p[-1] + 1] - MILE[p]) / TURN))
    return w
BACK = share(); GROUND = np.where(OWN, (1 - BACK) * np.nan_to_num(E[0]) + BACK * OLD_Z, OLD_Z); LON, LAT = (np.where(OWN, (1 - BACK) * np.nan_to_num(E[k]) + BACK * z, z) for k, z in ((1, LON0), (2, LAT0)))
step = np.hypot(np.diff(LON) * 69.172 * np.cos(np.radians(LAT[1:])), np.diff(LAT) * 69.0) * 5280; TRUE = np.append(np.where(OWN[:-1] | OWN[1:], step, CELL), CELL)      # real length of each step on own land, ft

def lay(g, reach, v, ends=(None, None), floor=None, st=1.5):
    """own_land.ground's sum: the cheapest rail height at every point, cutting hills and filling valleys. Added: `reach` is how much each step may rise (one per step, the first and last lead to the tied `ends`),
    and `floor` is the lowest the rail may lie. With no ends, 528 ft steps and st=1.5 it gives own_land.py's numbers exactly (checked in main)"""
    n = len(g); J = np.arange(-int(120 / st), int(120 / st) + 1) * st; k = np.hanning(33); k /= k.sum(); mid = np.round(np.convolve(np.pad(g, 16, mode="edge"), k, "valid") / st) * st
    area = lambda d: O.F.BED_FT * d + O.F.SLOPE * d * d; land = 528 / 43560 * v["land"] * v["land_times"]
    def price(h): d = np.abs(h); wide = np.maximum(0, O.F.BED_FT + 2 * O.F.SLOPE * d - 120); return np.where(h > O.BANK_MAX, 528 * 40 * v["bridge"], area(d) * 528 / 27 * v["move_earth"] + wide * land)
    L = [price(mid[i] + J - 2.5 - g[i]) for i in range(n)]
    if floor is not None: L = [np.where(mid[i] + J < floor[i], np.inf, x) for i, x in enumerate(L)]
    if ends[0] is not None: L[0] = np.where(abs(mid[0] + J - ends[0]) <= reach[0] + 1e-9, L[0], np.inf)
    if ends[1] is not None: L[-1] = np.where(abs(mid[-1] + J - ends[1]) <= reach[-1] + 1e-9, L[-1], np.inf)
    best = L[0].copy(); come = []
    for i in range(1, n):
        dz, r = mid[i] - mid[i - 1], reach[i]; c = np.full(len(J), np.inf); w = np.zeros(len(J), int)
        for o in range(math.ceil((dz - r) / st - 1e-9), math.floor((dz + r) / st + 1e-9) + 1):
            q = np.full(len(J), np.inf); s = slice(max(0, -o), min(len(J), len(J) - o)); q[s] = best[max(0, o):len(J) + min(0, o)]; t = q < c; c[t] = q[t]; w[t] = o
        best = c + L[i]; come.append(w)
    j = int(best.argmin()); assert np.isfinite(best[j]), "no way through"; z = [mid[-1] + J[j]]
    for i in range(n - 1, 0, -1): j += come[i - 1][j]; z.append(mid[i - 1] + J[j])
    return np.array(z[::-1])
def earth(z, g):
    """own_land.ground's report on a finished line"""
    h = z - 2.5 - g; tall = h > O.BANK_MAX; area = lambda d: O.F.BED_FT * d + O.F.SLOPE * d * d; cut = float(area(np.maximum(-h, 0)).sum() * 528 / 27); fill = float(area(np.where(tall, 0, np.maximum(h, 0))).sum() * 528 / 27)
    return dict(miles=len(z) / 10, cy=max(cut, fill), cut=cut, fill=fill, viaduct=float(tall.sum() * 528), deepest=float(-h.min()), highest=float(h.max()), steepest=float(100 * abs(np.diff(z)).max() / 528), extra_acres=float(np.maximum(0, O.F.BED_FT + 2 * O.F.SLOPE * abs(np.where(tall, 0, h)) - 120).sum() * 528 / 43560), z=z)
def layout(tied=True, true=True, junctions=True, stops=(), st=.5):
    """a stand-in for own_land.ground with some or all of the repairs on"""
    def ground(side, a, b, grade, v):
        p = PIECE[[q[0] for q in O.PARTS].index(a)]; g = GROUND[p] if tied else E[0][p]
        lead_in = np.r_[TRUE[p[0] - 1] if p[0] else CELL, TRUE[p]]; r = grade * (np.minimum(lead_in, CELL) if true else np.full(len(p) + 1, CELL))      # r[i] = the step into point i; the last one leads out. 2% whether you count a step as 528 ft or as its real length
        if junctions:
            for m in stops: x = np.r_[MILE[p], MILE[p[-1]] + .1] - .05; r[abs(x - m) <= NEAR + .05] *= FLAT / grade
        ends = (OLD_Z[p[0] - 1] if tied and p[0] else None, OLD_Z[p[-1] + 1] if tied and p[-1] < N - 1 else None); lo = np.full(len(p), -1e9)
        if tied and p[-1] + 1 < N and b > 200: i = np.flatnonzero((BACK[p] >= .98) & (MILE[p] > 200))[0]; lo[i] = OLD_Z[p[i]] + O.C.RISE                                   # over the northbound lanes near Brunswick, just before it comes down in the middle
        z = lay(g, r, v, ends, lo, st); return earth(z, g)
    return ground
def priced(ground):
    """the lead's price for the 145 miles, low, likely and high, $ million, with another way to lay the ground"""
    keep = O.ground; O.ground = ground
    try: return [O.cost(SIDE, GRADE, v)[0] / 1e6 for v in O.C.V]
    finally: O.ground = keep
def steep(z, length, on=OWN):
    """steepest slope and miles over 2% on the points `on`, %"""
    s = 100 * abs(np.diff(z)) / length[:-1]; k = on[:-1] & on[1:]; return dict(steepest=round(float(s[k].max()), 2), miles_over_2=round(float((s[k] > 2.005).sum() / 10), 1), at_mile=float(MILE[:-1][k][s[k].argmax()]))
if __name__ == "__main__":
    sys.path.insert(0, os.path.join(W, "traffic-new")); import traffic_new as T      # only for the stops' miles
    STOPS = T.STOP; real = {k: v["mile"] for k, v in json.load(open(os.path.join(ME, "factories_old_freight.json"), encoding="utf-8"))["parks"].items()}; assert all(real[k] == m for k, m in PARKS.items()) and 40.5 in real.values(), real
    ON = sorted(m for m in list(STOPS.values()) + list(PARKS.values()) if OWN[min(N - 1, round(m * 10))]); v1 = O.C.V[1]; R = {}
    # 0. the lead's own numbers again, with none of the repairs
    for a, b in O.PARTS: q, mine = O.ground(SIDE, a, b, GRADE, v1), layout(False, False, False, st=1.5)(SIDE, a, b, GRADE, v1); assert abs(q["cut"] - mine["cut"]) < 1 and abs(q["fill"] - mine["fill"]) < 1 and np.allclose(q["z"], mine["z"]), "not the lead's layout any more"
    lead = OLD_Z.copy()
    for p, (a, b) in zip(PIECE, O.PARTS): lead[p] = O.ground(SIDE, a, b, GRADE, v1)["z"]
    seams = [dict(mile=float(MILE[i + 1]), miss_ft=round(float(lead[i + 1] - lead[i]), 1)) for i in np.flatnonzero(np.diff(OWN.astype(int)))]; e_step = np.append(np.where(OWN[:-1] & OWN[1:], np.hypot(np.diff(E[1]) * 69.172 * np.cos(np.radians(E[2][1:])), np.diff(E[2]) * 69.0) * 5280, CELL), CELL)
    R["as own_land.py lays it"] = dict(pieces_miss_each_other_ft=seams, slopes_counted_in_I71_miles=steep(lead, np.full(N, CELL)), slopes_along_the_line_itself=steep(lead, e_step), shorter_than_I71_by_miles=round(float((CELL - e_step)[OWN & np.append(OWN[1:], False)].sum() / 5280), 1)); print("AS LAID BY own_land.py:", json.dumps(R["as own_land.py lays it"]))
    # 1. the repairs, one after the other, at the lead's own prices
    base = priced(O.ground); R["price, $ million"] = dict(as_own_land_lays_it=[round(x) for x in base])
    for nm, k in (("ends tied", dict(tied=True, true=False, junctions=False)), ("and 2% along the line itself", dict(tied=True, true=True, junctions=False)), ("and junctions on 1%", dict(tied=True, true=True, junctions=True))): c = priced(layout(stops=ON, **k)); R["price, $ million"][nm] = dict(total=[round(x) for x in c], more=[round(x - y) for x, y in zip(c, base)]); print(f"PRICE of the 145 miles, {nm}: {R['price, $ million'][nm]}")
    # 2. the profile
    z = OLD_Z.copy(); G = [layout(stops=ON)(SIDE, a, b, GRADE, v1) for a, b in O.PARTS]
    for p, g in zip(PIECE, G): z[p] = g["z"]
    sl = np.append(np.diff(z) / TRUE[:-1], 0); head = np.degrees(np.arctan2(np.gradient(LON) * math.cos(math.radians(40.2)), np.gradient(LAT))) % 360
    with open(os.path.join(ME, "own_grade.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["mile", "lon", "lat", "height_m", "grade_pct", "heading_deg", "height_ft", "ground_ft", "step_ft", "part"])          # the first six columns are i71_grade.csv's, so this file can stand in for it
        for i in range(N): w.writerow([f"{MILE[i]:.1f}", f"{LON[i]:.6f}", f"{LAT[i]:.6f}", f"{z[i] / FT_M:.3f}", f"{100 * sl[i]:.3f}", f"{head[i]:.0f}", f"{z[i]:.2f}", f"{GROUND[i]:.1f}", f"{TRUE[i]:.0f}", NAME[i]])
    part = {n: dict(miles=round(float((NAME == n).sum() / 10), 1), **steep(z, TRUE, NAME == n)) for n in dict.fromkeys(NAME)}; at = {k: round(float(100 * abs(sl[max(0, round(m * 10) - 3):round(m * 10) + 3]).max()), 2) for k, m in {**STOPS, **PARKS}.items()}
    R["profile"] = dict(points=N, steepest_by_part=part, steepest_step_into_or_out_of_own_land=round(float(100 * abs(sl[np.flatnonzero(np.diff(OWN.astype(int)))]).max()), 2), slope_within_0_3_miles_of_each_stop=at, own_land=dict(miles=sum(g["miles"] for g in G), cut_million_cy=round(sum(g["cut"] for g in G) / 1e6, 1), fill_million_cy=round(sum(g["fill"] for g in G) / 1e6, 1), deepest_cut_ft=round(max(g["deepest"] for g in G)), highest_bank_ft=round(max(g["highest"] for g in G)), long_bridge_ft=round(sum(g["viaduct"] for g in G))),
        real_length_of_the_line_miles=round(float(TRUE[:-1].sum() / 5280), 1), climbs_ft=dict(north=round(float(np.maximum(np.diff(z), 0).sum())), south=round(float(np.maximum(-np.diff(z), 0).sum()))), climbs_ft_in_the_middle_of_I71=dict(north=round(float(np.maximum(np.diff(OLD_Z), 0).sum())), south=round(float(np.maximum(-np.diff(OLD_Z), 0).sum()))))
    R["guesses"] = ["3 miles to move a mile sideways", "the ground on those moves, blended from the two measured lines", "1% or less for 0.3 mile each side of a stop"]
    json.dump(R, open(os.path.join(ME, "own_profile.json"), "w", encoding="utf-8", newline="\n"), indent=1); print(json.dumps(R["profile"], indent=1))
