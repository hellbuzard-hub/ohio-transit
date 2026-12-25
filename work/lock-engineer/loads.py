"""How hard do ten cars pull and push on this lock? And can that push shove a light car off the rails?

Run: python3 work/lock-engineer/loads.py              writes load_table.csv. Takes a few seconds.
     python3 work/lock-engineer/loads.py --old-car    the same with the shared sheet's 44,000 lb car. Prints only.
It uses the load helper's string model (work/helpers/lock-loads/loads.py, not changed) with this lock's own spring put in:
two ring springs in line at each joint, no loose play. Car weight is the car engineer's new 30,841 lb, the rest comes from spec/numbers.json.
"""
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lock as K                                   # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "helpers", "lock-loads"))
import loads as H                                  # noqa: E402

G = 386.09
H.K_LOCK = K.PACK_K / 2                            # lb per in, both springs of a joint in line
H.SLACK = 0.0                                      # the face pads keep the links tight
H.T_RUN = 9.0                                      # s, long enough for every peak (they come in the first 4 s after the change)
H.DT = 0.004
TOW_SHARE = 0.5                                    # while towing or climbing with dead cars the motors are held to half their peak pull, about 6,000 lb a car. The new motors flat out would put 72,861 lb through the lock
FAULT, USE = "a fault", "normal running"
LABEL = {"1 ": USE, "2a": "emergency stop, today's brakes", "2b": "emergency stop, brakes matched to load", "3a": FAULT, "3b": FAULT, "3c": FAULT, "3d": FAULT, "4a": FAULT, "4b": FAULT,
         "4c": FAULT, "5a": "towing", "5b": FAULT, "6a": FAULT, "6b": FAULT, "7 ": "joining", "8 ": "joining too fast"}


def main():
    old = "--old-car" in sys.argv
    if not old:
        H.CAR_LB = K.BARE_LB
        H.WEIGHT.update(F=K.BARE_LB + 67200, E=K.BARE_LB + 8800, N=K.BARE_LB)
        H.FULL = H.WEIGHT["F"]
    mixes = ["F" * 10, "E" * 10, "FFFFFEEEEE", "EEEEEFFFFF", "NNNNNFFFFF", "FFFFFNNNNN", H.one_in(0, "E", "F"), H.one_in(9, "E", "F")]
    peak = H.MOTOR_N

    def go(which, share=1.0):
        H.MOTOR_N = peak * share
        rs = H.build(which, mixes, ((H.GRIP_DRY, "dry"),))
        for q in rs:
            q.travel = 2 * K.TRAVEL                # both springs flat: then the joint goes ten times stiffer
        out = {k: v for k, v in H.peaks(rs, *H.run_all(rs)).items() if v["pull"][1] or v["push"][1]}
        H.MOTOR_N = peak
        return rs, out
    runs, table = go("1234678")
    more, tow = go("5", TOW_SHARE)
    runs = runs + more
    table.update({k.replace("motors flat out", f"motors held to {TOW_SHARE:.0%} of peak"): v for k, v in tow.items()})
    flat = max(max(v["pull"][0], v["push"][0]) for v in go("5")[1].values())
    print(f"Ten cars, {H.WEIGHT['F']:,.0f} lb each with a full box. Joint spring {H.K_LOCK:,.0f} lb per in. {len(runs)} runs.\n")
    print(f"{'what happens':92s}{'hardest pull':>14s}{'hardest push':>14s}   kind")
    out = []
    for name, row in table.items():
        kind = LABEL.get(name[:2], "")
        out.append([name, round(row["pull"][0]), round(row["push"][0]), kind, row["pull"][1].label if row["pull"][1] else "", row["push"][1].label if row["push"][1] else ""])
        print(f"{name[:91]:92s}{row['pull'][0]:11,.0f} lb{row['push'][0]:11,.0f} lb   {kind}")
    normal = [r for r in out if r[3] in (USE, "towing", "joining", "emergency stop, brakes matched to load")]
    fault = [r for r in out if r not in normal and r[3] != "joining too fast"]
    top = max(max(r[1], r[2]) for r in normal)
    topf = max(fault, key=lambda r: max(r[1], r[2]))
    print(f"\nLOADS: planned running, towing and joining peak at {top:,.0f} lb. The worst fault peaks at {max(topf[1], topf[2]):,.0f} lb ({topf[0]}).")
    print(f"TOWING CAP: motors held to {TOW_SHARE:.0%} of their {peak / H.LBF:,.0f} lb a car while cars in the string are dead. Flat out they would put {flat:,.0f} lb through the lock, over the 50,000 it works at.")
    print(f"The lock is sized for 50,000 lb in use, bends for good above 100,000 lb: {'PASS' if top <= 50000 and max(topf[1], topf[2]) <= 100000 else 'MISS'}")

    # ---- hits: how fast can two cars meet before something folds?
    print("\nHITS (all the speed goes into the two locks; friction and motors left out, so real hits are a little softer)")
    full, empty = H.WEIGHT["F"] / G, H.WEIGHT["N"] / G
    spring = 2 * (K.PACK_P0 + K.PACK_END) / 2 * K.TRAVEL
    sleeve = 2 * K.SLEEVE_LB * (1 - K.SLEEVE_TOL) * K.SLEEVE_IN
    hits = []
    for name, a, b in (("full car into a bare car", full, empty), ("full car into a full car", full, full), ("full car into nine locked full cars", full, 9 * full)):
        m = a * b / (a + b)
        v1, v2 = math.sqrt(2 * spring / m) / 17.6, math.sqrt(2 * (spring + sleeve) / m) / 17.6
        hits.append([name, v1, v2])
        print(f"  {name:40s} springs soak up {v1:4.1f} mph; sleeves fold but save the frames up to {v2:4.1f} mph")

    # ---- side shove on the lightest car
    print("\nSIDE SHOVE (a push along a bent line of cars leans on the wheels)")
    axle = K.BARE_LB / 2                           # the lightest car, no box
    limit = 0.4 + 5.0 / (axle / 1000)              # share of axle weight, https://www.govinfo.gov/content/pkg/FR-2013-03-13/html/2013-04679.htm
    lever = (K.Y_PIVOT + 168.0) / 336.0
    slow = max(max(r[1], r[2]) for r in normal)    # worst planned push: joining, towing, a normal hard stop
    panic = max(topf[1], topf[2])                  # an emergency stop with today's unmatched brakes can happen on any track
    rows = []
    for place, swing in (("main line curve, 5,000 ft", 0.4), ("turnout, 500 ft", 4.1), ("factory curve, 300 ft", 6.8), ("300 ft S curve, no straight", 9.5)):
        deg = swing + math.degrees(2 * 1.4 / (2 * K.ARM))          # 1.4 in = loose play of wheels and springs, each car (guess)
        most = limit * axle / lever / math.sin(math.radians(deg))
        rows.append([place, deg, most, slow, panic])
        print(f"  {place:32s} neck at {deg:4.1f} deg: a {axle * 2:,.0f} lb bare car stands {most:9,.0f} lb of push. Planned worst {slow:,.0f} lb: {'ok' if slow < most else 'TOO MUCH'}. Emergency stop, unmatched brakes {panic:,.0f} lb: {'ok' if panic < most else 'TOO MUCH, a wheel could climb'}")
    if old:
        return
    with open(os.path.join(HERE, "load_table.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["what happens", "hardest pull lb", "hardest push lb", "kind", "cars for the pull (F full, E empty box, N no box)", "cars for the push"])
        w.writerows(out)
        w.writerow([])
        w.writerow(["two cars meet", "springs soak up, mph", "sleeves fold but frames safe up to, mph"])
        w.writerows([[h[0], round(h[1], 1), round(h[2], 1)] for h in hits])
        w.writerow([])
        w.writerow(["push on a bare car", "neck angle, deg", "push it can stand, lb", "worst planned push, lb", "emergency stop with unmatched brakes, lb"])
        w.writerows([[r[0], round(r[1], 1), round(r[2]), round(r[3]), round(r[4])] for r in rows])


if __name__ == "__main__":
    main()
