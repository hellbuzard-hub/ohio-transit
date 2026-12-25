"""Sizes the projects the factory planner did not: Whirlpool four times bigger, the motor shops, Amazon, the water system,
and the power trunk from the reactors. A hypothetical plan: nobody here has agreed to anything.
Run: python3 work/lead/mega2.py      (under a second). Writes work/lead/mega2.json.  "guess" = our guess."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); out = {}
say = lambda k, v: (out.__setitem__(k, v), print(f"  {k:<34s} {v}"))[0]
DAYS = 300

print("WHIRLPOOL, CLYDE, FOUR TIMES AS BIG")
NOW, FLOOR, STAFF = 4e6, 2.4e6, 3000          # washers a year, https://www.whirlpoolcorp.com/manufacturing.html ; sq ft and staff, https://www.assemblymag.com/articles/96918-whirlpool-temporarily-halts-production-at-ohio-assembly-plant
LG_UNITS, LG_USD = 1.55e6 + 0.70e6, 500e6      # washers and dryers a year, dollars put in so far: https://www.koreaherald.com/article/10937510
new = 4 * NOW; carton = (29, 29, 44)            # inches, boxed top-load washer (guess, from shop listings)
def per_box(L, W, H): a = [math.floor(L / carton[i]) * math.floor(W / carton[1 - i]) for i in (0, 1)]; return max(a) * math.floor(H / carton[2])
b40, b53 = per_box(473, 92, 106), per_box(628, 99, 108)          # inside of a 40 ft and a 53 ft tall box, in
say("washers a year", f"{new / 1e6:.0f} million"); say("floor, million sq ft", 4 * FLOOR / 1e6); say("workers, if none are saved", 4 * STAFF)
say("washers in a box", {"40 ft": b40, "53 ft": b53}); out["washer_boxes"] = {k: round(new / DAYS / v) for k, v in (("40 ft", b40), ("53 ft", b53))}; print("   boxes out a day", out["washer_boxes"])
say("price of 12 million more, $B", f"{(new - NOW) * LG_USD / LG_UNITS / 1e9:.1f} at LG's price per machine; 2 to 5 (guess)")
STEEL_LB, ALL_LB = 90, 160                      # in one washer, guess
tin = new * ALL_LB / 2000; out["washer_in"] = round(tin / DAYS / 29.2); say("parts and metal in, boxes a day", f"{out['washer_in']} at 29 tons each"); say("steel, short tons a year", f"{new * STEEL_LB / 2000:,.0f} = {new * STEEL_LB / 2000 / 10e6:.0%} of our mill")

print("MOTORS, SAME SITE")
CARS, SPARES = 4333 * 4, 19065                  # work/build-planner/numbers.json
big = 1e6                                       # vehicle-size motors a year, a little over VW Kassel's 850,000 (https://www.volkswagen-group.com/en/press-releases/volkswagen-group-achieves-global-milestone-with-5-million-electric-drives-produced-app550-sets-the-benchmark-20166): our choice
say("big motors a year", f"{big:,.0f}; every car on the line needs {SPARES:,} with spares, {SPARES / big * 52:.0f} week's work"); small = new
tons = big * 125 / 2000 + small * 10 / 2000; out["motor_boxes"] = round(tons / DAYS / 20) + round(big * 125 / 2000 / DAYS / 20); say("motor metal in and big motors out", f"{out['motor_boxes']} boxes a day (125 lb and 10 lb a motor, guess)")

print("OTHER CONSUMER GOODS, SAME SITE"); out["goods_boxes"] = [40, 120, 250]; print("   boxes a day", out["goods_boxes"], "(guess: two plants the size of Sofidel Circleville)")

print("AMAZON, FIVE CENTERS AND FIVE FACTORY SITES")
out["amazon_boxes"] = [150, 400, 850]; say("sites", "five centers of about 3 million sq ft on 120 acres, five factory sites of about 1 million sq ft (guess)")
print("   53 ft boxes a day between cities", out["amazon_boxes"], "(guess, work/chatgpt/mega_amazon.answer.md)")

print("ALL OF IT ON THE LINE, BOXES A DAY")
mega = json.load(open(os.path.join(HERE, "..", "factory-planner", "numbers.json"), encoding="utf-8")).get("mega", {})
Y = 350 / DAYS                                  # the factory planner counted the mill (391 out, 85 in) and the chips (72) over 350 days; ours is a 300-day year (blind check)
rows = [("steel mill, out and in", round(391 * Y) + round(85 * Y)), ("chips and wafers", round(72 * Y)), ("washers out", out["washer_boxes"]["53 ft"]), ("Whirlpool parts in", out["washer_in"]), ("motors", out["motor_boxes"]), ("other consumer goods", 120), ("Amazon", 400)]
for k, v in rows: print(f"   {k:<26s} {v:5d}")
tot = sum(v for _, v in rows); out["all_boxes"] = tot; print(f"   {'together':<26s} {tot:5d}   = {tot / 10000:.0%} of 10,000. 1,240 of today's freight could ride too (guess), and 92 are named")

print("WATER: COLUMBUS REUSE PLANT AND PIPES")
Q = {"mill": (15, 39, 1050), "chips": (22, 35, 1130)}   # million gallons a day, miles, height of the far end in ft (Columbus Southerly about 690; heights are guesses from maps)
pipe_cost = {30: 4.5, 36: 5.5, 48: 7.2}                 # $ million a mile: 48 in from a 2022 Michigan contract, the others guesses (work/chatgpt/mega_water.answer.md)
cost = mw = 0
for k, (q, mi, top) in Q.items():
    d = 30 if k == "mill" else 36; cfs = q * 1.547; v = cfs / (math.pi / 4 * (d / 12) ** 2)
    hf = 10.44 * mi * 5280 * (q * 694.4) ** 1.852 / (120 ** 1.852 * d ** 4.8655)     # Hazen-Williams, rough pipe 120
    p = cfs * 62.4 * (hf + top - 690) / 550 / .75 * .7457 / 1000; mw += p; cost += mi * pipe_cost[d]
    print(f"   {k}: {d} in pipe, {mi} miles, {v:.1f} ft a second, lift {hf + top - 690:,.0f} ft, {p:.1f} MW of pumps")
plant = 907 * (37 / 130) ** .7 * 1.35                   # Orange County: 130 million gallons a day for $907 million over three stages, scaled down, then 35% for later prices (guess)
out["water_musd"] = [round((cost + plant) * f, -1) for f in (.6, 1, 2)]; out["water_pump_mw"] = round(mw, 1); print(f"   pipes ${cost:,.0f}M, cleaning plant ${plant:,.0f}M, all ${cost + plant:,.0f}M ({(cost + plant) * .6:,.0f} to {(cost + plant) * 2:,.0f}, guess)")

print("POWER TRUNK FROM PERRY")
ALL, MILL, M1, M2 = 3351, 1137, 45 + (227 - 114.6), 114.6 - 40.5     # MW with one reactor down; MW at the mill at its peak; miles to New Albany (45 off the line, guess) and on to the mill
lines = lambda mw, each: math.ceil(mw / each) + 1                    # enough lines, and one to spare
for name, each, usd in (("overhead 345 kV", 1841, (5.9,)), ("buried direct current", 1250, (17.7,)), ("superconducting, built price", 5000, (31.2,))):
    a, b = lines(ALL, each), lines(MILL, each); c = [(M1 * a + M2 * b) * u / 1000 for u in usd]
    out[name] = [round(x, 1) for x in c]; print(f"   {name:<26s} {a} lines, then {b}: $" + " to $".join(f"{x:.1f}B" for x in c))
PAIR = 13 * 12.2 / 8                                                 # the paper's price for TWO 5,000 MW cables in one trench, $13 million a mile in 2010 dollars (one is $8 million), brought to 2026 the way costs.py did
out["superconducting, on paper"] = [round((M1 + M2) * PAIR / 1000, 1)]; out["trunk_mi"] = round(M1 + M2)
print(f"   superconducting on paper  2 cables: ${(M1 + M2) * PAIR / 1000:.1f}B or more: a 2010 cable maker's price for a 1,000 mile line, and the stations at each end cost the same on a short one")
print("   The only built price is a 50 MW cable 1 km long, so the $14.4B is a warning, not an estimate. Nobody has built one this size: it beats buried cable on paper only (audit 2, row 3)")
print(f"   {M1 + M2:.0f} miles. Prices a mile: work/lead/power_route/results/costs.txt. Cooling {2 * (M1 + M2) * 1609 * 1.75 * 15 / 1e6:.0f} MW, {2 * (M1 + M2) * 1609 * 1.75 * 15 / 1e6 / ALL:.1%} of what it carries")
json.dump(out, open(os.path.join(HERE, "mega2.json"), "w"), indent=1)
