"""Will it let go? Lock two cars, pull on them, then open the hooks. Model: sim2d.py. Also: what if one link snaps, or a car hits too fast?

Run: python3 work/lock-engineer/release.py     prints a table and the LET GO line, writes release.csv. Under a minute.
"""
import csv
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import join as J                                # noqa: E402
import lock as K                                # noqa: E402
import sim2d as S                               # noqa: E402

R = lambda name, pull, off=0.0, turn=0.0, torque=J.SERVO_TQ, **k: dict(dict(name=name, pull=pull, off=off, turn=turn, torque=torque, lbA=J.FULL, lbB=J.EMPTY, mu=0.2, mph=0.75, gap0=K.START_GAP if off else 4.0), **k)
HAND_LB = 60.0                                  # push on the side lever
HAND_TQ = HAND_LB * 2 * 24.0 * 0.88             # lb-in at the hook plate: 24 in lever swings 90 degrees for the plate's 45, 88% gets there (guess)
CASES = [                                       # pull: plus pulls the cars apart, minus pushes them together
    R("Both servos, no pull", 0, how="both"),
    R("Both servos, 5,000 lb of pull, 300 ft curve, ice", 5000, -5.6, -4.1, how="both", **J.ICE),
    R("Both servos, 11,000 lb of pull, ice", 11000, how="both", **J.ICE),
    R("Both servos, 16,000 lb of pull", 16000, how="both"),
    R("One servo broken: push together at 3,000 lb first", -3000, how="one"),
    R("One servo broken, 300 ft curve, ice, push first", -3000, -5.6, -4.1, how="one", **J.ICE),
    R("Both dead: side lever on one car, then the other, ice", 0, torque=HAND_TQ, how="hand", **J.ICE),
    R("MISTAKE: car A opens, car B still blocked, no pull", 0, how="one", blocked=1),
    R("MISTAKE: the same with 5,000 lb of pull", 5000, how="one", blocked=1),
    R("MISTAKE: the same with 16,000 lb of pull", 16000, how="one", blocked=1),
    R("MISTAKE: the same, pushed together, curve", -3000, -5.6, -4.1, how="one", blocked=1),
]
MUST = 7                                        # the first seven have to come apart, the rest have to hold


def main(dt=2.0e-4):
    keys = set(S.Pair.DEFAULT)
    P = S.Pair([{k: v for k, v in c.items() if k in keys} for c in CASES], dt=dt)
    n = P.n
    pull = np.array([c["pull"] for c in CASES], float)
    tq = np.array([c["torque"] for c in CASES], float)
    how = np.array([c["how"] for c in CASES])
    hold = np.minimum(P.hold, 0.10 * P.M[:, 1] * S.G)
    blocked = np.array([bool(c.get("blocked")) for c in CASES])
    dog = np.zeros(n)
    hooked, start, free = (np.full(n, np.nan) for _ in range(3))
    needed = np.zeros(n)
    caught = np.zeros((n, 2), bool)                                    # a spring catch drops in and holds the plate open until the other nose has left the cup
    has = lambda a: ~np.isnan(a)
    speed_max = np.radians(J.SERVO_DEG_S)
    t0 = time.time()
    for _ in range(int(4.6 / dt)):
        t = P.t
        joined, opening = has(hooked), has(start)
        since = np.where(joined, t - hooked, 0.0)
        late = np.where(opening, t - start, 0.0)
        f = np.minimum(since / 0.6, 1.0) * np.where(pull < 0, np.maximum(pull, -0.9 * hold), pull)
        push = np.clip(3000.0 * (P.v0 - P.V[:, 0]), -P.push, P.push)
        go = opening & (P.seat.min(1) > 1.2) | (late > np.where(how == "hand", 1.6, 0.9)) & (pull <= 0)     # hooks clear, or time to drive apart
        away = np.clip(3000.0 * (-0.5 * S.MPH - P.V[:, 0]), -P.push, P.push)
        P.motor[:, 0] = np.where(go, away, np.where(joined, -f - 900.0 * P.V[:, 0], push))
        P.motor[:, 1] = np.where(joined & ~go, -f - 900.0 * P.V[:, 1], np.clip(-3000.0 * P.V[:, 1], -hold, hold))
        start = np.where(np.isnan(start) & joined & (since > 0.9), t, start)
        for k in (0, 1):
            turn = opening & ((k == 0) | (how == "both") | ((how == "hand") & (late > 0.8)))
            drive = np.clip((np.radians(K.PHI_OPEN + 1.0) - P.ph[:, k]) * 4.0e5, -tq, tq) * np.clip(1.0 - P.phd[:, k] / speed_max, 0.0, 1.0)
            caught[:, k] |= opening & (P.ph[:, k] > np.radians(K.CATCH_DEG))
            keep = np.clip((np.radians(K.CATCH_DEG) - P.ph[:, k]) * 4.0e5, 0.0, 6000.0)
            P.servo[:, k] = np.where(turn & (P.ph[:, k] < np.radians(K.PHI_OPEN)), np.maximum(drive, np.where(caught[:, k], keep, 0)), np.where(caught[:, k], keep, 0.0))
            needed = np.where(turn & np.isnan(free), np.maximum(needed, P.servo[:, k]), needed)
        P.stop[:] = np.radians(K.PHI_MAX)
        P.stop[:, 1] = np.where(blocked & joined, np.radians(K.BLOCK_DEG), P.stop[:, 1])
        P.step()
        dog = np.where(opening, np.maximum(dog, P.dog[:, 1]), dog)
        ok = (P.seat.max(1) < 0.6) & (np.degrees(P.ph).max(1) < 5.0)
        hooked = np.where(np.isnan(hooked) & ok & (P.gap < 0.6), P.t, hooked)
        free = np.where(np.isnan(free) & has(start) & (P.seat.min(1) > 2.5) & (P.gap > 2.0), P.t, free)
    rows = []
    print(f"One servo gives {J.SERVO_TQ / 12:,.0f} lb-ft at the hook plate. Hand lever: {HAND_LB:.0f} lb gives {HAND_TQ / 12:,.0f} lb-ft.\n")
    print(f"{'how':56s}{'cars free in':>14s}{'most twist used':>18s}{'twist on B block':>19s}")
    for i, c in enumerate(CASES):
        b = free[i] - start[i]
        rows.append([c["name"], c["pull"], None if np.isnan(b) else round(b, 2), round(needed[i] / 12), round(dog[i] / 12) if blocked[i] else None])
        print(f"{c['name']:56s}{'stays locked' if np.isnan(b) else f'{b:.2f} s':>14s}{needed[i] / 12:12,.0f} lb-ft" + (f"{dog[i] / 12:11,.0f} lb-ft" if blocked[i] else ""))
    must, wrong = rows[:MUST], rows[MUST:]
    print(f"Deepest any part sinks into another: {P.sunk.max():.2f} in ({'fine' if P.sunk.max() < S.SUNK_MAX else 'TOO DEEP, do not trust: ' + CASES[int(P.sunk.argmax())]['name']})")
    good = all(q[2] is not None for q in must)
    safe = all(q[2] is None for q in wrong)
    print(f"\nLET GO: with up to 16,000 lb of pull, with one servo broken, and by hand from the side with both cars dead. Slowest {max(q[2] or 99 for q in must):.2f} s: {'PASS' if good else 'MISS'}")
    print(f"HOLD ON: one car opening by mistake can't undo a lock the other car still blocks: {'PASS' if safe else 'MISS'}")
    with open(os.path.join(HERE, "release.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["how", "pull_lb", "cars_free_s", "most_twist_lb_ft", "twist_on_the_other_block_lb_ft"])
        w.writerows(rows)
    print(f"(took {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
