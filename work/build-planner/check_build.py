"""Proves the 'done when' lines. Run build.py first, then: python3 check_build.py"""
import csv, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); p = lambda n: os.path.join(H, n)
T = lambda n: open(p(n), encoding="utf-8").read(); L = lambda n: list(csv.DictReader(open(p(n), encoding="utf-8"))); R = json.load(open(p("results.json"))); N = json.loads(T("numbers.json"))
def say(ok, s): print(("PASS " if ok else "FAIL ") + s); return ok
plan, sch, stop, sup, sc = T("stage1_plan.md"), L("schedule.csv"), L("stops.csv"), L("supply.csv"), {int(r["boxes_a_day"]): r for r in L("scale.csv")}
ok = []
ok.append(say(all(w in plan for w in ("## Site", "12 cars", "## Tests", "## Crew and budget", "Gate")) and f"| **All** | **{R['stage1_musd'][0]:.0f}** | **{R['stage1_musd'][1]:.0f}** | **{R['stage1_musd'][2]:.0f}** |" in plan, "stage 1 plan has site, cars, tests, crew, budget and gates, and its total matches build.py"))
months = [r for r in sch if r["when"].startswith("2027-") and r["stage"] == "1a"]
tot = sum(float(r["likely_musd"]) for r in months)
ok.append(say([r["when"] for r in months] == [f"2027-{m:02d}" for m in range(1, 13)] and abs(tot - R["year1_musd"][1]) < .1, f"first year: 12 months, each with a result, adding to ${tot:.1f} million"))
stages = {r["stage"] for r in sch}; have = {r["stage"] for r in stop}
ok.append(say(stages <= have and all(re.fullmatch(r"[\d.]+", r["go_number"]) for r in stop), f"a stop number for every stage: {sorted(stages)}, {len(stop)} rules"))
ok.append(say(int(sc[10000]["cars_owned"]) == 4333 and all(int(sc[15000][k]) > int(sc[10000][k]) for k in ("cars_owned", "loading_stands")) and sc[10000]["built_once_musd"] == sc[15000]["built_once_musd"], "last stage is sized for 10,000 a day, and 15,000 adds only cars, stands and power"))
D = R["dates"]
ok.append(say(all(D["I-71 starts"][i] >= D["stage 1 ends"][i] and D["I-71 opens"][i] >= D["nobody aboard"][i] and D["loop starts"][i] >= D["I-71 opens"][i] + .24 for i in range(3)), "no stage starts before the stop rule ahead of it can be read, in the low, likely and high cases"))
near = lambda a, b: abs(a - b) <= .006 * abs(b)
pairs = [("stage1_musd", R["stage1_musd"][1]), ("stage2_musd", R["stage2_musd"][1]), ("built_once_musd", R["once_musd"][1]), ("added_for_10000_musd", float(sc[10000]["added_with_freight_musd"])), ("added_for_15000_musd", float(sc[15000]["added_with_freight_musd"])), ("steel_tons_10000", R["steel_tons"]), ("concrete_cy_10000", R["concrete_cy"]), ("jobs_building", R["jobs_loop"][1]), ("jobs_car_plant", R["jobs_plant"][1]), ("ten_thousand_ready_year", R["dates"]["loop opens, 10,000 a day possible"][1])]
ok.append(say(all(near(N[k]["value"], v) for k, v in pairs), "numbers.json matches build.py"))
yes = [r["item"] for r in sup if r["can_ohio_supply"].startswith("yes")]
print(f"MISS  Ohio supply is shown by a page for only {len(yes)} of {len(sup)} items: {yes}")
print("MISS  no Ohio plant found that builds new freight cars")
f = json.load(open(p("data/load_frozen_dec25_1010.json")))
for k in ("10000", "15000"):
    b = f[k]["blocked_day"][-1]; print(("PASS " if b[2] >= .95 else "MISS ") + f" {k} a day, a track blocked 2 hours: {b[1]*100:.1f}% within an hour of plan, {b[2]*100:.2f}% on the worst day (goal 95%)")
print(f"{sum(ok)} of {len(ok)} checks pass")
