"""Which pieces of track are worth having beyond the first line? The loop to Dayton and Toledo (443 miles, and 25 miles of city ends) costs more a year to keep up than it brings in.
Here every box on the list goes from its own town to its own town by the shortest way that is built, for every mix of pieces. A box rides only if it leaves something over.
Same money model and the same 60,000 draws as work/lead/ramp/ramp.py. Run: python3 work/lead/legs/legs.py     Writes legs.json.
Guesses here: the branch along US-35 from Jeffersonville to Dayton is 40 miles (34.7 as the crow flies, times 1.15); a loop mile costs the same on every piece.
Changed after the auditor's check (work/auditor/audit8_branches.py, December 25, 2026):
  1. Road miles are measured now (the plan's own table, and road.json for three towns it lacks). They were our miles on the full loop divided by 1.11, which gave Whirlpool's parts 191 miles on a road its washers drive in 123.
  2. Boxes to and from Newark, Coshocton, Dennison and Mingo Junction are left out: they ride the state's own 147 miles, and no bill of ours holds that track.
  3. Lorain's iron is loaded at Lorain once a line passes 8 miles from the plant. Before that it goes 25 miles by truck to our north end."""
import contextlib, io, itertools, json, os, sys
sys.dont_write_bytecode = True; HL = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HL, "..", "settle6"))
with contextlib.redirect_stdout(io.StringIO()): from total import *
M1 = lambda z: float(np.median(z)); P3 = lambda z: [round(float(v) / 1e6) for v in np.percentile(z, (5, 50, 95))]; OUT_ = {}
# ---- the towns and the track, from the traffic model's own net file on the final route
NET = [l.split() for l in open(os.path.join(ROOT, "work", "traffic-final", "nets", "own_10000.net"), encoding="utf-8")]; TOWN = [" ".join(r[4:]) for r in NET if r[0] == "H"]; POS = [(float(r[1]), float(r[2])) for r in NET if r[0] == "H"]; ix = {n: i for i, n in enumerate(TOWN)}
PULL = dict(zip(TOWN, (2.1, .31, .14, 1.1, 1.1, .15, 2.1, .20, .81, .14, .18, .12, .10, .62, .14, .45, .18, .05, .09, .25)))              # people in millions: work/traffic-engineer/traffic.c
def piece(a, b):
    s = {TOWN[a], TOWN[b]}
    if s <= {"Cleveland", "Elyria-Lorain", "Sandusky-Norwalk", "Toledo"}: return "Turnpike"
    if s == {"Cleveland", "Lordstown"}: return "Lordstown"
    if s <= {"Cincinnati", "Middletown", "Dayton"}: return "I-75 south"
    if s <= {"Dayton", "Sidney-Anna", "Lima", "Findlay", "Toledo"}: return "I-75 north"
    if s <= {"Columbus South", "Springfield", "Dayton"}: return "I-70"
    if s <= {"Columbus South", "Newark", "Coshocton", "Dennison", "Mingo Junction"}: return "state's own line"
    return "first line"
EDGE = [(int(r[1]), int(r[2]), float(r[3]) + float(r[4]), piece(int(r[1]), int(r[2]))) for r in NET if r[0] == "L"]; CLYDE = len(TOWN); TOWN.append("Clyde"); ix["Clyde"] = CLYDE
sn, tl = ix["Sandusky-Norwalk"], ix["Toledo"]; EDGE = [e for e in EDGE if {e[0], e[1]} != {sn, tl}] + [(sn, CLYDE, 4.0, "Turnpike"), (CLYDE, tl, 51.0, "Turnpike")]                                                                      # Whirlpool's town lies on the Turnpike, 60 miles from Cleveland (total.py)
US35 = 40.0; EDGE.append((ix["Jeffersonville"], ix["Dayton"], US35, "US-35"))
MILES = {}
for a, b, m, p in EDGE: MILES[p] = MILES.get(p, 0) + m
CITY = {"Cleveland end": 12.5, "Cincinnati end": 12.5}                                                                                                                                                                                 # the plan's two city ends, 25 miles in all
LOOP = ("Turnpike", "Lordstown", "I-75 south", "I-75 north", "I-70"); assert abs(sum(MILES[p] for p in LOOP) - 443) < 1, MILES
def ways(pieces):
    n = len(TOWN); d = np.full((n, n), 1e9); np.fill_diagonal(d, 0)
    for a, b, m, p in EDGE:
        if p in pieces or p in ("first line", "state's own line"): d[a, b] = min(d[a, b], m); d[b, a] = d[a, b]
    for k in range(n): d = np.minimum(d, d[:, k:k + 1] + d[k:k + 1, :])
    return d
FULL = ways(LOOP); NOBILL = {"Newark", "Coshocton", "Dennison", "Mingo Junction"}
_RT, _RA = J("work", "mega-5000", "raw", "roads", "road_miles.json")["miles"], json.load(open(os.path.join(HL, "road.json"), encoding="utf-8"))["miles"]; _RN = {"Columbus South": "Rickenbacker", "Columbus North": "New Albany", "Cleveland": "North end", "Cincinnati": "South end"}
def road(a, b):
    """road miles between two towns, the shorter of the two ways, from OpenStreetMap roads (router.project-osrm.org)"""
    x, y = _RN.get(a, a), _RN.get(b, b); return min(_RT[x][y], _RT[y][x]) if x in _RT and y in _RT[x] else _RA[a][b]
# ---- what a box leaves: straight lines in our miles L and road miles R, one set for each kind of load
LIN = {}
def lin(kind, long):
    if (kind, long) not in LIN:
        z = earns(100, 100, kind, long); l_ = (earns(200, 100, kind, long) - z) / 100; r_ = (earns(100, 200, kind, long) - z) / 100; c0 = z - 100 * l_ - 100 * r_; t_ = earns(250, 180, kind, long); assert np.allclose(t_, c0 + 250 * l_ + 180 * r_, rtol=1e-6), "not a straight line"; LIN[kind, long] = (c0, l_, r_)
    return LIN[kind, long]
# ---- the list, town to town
MILLS = ("The steel mill", MF, "Scrap yards at the ports", "Lake iron plant", "Steel users' park")                                          # the groups that shrink while the mill makes 3 of its 10 million tons (ramp.py)
ALL = F + NEWF + EXTRA; OD = []; AT = []                                                                                                   # AT: which group each town-to-town row belongs to
def pattern(n, kind="ordinary", long=False, home=None):
    """n boxes a day spread as the traffic model spreads them: people at both ends, less for longer trips, none under 40 miles. home: all of them start or end there"""
    T = [t for t in PULL]; w = {(a, b): PULL[a] * PULL[b] / FULL[ix[a], ix[b]] ** .7 for a in T for b in T if a != b and FULL[ix[a], ix[b]] >= 40} if home is None else {(home, b): PULL[b] / FULL[ix[home], ix[b]] ** .7 for b in T if FULL[ix[home], ix[b]] >= 40}
    s = sum(w.values()); return [(a, b, n * x / s, road(a, b), kind, long, 0) for (a, b), x in w.items() if not {a, b} & NOBILL]
FIXED = 0.0; FIXBOX = 0.0; FIXED3 = 0.0; FIXBOX3 = 0.0; LM = [0.0, 0.0]                                                                 # the same with the mill at 3 million tons; LM: box-miles on our line and by road, both ends on the first line
for f in ALL:
    names = [t for t in sorted(ix, key=len, reverse=True)]; w = f.what.split(":")[0]
    if f.group in ("Freight that moves today", "Amazon"): OD += pattern(f.n[1], f.kind, f.long)
    elif f.group == "Whirlpool, parts and goods": OD += pattern(f.n[1], f.kind, f.long, "Clyde")
    elif f.group == "Whirlpool, washers": OD.append(("Clyde", "Columbus South", f.n[1], f.road, f.kind, f.long, 0))
    elif f.loop > 0 and " to " in w and all(x in ix for x in w.split(" to ")): a, b = w.split(" to "); OD.append((a, b, f.n[1], f.road, f.kind, f.long, 0))
    elif f.loop > 0: OD.append(("Lordstown", "Columbus North", f.n[1], f.road, f.kind, f.long, 0)); assert f.group == "Data center gear", (f.group, f.what)
    else: k3 = .3 if f.group in MILLS else 1; FIXED = FIXED + (f.n[1] * 300 * f.g if f.pays else 0); FIXBOX += f.n[1]; FIXED3 = FIXED3 + k3 * (f.n[1] * 300 * f.g if f.pays else 0); FIXBOX3 += k3 * f.n[1]; LM = [LM[0] + f.n[1] * f.first, LM[1] + f.n[1] * f.road]
    AT += [f.group] * (len(OD) - len(AT))                                                                                                                                                         # both ends on the first line: the same whatever else is built
_k = [i for i, o in enumerate(OD) if not {o[0], o[1]} & NOBILL]; OD, AT = [OD[i] for i in _k], [AT[i] for i in _k]                                     # the named loads to those four towns stay on trucks too
SUNK = sum(v for k, v in PAID.items() if k in {f.group for f in ALL}); FIXED, FIXED3 = FIXED - SUNK, FIXED3 - SUNK
IRON = [f for f in ALL if f.first == FIRST_LOR and "iron" in f.what]; IRON_N = sum(f.n[1] for f in IRON); SIDE = 8.0                # Lorain's plant lies 8 miles from the Turnpike (work/mega-5000/flows.csv)
def iron(d, k=1.0):
    """what loading the iron at Lorain adds in a year, after its own 8 miles of side track and an exit; $1.50 a ton to fill the boxes stays"""
    L_ = d[ix["Elyria-Lorain"], ix["Jeffersonville"]] + SIDE; c0, l_, r_ = lin(IRON[0].kind, IRON[0].long); return k * IRON_N * 300 * (c0 + L_ * l_ + ROAD_LOR * r_ - 1.50 * 29.2 - IRON[0].g) - SIDE * A_MILE - EXIT, L_
def upkeep(mi): return (D["track_upkeep"] + D["control_mile"]) * mi + D["power_upkeep"] * (spread(g["POWONCE"], False) * 1e6 + spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], False) * 1e6 - spread(g["POW71"], False) * 1e6 - spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], False) * 1e6 * 227 / 695) * mi / 468
once = lambda mi: (spread(g["ONCE"], False) * 1e6 - spread(g["ONCE71"], False) * 1e6 + spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], False) * 1e6 * 468 / 695) * mi / 468
def run(pieces, mill3=False, keep=1.0, straight=99, fe=True):
    """what rides and what it leaves in a year. mill3: the mill at 3 of 10 million tons. keep: the share of the boxes to and from the other towns that really shows up. straight: boxes off the first line ride only if our way is under this many times the road's miles. fe: Lorain's iron is loaded at Lorain"""
    d = ways(pieces); tot = np.zeros_like(FIXED); n = FIXBOX3 if mill3 else FIXBOX; lm = list(LM); rows = []
    for (a, b, v, road, kind, long, _), grp in zip(OD, AT):
        L_ = d[ix[a], ix[b]]; v = v * keep * (.3 if mill3 and grp in MILLS else 1)
        if L_ > 1e8 or (L_ > straight * road and D1[ix[a], ix[b]] > 1e8): continue
        c0, l_, r_ = lin(kind, long); z = c0 + L_ * l_ + road * r_
        if np.median(z[:4000]) <= 0: continue
        tot = tot + v * 300 * z; n += v; lm[0] += v * L_; lm[1] += v * road; rows.append((a, b, v, L_, road))
    if fe and "Turnpike" in pieces: more, L_ = iron(d, (.3 if mill3 else 1) * keep); tot = tot + more; lm[0] += IRON_N * (.3 if mill3 else 1) * (L_ - FIRST_LOR)
    mi = sum(MILES[p] for p in pieces) + (CITY["Cleveland end"] if {"Turnpike", "Lordstown"} & set(pieces) else 0) + (CITY["Cincinnati end"] if "I-75 south" in pieces else 0)
    return dict(boxes=n, earns=tot + (FIXED3 if mill3 else FIXED), miles=mi, line_mi=lm[0] / n, road_mi=lm[1] / n, rows=rows)
D1 = ways(())
if __name__ == "__main__":
    BASE = run(()); ALLP = run(LOOP); print(f"the first line alone: {BASE['boxes']:,.0f} boxes, ${M1(BASE['earns']) / 1e6:,.0f}M   |   whole loop: {ALLP['boxes']:,.0f} boxes, ${M1(ALLP['earns']) / 1e6:,.0f}M, {ALLP['miles']:.0f} miles, upkeep ${M1(upkeep(ALLP['miles'])) / 1e6:,.0f}M"); R_ = []
    for k in range(0, 7):
        for s in itertools.combinations((*LOOP, "US-35"), k):
            r = run(s); add = r["earns"] - BASE["earns"]; up = upkeep(r["miles"]); d = ways(s); five = max(d[ix[a], ix[b]] for a in ("Cleveland", "Columbus South", "Cincinnati") for b in ("Dayton", "Toledo")) < 1e8
            R_.append(dict(pieces=list(s), miles=round(r["miles"], 1), boxes=round(r["boxes"]), joins_all_five=bool(five), brings_in_musd=P3(add), upkeep_musd=P3(up), left_musd=P3(add - up), chance_it_pays_its_way=round(float((add >= up).mean()), 3), price_musd=P3(once(r["miles"]))))
    show = lambda q: print(f"  {' + '.join(q['pieces']) or 'nothing':58s} {q['miles']:6.1f} mi  {q['boxes']:5,} boxes  brings in {q['brings_in_musd'][1]:4d}  upkeep {q['upkeep_musd'][1]:4d}  left {q['left_musd'][1]:4d} ({q['left_musd'][0]} to {q['left_musd'][2]})  pays {q['chance_it_pays_its_way']:.0%}  price ${q['price_musd'][1] / 1000:.1f}B")
    print("\nJOINS ALL FIVE CITIES, best first ($ million a year)"); [show(q) for q in sorted((q for q in R_ if q["joins_all_five"]), key=lambda q: -q["left_musd"][1])[:14]]
    print("\nONE PIECE AT A TIME"); [show(q) for q in R_ if len(q["pieces"]) == 1]; print("\nTHE WHOLE LOOP"); [show(q) for q in R_ if set(q["pieces"]) == set(LOOP)]
    json.dump(dict(miles=MILES, city_ends=CITY, rows=R_), open(os.path.join(HL, "legs.json"), "w", encoding="utf-8", newline="\n"), indent=1)
