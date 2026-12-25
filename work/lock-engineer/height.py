"""Two locks that meet at different heights: does the guide lip bring them level, how hard must the car push, and how long does it take?

Run: python3 work/lock-engineer/height.py      a few seconds
Seen from the side. The higher car's guide lip slides under the lower car's peg. Each neck tilts on its bearing against its support
spring until the peg drops into the cup. What moves: both cars along the track, both necks up and down. join.py is the same thing seen from above.
"""
import json
import math
import os

import numpy as np

import lock as K
import sim2d as S

HERE = os.path.dirname(os.path.abspath(__file__))
PUSH = json.load(open(os.path.join(HERE, "..", "..", "spec", "numbers.json"), encoding="utf-8"))
PUSH = next(d["creep_push_lb"]["value"] for d in (PUSH, *[v for v in PUSH.values() if isinstance(v, dict)]) if "creep_push_lb" in d)      # lb, all the motors may push while creeping
SPRING = 100.0                 # lb at the face for each inch up or down: neck support spring (guess; 70 to 130 tried)
MU = (0.1, 0.2, 0.3)           # friction on the lip: wet ice, greased steel, dry steel (guess, same as join.py)
G = S.G


def quasi(h, mu, k=SPRING):
    """Push that holds two noses still on the 45 degree lip, h inches apart: each neck gives half."""
    return h / 2 * k * (1 + mu) / (1 - mu)


def meet(cases, dt=1.0e-4, t_max=6.0):
    """Each case: h (in), mu, mph, moving car lb, standing car lb, k, and whether the higher car is the moving one."""
    get = lambda k: np.array([c[k] for c in cases], float)
    n, h0, mu, k = len(cases), get("h"), get("mu"), get("k")
    v0 = get("mph") * S.MPH
    M = np.stack([get("lbA"), get("lbB")], 1) / G
    I = (S.NOSE_LB * ((K.ARM - K.F) ** 2 + 36.0) + S.NECK_LB * 144.0) / G       # one nose about its bearing
    C = 2 * 0.3 * math.sqrt(k.min() * K.ARM ** 2 * I)
    hold = np.minimum(6000.0, 0.10 * M[:, 1] * G)
    hi, lo = np.zeros(n), np.zeros(n)                                            # tilt of the higher and lower neck, radians, up = plus
    hid, lod = np.zeros(n), np.zeros(n)
    Y, V = np.zeros((n, 2)), np.stack([v0, np.zeros(n)], 1)
    gap0 = K.PEG_LEN + K.LIP_FWD + 0.5
    along = np.linspace(0.3, K.PEG_LEN - 0.3, 14)                                # points along the bottom edge of the peg, 0.3 in rounded tip
    first, home, peak, motor_peak, sunk = np.full(n, np.nan), np.full(n, np.nan), np.zeros(n), np.zeros(n), np.zeros(n)
    s45 = math.sqrt(0.5)
    for i in range(int(t_max / dt)):
        t = i * dt
        gap = gap0 - Y[:, 0] - Y[:, 1]
        # peg points on the lower nose, seen from its own bearing, then from the higher nose's bearing
        px, pz = K.ARM + along, -K.PEG_HALF
        cl, sl, ch, sh = np.cos(lo)[:, None], np.sin(lo)[:, None], np.cos(hi)[:, None], np.sin(hi)[:, None]
        lx, lz = px * cl - pz * sl, px * sl + pz * cl                             # ahead of the lower bearing, above it
        wx, wz = (2 * K.ARM + gap)[:, None] - lx, lz - h0[:, None]                # ahead of the higher bearing, above it
        nx, nz = wx * ch + wz * sh, -wx * sh + wz * ch                            # in the higher nose's own axes
        fwd = nx - K.ARM                                                          # ahead of its face
        top = np.where(fwd > K.LIP_FWD, -99.0, np.where(fwd > -0.7, -K.LIP_IN - fwd, -K.WEB_IN))
        slope = fwd > -0.7
        deep = np.where(slope, (top - nz) * s45, top - nz)
        on = deep > 0
        # speeds of the peg point against the lip, in the higher nose's axes (small terms left out)
        vx = -(V[:, 0] + V[:, 1])[:, None] + (lod[:, None] * lz)
        vz = lod[:, None] * lx - hid[:, None] * wx
        ax_, az_ = np.where(slope, s45, 0.0), np.where(slope, s45, 1.0)           # square to the lip: outward and up
        into = -(vx * ax_ + vz * az_)
        f = np.where(on, np.maximum(4.0e4 * deep + 25.0 * into, 0.0), 0.0)
        tx, tz = az_, -ax_                                                        # along the lip, down and out
        rub = -mu[:, None] * f * np.tanh((vx * tx + vz * tz) / 0.5)
        Fx, Fz = f * ax_ + rub * tx, f * az_ + rub * tz                           # on the peg: back the way it came, and up
        fx, fz = Fx.sum(1), Fz.sum(1)
        first = np.where(np.isnan(first) & on.any(1), t, first)
        sunk = np.maximum(sunk, deep.max(1))
        pad = np.maximum(K.PAD_OUT - gap, 0) * K.PAD_K
        lod_ = ((Fz * lx).sum(1) + (Fx * lz).sum(1) - k * K.ARM ** 2 * lo - C * lod) / I
        hid_ = (-(Fz * wx).sum(1) + (Fx * wz).sum(1) - k * K.ARM ** 2 * hi - C * hid) / I
        lod, hid = lod + lod_ * dt, hid + hid_ * dt
        lo, hi = lo + lod * dt, hi + hid * dt
        motor = np.clip(3000.0 * (v0 - V[:, 0]), -PUSH, PUSH)
        brake = np.clip(-3000.0 * V[:, 1], -hold, hold)
        V[:, 0] += (motor - fx - pad) / M[:, 0] * dt
        V[:, 1] += (brake - fx - pad) / M[:, 1] * dt
        Y += V * dt
        peak = np.where(np.isnan(home), np.maximum(peak, fx), peak)
        home = np.where(np.isnan(home) & (gap <= K.PAD_OUT), t, home)
        if (~np.isnan(home)).all():
            break
    return dict(first=first, home=home, took=home - first, push=peak, tilt=np.degrees(np.maximum(np.abs(lo), np.abs(hi))), sunk=sunk, gap=gap)


def across():
    """How far out of line sideways the lower peg's tip can be and still land on the higher car's lip with 1 in to spare."""
    tip = [x for x, y in K.mated(K.peg()).exterior.coords if y < K.F + 1.0]      # the outer inch or so of the other peg, seen from this nose
    return K.LIP_X[0] + 1.0 - max(tip), K.LIP_X[1] - 1.0 - min(tip)


def main():
    reach = K.LIP_OUT - K.PEG_HALF
    print(f"HEIGHT REACH: the guide lip takes {reach:.2f} in up or down. Need {K.HEIGHT_NEED} in, and {K.HEIGHT_NEED_6040} in with a full box loaded 60/40: {'PASS' if reach >= K.HEIGHT_NEED_6040 - 1e-9 else 'MISS'}")
    for h in (K.HEIGHT_NEED, K.HEIGHT_NEED_6040):
        print(f"  Steady push, {h} in apart, by hand sum: " + ", ".join(f"{quasi(h, m):,.0f} lb at friction {m}" for m in MU) + f". The car may push {PUSH:,.0f} lb")
    stick = max(m / 100 for m in range(10, 90) if quasi(K.HEIGHT_NEED_6040, m / 100) <= PUSH)
    stiff = PUSH / quasi(K.HEIGHT_NEED_6040, 0.3, 1.0)
    print(f"  Limits at {K.HEIGHT_NEED_6040} in and {PUSH:,.0f} lb: friction up to {stick:.2f} with the {SPRING:.0f} lb per in spring, or a spring up to {stiff:.0f} lb per in at friction 0.3")
    cases = [dict(h=h, mu=m, mph=v, lbA=a, lbB=b, k=k) for h in (K.HEIGHT_NEED, K.HEIGHT_NEED_6040) for m in MU for v in (0.55, 0.6, 0.65)
             for a, b in ((K.BARE_LB, K.FULL_LB), (K.FULL_LB, K.BARE_LB), (K.BARE_LB, K.BARE_LB)) for k in (70.0, 100.0, 130.0)]
    r = meet(cases)
    ok = ~np.isnan(r["home"])
    for h in sorted({c["h"] for c in cases}):
        w = np.array([c["h"] == h for c in cases])
        print(f"  Stepped through time, {h:.2f} in apart, 0.55 to 0.65 mph: {int((w & ok).sum())} of {int(w.sum())} come level and home, {r['took'][w & ok].min():.2f} to {r['took'][w & ok].max():.2f} s from first touch, hardest touch {r['push'][w].max():,.0f} lb, neck tilts {r['tilt'][w].max():.1f} degrees")
    slow = float(np.nanmax(r["took"]))
    print(f"COMING LEVEL: {int(ok.sum())} of {len(cases)} cases with no more than {PUSH:,.0f} lb of motor push, slowest {slow:.2f} s, parts sink in {r['sunk'].max():.2f} in at most: {'PASS' if ok.all() else 'MISS'}")
    a, b = across()
    print(f"  At full height difference the lip still finds the peg when the locks are {a:+.1f} to {b:+.1f} in out of line sideways (hand sum, 1 in of overlap).")
    f = r["push"].max() * math.sqrt(2)
    z = 2 * 0.5 * 3.5 ** 2 / 6 + (K.LIP_X[1] - K.LIP_X[0]) * 0.6 ** 2 / 6
    print(f"  Lip and ribs, {f:,.0f} lb square to the tip: {f * K.LIP_FWD * math.sqrt(2) / z / 1000:.0f} ksi of the {K.GRADE_E['y']:.0f} that bends it")
    import join as J
    straight = [J.C(f"straight, friction {m}", 0, 0, mu=m, mph=0.6, lbA=a, lbB=b, **J.ICE) for m in (0.1, 0.3) for a, b in ((K.FULL_LB, K.BARE_LB), (K.BARE_LB, K.FULL_LB))]
    j = J.run(straight, t_max=4.0)
    rest = float((j["sure"] - j["touch"]).max())
    print(f"HEIGHT AND LOCK: {slow:.2f} s to come level and home plus {rest:.2f} s for the slowest straight, icy join at 0.6 mph (join.py) = {slow + rest:.2f} s, all {int(j['held'].sum())} of {len(straight)} hold. Limit 3.00: {'PASS' if slow + rest <= 3 and j['held'].all() else 'MISS'}")
    return slow


if __name__ == "__main__":
    main()
