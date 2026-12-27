"""Finds the rail height of each branch, prices it with the first line's own price list, and decides what happens at every road, railroad and stream.
Run: python3 work/route-branches/price.py [toledo dayton]       After line.py. Writes data/price_<branch>.json. Every unit price: work/line-engineer/costs.py, with its links. The rules are those of work/route-own/price_own.py:
  line over   roads of four lanes or more, ramps where that is cheaper, and railroads: rail 24 ft above a road, 30 ft 4 in above a railroad
  line under  a railroad that lies on a bank of 22 ft or more, where that is cheaper: a new railroad bridge over the line
  road over   other public roads: a new road bridge, 23 ft 4 in clear above the rail, or the line passes over where that is cheaper
  closed      a small road (under 500 vehicles a day) with another crossing open within 0.7 mile, joined to it by a side road; not where that would leave 5 homes or more with no way out (cut_off.py)
Slopes: 2% at most; 1% at most for 0.3 mile each side of a stop or a junction, where the switches are. A bank over 50 ft high becomes a bridge on legs.
What differs here: a height every 0.05 mile instead of 0.1; a bridge over a wide road grows with the slant of the crossing; the length of a river bridge comes from the width of the water on the federal map and from the depth of its valley."""
import contextlib, io, sys
from geo import *
sys.path.insert(0, LE); sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): import costs as C, farmland as F_
GRADE, FLAT, NEAR, BANK_MAX, ST = .0199, .0099, .3, 50, .5; UNDER_RAIL, UNDER_TIMES = 28.0, 2.5; OVER_ROAD, OVER_RAIL, ROAD_H = 24.0, F_.OVER_RAIL_FT, F_.CLEAR_FT + F_.BEAM_FT + 2.5; VALLEY = 25.0; AREA = lambda d: F_.BED_FT * d + F_.SLOPE * d * d
def track_height(miles_from_south): r = list(csv.DictReader(open(os.path.join(RO, "profile_own.csv"), encoding="utf-8"))); q, m = first_line(); at = np.array([[float(np.interp(miles_from_south, m, q[:, k])) for k in (0, 1)]])[0]; k = min(r, key=lambda x: true_miles([at[0], float(x["lon"])], [at[1], float(x["lat"])])[0]); return float(k["height_ft"])          # the first line's own rail height at the join, ft
def merge(rows):
    """a divided road is two lines on the map, a double track is two, a stream may touch the line twice at one bend: count each place once (work/route-own/price_own.py)"""
    out = []
    for r in rows:
        r = dict(r); r["n"] = 1
        if r["what"] == "road" and r["kind"] == "BK": r["what"], r["name"] = "path", r["name"].replace("BK", "bike path").strip()
        if r["what"] == "railroad" and r["name"].startswith("no owner"): r["what"], r["name"] = "old railroad bed", "old railroad bed, no owner on record"
        last = next((q for q in reversed(out) if q["what"] == r["what"] and r["mile"] - q["mile"] <= (.06 if q["name"][:9] == r["name"][:9] and r["what"] != "stream" or q["name"] == r["name"] != "unnamed" else .015)), None)
        if last is None: out.append(r)
        else:
            last["n"] += 1; last["cars"] = max(last["cars"] or 0, r["cars"] or 0) or None; last["lanes"] = max(last["lanes"] or 0, r["lanes"] or 0) or None
            if r.get("water_ft"): last["water_ft"] = max(last.get("water_ft") or 0, r["water_ft"])
            if r["kind"] == "IR" and last["kind"] != "IR": last["kind"], last["name"], last["id"] = r["kind"], r["name"], r["id"]
    return out
def fixes(X, b, as_first_line=False):
    roads = [r for r in X if r["what"] == "road"]
    for r in X:
        if r["what"] in ("railroad", "old railroad bed", "path"): r["fix"] = "line over"
        elif r["what"] == "stream": r["fix"] = "bridge" if r["name"] != "unnamed" or (r.get("water_ft") or 0) > 40 else "culvert"
        elif b == "toledo" and r["kind"] == "IR" and "71" in r["name"]: r["fix"] = "flyover over I-71"
        elif b == "toledo" and r["kind"] == "RA" and r["mile"] < .5: r["fix"] = "line over"          # the ramp beside the flyover: the same bridge runs on over it
        elif (r["lanes"] or 2) >= 4: r["fix"] = "line over"
        else: r["fix"] = "over or under"
    for r in sorted(roads, key=lambda r: r["cars"] if r["cars"] else 499):
        if r["fix"] == "over or under" and r["kind"] in ("TR", "CR", "MR") and (r["cars"] or 499) < 500 and any(o is not r and o["fix"] != "closed" and o["kind"] != "RA" and not (o["kind"] == "IR") and abs(o["mile"] - r["mile"]) <= .7 for o in roads): r["fix"] = "closed"
    f = D("keep_open.json"); keep = json.load(open(f)).get(b, []) if os.path.exists(f) and not as_first_line else []          # roads that stay open because closing them would leave 5 homes or more with no way out (cut_off.py)
    for r in roads:
        if r["fix"] == "closed" and any(r["id"] == k["id"] and abs(r["mile"] - k["mile"]) < .02 for k in keep): r["fix"] = "over or under"
    return X
def under(v, dz): dz = np.asarray(dz, float); return np.maximum(120, F_.BED_FT + 4 * np.maximum(0, -dz) + 30) * 36 * v["bridge"] + 56000 * np.maximum(0, (ROAD_H + dz - 2.5) / ROAD_H) ** 2.5 * v["move_earth"] + 1500 / 5280 * v["local_road"]          # a new road bridge over the line when the rail there is dz ft above the ground
def road_deck(r): s = math.sin(math.radians(max(20, r["angle"]))); return 250 / s if (r["lanes"] or 2) >= 4 and r["kind"] != "RA" else max(120, 60 / s)          # ft of bridge to carry the line over it
over = lambda v, r: road_deck(r) * 40 * v["bridge_over_traffic"]
def water_deck(r): return max(105.0, 2.5 * (r.get("water_ft") or 0))          # ft of bridge over a named stream: 105 as on the first line, or 2.5 times the water's width where that is more (guess: the first line's own river bridges are 1.5 to 3 times the water)
def valley_ft(p, r, dz):
    """ft along the line where a bank beside a named stream would stand over 25 ft high: there the line stays on the bridge (guess; the first line used a plain 105 ft)"""
    at, h, m, top, out = p["at"], p["h"], r["mile"], dz - 2.5, 0.0
    if top <= VALLEY: return 0.0
    for side in (-1, 1):
        k = np.flatnonzero((at - m) * side > 0); a, ha = m, top
        for j in (k if side > 0 else k[::-1]):
            if h[j] <= VALLEY: out += abs(a - m) + abs(at[j] - a) * (ha - VALLEY) / (ha - h[j]); break
            a, ha = at[j], h[j]
    return out * 5280
def heights(b, at, gm, gf, X, v, stops, z0, z1=None, inside=0.0, ports=()):
    """the cheapest rail height over spots 0.05 mile apart, crossings and all. inside: miles at the start that lie in the middle of the highway, where there is only room for walls or legs, not for a bank"""
    n = len(at); step = (at[-1] - at[0]) / (n - 1) * 5280; g = np.interp(at, gm, gf); J_ = np.arange(-270, 271) * ST; k = np.hanning(65); k /= k.sum(); mid = np.convolve(np.pad(g, 32, mode="edge"), k, "valid"); q = np.arange(n); mid += (z0 - mid[0]) * np.exp(-q / 24)
    if z1 is not None: mid += (z1 - mid[-1]) * np.exp(-q[::-1] / 24)
    mid = np.round(mid / ST) * ST; land = step / 43560 * v["land"] * v["land_times"]; reach = np.r_[0, GRADE * np.diff(at) * 5280]; mb = (at[1:] + at[:-1]) / 2
    for m in stops: u = np.abs(mb - m) <= NEAR + .03; reach[1:][u] = FLAT * np.diff(at)[u] * 5280
    def price(h): d = np.abs(h); return np.where(h > BANK_MAX, step * 40 * v["bridge"], AREA(d) * step / 27 * v["move_earth"] + np.maximum(0, F_.BED_FT + 2 * F_.SLOPE * d - 120) * land)
    def walls(h): d = np.abs(h); return np.minimum(step * (2 * d * v["retaining"] + 36 * d / 27 * v["move_earth"]), np.where(h > 5, step * 40 * v["bridge"], 1e12))
    yard = np.where([any(abs(a - m) <= .25 for m in ports) for a in at], 5.0, 1.0)          # beside a port there is a side track and a yard as well, so earth there counts five times when the height is chosen (guess); it keeps ports near the ground
    valley = np.zeros(n, bool)
    for r in X:
        if r["what"] == "stream" and r["fix"] == "bridge": valley |= np.abs(at - r["mile"]) <= .25          # beside a named stream a bank over 25 ft high becomes bridge, as in valley_ft
    L = [(walls if at[i] < inside else price)(mid[i] + J_ - 2.5 - g[i]) * yard[i] for i in range(n)]
    for i in np.flatnonzero(valley & (at >= inside)): hh = mid[i] + J_ - 2.5 - g[i]; L[i] = np.where(hh > VALLEY, np.maximum(L[i], step * 40 * v["bridge"]), L[i])
    here = [(int(np.argmin(abs(at - r["mile"]))), r) for r in X]
    for i, r in here:
        dz = mid[i] + J_ - (r.get("ground_ft") or g[i])
        if r["what"] == "railroad": L[i] = L[i] + np.where(dz >= OVER_RAIL, over(v, r), np.where((dz <= -UNDER_RAIL) & (mid[i] + J_ - g[max(0, i - 2):i + 3].min() >= -6), UNDER_TIMES * over(v, r), 1e11))
        elif r["what"] == "stream" and r["fix"] == "bridge": L[i] = np.where(dz >= (25 if (r.get("water_ft") or 0) >= 100 else 10), L[i], 1e11)          # 10 ft as on the first line; 25 ft over a river 100 ft wide or more, for floods and small boats (guess)
        elif r["fix"] in ("line over", "flyover over I-71") and r["what"] == "road": L[i] = np.where(dz >= OVER_ROAD, L[i], 1e11)
        elif r["fix"] == "over or under": L[i] = L[i] + np.where(dz >= OVER_ROAD, np.minimum(over(v, r), under(v, dz)), under(v, dz))
    best = np.where(abs(mid[0] + J_ - z0) <= .3, L[0], 1e12); come = []
    for i in range(1, n):
        dz = mid[i] - mid[i - 1]; lo, hi = math.ceil((dz - reach[i]) / ST), math.floor((dz + reach[i]) / ST); c_, w = np.full(len(J_), 1e13), np.zeros(len(J_), int)
        for o in range(lo, hi + 1): p = np.full(len(J_), 1e13); u = slice(max(0, -o), min(len(J_), len(J_) - o)); p[u] = best[max(0, o):len(J_) + min(0, o)] + 40.0 * abs(o * ST - dz); t = p < c_; c_[t] = p[t]; w[t] = o          # the $40 a foot only stops needless ups and downs; it is not in the price
        best = c_ + L[i]; come.append(w)
    if z1 is not None: best = np.where(abs(mid[-1] + J_ - z1) <= .8, best, 1e13)
    j = int(best.argmin()); z = [mid[-1] + J_[j]]
    for i in range(n - 1, 0, -1): j += come[i - 1][j]; z.append(mid[i - 1] + J_[j])
    z = np.array(z[::-1]); return dict(at=at, g=g, z=z, h=z - 2.5 - g, step=step, cost=float(best.min()), here=[(float(z[i] - (r.get("ground_ft") or g[i])), r) for i, r in here], inside=inside)
def bill(b, p, v, ports, marsh):
    """the price, part by part, direct; total: all in, as the first line's"""
    at, h, step = p["at"], p["h"], p["step"]; med = at < p["inside"]; tall = (h > BANK_MAX) & ~med; d = np.abs(np.where(tall | med, 0, h)); own = float((~med).sum() * step / 5280) if p["inside"] else float(at[-1] - at[0]); cut, fill = (float(AREA(np.where(tall | med, 0, np.maximum(s * h, 0))).sum() * step / 27) for s in (-1, 1)); cy = max(cut, fill); og = C.open_ground(v, cy / own); og.pop("land"); part = {n: x * own for n, x in og.items()}
    wide = np.where(med, 0, np.maximum(120, F_.BED_FT + 2 * F_.SLOPE * d)); acres = float(wide.sum() * step / 43560); part["land"] = acres * v["land"] * v["land_times"]; part["long bridges over valleys"] = float(tall.sum() * step) * 40 * v["bridge"]; q = {n: 0.0 for n in ("roads over", "roads closed", "line over roads", "over railroads and old beds", "stream bridges", "culverts")}; done = []; high = 0.0
    if p["inside"]:
        dm = np.abs(h[med]); hw = sum(C.middle(v).values()) * med.sum() * step / 5280 + float(np.minimum(step * (2 * dm * v["retaining"] + 36 * dm / 27 * v["move_earth"]), np.where(h[med] > 5, step * 40 * v["bridge"], 1e12)).sum())
    else: hw = 0.0
    for dz, r in p["here"]:
        was = sum(q.values()); f = r["fix"]; length = 0; i = int(np.argmin(abs(at - r["mile"]))); on_legs = bool(tall[i])
        if f == "over or under": u, o = float(under(v, dz)), over(v, r); f = "line over" if dz >= OVER_ROAD and (o < u or on_legs) else "road over"; q["line over roads" if f == "line over" else "roads over"] += (0 if on_legs else o) if f == "line over" else u; length = road_deck(r) if f == "line over" else max(120, F_.BED_FT + 4 * max(0, -dz) + 30)
        elif f == "closed": q["roads closed"] += .25 * v["local_road"] * (.2 if v is C.V[0] else 1 if v is C.V[1] else 2)
        elif f == "flyover over I-71": length = 400          # priced as a whole flyover, below
        elif f == "line over":
            if r["what"] == "railroad" and dz < 0: f = "line under"
            length = road_deck(r); q["line over roads" if r["what"] == "road" else "over railroads and old beds"] += (0 if on_legs else over(v, r)) * (UNDER_TIMES if f == "line under" else 1)
        elif f == "bridge":
            length = max(water_deck(r), valley_ft(p, r, dz)); paid = 0.0
            if on_legs:          # part of it is already paid as a long bridge
                e = i
                while e < len(tall) and tall[e]: e += 1
                s_ = i
                while s_ >= 0 and tall[s_]: s_ -= 1
                paid = (e - s_ - 1) * step
            q["stream bridges"] += max(0.0, length - paid) * 40 * v["bridge"]
        elif f == "culvert": length = 100; q["culverts"] += 800 * v["culvert"] * (0 if on_legs else 1)
        done.append({**r, "fix": f, "rail_above_ground_ft": round(dz, 1), "length_ft": round(length), "direct": sum(q.values()) - was, "on_long_bridge": on_legs})
    q["bridges over marshes"] = marsh * 5280 * 40 * v["bridge"]; part.update(q); line = C.all_in(sum(part.values()), v, False); extra = {f"{ports} port exits beside our own track": C.all_in(ports * C.farm_exit(v), v, False)}
    if b == "toledo": extra["in the middle of I-71, from the end of the first line to where the branch swings out"] = C.all_in(hw, v); extra["the flyover out of the middle, over the southbound lanes"] = C.all_in(C.flyover(v), v)
    else: k = C.V.index(v); extra["the junction: two fast switches and a crossover; likely and high add a bridge so that cars coming back pass over the near track"] = C.all_in(C.farm_exit(v) + (0 if k == 0 else 200 * 20 * v["bridge_over_traffic"] + 2 * float((24 * 15 + 2 * 15 ** 2) * 1500 / 27) * v["move_earth"]), v, False)
    return dict(part=part, extra=extra, line=line, total=line + sum(extra.values()), cut=cut, fill=fill, acres=acres, long_ft=float(tall.sum() * step), own_miles=own, rows=done)
def load(b, as_first_line=False): J = json.load(open(D(f"line_{b}.json"))); X = fixes(merge(json.load(open(D(f"meets_{b}.json")))), b, as_first_line); return J, X
def run(b, stops, inside=0.0, marsh=0.0, say=True):
    J, X = load(b); gm, gf = np.array(J["ground_mile"]), np.array(J["ground_ft"], float); z0 = track_height(J["join_mile"]); at = gm; js = [0.0] if b == "dayton" else []; T = []
    for v in C.V: p = heights(b, at, gm, gf, X, v, [m for _, m in stops] + js, z0, inside=inside, ports=[m for _, m in stops]); T.append((p, bill(b, p, v, len(stops), marsh)))
    p, B = T[1]; g = 100 * np.abs(np.diff(p["z"])) / np.diff(p["at"]) / 5280
    if say:
        miles = at[-1]; tot = [t[1]["total"] / 1e6 for t in T]; print(f"{NAME[b]}: {miles:.2f} miles, ${tot[0]:,.0f} / {tot[1]:,.0f} / {tot[2]:,.0f}M, a mile {tot[0] / miles:.1f} / {tot[1] / miles:.1f} / {tot[2] / miles:.1f}; steepest {g.max():.2f}%; deepest cut {-p['h'].min():.0f}, highest bank {p['h'][p['h'] <= BANK_MAX].max():.0f}, highest bridge {p['h'].max():.0f} ft; long bridges {B['long_ft']:,.0f} ft; earth {max(B['cut'], B['fill']) / miles:,.0f} cubic yards a mile; acres {B['acres']:,.0f}")
        c = {}; [c.__setitem__((r["what"], r["fix"]), c.get((r["what"], r["fix"]), 0) + 1) for r in B["rows"]]; print("  ", {f"{a}, {f}": n for (a, f), n in sorted(c.items())}); print("   $M direct, likely:", {k: round(x / 1e6, 1) for k, x in B["part"].items()}); print("   $M all in, likely:", {k[:60]: round(x / 1e6, 1) for k, x in B["extra"].items()}, "| z0", z0)
        u = p["h"] > BANK_MAX; e = np.flatnonzero(np.diff(np.r_[0, u.astype(int), 0])); print("   long bridges at mile:", ", ".join(f"{at[a]:.1f} to {at[c - 1]:.1f} (up to {p['h'][a:c].max():.0f} ft)" for a, c in zip(e[::2], e[1::2])))
    return J, X, T
if __name__ == "__main__":
    for b in (sys.argv[1:] or ["dayton", "toledo"]): run(b, [(q["name"], q["mile"]) for q in json.load(open(D(f"stops_{b}.json")))], inside=json.load(open(D(f"fine_{b}.json")))["way_out"][0] + .1 if b == "toledo" else 0)
