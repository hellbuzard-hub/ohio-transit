"""The plan's miles and the price of the two branches. Every money and date script reads them from here, so the plan is changed in one place. Decided on December 26, 2026: the first line and two branches; the loop is dropped.
Run: python3 work/lead/legs/plan.py     It prints the price part by part and writes plan.json.
Every part is (low, likely, high), $ million, 2026 dollars. The money scripts draw them all with the one draw that moves the whole building bill together (work/money-analyst/costs.py, spread), so parts can be added up here first.
What is in the price of the branches, before power stations, cars and ports:
  1  the measured track, land, earth, bridges, five port exits and two junctions (work/route-branches, the first line's own rules and price list)
  2  cables, power strips and empty pipe, at the first line's price a mile. Not the "8.5 a mile for power and stations" in work/route-branches/report.md: that figure also held the first line's rescue tracks, sheds and alarm, about 1.1 a mile, and those are priced on their own below
  3  the three things the measured price leaves out: homes to buy, 15 rescue side tracks, dearer land in Strongsville
  4  what the first line's own land also costs and the measured price doesn't hold: fights over land in court, farm drains, streams and wetlands, noise, and farmland the line cuts off. OWN_LAND_EXTRAS = False leaves this out
  5  small things every mile of our line has: a rescue shed every 33 miles, a generator at each strip, the wall alarm, heaters on switches (work/lead/fix3/fixes.py)
Power stations and grid connections come on top, bought as freight comes, at the old price a mile (stations below). The branches send more traffic over the first line, so it needs three more grid connections at 10,000 a day (more_power below)."""
import json, os
HP = os.path.dirname(os.path.abspath(__file__)); _W = os.path.join(HP, "..", ".."); _r = lambda *p: json.load(open(os.path.join(_W, *p), encoding="utf-8")); K3 = ("low", "value", "high")
OWN_LAND_EXTRAS = True                                                        # part 4. One word turns it off
FIRST_MI = 227                                                                # the first line, as every sum counts it (227.3 drawn)
WAS_MI, WAS_LOOP = 695, 468                                                   # the old whole line and its loop with two city ends. Only used to take old whole-line prices and head counts apart by the mile
_N = _r("route-branches", "numbers.json"); t3 = lambda k: tuple(float(_N[k][x]) for x in K3); mul = lambda t, n: tuple(x * n for x in t); add = lambda *t: tuple(map(sum, zip(*t)))
MI = {"Turnpike": float(_N["branch_toledo_mi"]["value"]), "US-35": float(_N["branch_dayton_mi"]["value"])}; NEW_MI = round(sum(MI.values()), 1); ALL_MI = FIRST_MI + NEW_MI      # 92.7 and 17.8 miles of new track, 110.5 in all
NAME = {"Turnpike": "Cleveland to Toledo", "US-35": "Jeffersonville to Dayton"}; DRAWN_MI = 227.3 + NEW_MI                                                                            # 337.8 for the sheet: the first line is drawn at 227.3
# ---- a mile of our line, from the first line
_B, _L = _r("build-planner", "results.json")["once_I71_musd"], _r("line-engineer", "numbers.json")["i71_line_cost_musd"]; _own, _was = _r("lead", "power_own", "numbers.json"), _r("lead", "power_route", "numbers.json")
CABLES = mul(tuple(b - _L[k] + _own["mix_musd"][k] - _was["mix_musd"][k] for b, k in zip(_B, ("low", "value", "high"))), 1 / FIRST_MI)      # cables, strips and pipe: the build planner's once-only price less the line engineer's track, and the two strips its own hills added; (1.01, 4.15, 8.09) a mile
STRIPS_A_MILE = _own["strips"] / FIRST_MI                                      # 45 strips of 2 miles on 227 miles
_farms = _r("lead", "route", "farms.json")["after_resale_musd"]; _route = _r("lead", "route", "route.json"); OWN_MI = _route["own_miles"]; FARM_MI = OWN_MI + _route["farm_miles"]
EXTRA = add(mul((150, 295, 590), 1 / OWN_MI), mul(_farms, 1 / FARM_MI))        # guess, ChatGPT's list for the first line's own land (work/lead/worries/ideas_money2.py): land fights 100, farm drains 30, streams and wetlands 120, noise 45; and cut-off farmland after resale
SMALL = add(mul((1, 2, 4), 1 / (2 * 50 * 20 / 60)), mul((.045, .085, .110), STRIPS_A_MILE), mul((3.5, 7, 14), 1 / 66.5), mul((3, 7, 14), 1 / WAS_LOOP))      # the first line's own prices, fixes.py: sheds, generators, wall alarm, switch heaters
SPUR, SPURS = (5.2, 6.5, 10.1), {"Turnpike": 12, "US-35": 3}                  # a rescue side track every 8 miles, as on the first line (work/lead/worries/ideas_money.json)
PARTS = {b: {"track, land, bridges, exits and junctions, measured": t3("branch_toledo_cost_musd" if b == "Turnpike" else "branch_dayton_cost_musd"), "cables, power strips and empty pipe": mul(CABLES, m), "homes to buy": t3("branch_homes_to_buy_musd") if b == "Turnpike" else (0, 0, 0), f"{SPURS[b]} rescue side tracks": mul(SPUR, SPURS[b]),
             "dearer land in Strongsville": t3("branch_strongsville_extra_musd") if b == "Turnpike" else (0, 0, 0), **({"land fights, farm drains, streams, noise, cut-off farmland": mul(EXTRA, m)} if OWN_LAND_EXTRAS else {}), "sheds, generators, wall alarm, switch heaters": mul(SMALL, m)} for b, m in MI.items()}
LINE = {b: add(*list(p.values())[:2]) for b, p in PARTS.items()}; MORE = {b: add(*list(p.values())[2:]) for b, p in PARTS.items()}; ONCE = {b: add(LINE[b], MORE[b]) for b in PARTS}      # LINE: like the build planner's price of the first line. MORE: like the fixes that came after it
LINE_BR, MORE_BR, ONCE_BR = (add(*q.values()) for q in (LINE, MORE, ONCE))
stations = lambda old_whole_line, mi: tuple(old_whole_line * k * mi / WAS_MI for k in (.35, 1, 2.2))      # power stations and grid at 10,000 a day: the build planner scaled the first line's by the mile, 1,788 for the old 695 miles
_S10, CAR_P, STAND_P = _r("build-planner", "results.json")["scale"][3], (.25, .40, .70), (.26, .47, .76); OLD_STATIONS = tuple(_S10[k] - _S10["cars_owned"] * c - _S10["loading_stands"] * s for k, c, s in zip(("added_low", "added_with_freight_musd", "added_high"), CAR_P, STAND_P))      # the build planner's own range for power stations at 10,000 a day on 695 miles
_PT = os.path.join(HP, "power", "points.json"); MORE_POWER = tuple(json.load(open(_PT, encoding="utf-8"))["price_musd"]) if os.path.exists(_PT) else (0, 0, 0)      # $ million. Beside the loop the first line carried half of all box-miles, with the branches 85%: at 10,000 a day its cars drive 1.6 times as many miles, and with ten grid connections its cables would be overloaded whenever one is out. Three more mend it (work/lead/legs/power/find_points.py and day_plan.py)
def more_power(v):
    """what those three connections add to the bill at v boxes a day. The old design holds up to about 6,500 a day on the plan's line; from there it grows with the traffic"""
    return mul(MORE_POWER, max(0.0, (v - 6500) / 3500))
def bought(cars, stands, mi=ALL_MI, v=10000):
    """what is bought as freight comes, $ million: cars, loading stands and power stations, at the build planner's prices, and the first line's three more grid connections"""
    return add(tuple(cars * c + stands * s + x * mi / WAS_MI for c, s, x in zip(CAR_P, STAND_P, OLD_STATIONS)), more_power(v))
def jobs(cars, stands, mi=ALL_MI):
    """people who run the line, the build planner's rule (work/build-planner/build.py): a mechanic for 12 cars, .4 a mile of track, 4.5 watchers for 30 stands round the clock, 75 in the control room and 150 for the rest"""
    return cars / 12 + .4 * mi + stands / 30 * 4.5 + 75 + 150
# ---- what the traffic program says about the plan at each volume (branch_day.py writes it)
_LF = os.path.join(HP, "plan_load.json"); LOAD = json.load(open(_LF, encoding="utf-8")) if os.path.exists(_LF) else {}
if __name__ == "__main__":
    f = lambda t: f"{t[1]:9,.0f}  ({t[0]:,.0f} to {t[2]:,.0f})"; print(f"THE PLAN: {FIRST_MI} + {MI['Turnpike']} + {MI['US-35']} = {ALL_MI:.1f} miles in the sums, {DRAWN_MI:.1f} as drawn\nA MILE, $ million: cables, strips, pipe {[round(x, 2) for x in CABLES]}; own-land extras {[round(x, 2) for x in EXTRA]}; small things {[round(x, 2) for x in SMALL]}")
    for b in PARTS: print(f"{NAME[b].upper()}, {MI[b]} miles, $ million"); [print(f"  {k:58s}{f(v)}") for k, v in PARTS[b].items()]; print(f"  {'all of it':58s}{f(ONCE[b])}")
    print(f"{'BOTH BRANCHES, before power stations, cars and ports':60s}{f(ONCE_BR)}\n{'  a mile':60s}{ONCE_BR[1] / NEW_MI:9.1f}  ({ONCE_BR[0] / NEW_MI:.1f} to {ONCE_BR[2] / NEW_MI:.1f})"); st = stations(1788, NEW_MI); print(f"{'power stations and grid on top, at 10,000 boxes a day':60s}{f(st)}")
    old = add(LINE_BR, (0, 0, 0)); rec = add(t3("branch_toledo_cost_musd"), t3("branch_dayton_cost_musd"), mul((4.4, 8.5, 13.2), NEW_MI), t3("branch_homes_to_buy_musd"), mul(SPUR, 15), t3("branch_strongsville_extra_musd")); print(f"{'the same by the route report s 8.5 a mile, stations in':60s}{f(rec)}\n{'ours, stations in':60s}{f(add(ONCE_BR, st))}")
    json.dump(dict(miles=dict(first_line=FIRST_MI, **{NAME[b]: m for b, m in MI.items()}, new=NEW_MI, all_in_the_sums=ALL_MI, all_drawn=DRAWN_MI), own_land_extras_in=OWN_LAND_EXTRAS, parts_musd={NAME[b]: {k: [round(x, 1) for x in v] for k, v in p.items()} for b, p in PARTS.items()}, once_musd={**{NAME[b]: [round(x) for x in v] for b, v in ONCE.items()}, "both": [round(x) for x in ONCE_BR]}, stations_musd=[round(x) for x in st], more_connections_on_the_first_line_musd=[round(x) for x in more_power(10000)], by_the_route_reports_recipe_musd=[round(x) for x in rec]), open(os.path.join(HP, "plan.json"), "w", encoding="utf-8", newline="\n"), indent=1)
