"""Hardest hit in 10,000 joins, splits and merges, each with one failure. Run: python3 swarm_sim.py   (about a minute, numpy only)

One table row is one trial: car B (behind, or on the side track) and car A (in front, or on the main).
RULE "stand"  = the rule we set: absolute stopping room at speed, touch only at walking pace on flat track.
RULE "moving" = the best join at 45 mph we could think of, kept to show why it is dropped.
Feet, seconds, pounds. Every fault is put in on purpose in every trial, so counts are NOT accident rates.
"""
import sys
import numpy as np
G, MPH = 32.174, 22 / 15                 # ft/s2; ft/s in one mph
CAR, BOX_E, BOX_F = 31616, 8800, 67200   # lb, spec/numbers.json
MOTOR = 435 * 9.5 / (16.5 / 12)          # lb of push from one motor at peak (spec: 435 lb-ft, 9.5 to 1, 33 in wheel)
ROLL, WET, DRY = 0.002, 0.10, 0.20       # rolling (spec); rail grip (work/car-engineer/brakes.py)
CREEP_LB = 1000                          # lb, most push all four motors can give through the creep resistor (our choice, new part)
CREEP_MPH, TOUCH_MAX = 0.60, 1.0         # set speed of the last few feet
WATCH_S = 0.5                            # s for the second computer to see a runaway and open the drive contactor (guess)
BRAKE_S = 0.3                            # s for the brakes to bite (spec stops use it)
SLOW_S = 1.5                             # s, slow brake (lead's case)
PLAN_G = 0.045                           # g the car plans on, everywhere. Covers ONE of: grip down to 0.05, a dead brake (0.0675), springs at half force (0.045)
MARGIN = 40.0                            # ft always left beyond the worst planned stop
DT = 0.025
SOFT_G = 0.035                          # normal slowing down, gentler than the limit, so the backup computer stays quiet
POINT_G = PLAN_G

FAULTS = ["none", "slow brake 1.5 s", "one brake of four dead", "motor runs away forward", "motor runs away backward",
          "front car's brakes slam on", "front car hits something, stops dead", "radio lost", "late or old message 2 s",
          "false 'clear' message", "one range sensor reads long", "one speed sensor reads low 30%", "wrong weight told (empty/full)",
          "slick patch, grip 0.05", "computer 1 frozen", "wheel locks and slides", "lock will not catch, rebounds", "hook lets go by mistake",
          "track position off 100 ft", "all power, radio and sensors lost"]
NF = len(FAULTS)
S = {n: i for i, n in enumerate(FAULTS)}


def curve(push_lb, brake_g, slope, vmax):
    """Fastest speed from which the car still stops in d ft, whichever ONE thing fails: a runaway motor, or a slow brake. Light car, as it runs away hardest."""
    v = np.linspace(0, vmax, 700)
    a = (brake_g + ROLL + slope) * G                      # slope is negative going down
    run = push_lb / (CAR + BOX_E) * G * WATCH_S
    d_run = v * WATCH_S + run * WATCH_S / 2 + (v + run) * BRAKE_S + (v + run) ** 2 / (2 * a)
    d_slow = v * SLOW_S + v ** 2 / (2 * a)
    return np.maximum(d_run, d_slow), v


LINE_SLOPES = [-0.03, -0.02, -0.01, 0.0, 0.01, 0.02, 0.03]


def trials(n, seed, rule, double=False):
    r = np.random.default_rng(seed)
    kind = np.arange(n) % 3                               # 0 join, 1 split, 2 merge
    f1 = (np.arange(n) // 3) % NF
    F = np.zeros((n, NF), bool); F[np.arange(n), f1] = True
    if double: F[np.arange(n), r.integers(1, NF, n)] = True
    mA, mB = (CAR + np.where(r.random(n) < .4, BOX_E, BOX_F * r.uniform(.5, 1, n)) for _ in range(2))
    grip = r.uniform(WET, DRY, n)
    slope = np.where(kind == 2, r.choice([-.01, 0., .01], n), r.uniform(-.002, .002, n))   # junctions sit on 1% or less, joins on 0.2% or less
    if rule == "moving": slope = r.uniform(-.002, .002, n)
    wind = r.uniform(-45, 45, n)                          # mph gust; no joins above 45
    wind_a = np.sign(wind) * .5 * 1.225 * 8.0 * (wind * .44704) ** 2 / 4.448 * G   # lb force x G; 8.0 m2 from spec
    return dict(r=r, kind=kind, f1=f1, F=F, mA=mA, mB=mB, grip=grip, slope=slope, wB=wind_a / mB, wA=wind_a / mA, line=r.choice(LINE_SLOPES, n))


def brake(T, F, r, n):
    """Braking of a car in ft/s2, before slope: springs matched to weight give 0.10 g +-10%, or whatever the rail will hold."""
    b = .10 * r.uniform(.9, 1.1, n)
    b = np.where(F[:, S["one brake of four dead"]], .75 * b, b)
    b = np.where(F[:, S["wrong weight told (empty/full)"]], b * .5, b)     # springs sit at the light setting: half force (guess)
    g = np.where(F[:, S["slick patch, grip 0.05"]], .05, T["grip"])
    g = np.where(F[:, S["wheel locks and slides"]], .7 * g, g)             # guess
    return np.minimum(b, g) * G


BFAULTS = ["none", "slow brake 1.5 s", "one brake of four dead", "motor runs away forward", "wrong weight told (empty/full)", "slick patch, grip 0.05",
           "one range sensor reads long", "one speed sensor reads low 30%", "radio lost", "late or old message 2 s", "false 'clear' message", "track position off 100 ft", "computer 1 frozen"]


def run_stand(n=10000, seed=1, double=False, plan_g=None, tmax=210.0, margin=MARGIN, one_source=False, creep_lb=CREEP_LB):
    """Splits and merges run on into following at 45 mph. There, a failure in car B is ALSO met with a wreck in front (A stops dead), which is what the spacing is for."""
    T = trials(n, seed, "stand", double); F, kind, r = T["F"], T["kind"], T["r"]
    has = lambda s: F[:, S[s]]
    plan = PLAN_G if plan_g is None else plan_g
    fast = 4 * MOTOR
    tab = {}
    for s in LINE_SLOPES: tab[s] = curve(fast, plan, min(s, 0), 45 * MPH)
    junc = curve(fast, plan, -.01, 45 * MPH)
    side = curve(fast, plan, -.002, 45 * MPH)             # flat side track
    creepd, creepv = curve(creep_lb, POINT_G, -.002, 3 * MPH)
    delay = np.where(has("slow brake 1.5 s"), SLOW_S, BRAKE_S)
    bB, bA = brake(T, F, r, n), brake(T, np.zeros_like(F), r, n)
    acc = .05 * G
    # start
    d0 = np.where(kind == 0, r.uniform(1500, 2500, n), np.where(kind == 1, 0.0, r.uniform(2600, 3200, n)))
    xB = np.zeros(n); vB = np.where(kind == 1, 0., 45 * MPH); vB = np.where(kind == 0, 40 * MPH, vB)
    foul = d0.copy()                                      # merge: the point where the two tracks meet
    xA = np.where(kind == 2, foul - r.uniform(0, 2500, n), d0); vA = np.where(kind == 2, 45 * MPH, 0.)
    # when the failure strikes: half the time in the last 60 ft, else anywhere
    hitgap = np.where(r.random(n) < .5, r.uniform(0, 60, n), r.uniform(0, 1800, n))
    tfault = np.where(kind == 1, r.uniform(0, 150, n), np.where(kind == 2, r.uniform(0, 150, n), 1e9))
    on = np.zeros(n, bool); ton = np.full(n, 1e9)
    trip = np.full(n, 1e9); stopped = np.zeros(n, bool); creep = kind == 1
    worst = np.zeros(n); touches = np.zeros(n, int); first = np.full(n, np.nan); done = np.zeros(n, bool)
    Aend = np.zeros(n, bool); fmot = np.zeros(n); mingap = np.full(n, 1e9)
    far = r.uniform(10, 200, n)
    err = r.uniform(-.3, .3, n); cerr = r.uniform(-.05, .05, n) * MPH        # ft; speed held to +-0.05 mph (guess)
    twreck = np.where((kind != 0) & np.isin(T['f1'], [S[b] for b in BFAULTS[1:]]), r.uniform(60, 200, n), 1e9)
    if double: twreck[:] = 1e9
    # in half the brake trials the normal slowing-down also quits, so the backup computer and the bad brake must do it alone
    lazy = (r.random(n) < .5) & np.isin(T['f1'], [S[b] for b in ('slow brake 1.5 s', 'one brake of four dead', 'wrong weight told (empty/full)', 'slick patch, grip 0.05')])
    ttouch = np.full(n, np.nan)
    t = 0.0
    while t < tmax:
        gapA = xA - xB
        blocked = (kind == 2) & (xA < foul + margin)      # merge: junction still in use, or not proven clear
        gap = np.where(blocked, foul - xB, gapA)
        new = ~on & (np.where(kind == 0, gap < hitgap, t >= tfault))
        ton = np.where(new, t, ton); on |= new
        act = lambda s: on & has(s)
        # what car B believes: the most careful of three separate sources (radar, laser, track position)
        s1 = gap + err + np.where(act("one range sensor reads long"), far, 0) + np.where(act("all power, radio and sensors lost"), 0, 0)
        s2 = gap + .5 * err
        s3 = gap + np.where(act("track position off 100 ft"), 100, 0) + np.where(act("false 'clear' message"), 2000, 0) + np.where(act("late or old message 2 s"), 2 * vA, 0)
        est = s3 if one_source else np.minimum(np.minimum(s1, s2), s3)
        vm1 = vB * np.where(act("one speed sensor reads low 30%"), .7, 1); vm = np.maximum(vm1, vB * .99)
        # speed allowed
        dd = est - margin
        allow = np.where(kind == 0, np.interp(dd, *side), 0.)
        slope = np.where((kind == 1) & (gapA > 120), T["line"], T["slope"])
        for s in LINE_SLOPES:
            m = (kind == 1) & (T["line"] == s)
            allow[m] = np.interp(dd[m], *tab[s])
        allow = np.where(kind == 2, np.interp(dd, *junc), allow)
        creepB = (kind == 0) & (creep | ((est < margin + 20) & (vm < 3 * MPH))); creep = creep | creepB
        allow = np.where(creepB, np.maximum(np.interp(est - 2, creepd, creepv), CREEP_MPH * MPH), allow)
        over = np.where(creepB, .15 * MPH, .5 * MPH)
        lost = act("all power, radio and sensors lost") | (act("radio lost")) | act("computer 1 frozen") & (t - ton > WATCH_S)
        runf = act("motor runs away forward") & (kind != 1) | act("motor runs away forward") & (kind == 1) & ~blocked & (vB > 0)
        caught = runf & (t - ton > WATCH_S)
        trip = np.where((trip > 1e8) & ((vm > allow + over) | lost | caught), t, trip)
        braking = t >= trip + delay
        # car B
        lim = np.where(creepB, creep_lb, np.minimum(fast, 508 * 550 / np.maximum(vB, 5)))
        ext = -slope * G + T["wB"] - ROLL * G * (vB > 0)
        soft = np.sqrt(np.maximum(0, 2 * SOFT_G * G * dd))
        want = np.clip((np.where(creepB, np.maximum(CREEP_MPH * MPH + cerr, np.minimum(.8 * allow, np.sqrt(np.maximum(0, .012 * G * (est - 8))))), np.minimum(.93 * allow, np.where(kind == 1, 1e9, soft))) - vB) / .4, -.08 * G, acc)
        fc = np.clip(want - ext, -np.where(creepB, CREEP_LB / T["mB"] * G, np.where(on, bB, np.minimum(T['grip'], .1) * G)), lim / T["mB"] * G)
        fc = np.where(on & lazy & (fc < 0), 0, fc)
        frozen = act("computer 1 frozen"); fmot = np.where(frozen, fmot, fc)
        fuse = runf & (t - ton <= WATCH_S)
        drive = np.where(fuse, lim / T["mB"] * G, np.where(trip < 1e8, np.where(frozen & (t - ton < WATCH_S), fmot, 0), fmot))
        a = np.where(braking, ext * (vB > 0) - bB, drive + ext)
        hold = (kind == 1) & (gap < margin) | (vB <= 0) & (allow <= 0)       # parked: brakes on, drive contactor open
        vB = np.where(hold & (vB <= .01), 0, np.maximum(0, vB + a * DT))
        # car A
        bad = act("front car's brakes slam on") | act("wheel locks and slides") | act("all power, radio and sensors lost") | act("one brake of four dead") | act("radio lost")
        dead = act("front car hits something, stops dead") | (t >= twreck) & (gapA > 60)
        back = act("motor runs away backward") & (kind != 0)                  # in a join, A is parked with its drive contactor open
        limA = np.where((kind == 1) & (gapA < margin), creep_lb, fast)
        go = (kind == 1) | (kind == 2)
        vt = np.where((kind == 1) & (gapA < margin), 2 * MPH, 45 * MPH)
        aA = np.where(go & ~bad, np.minimum(np.clip((vt - vA) / .5, -.05 * G, acc), limA / T["mA"] * G), 0)
        aA = np.where(back & (t - ton <= WATCH_S), -limA / T["mA"] * G, aA)
        stop = bad | (back & (t - ton > WATCH_S + BRAKE_S))
        coast = back & (t - ton > WATCH_S) & ~stop
        aA = np.where(coast, 0, aA)
        nv = vA + aA * DT
        nv = np.where(stop, np.sign(vA) * np.maximum(0, np.abs(vA) - bA * DT), nv)
        vA = np.where(dead, 0, np.where(kind == 0, 0, nv))
        xB = np.where(done, xB, xB + vB * DT); xA = np.where(done, xA, xA + vA * DT)
        g2 = np.where((kind == 2) & (xA < foul + margin), foul - xB, xA - xB)
        rel = np.where((kind == 2) & (xA < foul + margin), vB, vB - vA)
        c = (g2 <= 0) & (rel > 1e-6) & ~done & ((kind != 1) | (t > .5))
        worst = np.where(c, np.maximum(worst, rel / MPH), worst)
        ttouch = np.where(c & np.isnan(first), t, ttouch)
        first = np.where(c & np.isnan(first), rel / MPH, first)
        touches += c
        relock = c & ~act("lock will not catch, rebounds")
        done |= relock | (touches > 3)
        vB = np.where(c, np.maximum(0, vA - .3 * rel), vB); xB = np.where(c, xA - .02, xB)
        roll = (kind != 0) & (t > 5) & ~done; mingap = np.where(roll & (vB > 0), np.minimum(mingap, g2), mingap)
        t += DT
    return dict(T=T, worst=worst, first=first, mingap=mingap, trip=trip, vB=vB, done=done, gap=g2, kind=kind, xB=xB, xA=xA, foul=foul, ttouch=ttouch)


def run_moving(n=4000, seed=2):
    """Joins (gap 50 ft closing at 0.75 mph) and splits (opening at 5 mph) at 45 mph with every protection we could think of:
    the front car may brake at only 0.05 g, both obey the same timed brake order, a lost link makes both brake at the same moment.
    B sees trouble by radio or radar and brakes as hard as its springs allow. A failure lands at a random gap from 0 to 50 ft."""
    r = np.random.default_rng(seed); f = np.arange(n) % NF
    F = np.zeros((n, NF), bool); F[np.arange(n), f] = True
    T = trials(n, seed, "moving"); m = T["mB"]; join = r.random(n) < .5
    has = lambda s: F[:, S[s]]
    bB, bA = brake(T, F, r, n), .05 * G * np.ones(n)
    bA = np.where(has("front car's brakes slam on"), .10 * G * r.uniform(.9, 1.1, n), bA)
    bA = np.where(has("wheel locks and slides"), .10 * G, bA)
    bA = np.where(has("motor runs away backward"), .05 * G + 508 * 550 / 66 / T["mA"] * G, bA)
    dB = np.where(has("slow brake 1.5 s"), SLOW_S, BRAKE_S) + np.where(has("late or old message 2 s"), .3, .1)   # radar stands in for a late message
    gap = r.uniform(0.1, 50, n); vA = np.full(n, 45 * MPH); vB = vA + np.where(join, .75, -5) * MPH
    dead = has("front car hits something, stops dead"); vA = np.where(dead, 0, vA)
    hit = np.zeros(n); open_ = np.ones(n, bool); t = 0.0
    quiet = np.isin(f, [S[x] for x in ("none", "one range sensor reads long", "one speed sensor reads low 30%", "track position off 100 ft", "lock will not catch, rebounds", "hook lets go by mistake")])
    while t < 60:
        vA = np.maximum(0, vA - np.where(quiet, 0, np.where(t >= .3, bA, 0)) * DT)
        push = np.where(has("motor runs away forward") & (t < WATCH_S), np.minimum(4 * MOTOR, 508 * 550 / 66) / m * G, 0)
        vB = np.maximum(0, vB + (push - np.where(quiet, 0, np.where(t >= dB, bB, 0))) * DT)
        gap += (vA - vB) * DT
        c = open_ & (gap <= 0) & (vB > vA); hit = np.where(c, (vB - vA) / MPH, hit); open_ &= ~c; t += DT
    return f, hit


def run_break(n=4000, seed=3):
    """A locked string at 45 mph and its hook lets go. The wire through the lock breaks too, so both halves brake after 0.3 s.
    Half a second after the break the hook switch tells the front half to stop braking and roll on; the back half stops."""
    r = np.random.default_rng(seed); gap = r.uniform(0, .5, n); rel = np.zeros(n); hit = np.zeros(n); t = 0.0
    front, back = r.uniform(.09, .11, n) * G, np.where(r.random(n) < .5, .05, r.uniform(.075, .11, n)) * G
    while t < 20:
        rel += ((front if .3 <= t < .5 else 0) - (back if t >= .3 else 0)) * DT      # speed of the back half over the front half
        gap = np.maximum(gap - rel * DT, 0); c = (gap <= 0) & (rel > 0); hit = np.where(c, np.maximum(hit, rel / MPH), hit); rel = np.where(c, 0, rel); t += DT
    return hit


def table(R):
    k, f, w = R["kind"], R["T"]["f1"], R["worst"]
    print(f"{'one failure in every trial':<42s}{'join':>8s}{'split':>8s}{'merge':>8s}   ended how (joins)")
    for i, nm in enumerate(FAULTS):
        m = f == i; j = m & (k == 0); t = np.mean(w[j] > 0)
        print(f"{nm:<42s}" + "".join(f"{w[m & (k == q)].max():>8.2f}" for q in range(3)) + f"   {t:4.0%} touched, {1 - t:4.0%} stopped short")


if __name__ == "__main__":
    R = run_stand(); w = R["worst"]; k = R["kind"]
    print("HARDEST HIT, mph. Rule: absolute stopping room at speed, touch only at a walk, on flat track, with a parked car\n"); table(R)
    ok = R["T"]["f1"] == 0
    print(f"\n{len(w):,} trials: {sum(k == 0):,} joins, {sum(k == 1):,} splits, {sum(k == 2):,} merges. With nothing wrong: {np.mean(w[ok & (k == 0)] > 0):.0%} of joins lock at {np.min(w[ok & (k == 0)]):.2f} to {np.max(w[ok & (k == 0)]):.2f} mph, {np.mean((R['xB'] > R['foul'])[ok & (k == 2)]):.0%} of merges get through")
    b = run_break(); print(f"A hook lets go in a locked string at 45 mph, 4,000 more trials: hardest re-touch {b.max():.2f} mph")
    top = max(w.max(), b.max()); print(f"worst_hit_mph {top:.2f}   {'PASS' if top <= TOUCH_MAX else 'FAIL'} (limit {TOUCH_MAX} mph)")
    print("Following gap at 45 mph, ft: " + ", ".join(f"{-s:.0%} down {curve(4 * MOTOR, PLAN_G, s, 45 * MPH)[0][-1] + MARGIN:,.0f}" for s in LINE_SLOPES[3::-1]))
    f, h = run_moving(); print(f"\nTHE OTHER RULE, joining or splitting at 45 mph with every protection we could think of: FAIL, {h.max():.1f} mph")
    for i in range(NF):
        if h[f == i].max() > TOUCH_MAX: print(f"  {FAULTS[i]:<42s}{h[f == i].max():>6.1f} mph, {np.mean(h[f == i] > 1):4.0%} of trials over 1 mph")
    if "--more" in sys.argv:
        print("\nDOES THE TEST BITE? Break one rule at a time (3,000 trials each)")
        for nm, kw in (("plan on 0.0675 g, not 0.045", dict(plan_g=.0675)), ("trust one position source, not the most careful of three", dict(one_source=True)), ("no creep resistor", dict(creep_lb=48000))):
            q = run_stand(3000, 5, **kw)["worst"]; print(f"  {nm:<58s}{q.max():>6.1f} mph, {np.sum(q > 1)} hits over 1 mph")
        q = run_stand(5000, 7, double=True)["worst"]; print(f"TWO failures at once, 5,000 trials: {np.sum(q > 1)} hits over 1 mph, hardest {q.max():.1f} mph")
