"""Checks the numbers written on the three new 3D models against the shared sheet and the sums behind them. Run: python3 work/model3d-china/check.py"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", ".."); J = lambda *p: json.load(open(os.path.join(R, *p), encoding="utf-8")); X = lambda *p: open(os.path.join(R, *p), encoding="utf-8").read()
T = X("web", "scenes-china.js"); N = {k: v for k, v in J("spec", "numbers.json").items() if isinstance(v, dict) and "value" in v}; V = lambda k: N[k]["value"]
G, F, P = J("work", "lead", "china", "beat.json")["goods"], J("work", "lead", "china", "factories.json"), J("work", "lead", "china", "power.json"); FARM, FLOWS = X("work", "line-engineer", "farmland.py"), X("work", "lead", "china", "flows24.py")
def said(p):
    m = re.search(p, T); assert m, "not on any model: " + p
    return [float(x.replace(",", "")) for x in m.groups()]
ONE = float(re.search(r"ONE, LONG, DAYS = (\d+)", FLOWS)[1]); COIL = float(re.search(r"STEEL / NF / ([\d.]+) / DAYS", FLOWS)[1]); W = G["Wood tables, desks and shelves"]; HOURS = 24 * 365
geo = [float(re.search(rf"\b{k} = ([\d.]+)", T[T.index("SCENES.factorypark"):])[1]) for k in ("W", "D")]
C = [  # what is written, what the sheet or the sum says, how far apart they may be
 ("speed, mph", said(r"run on it at (\d+) mph") + said(r"pass in the middle at (\d+) mph"), [V("cruise_mph")] * 2, 0),
 ("strip volts", said(r"A ([\d,]+) volt rail beside each track"), [V("feeder_volts")], 0),
 ("strips on the first line", said(r"for one strip\. One of (\d+)\."), [V("strip_generators")], 0),
 ("dead car cleared, min", said(r"clear again in about (\d+) minutes"), [V("dead_car_by_hand_min")], 0),
 ("side track for dead cars, every so many miles", said(r"There is one every (\d+) miles, a third of a mile long"), [float(re.search(r"one every (\d+) miles, a third of a mile long", N["fire_spurs"]["note"])[1])], 0),
 ("road bridge over the rail, ft and in", said(r"clear the rails by (\d+) feet (\d+) inches"), [float(v) for v in re.search(r"CLEAR_FT, BEAM_FT = (\d+) \+ (\d+) / 12", FARM).groups()], 0),
 ("small road closed within, mile", said(r"another crossing is within ([\d.]+) mile"), [float(re.search(r"another crossing left open within ([\d.]+) mile", FARM)[1])], 0),
 ("one factory, square feet", said(r"each about ([\d,]+) square feet"), [geo[0] * geo[1]], 10000),
 ("steel in a box, tons", said(r"Three coils to a box, about (\d+) tons"), [COIL], .5),
 ("boxes a day from one factory", said(r"fills about (\d+) boxes a day"), [ONE / 365], .5),
 ("megawatts for one factory", said(r"about (\d+) megawatts for each factory"), [P["each_avg_mw"]], .5),
 ("people at work in the furniture factory", said(r"needs about (\d+) people at a time") + said(r"About (\d+) people are at work in the whole factory"), [W["people_hours"] * ONE / HOURS] * 2, 3),
 ("robots at work in it", said(r"beside about (\d+) robots"), [W["robot_hours"] * ONE / HOURS], 10),
 ("share of goods by our line, tenths", [6], [10 * F["by_train"]], .3), ("share by truck, tenths", [4], [10 - 10 * F["by_train"]], .3),
]
bad = 0
for what, a, b, tol in C:
    ok = len(a) == len(b) and all(abs(x - y) <= tol + 1e-9 for x, y in zip(a, b)); bad += not ok; print("ok  " if ok else "BAD ", what, "| on the model", [round(x, 2) for x in a], "| sheet or sum", [round(x, 2) for x in b])
words = [("up to ten cars a string", "Up to ten cars lock together" in T and V("string_cars") == 10), ("two battery packs a car", "two batteries" in T and "two 60 kWh" in N["battery_kwh"]["note"]), ("about a mile from I-71", "really about a mile away" in T and "about a mile and a half from the highway" in N["own_land_mi"]["note"]), ("six in ten and four in ten are written", "Six in ten ride the line" in T and "Four boxes in ten leave by truck, for buyers within 500 miles" in T and "more than 500 miles away leave by train" in FLOWS),
 ("a box takes about 2 minutes", len(re.findall("It takes about 2 minutes", T)) == 2 and "1.9 min off" in X("work", "port-engineer", "report.md")), ("four crews, 12-hour shifts", T.count("Four crews take turns in 12-hour shifts") == 2 and "four crews" in N["factory_people"]["unit"] and "12-hour shifts" in N["factory_people"]["note"]), ("10 ft fence", "10 feet tall" in T and "10 ft fence" in X("work", "line-engineer", "report.md") + "".join(X("work", "line-engineer", f) for f in os.listdir(os.path.join(R, "work", "line-engineer")) if f.endswith(".py")))]
for what, ok in words: bad += not ok; print("ok  " if ok else "BAD ", what)
print("all good" if not bad else f"{bad} wrong"); sys.exit(bool(bad))
