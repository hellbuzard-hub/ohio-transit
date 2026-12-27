"""Audit 11: what the listed freight earns and the branches' own account, worked again from the raw lists with my own code (no project function is imported).
Run: python -B work/auditor/audit11/own_list.py      Prints and writes own_list.json beside this file. Money: 2026 dollars a year."""
import csv, heapq, json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", ".."); R = np.random.default_rng(2222); N = 60_000; OUT = {}
J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8")); C = lambda *p: list(csv.DictReader(open(os.path.join(W, *p), encoding="utf-8")))
tri = lambda a, b, c: np.full(N, float(b)) if a == c else R.triangular(a, b, c, N); annuity = lambda i, y: i / (1 - (1 + i) ** -y); p3 = lambda z, k=1e6: [round(float(v) / k, 1) for v in np.percentile(z, (5, 50, 95))]
w = tri(0, .35, 1)
def lin(t): a, b, c = t; return np.where(w < .35, a + (b - a) * w / .35, b + (c - b) * (w - .35) / .65)
# ---- unit prices (work/money-analyst/costs.py's input list, typed in)
tm, em, dw = tri(2.34, 2.50, 2.75), tri(.17, .33, .50), tri(0, 60, 120); car = tri(250.5e3, 402e3, 705e3) - tri(30e3, 50e3, 80e3) + tri(20e3, 30e3, 45e3); yrs, rep, ins = tri(12, 15, 20), tri(.15, .25, .45), tri(.03, .06, .15); kwh = tri(1.50, 1.68, 2.11) * tri(.08, .1024, .14)
track, room, share = tri(60e3, 120e3, 250e3), tri(36.23e3, 62.05e3, 123.28e3), tri(.010, .015, .025); stand, srun = tri(.26e6, .47e6, .76e6), tri(3.7e3, 7.8e3, 15.9e3); plain, yard, rate = tri(180, 258, 350), tri(103, 133, 170), tri(.04, .05, .06)
# our cost: so much a mile and so much a box, on the first line's traffic at 6,000 a day: 2,333 carts, 2,240 stands, 9.9% empty, 135.1 miles a trip
OWN, ST, E, LB, V = 2333, 2240, .099, 135.1, 6000
cm = car * annuity(rate, yrs) * OWN / (V * 300 * LB); mile = {False: cm + (rep + ins + kwh) * (1 + E), True: cm * 1.0365 + (rep + ins + kwh * 33254 / 31484) * (1 + E)}; prt = stand * ST * annuity(rate, 25) / (V * 300); box = {False: srun * ST / (V * 300) + prt, True: srun * ST / (V * 300) + prt * 510 / 470}
tmile = tm / (1 - em); LOADS = {"heavy": 29.2 / 22, "open": 29.2 / 24, "coil": (29.2 / 24 + .9) / 2, "ordinary": 1.0, "light": 1.0}
def gain(L, road, kind="ordinary", long=False, trucks=0, extra=0): k = 1.0 if long else LOADS[kind]; return k * (road * tmile + dw) - L * mile[long] - box[long] - trucks * yard - extra
def truckkind(what, k): t = what.lower(); return k if k != "heavy" else "coil" if "coil" in t and "scrap" not in t else "open" if any(x in t for x in ("scrap", "iron", "steel", "tube")) else "heavy"
print("one average box on the first line, 135.1 line miles against 121.7 by road, leaves $", p3(gain(135.1, 121.7), 1))
# ---- the two networks, my own shortest-way search
rows = [l.split() for l in open(os.path.join(W, "traffic-final", "nets", "own_10000.net"), encoding="utf-8")]; T = [" ".join(r[4:]) for r in rows if r[0] == "H"]; links = [(T[int(r[1])], T[int(r[2])], float(r[3]) + float(r[4])) for r in rows if r[0] == "L"]
PEOPLE = {"Cleveland": 2.1, "Elyria-Lorain": .31, "Mansfield": .14, "Columbus North": 1.1, "Columbus South": 1.1, "Jeffersonville": .15, "Cincinnati": 2.1, "Middletown": .20, "Dayton": .81, "Springfield": .14, "Sidney-Anna": .18, "Lima": .12, "Findlay": .10, "Toledo": .62, "Sandusky-Norwalk": .14, "Lordstown": .45, "Newark": .18, "Coshocton": .05, "Dennison": .09, "Mingo Junction": .25}
def graph(ls):
    g = {}
    for a, b, m in ls: g.setdefault(a, []).append((b, m)); g.setdefault(b, []).append((a, m))
    return g
def dist(g, a):
    d, h = {a: 0.0}, [(0.0, a)]
    while h:
        x, n = heapq.heappop(h)
        if x > d.get(n, 9e9): continue
        for m, l in g.get(n, []):
            if x + l < d.get(m, 9e9): d[m] = x + l; heapq.heappush(h, (x + l, m))
    return d
old = graph([l for l in links if {l[0], l[1]} != {"Sandusky-Norwalk", "Toledo"}] + [("Sandusky-Norwalk", "Clyde", 4.0), ("Clyde", "Toledo", 51.0)]); OLD = {a: dist(old, a) for a in list(PEOPLE) + ["Clyde"]}
ON = ["Cleveland", "North end", "Lodi and Seville", "Ashland", "Mansfield", "Columbus North", "Columbus South", "Jeffersonville", "Wilmington", "South end", "Cincinnati"]; base = [l for l in links if l[0] in ON and l[1] in ON]
TOL = [("North end", "Elyria-Lorain", 19.35), ("Elyria-Lorain", "Sandusky-Norwalk", 25.17), ("Sandusky-Norwalk", "Clyde", 18.33), ("Clyde", "Toledo", 29.86)]; DAY = [("Jeffersonville", "Dayton", 21.0)]
RT, RA = J("mega-5000", "raw", "roads", "road_miles.json")["miles"], J("lead", "legs", "road.json")["miles"]; NAME = {"Columbus South": "Rickenbacker", "Columbus North": "New Albany", "Cleveland": "North end", "Cincinnati": "South end"}
def road(a, b): x, y = NAME.get(a, a), NAME.get(b, b); return min(RT[x][y], RT[y][x]) if x in RT and y in RT.get(x, {}) else RA[a][b]
# ---- the boxes, a day over 300 days: (group, what, from, to, boxes, road miles, kind, long). With both ends on the first line: (group, boxes, line miles, road miles, kind, long, extra, side miles)
one, two = [], []; G5 = J("mega-5000", "mega5000.json"); S5 = {(q["frm"], q["to"], q["what"]): q for q in G5["in_sight_flows"]}
for q in C("factory-planner", "mega_flows.csv"):
    s = S5[q["from"], q["to"], q["what"]]; n = float(q["boxes_per_day"]) * 350 / 300; g = "mill" if q["project"] == "steel" else "chips"; k = truckkind(q["what"], "heavy") if g == "mill" else "ordinary"
    (one.append((g, q["what"], n, s["first_line_miles"], s["road_miles"], k, False, 0, 0)) if not s["loop_miles"] else two.append((g, q["what"], q["from"], q["to"], n, s["road_miles"], k, False)))
for q in C("factory-planner", "demand.csv"):
    s = S5[q["from"], q["to"], q["what"]]; n = float(q["boxes_per_day"]); k = truckkind(q["what"], "heavy" if any(x in q["what"] for x in ("steel", "soap", "beer")) else "ordinary")
    (one.append(("named", q["what"], n, s["first_line_miles"], s["first_line_miles"] / 1.11, k, False, 0, 0)) if not s["loop_miles"] else two.append(("named", q["what"], q["from"], q["to"], n, road(q["from"], q["to"]), k, False)))
def spread_out(g, n, long, home=None):
    if home: ws = {(home, b): PEOPLE[b] / OLD[home][b] ** .7 for b in PEOPLE if OLD[home][b] >= 40}
    else: ws = {(a, b): PEOPLE[a] * PEOPLE[b] / OLD[a][b] ** .7 for a in PEOPLE for b in PEOPLE if a != b and OLD[a][b] >= 40}; one.append((g, "both ends on the first line", n * .34, 135.1, 121.7, "ordinary", long, 0, 0))
    s = sum(ws.values()); F1 = set(ON); OUT[f"{g}: share of the pattern with both ends on the first line"] = round(sum(v for (a, b), v in ws.items() if a in F1 and b in F1) / s, 3)
    for (a, b), v in ws.items():
        if not (a in F1 and b in F1): two.append((g, "general", a, b, n * v / s, None, "ordinary", long))
spread_out("today", 1240 * .25, False); spread_out("Amazon", 400, True); spread_out("Whirlpool goods", 146 - round(16e6 * 90 / 2000 / 300 / 29.2) + 34 + 120, True, "Clyde"); two.append(("washers", "washers", "Clyde", "Columbus South", G5["washers_with_two_ends"], 122.7, "ordinary", True))
side = {f["properties"]["name"]: f["properties"]["spur_miles"] for f in J("mega-5000", "sites.geojson")["features"]}; TR = tri(200, 265, 360); iron = []
for q in C("mega-5000", "flows.csv"):
    n = float(q["boxes_likely"]); g = q["project"]; k = truckkind(q["what"], q["weight_class"]); lg = q["box_ft"] == "53"
    if g in ("Four makers of bulky goods", "Data center gear"): continue
    if g == "Lake iron plant": iron.append(n); continue
    one.append((g, q["what"], n, float(q["first_line_miles"]), float(q["road_miles"]), k, lg, 0, min(float(q["loop_miles"]), side.get(q["from"], 0) + side.get(q["to"], 0))))
h_, ht = G5["half_the_imports_adds"]; one.append(("second yard", "imports off trains", h_, ht / h_ * 135, ht / h_ * 135 * .95, "ordinary", False, 0, 0))
MO = J("factory-planner", "mega_out.json"); coil1 = [f for f in one if f[0] == "mill" and "scrap" not in f[1]]; coil2 = [f for f in two if f[0] == "mill" and "scrap" not in f[1]]; coil = sum(f[2] for f in coil1) + sum(f[4] for f in coil2); scrap_have = sum(f[2] for f in one if f[0] == "mill" and "scrap" in f[1]) + sum(f[4] for f in two if f[0] == "mill" and "scrap" in f[1])
park = sum(f[2] for f in one if f[0] == "Steel users' park"); yards = [f for f in one if f[0] == "Scrap yards at the ports"]; ys = sum(f[2] for f in yards); more = coil * .70 / .40 - coil - park; iron_all = MO["steel_iron_mt"] * 1e6 / 29.2 / 300; scrap_more = MO["steel_scrap_mt"] * 1e6 * .30 / 29.2 / 300 - scrap_have - ys
print(f"coil at 40% by box {coil:.0f}, more at full size {more:.0f}; iron in all {iron_all:.0f}; more scrap {scrap_more:.0f}")
one += [("full mill", f[1], f[2] * more / coil, *f[3:]) for f in coil1] + [("full mill", f[1], f[2] * scrap_more / ys, *f[3:]) for f in yards]; two += [("full mill", f[1], f[2], f[3], f[4] * more / coil, *f[5:]) for f in coil2]; IRON = iron_all
# the 24 factories: 18,250 forty-foot boxes a year each, 1.42 to a 53 ft box, 350 days
MIX = {"Wood tables, desks and shelves": 6.5, "Sofas and padded chairs": 7, "Plastic boxes, bottles and bags": 4.5, "Vinyl floors": 2, "Bottles and jars": 1, "Paper cups and boxes": 1, "Safety glass": .5}; BT, GD = J("lead", "china", "reach.json")["goods"], J("lead", "china", "beat.json")["goods"]; nf = sum(MIX.values()); far = sum(v * BT[k]["by train"] for k, v in MIX.items()) / nf; stl = sum(v * 18250 * GD[k]["steel_kg"] for k, v in MIX.items()) / 907.185
fac = 0
for at, n in ((25.0, 5), (40.5, 4), (146.0, 10), (189.0, 3.5)):
    m = abs(at - 79.8); rd = min(m, abs(227 - at)) / 1.11; b = n * 18250 / 1.42 / 300
    for what, k in (("goods out", far), ("parts in", .30)): one.append(("factories", what, b * k, m, rd, "ordinary", True, 0, 0)); fac += b * k
    if at != 40.5: one.append(("factories", "steel", n * stl / nf / 29.2 / 300, abs(at - 40.5), abs(at - 40.5) / 1.11, "coil", False, 0, 0))
    one.append(("factories", "boxes from abroad no longer bought", -n * 18250 * 11.8 / 329 * .5 / 300, 135.1, 121.7, "ordinary", False, 0, 0))
med = lambda z: float(np.median(z))
# ---- side costs
SM = (3.4, 4.1, 5.6); sm = lin(SM) * 1e6 * annuity(rate, 40) + track / 2; ex = lin((5.5, 6.8, 11.6)) * 1e6 * (annuity(rate, 40) + .01); hub = J("ohio-ports", "ports.json")["hub"]["1000"]; ycost = [a - b for a, b in zip(hub["cost"], hub["stand_cost"])]; yd = lin((min(ycost), ycost[1], max(ycost))) * 1e6 * annuity(rate, 40)
SITES = ("Commerce Park 71, Lodi", "5669 Greenwich Road, Seville", "North Nelson Avenue, Wilmington", "Tolliver Fields, Wilmington", "North Royalton 118 acres", "350 Center Street, Seville", "Mason Research Park North", "Mason Farm, Lebanon", "Rickenbacker South Industrial Rail Park", "Ontario Commerce Park, Mansfield", "58.64 acre site, Ashland")
def account(track_new, k_mill=1.0, keep=1.0, detour=99, lorain=True, legs=None, share_kept=1.0):
    """earnings a year, boxes and miles, with these branch links built. k_mill: share of the mill's boxes. keep: share of the branch towns' boxes"""
    g = graph(base + track_new); D = {}; tot = 0; n_ = 0; Lm = Rm = 0; by = {}; bt = {"Dayton": 0, "Toledo": 0}; det = {}; MILL = ("mill", "full mill", "Scrap yards at the ports", "Lake iron plant", "Steel users' park"); stay = 0; pays15 = 0
    trains = 0
    for (gr, what, n, L, rd, k, lg, extra, sp) in one:
        z = gain(L + sp, rd, k, lg, 0, extra)
        if med(z) <= 0: continue
        n = n * (k_mill if gr in MILL else 1); tot = tot + n * 300 * z; n_ += n; Lm += n * L; Rm += n * rd; by[gr] = by.get(gr, 0) + n
        if gr == "factories" and what in ("goods out", "parts in"): trains += n
    v = IRON * k_mill
    if track_new and any(a == "North end" for a, _, _ in track_new) and lorain: z = gain(186.5 + 19.35 + 10, 176.2, "open", False, 0, 1.5 * 29.2); zz = gain(186.5, 176.2, "open", False, 0, TR); tot = tot + v * 300 * (keep * z + (1 - keep) * zz) - (10 * sm + ex); Lm += v * 215.85
    else: z = gain(186.5, 176.2, "open", False, 0, TR); tot = tot + v * 300 * z; Lm += v * 186.5
    n_ += v; Rm += v * 176.2; by["iron"] = v
    for (gr, what, a, b, n, rd, k, lg) in two:
        if a not in D: D[a] = dist(g, a)
        L = D[a].get(b); rd = road(a, b) if rd is None else rd
        if L is None: stay += n; continue
        L += 3 if "Clyde" in (a, b) else 0; ends = [t for t in (a, b) if t in bt]
        if L > detour * rd: stay += n; continue
        z = gain(L, rd, k, lg, len(ends) if legs is None else 0) - (0 if legs is None else sum(legs[t] for t in ends))
        if med(z) <= 0: stay += n; continue
        n = n * keep * (k_mill if gr in MILL else 1); tot = tot + n * 300 * z; n_ += n; Lm += n * L; Rm += n * rd; by[gr] = by.get(gr, 0) + n
        for t in ends: bt[t] += n
        det[a, b] = det.get((a, b), 0) + n
        if L > 1.5 * rd: pays15 = pays15 + n * 300 * z
    if track_new and any(a == "North end" for a, _, _ in track_new): tot = tot - 3 * sm
    tot = tot - sum(side[s] for s in SITES) * sm - yd - 4 * sm - 3 * ex - yd / 1000 * trains
    return dict(earns=tot, boxes=n_, line=Lm / n_, road=Rm / n_, by=by, ends=bt, stay=stay, pays15=pays15)
once_only = [a - b for a, b in zip((4522.086, 6323.0, 11175.68), (4303, 5403, 9407))]; fx = (139.03, 196.11, 355.57); strips = (10, 23, 67); pow1 = lin([a + b + c for a, b, c in zip(once_only, fx, strips)]) * 1e6       # as the project counts it: cables, strips, rescue tracks and sheds are what the 1.5% a year keeps up
stat = lin((.35 * 1788, 1788, 2.2 * 1788)) * 1e6
upk = lambda mi: (track + room) * mi + share * (pow1 * mi / 227 + stat * mi / 695)
def show(name, z, theirs=""): OUT[name] = p3(z); print(f"  {name:66s} {p3(z)}   theirs {theirs}")
A, B2, AT, AD = account([]), account(TOL + DAY), account(TOL), account(DAY); U, U1, UB, UT, UD = upk(337.5), upk(227), upk(110.5), upk(92.7), upk(17.8)
print("\nBOXES by group, both branches:", {k: round(v) for k, v in B2["by"].items()}, "\n  in all", round(B2["boxes"]), "(theirs 3,970); first line alone", round(A["boxes"]), "(theirs 3,326); stay on trucks", round(B2["stay"], 1), "(theirs 543.6); ends", {k: round(v) for k, v in B2["ends"].items()}, f"line miles {B2['line']:.0f}, road {B2['road']:.0f} (theirs 122, 104)")
OUT["boxes"] = [round(B2["boxes"]), round(A["boxes"])]
print("\n$ MILLION A YEAR (5%, middle, 95%)"); show("the list earns on the whole line", B2["earns"], "314 (213 to 433)"); show("the list earns on the first line alone", A["earns"], "255"); show("upkeep, whole line", U, "121 (87 to 162)"); show("upkeep, branches", UB, "40 (28 to 53)")
br = B2["earns"] - A["earns"]; show("the branches bring in", br, "58 (39 to 81)"); show("left after their upkeep", br - UB, "19 (-5 to 44)"); OUT["chance the branches pay their way"] = float((br >= UB).mean()); print("  chance they pay their way", round(float((br >= UB).mean()), 3), " theirs .903")
show("truck trips at Dayton", B2["ends"]["Dayton"] * 300 * yard, "6.4"); show("truck trips at Toledo", B2["ends"]["Toledo"] * 300 * yard, "9.0")
for nm, q, u, th in (("Toledo alone: left", AT, UT, "+19, 94.7%"), ("Dayton alone: left", AD, UD, "-2, 24.7%")): z = q["earns"] - A["earns"] - u; show(nm, z, th); OUT[nm + ", chance"] = float((z >= 0).mean()); print("     chance", round(float((z >= 0).mean()), 3))
print("\nIF A GUESS IS OFF: what the branches have left, and the chance they pay")
def off(nm, two_, one_, th): z = two_["earns"] - one_["earns"] - UB; OUT["off: " + nm] = [p3(z), round(float((z >= 0).mean()), 3)]; print(f"  {nm:62s} {p3(z)}  {float((z >= 0).mean()):.0%}   theirs {th}")
off("the mill at 3 of 10 million tons", account(TOL + DAY, k_mill=.3), account([], k_mill=.3), "-6, 32%"); off("80% of the branch towns' boxes", account(TOL + DAY, keep=.8), A, "6, 69%"); off("no box over 1.5 times the road's miles", account(TOL + DAY, detour=1.5), A, "-9, 19%"); off("Lorain's iron stays on trucks", account(TOL + DAY, lorain=False), A, "3, 57%"); off("ordinary truck price at Dayton and Toledo", account(TOL + DAY, legs={"Dayton": plain, "Toledo": plain}), A, "8, 71%")
print("  of what they bring in, boxes that go over 1.5 times the road's miles bring $M", p3(B2["pays15"]), "of", p3(br))
# ---- 16% with the boxes on the list
def cheaper(q, up): e = .6330; t = q["road"] * tmile + dw; ours = q["line"] * mile[False] + box[False] + e * yard + (sum(q["ends"].values()) / q["boxes"]) * yard + up / (q["boxes"] * 300); return 100 * (1 - ours / t), ours, t
c, o, t = cheaper(B2, U); print("\nA BOX ON THE LIST'S OWN TRIPS: truck", p3(t, 1), "ours", p3(o, 1), "cheaper %", p3(c, 1), " theirs 455, 380, 16 (-3 to 33)"); OUT["cheaper, the list, %"] = p3(c, 1); c1, o1, t1 = cheaper(A, U1); print("first line alone: truck", p3(t1, 1), "ours", p3(o1, 1), "cheaper %", p3(c1, 1), " theirs 443, 335, 24 (6 to 39)")
# the same list with trucks as empty as the national average
for e0 in (.167, .25, .33):
    k = tm / (1 - np.clip(em - .33 + e0, .02, .9)); tt = B2["road"] * k + dw; print(f"  trucks {e0:.1%} empty: the list's boxes are {np.median(100 * (1 - o / tt)):.0f}% cheaper (theirs with 3,970 boxes not given; at 10,000 a day 11, 19, 27)")
json.dump(OUT, open(os.path.join(H, "own_list.json"), "w", encoding="utf-8", newline="\n"), indent=1)
