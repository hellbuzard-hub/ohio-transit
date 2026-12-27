"""Can the first line with its two branches move 10,000 boxes a day, and 15,000? The plan's own traffic program (work/traffic-final/day_own.c), one car at a time, on the plan's network (net.py): the first line on its final heights,
Cleveland to Toledo with ports at Elyria-Lorain, Sandusky-Norwalk and Clyde, and Jeffersonville to Dayton. No boxes on the state's own line to Mingo Junction: no bill of ours holds that track.
Our rule is 95% within an hour of plan even on the worst day, with the worst track shut for two hours, so smaller loads are run too.
Which boxes: the pattern of towns as before, without the towns that have no track and without boxes that would leave nothing over (the long way round, or a truck trip at Dayton or Toledo that eats the saving). Whirlpool's own boxes start and end at Clyde.
Then all but Whirlpool's are scaled up to 10,000 (or 15,000), so the first line gets MORE boxes than it had with the whole loop.
The branches' hills set the room between strings by the same stopping rule as the first line's (work/traffic-new/traffic_new.py, gap_ft).
Run: python3 work/lead/legs/branch_day.py 50     runs for 50 seconds, two simulated days at a time, and says what is left; when nothing is left it writes branch_day.json. Add a word to run only the sets with that word in their name."""
import contextlib, csv, io, json, os, sys
sys.dont_write_bytecode = True; HD = os.path.dirname(os.path.abspath(__file__)); FN = os.path.join(HD, "..", "..", "traffic-final"); sys.path[:0] = [HD, FN]
import net as X, day_runs as D
D.NETS = os.path.join(HD, "nets"); D.CACHE = os.path.join(HD, "plan_days.jsonl"); os.makedirs(D.NETS, exist_ok=True)
WHIRL = {"in": 98, "out": 120, "washers": 52}                                 # Whirlpool's boxes a day as the freight list counts them (work/lead/settle6/total.py): parts and motors in, other goods out, washers to Columbus
def hills():
    """seconds a string must keep behind the one ahead at the worst spot of each branch track, both ways, and where that spot is"""
    import numpy as np; sys.path.insert(0, os.path.join(HD, "..", "..", "traffic-new"))
    with contextlib.redirect_stdout(io.StringIO()): import traffic_new as T
    rows = list(csv.DictReader(open(os.path.join(HD, "..", "..", "route-branches", "profile_branches.csv"), encoding="utf-8"))); own = [float(r["grade_pct"]) / 100 for r in csv.DictReader(open(os.path.join(FN, "own_grade.csv"), encoding="utf-8"))]; G = {b: [float(r["grade_pct"]) / 100 for r in rows if r["branch"] == b] for b in ("Cleveland to Toledo", "Jeffersonville to Dayton")}      # a slope every 0.05 mile; up is plus, away from the first line
    a = int(round((41.6 - X.SHARED) * 10)); lead = [-s for s in own[a:416] for _ in (0, 1)][::-1]; G["Jeffersonville to Dayton"] = lead + G["Jeffersonville to Dayton"]                              # the stretch it shares with the first line, from the Jeffersonville port backwards
    G["Cleveland to Toledo"] = [s for s in own[-int(round(X.TAIL_MI * 10)):] for _ in (0, 1)] + G["Cleveland to Toledo"]                                   # and the last 7.6 miles of I-71, from Cleveland's yard to the Turnpike
    out = {}
    for b, S in G.items():
        S = np.array(S); n = len(S); at = np.arange(n) * 264.0; cum = 0.0
        for x, y, m in [q for q in X.STEPS if (q[1] == "Dayton") == (b == "Jeffersonville to Dayton")]:
            for way, nm in ((1, f"{x} > {y}"), (-1, f"{y} > {x}")):
                gap = T.gap_ft(45, lambda z: way * S[np.clip(((at + way * z) / 264).astype(int), 0, n - 1)], n) / 66; I = np.flatnonzero((at >= cum * 5280) & (at <= (cum + m) * 5280)); j = I[gap[I].argmax()]; mi = at[j] / 5280
                out[nm] = dict(gap_s=round(float(gap[j]), 2), at=round(float(mi - cum if way == 1 else cum + m - mi), 2), nose_to_nose_s_for_ten=round(float(gap[j]) + 10 * 43.67 / 66, 1))
            cum += m
    return out
HF = os.path.join(D.NETS, "hills.json")
NEW = "anew" in sys.argv                                                     # rebuild the network files after a change of the plan
if NEW or not os.path.exists(HF): json.dump(hills(), open(HF, "w", encoding="utf-8", newline="\n"), indent=1)
HILL = json.load(open(HF, encoding="utf-8")); assert max(q["nose_to_nose_s_for_ten"] for q in HILL.values()) <= 60, "a slow spot is needed"       # over 60 seconds the first line's rule asks for 30 mph there
def build(src, dst, total):
    """the plan's network file: the first line's own stops, tracks and hills as they are, the five new ports, the boxes"""
    sys.path.insert(0, os.path.join(HD, "..", "settle6"))
    with contextlib.redirect_stdout(io.StringIO()): from flows import earns, np
    L = [l.split() for l in open(os.path.join(FN, "nets", src + ".net"), encoding="utf-8")]; H = [r for r in L if r[0] == "H"]; name = [" ".join(r[4:]) for r in H]; legs = [r for r in L if r[0] == "L"]
    for r in legs:                                                       # Cleveland's yard stands 7.6 miles before the Turnpike (net.py)
        t = {name[int(r[1])], name[int(r[2])]}
        if t == {"North end", "Lodi and Seville"}: r[3] = str(float(r[3]) - X.TAIL_MI)
        if t == {"North end", "Cleveland"}: r[4] = str(round(float(r[4]) + X.TAIL_MI, 1))
    for r in (r for r in L if r[0] == "G"):                              # the tight spot between the yard and Lodi, counted from the yard
        a, b = (name[int(v)] for v in legs[int(r[1])][1:3])
        if {a, b} == {"North end", "Lodi and Seville"} and (a if r[2] == "0" else b) == "North end": r[4] = str(round(float(r[4]) - X.TAIL_MI, 2)); assert float(r[4]) > 0
    yard = next(q for q in json.load(open(os.path.join(HD, "..", "north_yard", "yards_check.json"), encoding="utf-8")) if q["yard"] == "North end")["lon_lat"]
    for r, n in zip(H, name):
        if n == "North end": r[1], r[2] = str(yard[0]), str(yard[1])
    first = [i for i, r in enumerate(legs) if X.piece(int(r[1]), int(r[2])) == "first line"]
    on = [n for n in name if n in X.FIRST_TOWNS] + [b for _, b, _ in X.STEPS]; new = {n: i for i, n in enumerate(on)}; pos = {n: r[1:4] for n, r in zip(name, H)}; pos.update({n: [f"{X.PORT[n][0]}", f"{X.PORT[n][1]}", "0"] for n in X.PORT}); lost = [n for n in name if n not in new]; d = X.ways()
    out = [" ".join(["H", *pos[n], n]) for n in on] + [" ".join(["L", str(new[name[int(legs[i][1])]]), str(new[name[int(legs[i][2])]]), *legs[i][3:]]) for i in first] + [f"L {new[a]} {new[b]} {m} 0.0 0 0" for a, b, m in X.STEPS]
    pays = lambda a, b, long=False: float(np.median(earns(d[X.ix[a], X.ix[b]], X.road(a, b), "ordinary", long, X.trucks(a, b)))) > 0; F, dropped, was = [], 0.0, 0.0
    for r in (r for r in L if r[0] == "F"):
        a, b, v = name[int(r[1])], name[int(r[2])], float(r[3]); was += v
        if a in new and b in new and pays(a, b): F.append((a, b, v, r[4:]))
        else: dropped += v
    P = {k[1]: v for k, v in X.pattern("Clyde").items() if k[1] in new and pays(*k, True)}; s = sum(P.values()); W = [("Clyde", t, WHIRL["out"] * v / s) for t, v in P.items()] + [(t, "Clyde", WHIRL["in"] * v / s) for t, v in P.items()] + [("Clyde", "Columbus South", float(WHIRL["washers"]))]; k = (total - sum(v for *_, v in W)) / sum(f[2] for f in F)
    out += [f"F {new[a]} {new[b]} {v * k} " + " ".join(q) for a, b, v, q in F] + [f"F {new[a]} {new[b]} {v} 0 2 2 0" for a, b, v in W]; at = {o: n for n, o in enumerate(first)}; out += [" ".join(["G", str(at[int(r[1])]), *r[2:]]) for r in L if r[0] == "G"]
    for i, (a, b, _) in enumerate(X.STEPS): out += [f"G {len(first) + i} {w} {HILL[q]['gap_s']} {HILL[q]['at']} 45.00 0" for w, q in ((0, f"{a} > {b}"), (1, f"{b} > {a}"))]
    open(os.path.join(D.NETS, dst + ".net"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n"); T = [(a, b, v * k) for a, b, v, _ in F] + W; tot = sum(v for *_, v in T); mi = lambda f: sum(v * f(a, b) for a, b, v in T); dd = lambda a, b: d[X.ix[a], X.ix[b]]; END = {name[i]: float(r[4]) for r in legs if float(r[4]) > 0 for i in (int(r[1]), int(r[2])) if name[i] in ("Cleveland", "Cincinnati")}; link = lambda a, b: END.get(a, 0) + END.get(b, 0)      # past the line's last ports, on roads that are there: 12.0 miles at Cleveland, 11.9 at Cincinnati. As before, an average trip on our line is counted without them
    return dict(towns_without_track=lost, share_of_the_old_pattern_that_rides=round(1 - dropped / was, 3), scaled_up_by=round(k, 3), boxes=round(tot, 1), line_mi=round((mi(dd) - mi(link)) / tot, 2), link_mi=round(mi(link) / tot, 2), road_mi=round(mi(X.road) / tot, 2), on_the_first_line=round((mi(X.on_first) - mi(link)) / (mi(dd) - mi(link)), 4), truck_trips_a_box=round(mi(X.trucks) / tot, 4), boxes_with_an_end_in={t: round(sum(v for a, b, v in T if t in (a, b)), 1) for t in (*(b for _, b, _ in X.STEPS), "Cleveland", "Cincinnati")})
SIZES = (5000, 6000, 7000, 8000, 10000, 15000); INFO = {}
for n in SIZES:
    f = os.path.join(D.NETS, f"plan_{n}.json")
    if NEW or not os.path.exists(f): json.dump(build("own_15000" if n == 15000 else "own_10000", f"plan_{n}", n), open(f, "w", encoding="utf-8", newline="\n"), indent=1)
    INFO[n] = json.load(open(f, encoding="utf-8"))
_read = D.read
def read(net):
    """here every track of our own is shut in turn, the branches too"""
    if net not in D.NET: _read(net); b = open(os.path.join(D.NETS, net + ".net"), encoding="utf-8").read().split("\n"); hub = D.NET[net][2]; legs = [l.split() for l in b if l[:1] == "L"]; D.NET[net] = (D.NET[net][0], [(i, hub[int(l[1])], hub[int(l[2])]) for i, l in enumerate(legs) if float(l[3]) > 0], hub)
    return D.NET[net]
D.read = read
S = {}; RULE = lambda r: dict(D.BUSY, rush=r); OUT_OF_RUSH = lambda r: round(.33 * (1 - r), 3)      # groups of 20 minutes in the morning rush and when a track is shut. rush=.7 moves 9.9% of the boxes out of the rush, as in the plan with the loop; .6 moves 13.2%, .5 moves 16.5%
CAR = {5000: 2400, 6000: 2800, 7000: 3300, 8000: 3900, 10000: 4300, 15000: 6600}      # the first round, with 9.9% of the boxes out of the rush
FLEET = {5000: 2000, 6000: 2300, 7000: 2700, 8000: 3100, 10000: 3900, 15000: 6600}      # the plan's working cars, with 16.5% out of the rush: fewer than in the first round, and no day under 95% except at 15,000
HOURS = (10, 8, 9, 11, 12, 13)
def add(n, cars, r, at, long=False): S[f"{n:,} a day, {cars:,} cars, {OUT_OF_RUSH(r):.1%} out of the rush, shut at {at}"] = (f"plan_{n}", cars, RULE(r), long, at)
for n in SIZES: add(n, CAR[n], .7, 10, n in (5000, 10000))                     # at 5,000 and 10,000 also both tracks shut for 14.5 hours from 8
for at in HOURS[1:]: add(10000, 4300, .7, at)
for c in (3700, 3900, 4100): add(10000, c, .7, 10)                             # would fewer cars do?
add(15000, 6600, .5, 10)
# added when 10,000 a day fell just under the rule: what does pass?
add(10000, 4300, .5, 10, True); add(10000, 4300, .6, 10); add(10000, 4300, .6, 11)
for c in (3900, 4100, 4500): add(10000, c, .5, 10)
for at in HOURS[1:]: add(10000, 4300, .5, at)
for at in HOURS[1:]: add(7000, 3300, .7, at)
# with 16.5% out of the rush the fleet no longer decides the worst day: how few cars will do?
for c in (3700, 3500): add(10000, c, .5, 10)
for at in HOURS[1:]: add(10000, 3900, .5, at)
S["10,000 a day, 3,900 cars, 16.5% out of the rush, shut at 10"] = ("plan_10000", 3900, RULE(.5), True, 10)                    # and both tracks shut for 14.5 hours
S["10,000 a day, 3,900 cars, 9.9% out of the rush, shut at 10"] = ("plan_10000", 3900, RULE(.7), True, 10)
for n in (5000, 6000, 7000, 8000): add(n, FLEET[n], .5, 10)
add(15000, 6600, .3, 10)                                                      # 23.1% out of the rush: what 15,000 a day would take
def wet():
    """how much longer a mile takes on wet rail: the first line's own answer (work/traffic-final/rules.py), and the same sum on the branches' own heights"""
    import numpy as np; sys.path.insert(0, FN)
    with contextlib.redirect_stdout(io.StringIO()): import rules as RU
    rows = list(csv.DictReader(open(os.path.join(HD, "..", "..", "route-branches", "profile_branches.csv"), encoding="utf-8"))); out = {"first line": json.load(open(os.path.join(FN, "rules.json"), encoding="utf-8"))["wet"]["new_factor"]}
    for b in ("Cleveland to Toledo", "Jeffersonville to Dayton"): s = np.array([float(r["grade_pct"]) / 100 for r in rows if r["branch"] == b]); s = s[:len(s) // 2 * 2].reshape(-1, 2).mean(1); s = np.concatenate(([float(r["grade_pct"]) / 100 for r in csv.DictReader(open(os.path.join(FN, "own_grade.csv"), encoding="utf-8"))][-int(round(X.TAIL_MI * 10)):], s)) if b == "Cleveland to Toledo" else s; w = RU.wet_minutes(s); out[b] = round(1 + (w["north"] + w["south"]) / 2 / (len(s) / 10 / 45 * 60), 4)      # a slope every 0.05 mile, two by two
    return out
WF = os.path.join(D.NETS, "wet.json")
if NEW or not os.path.exists(WF): json.dump(wet(), open(WF, "w", encoding="utf-8", newline="\n"), indent=1)
WET = json.load(open(WF, encoding="utf-8"))
def wet_net(name):
    out, slow, hub = [], [], []
    for p in (l.split() for l in open(os.path.join(D.NETS, name + ".net"), encoding="utf-8")):
        if p and p[0] == "H": hub.append(" ".join(p[4:]))
        if p and p[0] == "L": slow.append(WET["first line"] if p[6] == "1" else WET["Jeffersonville to Dayton"] if "Dayton" in (hub[int(p[1])], hub[int(p[2])]) else WET["Cleveland to Toledo"]); p[3] = str(float(p[3]) * slow[-1])
        elif p and p[0] == "G": p[4] = str(float(p[4]) * slow[int(p[1])])
        out.append(" ".join(p))
    open(os.path.join(D.NETS, name + "_wet.net"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
if NEW or not os.path.exists(os.path.join(D.NETS, "plan_10000_wet.net")): wet_net("plan_10000")
for at in (8, 10): S[f"wet rail, 10,000 a day, 3,900 cars, 16.5% out of the rush, shut at {at}"] = ("plan_10000_wet", 3900, RULE(.5), False, at)
NOBODY = "no box moved, ordinary days only"                                    # how many loading stands the ports need if no shipper agrees to wait: that is what the bill pays for, as before
for n in SIZES: S[f"{n:,} a day, {FLEET[n]:,} cars, {NOBODY}"] = (f"plan_{n}", FLEET[n], RULE(1), False, 10)
D.SETS.clear(); D.SETS.update(S); _jobs, _sum = D.jobs, D.summary
def days(n): D.DAYS = range(11, 35) if "10,000 a day" in n else range(11, 23)      # 24 random days for 10,000 a day, as in work/traffic-final; 12 for the other sizes
def jobs(n): days(n); return _jobs(n)[:len(D.DAYS)] if NOBODY in n else _jobs(n)
def summary(n):
    days(n)
    if NOBODY not in n: return _sum(n)
    o = [D.HAVE[D.key(*j)] for j in jobs(n)]; m = lambda k: sum(q[k] for q in o) / len(o); return dict(cars=S[n][1], ordinary=round(m("w"), 4), min_a_box=round(60 * m("h"), 1), empty_miles_for_each_full_mile=round(m("empty"), 3), stands=round(m("stands") / .85))
def load_file(runs):
    """what the money scripts need to know about the plan at each volume: plan_load.json. Cars owned: the working ones and 10% in the shop (guess). Stands: with no box moved out of the rush"""
    q = {}
    for n in SIZES:
        a = next(v for k, v in runs.items() if k.startswith(f"{n:,} a day, {FLEET[n]:,} cars, {NOBODY}")); i = INFO[n]
        q[str(n)] = dict(working=FLEET[n], owned=round(FLEET[n] / .9), stands=a["stands"], empty=a["empty_miles_for_each_full_mile"], line_mi=i["line_mi"], link_mi=i["link_mi"], road_mi=i["road_mi"], on_the_first_line=i["on_the_first_line"], truck_trips_a_box=i["truck_trips_a_box"], city_ends_a_box=round(sum(i["boxes_with_an_end_in"][c] for c in ("Cleveland", "Cincinnati")) / i["boxes"], 4), cleveland_ends_a_box=round(i["boxes_with_an_end_in"]["Cleveland"] / i["boxes"], 4))
    json.dump(q, open(os.path.join(HD, "plan_load.json"), "w", encoding="utf-8", newline="\n"), indent=1); print("plan_load.json:", json.dumps(q["10000"]))
if __name__ == "__main__":
    want = sys.argv[2] if len(sys.argv) > 2 else ""; names = sorted((n for n in S if want in n), key=lambda n: NOBODY not in n); D.load(); left = D.work([j for n in names for j in jobs(n)], float(sys.argv[1]) if len(sys.argv) > 1 else 50); out = {}
    for n in S:
        if all(D.key(*j) in D.HAVE for j in jobs(n)) and NOBODY in n: q = out[n] = summary(n); print(f"{n}: {q}")
        elif all(D.key(*j) in D.HAVE for j in jobs(n)): q = out[n] = summary(n); long = q.get("both_tracks_14_5_h"); print(f"{n}: ordinary {q['ordinary']:.2%}, a track shut 2 h {q['shut_average']:.2%} on average, worst day {q['worst_day']:.2%} on {q['worst_day_on']}, {q['days_under_95']} of {q['days']} days under 95%; busiest {q['busiest_track']} {q['room_used_in_its_busiest_hour']:.0%} of its room; {q['min_a_box']} min a box; empty {q['empty_miles_for_each_full_mile']}; stands {q['stands']}; longest junction wait {q['longest_wait_at_a_junction_min']} min" + (f"; both tracks shut 14.5 h: {long['average']:.1%} at {long['worst_place']}, {long['best_place']:.1%} at the best place" if long else ""))
    if all(any(k.startswith(f"{n:,} a day, {FLEET[n]:,} cars, {NOBODY}") for k in out) for n in SIZES): load_file(out)
    print(f"{left} simulated days left" + (f" with '{want}'" if want else "") + f", {sum(D.key(*j) not in D.HAVE for n in S for j in jobs(n))} in all")
    if not left and not want: json.dump(dict(network=INFO, hills=HILL, runs=out), open(os.path.join(HD, "branch_day.json"), "w", encoding="utf-8", newline="\n"), indent=1)
