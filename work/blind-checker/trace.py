#!/usr/bin/env python3
"""After the freeze: every gap over 5%, traced by running the sum. Reads answers.json (frozen) and the lead's files.
Writes trace.json here. The lead's money model runs from memory; its own output files go to a temp folder, not to theirs."""
import contextlib, hashlib, io, json, math, os, sys, tempfile
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); ROOT = os.path.dirname(W)
body = open(os.path.join(HERE, "answers.json"), encoding="utf-8", newline="").read()
assert hashlib.sha256(body.encode()).hexdigest() == open(os.path.join(HERE, "answers.sha256")).read().strip(), "answers.json changed"
A = json.loads(body)["answers"]; OUT = {}
def say(k, v): OUT[k] = v; print(f"  {k}: {v if isinstance(v, str) else json.dumps(v)}")
r1 = lambda z, n=1: round(float(z), n)
sys.path.insert(0, os.path.join(ROOT, "spec")); import check as ck
print("CAR AND POWER")
hold = 40284 * 59.5 / 2; tip = lambda cd, ft2, h: math.sqrt(hold / (.00256 * cd * (380 * 103 + ft2 * h)))
say("5 wind mph: mine; their 1.35 push factor; and their car side 153 sq ft at 42 in", [r1(tip(1.2, 65, 33)), r1(tip(1.35, 65, 33)), r1(tip(1.35, 43.67 * 3.5, 42))])
say("7 pull lb: hill and rolling; plus their gentle start 0.05 m/s2", [r1(98684 * .042), r1(98684 * .042 + 98684 * .45359 * .05 / 4.448)])
say("8 lock lb: no air drag; with air on three cars", [r1(3 * 98684 * .032), r1(A["8"]["value"])])
say("11 their kWh a mile, every car full: alone, string", [r1(ck.R["kwh_mi_solo"], 3), r1(ck.R["kwh_mi_swarm"], 3)])
def use(w, f): return (w * .003 + .5 * 1.225 * 8 * f * 20.1168 ** 2 / 4.448222) * 5280 / 2655224 / .9 + 5 / 45
say("11 mine for a full car, no battery loss: alone, string", [r1(use(98684, 1), 3), r1(use(98684, .604), 3)])
cm = 10000 * 135.1 * 1.082
say("12 MW whole line at 1.23 / 1.35 / 1.50 / 1.68 / 2.11 kWh a mile", [r1(cm * e / 24000) for e in (A["11b"]["value"], ck.R["kwh_mi_swarm"], 1.50, 1.68, 2.11)])
say("12 MW on I-71, same", [r1(.53 * cm * e / 24000) for e in (A["11b"]["value"], ck.R["kwh_mi_swarm"], 1.50, 1.68, 2.11)])
sh = lambda kw_draw: (kw_draw / .95) / (250 * .95 + kw_draw / .95) * 227
dr = ck.R["kwh_mi_swarm"] * 45
say("13 miles of strip, their way (250 kW into one car, plus its own draw), string: mild, coldest", [r1(sh(dr)), r1(sh(dr * 1.25))])
say("13 same, a full car alone: mild, coldest", [r1(sh(use(98684, 1) * 45)), r1(sh(use(98684, 1) * 45 * 1.25))])
say("15 cooling MW: 227 miles, 243 miles", [r1(2 * 1.75 * m * 1609.344 * 15 / 1e6, 2) for m in (227, 243)])

print("CARS AND STANDS")
prof = np.array([2.5 if h in (7, 8, 15, 16) else 14 / 20 for h in range(24)]); dep = np.repeat(prof, 60) * 10000 / 1440
roll = lambda x, T: np.convolve(np.tile(x, 3), np.ones(T), "full")[1440:2880]
L = json.load(open(os.path.join(W, "lead", "ten", "load.json")))["10000"]
say("16 cars working, their two short rushes, trips of 220 min, nobody waits, cars always in the right town", r1(roll(dep, 220).max(), 0))
say("16 their simulation: normal day, day with a track blocked 2 h, owned", [L["normal_day_fleet"], L["working"], L["owned"]])
tt = np.arange(60, 385); w = np.minimum((tt - 60) / 130, (385 - tt) / 195).clip(0); w /= w.sum()
arr = sum(wi * np.roll(dep, int(ti)) for wi, ti in zip(w, tt)); so, sd = np.roll(roll(dep, 120), -120), roll(arr, 120)
say("17 boxes standing at the busiest minute: sending end, far end, together; their count before spare", [r1(so.max(), 0), r1(sd.max(), 0), r1((so + sd).max(), 0), r1(L["stands"] * .85, 0)])
def pois_need(lam, miss=.05):
    p = c = math.exp(-lam); n = 0
    while 1 - c > miss: n += 1; p *= lam / n; c += p
    return n
say("17 stands if each port must cope alone 19 times in 20 at the rush, ports of 8 / 24 / 80 stands", [r1(L["stands"] * .85 * pois_need(s * .85) / (s * .85), 0) for s in (8, 24, 80)])
mu = 105200 / 32.174 / 2; k_pair = (17928 / (5280 / 3600)) ** 2 / mu
say("9 lock simulation at 1 mph: two full cars, full car joining nine; at 0.6 mph, worst case", [17928, 21552, 12063])
say("9 spring stiffness behind it, lb an inch for one lock, against what the simple sum assumes", [r1(2 * k_pair / 12, 0), r1(2 * 6598 / 6, 0)])
say("28 mill boxes a day: 30% and 300 days / 30% and 350 / 40% and 350 / 40% and 300", [r1(1e7 * s / 29.2 / d, 0) for s, d in ((.3, 300), (.3, 350), (.4, 350), (.4, 300))])

print("MONEY: the lead's own model, fixes in")
fx = json.load(open(os.path.join(W, "lead", "fix3", "fixes.json"))); s = open(os.path.join(W, "money-analyst", "costs.py"), encoding="utf-8").read()
def rep(a, b):
    global s
    assert a in s, a; s = s.replace(a, b)
tmp = tempfile.mkdtemp(); x = 188 * 100e3 / 695
rep('H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..")', f"H = {tmp!r}; W = {W!r}")
rep('ONCE, ONCE71 = B["once_musd"], B["once_I71_musd"]', f"ONCE, ONCE71 = [p+q for p,q in zip(B['once_musd'],{fx['fix_whole_musd']})], [p+q for p,q in zip(B['once_I71_musd'],{fx['fix_i71_musd']})]")
rep('"control_mile":  (20e3, 35e3, 80e3,', f'"control_mile":  ({20e3 + x * .6}, {35e3 + x}, {80e3 + x * 1.6},'); rep("(155e3 * mi", f"({155e3 + x} * mi")
rep('"car_with_engine": (250e3, 400e3, 700e3,', '"car_with_engine": (250500.0, 402000.0, 705000.0,')
g = {"__name__": "money"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, "costs.py", "exec"), g)
import shutil; shutil.rmtree(tmp, ignore_errors=True)
D, K, crf = g["D"], g["LIKE"], g["crf"]; one = lambda z: float(np.ravel(z)[0]); pc = lambda z: [round(float(v), 1) for v in np.percentile(z, (5, 50, 95))]
def look(P, name):
    b = g["swarm"](10000, P); t = g["truck"](121.7, P)["own"]; yard = b["ap"] + b["ends"] * P["leg_yard"]; plain = b["ap"] + b["ends"] * P["leg_plain"]; m = lambda z: r1(np.median(z))
    say(name, dict(truck=m(t), box=m(b["ap"]), box_all=m(b["b"]), door_yard=m(yard), cheaper_yard=m(100 * (1 - yard / t)), cheaper_plain=m(100 * (1 - plain / t)), saving_yard=r1(np.median(t) - np.median(yard)), line_paid=m(b["pay"]),
                   parts={n[:12]: m(z) for n, z in b["parts"].items()} | {"ports paid": m(b["ports"])}))
    return b, t, yard
look(K, "likely inputs"); look(D, "middle of the draws (what the sheet quotes)")
def payback(P, legs, like, cap_x=1.0):
    b = g["swarm"](10000, P, "I-71"); st = g["spread"]([g["vol"](10000)["station"] * k for k in (.35, 1, 2.2)], like) * 1e6 * 227 / 695
    once = g["spread"](g["ONCE71"], like) * 1e6 * cap_x; pw = g["spread"](g["POW71"], like) * 1e6 + st; c40 = crf(P["rate"], 40)
    fixed = (P["track_upkeep"] + P["control_mile"]) * 227 + P["power_upkeep"] * pw
    var = sum(z for n, z in b["parts"].items() if "upkeep" not in n) + b["ports"]
    gain = g["truck"](121.7, P)["own"] - var - (b["ends"] * P["leg_yard"] if legs else 0)
    full = gain - st * c40 / (6000 * 300); f = lambda n, d: np.where(d > 0, n / np.maximum(d, 1e-9) / 300, np.inf)
    return f(fixed + once * c40, full), f(fixed, gain)
for legs in (False, True):
    a, u = payback(K, legs, True); d, ud = payback(D, legs, False); tag = "swap yards" if legs else "port at both doors"
    say(f"23 I-71 boxes a day, {tag}: likely all-in, likely upkeep", [r1(one(a), 0), r1(one(u), 0)])
    say(f"23 same, draws 5% / middle / 95%; chance 5,300 is enough; chance 10,000 is", pc(d) + [r1((d <= 5300).mean(), 2), r1((d <= 10000).mean(), 2)])
say("23 with interest while building (3 years, half of it on average), swap yards, likely", r1(one(payback(K, True, True, 1.05 ** 1.5)[0]), 0))
for e in (.167, .25):
    P2 = dict(K, truck_empty=np.array([e])); D2 = dict(D, truck_empty=np.clip(D["truck_empty"] - .33 + e, .05, .9))
    b, t, y = (g["swarm"](10000, D2), g["truck"](121.7, D2)["own"], None); y = b["ap"] + b["ends"] * D2["leg_yard"]
    say(f"trucks {e:.1%} empty: cheaper with swap yards, likely and draws; chance of 25%; payback likely", [r1(100 * (1 - one(g["swarm"](10000, P2)["ap"] + g["swarm"](10000, P2)["ends"] * P2["leg_yard"]) / one(g["truck"](121.7, P2)["own"])))] + pc(100 * (1 - y / t)) + [r1((1 - y / t >= .25).mean(), 2), r1(one(payback(P2, True, True)[0]), 0)])

print("BATTERY, real strips, real road and the coldest day: a full car alone leaves each port, next three strips dead")
sys.path.insert(0, os.path.join(W, "lead", "power_route")); import common as c, power_sim as ps
air, road = ps.Air(ps.COLDEST), ps.road; S = [(float(q["from_mile"]), float(q["to_mile"])) for q in c.rows("strips.csv")]; best = {}
for car, si in ((31484, 1), (38000, 1), (38000, 2)):
    v = air.speeds[si]; kg = (67200 + car) * c.LB; kick = .5 * kg * v ** 2 / 3.6e6 / .9; rows = []
    for hub, m0 in c.HUBS.items():
        for way in (1, -1):
            ah = [q for q in S if q[1] > m0] if way > 0 else [q for q in S[::-1] if q[0] < m0]
            if len(ah) < 4: continue
            to = ah[3][0] if way > 0 else ah[3][1]; cells = np.arange(int(min(m0, to) * 10), int(max(m0, to) * 10)); e = 0
            for h in range(24):
                p = (kg * c.G * (air.roll[h, cells] + road.grade[cells] * way) + air.air[si, 0 if way > 0 else 1, h, cells]) * v / 1000
                p = np.where(p > 0, p / .9, p * .9) + 7; e = max(e, float((np.where(p > 0, p / .95, p * .95) * 160.9344 / v / 3600).sum()))
            rows.append((round((72 - kick - e) / 96, 3), f"{hub} {'north' if way > 0 else 'south'}", r1(abs(to - m0)), r1(e / abs(to - m0), 2)))
    rows.sort(); best[f"{car} lb car at {(50, 45, 35)[si]} mph"] = rows[:3]
for k_, v_ in best.items(): say("14 left (share), port, miles, kWh a mile: " + k_, v_)
json.dump(OUT, open(os.path.join(HERE, "trace.json"), "w"), indent=1)
lo_, hi_ = .10, .40
for _ in range(30):
    e = (lo_ + hi_) / 2; D2 = dict(D, truck_empty=np.clip(D["truck_empty"] - .33 + e, .02, .9)); b = g["swarm"](10000, D2)
    c_ = np.median(1 - (b["ap"] + b["ends"] * D2["leg_yard"]) / g["truck"](121.7, D2)["own"]); lo_, hi_ = (lo_, e) if c_ > .25 else (e, hi_)
say("trucks must run at least this share of miles empty for the 25% target to hold (middle of draws)", r1(e, 3))
json.dump(OUT, open(os.path.join(HERE, "trace.json"), "w"), indent=1)
