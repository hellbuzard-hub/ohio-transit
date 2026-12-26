"""The 24 factories on the new line: how many cars and loading spots they need themselves, and whether a park with eight factories can have a port at every door.
Run: python3 work/traffic-own/factories.py 60     runs for 60 seconds, two simulated days at a time. Say it again until it says "all done" (about 5 minutes). After rules.py. Writes factories.json.

Freight, spread evenly over 24 hours. Parts 1 to 4 run on the OLD freight (factories_old_freight.json: 840 boxes a day to and from Rickenbacker, Cincinnati and Cleveland, the harder case).
Part 5 runs two short checks on the NEW freight (factories_new_freight.json, the lead's change of December 25, 2026, 17:46: all of it to and from Rickenbacker, and ten factories in Morrow County). Same rules as before: 2 hours at a loading spot at each end, spots 85% used, one car in ten in the shop.
The fleet is found by the lead's rule (cars_needed in work/traffic-new/traffic_new.py): the fewest cars that give 97% on an ordinary day and, with any of the three worst tracks shut, within half a point of a far bigger fleet.
"""
import contextlib, io, json, math, os, re, subprocess, sys, time
sys.dont_write_bytecode = True
import day_runs as D, rules as U                                          # both safe to import
T = U.T; ME = U.ME; mean = D.mean; USED, SHOP = T.USED, T.SHOP; END = time.time() + float(sys.argv[1] if __name__ == "__main__" and len(sys.argv) > 1 else 60); R = {}
SC = T.SC; CAR_FT = 43.67; STRING_FT = 10 * CAR_FT; STOP_FT = (45 * SC.MPH) ** 2 / (2 * SC.SOFT_G * SC.G)      # ft: one car as in every traffic model here; a string of ten; an easy stop from 45 mph (work/swarm-control/report.md: 1,934 ft)
DOOR_FT, PARK_MPH, SLIDE, HALT = 1200, 15, 2.5, 2.6                       # ft from door to door (guess: a big hall and its yard); speed inside the park (guess); minutes for one box to slide on or off (day.c); minutes one stop costs a string (work/swarm-control/ops.py)
sys.path.insert(0, os.path.join(U.W, "line-engineer"))
with contextlib.redirect_stdout(io.StringIO()): import costs as C          # the line engineer's prices
EXIT = [C.all_in(C.farm_exit(v), v, False) / 1e6 for v in C.V]; SPUR = [C.all_in(C.spur_mile(v), v, False) / 1e6 for v in C.V]      # $ million, low, likely, high: one exit on farmland, one mile of side track
BIGP = ("Morrow park", "Ashland-Medina park")                             # the two parks of eight: seven full-size factories and one half-size
SIZE = {U.PARK_STOP[k]: [1.0] * int(v["factories"]) + ([v["factories"] % 1] if v["factories"] % 1 else []) for k, v in U.FAC["parks"].items()}
door = lambda p, i: f"{p} door {i + 1}"

def runs(net, ks):
    """the answers for these days, from the cache or run now"""
    js = [(net, k) for k in ks]; left = D.work(js, max(0, END - time.time()))
    if left: print("not done yet, say it again"); raise SystemExit
    return [D.HAVE[D.key(*j)] for j in js]
def split(flows, ps, size):
    """share a park's boxes among its doors by factory size"""
    out = []
    for a, b, n, s, c in flows:
        p = a if a in ps else b if b in ps else None
        if not p: out.append((a, b, n, s, c)); continue
        for i, z in enumerate(size[p]): x = n * z / sum(size[p]); out.append((door(p, i), b, x, s, c) if p == a else (a, door(p, i), x, s, c))
    return out
def gate_net(name, flows, ps=BIGP, size=SIZE):
    """every door on its own spur behind one gate. Each door's cars cross the gate by themselves: harder on the main line than the real thing, where a string pulls off whole and is split on the side track"""
    here = [f for f in flows if f[0] not in ps and f[1] not in ps]; there = [f for f in flows if f not in here]; U.net(name, here); path = os.path.join(U.NETS, name + ".net"); L = open(path, encoding="utf-8").read(); hubs = [" ".join(l.split()[4:]) for l in L.split("\n") if l[:1] == "H"]; more = []
    for p in ps:
        k = T.ORDER.index(p); at = lambda q: math.atan2(T.LL[q][1] - T.LL[p][1], (T.LL[q][0] - T.LL[p][0]) * .76); north, south = at(T.ORDER[k + 1]), at(T.ORDER[k - 1]); arc = (north - south) % (2 * math.pi)      # the side away from I-71, between the track south and the track north
        for i in range(len(size[p])):
            t = south + arc * (i + 1) / (len(size[p]) + 1); feet = STOP_FT + STRING_FT + DOOR_FT * (i // 2 + .5); more += [f"H {T.LL[p][0] + .01 * math.cos(t) / .76} {T.LL[p][1] + .01 * math.sin(t)} 0 {door(p, i)}\n", f"L {hubs.index(p)} {len(hubs)} {feet / 5280 * 45 / PARK_MPH!r} 0 0 0\n"]; hubs.append(door(p, i))      # doors on both sides of the park's track; the miles are stretched so a car takes as long as at 15 mph
    more += [f"F {hubs.index(a)} {hubs.index(b)} {n!r} {s} 2 2 {c}\n" for a, b, n, s, c in split(there, ps, size)]; assert len(hubs) <= 48; open(path, "w", encoding="utf-8", newline="\n").write(L + "".join(more))
def main_net(name, flows, ps=BIGP, size=SIZE):
    """every door with its own switch on the main line, one after another"""
    keep = dict(T.STOP), list(T.ORDER), dict(T.LL)
    for p in ps:
        m = T.STOP.pop(p)
        for i in range(len(size[p])): q = m + (i - (len(size[p]) - 1) / 2) * DOOR_FT / 5280; T.STOP[door(p, i)] = q; T.LL[door(p, i)] = T.point_at(q)
    T.ORDER[:] = sorted(T.STOP, key=T.STOP.get); U.net(name, split(flows, ps, size)); T.STOP.clear(); T.STOP.update(keep[0]); T.ORDER[:] = keep[1]; T.LL.clear(); T.LL.update(keep[2])
def need(net, boxes, **k):
    """the lead's cars_needed, on the lead's day simulator"""
    first = D.read(net)[1]; blk = lambda f, t, S: [dict(k, fleet=f, seed=s, blockh=2, blockat=8, blockleg=t[0], blockdir=t[1]) for s in S]; nm = lambda t: next((f"{x} > {y}", f"{y} > {x}")[t[1]] for i, x, y in first if i == t[0]); av = lambda q: mean([z["w"] for z in q]); S4, S8 = range(11, 15), range(11, 19)
    every = [(i, d) for i, _, _ in first for d in (0, 1)]; r = runs(net, [q for t in every for q in blk(round(boxes * .42), t, (11, 12))]); W3 = [every[q] for q in sorted(range(len(every)), key=lambda q: r[2 * q]["w"] + r[2 * q + 1]["w"])[:3]]; most = [av(runs(net, blk(round(boxes * .65), t, S4))) for t in W3]
    for x in (.12, .15, .18, .21, .24, .27, .30, .33, .36, .39, .42, .45, .48, .51, .55, .60):
        f = round(boxes * x / 10) * 10; ok = av(runs(net, [dict(k, fleet=f, seed=s) for s in range(1, 5)]))
        if ok < .97: continue
        if all(av(runs(net, blk(f, t, S4))) >= m - .005 for t, m in zip(W3, most)): break
    s8 = {nm(t): av(runs(net, blk(f, t, S8))) for t in W3}; w = min(s8, key=s8.get); return dict(boxes=round(boxes), working=f, owned=round(f / SHOP), cars_a_box_a_day=round(f / boxes, 3), ordinary=round(ok, 4), worst_track=w, shut_2_h=round(s8[w], 4))
def every_track(net, cars, at, rush):
    """robust.py's test: every first-line track shut 2 hours in turn, both ways, 24 days each"""
    by = {f"{x} > {y}" if d == 0 else f"{y} > {x}": [q["w"] for q in runs(net, [dict(D.RULES, rush=rush, fleet=cars, seed=s, blockh=2, blockat=at, blockleg=i, blockdir=d) for s in range(11, 35)])] for i, x, y in D.read(net)[1] for d in (0, 1)}
    w = min(by, key=lambda t: mean(by[t])); return dict(worst_track=w, average=round(mean(by[w]), 4), worst_day=round(min(map(min, by.values())), 4), days_under_95=sum(x < .95 for v in by.values() for x in v), days=sum(map(len, by.values())))
def doors_row(net, cars, ps, straight):
    """24 ordinary days with the rush as it is: who is late, and how long strings wait at the parks' junctions"""
    rs = runs(net, [dict(D.RULES, rush=1, fleet=cars, seed=s) for s in range(11, 35)]); at = [h for h in rs[0]["hubs"] if any(h.startswith(p) for p in ps)]; junction = [h for h in at if straight or "door" not in h]; sp = {h: mean([q["hubs"][h][0] for q in rs]) / USED for h in at}
    late = lambda cs: round(sum(q["cls"][c][1] for q in rs for c in cs) / sum(q["cls"][c][0] for q in rs for c in cs), 4)
    return dict(on_time=round(mean([x["w"] for x in rs]), 4), worst_day=round(min(x["w"] for x in rs), 4), factory_boxes_on_time=late((5,)), other_boxes_on_time=late(range(5)), min_a_box=round(60 * mean([x["h"] for x in rs]), 1), wait_at_the_parks_junctions_min=round(max(mean([x["hubs"][h][1] for x in rs]) for h in junction), 2), longest_wait_there_min=round(max(x["hubs"][h][2] for x in rs for h in junction), 1),
                spots={p: math.ceil(sum(v for h, v in sp.items() if h.startswith(p))) for p in ps}, spots_at_the_busiest_door=round(max([v for h, v in sp.items() if "door" in h] or [0]), 1) or None)
def full(net, **k):
    """one day with everything the simulator prints"""
    p = subprocess.run(["node", "day.js", f"net=../../traffic-own/nets/{net}.net", "days=1"] + [f"{a}={b}" for a, b in k.items()], capture_output=True, text=True, cwd=D.DAY)
    if p.returncode or not p.stdout: raise RuntimeError(p.stderr[:300])
    return json.loads(p.stdout)
def gatework(net, p, cars, days=4):
    """how much of the junction's busiest hour the park's own strings take, and how much the strings that pass"""
    own, passing = [0.0] * 24, [0.0] * 24
    for s in range(11, 11 + days):
        for q in full(net, fleet=cars, seed=s, **D.RULES)["paths"]:
            if q["at"] != p: continue
            t = own if "port" in (q["in"], q["out"]) or "door" in q["in"] + q["out"] else passing
            for h in range(24): t[h] += q["use"][h] / days
    h = max(range(24), key=lambda h: own[h] + passing[h]); return dict(hour=h, park_strings=round(own[h], 3), passing_strings_both_ways=round(passing[h], 3))

if __name__ == "__main__":
    D.load(); U.use(U.NEWS); U.add_parks(); FL = U.factory_flows(); total = sum(f[2] for f in FL); L10, L15 = (T.freight(False, old=x - total, big=False) + FL for x in (10000, 15000)); U.net("own_15000_factories", L15)
    for v, fl in (("10000", L10), ("15000", L15)): gate_net(f"own_{v}_gate", fl); main_net(f"own_{v}_doors", fl)
    S = range(11, 35)
    # 1. cars
    R["cars"] = {"the factories alone": need("factories_alone", total, rush=1, **D.RULES)}; c = R["cars"]["the factories alone"]; o = runs("factories_alone", [dict(D.RULES, rush=1, fleet=c["working"], seed=s) for s in S])
    c["empty_miles_for_each_full_mile"] = round(mean([q["empty"] for q in o]), 2); c["hours_from_ready_to_unloaded"] = round(mean([q["h"] for q in o]), 2); c["most_moving_at_once"] = round(mean([q["moving"] for q in o])); c["string"] = round(mean([q["string"] for q in o]), 1); print("CARS, the factories alone:", c, flush=True)
    for nm, keep_ in (("factories_goods", lambda f: f[0] in SIZE and not (f[0] == T.JEFF and f[1] in SIZE)), ("factories_parts", lambda f: not (f[0] in SIZE and not (f[0] == T.JEFF and f[1] in SIZE)))): U.net(nm, [f for f in FL if keep_(f)], whole=False); R["cars"][nm] = need(nm, sum(f[2] for f in FL if keep_(f)), rush=1, **D.RULES)      # goods out in 53 ft boxes, parts and steel in: if no car may carry both
    R["cars"]["the factories alone, no car carries both goods and parts"] = dict(working=(x := R["cars"].pop("factories_goods")["working"] + R["cars"].pop("factories_parts")["working"]), owned=round(x / SHOP)); print("CARS, none shared between goods and parts:", R["cars"]["the factories alone, no car carries both goods and parts"], flush=True)
    for nm, net in (("10,000 a day, old line", "old_10000"), ("10,000 a day, new line", "own_10000"), ("10,000 a day, new line, factories part of it", "own_10000_factories")):
        for r, w in ((1, "rush as it is"), (.9, "3.3% of boxes out of the rush")): R["cars"][f"{nm}, {w}"] = need(net, 10000, rush=r, **D.RULES); print("CARS,", nm, w, R["cars"][f"{nm}, {w}"], flush=True)
    # 2. loading spots: the busiest quarter hour of each day, averaged over the days, spots 85% used
    spots = lambda rs: {h: round(mean([q["hubs"][h][0] for q in rs]) / USED, 1) for h in rs[0]["hubs"]}; z = spots(o); part = lambda p: sum(f[2] for f in FL if p in f[:2])
    R["spots"] = {p: dict(spots=math.ceil(z[p]), boxes_a_day=round(part(p), 1), busy_on_average=round(part(p) * 2 / 24, 1)) for p in z if z[p] > 0}; tot = lambda ps: sum(R["spots"][p]["spots"] for p in ps); parks = [p for p in SIZE]; R["spots"]["at the four parks"] = tot(parks); R["spots"]["at the far ends"] = tot([p for p in z if z[p] > 0 and p not in parks]); print("SPOTS:", R["spots"], flush=True)      # the park beside the mill includes the mill's own spots for the steel
    # 3. eight factories: one port, eight doors behind a gate, or eight doors on the main line
    R["doors"] = {}
    for v, cars in (("10000", 3900), ("15000", 6600)):
        for nm, net in (("one port for the park", "factories"), ("a port at each door, behind one gate", "gate"), ("a port at each door, each with its own switch on the main line", "doors")):
            R["doors"][f"{int(v):,} a day: {nm}"] = q = doors_row(f"own_{v}_{net}", cars, BIGP, net == "doors"); print(f"DOORS, {int(v):,} a day: {nm}: {q}", flush=True)
    for v, cars in (("10000", 3900), ("15000", 6600)):
        for p in BIGP: R["doors"][f"{int(v):,} a day: share of the busiest hour the junction at {p} is in use"] = q = gatework(f"own_{v}_factories", p, cars); print("  junction in use,", v, p, q, flush=True)
    # with a track shut two hours, all tracks in turn, as robust.py
    for nm, net in (("one port", "own_10000_factories"), ("doors behind a gate", "own_10000_gate")): R["doors"][f"10,000 a day, a track shut 2 hours: {nm}"] = q = every_track(net, 3900, 8, 1); print(f"  a track shut 2 hours, {nm}: {q}", flush=True)
    # 4. why a string may not stop on the main line for a door, and what the park needs beside it
    pk = "Morrow park"; into, out = (sum(f[2] for f in FL if f[j] == pk) for j in (1, 0)); slides = (into + out) / 24; R["park of eight"] = dict(boxes_out_a_day=round(out, 1), boxes_in_a_day=round(into, 1), cars_in_an_hour=round(max(into, out) / 24, 1), slides_an_hour=round(slides, 1), minutes_an_hour_if_strings_stopped_on_the_main_line=round(slides * (HALT + SLIDE)), side_track_needed_ft=round(STOP_FT + STRING_FT), side_track_in_one_exit_ft=2640, door_track_miles=round(DOOR_FT * 4 / 5280, 1),
        cars_held_up_inside_min=round((u := slides * SLIDE / 60) * SLIDE / (2 * (1 - u)), 1), park_track_in_use_if_doors_have_no_stub=round(u, 2), one_exit_musd=[round(x, 1) for x in EXIT], eight_exits_musd=[round(8 * x, 1) for x in EXIT], three_new_exits_musd=[round(3 * x, 1) for x in EXIT], a_mile_of_side_track_musd=[round(x, 1) for x in SPUR]); print("A PARK OF EIGHT:", R["park of eight"])
    # 5. two short checks on the new freight
    BIG10 = ("Morrow park",); SN = {U.PARK_STOP[k]: [1.0] * int(v["factories"]) + ([v["factories"] % 1] if v["factories"] % 1 else []) for k, v in U.FAC_NEW["parks"].items()}; FN = U.factory_flows(U.FAC_NEW); new = sum(f[2] for f in FN); N10 = T.freight(False, old=10000 - new, big=False) + FN; nn = "own_10000_newfreight"
    U.net(nn, N10); gate_net(nn + "_gate", N10, BIG10, SN); main_net(nn + "_doors", N10, BIG10, SN); path = os.path.join(U.NETS, nn); L = open(path + ".net", encoding="utf-8").read().split("\n"); here = [" ".join(l.split()[4:]) for l in L if l[:1] == "H"].index("Morrow park"); out = []
    for l in L:                                                            # a swap yard: the box stands there only until a yard truck comes for it (work/ohio-ports/ports.py, quick_stay_h: half an hour, a guess)
        q = l.split()
        if q and q[0] == "F": q[5] = ".5" if int(q[1]) == here else q[5]; q[6] = ".5" if int(q[2]) == here else q[6]; l = " ".join(q)
        out.append(l)
    open(path + "_yard.net", "w", encoding="utf-8", newline="\n").write("\n".join(out)); R["new freight"] = Q = dict(boxes_a_day_that_move=round(new, 1), factories={k: sum(v) for k, v in SN.items()}, flows=[dict(a=a, b=b, boxes=round(x, 1)) for a, b, x, _, _ in FN])
    o = runs(nn, [dict(D.RULES, rush=.9, fleet=3900, seed=s) for s in S]); Q["10,000 a day, 3.3% of boxes out of the rush, 3,900 working cars"] = q = dict(ordinary=round(mean([x["w"] for x in o]), 4), ordinary_worst=round(min(x["w"] for x in o), 4), min_a_box=round(60 * mean([x["h"] for x in o]), 1), **{f"a track shut 2 hours at {h}": every_track(nn, 3900, h, .9) for h in (8, 10)}); print("NEW FREIGHT, 1:", q, flush=True)
    for nm, x in (("one port with full 2-hour stays", ""), ("a port at each of the ten doors, behind one gate", "_gate"), ("each of the ten doors with its own switch on the main line", "_doors"), ("a swap yard: one port, yard trucks to the ten doors", "_yard")): Q["Morrow, ten factories: " + nm] = q = doors_row(nn + x, 3900, BIG10, x == "_doors"); print(f"NEW FREIGHT, 2: {nm}: {q}", flush=True)
    Q["Morrow, ten factories: share of the busiest hour the junction is in use"] = gatework(nn, "Morrow park", 3900); print("  junction in use:", Q["Morrow, ten factories: share of the busiest hour the junction is in use"])
    # what each way costs a box: the port engineer's 53 ft spot over 25 years, side track over 40, and a yard truck as work/ohio-ports/ports.py prices it
    src = open(os.path.join(U.W, "money-analyst", "costs.py"), encoding="utf-8").read(); three = lambda k: [float(x) for x in re.search(rf'"{k}":\s*\(([^"]*?),\s*"', src).group(1).split(",")]; low_high = lambda k: [U.N_[k]["low"], U.N_[k]["value"], U.N_[k]["high"]]; crf = lambda r, y: r / (1 - (1 + r) ** -y); day = sum(f[2] for f in FN if "Morrow park" in f[:2]); year = day * 350; n10 = len(SN["Morrow park"]); far = DOOR_FT * (n10 / 2) / 2 / 5280
    gate, yard = (Q["Morrow, ten factories: " + nm]["spots"]["Morrow park"] for nm in ("a port at each of the ten doors, behind one gate", "a swap yard: one port, yard trucks to the ten doors")); TM, TE, TD = (three(k) for k in ("truck_mile", "truck_empty", "truck_dwell")); usd = lambda x: [round(v, 1) for v in x]
    spot = [c * crf(r, 25) / year for c, r in zip(low_high("long_stand_cost"), low_high("borrow_rate"))]; track = [c * 1e6 * DOOR_FT * (n10 / 2) / 5280 * crf(r, 40) / year for c, r in zip(SPUR, low_high("borrow_rate"))]; truck = [far / (1 - e) * m + d for m, e, d in zip(TM, TE, TD)]
    Q["Morrow, ten factories: dollars a box"] = q = dict(boxes_a_day=round(day, 1), ports_at_the_doors=dict(spots=gate, a_box=usd([gate * a + b for a, b in zip(spot, track)])), swap_yard=dict(spots=yard, spots_a_box=usd([yard * a for a in spot]), yard_truck_a_box=usd(truck), a_box=usd([yard * a + b for a, b in zip(spot, truck)])), doors_win_if_a_yard_truck_trip_costs_more_than=round(gate * spot[1] + track[1] - yard * spot[1], 1), guesses="half an hour's stay in a swap yard, half a mile inside the park, $60 of waiting at docks a trip (0 to 120)"); print("  dollars a box:", q)
    json.dump(R, open(os.path.join(ME, "factories.json"), "w", encoding="utf-8", newline="\n"), indent=1); print("all done")
