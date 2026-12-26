"""The day tests on the new line, the same way as the lead's: work/lead/worries/robust.py (24 days, every first-line track shut 2 hours in turn, both ways), work/lead/day/long_block.py
(both tracks shut 14.5 hours, 8 days at each place) and work/lead/worries/rush15.py (15,000 a day). The simulator is the lead's own, work/lead/day/day.js, only read.
Run: python3 work/traffic-own/day_runs.py 60     runs for 60 seconds, two simulated days at a time, and says what is left. Say it again until nothing is left (about 25 minutes in all).
Every answer is kept in cache.jsonl, so nothing is run twice; a changed network counts as new. When all is done it writes day_runs.json."""
import hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
ME = os.path.dirname(os.path.abspath(__file__)); DAY = os.path.join(ME, "..", "lead", "day"); NETS = os.path.join(ME, "nets"); CACHE = os.path.join(ME, "cache.jsonl")
DAYS, LONG = range(11, 35), range(11, 19)                                  # the same random days as robust.py and long_block.py
RULES, TEN, TEN_SORTED, FIFTEEN = dict(slot=20, byexit=1), dict(slot=10), dict(slot=10, byexit=1), dict(slot=15, byexit=1)
CARS = {"10,000": 3900, "15,000": 6600}                                    # working cars, as on the sheet

SETS = {}                                                                 # name: (network, cars, settings, also the 14.5 hour block?, the hour a track shuts)
def add(name, net, cars, long=False, at=8, **k): SETS[name] = (net, cars, k, long, at)      # at: the hour a track shuts
X = {v: v.replace(",", "") for v in CARS}
for v in CARS:                                                             # both lines, dry and wet, with and without 3.3% of boxes moved out of the rush
    for r in (.9, 1):
        for line in ("own", "old"): add(f"{line}, {v}, rush {r}", f"{line}_{X[v]}", CARS[v], True, rush=r, **RULES)
        for line in ("own", "old") if v == "10,000" or r < 1 else ("own",): add(f"{line}, {v}, rush {r}, wet", f"{line}_{X[v]}_wet", CARS[v], rush=r, **RULES)
for r in (1, .9):                                                          # 10,000 a day with the factories part of it
    add(f"factories, 10,000, rush {r}", "own_10000_factories", 3900, True, rush=r, **RULES); add(f"factories, 10,000, rush {r}, wet", "own_10000_factories_wet", 3900, rush=r, **RULES)
# is the 20-minute rule still needed? badslot: groups leave every 10 minutes, and every 20 only from the minute a track is shut until 4 hours after it opens again
for r in (1, .9): add(f"own, 10,000, rush {r}, groups of 10 min", "own_10000", 3900, rush=r, **TEN_SORTED); add(f"own, 10,000, rush {r}, groups of 15 min", "own_10000", 3900, rush=r, **FIFTEEN); add(f"own, 10,000, rush {r}, groups of 10 min, 20 when a track is shut", "own_10000", 3900, rush=r, badslot=20, **TEN_SORTED)
add("own, 10,000, rush 1, groups of 10 min, not sorted", "own_10000", 3900, rush=1, **TEN)
for line in ("own", "old"): add(f"{line}, 15,000, rush 0.7", f"{line}_15000", CARS["15,000"], rush=.7, **RULES)         # one box in ten out of the rush, as the sheet has it for 15,000 a day
add("own, 15,000, rush 1, groups of 10 min", "own_15000", CARS["15,000"], rush=1, **TEN_SORTED); add("own, 15,000, rush 0.7, groups of 10 min, 20 when a track is shut", "own_15000", CARS["15,000"], rush=.7, badslot=20, **TEN_SORTED)
add("own, 15,000, rush 0.8", "own_15000", CARS["15,000"], rush=.8, **RULES)
# is 8 in the morning really the worst time to lose a track? Every hour from 8 to 1 pm, and how much must leave the rush to pass at all of them
for at in (6, 9, 10, 11, 12, 13, 15): add(f"own, 10,000, rush 0.9, shut at {at}", "own_10000", 3900, at=at, rush=.9, **RULES)
add("old, 10,000, rush 0.9, shut at 10", "old_10000", 3900, at=10, rush=.9, **RULES)
for r in (.8, .7):
    for at in (8, 9, 10, 11, 12) + ((13,) if r == .7 else ()): add(f"own, 10,000, rush {r}, shut at {at}", "own_10000", 3900, at=at, rush=r, **RULES)
for r in (.6, .5): add(f"own, 15,000, rush {r}, shut at 10", "own_15000", CARS["15,000"], at=10, rush=r, **RULES)
for at in (10, 12): add(f"own, 15,000, rush 0.7, shut at {at}", "own_15000", CARS["15,000"], at=at, rush=.7, **RULES)
add("factories, 10,000, rush 0.9, shut at 10", "own_10000_factories", 3900, at=10, rush=.9, **RULES)
# the rule only where it earns its keep: every 20 minutes from 6 to 11 in the morning and while a track is shut, every 10 at all other times
BUSY = dict(badslot=20, busyfrom=6, busyto=11, **TEN_SORTED); MORNING = "groups of 20 min in the morning rush and when a track is shut, else 10"
for at in (8, 10, 12, 13): add(f"own, 10,000, rush 0.9, {MORNING}, shut at {at}", "own_10000", 3900, at=at, rush=.9, **BUSY)
for at in (8, 9, 10, 11, 12, 13): add(f"own, 10,000, rush 0.7, {MORNING}, shut at {at}", "own_10000", 3900, long=at == 8, at=at, rush=.7, **BUSY)      # both changes together
for at in (8, 10): add(f"own, 10,000, rush 0.7, wet, {MORNING}, shut at {at}", "own_10000_wet", 3900, at=at, rush=.7, **BUSY); add(f"new factory freight, 10,000, rush 0.7, {MORNING}, shut at {at}", "own_10000_newfreight", 3900, at=at, rush=.7, **BUSY); add(f"factories, 10,000, rush 0.7, {MORNING}, shut at {at}", "own_10000_factories", 3900, at=at, rush=.7, **BUSY)
add(f"own, 10,000, rush 1, {MORNING}, shut at 8", "own_10000", 3900, rush=1, **BUSY); add(f"own, 15,000, rush 0.7, {MORNING}, shut at 8", "own_15000", CARS["15,000"], rush=.7, **BUSY)

NET = {}
def read(net):
    """a network's fingerprint and its first-line tracks: (number, from, to)"""
    if net not in NET:
        b = open(os.path.join(NETS, net + ".net"), "rb").read(); L = b.decode("utf-8").split("\n"); hub = [" ".join(l.split()[4:]) for l in L if l[:1] == "H"]; legs = [l.split() for l in L if l[:1] == "L"]
        NET[net] = (hashlib.sha1(b).hexdigest()[:8], [(i, hub[int(l[1])], hub[int(l[2])]) for i, l in enumerate(legs) if l[6] == "1" and float(l[3]) > 0], hub)
    return NET[net]
def key(net, k): return f"{net}:{read(net)[0]}|" + "|".join(f"{a}={k[a]}" for a in sorted(k))
def sims(js):
    """these simulated days, one after the other in one Node process (many.js: Node takes as long to start as one day takes to run; the answers are the same). An ordinary day keeps its stops and tracks too, a day with a track shut only its two totals"""
    out = [None] * len(js)
    for own in (False, True):                                             # day_own.c is day.c with one switch more (bigger groups only at some hours) and room for a junction with eight or ten doors
        ix = [i for i, (net, k) in enumerate(js) if ("badslot" in k or "gate" in net) == own]
        if not ix: continue
        p = subprocess.run(["node", "--expose-gc", "many.js", *((".", "day_own.js") if own else (DAY, "day.js"))], capture_output=True, text=True, cwd=ME, input=json.dumps([[f"net={os.path.relpath(NETS, ME if own else DAY).replace(os.sep, '/')}/{js[i][0]}.net", "days=1"] + [f"{a}={b}" for a, b in js[i][1].items()] for i in ix])); L = p.stdout.split("\n")[:-1]
        if p.returncode or len(L) != len(ix): raise RuntimeError(p.stderr[:300])
        for i, l in zip(ix, L):
            r = json.loads(l); q = out[i] = dict(w=r["within_hour"], h=r["hours"])
            if "blockh" not in js[i][1]: q.update(string=r["string"], empty=r["empty"], stands=r["stands_by_hub"], moving=r["peak_moving"], cls=r["cls"], hubs={h["name"]: [h["stands"], h["wait"], h["longest"], round(h["slides_h"])] for h in r["hubs"]}, legs={f"{l['from']} > {l['to']}": [l["room_h"], l["hill_wait"], l["hill_longest"], round(l["cars"])] for l in r["legs"]})
    return out
sim = lambda net, k: sims([(net, k)])[0]
HAVE = {}
def load():
    if os.path.exists(CACHE):
        for l in open(CACHE, encoding="utf-8"):
            try: q = json.loads(l); HAVE[q["k"]] = q["v"]
            except ValueError: pass                                       # a line cut off when a piece was stopped
def jobs(name):
    net, cars, k, long, at = SETS[name]; b = dict(k, fleet=cars); out = [(net, dict(b, seed=s)) for s in DAYS]; T = [i for i, _, _ in read(net)[1]]
    out += [(net, dict(b, seed=s, blockh=2, blockat=at, blockleg=i, blockdir=d)) for i in T for d in (0, 1) for s in DAYS]
    return out + ([(net, dict(b, seed=s, blockh=14.5, blockat=8, blockleg=i, blockdir=2)) for i in T for s in LONG] if long else [])
def work(todo, seconds, each=12):
    """as many as fit in the time, two programs at a time; returns how many are left. Only one of these may run at once: the laptop is small"""
    t0 = time.time(); todo = [j for j in todo if key(*j) not in HAVE]; n = 0; lock = os.path.join(ME, "running.lock")
    if not todo or seconds <= 0: return len(todo)
    if os.path.exists(lock) and time.time() - os.path.getmtime(lock) < 120: raise SystemExit("another round is still running, wait for it")
    try:
        with ThreadPoolExecutor(2) as ex, open(CACHE, "a", encoding="utf-8", newline="\n") as f:
            while n < len(todo) and time.time() - t0 < seconds:
                open(lock, "w").close(); part = [todo[n + i * each:n + (i + 1) * each] for i in range(4)]
                for js, qs in zip(part, ex.map(sims, part)):
                    for j, q in zip(js, qs): HAVE[key(*j)] = q; f.write(json.dumps(dict(k=key(*j), v=q)) + "\n")
                n += sum(map(len, part)); f.flush()
    finally:
        if os.path.exists(lock): os.remove(lock)
    return len(todo) - n
mean = lambda v: sum(v) / len(v)
def summary(name):
    """robust.py's and long_block.py's numbers for one set"""
    net, cars, k, long, at = SETS[name]; b = dict(k, fleet=cars); T = read(net)[1]; get = lambda **q: HAVE[key(net, dict(b, **q))]; o = [get(seed=s) for s in DAYS]; shut = {}
    for i, x, y in T:
        for d in (0, 1): shut[f"{x} > {y}" if d == 0 else f"{y} > {x}"] = [get(seed=s, blockh=2, blockat=at, blockleg=i, blockdir=d)["w"] for s in DAYS]
    w = min(shut, key=lambda t: mean(shut[t])); u = min(shut, key=lambda t: min(shut[t])); busy = {t: mean([q["legs"][t][0] for q in o]) for t in o[0]["legs"]}; top = max(busy, key=busy.get)
    R = dict(cars=cars, ordinary=round(mean([q["w"] for q in o]), 4), ordinary_worst=round(min(q["w"] for q in o), 4), min_a_box=round(60 * mean([q["h"] for q in o]), 1), string=round(mean([q["string"] for q in o]), 2), empty_miles_for_each_full_mile=round(mean([q["empty"] for q in o]), 3), junction_wait_at_rickenbacker_min=round(mean([q["hubs"]["Columbus South"][1] for q in o]), 2), worst_track=w, shut_average=round(mean(shut[w]), 4), worst_day=round(min(shut[u]), 4), worst_day_on=u, days_under_95=sum(x < .95 for v in shut.values() for x in v), days=sum(map(len, shut.values())),
             busiest_track=top, room_used_in_its_busiest_hour=round(busy[top], 3), longest_wait_before_a_hill_min=round(max(v[2] for q in o for v in q["legs"].values()), 1), longest_wait_at_a_junction_min=round(max(v[2] for q in o for v in q["hubs"].values()), 1), stands=round(mean([q["stands"] for q in o]) / .85), by_track={t: [round(mean(v), 4), round(min(v), 4)] for t, v in shut.items()})
    if len(o[0]["cls"]) > 5 and o[0]["cls"][5][0]: R["factory_boxes_on_time"], R["other_boxes_on_time"] = (round(sum(q["cls"][c][1] for q in o for c in cs) / sum(q["cls"][c][0] for q in o for c in cs), 4) for cs in ((5,), range(5)))
    if long:
        z = {f"{x} to {y}": [get(seed=s, blockh=14.5, blockat=8, blockleg=i, blockdir=2)["w"] for s in LONG] for i, x, y in T}; a = min(z, key=lambda t: mean(z[t])); R["both_tracks_14_5_h"] = dict(worst_place=a, average=round(mean(z[a]), 4), worst_day=round(min(z[a]), 4), best_place=round(max(map(mean, z.values())), 4), by_place={t: round(mean(v), 4) for t, v in z.items()})
    return R
def say(n, r):
    l = r.get("both_tracks_14_5_h"); print(f"{n:52s} {r['ordinary']:6.2%} {r['ordinary_worst']:6.2%} {r['min_a_box']:6.1f} min | shut 2 h: {r['shut_average']:6.2%} ({r['worst_track']}), worst day {r['worst_day']:6.2%}, under 95%: {r['days_under_95']:3d} of {r['days']} | room {r['room_used_in_its_busiest_hour']:4.0%} {r['busiest_track'][:26]:26s}" + (f" | both 14.5 h {l['average']:5.1%} ({l['worst_day']:5.1%}) {l['worst_place']}" if l else ""))
if __name__ == "__main__":
    load(); names = [n for n in SETS if len(sys.argv) < 3 or sys.argv[2] in n]; left = work([j for n in names for j in jobs(n)], float(sys.argv[1]) if len(sys.argv) > 1 else 60); done = {}
    for n in names:
        if all(key(*j) in HAVE for j in jobs(n)): done[n] = summary(n); say(n, done[n])
    print(f"{left} simulated days left" if left else "all done")
    if not left and len(names) == len(SETS): json.dump(done, open(os.path.join(ME, "day_runs.json"), "w", encoding="utf-8", newline="\n"), indent=1)
