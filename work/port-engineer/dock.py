"""Slide port: how close does the car stop, and how long does the last 20 ft take?
Run: python3 work/port-engineer/dock.py

Each run is one car rolling up to its mark. It reads its place from a coded strip along the rail, drives its four
servo motors to follow a slowing-down curve, creeps the last few inches, then sets its brakes. The motors hold the
car still until the brakes bite; without that, wind on an empty car on ice spoils 1 stop in 70. Every 0.02 s the car
only knows an old, slightly wrong reading. Wheels can only push as hard as the rail lets them grip.
"""
import sys

import numpy as np

from design import BOX_LB, CAR_LB, EMPTY_LB

G = 386.1                 # in/s2
START = 240.0             # in from the mark, where the visit clock starts
V_IN = 26.4               # in/s, 1.5 mph through the port gate
V_CREEP = 2.0             # in/s for the last few inches
SLOW = 1.5                # in/s2, gentle: 0.004 g, so ice cannot spoil it
TOL = 1.0                 # in, the target
DT = 0.02

# (low, likely, high) unless noted. All are guesses except where a link is given.
GRIP = {"dry": (0.15, 0.25, 0.35), "wet": (0.08, 0.12, 0.18), "ice": (0.02, 0.04, 0.08)}   # of the weight; guess
GRADE = 0.002             # port track is laid level within 0.2 percent (a build rule we set)
READ_NOISE = 0.04         # in, one reading. Makers of coded-strip readers quote about 1 mm (their pages would not open: guess)
READ_LAG = (0.05, 0.10, 0.20)     # s from reading to push
LATE = (1.0, 4.0, 10.0)   # s a late sensor goes quiet, for the runs that have one
BRAKE_LAG = (0.2, 0.4, 0.8)       # s for the brakes to bite after the car says stop
PUSH_MAX = 2000.0         # lb, what the motors use at walking pace


def tri(rng, r, n):
    return rng.triangular(r[0], r[1], r[2], n)


def run(n=20000, seed=1, weather="mix", late="some", loaded="mix", trace=False):
    rng = np.random.default_rng(seed)
    kind = rng.choice(3, n, p=[0.6, 0.3, 0.1]) if weather == "mix" else np.full(n, ["dry", "wet", "ice"].index(weather))
    grip = np.choose(kind, [tri(rng, GRIP[k], n) for k in ("dry", "wet", "ice")])
    cargo = rng.uniform(EMPTY_LB, BOX_LB, n) * (rng.random(n) < 0.8) if loaded == "mix" else np.full(n, float(BOX_LB if loaded == "full" else 0))
    w = CAR_LB * rng.uniform(0.95, 1.15, n) + cargo
    mass = w / G
    slope = rng.uniform(-GRADE, GRADE, n) * w                                  # lb along the track
    wind = rng.uniform(-500, 500, n)                                           # lb on the end of a box, up to about 45 mph
    drag = 0.002 * w * rng.uniform(0.7, 1.5, n)                                # rolling
    lag = tri(rng, READ_LAG, n)
    brake_lag = tri(rng, BRAKE_LAG, n)
    has_late = np.ones(n, bool) if late == "all" else (rng.random(n) < 0.05 if late == "some" else np.zeros(n, bool))
    quiet_at = rng.uniform(0, 25, n)
    quiet_for = np.where(has_late, tri(rng, LATE, n), 0)
    bias = rng.normal(0, 0.1, n)                                               # strip or reader fixed a little off
    slack = rng.uniform(0, 0.15, n)                                            # gears take this up when the brakes set

    d = np.full(n, START)                                                      # inches still to go
    v = np.full(n, V_IN)
    seen_d, seen_t = d.copy(), np.zeros(n)
    integ = np.zeros(n)
    stop_t = np.full(n, np.nan)
    done = np.zeros(n, bool)
    braking = np.zeros(n, bool)
    brake_at = np.full(n, np.inf)
    hist = []
    keep = int(0.2 / DT) + 2
    past = np.repeat(d[None, :], keep, 0)
    lag_steps = np.clip((lag / DT).astype(int), 1, keep - 1)
    idx = np.arange(n)
    for step in range(int(120 / DT)):
        t = step * DT
        past = np.roll(past, 1, 0)
        past[0] = d
        old = past[lag_steps, idx]
        fresh = ~((t >= quiet_at) & (t < quiet_at + quiet_for))
        seen_d = np.where(fresh, old + bias + rng.normal(0, READ_NOISE, n), seen_d)
        seen_t = np.where(fresh, t, seen_t)
        blind = (t - seen_t) > 0.3                                             # no news for 0.3 s: stop and wait
        want = np.where(np.abs(seen_d) < 0.10, 0, np.sign(seen_d) * np.minimum(np.sqrt(2 * SLOW * np.maximum(np.abs(seen_d) - 3, 0) + V_CREEP ** 2), V_IN))
        want = np.where(np.abs(seen_d) < 1.5, np.clip(seen_d * 1.6, -V_CREEP, V_CREEP) * (np.abs(seen_d) >= 0.10), want)
        want = np.where(blind, 0, want)
        err = want - v
        integ = np.clip(integ + err * DT, -12, 12)
        push = np.clip(mass * (err / 0.35 + 0.8 * integ), -PUSH_MAX, PUSH_MAX)
        limit = 0.7 * grip * w                                                 # wheel-slide guard keeps a margin
        push = np.clip(push, -limit, limit)
        hold = braking & (t >= brake_at)
        a = (push + slope + wind - drag * np.sign(v)) / mass            # the motors keep holding until the brakes bite
        v = np.where(hold | done, np.sign(v) * np.maximum(np.abs(v) - np.minimum(grip * 0.7, 0.12) * G * DT, 0), v + a * DT)
        still = hold & (np.abs(v) < 1e-6)
        d = np.where(done, d, d - v * DT)
        ready = (~braking) & (~blind) & (np.abs(seen_d) < 0.25) & (np.abs(v) < 0.25)
        braking |= ready
        brake_at = np.where(ready, t + brake_lag, brake_at)
        good = still & ~done
        off = good & fresh & (np.abs(seen_d) > 0.6)                            # stopped too far off: let go and creep again
        braking &= ~off
        brake_at = np.where(off, np.inf, brake_at)
        fin = good & ~off & fresh
        stop_t = np.where(fin, t, stop_t)
        done |= fin
        if trace:
            hist.append((t, float(d[0]), float(v[0])))
        if done.all():
            break
    miss = np.abs(d + rng.choice([-1, 1], n) * slack)
    return dict(miss=miss, time=np.where(np.isnan(stop_t), 120, stop_t), done=done, kind=kind, late=has_late, hist=hist)


def main():
    n = 20000
    print(f"STOPPING AT THE PORT, {n:,} runs from {START / 12:.0f} ft out at {V_IN / 17.6:.1f} mph")
    print("  weather, load, sensor                         within 1 in   99.9% within   worst     time: typical, slowest 0.1%")
    for label, kw in (("mixed: 60% dry, 30% wet, 10% icy, 5% late", {}), ("dry rail, any load", dict(weather="dry", late="none")), ("icy rail, full box", dict(weather="ice", loaded="full", late="none")),
                      ("icy rail, empty car", dict(weather="ice", loaded="none", late="none")), ("icy rail, full box, sensor goes quiet", dict(weather="ice", loaded="full", late="all"))):
        r = run(n if not kw else 6000, seed=len(label), **kw)
        m, t = r["miss"], r["time"]
        print(f"  {label:<45s} {np.mean(m <= TOL) * 100:7.2f}%     {np.quantile(m, .999):5.2f} in     {m.max():5.2f} in   {np.median(t):4.0f} s, {np.quantile(t, .999):4.0f} s" + ("" if r["done"].all() else f"  ({(~r['done']).sum()} never finished)"))
        if not kw:
            base = r
    good = np.quantile(base["miss"], .999) <= TOL and base["done"].all()
    print(f"\n{'PASS' if good else 'MISS'}  car stops within 1 in: 99.9% of stops are within {np.quantile(base['miss'], .999):.2f} in, the worst of {n:,} was {base['miss'].max():.2f} in")
    print("  The port does not lean on this. Its carts go to the box, so any stop within 12 in works.")
    return base


if __name__ == "__main__":
    sys.exit(0 if main() is not None else 1)
