"""work/traffic-own/results.json with every answer the plan uses replaced by the one on the final route's heights. Same names, so the sheet, the report and the page read this file instead.
Run: python3 work/traffic-final/results_final.py     (a second, after rules.py and run_final.py)     Writes results.json"""
import csv, json, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); J = lambda *p: json.load(open(os.path.join(ME, *p), encoding="utf-8")); T, D, RU = J("..", "traffic-own", "results.json"), J("final.json"), J("rules.json")
sys.dont_write_bytecode = True; sys.path.insert(0, ME); import run_final as R
clock = lambda h: f"{h if h < 13 else h - 12} {'am' if h < 12 else 'pm' if h > 12 else 'noon'}"; row = lambda q: dict(worst_track=q["worst_track"], average=q["shut_average"], worst_day=q["worst_day"], days_under_95=q["days_under_95"], days=q["days"]); H = T["hour_a_track_shuts"]
new = next(k for k in H if k.startswith("THE NEW RULES")); keep = [k for k in H if k.startswith("old line")]
for name, q in ((new, R.NEW), ("the new rules, wet rail", R.WET), ("new line, 15,000 a day, 9.9% out of the rush", R.F15), ("new line, 15,000 a day, 16.5% out of the rush", R.F15S), ("new line, 10,000 a day, 3.3% out of the rush", R.FIRST)):
    assert {clock(h) for h in q} == set(H[name]), name; H[name] = {clock(h): row(D[q[h]]) for h in sorted(q)}
T["hour_a_track_shuts"] = {k: H[k] for k in (new, "the new rules, wet rail", "new line, 10,000 a day, 3.3% out of the rush", "new line, 15,000 a day, 9.9% out of the rush", "new line, 15,000 a day, 16.5% out of the rush", *keep)}
P = H[new]; hw = min(P, key=lambda h: P[h]["average"]); low = min(q["worst_day"] for q in P.values()); best = D[R.NEW[8]]; b = best["both_tracks_14_5_h"]; S = T["sheet"]
S["on_time_normal"]["value"] = best["ordinary"]; S["on_time_track_shut"].update(value=P[hw]["average"], low=low, high=best["ordinary"]); S["long_block_on_time"].update(value=round(b["average"], 3), low=round(b["worst_day"], 3), high=round(b["best_place"], 3)); S["wet_extra_min"]["value"] = RU["wet"]["new_avg_trip_min"]
far = max(v["gap_s"] for v in RU["spacing"]["new"]["at_45"].values()); S["switch_gap_s"]["high"] = round(far)
z = np.array([float(r["height_ft"]) for r in csv.DictReader(open(os.path.join(ME, "own_grade.csv"), encoding="utf-8"))]); up = np.diff(z)
T["height_profile"]["profile"]["climbs_ft"] = dict(north=round(float(np.maximum(up, 0).sum())), south=round(float(np.maximum(-up, 0).sum()))); T["stopping_rule"] = RU; T["one_track_14_5_h"] = D["one track shut 14.5 hours"]; T["cars_in_a_string"] = best["string"]
T["worst_hour"] = hw; T["read_me"] = "The final route's heights (work/route-own/profile_own.csv). Rows not run again on them, and so left out of the plan's texts: " + ", ".join(k for k in ("days", "days_the_rules_were_not_picked_on", "groups", "factories_old_freight", "new_freight", "same_test_as_before_old_and_new", "sheet_if_the_old_rules_stay")) + " (early sketch, work/traffic-own)."
json.dump(T, open(os.path.join(ME, "results.json"), "w", encoding="utf-8", newline="\n"), indent=1)
print("worst hour", hw, "|", {k: (v["average"], v["worst_day"], v["days_under_95"], v["days"]) for k, v in P.items()}); print("wet", H["the new rules, wet rail"]); print("climbs", T["height_profile"]["profile"]["climbs_ft"]); print({k: (S[k]["value"], S[k].get("low"), S[k].get("high")) for k in ("on_time_normal", "on_time_track_shut", "long_block_on_time", "wet_extra_min", "switch_gap_s")})
