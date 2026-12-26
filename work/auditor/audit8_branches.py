"""The auditor's try at breaking the two-branch sum (work/lead/legs/legs.py, branches.py, branch_day.json).
Loads the lead's own code and changes one thing at a time. Every write is caught, so no file changes, here or anywhere else.
Run: python3 work/auditor/audit8_branches.py        About 15 seconds.
Road miles: the plan's own measured table (work/mega-5000/raw/roads/road_miles.json, router.project-osrm.org, the shorter of the two ways, as mega5000.py reads it).
Springfield, Newark and Dennison are not in it: those come from audit8_road.json, the same service, asked December 25, 2026."""
import builtins, contextlib, io, itertools, json, os, sys
from collections import defaultdict
P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); _open = builtins.open


class Sink(io.StringIO):
    def close(s): pass


builtins.open = lambda f, mode="r", *a, **k: Sink() if any(c in mode for c in "wax+") else _open(f, mode, *a, **k)
sys.dont_write_bytecode = True
for p in ("route", "tax", "ramp", "settle6", "legs"): sys.path.insert(0, os.path.join(P, "work", "lead", p))
with contextlib.redirect_stdout(io.StringIO()): import legs as G, total as T, ramp as RP, megalopolis as MT
np, ix, TWO = G.np, G.ix, ("Turnpike", "US-35"); J = lambda *p: json.load(_open(os.path.join(P, *p), encoding="utf-8")); m1 = lambda z: float(np.median(z))
R3 = lambda z, k=1e6, d=0: "{1:,.{d}f} ({0:,.{d}f} to {2:,.{d}f})".format(*(float(v) / k for v in np.percentile(z, (5, 50, 95))), d=d)
OD0, AT0 = list(G.OD), list(G.AT); SPREAD = ("Freight that moves today", "Amazon", "Whirlpool, parts and goods")          # the three groups whose road miles are only a guess: the loop's length / 1.11
PLAN, MINE = J("work", "mega-5000", "raw", "roads", "road_miles.json")["miles"], J("work", "auditor", "audit8_road.json")["miles"]
HUB = {"South end": "Cincinnati", "North end": "Cleveland"}; ROADNAME = {"Columbus South": "Rickenbacker", "Columbus North": "New Albany", "Cleveland": "North end", "Cincinnati": "South end"}


def road(a, b):
    a, b = HUB.get(a, a), HUB.get(b, b); x, y = ROADNAME.get(a, a), ROADNAME.get(b, b)
    return None if a == b else min(PLAN[x][y], PLAN[y][x]) if x in PLAN and y in PLAN[x] else MINE[a][b]


real = lambda rows, at: [(a, b, v, (road(a, b) or r) if g in SPREAD else r, *rest) for (a, b, v, r, *rest), g in zip(rows, at)]
ROADS = real(OD0, AT0); d0, d2, dL = G.ways(()), G.ways(TWO), G.ways(G.LOOP); up2, upL = G.upkeep(163.5), G.upkeep(468)
def run(rows, pieces, at=AT0, **k): G.OD[:] = rows; G.AT[:] = at; q = G.run(pieces, **k); G.OD[:] = OD0; G.AT[:] = AT0; return q
def adds(rows, pieces=TWO, at=AT0, **k): q = run(rows, pieces, at, **k); return q, q["earns"] - run(rows, (), at, **k)["earns"]
def say(nm, z, up=up2): print(f"  {nm:70s} brings in {R3(z):18s} upkeep {R3(up):18s} left {R3(z - up):17s} pays {(z >= up).mean():.0%}")
leaves = lambda L, r, kind="ordinary", long=False: (lambda c: c[0] + L * c[1] + r * c[2])(G.lin(kind, long))

print("1. COUNTED TWICE? Every box that rides without the branches must ride the same miles with them")
b, q = run(OD0, ()), run(OD0, TWO); key = lambda r: (r[0], r[1], round(r[2], 7), round(r[4], 4)); was = {key(r): r[3] for r in b["rows"]}; both = [r for r in q["rows"] if key(r) in was]
print(f"  {len(both)} of {len(was)} rows are still there, {sum(abs(r[3] - was[key(r)]) > .01 for r in both)} with other miles. The branches add {q['boxes'] - b['boxes']:.0f} boxes a day")
allsp = sum(o[2] for o, g in zip(OD0, AT0) if g in SPREAD[:2]); ride = sum(o[2] for o, g in zip(OD0, AT0) if g in SPREAD[:2] and d0[ix[o[0]], ix[o[1]]] < 1e8)
OWNT = {"Newark", "Coshocton", "Dennison", "Mingo Junction"}; noown = sum(o[2] for o, g in zip(OD0, AT0) if g in SPREAD[:2] and d0[ix[o[0]], ix[o[1]]] < 1e8 and not {o[0], o[1]} & OWNT)
print(f"  but the first line alone: {b['boxes']:,.0f} boxes, ${R3(b['earns'])}M here; {RP.nA:,.0f} boxes, ${R3(RP.A)}M on the sheet. Of today's freight and Amazon {ride / allsp:.0%} has both ends on it here ({noown / allsp:.0%} without the four towns on the state's own line), 34% on the sheet")

print("\n2. THE ROAD MILES. Whirlpool's washers go Clyde to Columbus by 123 road miles, its parts on the same road by", round(G.FULL[ix["Clyde"], ix["Columbus South"]] / 1.11))
for t in ("Columbus South", "Columbus North", "Cincinnati", "Dayton", "Cleveland"): print(f"  Clyde to {t:16s} used {G.FULL[ix['Clyde'], ix[t]] / 1.11:4.0f}   measured {road('Clyde', t):4.0f}")
q0, z0 = adds(OD0); q1, z1 = adds(ROADS); qL, zL0 = adds(OD0, G.LOOP); qL1, zL = adds(ROADS, G.LOOP); say("his road miles", z0); say("the plan's own measured road miles", z1); say("the whole loop, his road miles", zL0, upL); say("the whole loop, measured", zL, upL)
for p in TWO: qq, z = adds(ROADS, (p,)); say(f"{p} alone, measured", z, G.upkeep(qq["miles"]))
q3, z3 = adds(ROADS, mill3=True); _, z9 = adds(ROADS, keep=.9); u1 = up2 - .35 * G.D["track_upkeep"] * 163.5; say("measured, the mill at 3 million tons", z3); say("measured, a tenth fewer boxes", z9); say("measured, one track first", z1, u1)
diff = (z1 - up2) - (zL - upL); print(f"  branches against the loop, measured: ${R3(diff)}M a year better, in {(diff > 0).mean():.1%} of draws")

print("\n3. LEFT OUT: Lorain's iron still goes 25 miles by truck to our north end. The Toledo branch passes 8 miles from the plant (work/mega-5000/flows.csv: 32 loop miles)")
IRON = [f for f in G.ALL if f.first == T.FIRST_LOR and "iron" in f.what]; n = sum(f.n[1] for f in IRON); rail = leaves(d2[ix["Elyria-Lorain"], ix["Jeffersonville"]] + 8, T.ROAD_LOR, IRON[0].kind); cost = 8 * T.A_MILE + T.EXIT; rail = rail - 1.50 * 29.2      # filling the boxes at the plant is still charged, $1.50 a ton (total.py)
more = lambda k=1.0: k * n * 300 * (rail - IRON[0].g) - cost
print(f"  {n:.0f} boxes a day; a box leaves ${m1(IRON[0].g):.0f} by truck to Strongsville, ${m1(rail):.0f} loaded at Lorain. After 8 miles of side track and an exit that adds ${R3(more())}M a year (guess)")
say("measured, with the iron", z1 + more()); say("the same, the mill at 3 million tons", z3 + more(.3)); say("the same, a tenth fewer boxes", z9 + more(.9)); say("the same, one track first", z1 + more(), u1); _, z = adds(ROADS, ("Turnpike",)); say("Toledo branch alone, with the iron", z + more(), G.upkeep(123.5)); say("the whole loop, with the iron", zL + more(), upL)

print("\n4. THE LONG WAY ROUND, measured road miles. A mile on our line costs $%.2f, a road mile saves $%.2f" % (-m1(G.lin("ordinary", False)[1]), m1(G.lin("ordinary", False)[2])))
def part(ok):
    """boxes and dollars the branches add, from the town pairs that pass ok(our miles, road miles, group, a, b)"""
    z, n = np.zeros_like(up2), 0
    for (a, b_, v, r, kind, long, _), g in zip(ROADS, AT0):
        L = d2[ix[a], ix[b_]]
        if L > 1e8 or d0[ix[a], ix[b_]] < 1e8: continue
        y = leaves(L, r, kind, long)
        if np.median(y[:4000]) > 0 and ok(L, r, g, a, b_): z = z + v * 300 * y; n += v
    return n, z
for nm, ok in (("all that the branches add", lambda *a: True), ("more than 1.5 times the road's miles", lambda L, r, *a: L > 1.5 * r), ("more than twice the road's miles", lambda L, r, *a: L > 2 * r), ("the mill, Jeffersonville to and from Toledo and Sandusky", lambda L, r, g, a, b_: "Jeffersonville" in (a, b_) and {a, b_} & {"Toledo", "Sandusky-Norwalk"} and g in G.MILLS),
               ("Cincinnati to and from Toledo", lambda L, r, g, a, b_: {a, b_} == {"Cincinnati", "Toledo"}), ("anything of Whirlpool's", lambda L, r, g, *a: "Whirlpool" in g), ("anything of the mill's", lambda L, r, g, *a: g in G.MILLS), ("a town on the state's own line, which nobody has priced", lambda L, r, g, a, b_: {a, b_} & {"Newark", "Coshocton", "Dennison", "Mingo Junction"})):
    n_, z = part(ok); print(f"  {nm:58s} {n_:4.0f} boxes a day  ${R3(z)}M a year")
for a, b_ in (("Cincinnati", "Toledo"), ("Jeffersonville", "Toledo"), ("Dayton", "Toledo"), ("Dayton", "Cincinnati")):
    L, r = d2[ix[a], ix[b_]], road(a, b_); print(f"  {a} to {b_}: {L:.0f} of our miles, {L / 45:.1f} hours at 45 mph; {dL[ix[a], ix[b_]]:.0f} on the loop; {r:.0f} by road, {r / 55:.1f} hours at 55 (guess). An ordinary box leaves ${m1(leaves(L, r)):.0f}")
W = ("Elyria-Lorain", "Sandusky-Norwalk", "Clyde", "Toledo"); rides = [(o[0], o[1], o[2]) for o in ROADS if d2[ix[o[0]], ix[o[1]]] < 1e8 and np.median(leaves(d2[ix[o[0]], ix[o[1]]], *o[3:6])[:4000]) > 0]
nD, nT = sum(v for a, b_, v in rides if "Dayton" in (a, b_)), sum(v for a, b_, v in rides if a in W or b_ in W); print(f"  the Dayton branch carries {nD:.0f} boxes a day for ${R3(G.once(40), 1e9, 1)} billion, the Toledo branch {nT:.0f} for ${R3(G.once(123.5), 1e9, 1)} billion")

print("\n5. THE SPREAD: people at both ends over miles to the power 0.7 (his). Other powers, and Amazon only between the five cities")
CITY = ("Cleveland", "Columbus North", "Columbus South", "Cincinnati", "Dayton", "Toledo"); F_ = G.FULL
def rebuilt(ex, five=False):
    rows, at = [], []
    for f in G.ALL:
        if f.group not in SPREAD: continue
        ends = list(CITY if five and f.group == "Amazon" else G.PULL); w = {(a, c): (1 if f.group == SPREAD[2] else G.PULL[a]) * G.PULL[c] / F_[ix[a], ix[c]] ** ex for a in (["Clyde"] if f.group == SPREAD[2] else ends) for c in ends if a != c and F_[ix[a], ix[c]] >= 40}
        rows += [(a, c, f.n[1] * x / sum(w.values()), F_[ix[a], ix[c]] / 1.11, f.kind, f.long, 0) for (a, c), x in w.items()]; at += [f.group] * len(w)
    other = [(o, g) for o, g in zip(OD0, AT0) if g not in SPREAD]; return rows + [o for o, _ in other], at + [g for _, g in other]
for ex, five in ((0, False), (.7, False), (1, False), (2, False), (.7, True)):
    rows, at = rebuilt(ex, five); (_, a), (_, c) = adds(rows, at=at), adds(real(rows, at), at=at); print(f"  power {ex}{', Amazon between the five cities' if five else '':34s} his road miles ${R3(a)}M, pays {(a >= up2).mean():.0%};  measured ${R3(c)}M, pays {(c >= up2).mean():.0%}")
    if (ex, five) == (.7, False): assert abs(m1(a) - m1(z0)) < 1e4, "my copy of his spread is not his"

print("\n6. PRICE AND UPKEEP OF A MILE"); S = J("spec", "numbers.json"); line, own = S["line_cost_musd_per_mile"]["value"], 17.9
print(f"  upkeep a mile: first line ${m1(RP.UP1) / 227e6:.3f}M, branches ${m1(up2) / 163.5e6:.3f}M. Price: the loop's average, whose line part is ${line}M a mile, the middle of I-71. On its own land the first line's is ${own}M (report, chapter The line): on 151 miles that is ${(line - own) * 151 / 1e3:.1f} billion less")
st = G.spread([G.vol(10000)["station"] * k for k in (.35, 1, 2.2)], False) * 1e6 * 227 / 695; first = G.spread(G.g["ONCE71"], False) * 1e6 + st; loop_ = first + G.once(468); two = first + G.once(163.5); gap = float(np.median(MT.PUB) - np.median(loop_))
print(f"  public money: his ${R3(two, 1e9, 1)} billion; the loop's ${R3(MT.PUB, 1e9, 1)} billion also holds ${gap / 1e6:.0f}M of tests and more. With that in both: ${R3(two + gap, 1e9, 1)} billion, the tax {R3((two + gap) / MT.NET, 1, 1)} years against {R3(MT.PUB / MT.NET, 1, 1)}")
UPB = RP.UP1 + up2; print(f"  a year, measured: line with branches earns ${R3(q1['earns'])}M against ${R3(UPB)}M, {m1(q1['earns'] / UPB):.2f} times; with the loop ${R3(qL1['earns'])}M against ${R3(RP.UPW)}M, {m1(qL1['earns'] / RP.UPW):.2f} times")

print("\n7. CHEAPER THAN A TRUCK, swap yards"); l_ = G.lin("ordinary", False)[1]
def cheaper(q, up, own): c = RP.bare_y + (-l_ * (q["line_mi"] - 135.1) if own else 0) + up / 300 / q["boxes"]; t = RP.truck(q["road_mi"] if own else 121.7, RP.D)["own"]; return f"{R3(1 - c / t, .01)}% (${m1(c):.0f} against ${m1(t):.0f})"
for nm, x, y in (("his road miles", run(OD0, TWO), run(OD0, G.LOOP)), ("measured", q1, qL1)):
    print(f"  {nm}: on the list's own trips ({x['road_mi']:.0f} road miles) branches {cheaper(x, UPB, True)}, loop {cheaper(y, RP.UPW, True)}"); print(f"  {'':{len(nm)}s}  on the plan's trip (121.7 road miles) branches {cheaper(x, UPB, False)}, loop {cheaper(y, RP.UPW, False)}")

print("\n8. ON TIME. The plan's rule (work/auditor/last/report.txt, lines 213 and 669): 95% even on the worst day, the worst track shut 2 hours")
for k, v in J("work", "lead", "legs", "branch_day.json")["runs"].items(): print(f"  {k:58s} average {v['shut_average']:.1%}, worst day {v['worst_day']:.1%}, {v['days_under_95']} of {v['days']} days under 95%: {'passes' if v['worst_day'] >= .95 else 'fails'}")
W3 = {int(k.split(" a day")[0].replace(",", "")): v["worst_day"] for k, v in J("work", "lead", "legs", "branch_day.json")["runs"].items() if "3,900 cars" in k}; f_ = np.polyfit(list(W3), list(W3.values()), 1); print(f"  a straight line through the three runs with 3,900 cars reaches 95% on the worst day at about {(.95 - f_[1]) / f_[0]:,.0f} a day (guess, not run). Only 10 am was tried")

print("\n9. RULE AND DATES"); q30, b30 = run(ROADS, TWO, mill3=True), run(ROADS, (), mill3=True); DT = J("work", "lead", "route", "dates.json")["dates"]; full_mill = J("work", "build-planner", "factories_first.json")["dates"]["mill, all three lines (10 million tons)"]["likely"]; s = DT["loop starts"][1]; build = (DT["loop opens, 10,000 a day possible"][1] - s - .75) * 163.5 / 468 + .75
print(f"  both together need ${R3(UPB)}M; the first line alone with the mill at 3 million tons earns ${R3(RP.A3)}M on the sheet, so the rule is met before one branch box is signed. The branches' own boxes then bring ${R3(z3)}M of the ${R3(up2)}M they cost")
print(f"  open {s + build:.1f} if they start in {s:.1f}; the full mill comes about {full_mill:.1f}; if they wait for it they open {max(s, full_mill + .25) + build:.1f}. The loop opens {DT['loop opens, 10,000 a day possible'][1]:.1f}")

print("\n10. WHAT THE BRANCHES DON'T CARRY and the loop does, boxes a day"); lost, town = defaultdict(float), defaultdict(float)
for (a, b_, v, r, kind, long, _), g in zip(ROADS, AT0):
    yes = np.median(leaves(dL[ix[a], ix[b_]], r, kind, long)[:4000]) > 0; now = d2[ix[a], ix[b_]] < 1e8 and np.median(leaves(d2[ix[a], ix[b_]], r, kind, long)[:4000]) > 0
    if yes and not now: lost[g] += v; [town.__setitem__(t, town[t] + v) for t in (a, b_) if t in ("Middletown", "Springfield", "Sidney-Anna", "Lima", "Findlay", "Lordstown")]
print(f"  {sum(lost.values()):.0f}:", ", ".join(f"{k} {v:.0f}" for k, v in sorted(lost.items(), key=lambda x: -x[1])), "| with an end at", ", ".join(f"{k} {v:.0f}" for k, v in sorted(town.items(), key=lambda x: -x[1])))
z = q1["earns"] - run(ROADS, ())["earns"]; u = G.upkeep(176); print(f"  Cincinnati's city end (12.5 miles) is not in the 163.5. With it: ${R3(G.once(12.5))}M more to build, upkeep ${R3(u)}M, pays {(z >= u).mean():.0%}"); best = []
for k in range(1, 6):
    for s_ in itertools.combinations((*G.LOOP, "US-35"), k):
        d = G.ways(s_)
        if max(d[ix[a], ix[c]] for a in ("Cleveland", "Columbus South", "Cincinnati") for c in ("Dayton", "Toledo")) < 1e8: x = run(ROADS, s_); w = x["earns"] - run(ROADS, ())["earns"]; w_ = G.upkeep(x["miles"]); best.append((m1(w - w_), s_, x["miles"], w - w_, (w >= w_).mean()))
print("  the best mixes that join all five cities, measured road miles: " + "; ".join(f"{' + '.join(s_)}, {mi:.0f} miles, left ${R3(w)}M, pays {c:.0%}" for _, s_, mi, w, c in sorted(best, key=lambda x: -x[0])[:3]))

print("\n11. ALL TOGETHER: measured road miles, no boxes on the state's own line (147 miles that no bill holds), Lorain's iron loaded at Lorain")
KEEP_ = [i for i, o in enumerate(ROADS) if not {o[0], o[1]} & OWNT]; rows, at = [ROADS[i] for i in KEEP_], [AT0[i] for i in KEEP_]; b1 = run(rows, (), at); qa, za = adds(rows, at=at); qr, zr = adds(rows, G.LOOP, at); _, za3 = adds(rows, at=at, mill3=True); _, za9 = adds(rows, at=at, keep=.9)
print(f"  the first line alone then has {b1['boxes']:,.0f} boxes and earns ${R3(b1['earns'])}M, close to the sheet's {RP.nA:,.0f} and ${m1(RP.A) / 1e6:.0f}M")
for nm, z, u in (("branches, without the iron", za, up2), ("branches, with the iron", za + more(), up2), ("branches, with the iron, the mill at 3 million tons", za3 + more(.3), up2), ("branches, with the iron, a tenth fewer boxes", za9 + more(.9), up2), ("branches, with the iron, one track first", za + more(), u1), ("the loop, with the iron", zr + more(), upL)): say(nm, z, u)
for nm, q_, up_ in (("branches", qa, UPB), ("loop", qr, RP.UPW)): e = q_["earns"] + more(); print(f"  first line and {nm}: {q_['boxes']:,.0f} boxes a day, earns ${R3(e)}M against ${R3(up_)}M, {m1(e / up_):.2f} times; on its own trips {cheaper(q_, up_, True)}")
