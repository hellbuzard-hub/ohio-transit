"""What to build first: the order for 24 automated factories, the steel mill, robots from Texas, the reactors and the line, so that no link waits for another.
Run: python3 work/build-planner/factories_first.py     (about 25 seconds; add --fresh to copy the lead's newest files first)
Reads a copy of the lead's work/lead/china files kept in data/inputs, the older people counts and my own results.json. Writes factories_first.json and the page factories_first.md beside it, and nothing anywhere else. Change the page's words here, not in the page.
Three numbers in a row are always low, likely, high. "guess" means nobody measured it. Dates are years: 2029.5 is the middle of 2029. "Points" are % cheaper than a rival's box at the same door."""
import contextlib, io, json, os, shutil, sys, time
from math import sqrt
sys.dont_write_bytecode = True
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H); IN = os.path.join(H, "data", "inputs"); HC = os.path.join(IN, "lead", "china")
FILES = [("lead", "china", f) for f in sorted(os.listdir(os.path.join(W, "lead", "china"))) if f.endswith((".py", ".json"))] + [("law-and-permits", f) for f in ("taxes.py", "taxes.json", "own_land_sums.json")] + [("law-and-permits", "sources", f) for f in ("us_from_china_2025_hs6.json", "tax_lines_by_code.json")] + [("lead", "route", "route.json")]
if "--fresh" in sys.argv or not os.path.exists(os.path.join(HC, "reach.py")):      # copy the newest files the lead's sums need
    for f in FILES: os.makedirs(os.path.join(IN, *f[:-1]), exist_ok=True); shutil.copy2(os.path.join(W, *f), os.path.join(IN, *f))
FILES = [f for f in FILES if os.path.exists(os.path.join(IN, *f))]
sys.path.insert(0, HC); os.environ["DRY"] = "1"; del sys.argv[1:]     # with DRY set, reach.py writes nothing; and it takes a word after its name for a file
import beat as T, flows24 as F24                                      # the lead's sums, from the copy
with contextlib.redirect_stdout(io.StringIO()): import reach as RE    # his doors, state by state
J = lambda *p: json.load(open(os.path.join(IN if p in FILES else W, *p), encoding="utf-8"))
FA, PW, ML = J("lead", "china", "factories.json"), J("lead", "china", "power.json"), J("lead", "china", "mill.json")
MO, M5, RS, SHEET, SELLERS = J("factory-planner", "mega_out.json"), J("mega-5000", "mega5000.json"), J("build-planner", "results.json"), J("..", "spec", "numbers.json"), J("lead", "china", "rivals.json")
N = 20000; rg = np.random.default_rng(24)
OUT = {"_status": "December 25, 2026. The order to build in, for the 24 factories of flows24.py. Three numbers in a row are low, likely, high. Dates are years with decimals. Everything here is a guess unless a link or another agent's file stands beside it in factories_first.py. Nobody named has agreed to anything.", "inputs_copied": {"/".join(f): time.strftime("%H:%M", time.localtime(os.path.getmtime(os.path.join(IN, *f)))) for f in FILES}}
tri = lambda a, b, c: rg.triangular(a, b, c, N)
q = lambda z, d=1: [round(float(v), d) for v in np.percentile(z, (5, 50, 95))]
crf = lambda r, n: r / (1 - (1 + r) ** -n)                             # the yearly payment on $1 borrowed at rate r for n years
def when(x): return ("early", "mid", "late")[min(2, int((x % 1) * 3))] + f" {int(x)}"
def say(title): print("\n" + title)

# ------------------------------------------------------------------ 1. how long real plants took
REAL = [  # name, ground breaking (or start), first goods, both as years; money; how we know; link
    dict(plant="LG washers, Clarksville, Tennessee", start=2017.65, first=2018.85, musd=360, how="first washers 'last fall' (page opened); ground breaking August 24, 2017 (search text)", link="https://prnewswire.com/news-releases/lg-electronics-cuts-ribbon-on-360-million-home-appliance-factory-in-tennessee-300858786.html"),
    dict(plant="Fuyao car glass in GM's old plant, Moraine, Ohio", start=2014.05, first=2015.8, musd=600, how="counted from the announcement, not from digging; 2,000 workers a year after the first glass (page opened)", link="https://www.wyso.org/news/2016-10-25/fuyao-marks-milestone-at-former-gm-plant"),
    dict(plant="Toto toilets, Morrow, Georgia", start=2023.45, first=2025.8, musd=224, how="building done November 2024, a year more before the first toilets (page opened)", link="https://www.totousa.com/press/toto-opens-224m-georgia-manufacturing-facility"),
    dict(plant="LEGO plastic toys, Chesterfield, Virginia", start=2023.28, first=2027.0, musd=1500, how="ground breaking April 13, 2023; bricks from 2027, still to come (page opened)", link="https://www.lego.com/en-de/aboutus/news/2025/october/lego-manufacturing-virginia-reaches-major-construction-milestone-at-new-u-s-factory-ahead-of-2027-opening"),
    dict(plant="Steel Dynamics mill, Sinton, Texas, 3 million tons", start=2020.1, first=2022.09, musd=1900, how="first coil about February 1, 2022 (search text); over 80% busy only at the end of 2024 (page opened)", busy80=2024.87, link="https://www.steelmarketupdate.com/2025/01/23/sdi-bullish-on-sinton-as-capacity-utilization-passes-80-threshold"),
    dict(plant="Nucor mill, Apple Grove, West Virginia, 3 million tons", start=2023.8, first=2026.99, musd=4000, how="ground breaking October 20, 2023 and up to 2,000 builders (page opened); start planned for the end of 2026 (search text)", link="https://www.energy.senate.gov/2023/10/manchin-celebrates-groundbreaking-of-nucor-steel-s-3-billion-mason-county-sheet-mill"),
    dict(plant="Big River Steel, Osceola, Arkansas, first half 1.65 million tons", start=2014.7, first=2017.0, musd=1300, how="search text only. The second half took about 24 months more, opened November 18, 2020 and cost $716 million", link="https://www.aist.org/AIST/aist/AIST/SteelNews/FOR-IMMEDIATE-RELEASE_3.pdf"),
    dict(plant="Vogtle reactors 3 and 4, Georgia", start=2009.5, first=2023.55, musd=30000, how="site work 2009; planned for 2016 at $14 billion; ran July 2023 and April 2024 (page opened)", link="https://www.eia.gov/todayinenergy/detail.php?id=61963")]
say("REAL PLANTS, months from ground breaking to first goods")
for r in REAL: r["months"] = round(12 * (r["first"] - r["start"])); print(f"  {r['plant']:62s} {r['months']:4d}   ${r['musd']:,} million")
OUT["real_plants"] = REAL

# ------------------------------------------------------------------ 2. what each good stands on, and which plants go first
ONE, KGT, SAVED = F24.ONE, 907.185, T.rg.bit_generator.state; NEAR = np.array([s["miles"] < 500 for s in RE.ST]); PART = RE.SHARE; RUNS = {}
NOW = dict(S2=T.S1, R2=T.R1, KG_OURS=T.KG_US)                          # today's robots and bought steel, put into the lead's sum for the whole plan
def lead(g, **swap):
    """The lead's own sum for one good, with some of its prices changed: his results, and the 20,000 draws behind them. The same draws every time."""
    key = (g, tuple((k, id(v) if isinstance(v, np.ndarray) else v) for k, v in swap.items()))
    if key not in RUNS:
        old = {k: getattr(T, k) for k in swap}; T.rg.bit_generator.state = SAVED
        for k, v in swap.items(): setattr(T, k, v)
        RUNS[key] = T.run(g, draws=True)
        for k, v in old.items(): setattr(T, k, v)
    return RUNS[key]
def taxed(g, who, tax, r):
    """The import tax on the price our customs sees. The older taxes are only on China. Vietnam pays the 12.5% of July 2026, and 25% on wood-framed sofas (the lead's rival_tax)."""
    return {"none": 0, "older": r["tax"][0], "today": r["tax"][1]}[tax] if who == "China" else 0 if tax in ("none", "older") else T.rival_tax(T.G[g][0])
def port_price(g, d, who, answers, swap):
    """A box of the rival's goods at its own port. Vietnam is counted as a country that pays half of China's wages (the lead's guess). answers: the rival buys the same robots and cuts its price a tenth."""
    if who == "China": return d["hit"] if answers else d["port"]
    # beat.py's own line for Vietnam's answer (hitv) leaves its price where China's pay had it: it forgets to take off the half that Vietnam doesn't pay. This is the same sum with that half taken off
    m, l, o = T.G[g][1]; pay = d["port"] * T.COST_IN_V.get(g, T.ANY) * l / (m + l + o); s = swap.get("S2", T.S2) * T.HAND.get(g, 1.0); half = d["port"] - .5 * pay
    return .9 * half - .5 * pay * s + (d["hit"] - .9 * d["port"] + pay * s) if answers else half      # the last bracket is what the robots cost
def doors(g, who, tax, answers, **swap):
    """Points under the rival's box: [at a door in Ohio, at the average door within 500 miles, at the average American's door, share of Americans in states Ohio wins 3 times in 4]."""
    r, d = lead(g, **swap); p = port_price(g, d, who, answers, swap); ours = d["gate"] + d["parts"][{"none": 0, "older": 1, "today": 2}[tax]]; box = p * (1 + taxed(g, who, tax, r) * d["declared"] / d["port"]) + d["fees"] + d["sea"]
    z = [(100 * (1 - (ours + s["from_ohio"]) / (box - 4000 + s["from_china"]))) for s in RE.ST]; mid = np.array([np.median(x) for x in z]); won = np.array([(x > 0).mean() >= .75 for x in z])
    return [round(float(v), 1) for v in (np.median(100 * (1 - (ours + T.TRUCK) / (box + T.IN))), (mid * PART)[NEAR].sum() / PART[NEAR].sum(), (mid * PART).sum())] + [round(float(PART[won].sum()), 2)]
B = {g: lead(g)[0] for g in dict.fromkeys([*F24.MIX, "Washers and dryers"])}      # the lead's sum made again from the copy. The next line sizes the 24 the way his factories.py does
SUM = lambda key: sum(n * ONE * B[g][key] for g, n in F24.MIX.items()); NEW = dict(people=SUM("people_hours") / (42 * 52 * .89), people_today_way=SUM("hours_today") / 2000, robots=SUM("robot_hours") / 7000 * 1.1, steel_tons=SUM("steel_kg") / KGT)
OUT["against_the_leads_file"] = {k: dict(here=round(v), his_factories_json=round(FA[k])) for k, v in NEW.items()}; assert all(abs(v / FA[k] - 1) < .02 for k, v in NEW.items()), OUT["against_the_leads_file"]
goods = {}; say("POINTS UNDER CHINA'S BOX WHEN CHINA BUYS THE SAME ROBOTS AND CUTS ITS PRICE A TENTH: Ohio door / within 500 miles / average American (share of Americans won)")
f4 = lambda z: "{:+5.1f}/{:+5.1f}/{:+5.1f} ({:3.0%})".format(*z)
for g, n in F24.MIX.items():
    a, (b, _) = B[g], lead(g, KG_OURS=T.KG_US); full = a["grid"][3][0][0][0]; sizes = [1] * int(n) + ([n % 1] if n % 1 else [])
    d = dict(group=g, plants=len(sizes), full_size=n, tax_needed=F24.REACH[g]["tax needed"], import_tax_older_only=round(a["tax"][0], 3), import_tax_today=round(a["tax"][1], 3),
             china_answers={w: {t: doors(g, "China", t, True, **sw) for t in ("none", "older", "today")} for w, sw in (("todays_robots", NOW), ("whole_plan", {}))}, china_stands_still={w: {t: doors(g, "China", t, False, **sw) for t in ("none", "older", "today")} for w, sw in (("todays_robots", NOW), ("whole_plan", {}))},
             vietnam={w: {h: {t: doors(g, "Vietnam", t, h == "answers", **sw) for t in ("older", "today")} for h in ("stands_still", "answers")} for w, sw in (("todays_robots", NOW), ("whole_plan", {}))}, who_sells_it_to_america_pct={c: round(100 * SELLERS[g][c] / SELLERS[g]["World"]) for c in ("China", "Vietnam", "Mexico", "Canada")},
             cost_without=dict(texas_robots=round(full - a["grid"][2][0][0][0], 1), our_mill=round(full - b["grid"][3][0][0][0], 1), our_line=round(a["ride at cost adds"], 1), parts_makers_near=round(full - a["hard"]["parts cost 20% more"]["cheaper"][1], 1)),
             steel_kg_a_box=round(a["steel_kg"]), steel_tons=round(n * ONE * a["steel_kg"] / KGT), factory_musd=[round(v * n) for v in a["factory_musd"]], china_landed=round(a["china"][1]))
    k = g[0].lower() + g[1:]; d["_sizes"] = sizes; goods[k] = d; c = d["cost_without"]; print(f"  {k:34s}{n:4.1f}  tax needed {d['tax_needed']:.0%}, older {d['import_tax_older_only']:.0%}, today {d['import_tax_today']:.0%} | today's robots, older taxes {f4(d['china_answers']['todays_robots']['older'])} | whole plan, older {f4(d['china_answers']['whole_plan']['older'])}, today's {f4(d['china_answers']['whole_plan']['today'])} | missing: robots {c['texas_robots']:4.1f} mill {c['our_mill']:4.1f} line {c['our_line']:4.1f} parts {c['parts_makers_near']:4.1f}")
print("  the same against Vietnam, whole plan, today's taxes: stands still | answers")
for k, d in goods.items(): v = d["vietnam"]["whole_plan"]; print(f"  {k:34s} {f4(v['stands_still']['today'])} | {f4(v['answers']['today'])}   sells us {d['who_sells_it_to_america_pct']}")
# the order, by the import tax each kind needs to win half of America (3 draws in 4) when China answers. 1 = the older taxes of 2018 and 2019 cover it; 2 = they fall short, but the average American's door is still won; 3 = only today's taxes cover it; 4 = not even those
AVG = lambda k, t: goods[k]["china_answers"]["whole_plan"][t][2]
for k, d in goods.items(): d["stands"] = 1 if d["tax_needed"] <= d["import_tax_older_only"] else 2 if AVG(k, "older") > 0 else 3 if d["tax_needed"] <= d["import_tax_today"] else 4
best = sorted(goods, key=lambda k: (goods[k]["stands"], goods[k]["tax_needed"])); print("  the order:", {k: (goods[k]["stands"], goods[k]["tax_needed"]) for k in best})
PROVE = sorted((k for k in goods if .5 in goods[k]["_sizes"]), key=lambda k: -goods[k]["full_size"])[:2]      # of the kinds with a half-size plant, the two that stand for the most plants
CAP_ = {n.split(" County")[0].split(" Counties")[0]: v for n, v in zip(F24.PARKS, F24.PLAN)}; HOUSES = dict(zip(CAP_, F24.PLANTS)); left = {k: list(d["_sizes"]) for k, d in goods.items()}; PLANTS = []
def place(w, k, s, parks): p = next(p for p in parks if CAP_[p] >= s); CAP_[p] -= s; HOUSES[p] -= 1; left[k].remove(s); PLANTS.append((w, k, s, p))
AM = "Ashland and Medina"
for k in PROVE: place(0, k, .5, [AM])                                  # the two proving factories
for k in [*PROVE, *[k for k in best if k not in PROVE]]:               # the first park takes one full-size plant of each kind, the two proven kinds first
    if 1 in left[k] and CAP_["Fayette"] >= 1 and goods[k]["stands"] < 3: place(1, k, 1, ["Fayette"])
for w, ok in ((2, (1, 2)), (3, (3, 4))):
    for k in best:
        if goods[k]["stands"] in ok:
            for s in list(left[k]): place(w, k, s, [AM] if s < 1 else ["Morrow", "Clinton", AM])
assert len(PLANTS) == F24.COUNT and not any(CAP_.values()) and not any(HOUSES.values()), (CAP_, HOUSES)      # every park is as full as the lead's plan has it
WAVES = (0, 1, 2, 3); each = lambda w: [(k, s) for w_, k, s, _ in PLANTS if w_ == w]; PARK = {w: list(dict.fromkeys(p for w_, _, _, p in PLANTS if w_ == w)) for w in WAVES}; part = lambda w, f: sum(s * f(k) for k, s in each(w)); WV = {w: list(dict.fromkeys(k for k, _ in each(w))) for w in WAVES}; count = lambda w, k: sum(1 for k_, _ in each(w) if k_ == k)
PL = {w: len(each(w)) for w in WAVES}; FS = {w: part(w, lambda k: 1) for w in WAVES}; COST = {w: [round(part(w, lambda k: B[goods[k]["group"]]["factory_musd"][i])) for i in (0, 1, 2)] for w in WAVES}; steel = {w: round(part(w, lambda k: goods[k]["steel_kg_a_box"] * ONE / KGT)) for w in WAVES}; LAST = WV[3]; EARLY = [k for k in best if k not in LAST]; assert LAST == ["sofas and padded chairs"], LAST
OUT["waves"] = {w: dict(parks=PARK[w], goods={k: count(w, k) for k in WV[w]}, plants=PL[w], full_size=FS[w], steel_tons=steel[w], factories_musd=COST[w]) for w in WAVES}; OUT["counts"] = dict(proving=PL[0], first_park=PL[1], all_but_the_sofas=PL[0] + PL[1] + PL[2], sofas=PL[3], all=len(PLANTS)); print("  waves:", json.dumps(OUT["waves"]), OUT["counts"])
for k, d in goods.items(): del d["_sizes"]; d["waves"] = [w for w in WAVES if k in WV[w]]; d["parks"] = list(dict.fromkeys(p for _, k_, _, p in PLANTS if k_ == k))
OUT["goods"] = goods
# how sure each kind is at the average American's door, with the whole plan running and China answering
SURE = {"either way": [k for k in goods if AVG(k, "older") > 0], "if today's taxes stay": [k for k in goods if AVG(k, "older") <= 0 < AVG(k, "today")], "behind": [k for k in goods if AVG(k, "today") <= 0]}; spread = lambda z: [min(z, default=0), max(z, default=0)]
OUT["how_sure_when_china_answers"] = {c: dict(note="points at the average American's door", goods={k: dict(older_taxes_only=AVG(k, "older"), todays_taxes=AVG(k, "today")) for k in ks}, plants=sum(goods[k]["plants"] for k in ks), points_older_taxes_only=spread([AVG(k, "older") for k in ks]), points_todays_taxes=spread([AVG(k, "today") for k in ks])) for c, ks in SURE.items()}
# Vietnam: the kinds in which it sells us more than China does
PCT = lambda k: goods[k]["who_sells_it_to_america_pct"]; VN = [k for k in best if PCT(k)["Vietnam"] > PCT(k)["China"]]; vn = lambda h, t: {k: goods[k]["vietnam"]["whole_plan"][h][t][2] for k in VN}
OUT["vietnam"] = dict(sells_more_than_china=VN, full_size_plants=sum(goods[k]["full_size"] for k in VN), share_of_our_imports_pct={k: PCT(k) for k in goods}, tax_today={k: round(taxed(goods[k]["group"], "Vietnam", "today", None), 3) for k in VN}, points_at_the_average_door=dict(stands_still_todays_taxes=vn("stands_still", "today"), answers_todays_taxes=vn("answers", "today"), stands_still_no_tax_on_vietnam=vn("stands_still", "older"), answers_no_tax_on_vietnam=vn("answers", "older")), note="whole plan running. Vietnam is counted as paying half of China's wages (the lead's guess). The older taxes don't touch it. 'answers' uses my own line, not beat.py's hitv, which is too kind to us by about 45% of China's pay", all_seven_answer_todays_taxes={k: goods[k]["vietnam"]["whole_plan"]["answers"]["today"][2] for k in goods}, all_seven_stand_still_todays_taxes={k: goods[k]["vietnam"]["whole_plan"]["stands_still"]["today"][2] for k in goods}); print("  Vietnam:", json.dumps(OUT["vietnam"]))
# the two proving factories, and the odds at the first gate, straight from the draws: today's robots, bought steel, trucks, a door in Ohio, rivals standing still
G_ = {k: goods[k]["group"] for k in PROVE}; PASS, STOP = 12, 5
OUT["proving"] = dict(goods=PROVE, place="standing buildings in Ashland and Medina Counties; none is picked", size="half of a full-size plant each, 9,125 forty-foot boxes a year", boxes_a_year=ONE, musd=[round(sum(B[g]["factory_musd"][i] for g in G_.values()) / 2) for i in (0, 1, 2)], sales_musd=round(sum(B[g]["china"][1] for g in G_.values()) * ONE / 2 / 1e6))
OUT["gate_1_odds"] = {}; GO_ = []
for k, g in G_.items():
    r, d = lead(g, **NOW); ours = d["gate"] + T.TRUCK; land = lambda who, t: port_price(g, d, who, False, NOW) * (1 + taxed(g, who, t, r) * d["declared"] / d["port"]) + T.BOX + T.IN + d["fees"]; a = 100 * (1 - (ours + d["parts"][1]) / land("China", "older")); v = 100 * (1 - (ours + d["parts"][2]) / land("Vietnam", "today")); z = goods[k]["china_answers"]["todays_robots"]["older"]
    GO_.append((a >= PASS) & (v >= 0)); OUT["gate_1_odds"][k] = dict(expected_points_under_china_older_taxes=round(float(np.median(a)), 1), expected_points_under_vietnam_todays_tax=round(float(np.median(v)), 1), beats_china_by_12=round(float((a >= PASS).mean()), 2), level_with_vietnam=round(float((v >= 0).mean()), 2), go=round(float(((a >= PASS) & (v >= 0)).mean()), 2), stop=round(float((a < STOP).mean()), 2), chinas_answer_is_worth_points=round(goods[k]["china_stands_still"]["todays_robots"]["older"][0] - z[0], 1), the_trip_within_500_miles_costs_points=round(z[0] - z[1], 1))
OUT["gate_1_together"] = dict(both=round(float((GO_[0] & GO_[1]).mean()), 2), at_least_one=round(float((GO_[0] | GO_[1]).mean()), 2), note="added by the lead: the two factories share the same draws for robots and power, so their luck goes together")
print("  proving:", OUT["proving"], OUT["gate_1_together"], "\n  gate 1 odds (go: 12 points or more under China with only the older taxes, and level with Vietnam's box with today's tax; stop: under 5):", OUT["gate_1_odds"])
# how much must be won: each kind's plants against everything America imports of it (the lead's rule: at most a third of what the states we win buy abroad)
OUT["share_of_imports_to_win"] = {k: dict(we_import_musd=round(B[d["group"]]["world_musd"]), our_plants_musd=round(d["full_size"] * ONE * B[d["group"]]["declared"] / 1e6), pct=round(100 * d["full_size"] * ONE * B[d["group"]]["declared"] / 1e6 / B[d["group"]]["world_musd"])) for k, d in goods.items()}
six = set(WV[0] + WV[1]); OUT["proving_and_first_park_must_win_pct"] = round(100 * sum(s * ONE * B[goods[k]["group"]]["declared"] / 1e6 for w in (0, 1) for k, s in each(w)) / sum(B[goods[k]["group"]]["world_musd"] for k in six)); print("  share of all imports to win:", {k: v["pct"] for k, v in OUT["share_of_imports_to_win"].items()}, "; the first", PL[0] + PL[1], "plants:", OUT["proving_and_first_park_must_win_pct"], "%")
# the dearest steel the sofas can live with at the average American's door, robots from Texas at work, China answering
def dearest(k, t): z = [doors(goods[k]["group"], "China", t, True, KG_OURS=v / KGT)[2] for v in (700, 1000, 1300, 1600)]; return "not even at $700 a ton" if z[0] < 0 else "still ahead at $1,600 a ton" if z[-1] > 0 else f"${np.interp(0, [-v for v in z], (700, 1000, 1300, 1600)):,.0f} a ton"
OUT["steel_price_the_goods_can_live_with"] = {k: {"only the older import taxes": dearest(k, "older"), "today's import taxes": dearest(k, "today")} for k in LAST}; print("  dearest steel at which sofas are level with China at the average door:", OUT["steel_price_the_goods_can_live_with"])

# ------------------------------------------------------------------ 3. the dates
COMMON = rg.standard_normal(N)
def spot(u, a, b, c): k = (b - a) / (c - a); return np.where(u < k, a + np.sqrt(u * (c - a) * (b - a)), c - np.sqrt((1 - u) * (c - a) * (c - b)))
def dur(a, b, c, fast=False):
    """A length of time. Half of its luck is shared by the whole plan (guess): when one step runs late, the others tend to."""
    u = (np.argsort(np.argsort(sqrt(.5) * COMMON + sqrt(.5) * rg.standard_normal(N))) + .5) / N; return spot(1 - u if fast else u, a, b, c)
START = 2027.0; money = lambda: dur(.1, .25, .6)                       # raise the money once a gate is passed (guess)
kiln = lambda: dur(1.8, 2.3, 3.3); plain = lambda: dur(1.1, 1.7, 3.5)  # dig to first goods, years. Glass furnaces: as long as Toto's kilns, 2.3. The rest: LG 1.2, LEGO's far larger plant 3.8 (between is a guess)
FURNACE = lambda k: "glass" in k or "bottles and jars" in k; digs = lambda k: 2.3 if FURNACE(k) else 1.7; build = lambda k: kiln() if FURNACE(k) else plain()
D = {}; ALL_BUT, ALL_24 = f"{len(PLANTS) - PL[3]} plants open, all but the sofas", f"all {len(PLANTS)} plants open"
D["buyers signed for both proving factories"] = START + dur(.5, .9, 1.6)                                   # guess
fit = [D["buyers signed for both proving factories"] + dur(1.0, 1.4, 2.1) for _ in PROVE]                   # a standing building: Fuyao took 1.75 from the announcement
D["proving factories, first goods"] = np.minimum(*fit); D["proving factories, both running"] = np.maximum(*fit)
OPEN = [(0, k, .5, f) for k, f in zip(PROVE, fit)]
D["gate 1: a year of measured cost"] = D["proving factories, both running"] + dur(1.1, 1.4, 2.0)             # learn to run it, then twelve months of books (guess)
papers = D["buyers signed for both proving factories"] + dur(1.2, 2.0, 3.2)                                 # land, permits and power for the first park go ahead meanwhile: paper is cheap (guess)
# robots from Texas: early robots are being made in California now, first sales outside about the end of 2027, no date for the Texas plant (https://www.notateslaapp.com/news/4866/tesla-officially-begins-optimus-robot-production, opened). When they can do factory work is a guess
D["robots from Texas pass their trial"] = dur(2028.0, 2029.5, 2033.0) + dur(.4, .6, 1.2); D["robots from Texas at work in numbers"] = np.maximum(D["robots from Texas pass their trial"], D["gate 1: a year of measured cost"]) + dur(.5, 1.0, 2.0)
go_ = np.mean([z["go"] for z in OUT["gate_1_odds"].values()]); held = np.where(rg.random(N) < go_, 0, D["robots from Texas pass their trial"])      # as often as the first gate comes out in the middle, the first park waits for the robots' trial
s1 = np.maximum.reduce([D["gate 1: a year of measured cost"], papers, held]) + money(); OPEN += [(1, k, s_, s1 + i * .1 + build(k)) for i, (k, s_) in enumerate(each(1))]
park = np.sort(np.array([o[3] for o in OPEN if o[0] == 1]), axis=0); D["first park, first goods"], D["first park, all its plants"] = park[0], park[-1]
D["gate 2: two park plants busy for six months"] = park[1] + dur(.7, 1.0, 1.6)                               # guess
PACE = dur(3, 5, 8, True)                                                                                     # plants started in a year (guess: buyers set it, for each full-size plant must sell $300 to $600 million of goods a year)
def wave(w, start):
    """Plants of one wave start one after another at PACE. Returns the start of the last one."""
    for i, (k, s_) in enumerate(each(w)): OPEN.append((w, k, s_, start + i / PACE + build(k)))
    return start + max(0, len(each(w)) - 1) / PACE
full = lambda w: np.max([o[3] for o in OPEN if o[0] <= w], axis=0)
end2 = wave(2, D["gate 2: two park plants busy for six months"] + money()); D[ALL_BUT] = full(2)
D["gate 3: two years of China's answer"] = D["first park, first goods"] + dur(2.0, 2.5, 3.5)                 # the sofas live on today's import taxes, so first see how China and the courts behave (guess)
wave(3, np.maximum.reduce([end2 + 1 / PACE, D["gate 3: two years of China's answer"] + money(), D["robots from Texas pass their trial"]])); D["first sofas"] = np.min([o[3] for o in OPEN if o[0] == 3], axis=0); D[ALL_24] = full(3)
# the mill, in halves, on its own clock: our plants take too little steel to be its anchor. An owner first, then buyers; permits side by side. New power at Jeffersonville: the power company says by 2031 (https://www.aes-ohio.com/atlanta-fayette-345kV-transmission-line-project, opened)
D["gate 4: outside buyers signed for the mill's first half"] = START + dur(1.5, 3.0, 5.5); m0 = np.maximum(D["gate 4: outside buyers signed for the mill's first half"], START + dur(2.0, 3.0, 4.5)) + money()      # guesses
D["mill, first coil (1.5 million tons)"] = np.maximum(m0 + dur(1.9, 2.4, 3.3), dur(2030.5, 2031.5, 2034.0) + .3)   # Sinton 2.0, Big River 2.3, Nucor 3.2
busy = D["mill, first coil (1.5 million tons)"] + dur(.9, 1.6, 2.9)                                         # Sinton took 2.8 to pass 80%
D["mill, second half (3 million tons)"] = busy + dur(.2, .7, 2.0) + dur(1.6, 2.0, 2.8)                       # Big River's second half took about 2
D["mill, all three lines (10 million tons)"] = D["mill, second half (3 million tons)"] + dur(.9, 1.6, 2.9) + dur(.5, 1.5, 4.0) + dur(1.9, 2.4, 3.3) + dur(.5, 1.2, 3.0)    # each new line only when the last is busy and the next is sold (guess)
# reactors: paper 5 years and building 7.3 from the older plan (work/factory-planner/mega.py); the high is what Vogtle took from first concrete, 10.4 (search text)
r0 = 2028.0 + dur(0, .3, 1.0) + dur(4, 5, 6); D["reactors, gate before concrete"] = r0; D["first reactor runs"] = r0 + dur(6.7, 7.4, 10.4); D["fourth reactor runs"] = D["first reactor runs"] + dur(.8, 2.5, 5.0)
# the line, on its own land beside I-71: the lead's dates (work/lead/route/dates.py), which are my own formulas with the time to buy the land taken from two real jobs, and the land bought in two lots. The test isn't on that land, so it stays
LD = J("lead", "route", "dates.json")["dates"]; LATER = [round(a - b, 2) for a, b in zip(LD["I-71 opens"], RS["dates"]["I-71 opens"])]
GIVEN = {"line, first test": LD["first test"], "line, digging starts": LD["I-71 starts"], "first line opens": LD["I-71 opens"], "whole line open": LD["branches open, 10,000 a day possible"]}      # since December 26, 2026 the whole line is the first line and its two branches
for k, v in GIVEN.items(): D[k] = dur(*v)
OUT["dates"] = {k: dict(zip(("low", "likely", "high"), [round(x, 2) for x in GIVEN[k]] if k in GIVEN else q(v, 2))) for k, v in D.items()}
for v in OUT["dates"].values(): v["words"] = f"{when(v['likely'])} ({when(v['low'])} to {when(v['high'])})"
say("DATES (1 in 20 earlier, likely, 1 in 20 later; the line's are my own results.json, on its own land)")
for k, v in OUT["dates"].items(): print(f"  {k:58s} {v['low']:8.1f} {v['likely']:8.1f} {v['high']:8.1f}   {v['words']}")
opened = np.array([o[3] for o in OPEN]); size_ = np.array([o[2] for o in OPEN]); assert len(OPEN) == F24.COUNT
at = lambda t: (opened <= t).sum(0); OUT["plants_open"] = {k: q(at(D[k]), 0) for k in ("mill, first coil (1.5 million tons)", "line, digging starts", "first line opens", "first reactor runs")}; OUT["plants_open_by_year"] = {str(y): q(at(y + .5), 0) for y in range(2029, 2046)}
OUT["plants_open"]["on the likely date of the first line"] = q(at(GIVEN["first line opens"][1]), 0)
print("  plants open when:", OUT["plants_open"], "\n  by the middle of the year:", {y: v[1] for y, v in OUT["plants_open_by_year"].items()})
wait = (np.maximum(0, D["first line opens"] - opened) * size_[:, None]).sum(0); truck = (T.TRUCK - T.OURS) * ONE / 1e6; pay = FA["cost_musd"][1] / F24.NF * crf(.08, 15)
OUT["line_on_its_own_land"] = dict(note="the dates above are for our own land beside I-71. In the middle of the highway the line could be sooner by this many years (low, likely, high). Its date for the whole line there still had the loop in it, which was dropped on December 26, 2026", years_later=LATER, middle_of_the_highway=dict(digging=RS["dates"]["I-71 starts"][1], first_line_opens=RS["dates"]["I-71 opens"][1], whole_line_open=RS["dates"]["loop opens, 10,000 a day possible"][1])); print("  the line's own land:", OUT["line_on_its_own_land"])
early_ = FS[0] + FS[1] + FS[2]; OUT["factories_and_the_line"] = dict(line_must_earn_musd=SHEET["upkeep_i71_musd"]["value"], all_24_pay_musd=round(FA["earns_musd"][1]), all_24_pay_musd_range=[round(v) for v in FA["earns_musd"]], all_but_the_sofas_pay_musd=round(FA["earns_musd"][1] * early_ / F24.NF), all_24_share_pct=round(100 * FA["earns_musd"][1] / SHEET["upkeep_i71_musd"]["value"]), boxes_a_day_all_24=round(FA["boxes_on_line"])); print("  for the line's gate:", OUT["factories_and_the_line"])
OUT["before_the_line"] = dict(factory_years=q(wait, 0), trucks_cost_musd_a_factory_year=round(truck, 1), trucks_cost_musd=q(wait * truck, 0), idle_factory_costs_musd_a_year=round(pay, 1)); print("  years of running before the first line opens, full-size factories:", OUT["before_the_line"])

# ------------------------------------------------------------------ 4. the mill's gate, power, and what the wait costs
half1 = 1300 / (1300 + 716); line_busd = MO["steel_cost_busd"][1] * .3; cap = ML["the mill itself, paid back over 15 years"][1]; ton_half = ML["all of it, after the side income"][1] + cap * (half1 * 2 - 1) / .8      # half a line costs 64% of a whole one (Big River). The lead has the mill busy 80% of the time
used = sum((o <= D["mill, first coil (1.5 million tons)"]) * s * ONE * goods[k]["steel_kg_a_box"] / KGT for _, k, s, o in OPEN); mine = sum(steel.values()); assert abs(mine / FA["steel_tons"] - 1) < .02
mill = dict(first_half_busd=round(line_busd * half1, 1), second_half_busd=round(line_busd * (1 - half1), 1), lines_2_and_3_busd=round(MO["steel_cost_busd"][1] - line_busd, 1), a_ton_first_half=round(ton_half), a_ton_full_size=round(ML["all of it, after the side income"][1]), a_ton_full_size_range=[round(v) for v in ML["all of it, after the side income"]], a_ton_60_pct_busy=round(ML["a ton at 60% busy, $"]),
    our_own_plants_tons=dict(when_the_first_half_opens=round(float(np.median(used)), -3), all_24=mine, of_that_sofas=steel[3], pct_of_the_first_half=round(100 * mine / 1.5e6), pct_of_3_million=round(100 * mine / 3e6), pct_of_10_million=round(100 * mine / 10e6)), outside_buyers_must_sign_tons=round(.7 * 1.5e6), outside_if_3_million_at_once=round(.7 * 3e6), outside_if_10_million_at_once=round(.7 * 10e6), note="70% of each piece, sold to outsiders before its money is spent. Our own plants are not counted: they would take 3% of the whole mill", us_price_now=ML["us_price"], price_may_2025=ML["price May 2025"], price_september_2024=ML["price September 2024"],
    mw_average_first_half=round(MO["steel_mw_avg"][1] * .15), mw_peak_first_half=round(MO["steel_mw_peak"][1] * .15), water_mgd_first_half=round(MO["steel_water_supply_mgd"][1] * .15, 1), steel_saved_musd_a_year=round(mine * (ML["us_price"] - ton_half) / 1e6), if_nobody_signs=f"leave it out: sofas lose {goods[LAST[0]]['cost_without']['our_mill']} points, the other kinds {max(goods[k]['cost_without']['our_mill'] for k in EARLY)} at most")
OUT["mill"] = mill; say("MILL"); print(" ", mill)
rate = tri(.05, .065, .09); nuke = (tri(6200, 9300, 11625) * 1.23 * crf(rate, 40) / (8760 * .92) * 1000 + tri(25, 32, 40)) ; grid = tri(80, 102.4, 140)     # $ a MWh. Reactors: MIT's price (mega_out.json), interest while building, 40 years, running cost (guess). Grid: Ohio factories paid $102.40 in 2026 to October (https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_06_b, opened by the money agent; range guess)
mwh = PW["gwh"] * 1000 / (F24.NF * ONE); landed = np.average([goods[k]["china_landed"] for k in goods], weights=[goods[k]["full_size"] for k in goods]); gap = 100 * (nuke - grid) * mwh / landed
line_mw = J("lead", "legs", "power", "line_power.json")["avg_mw"][1]; unit = MO["nuclear_mw"] / MO["reactors"]; small = PW["avg_mw"] + .3 * MO["steel_mw_avg"][1] + line_mw; big = PW["avg_mw"] + MO["steel_mw_avg"][1] + line_mw
OUT["who_needs_the_reactors"] = dict(one_reactor_mw=round(unit), factories_line_and_3_million_ton_mill_mw=round(small), share_of_one_reactor=round(small / unit, 2), factories_line_and_whole_mill_mw=round(big), chip_plants_mw=round(MO["chip_mw_avg"][1]))
MW = {k: PW["mw"][d["group"]] / d["full_size"] for k, d in goods.items()}; mw1 = part(1, lambda k: MW[k])      # the lead now has the power of each kind
OUT["power"] = dict(reactor_usd_a_mwh=q(nuke, 0), grid_usd_a_mwh=q(grid, 0), mwh_a_box=round(mwh, 1), reactors_cost_the_goods_points=q(gap, 1), chance_reactor_power_is_dearer=round(float((nuke > grid).mean()), 2), factories_mw=[PW["avg_mw"], PW["peak_mw"]], factories_and_first_half_mill_mw=[PW["avg_mw"] + mill["mw_average_first_half"], PW["peak_mw"] + mill["mw_peak_first_half"]], proving_factories_mw=[round(part(0, lambda k: MW[k])), round(part(0, lambda k: MW[k]) * PW["peak_mw"] / PW["avg_mw"])], first_park_mw=[round(mw1), round(mw1 * PW["peak_mw"] / PW["avg_mw"])]); say("POWER"); print(" ", OUT["power"], OUT["who_needs_the_reactors"])
R1H = float(np.median(T.S1)) * sum(d["full_size"] * ONE * B[d["group"]]["hours_today"] * T.HAND.get(d["group"], 1) for d in goods.values()); OUT["robots"] = dict(texas_for_24=round(FA["robots"], -2), todays_robots_for_24=round(R1H / 7500 * 1.1, -2), todays_robots_for_the_proving_two=round(sum(float(np.median(T.S1)) * B[g]["hours_today"] * ONE / 2 * T.HAND.get(g, 1) for g in G_.values()) / 7500 * 1.1, -1), north_america_orders_a_quarter=10989); print("  robots:", OUT["robots"])

# ------------------------------------------------------------------ 5. people
HRS = 42 * 52 * .89                                                    # hours a person works in a year on four crews: 42 a week, a tenth or so away (the lead's)
def hours(g): codes, _, _, us, _ = T.G[g]; tot = sum(v * kg for _, v, kg in codes.values()); return us * T.PLANT * T.PUS * T.BOX * getattr(T, "TRUE", 1) / (sum(t * v * kg for t, v, kg in codes.values()) / tot) / getattr(T, "HOUR", {}).get(g, T.WAGE)
now_, tex_ = 0, 0
for g, n in F24.MIX.items(): h = hours(g); c = T.HAND.get(g, 1.0); now_ = now_ + n * ONE * h * (1 - T.S1 * c) / HRS; tex_ = tex_ + n * ONE * h * (1 - T.S2 * c + T.S2 * c / T.SPEED / 25) / HRS
P24 = dict(plants_as_run_today=round(FA["people_today_way"]), todays_robots=q(now_, 0), texas_robots=[round(float(np.percentile(tex_, 5))), round(FA["people"]), round(float(np.percentile(tex_, 95)))]); assert abs(np.median(tex_) / FA["people"] - 1) < .08
one_now, one_tex = np.median(now_) / F24.NF, FA["people"] / F24.NF; TWO = {t: round(sum(ONE / 2 * float(np.median(hours(g) * (1 - s_ * T.HAND.get(g, 1)))) / HRS for g in G_.values()), -1) for t, s_ in (("todays_robots", T.S1), ("texas_robots", T.S2))}; P24["the_two_proving_factories"] = TWO; P24["one_full_size_plant"] = dict(todays_robots=round(one_now), texas_robots=round(one_tex))
wash = B["Washers and dryers"]; wr = wash["people_hours"] / wash["hours_today"] * 2000 / HRS; wn = 1 - float(np.median(T.S1))
OLD = [  # plant, people in the older plan, share kept with robots from Texas (guess unless it says so), share kept with today's robots, why
    ("Chip plants, eight", MO["chip_workers"], (.75, .88, .95), .95, "Robots already carry the wafers. The people left are technicians and engineers, on four crews now"),
    ("Steel mill, 10 million tons", MO["steel_workers"], None, .75, "The lead's count, 690; the newest mill's rate would give 2,000"),
    ("More washers and dryers at Whirlpool", (9000, 9000, 9000), (.15, wr, wn), wn, "Hands put parts in and move them. The lead's own sum for washers"),
    ("Four reactors", MO["nuclear_workers"], (.9, .95, 1), 1, "Federal rules set the guards and the control room crews"),
    ("Car plant and parts makers", (3500, 6000, 9000), (.3, .45, .8), .8, "Welding and paint are robots now. Final assembly and small parts are hands"),
    ("Food and drinks campus", (900, 2100, 3500), (.3, .45, .7), .75, "Packing, stacking and loading go. Cleaning and food checks stay"),
    ("Data center gear", (500, 1000, 2000), (.3, .5, .8), .8, "Wiring by hand goes slowly"),
    ("Import warehouses", (400, 1000, 1500), (.2, .35, .6), .65, "Unloading boxes and picking are what these robots are sold for"),
    ("Steel users' park", (150, 600, 1200), (.25, .4, .7), .7, "Tube and cutting lines need loaders and minders"),
    ("Paper mill", (120, 220, 350), (.8, .9, 1), 1, "It runs by itself already"),
    ("Lake iron plant", (160, 200, 350), (.8, 1, 1), 1, "Almost nobody lifts anything there now"),
    ("Scrap yards", (80, 150, 250), (.5, .7, .9), .9, "Cranes and sorting go first"),
    ("Farm goods", (20, 40, 80), (.9, 1, 1), 1, "Too small to matter")]
assert abs(sum(o[1][1] for o in OLD) + 3600 - 45010) < 60              # the four makers of bulky goods (3,600) are out: the 24 factories make the same things
rows, tot_old, tot_new = [], 3600, 0
for name, old, keep, soon, why in OLD:
    new = tri(ML["people on the payroll"][0], ML["people on the payroll"][1], ML["Sinton: people at our size"]) if keep is None else (tri(*old) if old[2] > old[0] else old[1]) * tri(*keep)
    mid = ML["people on the payroll"][1] if keep is None else old[1] * keep[1]; tot_old += old[1]; tot_new = tot_new + new; rows.append(dict(plant=name, before=round(old[1]), after=round(mid), after_range=q(new, 0), with_todays_robots=round(old[1] * soon), why=why))
new_likely = sum(r["after"] for r in rows); LINE = SHEET.get("jobs_running", {}).get("value") or round(sum(RS["jobs_run"].values())); CARS = round(RS["jobs_plant"][1])
allp = tot_new + tri(*P24["texas_robots"]); work_ = FA["robots"] / 1.1; mind = work_ * 7000 / 25 / HRS
tech = [round(work_ / k * 4 / .89) for k in (150, 80, 50)]; MOLD = sum(d["plants"] for k, d in goods.items() if "plastic" in k); tools = [round(MOLD * a + (F24.COUNT - MOLD) * b) for a, b in ((20, 5), (40, 10), (60, 18))]     # one robot technician on each shift for 80 working robots (50 to 150); 40 toolmakers at each plant that molds plastic and 10 at the others (guesses)
JOBLESS = 200761                                                       # Ohioans out of work, November 2026: BLS LASST390000000000004, https://api.bls.gov/publicAPI/v1/timeseries/data/LASST390000000000004 (opened)
OUT["people"] = dict(the_24=P24, older_plan=rows, older_plan_total=round(tot_old), older_plan_with_robots=new_likely, older_plan_with_robots_range=q(tot_new, 0), with_the_24=round(new_likely + FA["people"]), with_the_24_range=q(allp, 0), line=LINE, car_plant=CARS, minders_inside_the_24=round(mind), robot_technicians=tech, toolmakers=tools, everyone=round(new_likely + FA["people"] + tech[1] + tools[1] + LINE + CARS),
    share_of_jobless_pct=round(100 * (new_likely + FA["people"]) / JOBLESS), older_share_of_jobless_pct=round(100 * tot_old / JOBLESS), with_todays_robots=round(sum(r["with_todays_robots"] for r in rows) + P24["todays_robots"][1]))
swap = D["robots from Texas at work in numbers"]; pp = {}
for y in range(2028, 2046): t = y + .5; on = opened <= t; per = np.where(swap[None, :] <= t, one_tex, one_now); pp[str(y)] = q((on * size_[:, None] * per).sum(0), -2)
OUT["people"]["at_work_in_the_factories_by_year"] = pp; say("PEOPLE"); print("  the 24:", P24)
for r in rows: print(f"  {r['plant']:40s}{r['before']:8,}{r['after']:8,}   {r['after_range']}")
print({k: v for k, v in OUT["people"].items() if k not in ("the_24", "older_plan")})
# training: July to September 2025, all trades: 26,901 apprentices, 3,652 new, 805 finished (https://dam.assets.ohio.gov/image/upload/v1768241145/jfs.ohio.gov/owd/ApprenticeOhio/AO-Newsletter-Winter-2026.pdf, opened)
yrs = OUT["dates"][ALL_24]["likely"] - OUT["dates"]["proving factories, first goods"]["likely"]; HAVE = dict(mechatronics_technicians=350, electronics_technicians=3260, machinery_mechanics=21950, tool_and_die_makers=5520)      # Ohio, May 2025, BLS; the link to each count is in OUT['sources'], section 8
OUT["training"] = dict(apprentices=26901, finish_a_year=805 * 4, start_a_year=3652 * 4, note="one quarter times four (guess that it is an ordinary quarter); all trades, most of them building trades", need=tech[1] + tools[1], need_a_year=round((tech[1] + tools[1]) / yrs), share_of_finishers_pct=round(100 * (tech[1] + tools[1]) / yrs / (805 * 4), 1), ohio_has=HAVE, technicians_against_mechatronics=round(tech[1] / 350, 1), toolmakers_share_pct=round(100 * tools[1] / 5520)); print("  training:", OUT["training"])

# ------------------------------------------------------------------ 6. building crews by year
YEARS = list(range(2027, 2048)); L = {k: v["likely"] for k, v in OUT["dates"].items()}; crew = {}; JY = (1700, 2500, 3300)      # jobs for a year in each $1,000 million of building, my older rule (build.py, guess)
def put(name, a, b, n):
    """n people on site from date a to date b."""
    crew.setdefault(name, np.zeros(len(YEARS))); crew[name] += np.array([n * max(0, min(b, y + 1) - max(a, y)) for y in YEARS])
put("24 factories", L["proving factories, first goods"] - 1.4, L["proving factories, first goods"], OUT["proving"]["musd"][1] / 1000 * .5 * JY[1] / 1.4)      # the two proving factories: only fitting out
for w, k, sz, o in OPEN[len(PROVE):]: mid = float(np.median(o)); c = B[goods[k]["group"]]["factory_musd"][1] * sz; put("24 factories", mid - digs(k), mid, c / 1000 * .5 * JY[1] / digs(k))      # half of a factory's price is building and fitting out, the rest is machines bought elsewhere (guess)
f1, f2, f3 = L["mill, first coil (1.5 million tons)"], L["mill, second half (3 million tons)"], L["mill, all three lines (10 million tons)"]
put("Steel mill", f1 - 2.4, f1, 1500); put("Steel mill", f2 - 2, f2, 900); put("Steel mill", f3 - 3.6, f3 - 1.2, 2000); put("Steel mill", f3 - 2.4, f3, 2000)      # Nucor said up to 2,000 for one 3-million-ton mill (opened)
put("First line", L["line, digging starts"], L["first line opens"], RS["jobs_I71"][1]); BR_, DG_, at_ = J("lead", "legs", "plan.json")["once_musd"], J("lead", "route", "dates.json"), J("lead", "route", "dates.json")["dates"]["branches start"][1]
for road_, name_ in (("Turnpike", "Cleveland to Toledo"), ("US-35", "Jeffersonville to Dayton")): yr = DG_["years_of_digging"][road_][1]; put("Branches", at_, at_ + yr, BR_[name_][1] / 1000 * JY[1] / yr)      # the two branches (work/lead/legs/plan.py) by the same rule; both start when the first line has run three months
c0 = L["reactors, gate before concrete"]
for d in (0, 3.0):                                                     # two pairs, three years apart (guess). Vogtle had over 9,000 at its peak on one pair (search text)
    for a, b, n in ((0, 1.5, 3000), (1.5, 3, 6000), (3, 6, 9000), (6, 7.4, 5000)): put("Reactors", c0 + d + a, c0 + d + b, n)
for i in range(8): put("Chip plants", 2029 + 1.4 * i, 2029 + 1.4 * i + 4, 3500)            # eight plants, a new one every 17 months, 3,500 builders each for four years (guess)
put("Older projects", 2031, 2041, (M5["cost_musd"][1] - 1000) / 1000 * .5 * JY[1] / 10)      # the ten projects without the bulky-goods makers, spread over ten years (guess)
HAVE_B = 282100; tot = sum(crew.values()); chain = crew["24 factories"] + crew["Steel mill"] + crew["First line"] + crew["Branches"]
late = np.zeros(len(YEARS))
for d in (0, 7.4):                                                     # the second pair only after the first is done
    for a, b, n in ((0, 1.5, 3000), (1.5, 3, 6000), (3, 6, 9000), (6, 7.4, 5000)): late += np.array([n * max(0, min(c0 + d + b, y + 1) - max(c0 + d + a, y)) for y in YEARS])
tot2 = tot - crew["Reactors"] + late
SHARES = {"plants": dict(electricians=.22, pipefitters=.10, ironworkers=.10), "line": dict(electricians=.14, pipefitters=0, ironworkers=.09), "reactors": dict(electricians=.18, pipefitters=.18, ironworkers=.07), "chips": dict(electricians=.25, pipefitters=.22, ironworkers=.04)}      # share of a crew (guess; the line's is my older one)
WHO = {"24 factories": "plants", "Steel mill": "plants", "Older projects": "plants", "First line": "line", "Branches": "line", "Reactors": "reactors", "Chip plants": "chips"}; OHIO = dict(electricians=28950, pipefitters=16390, ironworkers=2290)      # Ohio, May 2025, BLS occupation counts (opened); ironworkers are the structural ones only. Links in OUT['sources'], section 8
trade = {t: sum(crew[k] * SHARES[WHO[k]][t] for k in crew) for t in OHIO}; pk = int(np.argmax(tot)); pc = int(np.argmax(chain))
OUT["builders"] = dict(ohio_construction_jobs=HAVE_B, by_year={str(y): dict({k: round(float(crew[k][i]), -1) for k in crew}, all=round(float(tot[i]), -1)) for i, y in enumerate(YEARS)}, peak=dict(year=YEARS[pk], people=round(float(tot[pk]), -2), share_pct=round(100 * float(tot[pk]) / HAVE_B, 1)), chain_peak=dict(year=YEARS[pc], people=round(float(chain[pc]), -2), share_pct=round(100 * float(chain[pc]) / HAVE_B, 1)),
    peak_if_the_second_reactor_pair_waits_for_the_first=dict(year=YEARS[int(np.argmax(tot2))], people=round(float(tot2.max()), -2), share_pct=round(100 * float(tot2.max()) / HAVE_B, 1), ironworkers=round(float((sum(crew[k] * SHARES[WHO[k]]["ironworkers"] for k in crew if k != "Reactors") + late * SHARES["reactors"]["ironworkers"]).max()), -1)),
    trades_at_their_peak={t: dict(year=YEARS[int(np.argmax(z))], need=round(float(z.max()), -1), ohio_has=OHIO[t], share_pct=round(100 * float(z.max()) / OHIO[t])) for t, z in trade.items()})
say("BUILDERS BY YEAR"); print("  year " + "".join(f"{k[:13]:>15s}" for k in crew) + "            all")
for i, y in enumerate(YEARS): print(f"  {y} " + "".join(f"{crew[k][i]:15,.0f}" for k in crew) + f"{tot[i]:15,.0f}  {100 * tot[i] / HAVE_B:.1f}%")
print({k: v for k, v in OUT["builders"].items() if k != "by_year"})

# ------------------------------------------------------------------ 7. parts and tools
PARTS = {  # US imports in 2025, $ million, and China's share (UN Comtrade, reporter 842, partners 0 and 156); share bought abroad at first, and later (guess); who must come
    "Molds": (2361, .16, .7, .4, "a mold and tool shop, first park"), "Motors": (13705, .11, .8, .6, ""), "Circuit boards and power supplies": (3046 + 18165, (.28 * 3046 + .13 * 18165) / (3046 + 18165), .9, .8, ""), "Woven and coated fabric": (634 + 1031, (.12 * 634 + .13 * 1031) / 1665, .8, .5, "a cut-and-sew shop, with the first sofas"),
    "Hinges, slides and screws": (8547 + 6426, (.28 * 8547 + .18 * 6426) / (8547 + 6426), .7, .4, ""), "Taps and valves": (18665, .17, .6, .5, ""), "Foam": (318, .06, 0, 0, "a foam maker, with the first sofas: a truck of foam is mostly air"), "Plastic pellets": (1332 + 545, .003, 0, 0, ""), "Wood board": (2005 + 1390 + 3523, (.08 * 1390 + .03 * 3523) / 6918, .15, .1, "a board plant within a day's truck ride"),
    "Boxes and wrap": (None, None, 0, 0, "a cardboard box plant, first park"), "Clay, sand, soda ash, paper": (None, None, .1, .1, "")}
MIXP = {  # what one good's bought materials are made of, besides steel, share of their price (guess)
    "Wood tables, desks and shelves": {"Wood board": .55, "Hinges, slides and screws": .25, "Boxes and wrap": .20}, "Sofas and padded chairs": {"Woven and coated fabric": .35, "Foam": .25, "Wood board": .15, "Hinges, slides and screws": .15, "Boxes and wrap": .10}, "Plastic boxes, bottles and bags": {"Plastic pellets": .88, "Boxes and wrap": .12},
    "Vinyl floors": {"Plastic pellets": .85, "Boxes and wrap": .15}, "Bottles and jars": {"Clay, sand, soda ash, paper": .75, "Boxes and wrap": .25}, "Paper cups and boxes": {"Clay, sand, soda ash, paper": .80, "Plastic pellets": .10, "Boxes and wrap": .10}, "Safety glass": {"Clay, sand, soda ash, paper": .90, "Boxes and wrap": .10}}      # safety glass starts from plain sheet glass, counted with the sand
def abroad(only=None, late=False, just=None):
    bill = far = cn = 0
    for w, k, size, _ in PLANTS:
        if only and w not in only: continue
        if just and k != just: continue
        g = goods[k]["group"]; m, l, o = T.G[g][1]; b = size * ONE * (B[g]["value"] * .83 * m / (m + l + o) - goods[k]["steel_kg_a_box"] * .6); mix = MIXP[g]; assert abs(sum(mix.values()) - 1) < 1e-9
        for p, s in mix.items(): bill += b * s; far += b * s * PARTS[p][3 if late else 2]; cn += b * s * PARTS[p][2] * (PARTS[p][1] or 0)
    return bill / 1e6, far / bill, cn / bill
OUT["parts"] = dict(table={k: dict(us_imports_musd=v[0], china_share=None if v[1] is None else round(v[1], 2), abroad_at_first=v[2], abroad_later=v[3], must_come=v[4]) for k, v in PARTS.items()}, bought_parts_musd_a_year=round(abroad()[0], -2), abroad_at_first=dict(all_24=round(abroad()[1], 2), all_but_the_sofas=round(abroad((0, 1, 2))[1], 2), proving=round(abroad((0,))[1], 2)), abroad_at_first_by_kind={k: round(abroad(just=k)[1], 2) for k in goods}, abroad_later=round(abroad(late=True)[1], 2), from_china_if_america_keeps_buying_as_now=round(abroad()[2], 3),
    points_lost_if_parts_cost_20_pct_more=[min(d["cost_without"]["parts_makers_near"] for d in goods.values()), max(d["cost_without"]["parts_makers_near"] for d in goods.values())]); say("PARTS"); print(" ", {k: v for k, v in OUT["parts"].items() if k != "table"})

# ------------------------------------------------------------------ 8. gates, and what a missing link costs
rng = lambda f, ks: spread([f(goods[k]) for k in ks]); miss = lambda what, ks: rng(lambda d: d["cost_without"][what], ks)
OUT["missing_link_costs_points"] = dict(texas_robots=miss("texas_robots", goods), our_mill_all_but_the_sofas=miss("our_mill", EARLY), our_mill_sofas=miss("our_mill", LAST), our_line=miss("our_line", goods), reactors=OUT["power"]["reactors_cost_the_goods_points"], parts_makers_near=miss("parts_makers_near", goods)); print("\n  missing links:", OUT["missing_link_costs_points"])
ML6 = OUT["missing_link_costs_points"]["texas_robots"]; bn = lambda z: [round(v / 1000, 1) for v in z]; ROUTE = J("lead", "route", "route.json")["built"]["own"]; mb = [round(v * .3 * half1, 1) for v in MO["steel_cost_busd"]]; CN_ = OUT["counts"]; OD = OUT["dates"]; FT = OUT["factories_and_the_line"]
SHORT = {"wood tables, desks and shelves": "wood furniture", "sofas and padded chairs": "sofas", "plastic boxes, bottles and bags": "plastic boxes", "bottles and jars": "glass bottles", "paper cups and boxes": "paper cups"}; sh = lambda k: SHORT.get(k, k)
NUM = "no one two three four five six seven eight nine ten eleven twelve".split(); word = lambda n: NUM[n] if n < len(NUM) else str(n); lst = lambda z: "; ".join(z) if any(" and " in x or "," in x for x in z) else " and ".join([", ".join(z[:-1]), z[-1]]) if len(z) > 1 else "".join(z); made = lambda w: lst([sh(k) + (f" ({count(w, k)})" if count(w, k) > 1 else "") for k in WV[w]]); cap1 = lambda t: t[:1].upper() + t[1:]; sited = lambda w: " and ".join(f"{p} ({sum(1 for w_, _, _, p_ in PLANTS if (w_, p_) == (w, p))})" for p in PARK[w])
need_t = mill["outside_buyers_must_sign_tons"]; r_ = lambda v, d: f"{int(v / 10 ** -d + .5) * 10 ** -d:,}"      # half goes up
STEP = [  # what, dates to read, $ billion, what must be true before its money, when to stop, what it runs on until the next link exists
    ("Two proving factories, half size, in standing buildings in Ashland and Medina Counties: " + lst(PROVE), ("proving factories, first goods", "proving factories, both running"), bn(OUT["proving"]["musd"]), "Buyers signed for 70% of three years of goods", "No buyers by the end of 2028", f"Trucks, grid power, bought parts and about {OUT['robots']['todays_robots_for_the_proving_two']:.0f} of today's robots"),
    (f"First park, {' and '.join(PARK[1])}, {PL[1]} plants: {made(1)}", ("gate 1: a year of measured cost", "first park, first goods", "first park, all its plants"), bn(COST[1]), f"A year of measured cost, delivered to the buyers: {PASS} points under China's box with only the older import taxes counted, which leaves room for China's answer, and no dearer than Vietnam's box with today's tax. At {STOP} to {PASS} points: wait until robots from Texas pass their trial, for they bring {ML6[0]:.0f} to {ML6[1]:.0f} more", f"Under {STOP} points", "The same"),
    ("Robots from Texas at work in numbers", ("robots from Texas pass their trial", "robots from Texas at work in numbers"), None, "90 days in a proving factory: 60% of a person's pace, $7 an hour or less, one minder for 25 robots", f"Two trials failed: stay with today's robots, about {P24['one_full_size_plant']['todays_robots']:,} people in a full-size plant, and don't build the sofa plants", "Today's robots"),
    (f"Second wave, {' and '.join(PARK[2])}, {PL[2]} plants: {made(2)}", ("gate 2: two park plants busy for six months", ALL_BUT), bn(COST[2]), "Two plants in the first park 70% busy for six months at the measured cost, and 70% of the new goods sold", "The first park under 50% busy after two years", "Trucks, grid power and bought steel"),
    (f"{cap1(word(PL[3]))} sofa plants, {' and '.join(PARK[3])}", ("gate 3: two years of China's answer", "first sofas", ALL_24), bn(COST[3]), "Two years of China's answer in the stores, robots from Texas at work, and today's import taxes still standing, on Vietnam too", "The newest taxes are struck down: make something else in them, or nothing", "Trucks, grid power and bought steel"),
    ("Steel mill, first half of one line, 1.5 million tons a year", ("gate 4: outside buyers signed for the mill's first half", "mill, first coil (1.5 million tons)"), mb, f"An owner, and outside buyers signed for {need_t:,} tons a year at ${mill['a_ton_first_half']:,} a ton or more for years. Our own plants are not counted. One open price for everyone; power and water signed", "Long contracts under what a ton costs, or no owner: leave the mill out", "Bought steel"),
    ("Steel mill to 3 million tons, then 10 million", ("mill, second half (3 million tons)", "mill, all three lines (10 million tons)"), [round(v * .3 - m, 1) for v, m in zip(MO["steel_cost_busd"], mb)] + [round(v * .7, 1) for v in MO["steel_cost_busd"]], "The last piece 80% busy for a year and 70% of the next one sold to outsiders", "The last piece under 60% busy", "Bought steel"),
    ("The line, on its own land beside I-71", ("line, first test", "line, digging starts", "first line opens", "whole line open"), bn(ROUTE), f"Tests passed and ${SHEET['upkeep_i71_musd']['value']} million a year signed as yearly minimum payments, tied to the siding money and not to the leases. The {len(PLANTS)} factories bring about ${FT['all_24_pay_musd']} million of it", "No digging until both are true", "Trucks, $247 more a box"),
    ("Four reactors at Perry", ("reactors, gate before concrete", "first reactor runs", "fourth reactor runs"), [round(v, 1) for v in MO["nuclear_cost_busd"]], "Paperwork from 2028. Before concrete: buyers, mostly the chip plants, signed for the power", "No signed buyers for one whole reactor", "The grid")]
OUT["plan"] = [dict(step=a, dates={k: OD[k] for k in b}, cost_busd=c, gate=d, stop=e, runs_on_meanwhile=f) for a, b, c, d, e, f in STEP]
OUT["renamed"] = {"dates": {"13 plants open, none needs the mill": f"gone: none of the {len(PLANTS)} needs the mill now. Use '{ALL_BUT}'", "19 plants open, the eight sure goods": ALL_BUT, "first park, all five plants": "first park, all its plants", "gate 3: steel buyers signed": "gate 4: outside buyers signed for the mill's first half", "gate 6: two years of China's answer": "gate 3: two years of China's answer", "reactors, gate 8 before concrete": "reactors, gate before concrete"},
                  "parts.abroad_at_first": {"first_13": "all_but_the_sofas"}, "factories_and_the_line": {"first_13_pay_musd": "all_but_the_sofas_pay_musd", "first_13_share_pct": "all_24_share_pct"}, "counts": {"no_mill": "all_but_the_sofas", "with_steel_goods": "gone"}, "missing_link_costs_points": {"our_mill_first_13": "our_mill_all_but_the_sofas", "our_mill_steel_goods": "our_mill_sofas"}, "wood_market, share_of_chinas_trade_to_win, park_1_must_win_pct_of_chinas_trade": "share_of_imports_to_win, proving_and_first_park_must_win_pct"}
# where the outside numbers come from: links that open the exact series
BLS = "https://api.bls.gov/publicAPI/v1/timeseries/data/"; UN = lambda codes, who: f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2025&reporterCode=842&partnerCode={who}&flowCode=M&cmdCode={','.join(codes)}&motCode=0&customsCode=C00&partner2Code=0"
SRC = OUT["sources"] = {"Ohioans out of work, November 2026": BLS + "LASST390000000000004", "Ohio construction jobs, November 2026": BLS + "SMS39000002000000001", "Ohio electricians, May 2025": BLS + "OEUS390000000000047211101", "Ohio plumbers and pipefitters, May 2025": BLS + "OEUS390000000000047215201",
    "Ohio structural ironworkers, May 2025 (BLS gives no Ohio count for the workers who tie the steel in concrete)": BLS + "OEUS390000000000047222101", "Ohio mechatronics technicians, May 2025": BLS + "OEUS390000000000017302401", "Ohio electronics technicians, May 2025": BLS + "OEUS390000000000017302301", "Ohio machinery mechanics, May 2025": BLS + "OEUS390000000000049904101", "Ohio tool and die makers, May 2025": BLS + "OEUS390000000000051411101",
    "US imports of hinges and screws, fabric and molds by seller, 2025": UN(["8302", "7318", "5903", "5407", "8480"], "0,156"), "US imports of wood furniture, sofas and vinyl floors by seller, 2025": UN([c for k in ("wood tables, desks and shelves", "sofas and padded chairs", "vinyl floors") for c in T.G[goods[k]["group"]][0]], "0,156,704"),
    "US steel price, December 2026 (the lead's link)": "https://uspeb.com/insights/market-updates/steel-market-update-2026-12-03", "US steel price, September 2024 (the lead's link)": "https://steelmarketupdate.com/2024/09/26/us-hr-prices-up-slightly-vs-imports"}
lk = lambda start: next(v for k, v in SRC.items() if k.startswith(start))
with open(os.path.join(H, "factories_first.json"), "w", encoding="utf-8", newline="\n") as fh: json.dump(OUT, fh, indent=1)

# ------------------------------------------------------------------ 9. the page, written from the sums so the two can't drift apart
P, C, G1, ML_, GD = OUT["people"], OUT["builders"], OUT["gate_1_odds"], OUT["missing_link_costs_points"], goods; one, two = PROVE; VT = OUT["vietnam"]["points_at_the_average_door"]
yrs_ = lambda k: f"{int(OD[k]['low'])}–{int(OD[k]['high'] + .05)}"; on = lambda k: OD[k]["words"].split(" (")[0] + f" ({yrs_(k)})"; lik = lambda k: when(OD[k]["likely"]); pts = lambda z, d=0: f"{z[0]:.{d}f} to {z[1]:.{d}f}" if round(z[0], d) != round(z[1], d) else f"{z[0]:.{d}f}"; money_ = lambda w: f"{COST[w][1] / 1000:.1f}"
by = C["by_year"]; yr_ = lambda y, *ks: r_(sum(by[str(y)][k] for k in ks), -1); tot_ = lambda y: f"{r_(by[str(y)]['all'], -2)}, {100 * by[str(y)]['all'] / HAVE_B:.0f}%"; after = {r["plant"]: r["after"] for r in P["older_plan"]}; before = {r["plant"]: r["before"] for r in P["older_plan"]}
small = [r for r in P["older_plan"] if r["plant"] not in ("Chip plants, eight", "Steel mill, 10 million tons", "More washers and dryers at Whirlpool", "Four reactors", "Car plant and parts makers")]; YEARS_ = sorted({2032, 2035, C["peak"]["year"], 2042, 2045}); LINK = {r["plant"].split(",")[0]: r["link"] for r in REAL}; MO_ = {r["plant"].split(",")[0]: r["months"] for r in REAL}
tx = lambda k: f"{100 * GD[k]['tax_needed']:.0f}%"; cls = lambda c: [k for k in best if GD[k]["stands"] == c]; needs = lambda ks: ", ".join(f"{sh(k)} {tx(k)}" for k in ks); soon = lambda i: spread([GD[k]["china_answers"]["todays_robots"]["older"][i] for k in EARLY]); near_, avg_ = soon(1), soon(2); older_ = 100 * GD[cls(1)[0]]["import_tax_older_only"]; SO = LAST[0]; sold = lambda c: ", ".join(str(PCT(k)[c]) for k in sorted(VN, key=lambda k: -GD[k]["full_size"]))
vn_names = sorted(VN, key=lambda k: -GD[k]["full_size"]); allv = OUT["vietnam"]["all_seven_stand_still_todays_taxes"]; ansv = OUT["vietnam"]["all_seven_answer_todays_taxes"]; assert max(ansv.values()) < 1 < min(allv.values()), (allv, ansv)
assert .30 < PART[NEAR].sum() < .36 and len(EARLY) == 6 and abs(near_[0]) < 1 and avg_[0] < 0 and set(cls(1)) == {"paper cups and boxes", "wood tables, desks and shelves", "vinyl floors"} and vn_names[:2] == [SO, one], (near_, avg_, cls(1), vn_names)      # the words below were written for these
cn_ = lambda k: f"{100 * PARTS[k][1]:.0f}%"
assert max(OUT["vietnam"]["points_at_the_average_door"]["stands_still_no_tax_on_vietnam"].values()) < 0      # the page says so
PAGE = f"""# Factories first: what to build, in which order

*December 25, 2026. Written by `factories_first.py`; every date and count is in `factories_first.json`. Dates, crews and shares are guesses unless linked, and the dates take every gate as passed the first time. Nobody named has agreed to anything. "Points" = % cheaper than a rival's box at the same door, by the lead's sums of {OUT['inputs_copied']['lead/china/beat.py']}. (3) = three plants.*

**Answer.** Start with two half-size factories in standing buildings in Ashland and Medina Counties (none is picked): one makes {one}, the other {two}. Run them for a year on robots sold today, grid power and trucks. What the goods then really cost is the gate for everything after it. The first park sells goods in {lik('first park, first goods')}. All but the sofas are open by {lik(ALL_BUT)}, all {CN_['all']} by {lik(ALL_24)}. About {OUT['plants_open']['on the likely date of the first line'][1]:.0f} already ship by truck when the first line opens in {lik('first line opens')}. **No plant waits for the mill, the line or the reactors.** The sofas come last: they lean on today's import taxes and on robots from Texas.

| Step | First goods: likely (9 times in 10 inside) | $ billion | Gate before its money |
| --- | --- | --- | --- |
| **Two proving factories** | {on('proving factories, first goods')} | {OUT['proving']['musd'][1] / 1000:.1f} | 70% of three years' goods sold |
| **Park 1, {PARK[1][0]}, {word(PL[1])} plants:** {made(1)} | gate {on('gate 1: a year of measured cost')}, goods {on('first park, first goods')} | {money_(1)} | **A year of measured cost, delivered: {PASS} points under China with only the older import taxes counted, and level with Vietnam's box.** At {STOP} to {PASS}, wait for the robots' trial. Under {STOP}, stop |
| **Robots from Texas in numbers,** {r_(OUT['robots']['texas_for_24'], -2)} by the last plant | {on('robots from Texas at work in numbers')} | in the plants | 90 days at 60% of a person's pace, $7 an hour or less |
| **{cap1(word(PL[2]))} more plants,** {sited(2)}: {made(2)} | all open {on(ALL_BUT)} | {money_(2)} | Two plants in park 1 70% busy for six months at that cost |
| **{cap1(word(PL[3]))} sofa plants,** {sited(3)} | all open {on(ALL_24)} | {money_(3)} | Two years of China's answer, robots from Texas at work, today's import taxes still standing |
| **Mill, half of one line,** 1.5 million tons a year | {on('mill, first coil (1.5 million tons)')} | {mill['first_half_busd']} | {need_t / 1e6:.2f} million tons a year sold to outsiders at ${mill['a_ton_first_half']:,} a ton or more |
| **Mill at 3 million tons,** then 10 | {on('mill, second half (3 million tons)')}, then {on('mill, all three lines (10 million tons)')} | {mill['second_half_busd']}, {mill['lines_2_and_3_busd']} | Last piece 80% busy for a year, next one 70% sold |
| **The line, on its own land:** first test {lik('line, first test')}, digging {lik('line, digging starts')} | {on('first line opens')}, all of it {on('whole line open')} | {bn(ROUTE)[1]} for the first | Tests passed, ${FT['line_must_earn_musd']} million a year signed. The {CN_['all']} factories bring about ${FT['all_24_pay_musd']} million |
| **Four reactors** | first {on('first reactor runs')}, last {on('fourth reactor runs')} | {MO['nuclear_cost_busd'][1]:.1f} | Before concrete, chip plants sign for the power |

| Until this exists | the goods run on | and lose, in points |
| --- | --- | --- |
| Robots from Texas | today's robots, {r_(P24['one_full_size_plant']['todays_robots'], -1)} people in a full-size plant, not {r_(P24['one_full_size_plant']['texas_robots'], -1)} | {pts(ML_['texas_robots'])} |
| Our mill | bought steel, [${ML['us_price']:,} a ton]({lk('US steel price, D')}), not ${mill['a_ton_full_size']:,} | {ML_['our_mill_sofas'][1]:.0f} in sofas, {ML_['our_mill_all_but_the_sofas'][1]:.0f} or less in the rest |
| Our line | trucks, ${T.TRUCK - T.OURS} more a box | {pts(ML_['our_line'], 1)}, if the line charges only its cost |
| Reactors | the grid | none; their power would cost {ML_['reactors'][1]:.1f} more |
| Parts makers nearby | parts from afar, 20% over China's price, not 6% | {pts(ML_['parts_makers_near'])} |

**Why this order.** By the import tax each kind needs to win half of America when China buys the same robots and cuts its price a tenth: {needs(cls(1))}. [The older taxes](../law-and-permits/own_land_and_factories.md) alone, {older_:.0f}%, cover those. {cap1(needs(cls(2)))}: just short, though still ahead at the average door. Sofas {tx(SO)}: only today's {100 * GD[SO]['import_tax_today']:.0f}% covers that. Plastic boxes still join the first park: a proving factory will have measured them. Until the robots from Texas work, sell close to home: with only the older taxes left, the first six kinds would be 0 to {near_[1]:.0f} points under China's answer within 500 miles, where a third of Americans live, but up to {abs(avg_[0]):.0f} over it at the average American's door.

**The mill must find its own buyers.** The {CN_['all']} would use {mine / 1e6:.2f} million tons of steel a year, {mill['our_own_plants_tons']['pct_of_10_million']}% of the whole mill, most of it in sofas. So the mill runs on its own clock, and outsiders must sign for 70% of each piece before its money. Build it in steps, the first line in halves, as [Big River in Arkansas]({LINK['Big River Steel']}) did (search text). Steel cost [${ML['price September 2024']} a ton in September 2024]({lk('US steel price, S')}), before the 50% import tax, so the contracts must be long. If nobody signs, leave the mill out and buy steel.

**How long real plants took, ground breaking to first goods.** [LG washers, Tennessee]({LINK['LG washers']}) {MO_['LG washers']} months. [Toto toilets, Georgia]({LINK['Toto toilets']}) {MO_['Toto toilets']}. [LEGO plastics, Virginia]({LINK['LEGO plastic toys']}) {MO_['LEGO plastic toys']} or more, not open yet. [Fuyao car glass in GM's old Ohio plant]({REAL[1]['link']}) {REAL[1]['months']}, from the announcement. [Sinton steel, Texas]({LINK['Steel Dynamics mill']}) {MO_['Steel Dynamics mill']}, then {round(12 * (REAL[4]['busy80'] - REAL[4]['first']))} more to pass 80% busy. [Vogtle reactors, Georgia]({LINK['Vogtle reactors 3 and 4']}) {MO_['Vogtle reactors 3 and 4'] / 12:.0f} years.

| People who run it | Older plan | Robots, four crews | Why (guess) |
| --- | --- | --- | --- |
| Eight chip plants | {r_(before['Chip plants, eight'], -1)} | {r_(after['Chip plants, eight'], -1)} | Robots already carry the wafers |
| More washers at Whirlpool | {r_(before['More washers and dryers at Whirlpool'], -1)} | {r_(after['More washers and dryers at Whirlpool'], -1)} | The lead's sum for washers |
| Car plant, parts makers | {r_(before['Car plant and parts makers'], -1)} | {r_(after['Car plant and parts makers'], -1)} | Robots weld and paint now, hands assemble |
| Steel mill, 10 million tons | {r_(before['Steel mill, 10 million tons'], -1)} | {r_(after['Steel mill, 10 million tons'], -1)} | The lead's sum; the newest mill's rate gives 2,000 |
| Four reactors | {r_(before['Four reactors'], -1)} | {r_(after['Four reactors'], -1)} | Federal rules set the guards and control rooms |
| {cap1(word(len(small)))} smaller ones | {r_(sum(r['before'] for r in small), -1)} | {r_(sum(r['after'] for r in small), -1)} | Food packing, warehouses shrink most |
| Four makers of bulky goods | 3,600 | 0 | The {CN_['all']} take their place |
| **The {CN_['all']} factories** | 0 | {r_(FA['people'], -1)} | {r_(P24['plants_as_run_today'], -1)} the way plants run today |
| **Total** | **{r_(P['older_plan_total'], -2)}** | **{r_(P['with_the_24'], -2)} ({r_(P['with_the_24_range'][0], -2)} to {r_(P['with_the_24_range'][2], -2)})** | {P['share_of_jobless_pct']}% of [Ohio's jobless]({lk('Ohioans out')}), was {P['older_share_of_jobless_pct']}% |

{r_(P['minders_inside_the_24'], -2)} of the {r_(FA['people'], -1)} mind robots. On top: {r_(tech[1], -1)} robot technicians ({r_(tech[0], -1)} to {r_(tech[2], -1)}), {r_(tools[1], -1)} toolmakers ({r_(tools[0], -1)} to {r_(tools[2], -1)}), {LINE:,} on the line and {CARS:,} building its cars. **All in: {r_(P['everyone'], -2)}.** If robots from Texas never pass, the {CN_['all']} need {r_(P24['todays_robots'][1], -2)} people ({r_(P24['todays_robots'][0], -2)} to {r_(P24['todays_robots'][2], -2)}). **Training:** about {r_(OUT['training']['need_a_year'], -1)} technicians and toolmakers a year, {OUT['training']['share_of_finishers_pct']:.0f}% of the 3,200 [apprentices Ohio finishes](https://dam.assets.ohio.gov/image/upload/v1768241145/jfs.ohio.gov/owd/ApprenticeOhio/AO-Newsletter-Winter-2026.pdf) (one quarter times four). BLS counts only [{HAVE['mechatronics_technicians']} robot ("mechatronics") technicians]({lk('Ohio mech')}) in Ohio, so classes start in 2028.

| Builders | {' | '.join(f"{y}, the peak" if y == C['peak']['year'] else str(y) for y in YEARS_)} |
| --- |{' --- |' * len(YEARS_)}
| Factories, mill and line | {' | '.join(yr_(y, '24 factories', 'Steel mill', 'First line', 'Branches') for y in YEARS_)} |
| Reactors | {' | '.join(yr_(y, 'Reactors') for y in YEARS_)} |
| Chip plants, older projects | {' | '.join(yr_(y, 'Chip plants', 'Older projects') for y in YEARS_)} |
| All, share of [Ohio's {HAVE_B:,}]({lk('Ohio cons')}) (BLS) | {' | '.join(tot_(y) for y in YEARS_)} |

**No year needs more builders than Ohio has.** The pinch is ironworkers: {r_(C['trades_at_their_peak']['ironworkers']['need'], -1)} needed in {C['trades_at_their_peak']['ironworkers']['year']}, [{OHIO['ironworkers']:,} structural ones]({lk('Ohio struc')}) in the state. If the second pair of reactors waits for the first, the peak falls to {r_(C['peak_if_the_second_reactor_pair_waits_for_the_first']['people'], -2)} builders and {r_(C['peak_if_the_second_reactor_pair_waits_for_the_first']['ironworkers'], -1)} ironworkers.

**Parts and tools.** From abroad at first, by value (guess): {OUT['parts']['abroad_at_first']['all_but_the_sofas']:.0%} for the first {CN_['all_but_the_sofas']} plants, {OUT['parts']['abroad_at_first']['all_24']:.0%} for all {CN_['all']}. Board, paper, sand and plastic pellets are mostly American. Hinges, fabric and molds start abroad but needn't be Chinese: China made [{cn_('Hinges, slides and screws')}, {cn_('Woven and coated fabric')} and {cn_('Molds')}]({lk('US imports of hinges')}) of those we imported in 2025. Must come (guess): a mold shop, a box plant and a robot repair shop with the first park, a wood board plant, and a foam maker and cut-and-sew shop with the sofas.

**Weakest link: the first gate.** Nobody has measured what goods from a robot-run Ohio plant cost. By our own sums passing at once is a coin toss: {100 * G1[one]['go']:.0f} chances in 100 for {sh(one)}, {100 * G1[two]['go']:.0f} for {sh(two)}. Finding out costs about ${OUT['proving']['musd'][1] / 1000:.1f} billion, against ${sum(COST[w][1] for w in WAVES) / 1000:.1f} billion for all {CN_['all']}. **Next, Vietnam.** It sells us {PCT(SO)['Vietnam']}% of the sofas, {PCT(one)['Vietnam']}% of the wood furniture and {PCT('vinyl floors')['Vietnam']}% of the vinyl floors we import ([UN Comtrade]({lk('US imports of wood')}), 2025), more than China, and pays none of the older taxes. If its wages are half of China's (the lead's guess), the whole plan beats it by {pts(spread(allv.values()))} points at the average American's door with today's taxes, and trails it in those three without them. If it buys the same robots too, we {f"trail in all seven kinds, by {abs(max(ansv.values())):.0f} to {abs(min(ansv.values())):.0f}" if max(ansv.values()) < 0 else 'win none for sure'}. **Then buyers:** nobody has been asked. The first {word(PL[0] + PL[1])} plants must win {OUT['proving_and_first_park_must_win_pct']}% of all we import in their {word(len(six))} kinds, and American makers of the same goods aren't in the sums.
"""
with open(os.path.join(H, "factories_first.md"), "w", encoding="utf-8", newline="\n") as fh: fh.write(PAGE)
print("\n  words on the page:", len([w for w in __import__("re").sub(r"\]\([^)]*\)", "] ", PAGE).replace("|", " ").replace("*", "").split() if any(ch.isalnum() for ch in w)]))
