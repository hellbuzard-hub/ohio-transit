"""The stopping rule on the new height profile: are the slow spots still needed, how many seconds between strings, wet rail, climbs. Then it writes the network files the day tests run on.
Run: python3 work/traffic-own/rules.py     (about 15 seconds, after own_profile.py)     Writes rules.json and nets/

The rule is swarm-control's own (work/swarm-control/swarm_sim.py), used through work/traffic-new/traffic_new.py exactly as for the old line: a string must be able to stop behind a wall with one
failure of its own, on the ground really ahead of it. Slow spots by the same test as before: 30 mph where a string of ten at 45 takes more than 60 seconds of track.
Checks in here: the old profile must give the old spots and, byte for byte, the network file behind the shared sheet (work/lead/day/whole_both_rules.net); the wet sum must give work/lead/worries/ideas_line.json's minutes."""
import csv, json, math, os, sys
sys.dont_write_bytecode = True
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(ME); ROOT = os.path.dirname(W); L = os.path.join(W, "lead"); NETS = os.path.join(ME, "nets"); os.makedirs(NETS, exist_ok=True)
sys.path[:0] = [os.path.join(W, "traffic-new"), os.path.join(ROOT, "spec"), os.path.join(L, "power_route")]
import traffic_new as T, check as CH, common as PR                        # none of them writes anything on import
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); N_ = load(ROOT, "spec", "numbers.json"); n = lambda k: N_[k]["value"]; T.NETS = NETS
ROWS = list(csv.DictReader(open(os.path.join(ME, "own_grade.csv"), encoding="utf-8"))); PART = np.array([r["part"] for r in ROWS]); NEWZ = np.array([float(r["height_ft"]) for r in ROWS]); NEWS = np.array([float(r["grade_pct"]) / 100 for r in ROWS]); OLDZ, OLDS = T.Z, T.SLOPE
PAIRS = [(x, y) for a, b in zip(T.ORDER, T.ORDER[1:]) for x, y in ((a, b), (b, a))]; R = {}

def use(slope):
    """put another ground under traffic_new's own functions"""
    T.SLOPE = slope; T.GAPS = {w: np.array([T.gap_ft(v, T.ahead(w), len(slope)) for v in T.SPEEDS]) for w in (1, -1)}; T.SPOTS = {w: T.slow_spots(w) for w in (1, -1)}
    T.ROOM = {(w, s): (T.spacing(w, T.SPOTS[w] if s else [], 10), T.spacing(w, T.SPOTS[w] if s else [], 1)[0]) for w in (1, -1) for s in (False, True)}
def spots(): return {t: [[round(a if w == 1 else T.END - a, 1), round(b if w == 1 else T.END - b, 1)] for a, b, _ in T.SPOTS[w]] for t, w in (("north", 1), ("south", -1))}
def tracks(slow): return {f"{x} > {y}": {k: round(v, 1) for k, v in T.hill(T.STOP[x], T.STOP[y], slow).items() if k in ("every_s", "gap_s", "mile", "mph")} for x, y in PAIRS}
def worst_by_part():
    out = {}
    for p in dict.fromkeys(PART):
        k = np.flatnonzero(PART == p); g = {t: T.GAPS[w][0][k] / T.FTS[0] for t, w in (("north", 1), ("south", -1))}; t = max(g, key=lambda t: g[t].max()); out[str(p)] = dict(gap_s=round(float(g[t].max()), 1), way=t, mile=round(float(k[g[t].argmax()] / 10), 1))
    return out

# ---- wet rail: the sum of work/lead/worries/ideas_line.py (that file runs its tests on import, so the sum is written out again here and checked against its answer) ----
FT = 22 / 15; G = 32.174; stop = lambda mph, grade, late=1.5: late * mph * FT + (mph * FT) ** 2 / (2 * G * (n("brake_g") - grade)); top = lambda grade, goal=750: next(m / 10 for m in range(450, 50, -1) if stop(m / 10, grade) <= goal)
def wet_minutes(slope):
    """minutes more from end to end when every car keeps the wet speeds, north and south"""
    out = {}
    for way, s in (("north", slope), ("south", np.append(-slope[:-1][::-1], 0))):
        down = np.maximum(0, -np.minimum(s, np.append(s[1:], 0))); v2 = (np.array([top(min(.05, d)) for d in np.round(down, 3)]) * FT) ** 2
        for j in range(len(v2) - 2, -1, -1): v2[j] = min(v2[j], v2[j + 1] + 2 * 1.6 * 528)
        for j in range(1, len(v2)): v2[j] = min(v2[j], v2[j - 1] + 2 * 1.0 * 528)
        out[way] = round(float((528 / np.sqrt(v2) - 528 / 66).sum() / 60), 1); out["slowest mph, " + way] = round(float(np.sqrt(v2.min())) / FT, 1)
    return out

# ---- climbs: the day model runs every hill at 45 mph. What does a full car really do? The car's physics is spec/check.py's: 230 kW at the wheels from the battery ----
KW = n("battery_kw") * .92; FULL = n("box_full_lb") + n("car_lb"); EFF = PR.P["drive_eff"] * PR.P["one_way_eff"]      # wheel to battery and back, each way
def ride(slope, lb=FULL, way=1):
    """one car in a string, end to end: minutes lost against a steady 45 mph, slowest speed, kWh a mile out of the battery with braking put back"""
    s = slope[:-1] if way == 1 else -slope[:-1][::-1]; V = 45 * CH.MPH; m = lb * CH.LB; v, t, kwh, low = V, 0.0, 0.0, V; dx = 528 * .3048 / 10
    for g in np.repeat(s, 10):
        f = CH.force(lb, v, float(g), drag=n("swarm_drag")); push = min(KW * 1000 / v, f + m * (V * V - v * v) / (2 * dx), 4 * n("motor_peak_lbft") * n("gear") / (n("wheel_in") / 24) * 4.448)      # as much as it takes to hold 45, if the motors have it
        v2 = max(1.0, v * v + 2 * (push - f) / m * dx); t += dx / ((v + math.sqrt(v2)) / 2); v = math.sqrt(v2); low = min(low, v); kwh += push * dx / 3.6e6 * (1 / EFF if push > 0 else EFF)
    mi = len(s) / 10; return dict(lost_min=(t - mi * 1609.344 / V) / 60, slowest_mph=low / CH.MPH, kwh_mi=kwh / mi)
def both(slope, lb=FULL): a, b = ride(slope, lb), ride(slope, lb, -1); return dict(minutes_lost_end_to_end=[round(q["lost_min"], 1) for q in (a, b)], slowest_mph=[round(q["slowest_mph"]) for q in (a, b)], kwh_a_mile=round((a["kwh_mi"] + b["kwh_mi"]) / 2, 3))

# ---- networks ----
# work/lead/china/factories.json changed while these tests ran (December 25, 2026, 17:46), so both are kept here. "Old freight": 840 boxes a day to and from Rickenbacker, Cincinnati and Cleveland, the harder case, used for every
# answer unless it says otherwise. "New freight": goods out to Rickenbacker, parts back and a little steel, 767 boxes a day that really move (the file says 746 because it takes off 21 a day that Ohio no longer buys from abroad)
FAC, FAC_NEW = load(ME, "factories_old_freight.json"), load(ME, "factories_new_freight.json"); PARK_STOP = {"Clinton County": "Clinton park", "Fayette County, beside the mill": T.JEFF, "Morrow County": "Morrow park", "Ashland and Medina Counties": "Ashland-Medina park"}; MILES = {PARK_STOP[k]: v["mile"] for k, v in FAC["parks"].items() if PARK_STOP[k] != T.JEFF}
FARE = 5                                                                  # the model's name for a factory box, so they can be counted apart
def factory_flows(fac=FAC):
    """factories.json, "flows": those that ride the line, spread evenly over the day (shape 1 in day.c)"""
    end = lambda what: T.RICK if "Rickenbacker" in what or "parts from the trains" in what else "South end" if "Cincinnati" in what else "North end" if "Cleveland" in what else T.JEFF if "steel from the mill" in what else None; out = []
    for f in fac["flows"]:
        if not f["rides"] or f["boxes_a_day"] < 0: continue               # a line below zero only corrects the money
        park, what = f["what"].split(": ", 1); p, e = PARK_STOP[park], end(what); assert e and p != e, f; m = abs({**T.STOP, **MILES}[p] - {**T.STOP, **MILES}[e]); assert abs(m - f["first_miles"]) < 1, (f, m)
        out.append((p, e, f["boxes_a_day"], 1, FARE) if what.startswith("goods") else (e, p, f["boxes_a_day"], 1, FARE))
    assert abs(sum(f[2] for f in out) - fac["boxes_on_line"] + sum(f["boxes_a_day"] for f in fac["flows"] if f["rides"] and f["boxes_a_day"] < 0)) < .01; return out
def add_parks():
    """three more stops on the first line; the fourth park is the mill's stop"""
    for k, m in MILES.items(): T.STOP[k] = m; T.LL[k] = T.point_at(m)
    T.ORDER[:] = sorted(T.STOP, key=T.STOP.get)
def net(name, flows, whole=True, hills=45): return os.path.join(NETS, os.path.basename(T.net(name, flows, whole, hills)[0]))
def wet_net(name, factor):
    """as work/lead/worries/robust.py does it: the first line's miles grow by its own lost minutes, the rest runs at the flat wet speed (its hills aren't measured)"""
    out = []
    for l in open(os.path.join(NETS, name + ".net"), encoding="utf-8"):
        p = l.split()
        if p and p[0] == "L": p[3] = str(float(p[3]) * (factor if p[6] == "1" else 45 / 44.1)); l = " ".join(p) + "\n"
        elif p and p[0] == "G": p[4] = str(float(p[4]) * factor); l = " ".join(p) + "\n"
        out.append(l)
    open(os.path.join(NETS, name + "_wet.net"), "w", encoding="utf-8", newline="\n").writelines(out)
same = lambda a, b: open(a, "rb").read() == open(b, "rb").read()

if __name__ == "__main__":
    F10, F15 = (T.freight(False, old=x, big=False) for x in (10000, 15000))
    # 1. the old line again: the check
    old = dict(slow_spots_30_mph=spots(), at_45=tracks(False), with_slow_spots=tracks(True), slow_spots_cost_min_end_to_end=[round(sum(T.hill(T.STOP[a], T.STOP[b], True)["lost_min"] for a, b in w), 1) for w in (list(zip(T.ORDER, T.ORDER[1:])), [(b, a) for a, b in zip(T.ORDER, T.ORDER[1:])])])
    was = load(W, "traffic-new", "traffic_new.json")["rule"]; assert old["slow_spots_30_mph"] == dict(north=was["north"], south=was["south"]), "the old spots moved"
    assert same(net("old_10000", F10, hills="slow"), os.path.join(L, "day", "whole_both_rules.net")), "not the network behind the sheet"; assert same(net("old_15000", F15, hills="slow"), os.path.join(W, "traffic-new", "nets", "shut_whole_slow.net")), "not the 15,000 a day network"
    IL = load(L, "worries", "ideas_line.json"); w0 = wet_minutes(OLDS); assert abs(w0["north"] - IL["wet end to end, min, north"]) < .15 and abs(w0["south"] - IL["wet end to end, min, south"]) < .15, w0
    print("CHECKS: the old spots, both old networks byte for byte, and the old wet minutes all come out the same")
    # 2. the new line
    use(NEWS); new = dict(slow_spots_30_mph=spots(), at_45=tracks(False), worst_by_part=worst_by_part()); w1 = wet_minutes(NEWS); R["spacing"] = dict(old=old, new=new)
    R["gap_s_on_a_steady_slope"] = {f"{g}% down": round(float(T.gap_ft(45, lambda x: 0 * x - g / 100, 1)[0] / T.FTS[0]), 1) for g in (0, 1, 2, 3)}
    print("NEW LINE, slow spots:", new["slow_spots_30_mph"], "| worst gap by part:", new["worst_by_part"]); print(f"  {'':36s} old, 45 mph   old, with the spots   new, 45 mph everywhere    (seconds from nose to nose for strings of ten; seconds from tail to nose)")
    for k in new["at_45"]: a, b, c = old["at_45"][k], old["with_slow_spots"][k], new["at_45"][k]; print(f"  {k:36s} {a['every_s']:5.1f} {a['gap_s']:5.1f}   {b['every_s']:5.1f} {b['gap_s']:5.1f}          {c['every_s']:5.1f} {c['gap_s']:5.1f} at mile {c['mile']}")
    # the rule again, with each step counted at its real length instead of a tenth of a mile
    true = np.array([float(r["step_ft"]) for r in ROWS]); D = np.concatenate(([0], np.cumsum(true)[:-1])); far = {}
    for w in (1, -1): at = lambda x, w=w: w * NEWS[np.clip(np.searchsorted(D, D + w * x, side="right") - 1, 0, len(D) - 1)]; far[w] = float(T.gap_ft(45, at, len(D)).max() / T.FTS[0])
    R["worst gap, steps at their real length, s"] = [round(far[1], 1), round(far[-1], 1)]; print("  worst gap with every step at its real length:", R["worst gap, steps at their real length, s"], "(north, south)")
    # how close the worst dip (miles 216.8 to 217.5, near Cleveland) comes to needing a slow spot: a little steeper than measured, or a string of ten longer cars (for 53 ft boxes)
    k = np.arange(len(NEWS)); dip = (k >= 2168) & (k <= 2175) & (NEWS < -.01); close = {}
    for add in (0, .001, .002, .003): use(NEWS - add * dip); close[f"{100 * add:.1f}% steeper than measured"] = dict(nose_to_nose_s=round(float(T.ROOM[1, False][0][0].max()), 1), slow_spots=spots()["north"])
    use(NEWS); longer = float(10 * (n("long_car_length_ft") - n("length_ft")) / T.FTS[0]); R["the_dip_near_cleveland"] = dict(limit_s=60, **close, seconds_more_for_ten_53_ft_cars=round(longer, 1), nose_to_nose_s_with_ten_53_ft_cars=round(float(T.ROOM[1, False][0][0].max()) + longer, 1)); print("  the dip near Cleveland:", R["the_dip_near_cleveland"])
    # 3. wet rail, climbs, energy
    T0 = 227 / 45 * 60; R["wet"] = dict(old=w0, new=w1, old_avg_trip_min=round((w0["north"] + w0["south"]) / 2 * n("avg_trip_mi") / n("i71_mi"), 1), new_avg_trip_min=round((w1["north"] + w1["south"]) / 2 * n("avg_trip_mi") / n("i71_mi"), 1), old_factor=1.041, new_factor=round(1 + (w1["north"] + w1["south"]) / 2 / T0, 4)); print("WET RAIL, minutes more end to end:", R["wet"])
    R["climbs"] = dict(kw_at_the_wheels=KW, full_car_lb=FULL, steady_mph={f"{g:g}% up": round(min(45, next(v / 10 for v in range(600, 0, -1) if CH.force(FULL, v / 10 * CH.MPH, g / 100, drag=n("swarm_drag")) * v / 10 * CH.MPH <= KW * 1000)), 1) for g in (1, 1.5, 2, 2.5, 3)}, old_full=both(OLDS), new_full=both(NEWS), old_empty=both(OLDS, n("box_empty_lb") + n("car_lb")), new_empty=both(NEWS, n("box_empty_lb") + n("car_lb"))); print("CLIMBS, a full car:", json.dumps(R["climbs"]))
    # 4. the networks
    net("own_10000", F10); net("own_15000", F15); add_parks(); FL = factory_flows(); fsum = sum(f[2] for f in FL); mix = T.freight(False, old=10000 - fsum, big=False) + FL; net("own_10000_factories", mix); net("factories_alone", FL, whole=False); net("own_10000_parks_empty", F10)
    for k, f in (("old_10000", 1.041), ("old_15000", 1.041), ("own_10000", R["wet"]["new_factor"]), ("own_15000", R["wet"]["new_factor"]), ("own_10000_factories", R["wet"]["new_factor"])): wet_net(k, f)
    R["factories"] = dict(boxes_a_day=round(fsum, 1), flows=[dict(a=a, b=b, boxes=round(x, 1)) for a, b, x, _, _ in FL], stops={k: round(v, 1) for k, v in sorted(T.STOP.items(), key=lambda z: z[1])}, at_45=tracks_ if (tracks_ := {f"{x} > {y}": round(T.hill(T.STOP[x], T.STOP[y])["gap_s"], 1) for a, b in zip(T.ORDER, T.ORDER[1:]) for x, y in ((a, b), (b, a))}) else None)
    json.dump(R, open(os.path.join(ME, "rules.json"), "w", encoding="utf-8", newline="\n"), indent=1); print("nets:", sorted(os.listdir(NETS)))
