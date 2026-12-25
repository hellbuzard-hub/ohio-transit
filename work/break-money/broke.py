"""Tries to make the Ohio Swarm Line go broke. Run: python3 work/break-money/broke.py   Writes broke_result.txt and broke_results.json
It runs the money engineer's own model (work/money-analyst/costs.py, read only, its files are not rewritten) with one thing changed at a time.
Sections 1 and 3 use the middle of its 60,000 draws, like its report. The rest use its likely values, 2026 dollars, unless a range is shown. "guess" = my guess."""
import io, json, os, sys, contextlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); MA = os.path.join(H, "..", "money-analyst")
src = open(os.path.join(MA, "costs.py"), encoding="utf-8").read()
assert src.rstrip().endswith("main()")
src = src.rstrip()[:-len("main()")]                      # load the functions, do not run or write anything
M = {"__file__": os.path.join(MA, "costs.py"), "__name__": "ma"}
exec(compile(src, "costs.py", "exec"), M)
LIKE, swarm, truck, crf, vol = (M[k] for k in ("LIKE", "swarm", "truck", "crf", "vol"))
IN, DAYS, MI, MI71 = M["IN"], 300, 695, 227
f1 = lambda x: float(np.ravel(x)[0])
out, R = [], {}
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1])

class Set:                                               # change some inputs for a moment
    def __init__(s, **k): s.k = k
    def __enter__(s): s.old = {k: LIKE[k] for k in s.k}; LIKE.update({k: np.array([float(v)]) for k, v in s.k.items()})
    def __exit__(s, *a): LIKE.update(s.old)
D = M["D"]; N = M["N"]; med = lambda x: float(np.median(x))
class SetD:                                              # the same, on the 60,000 random draws the settled 33% comes from
    def __init__(s, **k): s.k = k
    def __enter__(s): s.old = {k: D[k] for k in s.k}; D.update({k: np.full(N, float(v)) for k, v in s.k.items()})
    def __exit__(s, *a): D.update(s.old)
def save_d(v=10000, legs=None, leg="leg_yard", t="own", per=1.):   # share saved, middle draw; legs None = the settled 0.63 or so
    s = swarm(v, D); n = s["ends"] if legs is None else legs
    return med(1 - (s["ap"] + n * D[leg]) / truck(121.7, D)[t] * per)
def usd_d(v=10000): s = swarm(v, D); return med(truck(121.7, D)["own"] - s["ap"] - s["ends"] * D["leg_yard"])
V0 = M["vol"]
def vol3(v):                                             # adds 3,000 a day, cars and stands from the build planner's own scale table
    if v != 3000: return V0(v)
    d = V0(1000); r = M["SC"][3000]; d.update(cars=r["cars_owned"], stands=r["loading_stands"], empty=.10, station=r["stations_and_grid_musd"]); return d
M["vol"] = vol3
LEG = lambda k="leg_yard": f1(LIKE[k])
def sw(v=10000, legs=.63, leg="leg_yard", what="ap", **k): return f1(swarm(v, LIKE, **k)[what]) + legs * LEG(leg)
def tr(kind="own", road=121.7): return f1(truck(road, LIKE)[kind])

p("0. CHECK: the model gives back the settled numbers")
p(f"   truck ${med(truck(121.7, D)['own']):.0f} (523), swarm, public pays the line, ports at both doors ${med(swarm(10000, D)['ap']):.0f} (265), saving with swap yards {save_d():.0%} (33%)")

p("\n1. THE 33% SAVING, one leg kicked out at a time (10,000 a day, public pays the line, middle of 60,000 draws)")
flips = {}
def flip(name, val): flips[name] = round(100 * val); p(f"   {name:<66s} {100 * val:4.0f}%")
def with_empty(e):
    def v2(v): d = dict(vol3(v)); d["empty"] = e; return d
    M["vol"] = v2
    try: return save_d()
    finally: M["vol"] = vol3
flip("as settled", save_d())
flip("no swap yards: ordinary truck legs at the city ends ($258)", save_d(leg="leg_plain"))
flip("every box needs one swap-yard leg", save_d(legs=1))
flip("every box needs one ordinary truck leg", save_d(legs=1, leg="leg_plain"))
flip("cars run 35% extra empty miles, not 8% (cars owned held)", with_empty(.35))
flip("cars run 74% extra empty miles, as the named freight does", with_empty(.74))
with SetD(truck_empty=.17): flip("trucks run 17% empty, not 33%", save_d())
with SetD(car_with_engine=700e3): flip("the car costs about $680,000, not $380,000", save_d())
with SetD(track_upkeep=250e3, control_mile=80e3): flip("track upkeep and control room at the money engineer's high", save_d())
flip("light goods counted by the pallet: 20 in ours, 26 in a truck", save_d(per=26 / 20))
with SetD(truck_mile=2.50 - .48 * (4.60 - 3.00) / 3.67): flip("diesel at $3.00 a gallon, not $4.60", save_d())
flip("against a driverless truck, $0.85 a mile fee", save_d(t="robot_today"))
flip("against a driverless truck, $0.25 a mile fee (guess)", save_d(t="robot_later"))
for v in (1000, 3000, 6000): flip(f"only {v:,} boxes a day turn up, whole line", save_d(v))
with SetD(truck_empty=.17): flip("two together: trucks 17% empty and no swap yards", save_d(leg="leg_plain"))
flip("two together: pallets and driverless at $0.85", save_d(per=26 / 20, t="robot_today"))
R["saving_pct_when_flipped"] = flips

p("\n2. THE FREIGHT AGAINST THE GATES")
once71 = M["ONCE71"][1]
def need71(debt=1., k=1., line=135.1, legs=0., t="own", rate=.05, years=40, road=None):
    """boxes a day where the saving on I-71 covers the fixed yearly bill. Same sum as need() in costs.py, plus build x k, a trip length and city legs."""
    b = swarm(10000, LIKE, "I-71", line=line); st = vol(10000)["station"] * 1e6 * MI71 / MI
    f = line / 135.1
    var = f1(sum(z for n, z in b["parts"].items() if "upkeep" not in n)) + (f1(b["ports"]) if debt else 0) + legs * LEG()
    var += (st * k * crf(rate, years) / (6000 * DAYS) * f) if debt else 0
    power = M["POW71"][1] * 1e6 * k + st * k
    pay = 1 / years if rate == 0 else crf(rate, years)
    fixed = 155e3 * MI71 + .015 * power + once71 * 1e6 * k * pay * debt
    gain = tr(t, road or line / 135.1 * 121.7) - var
    return fixed / gain / DAYS if gain > 0 else float("inf")
sh = lambda z: "never" if z == float("inf") else f"{z:,.0f}"
real = {"named today (guess)": 92, "today's freight that could ride (guess)": 1240, "mega projects, if built (guess)": 1670}
tot = sum(real.values()); p("   " + "; ".join(f"{k} {v:,}" for k, v in real.items()) + f"; ALL of it {tot:,}")
rows = {"settled I-71 break-even (4,410)": need71(), "with city legs by swap yard": need71(legs=.63), "95-mile trips instead of 135": need71(line=95), "95-mile trips and swap yards": need71(line=95, legs=.63),
        "build costs 45% more": need71(k=1.45), "build doubles": need71(k=2), "driverless, $0.25 fee": need71(t="robot_later"),
        "swap yards, 45% overrun": need71(k=1.45, legs=.63)}
for k, v in rows.items(): p(f"   {k:<44s} {sh(v):>8s} boxes a day; all we can see is {tot / v:.0%} of it" if v < 1e9 else f"   {k:<44s}    never")
R["break_even_i71"] = {k: (None if v == float("inf") else round(v)) for k, v in rows.items()}
p(f"   the 2,200 gate: at 2,200 a day I-71 repays {2200 / need71():.0%} of its yearly bill (interest at 5%), {2200 / need71(legs=.63):.0%} with swap yards. Its own basis is no interest, 50 years")
p(f"   half of today's freight that could ride, 620 a day, covers the upkeep ({sh(need71(debt=0))}) and nothing else")

def piece(mi, once, line, legs=0., rate=.05):          # a shorter first line, all trips end to end
    b = swarm(6000, LIKE, "I-71", line=line); st = vol(6000)["station"] * 1e6 * mi / MI
    var = f1(sum(z for n, z in b["parts"].items() if "upkeep" not in n)) + f1(b["ports"]) + legs * LEG()
    fixed = 155e3 * mi + .015 * st + (once + st) * (crf(rate, 40) if rate else 1 / 50); return fixed / (tr(road=line / 1.11) - var) / DAYS
P94 = {"no interest, 50 years": piece(94, 2.326e9, 94, rate=0), "5% interest, 40 years": piece(94, 2.326e9, 94), "5%, 45% overrun": piece(94, 2.326e9 * 1.45, 94), "5%, 60-mile trips": piece(94, 2.326e9, 60)}
p("   the build planner's 94-mile first piece ($2.3B), every box riding all 94 miles unless it says 60, ports at both doors: " + "; ".join(f"{k} {v:,.0f} a day" for k, v in P94.items())); R["first_piece_94mi"] = {k: round(v) for k, v in P94.items()}

p("\n3. WHAT THE PUBLIC GIVES EACH BOX, against what each box saves")
PUB = 21.4e9; yr = PUB * crf(.05, 40); save = usd_d()
p(f"   public part ${PUB/1e9:.1f}B at 5% over 40 years = ${yr/1e6:,.0f}M a year")
g = {}
for v in (3000, 6000, 10000, 15000):
    s = usd_d(v); g[v] = [round(yr / v / DAYS), round(s)]
    p(f"   {v:>6,} a day: the public pays ${yr / v / DAYS:,.0f} a box and the box saves ${s:,.0f}")
R["public_usd_a_box_vs_saving"] = g
p(f"   the same help with no line: paying every one of 10,000 boxes a day ${save:.0f} straight off its truck bill costs ${save * 1e4 * DAYS / 1e6:,.0f}M a year, {save * 1e4 * DAYS / yr:.0%} of the line's yearly bill, and stops the day the freight does")
v_ = yr / DAYS / save; p(f"   boxes a day where savings equal the public's yearly bill, whole line, swap yards: {v_:,.0f} (guide only: cost a box held at the 10,000 figure)")

p("\n4. THE BILL")
BILL = 24.842e9; LINEPOW = M["ONCE"][1] * 1e6 + vol(10000)["station"] * 1e6
over = {}
for n, k in (("rail average overrun, 45%", 1.45), ("double, as the Dutch freight line did", 4.7 / 2.3)):
    over[n] = round((BILL + LINEPOW * (k - 1)) / 1e9, 1); p(f"   {n:<40s} line and power x {k:.2f}: the bill goes from $24.8B to ${over[n]:.1f}B; the high figure in the sheet is $45.0B")
# spend: stage 3 5 years to 2039, loop 6 years to 2046; money borrowed as spent
def idc(rate, rise, y0=2026):                           # interest while building and price rises, simple yearly timing
    a71, loop = once71 * 1e6 + vol(10000)["station"] * 1e6 * MI71 / MI, (M["ONCE"][1] - once71) * 1e6 + vol(10000)["station"] * 1e6 * (1 - MI71 / MI)
    base = nom = fin = 0
    for a, s, e in ((a71, 2034, 2039), (loop, 2039, 2046)):
        n = e - s
        for y in range(s, e):
            c = a / n; x = c * (1 + rise) ** (y - y0); base += c; nom += x; fin += x * (1 + rate) ** (e - y - .5)
    return base, nom, fin
b, n0, fi = idc(.05, 0); p(f"   interest at 5% while building, no price rises: +${(fi - b) / 1e9:.1f}B")
b, n3, f3 = idc(.05, .03); p(f"   prices up 3% a year to the year of spending (guess): +${(n3 - b) / 1e9:.1f}B, and with interest +${(f3 - b) / 1e9:.1f}B, so ${(BILL + f3 - b) / 1e9:.0f}B in the dollars of the day")
R["bill_busd"] = {**over, "interest_while_building_busd": round((fi - b) / 1e9, 1), "price_rises_and_interest_busd": round((f3 - b) / 1e9, 1)}

p("\n5. WHO PAYS")
POP, ROOM = 11.90e6, (.05 - .0223) * 46.07e9
who = {}
for nme, fed, pub in (("half federal, as planned", .5, PUB), ("half federal, 45% overrun falls on Ohio", None, PUB + LINEPOW * .45), ("federal share stops at $1.635B, the Brent Spence grant", 1.635e9 / PUB, PUB), ("Washington pays its half, then takes it back", 0, PUB)):
    ohio = pub - (PUB * .5 if fed is None else pub * fed); y = ohio * crf(.05, 30); who[nme] = [round(ohio / 1e9, 1), round(y / 1e6), round(y / POP), round(100 * y / ROOM)]
    p(f"   {nme:<56s} Ohio owes ${ohio/1e9:.1f}B, ${y/1e6:,.0f}M a year, ${y/POP:.0f} an Ohioan, {y/ROOM:.0%} of the room under the 5% debt limit")
R["who_pays"] = who

p("\n6. JOBS")
for v, line in ((10000, 1407), (tot, None)):
    drv = v * DAYS * 121.7 / .67 / 86000; back = v * .63 * DAYS / (6 * 250)   # 6 short legs a driver a day, 250 days (guess)
    p(f"   {v:,} a day: about {drv:,.0f} truck-driving jobs replaced, about {back:,.0f} come back on the short city legs (6 legs a day a driver, guess)" + (f", {line:,} to run the line: {line + back - drv:+,.0f}" if line else ""))
    if line: R["jobs_10000"] = {"driving_replaced": round(drv), "short_leg_drivers": round(back), "line": line, "net": round(line + back - drv)}

p("\n7. SMALLEST THINGS")
for a, b_ in (("wheel and lock rigs, then a vote", "$9M (build-planner)"), ("stage 1, 12 cars at Conesville", "$106M (54 to 220): a test, pays nothing back"), ("stage 2, borrowed track", "$156M; pays back at 241 a day (108 to 863) against 92 named")): p(f"   {a:<34s} {b_}")
def pair(d, t="own"):                                   # the money engineer's one-track sum for one pair of plants
    F = d * (4.1e6 + 5.3e6 / 2) * crf(.05, 40) + d * 95e3 + 2e6 + 3e6 * crf(.05, 25); s = swarm(10000, LIKE, line=d)
    var = f1(sum(z for n, z in s["parts"].items() if "upkeep" not in n)) + f1(s["ports"]) + .10 * d; return F / (tr(t, d) - var) / DAYS
p("   one new track between two plants, boxes a day to pay back: " + ", ".join(f"{d} miles {pair(d):,.0f}" for d in (15, 25, 35, 45)) + "; biggest named pair ships 27, the hypothetical steel mill 476")
open(os.path.join(H, "broke_result.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump(R, open(os.path.join(H, "broke_results.json"), "w"), indent=1)
