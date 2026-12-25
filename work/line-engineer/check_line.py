"""Tests the three "done when" lines and says plainly which are met. Run after corridor.py, bridges.py, farmland.py, costs.py and make_route.py.

Run: python3 work/line-engineer/check_line.py        Needs numpy and shapely. A few seconds. Writes nothing.
  1  every mile of I-71 has a standard cross-section and a cost
  2  6 in to spare under every bridge
  3  no road crossings
"""
import csv
import json
import math
import os

import numpy as np

import bridges
import corridor as c
import farmland

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, n)
DRAWN = {"middle": "section_middle.svg", "wide middle": "section_middle.svg", "tight middle": "section_middle.svg", "river bridge": "section_other.svg",
         "split roads": "section_other.svg", "raised": "section_other.svg", "farmland": "section_other.svg"}
# from the car engineer, December 25: numbers.json (car_lb, springs_lb_in) and car.py / ride.py (axle weight below the springs, spring spacing, lightest wheel loads)
CAR_LB, EMPTY_BOX_LB, AXLE_LB, SPRING_OUT_IN, BOX_HALF_IN = 30841, 8800, 4878, 39.5, 48
K_SOFT, KNEE_LB, K_STIFF = 2200.0, 8500.0, 8000.0
KEEPS_ROUGH, KEEPS_WIND = .58, .10                      # share of its load the lightest wheel keeps with an empty box: roughest class 4 track at 45 mph; strongest side wind it may run in at 45 mph (65 mph)


def squash(lb):
    return max(lb, 0) / K_SOFT if lb <= KNEE_LB else KNEE_LB / K_SOFT + (lb - KNEE_LB) / K_STIFF


def rises():
    """Inches the box top can rise with an empty box on board: on rough track, and at the windward top corner in the strongest side wind allowed."""
    wheel = (CAR_LB + EMPTY_BOX_LB) / 4
    still = wheel - AXLE_LB / 2                         # load on one wheel's springs, standing
    rough = squash(still) - squash(still - (1 - KEEPS_ROUGH) * wheel)
    up = squash(still) - squash(still - (1 - KEEPS_WIND) * wheel)
    down = squash(still + (1 - KEEPS_WIND) * wheel) - squash(still)
    lean = math.atan((up + down) / (2 * SPRING_OUT_IN))
    tall = c.CAR["top_in"] - 20                         # box top above the springs
    return rough, (up - down) / 2 + BOX_HALF_IN * math.sin(lean) - tall * (1 - math.cos(lean))


def every_mile():
    cost = {(float(r["from_mile"]), float(r["to_mile"])): r for r in csv.DictReader(open(F("costs.csv"), encoding="utf-8"))}
    good, bad, n = 0, [], int(math.ceil(c.END_OF_I71 * 10))
    for k in range(n):
        m = k / 10
        here = [s for s in c.STRETCHES if s[0] <= m < s[1]]
        r = cost.get((here[0][0], here[0][1])) if len(here) == 1 else None
        ok = r is not None and os.path.exists(F(DRAWN[here[0][2]])) and all(float(r[q + "_musd_per_mile"]) > 0 for q in ("low", "likely", "high")) and here[0][4]
        good += bool(ok)
        bad += [] if ok else [m]
    print(f"{'PASS' if good == n else 'MISS'}  1. Every mile of I-71 has a cross-section and a cost: {good:,} of {n:,} tenths of a mile, 0 to {c.END_OF_I71}" + (f"; missing at {bad[:5]}" if bad else ""))
    full = sum(b - a for a, b in c.FULL)
    used = sum(s[1] - s[0] for s in c.STRETCHES if s[3])
    print(f"      The base plan uses {used:.1f} of them. The middle is full for {full:.1f}: {', '.join(f'{a:g} to {b:g}' for a, b in c.FULL)}. The other {c.END_OF_I71 - full - used:.1f} fit but are not used.")
    return good == n


def every_bridge():
    B = [r for r in bridges.over() if r["base_plan"] == "yes"]
    K = [r for r in B if r["height_ft"] != ""]
    low = min(K, key=lambda r: r["spare_in_new_car_slab"])
    ok = [r for r in K if r["spare_in_new_car_slab"] >= c.SPARE]
    blind = [r for r in B if r["height_ft"] == ""]
    rough, wind = rises()
    passed = len(ok) == len(B)
    print(f"{'PASS' if passed else 'MISS'}  2. 6 in to spare under every bridge: {len(ok)} of {len(B)} on the base plan proven. " + (f"Not proven: {', '.join(r['bridge'] + ' at mile ' + str(r['i71_mile']) for r in blind)}, no height on record." if blind else ""))
    print(f"      The lowest is {low['height_ft']} ft, {low['bridge']}, mile {low['i71_mile']}: {low['spare_in_new_car_slab']:.1f} in to spare after {c.CAR['bounce_in']} in of bounce and {c.TROUGH['track_error_in']} in of track error.")
    print(f"      Bounce, from the car engineer's springs with an empty box: {rough:.1f} in on the roughest legal track, so {c.CAR['bounce_in']} covers it: {'yes' if rough <= c.CAR['bounce_in'] else 'NO'}.")
    in_wind = 12 * low["height_ft"] - c.TROUGH["rail_above_lane_in"] - c.CAR["top_in"] - c.TROUGH["track_error_in"] - wind
    print(f"      In the strongest side wind it may run in, the top corner rises {wind:.1f} in. That still leaves {in_wind:.1f} in: {'PASS' if in_wind >= c.SPARE else 'MISS'}.")
    for r in blind:
        old = bridges.NO_HEIGHT.get(r["i71_mile"], {}).get("replaced_ft")
        print(f"      {r['bridge']} must measure at least {c.height_needed_in() / 12:.2f} ft. Reasons to expect it does: Ohio's rule for a new bridge over an interstate is {bridges.OHIO_NEW_FT} ft"
              + (f", and the one it replaced stood {old:.1f} ft." if old else "."))
    new = farmland.CLEAR_FT * 12 - c.CAR["top_in"] - c.CAR["bounce_in"] - c.TROUGH["track_error_in"]
    print(f"      New road bridges on farmland stand {farmland.CLEAR_FT * 12:.0f} in above the rail: {new:.0f} in to spare.")
    return passed


def no_crossings():
    R = farmland.crossings()
    fixes = {"road": {"road over", "line over", "closed"}, "railroad": {"line over"}, "stream": {"bridge", "culvert"}}
    at_level = [r for r in R if r["fix"] not in fixes[r["what"]]]
    n = lambda what, fix: sum(r["what"] == what and r["fix"] == fix for r in R)
    roads, rails = sum(r["what"] == "road" for r in R), sum(r["what"] == "railroad" for r in R)
    ok = not at_level
    print(f"{'PASS' if ok else 'MISS'}  3. No road crossings on the main line: {len(at_level)} of the {roads} roads and {rails} railroads on farmland are met at their own level.")
    print(f"      {n('road', 'road over')} roads go over the line on new bridges, {n('road', 'line over')} go under it, {n('road', 'closed')} small ones are closed and joined to the next. The line goes over all {n('railroad', 'line over')} railroads.")
    print("      In the middle of I-71 every crossing road already goes over or under the highway: Ohio allows no level crossings on freeways (design manual 701.2). The gaps police use to turn round are closed by the wall.")
    print("      Not shown: spurs to plants. The rule is a bridge at every public road, but no spur has been laid out yet.")
    return ok


def extras():
    """The route file agrees with the tables, joins up, and curves gently enough."""
    G = json.load(open(F("route.geojson"), encoding="utf-8"))["features"]
    L = [f for f in G if f["geometry"]["type"] == "LineString"]
    cost = {(float(r["from_mile"]), float(r["to_mile"])): r for r in csv.DictReader(open(F("costs.csv"), encoding="utf-8"))}
    same = all(abs(f["properties"][f"cost_{q}_musd_per_mile"] - float(cost[(f["properties"]["from_i71_mile"], f["properties"]["to_i71_mile"])][f"{q}_musd_per_mile"])) < .051 for f in L for q in ("low", "likely", "high"))
    k = 364567 * math.cos(math.radians(40))
    ft = lambda p, q: math.hypot((p[0] - q[0]) * k, (p[1] - q[1]) * 364567)
    base = sorted((f for f in L if f["properties"]["base_plan"]), key=lambda f: f["properties"]["from_i71_mile"])
    gap = max(ft(a["geometry"]["coordinates"][-1], b["geometry"]["coordinates"][0]) for a, b in zip(base[:-1], base[1:]))
    miles = sum(f["properties"]["miles"] for f in base)
    print(f"{'PASS' if same and gap < 100 else 'MISS'}  Route file: {len(L)} stretches, base plan {miles:.1f} miles in {len(base)} pieces, biggest gap between pieces {gap:.0f} ft, costs {'match' if same else 'DO NOT match'} costs.csv")
    P = np.array(json.load(open(F(os.path.join("data", "bypass_line.json"))))["points"])
    xy = np.column_stack([P[:, 1] * k, P[:, 2] * 364567])
    r = []
    for a, b, d in zip(xy[:-4], xy[2:-2], xy[4:]):
        A, B_, C_ = np.hypot(*(b - a)), np.hypot(*(d - b)), np.hypot(*(d - a))
        area = abs((b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])) / 2
        r.append(A * B_ * C_ / (4 * area) if area > 1 else 1e9)
    print(f"{'PASS' if min(r) >= 1350 else 'MISS'}  Curves: the tightest on farmland is {min(r):,.0f} ft; 45 mph needs about 1,350")
    side = c.TROUGH["track_to_wall_ft"]
    leg = (c.TROUGH["track_spacing_ft"] - 4) / 2
    print(f"{'PASS' if min(side, leg) >= 8 else 'MISS'}  Side room: {side:g} ft from the middle of a track to the wall and {leg:g} ft to a leg's crash wall; Ohio law asks 8 (Revised Code 4963.42). The shoe reaches {c.CAR['shoe_in'] / 12:.1f} ft.")
    print(f"MISS  Side room by the state's own manual: it normally wants 18 ft to anything beside a railroad (section 701.3). Legs in the middle leave {leg:g}. The state must allow it.")


if __name__ == "__main__":
    done = [every_mile(), every_bridge(), no_crossings()]
    extras()
    print(f"\n{sum(done)} of 3 done. " + ("" if all(done) else "One bridge has to be measured before the second can pass."))
