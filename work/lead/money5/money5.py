"""One kind of number for all the money. The blind check found two kinds mixed: prices from the middle of random draws, the bill and the
pay-back from the single most likely guesses. Costs are lopsided (they overrun more than they underrun), so the most likely guess is too kind.
From here every money number is the middle of the draws: even odds of being too high or too low. The range is 5% to 95% of the draws.
Run: python3 work/lead/money5/money5.py      Writes money5.json here. Needs work/lead/fix3/fixes.py and the money engineer's model.
"""
import contextlib, io, json, os, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); ROOT = os.path.dirname(W); sys.path.insert(0, os.path.join(W, "lead", "fix3"))
keep = os.getcwd()
with contextlib.redirect_stdout(io.StringIO()): import fixes as F; F.rerun(True)
os.chdir(keep); g = F.LAST; np, D, K, crf, swarm, truck, spread, vol = (g[k] for k in ("np", "D", "LIKE", "crf", "swarm", "truck", "spread", "vol")); PL = F.PL; X = (F.RESCUE * F.PAY) / F.ALL
B = json.load(open(os.path.join(W, "build-planner", "results.json"), encoding="utf-8")); fx = F.R; m3 = fx["money"]; q = lambda z: [float(v) for v in np.percentile(z, (5, 50, 95))]; one = lambda z: float(np.ravel(z)[0])
R = {}; r0 = lambda z: [round(v) for v in z]
def say(name, z, fmt="{:,.0f}", like=None): z = q(z) if not isinstance(z, list) else z; R[name] = z + ([like] if like is not None else []); print(f"  {name:66s} " + fmt.format(z[1]) + f"   ({fmt.format(z[0])} to {fmt.format(z[2])})" + (f"   most likely guess {fmt.format(like)}" if like is not None else "")); return z

print("THE BILL, $ million, 2026 dollars: middle (5% to 95%)")
public = [v * 1e3 for v in m3["public"]]; public_ = spread([public[1], public[0], public[2]], False)
i71 = [a + b for a, b in zip(B["once_I71_musd"], fx["fix_i71_musd"])]; once = list(g["ONCE"]); tests = [a + b for a, b in zip(B["stage1_musd"], B["stage2_musd"])]
X10 = vol(10000); bought = [a + s for a, s in zip(PL.bought(X10["cars"], X10["stands"]), fx["sensors_musd"])]
parts = [spread(z, False) for z in (once, bought, tests)]                              # one draw moves them all together, as in the money engineer's model
say("the whole line, ready for 10,000 a day", sum(parts), like=once[1] + bought[1] + tests[1]); say("  the line itself: track, bridges, cable, strips, fixes", parts[0], like=once[1])
say("  cars, stands and power stations", parts[1], like=bought[1]); say("  tests", parts[2], like=tests[1])
say("public part: the bill less cars and ports", public_, like=public[0]); say("I-71: track, power line and fixes, before cars and ports", spread(i71, False), like=i71[1])
half = public_ / 2 * crf(D["rate"], 30); say("Ohio's half, $ million a year for 30 years", half, like=m3["half_year_musd"]); say("  for each Ohioan, $ a year", half * 1e6 / 11901242, "{:,.1f}", m3["half_each"])
say("no federal help, for each Ohioan, $ a year", 2 * half * 1e6 / 11901242, "{:,.1f}")

print("A BOX, $")
RW = X10["road"]; T = truck(RW, D)["own"]; b = swarm(10000, D); yard = b["ap"] + b["ends"] * D["leg_yard"]; plain = b["ap"] + b["ends"] * D["leg_plain"]
R["by_part"] = {k: float(np.median(z)) for k, z in b["parts"].items()}; say("by truck", T); say("ours, a port at both doors", b["ap"]); say("ours, swap yards at the city ends", yard); say("ours, boxes pay for everything", b["b"])
say("cheaper than a truck, swap yards, %", 100 * (1 - yard / T)); say("cheaper, a port at both doors, %", 100 * (1 - b["ap"] / T)); say("cheaper, ordinary truck legs, %", 100 * (1 - plain / T))
say("public money in a box", b["pay"]); say("saved a box, swap yards", T - yard); say("saved a box, a port at both doors", T - b["ap"])
R["cover_yard"], R["cover_port"] = float((np.median(T) - np.median(yard)) / np.median(b["pay"])), float((np.median(T) - np.median(b["ap"])) / np.median(b["pay"]))
print(f"  the saving covers {R['cover_yard']:.0%} of the public money with swap yards, {R['cover_port']:.0%} with a port at both doors")

print("BOXES A DAY THAT PAY IT BACK, 5% over 40 years")
def payback(net, legs, P=D, grant=0.0, build_yr=0.0, rise=0.0):                                             # method: the blind checker's trace.py, which matches the money engineer's on the most likely guesses
    like = P is K; mi = 227 if net == "I-71" else PL.ALL_MI; net = "I-71" if net == "I-71" else "whole"; base = swarm(10000, P, net); st = spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], like) * 1e6 * mi / PL.WAS_MI + (spread(PL.more_power(10000), like) * 1e6 if net == "whole" else 0); c40 = crf((1 + P["rate"]) / (1 + rise) - 1, 40)
    o = spread(g["ONCE71"] if net == "I-71" else g["ONCE"], like) * 1e6 * (1 - grant) * (1 + P["rate"]) ** (build_yr / 2); pw = spread(g["POW71"] if net == "I-71" else g["POWONCE"], like) * 1e6 + st
    fixed = (P["track_upkeep"] + P["control_mile"]) * mi + P["power_upkeep"] * pw; var = sum(z for n, z in base["parts"].items() if "upkeep" not in n) + base["ports"]
    gain = truck(vol(10000, net)["road"], P)["own"] - var - (base["ends"] * P["leg_yard"] if legs else 0); full = gain - st * c40 / ((6000 if net == "I-71" else 10000) * 300); f = lambda n, d: np.where(d > 0, n / np.maximum(d, 1e-9) / 300, np.inf)
    return f(fixed + o * c40, full), f(fixed, gain)
for net in ("I-71", "whole line"):
    for legs, tag in ((False, "a port at both doors"), (True, "swap yards at the city ends")):
        (a, u), (al, ul) = payback(net, legs), payback(net, legs, K); say(f"{net}, all paid back, {tag}", a, like=one(al)); say(f"{net}, upkeep only once it is built, {tag}", u, like=one(ul))
        if net == "I-71": R[f"chance 5,000 pays, {tag}"] = float((a <= 5000).mean()); print(f"    chance that 5,000 a day is enough: {R[f'chance 5,000 pays, {tag}']:.0%}")
print("TWO THINGS THAT MOVE THE I-71 ANSWER, one each way")
for legs, tag in ((False, "a port at both doors"), (True, "swap yards")):
    say(f"interest while it is being built, four years, {tag}", payback("I-71", legs, build_yr=4)[0])                    # money goes out evenly, so half of the four years on average
    say(f"prices rise 2% a year and the bond payment is set to rise with them, {tag}", payback("I-71", legs, rise=.02)[0])  # 2%: the Federal Reserve's goal, https://www.federalreserve.gov/faqs/economy_14400.htm
    z = payback("I-71", legs, build_yr=4, rise=.02)[0]; say(f"both at once, {tag}", z); R[f"chance 5,000 pays, both at once, {tag}"] = float((z <= 5000).mean()); print(f"    chance that 5,000 a day is enough: {(z <= 5000).mean():.0%}")
def first(P, line=60):                                                              # the first piece, 94 miles, 60-mile trips: fixes.py's sum on the draws
    like = P is K; b1 = swarm(6000, P, "I-71", line=line); st = spread([vol(6000, "I-71")["station"] * k for k in (.35, 1, 2.2)], like) * 1e6 * 94 / PL.WAS_MI; c40 = crf(P["rate"], 40)
    fix94 = fx["wave3_i71_musd"][1] * 94 / 227; piece = 2326 + fix94 + fx["route_musd"][1] * F.PIECE; f94 = [v / g["ONCE71"][1] * piece for v in g["ONCE71"]]      # the move off the highway touches 28 of these 94 miles, the rest was farmland already
    build = spread(f94, like) * 1e6; var = sum(z for n, z in b1["parts"].items() if "upkeep" not in n) + b1["ports"]; gain = truck(line / 1.11, P)["own"] - var
    n = (P["track_upkeep"] + P["control_mile"]) * 94 + P["power_upkeep"] * (st + fix94 * 1e6) + (build + st) * c40; return np.where(gain > 0, n / np.maximum(gain, 1e-9) / 300, np.inf)
z = first(D); say("the first 94 miles, Jeffersonville to Intel, a port at both doors", [min(v, 1e6) for v in q(z)], like=one(first(K)))

print("THE BIGGEST GUESS: how far trucks run empty. The sheet uses a third (17 to 50%); the national average was about a sixth in 2024")
for e in (.167, .25, .33):
    D2 = dict(D, truck_empty=np.clip(D["truck_empty"] - .33 + e, .02, .9)); t2 = truck(RW, D2)["own"]; c2 = [float(np.median(100 * (1 - s / t2))) for s in (yard, b["ap"])]; R[f"empty {e:.3f}"] = dict(truck=float(np.median(t2)), yard=c2[0], port=c2[1])
    print(f"  {e:5.1%} empty: a truck ${np.median(t2):,.0f}; ours is {c2[0]:.0f}% cheaper with swap yards, {c2[1]:.0f}% with a port at both doors")
lo_, hi_ = .05, .60                                                            # how empty trucks must run for us to be 25% cheaper with swap yards
for _ in range(30): e = (lo_ + hi_) / 2; t2 = truck(RW, dict(D, truck_empty=np.clip(D["truck_empty"] - .33 + e, .02, .9)))["own"]; lo_, hi_ = (e, hi_) if np.median(1 - yard / t2) < .25 else (lo_, e)
R["trucks must run this empty for 25% cheaper, swap yards"] = hi_; print(f"  we are 25% cheaper with swap yards only if trucks run at least {hi_:.1%} of their miles empty")
# the same truck trip by the hour: a short trip spends more of its day at the dock than ATRI's average truck. ATRI 2025: driver 1.028, truck and trailer 0.40, insurance 0.11, permits 0.008 $/mile are costs of time;
# fuel 0.482, repairs 0.22, tires 0.05, tolls 0.043 are costs of distance (https://www.fleetowner.com/operations/article/55392569/). 86,000 miles a year; hours paid a year 2,150 to 2,600 (guess); 50 mph on the road, 1.5 hours at each dock (guesses)
time_yr = (1.028 + .40 + .11 + .008) * 1.02 * 86000; dist = 2.50 - (1.028 + .40 + .11 + .008) * 1.02
for e in (.167, .25, .33):
    mi = RW / (1 - e); h = mi / 50 + 3; lo, hi = (mi * dist + h * time_yr / y for y in (2600, 2150)); R[f"by the hour {e:.3f}"] = [lo, hi]; ours = float(np.median(yard))
    print(f"  by the hour, {e:5.1%} empty: {mi:.0f} miles, {h:.1f} hours: ${lo:,.0f} to ${hi:,.0f}; ours is {1 - ours / lo:.0%} to {1 - ours / hi:.0%} cheaper with swap yards")
json.dump(R, open(os.path.join(H, f"money5{F.TAG}.json"), "w", encoding="utf-8"), indent=1)
