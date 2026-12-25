"""Slide port: how long one box takes, on or off. Run: python3 work/port-engineer/timing.py

The clock starts when the car is 20 ft from its mark, lining up. It stops when BOTH are true: the box is down with its
locks shut, and the car is free to leave. Move times come from the speeds in design.py, stop times from dock.py.
Delay sizes and how often they happen are guesses, except the first-look success rate: the Swiss carts found the
corners more than 99% of the time (design.NETHS).
"""
import json
import os
import random

import dock
from design import *

LOOK, RELOOK, REAIM, BLAST, LOCK, RELOCK = 3.0, 6.0, 8.0, 10.0, 3.0, 8.0      # s, guesses
CALM = dict(cold=1.0, relook=0, reaim=0, blast=0, stuck=0, late=0.0, pitches=0)


def off(p, dock_s):
    """A box leaves the car and goes to a stand. Rows: step, seconds, is the car still tied up."""
    c = p["cold"]
    return [
        ("Car rolls the last 20 ft and stops", dock_s, True),
        ("Brakes set, car and port agree by radio", 2 + p["late"], True),
        ("Carts look for the four corner holes", LOOK + RELOOK * p["relook"], True),
        ("Empty arms reach across the car's two ends", move_s(AISLE_X, V_REACH_EMPTY * c, A_REACH_EMPTY * c), True),
        ("Arms come down to the holes", LIFT / (V_LIFT_EMPTY * c), True),
        ("Pins go in", 3 + BLAST * p["blast"] + REAIM * p["reaim"], True),
        ("Car's four box locks open", LOCK + RELOCK * p["stuck"], True),
        ("Lift half an inch, weigh it, check nothing moves inside", 0.5 / (V_LIFT_BOX * c) + 4, True),
        ("Lift clear of the car", (LIFT - 0.5) / (V_LIFT_BOX * c), True),
        ("Draw the box in over the aisle", move_s(AISLE_X, V_REACH_BOX * c, A_REACH_BOX), True),
        ("Car sees it is clear and may go", 2, True),
        ("Roll along to the stand", move_s(PITCH * p["pitches"], V_ROLL_BOX * c, A_ROLL_BOX), False),
        ("Reach out over the stand", move_s(STAND_X - AISLE_X, V_REACH_BOX * c, A_REACH_BOX), False),
        ("Set the box down", LIFT / (V_LIFT_BOX * c) + 2, False),
        ("Stand's four locks shut", LOCK, False),
        ("Pins out", 2, False),
        ("Arms come home", move_s(STAND_X - AISLE_X, V_REACH_EMPTY * c, A_REACH_EMPTY * c), False),
    ]


def pick(p):
    """Take a waiting box off its stand and hold it over the aisle."""
    c = p["cold"]
    return [
        ("Carts look for the holes of the waiting box", LOOK + RELOOK * p["relook"], True),
        ("Arms reach over the stand", move_s(STAND_X - AISLE_X, V_REACH_EMPTY * c, A_REACH_EMPTY * c), True),
        ("Arms come down to the holes", LIFT / (V_LIFT_EMPTY * c), True),
        ("Pins go in", 3 + BLAST * p["blast"] + REAIM * p["reaim"], True),
        ("Stand's locks open", LOCK, True),
        ("Lift, weigh, check nothing moves inside", LIFT / (V_LIFT_BOX * c) + 4, True),
        ("Draw the box in over the aisle", move_s(STAND_X - AISLE_X, V_REACH_BOX * c, A_REACH_BOX), True),
    ]


def put_on(p, look=True):
    """Box is over the aisle, car is stopped."""
    c = p["cold"]
    return ([("Carts look for the car's four locks", LOOK + RELOOK * p["relook"], True)] if look else []) + [
        ("Reach out over the car with the box", move_s(AISLE_X, V_REACH_BOX * c, A_REACH_BOX), True),
        ("Set the box down on the car", LIFT / (V_LIFT_BOX * c) + 2, True),
        ("Car's four box locks shut and say so", LOCK + RELOCK * p["stuck"], True),
        ("Pins out, arms up", 2 + LIFT / (V_LIFT_EMPTY * c), True),
        ("Arms come home", move_s(AISLE_X, V_REACH_EMPTY * c, A_REACH_EMPTY * c), True),
        ("Car sees it is clear and may go", 2, True),
    ]


def on(p, dock_s, staged=True):
    start = [("Car rolls the last 20 ft and stops", dock_s, True), ("Brakes set, car and port agree by radio", 2 + p["late"], True)]
    if staged:
        return start + put_on(p)
    roll = [("Roll back to the car with the box", move_s(PITCH * p["pitches"], V_ROLL_BOX * p["cold"], A_ROLL_BOX), True)]
    return start + pick(p) + roll + put_on(p)


def swap(p, dock_s):
    """Full box off to one stand, waiting box on from the next one. The car rolls 57 ft to meet it."""
    a = [(s, t, True) for s, t, _ in off(p, dock_s) if not s.startswith("Car sees")]
    roll = [("Empty carts roll to the next stand", move_s(PITCH, V_ROLL_EMPTY * p["cold"], A_ROLL_EMPTY), True)]
    return a + roll + pick(p) + put_on(p)


def total(rows): return sum(t for _, t, _ in rows)
def car_time(rows): return sum(t for _, t, c in rows if c)


def draw(rng, winter):
    """One day's luck. Everything here is something the port sorts out by itself."""
    return dict(cold=rng.uniform(0.7, 1.0) if winter else 1.0,
                relook=0 if rng.random() > (0.05 if winter else 0.01) else rng.choice([1, 1, 2]),
                reaim=0 if rng.random() > 0.03 else rng.choice([1, 1, 2]),
                blast=int(rng.random() < (0.25 if winter else 0.02)),
                stuck=0 if rng.random() > (0.10 if winter else 0.01) else rng.choice([1, 1, 2]),
                late=0 if rng.random() > 0.05 else rng.uniform(1, 10),
                pitches=int(rng.random() < 0.3) * MAX_ROLL)


# the slowest ordinary case: everything the port can clear by itself, all on one visit
WORST = dict(cold=0.7, relook=2, reaim=2, blast=1, stuck=2, late=10.0, pitches=MAX_ROLL)


def clock(s): return f"{int(s // 60)}:{int(round(s % 60)):02d}" if round(s % 60) < 60 else f"{int(s // 60) + 1}:00"


def main(n=40000):
    d = dock.run(20000, seed=7)
    times = list(d["time"])
    typical = sorted(times)[len(times) // 2]
    slow_stop = max(times)
    rng = random.Random(11)
    print("ONE FULL BOX OFF, nothing going wrong")
    t = 0
    line = []
    for s, dt, busy in off(CALM, typical):
        print(f"  {clock(t):>5s}  {s:<58s} {dt:5.1f} s" + ("" if busy else "   (car already gone)"))
        line.append(dict(step=s, start_s=round(t, 2), end_s=round(t + dt, 2), car_busy=busy))
        t += dt
    print(f"  {clock(t):>5s}  done")
    json.dump({"what": "one full box off, nothing going wrong, from timing.py", "steps": line}, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)

    print(f"\n{n:,} VISITS OF EACH KIND, half of them in deep winter (minutes:seconds)")
    print("  what                                   typical   slowest 1 in 20   slowest 1 in 1,000   worst seen   car tied up, typical")
    keep = {}
    for name, f in (("box off", off), ("box on, port ready and waiting", on), ("box on, port not ready", lambda p, s: on(p, s, False)), ("one off and one on, same car", swap)):
        rows = [f(draw(rng, k % 2 == 0), rng.choice(times)) for k in range(n)]
        a = sorted(total(r) for r in rows)
        c = sorted(car_time(r) for r in rows)
        keep[name] = dict(typical=a[n // 2], p95=a[int(n * .95)], p999=a[int(n * .999)], worst=a[-1], car=c[n // 2], car95=c[int(n * .95)])
        print(f"  {name:<38s} {clock(a[n // 2]):>7s}   {clock(a[int(n * .95)]):>15s}   {clock(a[int(n * .999)]):>18s}   {clock(a[-1]):>10s}   {clock(c[n // 2]):>10s}")

    print("\nTHE SLOWEST ORDINARY CASE: 20 below (everything at 70% speed), slowest stop, sensor 10 s late, holes found on the third")
    print("look, ice blown out of the holes, dented box aimed three times, box locks frozen twice, stand next door")
    worst = {"box off": total(off(WORST, slow_stop)), "box on, port ready and waiting": total(on(WORST, slow_stop)), "box on, port not ready": total(on(WORST, slow_stop, False))}
    for k, v in worst.items():
        print(f"  {k:<38s} {clock(v)}  ({v / 60:.2f} min)")
    ordinary = max(worst.values())
    good = ordinary <= 300
    print(f"\n{'PASS' if good else 'MISS'}  5 minutes a box, on or off: typical {keep['box off']['typical'] / 60:.1f} min off and {keep['box on, port ready and waiting']['typical'] / 60:.1f} min on; slowest ordinary case {ordinary / 60:.1f} min")
    print("      The slowest is a box going on when the machine was busy elsewhere, with every delay at both the stand and the car")
    far = total(off(dict(WORST, pitches=3), slow_stop)) / 60
    print(f"WHY THE NEXT-DOOR RULE: the same bad visit with a stand 3 places (171 ft) away takes {far:.1f} min, which would miss")
    keep["far_stand_min"] = far
    print("\nOUTSIDE THE 5 MINUTES, the port stops and calls a person: a corner hole more than an inch out of place, a box lock that")
    print("will not open in three tries, a box over 67,200 lb, a person inside the fence or the box, wind over 45 mph, a broken cart")
    keep["slowest_ordinary_min"] = ordinary / 60
    json.dump({k: v for k, v in keep.items()}, open(os.path.join(HERE, "timing_result.json"), "w"), indent=1)
    return keep


if __name__ == "__main__":
    main()
