"""Auditor's own counts for the factory sites and Ohio's ports. Run: python3 work/auditor/audit3_flows.py   Reads the others' tables, writes nothing."""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); rd = lambda *p: list(csv.DictReader(open(os.path.join(W, *p), encoding="utf-8"))); J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8"))
F = lambda r, k="boxes_per_day": float(r[k]); k350 = 350 / 300; steel = [r for r in rd("factory-planner", "mega_flows.csv") if r["project"] == "steel"]; chips = [r for r in rd("factory-planner", "mega_flows.csv") if r["project"] == "chips"]; named = rd("factory-planner", "demand.csv")
print("1. THE MILL AT FULL SIZE (mega5000.py line 252 looks for 'coil' and also catches 'scrap, riding back in the coil boxes')")
coil = sum(F(r) for r in steel if r["what"].startswith("steel coil")) * k350; caught = sum(F(r) for r in steel if "coil" in r["what"]) * k350; scrap = caught - coil; per = lambda t: t / 29.2 / 300
out = J("factory-planner", "mega_out.json"); iron = per(out["steel_iron_mt"] * 1e6) - per(1.9e6 * 1.1023); more = J("mega-5000", "mega5000.json")["more_scrap"][1]; full_scrap = per(out["steel_scrap_mt"] * 1e6 * .30) - scrap - more; park = per(900e3)
for c, nm in ((caught, "as written"), (coil, "coil only")): print(f"   {nm:11s} coil base {c:4.0f}; adds {c * .70 / .40 - c - park + iron + full_scrap:4.0f} boxes a day")
print("2. BOXES THAT WOULD REACH CLEVELAND, the freight in sight only")
hub = next(x for x in J("traffic-engineer", "results.json")["6000"]["hubs"] if x[0] == "Cleveland"); share = (hub[1] + hub[2]) / 6000
ends = lambda rows, k=1: sum(F(r) for r in rows if "Cleveland" in (r["from"], r["to"])) * k; listed = ends(steel, k350) + ends(chips, k350) + ends(named); generic = share * (1240 + 400)
print(f"   the report: {share:.1%} of all 3,090 boxes = {share * 3090:,.0f}. Counted flow by flow: {listed:.0f} on the listed flows + {share:.1%} of today's freight and Amazon ({generic:.0f}) = {listed + generic:.0f}. Clyde's 723 don't end in Cleveland. It pays at about 980")
print("3. ROOM AT RICKENBACKER'S TRAIN YARD, lifts a working day (a lift is one box on or off a train; a box that comes in and goes back is two)")
spare = (410000 - 335607) / 300; use = J("mega-5000", "mega5000.json")["yard_lifts_needed"]; print(f"   spare {spare:.0f} lifts = {spare / 2:.0f} boxes in and back. The factory sites already use {use:.0f} of them, which leaves {spare - use:.0f} lifts, or {(spare - use) / 2:.0f} boxes, for the sea line's plan and the ports' plan")
print("4. THE NEW PROJECTS THAT MAY MOVE FREIGHT ALREADY COUNTED IN 'today's 1,240'")
new = rd("mega-5000", "flows.csv"); over = {p: sum(float(r["boxes_likely"]) for r in new if r["project"] == p) for p in ("Import warehouses at both ends", "Food and drinks campus", "Recycled paper mill")}; print("   ", {a: round(b) for a, b in over.items()}, f"together {sum(over.values()):.0f} of {sum(float(r['boxes_likely']) for r in new):.0f}")
print("5. STEEL ON A TRUCK: payload in tons, and what one full box (29.2 tons) replaces")
for nm, gross, empty in (("box van, 80,000 lb", 80000, 36000), ("open trailer, 80,000 lb", 80000, 32000), ("coil truck with Ohio's permit, 120,000 lb (heavier rig, guess)", 120000, 42000)): t = (gross - empty) / 2000; print(f"   {nm:62s} {t:4.0f} tons, so a box is {29.2 / t:.2f} truckloads")
print("6. THE BIGGEST NEW COUNTS AGAIN, likely, boxes a day")
US, tons = 331449281, 29.2 * 300; m5 = J("mega-5000", "mega5000.json"); north = m5["people_near"]["Cleveland"]; mf = m5["people_near"]["Mansfield"]; col = m5["people_near"]["Columbus South"] + m5["people_near"]["Columbus North"]
mine = {"iron, 1.9 million metric tons": 1.9e6 * 1.1023 / tons, "steel park, 900,000 tons": 900e3 / tons, "car parts, 300,000 cars x 0.2213 truckloads x 40%": 300e3 * (117 / .85 * 245 / 152400) / 300 * .40,
        "imports to the north end, 10%": north * 28079201 / 2 / US / 300 * .10, "drinks, 20%": (north + mf / 2 + col + mf / 2) * (47.3 + 34.8) * 8.34 * 1.05 / 58400 / 300 * .20}
theirs = {"iron": "Lake iron", "steel": "Steel users", "car": "Car plant", "imports": None, "drinks": None}
for a, b in mine.items(): print(f"   {a:52s} {b:5.0f}")
