#!/usr/bin/env python3
"""Side by side: my frozen answers against the lead's numbers, read from their files. Writes compare.json."""
import json, math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); ROOT = os.path.dirname(W)
A = json.load(open(os.path.join(HERE, "answers.json"), encoding="utf-8"))["answers"]; J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
sys.path.insert(0, os.path.join(ROOT, "spec")); import check as ck
R, S, F, M = ck.R, J("spec", "numbers.json"), J("work", "lead", "fix3", "fixes.json"), J("work", "factory-planner", "mega_out.json"); n = lambda k: S[k]["value"]; m = F["money"]
v = 45 * .44704; gd = lambda b, t: (v * v / (2 * b * 9.81) + t * v) / .3048
T = {"1": R["full_lb"], "2a": 45, "2b": R["hill_mph"], "3a": R["stop_ft"], "3b": gd(.07, 1.5), "3c": 37, "4": R["cg_in"], "5": R["wind_empty_mph"], "6a": R["box_top_ft"], "6b": R["over_ground_ft"], "6c": R["bridge_spare_in"],
     "7a": R["start_need_lb"], "7b": R["start_have_lb"], "7c": R["start_have_lb"] * .75, "8": R["dead_tow_lb"], "9a": R["bump_lb"], "9b": 12063, "10a": R["string_ft"], "10b": 86400 / (26.5 + 5.4 * 43.67 / 66) * 5.4,
     "11a": R["kwh_mi_solo"], "11b": R["kwh_mi_swarm"], "12a": R["swarm_mw"], "12b": R["i71_mw"], "12c": R["i71_mw"] * 1e6 / 1500, "13a": R["strip_share_120kwh"] * 227, "13b": 57.1, "14": .104, "15": R["cooling_mw"],
     "16a": n("cars_owned"), "16b": 3.522, "17": n("port_stands"), "18a": n("dead_car_by_hand_min"), "18b": F["dead_car_min"][2], "19": n("truck_cost_box"), "20": n("swarm_cost_box"), "21": n("swarm_cost_box_all_in"),
     "22a": m["cheaper"]["(a+) and city ends by truck, swap yards"][1], "22b": m["cheaper"]["(a+) and city ends by ordinary truck"][1], "23a": m["gate_yards"], "23b": m["be71_upkeep"], "24a": n("bill_10000_musd"), "24b": n("public_part_musd"), "24c": m["half_each"],
     "25a": n("public_usd_a_box"), "25b": 100 * F["cover_yard"], "26": M["nuclear_mw_one_down"] - M["all_mw_avg"][1], "27a": 40 - 37, "27b": 12 * math.sqrt(4 * 37e6 / 7.48052 / 86400 / 5 / math.pi), "28a": M["coil_boxes"][1], "28b": J("work", "lead", "mega2.json")["washer_boxes"]["40 ft"]}
rows = {k: dict(what=A[k]["what"], mine=A[k]["value"], theirs=T[k], gap_pct=100 * (A[k]["value"] / T[k] - 1)) for k in A}
qs = {}
for k, r in rows.items(): qs.setdefault(int("".join(c for c in k if c.isdigit())), []).append(abs(r["gap_pct"]) <= 5)
for k, r in rows.items(): print(f"{k:>4} {r['what'][:44]:44} {r['mine']:>12,.3f} {r['theirs']:>12,.3f} {r['gap_pct']:+7.1f}%{'' if abs(r['gap_pct']) <= 5 else '  <--'}")
ok = [q for q, z in qs.items() if all(z)]; print(f"numbers within 5%: {sum(sum(z) for z in qs.values())} of {len(rows)}; questions with every number within 5%: {len(ok)} of 28: {ok}")
json.dump(dict(rows=rows, questions_ok=ok), open(os.path.join(HERE, "compare.json"), "w"), indent=1)
