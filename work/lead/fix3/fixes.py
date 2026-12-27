"""Wave 3 fix round. What the fixes cost, what they do to the price of a box, 
rescue times with a rescue track every 10 miles, and the dates if everyone is behind it.  Run: python3 work/lead/fix3/fixes.py
Writes fixes.json and money.txt here. Nothing else is touched."""
import csv, json, os, re, sys, io, contextlib
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); ROOT = os.path.dirname(W)
J = lambda p: json.load(open(os.path.join(W, p), encoding="utf-8")); R = {}
sys.path.insert(0, os.path.join(W, "lead", "legs")); import plan as PL          # the plan since December 26, 2026: the first line and two branches
CARS, STRIPS, I71, ALL = PL.LOAD["10000"]["owned"], 43, PL.FIRST_MI, PL.WAS_MI                   # ALL: the old 695 miles, only because the rescue crews and the power stations were counted for them; both are used by the mile
MIDDLE = os.environ.get("ROUTE") == "middle"; TAG = "_middle" if MIDDLE else ""; RP = os.path.join(W, "lead", "route", "route.json")       # the first line on its own land, or, with ROUTE=middle, in the middle of I-71 as before December 25
PWR = lambda d: json.load(open(os.path.join(W, "lead", d, "numbers.json"), encoding="utf-8"))
WIRE = (0, 0, 0) if MIDDLE else tuple(PWR("power_own")["mix_musd"][k] - PWR("power_route")["mix_musd"][k] for k in ("low", "value", "high")); STRIPS = STRIPS if MIDDLE else PWR("power_own")["strips"]      # the new route's hills need more power strips
MOVE, PIECE = ((0, 0, 0), 0) if MIDDLE or not os.path.exists(RP) else (lambda r: (tuple(r["move_musd"]), r["first_piece_share"]))(json.load(open(RP, encoding="utf-8")))
GEN = ("https://www.portlandiaelectric.supply/blogs/news/100-kw-cummins-home-generator", "https://oneanddoneprep.com/?p=6127")

# ---------------------------------------------------------------- 1. what each fix costs, $ million (low, likely, high)
L = os.path.join(W, "line-engineer"); keep = os.getcwd(); os.chdir(L); sys.path.insert(0, L)
import costs as k                                                                     # the line engineer's own price sheet
def side(v, farm): return .5 * v["track"] * v["slab"] + 4 * k.V20 * v["rise_2010"] + (0 if farm else (2 * (2000 + 840) * 6 + 2000 * 12) * v["lane_shift"])
each = [tuple(x / 1e6 for x in k.three(lambda v, f=f: k.all_in(side(v, f), v))) for f in (False, True)]; os.chdir(keep)
mid, farm = each; n71m, n71f = 160.5 / 10 - 2, 66.5 / 10      # one every 10 miles; two are already at port exits
BASES = 695 / (2 * 50 * 20 / 60); base = (1, 2, 4)                             # rescue bases, one per 33 miles (work/break-railroad/upkeep.py); $ million each for a shed, two trucks and tools (guess)
mul = lambda t, n: tuple(x * n for x in t); add = lambda *t: tuple(map(sum, zip(*t)))
i71 = {"rescue tracks, one every 10 miles": (add(mul(mid, n71m), mul(farm, n71f)), "line engineer's prices; the railroad attack counted the highway part only"),
       "a 100 kW generator at each power strip": (mul((.045, .085, .110), STRIPS), "each $45,000 to $110,000 installed: " + " ; ".join(GEN)),
       "wall alarm on the farmland too": ((3.5, 7.0, 14.0), "work/break-safety/safety_sums.py, $5 to $20 a foot, guess"),
       "wheel shop: two wheel lathes, spare axles": ((4, 9, 18), "guess"), "two plow cars and two rerailing trucks": ((2, 4, 8), "guess"),
       "second motor and heater on each busy Columbus switch": ((1, 3, 6), "guess"), "wind gauges, dip checks, rail greasers": ((1, 2, 4), "guess"),
       "rescue bases, one every 33 miles": (mul(base, BASES * PL.TO_TURNPIKE / ALL), "$1 to $4 million each, guess")}
once71 = tuple(a - b for a, b in zip(add(*[v[0] for v in i71.values()]), PL.TAIL_MORE))      # the list above is for all the miles to the Turnpike; the last 7.6 are built with the branch to Toledo
whole = add(once71, PL.MORE_BR)                                                        # the branches' homes, side tracks, land extras, sheds, generators and alarm are priced in work/lead/legs/plan.py
sensors = (500, 2000, 5000); w71, wwhole = once71, whole
print("FIXES ON I-71 AND ITS FARMLAND, $ million")
for a, (b, why) in i71.items(): print(f"  {a:55s} {b[1]:7.1f}  ({b[0]:.1f} to {b[2]:.1f})   {why}")
print(f"  {'all of it':55s} {once71[1]:7.1f}  ({once71[0]:.1f} to {once71[2]:.1f})\n  the whole line, {PL.ALL_MI:.0f} miles, with what the branches need beyond track and cables: {whole[1]:.0f} ({whole[0]:.0f} to {whole[2]:.0f}); a rescue track costs ${mid[1]:.1f}M in the highway, ${farm[1]:.1f}M on farmland")
print(f"  heat and smoke sensors: {CARS*sensors[1]/1e6:.1f} ({CARS*sensors[0]/1e6:.1f} to {CARS*sensors[2]/1e6:.1f}), in the price of the car (guess)")
R["wave3_i71_musd"], R["wave3_whole_musd"], R["route_musd"], R["more_strips_musd"] = w71, wwhole, MOVE, WIRE; once71, whole = add(once71, MOVE, WIRE), add(whole, MOVE, WIRE)
R["fix_i71_musd"], R["fix_whole_musd"], R["sensors_musd"], R["rescue_each_musd"] = once71, whole, [CARS * s / 1e6 for s in sensors], mid
R["fix_parts_i71_musd"] = {a: b[0] for a, b in i71.items()}

# ---------------------------------------------------------------- 2. the money engineer's own model, run again with the fixes in it
src = open(os.path.join(W, "money-analyst", "costs.py"), encoding="utf-8").read(); RESCUE = 188; PAY = 100e3      # 188 rescue jobs: work/break-railroad/upkeep.py; $100,000 a job: the money engineer's guess
def rerun(fix, watch=0):
    s = src.replace('H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..")', f"H = {H!r}; W = {W!r}"); assert s != src
    s = s.replace('open(os.path.join(H, "', f'open(os.path.join(H, "tmp_{os.getpid()}_')
    if fix:
        a = 'ONCE71 = [a - t for a, t in zip(B["once_I71_musd"], PL.TAIL_LINE)]; ONCE = [a + b for a, b in zip(ONCE71, PL.LINE_BR)]'; assert a in s
        s = s.replace(a, f"ONCE71 = [x-t+y for x,t,y in zip(B['once_I71_musd'],PL.TAIL_LINE,{list(once71)})]; ONCE = [x-t+y+z for x,t,y,z in zip(B['once_I71_musd'],PL.TAIL_LINE,PL.LINE_BR,{list(whole)})]")
        a = 'POW71 = tuple(a - b for a, b in zip(ONCE71, LINE71))'; assert a in s; s = s.replace(a, f"LINE71 = [x+y for x,y in zip(LINE71,{list(MOVE)})]; " + a)      # the move changes the track's price, not the cables'
        x = (RESCUE + watch) * PAY / ALL; o = '"control_mile":  (20e3, 35e3, 80e3,'; assert o in s; s = s.replace(o, f'"control_mile":  ({20e3 + x*.6}, {35e3 + x}, {80e3 + x*1.6},').replace("(155e3 * mi", f"({155e3 + x} * mi")
        o = '"car_with_engine": (250e3, 400e3, 700e3,'; assert o in s; s = s.replace(o, f'"car_with_engine": ({250e3+sensors[0]}, {400e3+sensors[1]}, {700e3+sensors[2]},')
        o = 'bill = [ONCE[0] + LATE[0] + test[0], ONCE[1] + LATE[1] + test[1], ONCE[2] + LATE[2] + test[2]]'; assert o in s
        s = s.replace(o, o.replace('+ test[0]', f'+ test[0] + {CARS*sensors[0]/1e6}').replace('+ test[1]', f'+ test[1] + {CARS*sensors[1]/1e6}').replace('+ test[2]', f'+ test[2] + {CARS*sensors[2]/1e6}'))
    b = io.StringIO(); g = {"__name__": "money"}
    with contextlib.redirect_stdout(b): exec(compile(s, "costs.py with the fixes", "exec"), g)
    for f in [f"tmp_{os.getpid()}_{x}" for x in ("cases.csv", "break_even.csv", "sources.csv", "results.json", "result.txt")]:      # its own names, so two runs at once don't trip over each other
        p = os.path.join(H, f)
        if os.path.exists(p): os.remove(p)
    globals()["LAST"] = g                                                             # the whole model, for work/lead/money5/money5.py
    np, x = g["np"], (RESCUE + watch) * PAY / ALL if fix else 0; med = lambda z: float(np.median(z)); one = lambda z: float(np.ravel(z)[0]); crf = .05 * 1.05 ** 40 / (1.05 ** 40 - 1)
    D, K = g["D"], g["LIKE"]; every = lambda b: sum(one(z) for n, z in b["parts"].items() if "upkeep" not in n) + one(b["ports"])
    SHOW = {}
    def gate(legs):                                                                   # boxes a day that pay I-71 back; the method is work/break-money/broke.py's
        b = g["swarm"](10000, K, "I-71"); st = g["vol"](10000, "I-71")["station"] * 1e6 * I71 / ALL; leg = one(b["yards"]) if legs else 0
        keep, back = (155e3 + x) * I71 + .015 * (g["POW71"][1] * 1e6 + st), g["ONCE71"][1] * 1e6 * crf; box = one(g["truck"](121.7, K)["own"]) - every(b) - leg - st * crf / (6000 * 300)
        SHOW[legs] = dict(upkeep_musd=keep / 1e6, payback_musd=back / 1e6, left_a_box=box); return (keep + back) / box / 300      # SHOW: the pieces, for the report
    def first(line=60):                                                               # the first piece, Jeffersonville to Intel: 94 miles, $2.326 billion before the fixes, 60-mile trips (guess)
        b = g["swarm"](6000, K, "I-71", line=line); st = g["vol"](6000, "I-71")["station"] * 1e6 * 94 / ALL; ex = (w71[1] * 94 / I71 + MOVE[1] * PIECE) * 1e6 if fix else 0
        return ((155e3 + x) * 94 + .015 * (st + ex) + (2.326e9 + ex + st) * crf) / (one(g["truck"](line / 1.11, K)["own"]) - every(b)) / 300
    s10 = g["swarm"](10000, D); own = g["truck"](g["vol"](10000)["road"], D)["own"]; yard = s10["ap"] + s10["yards"]; lp = g["ONCE"][1] / 1e3 + g["vol"](10000)["station"] * PL.ALL_MI / ALL / 1e3 + PL.more_power(10000)[1] / 1e3
    more = dict(truck=med(own), yard=med(yard), save_yard=med(own) - med(yard), save_port=med(own) - med(s10["ap"]), gate_ports=gate(False), gate_yards=gate(True), gate_first=first(), line_power=lp, gate_parts={"port": SHOW[False], "yard": SHOW[True]}, parts={k_: med(z) for k_, z in s10["parts"].items()}, ports_back=med(s10["ports"]), line_back=med(s10["pay"]), ends=float(np.ravel(s10["ends"])[0]))
    sw = g["swarm"](10000, g["D"]); q = lambda x: [float(z) for z in g["np"].percentile(x, (5, 50, 95))]; pub = g["OUT"]; t = b.getvalue()
    be = [l for l in t.splitlines() if "against trucker's own cost" in l]; num = lambda l, w: float(re.search(w + r"\s+([\d,]+)", l).group(1).replace(",", ""))
    rng = lambda l: [float(x.replace(",", "")) for x in re.search(r"all paid back\s+[\d,]+ \[([\d,]+) to ([\d,]+)", l).groups()]
    bill = [float(x) for x in re.search(r"tests included: \$([\d.]+)B \(([\d.]+) to ([\d.]+)\)", t).groups()]; pb = [float(x) for x in re.search(r"pays back: \$([\d.]+)B \(([\d.]+) to ([\d.]+)\)", t).groups()]
    half = re.search(r"half federal .*?\$([\d,]+)M a year, \$(\d+) an Ohioan", t).groups(); cover = re.search(r"Savings cover (\d+)%", t).group(1); saved = re.search(r"Saved \$([\d,]+)M", t).group(1)
    return dict(ap=q(sw["ap"]), b=q(sw["b"]), a=q(sw["a"]), cheaper={n: v for n, v in pub.items()}, be71=[num(be[0], "all paid back")] + rng(be[0]), be71_upkeep=num(be[0], "upkeep only"), bew=[num(be[1], "all paid back")] + rng(be[1]), bew_upkeep=num(be[1], "upkeep only"),
                bill=bill, public=pb, half_year_musd=float(half[0].replace(",", "")), half_each=float(half[1]), cover=int(cover), saved_musd=float(saved.replace(",", "")), **more), t
old, _ = rerun(False); new, text = rerun(True); watch, _ = rerun(True, 243)
open(os.path.join(H, f"money{TAG}.txt"), "w", encoding="utf-8").write(text)
c = "(a+) and city ends by truck, swap yards"; d = "(a) port at both doors, average trip"
print("\nTHE MONEY MODEL AGAIN: before the fixes, after, and if the law wants every car looked over each day (243 more jobs)")
for n, f in (("a box, public pays line and power, port at both doors, $", lambda r: f"{r['ap'][1]:.0f}"), ("a box, boxes pay for everything, $", lambda r: f"{r['b'][1]:.0f}"), ("cheaper than a truck, swap yards at city ends, %", lambda r: f"{r['cheaper'][c][1]}"),
             ("cheaper, port at both doors, %", lambda r: f"{r['cheaper']['(a+) ports paid back too'][1]}"), ("I-71 pays itself back at, boxes a day", lambda r: f"{r['be71'][0]:,.0f}"), ("whole line pays itself back at, boxes a day", lambda r: f"{r['bew'][0]:,.0f}"),
             ("I-71 upkeep alone, boxes a day", lambda r: f"{r['be71_upkeep']:,.0f}"), ("the bill, $ billion", lambda r: f"{r['bill'][0]}"), ("less cars and ports, $ billion", lambda r: f"{r['public'][0]}"), ("Ohio's half, $ million a year", lambda r: f"{r['half_year_musd']:,.0f}"), ("savings cover, % of the public part", lambda r: f"{r['cover']}")):
    print(f"  {n:60s} {f(old):>8s} -> {f(new):>8s}   {f(watch):>8s}")
R["money"], R["money_before"], R["money_daily_look"] = new, old, watch
pubyr = new["public"][0] * 1e3 * .05 * 1.05 ** 40 / (1.05 ** 40 - 1); R["public_usd_a_box"] = pub = pubyr * 1e6 / 3e6; R["cover_yard"], R["cover_port"] = new["save_yard"] / pub, new["save_port"] / pub
print(f"  public money a box at 10,000 a day: ${pub:.0f}. It saves ${new['save_yard']:.0f} a box with swap yards at city ends ({R['cover_yard']:.0%} of the public money), ${new['save_port']:.0f} with a port at both doors ({R['cover_port']:.0%}). A truck costs ${new['truck']:.0f}")
print(f"  boxes a day that pay I-71 back: {new['gate_ports']:,.0f} with a port at both doors, {new['gate_yards']:,.0f} with swap yards; the first piece, 94 miles: {new['gate_first']:,.0f}   (before the fixes {old['gate_ports']:,.0f}, {old['gate_yards']:,.0f}, {old['gate_first']:,.0f})")
assert abs(new["gate_ports"] / new["be71"][0] - 1) < .01, "the two ways to the I-71 number must agree"
R["bill_45pct_over"], R["bill_double"] = new["bill"][0] + .45 * new["line_power"], new["bill"][0] + new["line_power"] * (4.7 / 2.3 - 1)      # line and power only: cars and ports are bought in batches. 4.7 / 2.3: the Dutch freight line, work/break-money/broke.py
print(f"  line and power are ${new['line_power']:.1f} billion of the bill. If they run 45% over, as 58 rail jobs did on average: ${R['bill_45pct_over']:.1f} billion; if they double, as the Dutch freight line did: ${R['bill_double']:.1f} billion")

# ---------------------------------------------------------------- 3. a dead car freed by hand
push = lambda miles: miles / 20 * 60; free = 2 + 25 + 10                                # find, drive there, free the brakes: work/break-railroad/upkeep.py
R["dead_car_min"] = [free + push(2.5), free + push(5), free + push(10)]
print(f"\nDEAD CAR WITH STUCK BRAKES, a rescue track every 10 miles: clear in {free+push(5):.0f} minutes on average, {free+push(10):.0f} at worst. With four on the old whole line it was 122 and 208. The goal was 30")

# ---------------------------------------------------------------- 5. dates if everyone is behind it
P = {r["id"]: r for r in csv.DictReader(open(os.path.join(W, "law-and-permits", "permits.csv"), encoding="utf-8"))}; TODAY = 2026.98; SLOW71 = 6.6
if os.environ.get("ROUTE") != "middle": P["LAND"].update(low_yr="1.5", likely_yr="2.5", high_yr="4.5"); SLOW71 = 7.2      # the first line on its own land: 212 miles of farmland to buy, not 66.5 (the law helper's guesses, work/law-and-permits/own_land_sums.py)
def ends(col, change=None):
    f = {}
    def end(i):
        if i not in f: a = P[i]["after"]; f[i] = (end(a) if a else 0) + (change or {}).get(i, float(P[i][col]))
        return f[i]
    for i in P: end(i)
    return f
BUILD = ["LAW", "ORDC", "STB", "FHWA", "ODOT", "PUCO", "LAND", "OPSB", "WATER"]
lo, li = ends("low_yr"), ends("likely_yr"); RUNLIKE = float(P["RUN"]["likely_yr"]); RUNLOW = float(P["RUN"]["low_yr"])
full = ends("low_yr", {"RUN": (RUNLIKE + RUNLOW) / 2})                                # paper at its fastest; the safety proof halfway between fast and likely, because it needs miles, not votes (guess)
leave, test, nobody = max(full[i] for i in BUILD), max(full[i] for i in ("HOST", "TEST")), full["RUN"]
RATE = 750                                                                            # cars a year from the car plant, work/build-planner/build.py line 140; it starts a year before I-71 opens
def dates(leave, nobody, rate=RATE):                                                  # five work fronts on I-71; six on the branch to Toledo and two on the one to Dayton, at the likely pace; the branches start 1.5 years before I-71 opens (guesses)
    o = max(TODAY + leave + I71 / (5 * 20) + .75, TODAY + nobody); track = max(TODAY + leave + 1, o - 1.5) + max(PL.MI["Turnpike"] / (6 * 20), PL.MI["US-35"] / (2 * 20)) + .75; return o, track, max(track, o - 1 + CARS / rate)
o71, ol, cars = dates(leave, nobody); slow = dates(SLOW71, 5.9); need = CARS / (ol - o71 + 1)     # 7.2 (6.6 in the middle of I-71) and 5.9 years: the law engineer's own 1-in-10 fast case, work/law-and-permits
print(f"\nDATES IF EVERYONE IS BEHIND IT (more crews, no waiting for freight before the branches)")
print(f"  every agency at its fastest at once: first test {TODAY+test:.1f}; leave to dig I-71 {TODAY+leave:.1f} (likely case {TODAY+max(li[i] for i in BUILD):.1f}); nobody aboard {TODAY+nobody:.1f}; I-71 opens {o71:.1f} (likely 2040.0); branches' track done {ol:.1f}; {CARS:,} cars done {cars:.1f} at {RATE} a year. To have the cars by {ol:.1f} the car plant must make {need:,.0f} a year")
print(f"  a fast but not perfect run, 1 chance in 10: leave to dig {TODAY+SLOW71:.1f}; I-71 opens {slow[0]:.1f}; whole line {slow[2]:.1f}")
print("  Backing can't hurry these: the safety proof (car miles and joins, one by one), concrete, the reactors (about 14 years), the federal study (two years is the law's own limit, 42 USC 4336a), or a court")
R["full_support"] = {"first test": TODAY + test, "leave to dig": TODAY + leave, "nobody aboard": TODAY + nobody, "I-71 opens": o71, "branches' track": ol, "whole line": cars, "cars a year to match the track": need, "I-71, 1 in 10": slow[0], "whole line, 1 in 10": slow[2]}
json.dump(R, open(os.path.join(H, f"fixes{TAG}.json"), "w", encoding="utf-8"), indent=1)
