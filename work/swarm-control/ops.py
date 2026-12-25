"""What the walking-pace rule costs, the worst corner of a join, and clearing a dead car. Run: python3 ops.py"""
import numpy as np
from swarm_sim import *
full, empty = CAR + BOX_F, CAR + BOX_E
# 1. worst corner of a runaway in the last inches, everything stacked against us
v = (CREEP_MPH + .05 + 0) * MPH; v = max(v, (CREEP_MPH + .15) * MPH * 1.01)          # runs up to the backup computer's trip line, read 1% low
wind = .5 * 1.225 * 8.0 * (45 * .44704) ** 2 / 4.448                                  # lb, 45 mph gust from behind
for cut in (.1, .2, .3):                                                               # s for the drive contactor to open (guess)
    a = (CREEP_LB + wind) / empty * G + .002 * G; a2 = wind / empty * G + .002 * G
    w = v + a * cut + a2 * max(0, BRAKE_S - cut); print(f"corner: light car, full tailwind, contactor {cut:.1f} s: {w / MPH:.2f} mph  {'PASS' if w <= MPH else 'FAIL'}")
# 2. time lost for one stop to join or split, against rolling by at 45 mph
def secs_to_45(lb, hp=460 * .9):                                                       # 250 kW battery + 93 kW generator, 90% to the wheels (spec)
    v, t, x = .1, 0., 0.
    while v < 45 * MPH:
        f = min(4 * MOTOR, hp * 550 / v, .10 * lb) - .002 * lb - .5 * 1.225 * 8 * (v * .3048) ** 2 / 4.448
        v += f / lb * G * .05; x += v * .05; t += .05
    return t, x
ta, xa = secs_to_45(full); vs = 45 * MPH; td, xd = vs / (SOFT_G * G), vs ** 2 / (2 * SOFT_G * G)
R = run_stand(600, 9); ok = (R["kind"] == 0) & (R["T"]["f1"] == 0); q = run_stand(1200, 11); ok2 = (q["kind"] == 0) & (q["T"]["f1"] == 0)
tj = np.nanmedian(np.r_[R["ttouch"][ok], q["ttouch"][ok2]])
over = ta + td - (xa + xd) / vs
join = 75 + 2.7 + 10                                                                    # s: last 60 ft at a walk (trace: 60 to 0 ft), lock (spec), tug test (guess)
split = 10 + 40 / (2 * MPH)                                                              # s: let go and check (guess), walk 40 ft clear
print(f"full car: 45 to 0 in {td:.0f} s and {xd:,.0f} ft, 0 to 45 in {ta:.0f} s and {xa:,.0f} ft; stopping costs {over:.0f} s before any work. Whole run-in from 2,000 ft to touch: {tj:.0f} s")
one = over + split + join
print(f"one stop on the way, drop the back block and pick up another: {one / 60:.1f} min = {one / 60 / (138 / 45 * 60):.1%} of a 138 mile trip; drop only: {(over + split) / 60:.1f} min")
print(f"building 10 cars parked 40 ft apart, one after another: {9 * (40 / (1.3 * MPH) + 12.7) / 60:.1f} min of moves (1.3 mph average, guess), done while the last box loads")
# 3. room on the track
for s in (0, -.03):
    gap = curve(4 * MOTOR, PLAN_G, s, vs)[0][-1] + MARGIN
    for n in (10, 5): print(f"slope {s:+.0%}, strings of {n}: one every {(gap + n * 43.67) / vs:.0f} s = {3600 / ((gap + n * 43.67) / vs) * n:,.0f} cars an hour each way")
print(f"needed: 6,000 boxes a day x 1.25 for empties x 54% on I-71, half each way, twice the average at the peak (guess) = {6000 * 1.25 * .54 / 2 / 24 * 2:,.0f} cars an hour")
# 4. dead car: brakes let off by the pusher's oil or by hand, pushed by the next string to a side track every 5 miles (guess)
for nm, wait, find, free, mi, mph in (("next car pushes, brake frees by remote", 3, 2, 2, 5, 20), ("worker must drive out and free it by hand", 25, 2, 10, 5, 20)):
    m = wait + find + free + mi / mph * 60; print(f"dead car, {nm}: {m:.0f} min  {'PASS' if m <= 30 else 'FAIL'} (30)")
need = 2 * full * (.03 + .002); print(f"push a dead full car up 3%: {need:,.0f} lb, wet rail gives the pusher {.1 * full:,.0f} lb, motors {4 * MOTOR:,.0f}")
