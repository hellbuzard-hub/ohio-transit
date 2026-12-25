"""28 ft between two stiff axles, on our real curves. Side push, climbing, wear, sway with softer axle mounts.
Run: python3 work/break-physics/curves.py   (needs numpy, under a minute). Uses the car engineer's own ride_model.py, unchanged."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); sys.path.insert(0, os.path.join(W, "car-engineer"))
import ride_model as rm
KT = 65.0e6
def model(box, **k):
    p = dict(car_lb=31445.0, car_cg_in=23.9, unsprung_axle_lb=4878.0, spring=(2200.0, 8500.0, 8000.0), damp=600.0 if box == "full box" else 300.0, spring_half_in=39.5, hold_half_in=39.5, frame_twist=KT); p.update(k)
    return rm.Model(rm.car(**p), box)

# 1. the real curves
def radii(P, win):
    """radius, ft, every 0.05 mile: turn of heading over a window, after smoothing points over 0.1 mile"""
    P = np.array(P, float); s = np.arange(P[0, 0], P[-1, 0], .05)
    k = 364567 * math.cos(math.radians(40.2)); x = np.interp(s, P[:, 0], P[:, 1]) * k; y = np.interp(s, P[:, 0], P[:, 2]) * 364567
    f = lambda q: np.convolve(np.pad(q, 2, mode="edge"), np.ones(5) / 5, "valid"); x, y = f(x), f(y); n = max(1, round(win / 2 / .05))
    a = np.unwrap(np.arctan2(np.diff(y), np.diff(x))); L = np.hypot(np.diff(x), np.diff(y)); S = np.r_[0, np.cumsum(L)]
    r = [abs((S[i + n] - S[i - n]) / max(1e-9, abs(a[i + n] - a[i - n]))) for i in range(n, len(a) - n)]
    return s[n:n + len(r)], np.array(r)
if __name__ == "__main__":
    LE = os.path.join(W, "line-engineer", "data")
    i71 = json.load(open(os.path.join(LE, "i71_shape.json"))); by = json.load(open(os.path.join(LE, "bypass_line.json")))["points"]
    allr = []
    for name, pts, keep in (("I-71 (built parts)", i71, lambda m: (26.5 <= m) & (m <= 94.8) | (139.2 <= m) & (m <= 231.4)), ("farmland", by, lambda m: m >= 0)):
        s, r = radii(pts, .3); q = keep(s); r = r[q]; allr.append(r)
        print(f"{name}: {len(r) * .05:.0f} miles; tightest {r.min():,.0f} ft, 1 in 100 under {np.percentile(r, 1):,.0f}; share under 3,000 ft {(r < 3000).mean():.1%}, 6,000 ft {(r < 6000).mean():.1%}, 10,000 ft {(r < 10000).mean():.1%}")
    R = np.concatenate(allr); tight = R.min()

    # 2. angle, side push, climbing: rigid axles, 45 mph and 3 mph
    print("\nCAR ENGINEER'S MODEL, dry rail, class 4 track; angle to rail, side push over load on the leading outer wheel (climbs over 1.0)")
    for ft, mph in ((tight, 45), (1350, 45), (1000, 45), (1000, 10), (500, 10), (300, 3)):
        out = []
        for b in rm.BOXES:
            m = model(b); tw, gg = (rm.TRACK[4]["twist"], 57.5) if mph > 10 else (rm.TRACK[2]["twist"], 57.75)
            for w in (28.0, 5.83):
                lv, q, ang = model(b, wheelbase_ft=w).curve(ft, mph, tw, gg, 3.0 if mph > 10 else None); out.append((lv, ang))
        print(f"  {ft:6,.0f} ft at {mph:2d} mph: ours {out[0][1]:.2f} deg, L/V full {out[0][0]:.2f}, empty box {out[2][0]:.2f}, no box {out[4][0]:.2f} | a freight truck, 5 ft 10 in: {out[1][1]:.2f} deg, {out[1][0]:.2f}")

    # 3. what a softer mount buys: can the axle turn itself to point along the curve?
    print("\nSOFTER AXLE MOUNT (fore-and-aft stiffness at each bearing). Turning grip = 2 x f11 x E0 x (difference of rolling radius)/r0; needs k x angle")
    m = model("full box"); f11, f22 = m.creep(m.q0); r0, E0 = 16.5, rm.E0
    for kx in (60000, 40000, 30000, 20000, 10000, 4000):
        row = []
        for lam in (.05, .2, .4):
            for b in rm.BOXES:
                mm = model(b, hold_long=float(kx)); row.append(mm.sway_speed(lam)[0] or 121)
        steer = []
        for ft in (tight, 1350, 1000, 300):
            need = 2 * kx * 39.5 ** 2 * (14 / ft)                        # lb-in to turn the axle fully to the curve
            # available: outer wheel must run on dr = 2*r0*E0/R bigger than the inner; what is left of the cone at the play we have turns it
            want = 2 * r0 * E0 / (ft * 12); have = 2 * .2 * .375          # worn wheel, 0.375 in sideways each way
            spare = max(0, min(2 * f11 * E0 * (have - want) / r0, .35 * 2 * m.q0 * 2 * E0 / 2)); steer.append(min(1, spare / need))
        print(f"  {kx:6,d} lb/in: sway starts at, slowest of three loads, new {min(row[0:3])}, worn {min(row[3:6])}, badly worn {min(row[6:9])} mph (121 = not by 120; needs 55). Turns itself {', '.join(f'{s:.0%} at {f:,.0f} ft' for s, f in zip(steer, (tight, 1350, 1000, 300)))}")
    json.dump(dict(tightest_ft=float(tight), share_under_6000=float((R < 6000).mean()), radii=[round(float(x)) for x in R]), open(os.path.join(H, "radii.json"), "w"))
