"""Does it lock in 3 seconds at 1 mph? Two cars meet, lock, prove it with a tug, then get pulled to 50,000 lb.

Run: python3 work/lock-engineer/join.py            all cases (about a minute), prints the LOCK TIME line, writes join.csv and motion.csv (the slow case, 0 s = first touch)
     python3 work/lock-engineer/join.py --check    the slow case again with half the time step
     python3 work/lock-engineer/join.py --reach    how far off to one side two locks can be and still lock
     python3 work/lock-engineer/join.py --iced     a hook frozen part open, on either car, with and without power (about a minute)
The clock starts when the two locks first touch and stops when the lock is shut, blocked and has held a test tug.
The model is in sim2d.py (seen from above). Up and down reach is a separate sum in sums.py.
"""
import csv
import os
import sys
import time

import numpy as np

import lock as K
import sim2d as S

HERE = os.path.dirname(os.path.abspath(__file__))
FULL, EMPTY = K.FULL_LB, K.BARE_LB     # lb, heaviest and lightest car
ICE = dict(face_ice=0.12, dragA=15.0, dragB=15.0)   # 0.12 in (3 mm) of ice on each face, the test Europe sets for its new coupler; 15 lb-ft of extra drag on each hook plate (guess)
SENSE_S = 0.05        # both bars felt in their hooks, both plates shut, for this long
THINK_S = 0.10        # guess: the two cars swap messages and agree
SERVO_DEG_S = 3000 / 171 * 6      # servo speed after the gearbox: 3,000 rpm motor, 171 to 1
TUG_LB, TUG_OK, TUG_S = 3500.0, 3000.0, 0.20      # the test tug, what the load pin must read on average, over how long. It may never dip under half of that
ICE_GRIP = 300.0      # lb-ft to turn a hook frozen to its housing (302 in sums.py). Kept up all the way, though real ice lets go once it cracks
SERVO_TQ = 7.17 * 0.73756 * 171 * 0.75 * 12       # lb-in at the plate: motor peak torque x gear ratio x 75% (guess)

C = lambda name, off, turn, **k: dict(dict(name=name, off=off, turn=turn, lbA=FULL, lbB=EMPTY, gap0=K.START_GAP if abs(off) > 1 else 9.0), **k)
CASES = [
    C("Straight, clean, greased", 0, 0, mu=0.15),
    C("Straight, ice", 0, 0, mu=0.1, **ICE),
    C("Main line curve 5,000 ft, ice", -0.3, -0.3, mu=0.3, **ICE),
    C("Siding, straight into 1,000 ft, ice", -1.7, -1.2, mu=0.3, **ICE),
    C("On a 1,000 ft curve, ice", 0, -2.5, mu=0.3, **ICE),
    C("Turnout, straight into 500 ft, ice", -3.4, -2.5, mu=0.3, **ICE),
    C("The same turnout, other way, ice", 3.4, 2.5, mu=0.1, **ICE),
    C("On a 500 ft curve, ice", 0, 5.0, mu=0.3, **ICE),
    C("On a 300 ft factory curve, ice", 0, -8.3, mu=0.3, **ICE),
    C("The same curve, other way, wet ice", 0, 8.3, mu=0.1, **ICE),
    C("SLOW CASE: straight into 300 ft, ice", -5.6, -4.1, mu=0.3, **ICE),
    C("The same, other way, wet ice", 5.6, 4.1, mu=0.1, **ICE),
    C("300 ft S curve with 50 ft straight, ice", 5.6, -4.2, mu=0.3, **ICE),
    C("Slow case, empty car runs into full one", -5.6, -4.1, mu=0.3, lbA=EMPTY, lbB=FULL, **ICE),
    C("Slow case, two bare cars", -5.6, -4.1, mu=0.3, lbA=EMPTY, lbB=EMPTY, **ICE),
    C("Slow case, two full cars", -5.6, -4.1, mu=0.3, lbB=FULL, **ICE),
    C("Slow case, full car joins nine", -5.6, -4.1, mu=0.3, lbB=9 * FULL, **ICE),
    C("Slow case, standing car is dead", -5.6, -4.1, mu=0.3, dead=1, **ICE),
    C("Slow case, moving car's hook iced 20 deg open", -5.6, -4.1, mu=0.3, stuck=20.0, **dict(ICE, dragA=ICE_GRIP)),
    C("Slow case, standing car's hook iced 20 deg open", -5.6, -4.1, mu=0.3, stuckB=20.0, **dict(ICE, dragB=ICE_GRIP)),
    C("Slow case, one hook frozen shut", -5.6, -4.1, mu=0.3, **dict(ICE, dragA=600.0)),
    C("Slow case at 0.75 mph", -5.6, -4.1, mu=0.3, mph=0.75, **ICE),
    C("Slow case at 0.5 mph", -5.6, -4.1, mu=0.3, mph=0.5, **ICE),
    C("Straight at 0.25 mph, ice", 0, 0, mu=0.3, mph=0.25, gap0=4.5, **ICE),
    C("Slow case at 0.25 mph", -5.6, -4.1, mu=0.3, mph=0.25, **ICE),
    C("Too tight: 300 ft S curve, no straight", 11.2, -0.1, mu=0.2, **ICE),
]


def run(cases, dt=2.0e-4, pull_to=50000.0, t_max=8.0, film=None):
    """All cases side by side. Where parts sank too deep into each other the time step was too long to trust, so those cases are run once more with half of it."""
    r = run_once(cases, dt, pull_to, t_max, film)
    again = np.flatnonzero(r["sunk"] >= S.SUNK_MAX) if dt > 1.5e-4 else np.array([], int)
    r["redone"] = np.isin(np.arange(len(cases)), again)
    if len(again):
        f = run_once([cases[i] for i in again], dt / 2, pull_to, t_max, int(np.flatnonzero(again == film)[0]) if film in again else None)
        for k, v in f.items():
            if isinstance(v, np.ndarray) and len(v) == len(again):
                r[k][again] = v
        if film in again:
            r["frames"] = f["frames"]
    return r


def run_once(cases, dt, pull_to, t_max, film):
    keys = set(S.Pair.DEFAULT)
    P = S.Pair([{k: v for k, v in c.items() if k in keys} for c in cases], dt=dt)
    n = P.n
    nan = lambda: np.full(n, np.nan)
    sense, block, sure, home, full = nan(), nan(), nan(), nan(), nan()
    felt, dog_max = np.zeros(n), np.zeros(n)
    every = max(1, int(round(0.002 / dt)))                   # the load pin is read every 2 thousandths of a second
    pin = np.full((int(round(TUG_S / 0.002)), n), -1e9)       # its readings over the last TUG_S
    blocked_ok, push_max = np.zeros((n, 2), bool), nan()
    dead = np.array([c.get("dead", 0) for c in cases])       # 1: the standing car's servo is dead. 2: both are, springs only
    wake = np.stack([np.zeros(n), [c.get("wake", 0.0) for c in cases]], 1)      # seconds until a dead standing car's servo starts, fed through the pins
    P.ph[:, 0] = np.radians([c.get("stuck", 0.0) for c in cases])       # hook frozen this far open, deg: moving car
    P.ph[:, 1] = np.radians([c.get("stuckB", 0.0) for c in cases])      # the same, standing car
    hold = np.minimum(P.hold, 0.10 * P.M[:, 1] * S.G)          # the standing car's brakes on icy rail: a tenth of its weight, 6,000 lb at most
    worst_seat, worst_deg, top_pull = np.zeros(n), np.zeros(n), np.zeros(n)
    frames, sunk = [], np.zeros(n)
    has = lambda a: ~np.isnan(a)
    for i in range(int(t_max / dt)):
        t = P.t
        # ---- motors
        speed = np.clip(3000.0 * (P.v0 - P.V[:, 0]), -P.push, P.push)
        rest = np.clip(-1500.0 * P.V[:, 0], -P.push, P.push)
        since = np.where(has(block), t - block, 0.0)
        tugging = -np.minimum(since / 0.2, 1.0) * np.minimum(TUG_LB, 0.95 * hold)
        ramp = -(TUG_LB + (pull_to - TUG_LB) * np.clip((t - np.where(has(sure), sure, 1e9)) / 1.4, 0, 1))[:, None] - 900.0 * P.V
        P.motor[:, 0] = np.where(has(sure), ramp[:, 0], np.where(has(block), tugging, np.where(has(sense), rest, speed)))
        P.motor[:, 1] = np.where(has(sure), ramp[:, 1], np.clip(-3000.0 * P.V[:, 1], -hold, hold))
        # ---- servos: push a lazy hook shut once the faces are home, then block both plates (a dead car's plate is held by the other one through the links)
        home = np.where(np.isnan(home) & (P.gap < 1.0), t, home)
        dog = np.where(has(home)[:, None], np.clip(K.PHI_MAX - SERVO_DEG_S * (t - home[:, None] - THINK_S - 0.06 - wake), K.BLOCK_DEG, K.PHI_MAX), K.PHI_MAX)      # where the closing dogs have got to
        there = has(home)[:, None] & (dog <= K.BLOCK_DEG)
        for k in (0, 1):
            live = dead < (1 if k else 2)
            late = live & has(home) & ~blocked_ok[:, k] & (np.degrees(P.ph[:, k]) > dog[:, k])
            P.servo[:, k] = np.where(late, -SERVO_TQ, 0.0)                              # the dog pushes an open plate shut as it comes
            P.stop[:, k] = np.where(live & there[:, k] & (blocked_ok[:, k] | (np.degrees(P.ph[:, k]) < K.BLOCK_DEG)), np.radians(K.BLOCK_DEG), np.radians(K.PHI_MAX))
            blocked_ok[:, k] |= live & there[:, k] & (np.degrees(P.ph[:, k]) < K.BLOCK_DEG)
        P.step()
        if i == 1 and has(P.touch).any():
            sys.exit(f"These start with parts already touching, raise gap0: {[c['name'] for c, q in zip(cases, has(P.touch)) if q]}")
        t = P.t
        deg = np.degrees(P.ph).max(1)
        ok = (P.seat.max(1) < 0.60) & (deg < K.BLOCK_DEG + 1.0)
        felt = np.where(ok, felt + dt, 0.0)
        sense = np.where(np.isnan(sense) & (felt > SENSE_S), t, sense)
        block = np.where(np.isnan(block) & has(sense) & there.all(1) & (blocked_ok | np.stack([dead > 1, dead > 0], 1)).all(1), t, block)
        need = np.minimum(TUG_OK, 0.8 * hold)
        if i % every == 0:
            pin[(i // every) % len(pin)] = np.where(has(block) & ok, P.pinpull.min(1), -1e9)
            sure = np.where(np.isnan(sure) & (pin.mean(0) > need) & (pin.min(0) > 0.5 * need), t, sure)
        after = has(sure)
        push_max = np.where(np.isnan(push_max) & after, P.peak, push_max)
        sunk = np.where(after, sunk, P.sunk)                                        # deepest overlap on the way in
        worst_seat = np.where(after, np.maximum(worst_seat, P.seat.max(1)), 0)
        worst_deg = np.where(after, np.maximum(worst_deg, deg), 0)
        dog_max = np.where(has(block), np.maximum(dog_max, P.dog.max(1)), 0)
        top_pull = np.where(after, np.maximum(top_pull, P.pinpull.min(1)), 0)
        if film is not None and i % int(round(0.01 / dt)) == 0:
            f = film
            frames.append([round(t, 3), P.Y[f, 0], P.Y[f, 1], P.s[f, 0], P.s[f, 1], *np.degrees(P.th[f]), *np.degrees(P.ph[f]), *np.degrees(P.be[f]), P.gap[f], -P.fpack[f, 0]])
        fin = np.nan_to_num(sure, nan=1e9)
        if (t > fin + 1.9).sum() == n - sum(1 for c in cases if c["name"].startswith("Too tight")):
            break
    seated = after & (worst_seat < 0.60) & (worst_deg < K.BLOCK_DEG + 1.0) & (sunk < S.SUNK_MAX)
    return dict(touch=P.touch, sense=sense, block=block, sure=sure, peak=np.where(has(push_max), push_max, P.peak), pull=top_pull, held=seated, dog=dog_max / 12, sunk=sunk, gap=P.gap, swing=np.abs(np.degrees(P.th)).max(1), frames=frames)


def reach():
    cases = [C(f"{o:+.1f} in", o, 0, mu=m, **ICE) for o in (6.0, -6.0, 6.5, -6.5, 7.0, -7.0, 7.5, -7.5) for m in (0.1, 0.3)]
    r = run(cases, t_max=4.6)
    good = [bool(g) for g in r["held"]]
    for i, c in enumerate(cases):
        print(f"  {c['name']:9s} friction {c['mu']}: {'locks in %.2f s' % (r['sure'][i] - r['touch'][i]) if good[i] else 'does not lock'}")
    sizes = sorted({abs(c["off"]) for c in cases})
    far = max((z for z in sizes if all(g for g, c in zip(good, cases) if abs(c["off"]) <= z)), default=0.0)
    print(f"SIDEWAYS REACH: {far:.1f} in, both ways, wet ice or sticky faces. The line needs 5.6 in (curves.py): {'PASS' if far >= 5.6 else 'MISS'}")


def iced():
    """A hook frozen part open. Live cars have a servo each. A dead car has none, unless its neighbor feeds it through the pins."""
    cases, kinds = [], []
    for where, off, turn in (("straight", 0.0, 0.0), ("300 ft curve", -5.6, -4.1)):
        for deg in (5.0, 10.0, 20.0, 30.0):
            for kind, k in (("moving car", dict(stuck=deg, **dict(ICE, dragA=ICE_GRIP))), ("standing car", dict(stuckB=deg, **dict(ICE, dragB=ICE_GRIP))),
                            ("dead car, no power", dict(stuckB=deg, dead=1, **dict(ICE, dragB=ICE_GRIP))), ("dead car, fed through the pins", dict(stuckB=deg, wake=2.0, **dict(ICE, dragB=ICE_GRIP)))):
                cases.append(C(f"{kind}, hook iced {deg:.0f} deg open, {where}", off, turn, mu=0.3, **k))
                kinds.append(kind)
    r = run(cases, t_max=7.5)
    good = r["held"] & (r["pull"] > 49000)
    took = r["sure"] - r["touch"]
    for i, c in enumerate(cases):
        print(f"  {c['name']:62s} {'%.2f s' % took[i] if good[i] else 'does not lock'}{'   (jams: a bar rams the frozen hook)' if r['sunk'][i] >= S.SUNK_MAX else ''}")
    for kind in dict.fromkeys(kinds):
        w = np.array([k == kind for k in kinds])
        print(f"ICED HOOK, {kind}: {int((w & good).sum())} of {int(w.sum())} lock" + (f", {int((w & good & (took <= 3.0)).sum())} inside 3 s, slowest {took[w & good].max():.2f} s" if (w & good).any() else ""))
    print(f"FALSE YES: {int((~np.isnan(r['sure']) & ~good & (r['sunk'] < S.SUNK_MAX)).sum())} of {len(cases)} iced cases were called locked and then let go")


def main():
    if "--reach" in sys.argv:
        return reach()
    if "--iced" in sys.argv:
        return iced()
    check = "--check" in sys.argv
    cases = [c for c in CASES if c["name"].startswith("SLOW CASE")] if check else CASES
    slow = next(i for i, c in enumerate(cases) if c["name"].startswith("SLOW CASE"))
    t0 = time.time()
    r = run(cases, dt=1.0e-4 if check else 2.0e-4, film=slow)
    rows = []
    print("Seconds from first touch                       mph   hooked  blocked  SURE   hardest push   pulled, with bounce   stayed locked  twist on the block  parts sink in")
    for i, c in enumerate(cases):
        d = lambda a: a[i] - r["touch"][i]
        good = bool(r["held"][i]) and r["pull"][i] > 49000
        rows.append([c["name"], c["off"], c["turn"], c.get("mph", 1.0), c["mu"], c["lbA"], c["lbB"], *(None if np.isnan(d(r[k])) else round(float(d(r[k])), 2) for k in ("sense", "block", "sure")),
                     round(float(r["peak"][i])), round(float(r["pull"][i])), good])
        tx = lambda a: "  --  " if np.isnan(d(a)) else f"{d(a):5.2f} "
        print(f"{c['name']:46s} {c.get('mph', 1.0):4.2f}  {tx(r['sense'])}  {tx(r['block'])}  {tx(r['sure'])}  {r['peak'][i]:9,.0f} lb   {r['pull'][i]:9,.0f} lb     {'yes' if good else 'NO '}        {r['dog'][i]:6,.0f} lb-ft  {r['sunk'][i]:9.2f} in")
    deep = {c["name"]: r["sunk"][i] >= S.SUNK_MAX for i, c in enumerate(cases)}
    at1 = [q for q in rows if q[3] == 1.0]
    done = [q for q in at1 if q[9] is not None and q[12]]
    slowest = max(done, key=lambda q: q[9])
    print(f"\nLOCK TIME: {slowest[9]:.2f} s from first touch to locked and proven, slowest of the {len(done)} cases that lock, out of {len(at1)} at 1 mph ({slowest[0]}). Limit 3.00 s: "
          f"{'PASS' if slowest[9] <= 3.0 else 'MISS'} for those {len(done)}")
    for q in rows:
        if q[9] is None or not q[12] or q[9] > 3.0:
            print(f"MISS: {q[0]}, {q[3]} mph: {'does not lock' if q[9] is None else f'{q[9]:.2f} s' if q[12] else 'jams, parts sink too deep to trust the run' if deep[q[0]] else 'said locked, then let go'}")
    print(f"RUN TWICE: {int(r['redone'].sum())} of {len(rows)} cases sank too deep and were run again with half the time step: {', '.join(c['name'] for c, d in zip(cases, r['redone']) if d) or 'none'}")
    print(f"FALSE YES: {sum(q[9] is not None and not q[12] and not deep[q[0]] for q in rows)} of {len(rows)} cases were called locked and then let go")
    if not check:
        with open(os.path.join(HERE, "join.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow("case,sideways_in,angle_deg,mph,friction,moving_car_lb,standing_car_lb,hooked_s,blocked_s,sure_s,hardest_push_lb,pulled_to_lb,stayed_locked".split(","))
            w.writerows(rows)
        with open(os.path.join(HERE, "motion.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow("t_s,carA_in,carB_in,springA_in,springB_in,swingA_deg,swingB_deg,hookA_deg,hookB_deg,linkA_deg,linkB_deg,gap_in,pull_lb".split(","))
            w.writerows([[round(float(v), 3) for v in [fr[0] - r["touch"][slow], *fr[1:]]] for fr in r["frames"]])
    print(f"(took {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
