"""Auditor: checks the wave 3 money. Loads the money engineer's model (read only) the way work/lead/fix3/fixes.py patches it, but sets the fixes
as plain numbers instead of text swaps, then works out what the sheet mixes up. Writes nothing. Run: python3 work/auditor/audit2_money.py"""
import contextlib, io, json, os, re, sys
import numpy as np
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); MA = os.path.join(W, "money-analyst")
F = json.load(open(os.path.join(W, "lead", "fix3", "fixes.json"), encoding="utf-8")); S = json.load(open(os.path.join(W, "..", "spec", "numbers.json"), encoding="utf-8")); V = lambda k: S[k]["value"]
src = open(os.path.join(MA, "costs.py"), encoding="utf-8").read().rstrip(); assert src.endswith("main()"); src = src[:-6]
def model(fix):
    s = src; x = 188 * 100e3 / 695
    if fix:                                                          # inputs moved before the draws, so the random numbers line up with the lead's
        for a, b in (('"control_mile":  (20e3, 35e3, 80e3,', f'"control_mile":  ({20e3 + .6*x}, {35e3 + x}, {80e3 + 1.6*x},'), ('"car_with_engine": (250e3, 400e3, 700e3,', '"car_with_engine": (250500, 402000, 705000,'),
                     ('ONCE, ONCE71 = B["once_musd"], B["once_I71_musd"]', f"ONCE = [a + b for a, b in zip(B['once_musd'], {F['fix_whole_musd']})]; ONCE71 = [a + b for a, b in zip(B['once_I71_musd'], {F['fix_i71_musd']})]")):
            assert s.count(a) == 1; s = s.replace(a, b)
    g = {"__file__": os.path.join(MA, "costs.py"), "__name__": "m"}; exec(compile(s, "costs.py", "exec"), g); g["FIXED"] = 155e3 + (x if fix else 0); return g
med = lambda z: float(np.median(z)); f1 = lambda z: float(np.ravel(z)[0]); crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1)
def need71(g, legs=0., k=1.):                                        # break-money's sum: boxes a day that pay I-71 back, with city legs by swap yard
    L = g["LIKE"]; b = g["swarm"](10000, L, "I-71"); st = g["vol"](10000)["station"] * 1e6 * 227 / 695
    var = sum(f1(z) for n, z in b["parts"].items() if "upkeep" not in n) + f1(b["ports"]) + legs * f1(L["leg_yard"]) + st * k * crf(.05, 40) / (6000 * 300)
    return (g["FIXED"] * 227 + .015 * (g["POW71"][1] * 1e6 * k + st * k) + g["ONCE71"][1] * 1e6 * k * crf(.05, 40)) / (f1(g["truck"](121.7, L)["own"]) - var) / 300
def piece(g, extra=0., line=60):                                     # break-money's first piece: 94 miles, $2.326 billion, 60-mile trips
    L = g["LIKE"]; b = g["swarm"](6000, L, "I-71", line=line); st = g["vol"](6000)["station"] * 1e6 * 94 / 695
    var = sum(f1(z) for n, z in b["parts"].items() if "upkeep" not in n) + f1(b["ports"])
    return (g["FIXED"] * 94 + .015 * (st + extra) + (2.326e9 + extra + st) * crf(.05, 40)) / (f1(g["truck"](line / 1.11, L)["own"]) - var) / 300
for name, g, key in (("before", model(False), "money_before"), ("after the fixes", model(True), "money")):
    D = g["D"]; s = g["swarm"](10000, D); own = g["truck"](121.7, D)["own"]; yard = s["ap"] + s["ends"] * D["leg_yard"]; pub = F[key]["public"][0] * 1e9
    yr = pub * crf(.05, 40); print(f"\n{name.upper()}: ports at both doors ${med(s['ap']):.0f} (lead {F[key]['ap'][1]:.0f}); all paid ${med(s['b']):.0f} ({F[key]['b'][1]:.0f}); swap yards ${med(yard):.0f}, {med(1 - yard / own):.0%} cheaper; 25% or better in {np.mean(1 - yard / own >= .25):.0%} of draws")
    for lab, z in (("port at both doors", s["ap"]), ("swap yards, the sheet's 31%", yard)):
        sv = med(own) - med(z); print(f"  {lab:30s} saves ${sv:.0f} a box, ${sv * 3:.0f}M a year = {sv * 3e6 / yr:.0%} of the public's ${yr / 1e6:,.0f}M (${yr / 3e6:.0f} a box)")
    print(f"  I-71 pays back: ports at both doors {need71(g):,.0f}; swap yards {need71(g, s['ends']):,.0f}; first piece, 60-mile trips {piece(g, F['fix_i71_musd'][1] * 1e6 * 94 / 227 if key == 'money' else 0):,.0f}")
    bill = F[key]["bill"][0]; lp = g["ONCE"][1] / 1e3 + g["vol"](10000)["station"] / 1e3
    print(f"  the bill ${bill}B; line and power ${lp:.1f}B of it; +45% on line and power ${bill + .45 * lp:.1f}B, on all of it ${bill * 1.45:.1f}B; line and power doubled as in break-money (x{4.7/2.3:.2f}) ${bill + lp * (4.7 / 2.3 - 1):.1f}B. Sheet: high ${S['bill_10000_musd']['high'] / 1e3:.1f}B")
o = F["fix_parts_i71_musd"]["rescue tracks, one every 10 miles"][1]; mid = F["rescue_each_musd"][1]; farm = (o - mid * 14.05) / 6.65
print(f"\nrescue track: ${mid:.2f}M in the highway, ${farm:.2f}M on farmland. Loop priced as all farmland; half highway adds ${46.8 / 2 * (mid - farm):.0f}M")
print(f"what the patch puts on top: whole ${F['fix_whole_musd'][1]:.0f}M + sensors ${F['sensors_musd'][1]:.1f}M = {F['fix_whole_musd'][1] + F['sensors_musd'][1]:.0f}; bill moved {1000 * (F['money']['bill'][0] - F['money_before']['bill'][0]):.0f} (rounded to 100)")
# dates
g = lambda leave, run: (max(2026.98 + leave + 227 / 100 + .75, 2026.98 + run), leave)
for lab, leave, run in (("lead: every agency at its fastest guess", 4.0, 4.25), ("law engineer's own 1-in-10 fast case", 6.6, 5.9)):
    o71, _ = g(leave, run); ol = max(2026.98 + leave + 1, o71 - 1.5) + 468 / 160 + .75; print(f"dates, {lab}: dig {2026.98 + leave:.1f}, I-71 opens {o71:.1f}, whole line {ol:.1f}")
# can the cars be there?
start = 2034.0 - 1; print(f"cars: 4,333 at the build plan's 750 a year (build.py line 140, plant starts a year before I-71 opens): {start + 4333 / 750:.1f}, not 2036.2. To make 2036.2: {4333 / (2036.2 - start):,.0f} a year")
# the reactor trunk: the paper (Right of Way, May/June 2010) says $8M a mile for ONE 5,000 MW cable, $13M for TWO, over 1,000 miles, from the cable maker's own white paper
mi = 157.4 + 74.1; up = 12.2 / 8; print(f"trunk, {mi:.1f} miles: lead 2 x $12.2M = ${2 * 12.2 * mi / 1e3:.1f}B; the paper's own two-cable price ${13 * up:.1f}M a mile = ${13 * up * mi / 1e3:.1f}B; built price as the lead uses it ${2 * 31.2 * mi / 1e3:.1f}B against buried DC $13.8B. The built one is {23 * 1.255 * 3 ** .5:.0f} MW and 1 km; the job is 3,351 MW, {3351 / 50:.0f} times more")
