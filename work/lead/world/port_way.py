"""The way into the Cleveland port, for the 3D land: its own track climbs out of the middle of I-71, crosses over the lanes of one side on a bridge and lies down in the yard beside the highway.
The line itself, with its two through tracks, goes on in the middle of I-71 to the branch. In web/real the port's way is a small line of its own, called 'port'.
Follows the plan's port exit (work/line-engineer/costs.py, exit_ramp): one middle track between the two, a walled ramp of 3% or less, one single-track bridge, the trough 12 ft wider there.

TO MOVE THE PORT change SPOT and nothing else, then run, from work/lead/world:
    python3 port_way.py            prints the whole way; stops with an error if a slope, a height or a gap is wrong
    python3 build_world.py first <the pieces it names>  &&  python3 build_world.py index  &&  python3 find_yards.py first  (then toledo, dayton)  &&  python3 truck_roads.py  &&  python3 i71_crossings.py  &&  python3 ../../../web/build_life.py
t: meters along the middle of I-71 (the first line's own marks). m: meters along the port's way. In the yard's middle both are the same; at the start of the way m is some meters less, because a bend is longer than the straight."""
import json, os
import numpy as np
FT = .3048
SPOT = dict(name="North end", yard=353806, side=-1, off=120.0,      # the yard's middle, its side of I-71 (1 right, which is east; -1 left) and how far its main tracks lie from the middle of I-71
    level=None, fall=-.002,                                         # rail height in the yard's middle (None: as the ground lies) and the slope down toward the end of the track (less than 0: it climbs)
    bends=[(352908, 432, None)],                                    # bends out of the middle: where each starts, its radius, how far off the middle the track lies after it (None: the yard's own). 1,350 ft is what 45 miles an hour needs (spec/numbers.json, sharpest_main_curve_ft)
    roads=[])                                                       # roads the way has to pass over beside I-71: where, half the width kept free, level of the road, name
UNDER = [dict(m=352453, half=35.4, name="SR 3 and Plum Creek")]     # roads and brooks that go through below I-71 close to the way (work/line-engineer/bridges_carrying_i71.csv: a bridge 232 ft long at mile 222.92 of I-71)
STEEP, OVER = .03, 23.4 * FT                                        # steepest slope; rail over rail where it crosses: 17 ft clear, 5 of beams, 2 of deck and rail (costs.py)
FORK, LEAD, ROOM = 80, 50, 15 * FT                                  # length of the two switches into the middle track; the ramp starts this far into them, where the rails are apart; room we keep over a road
LANES, STEP, SPAN, SOFT = 28.0, 40.0, 27, 50                        # nothing of the highway reaches further out than this; spacing of the packed points; leg to leg; half the length of the hollows and tops
BEFORE, OPEN_L, AFTER = 435, 110, 405                               # the one track becomes two this far before the yard's middle, over this length; the track ends this far beyond it
def grounds(H):
    """height of the wild ground at a spot, the same sums as web/real/land.js"""
    z = np.load(os.path.join(H, "data", "heights_first.npz")); at = {tuple(int(v) for v in t): k for k, t in enumerate(z["tiles"])}; h = z["h"]
    def g(e, n):
        i, j = int(e // 1000), int(n // 1000); q = h[at[(i, j)]]; u, v = (e - i * 1000) / 50, (n - j * 1000) / 50; a, b = min(19, int(u)), min(19, int(v)); f, r = u - a, v - b
        return float(q[b, a] + (q[b, a + 1] - q[b, a]) * f + (q[b + 1, a] - q[b, a]) * r) if f + r < 1 else float(q[b + 1, a + 1] + (q[b + 1, a] - q[b + 1, a + 1]) * (1 - f) + (q[b, a + 1] - q[b + 1, a + 1]) * (1 - r))
    return g
def bend(R, X, ease=50.0):
    """an S-bend to X meters aside: the curve comes in over `ease` meters, stays at radius R, turns over to the other side and goes out again. Returns meters forward and meters aside"""
    def go(half): s = np.arange(0, 2 * half + .5, 1.0); up = np.clip(np.minimum(s, half - s) / ease, 0, 1); dn = np.clip(np.minimum(s - half, 2 * half - s) / ease, 0, 1); a = np.cumsum(np.where(s < half, up, -dn) / R); a -= a[-1] * s / s[-1]; return np.cumsum(np.cos(a)), np.cumsum(np.sin(a))
    lo, hi = 2 * ease, 900.0
    for _ in range(40): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c)[1][-1] < X else (lo, c)
    f, x = go(lo); return np.r_[0, f], np.r_[0, x] * X / x[-1]
def way(E, N, Z, G, ground, say=False, S=SPOT):
    sd, Y, bends, roads = S["side"], S["yard"], S["bends"], S["roads"]; s = np.arange(len(E)) * STEP; D = 1.0; T0 = bends[0][0] - 900.0; t = np.arange(T0, Y + AFTER + 300, D); e, n, z = (np.interp(t, s, v) for v in (E, N, Z)); i = lambda m: int(np.searchsorted(t, m))
    def soft(v, half=40): k = np.hanning(2 * half + 1); k /= k.sum(); return np.convolve(np.r_[2 * v[0] - v[half:0:-1], v, 2 * v[-1] - v[-2:-half - 2:-1]], k, "valid")
    e, n, z = soft(e), soft(n), soft(z); te, tn = np.gradient(e, D), np.gradient(n, D); l = np.hypot(te, tn); te, tn = te / l, tn / l; X = np.zeros(len(t)); was = 0.0
    for a, R, to in bends: to = S["off"] if to is None else to; f, x = bend(R, to - was); X += np.interp(t - a, f, x); was = to; bent = a + f[-1]
    c0, c1 = float(t[np.argmax(X > .4)]), float(t[np.argmax(X - 2.4 > LANES - 1.2)])          # over the near through track from c0, clear of the lanes from c1
    pt = lambda v, x: (e[i(v)] + tn[i(v)] * x * sd, n[i(v)] - te[i(v)] * x * sd); level = S["level"]
    if level is None: level = float(np.mean([ground(*pt(Y + a, S["off"] + b)) for a in range(-200, 201, 40) for b in (5, 25, 45, 65, 85)])) + .66
    plane = level - S["fall"] * (t - Y); low = np.full(len(t), -1e9); on = (t >= c0 - SOFT) & (t <= c1 + SOFT); low[on] = z[on] + OVER
    for r, half, y, name in roads: on = np.abs(t - r) <= half + 1 + SOFT; low[on] = np.maximum(low[on], y + ROOM + 1.55)
    h = low.copy()          # the lowest way that keeps all heights and never climbs or falls faster than allowed
    for k in range(1, len(h)): h[k] = max(h[k], h[k - 1] - STEEP * D)
    for k in range(len(h) - 2, -1, -1): h[k] = max(h[k], h[k + 1] - STEEP * D)
    j = i((c0 + c1) / 2); h[:j] = np.maximum(h[:j], z[:j]); h[j:] = np.maximum(h[j:], plane[j:]); y0 = i(Y - BEFORE + OPEN_L / 2); miss = float((h[y0:] - plane[y0:]).max())
    assert miss < .02, f"the track comes down {miss:.2f} m too high at the yard: start the bend {miss / STEEP:.0f} m sooner, move the yard, or raise it"
    A1, A2 = z + soft(h - z, SOFT), soft(h, SOFT); b = np.clip((t - (c0 + c1) / 2 + 20) / 40, 0, 1); h = A1 * (1 - b) + A2 * b; up = float(t[np.argmax(h - z > .01)])
    pe, pn = e + tn * X * sd, n - te * X * sd; m = np.r_[0, np.cumsum(np.hypot(np.diff(pe), np.diff(pn)))]; m += Y - m[i(Y)]; g = np.array([ground(*pt(v, X[i(v)])) for v in t[::5]]); g = np.interp(t, t[::5], g)
    M = lambda v: float(np.interp(v, t, m)); at = lambda v, w: float(np.interp(v, t, w)); first = lambda c, frm: float(t[i(frm) + np.argmax(c[i(frm):])]); fork = up - LEAD; end = Y + AFTER
    last = max([r + half for r, half, *_ in roads if r > c0] + [c1]); lo = first((h - g < 5.6) & (X > 29.8), c1); land = first((h - g < 1.05) & (X > 36.5), max(last, lo)); op = Y - BEFORE; assert op > land - 60 and op > bent - 60, f"the track is on the ground at {land:.0f} and straight at {bent:.0f}: too late for a yard at {Y}"
    # legs of the bridge: in the gap between the two through tracks, between the wall and the lanes, beyond the lanes, or right under the track
    legs = []; high = c0 - 33; T = high + 14
    while T < lo - 12:
        for r, half, *_ in roads: T = r + half + 3 if abs(T - r) < half + 2.5 else T
        x = at(T, X); L = [0.0] if x < .6 else [0.0, 8.7] if x < 11.4 else [8.7, 28.9] if x < 25.2 else [28.9] if x < 29.8 else [round(x, 2)]; w = .75 if len(L) > 1 or abs(L[0] - x) > .3 else 1.3; q = sorted((sd * (min(L[0], x) - w), sd * (max(L[-1], x) + w))); legs.append([round(T, 1), [round(sd * v, 2) + 0 for v in L], round(q[0], 2), round(q[1], 2)]); T += SPAN
    wide = max(q[0] for q in legs if 0.0 in q[1]) + 8; k0, k1 = int(np.ceil(m[40] / STEP)), int(m[-40] // STEP); idx = np.arange(k0, k1 + 1) * STEP; W = [np.interp(idx, m, v) for v in (pe, pn, h)]; W.append(np.array([ground(a, b) for a, b in zip(W[0], W[1])]))
    P = dict(a=400 * int((min([fork] + [u["m"] - u["half"] for u in UNDER]) - 30) // 400), z=400 * int(np.ceil((end + 30) / 400)), sd=sd, shift=round(M(fork) - fork, 2), fork=round(fork), fork_l=FORK, wide=round(wide), lanes=LANES, under=UNDER, legs=legs,          # marks along the middle of I-71
        m0=round(M(fork), 1), wall=round(M(up) + 8, 1), high=round(M(high), 1), low=round(M(lo), 1), roads=[[round(M(r - half - 1), 1), round(M(r + half + 1), 1)] for r, half, *_ in roads if lo < r < land], land=round(M(land), 1), open=round(M(op), 1), open_l=OPEN_L, end=round(M(end), 1))          # marks along the port's way
    if say:
        gr = np.gradient(h, D); print(f"the switches start at {fork:.0f}, the ramp at {up:.0f}, the bend at {bends[0][0]} (straight again at {bent:.0f}); over the near through track from {c0:.0f}, clear of the lanes from {c1:.0f}: {(c1 - c0) / FT:.0f} ft of crossing; on the ground from {land:.0f}; {land - up:.0f} m of ramp, bridge and walls in all; one track becomes two at {op:.0f}; the track ends at {end:.0f}")
        print("    t      m     X   rail  over I-71's track  slope %  ground  over the ground")
        for v in [*range(int(fork) // 50 * 50, int(Y) - 300, 50), *range(int(Y) // 100 * 100 - 300, int(end) + 41, 100)]: w = i(v); print(f"{v:7d} {M(v):8.1f} {X[w]:5.1f} {h[w]:6.1f} {h[w] - z[w]:8.2f} {gr[w] * 100:12.2f} {g[w]:9.1f} {h[w] - g[w]:8.1f}")
        on = (t >= c0) & (t <= c1); c = np.gradient(np.unwrap(np.arctan2(np.gradient(pe), np.gradient(pn))), m); c = np.convolve(c, np.ones(21) / 21, "same")[60:-60]; sharp = 1 / np.abs(c).max(); print(f"steepest up {gr.max() * 100:.2f}%, down {gr.min() * 100:.2f}%; least height over the lanes {(h - z)[on].min():.2f} m; sharpest bend {sharp:.0f} m ({sharp / FT:.0f} ft); {len(legs)} legs")
        for r, half, y, name in roads: w = np.abs(t - r) <= half + 1; print(f"over {name}: {(h[w] - y - 1.55).min():.2f} m of room"); assert (h[w] - y - 1.55).min() >= ROOM - .02
        assert gr.max() < .0302 and gr.min() > -.0302 and (h - z)[on].min() > OVER - .03 and sharp > 330
        dv = [level - S["fall"] * v - ground(*pt(Y + v, S["off"] + o)) - .66 for v in range(-200, 201, 40) for o in (5, 25, 45, 65, 85)]; print(f"rail in the yard's middle {level:.1f} m; the yard's floor lies {min(dv):+.1f} to {max(dv):+.1f} m over the wild ground, {np.mean(dv):+.1f} in the middle of them"); print(P); print("pieces of land to build again:", *range(P["a"] // 16000, (P["z"] - 1) // 16000 + 1))
    return k0, W, P
def as_line(E, N, Z, G, k0, W):
    """the first line's arrays with the port's way in its place, for find_yards.py"""
    out = [np.array(v, float) for v in (E, N, Z, G)]
    for v, w in zip(out, W): v[k0:k0 + len(w)] = w
    return out
if __name__ == "__main__":
    import build_world as B
    (E, N, Z, G, M), *_ = B.first(); k0, W, P = way(E, N, Z, G, grounds(B.H), True); s = k0 * STEP + np.arange(len(W[0])) * STEP; m = SPOT["yard"]; lon, lat = B.inv(np.interp(m, s, W[0]), np.interp(m, s, W[1])); a = np.radians([lat, 41.4993, lon, -81.6944]); q = np.sin((a[1] - a[0]) / 2) ** 2 + np.cos(a[0]) * np.cos(a[1]) * np.sin((a[3] - a[2]) / 2) ** 2
    print(f"the stop: {lon:.5f}, {lat:.5f}, mile {np.interp(m, np.arange(len(M)) * STEP, M):.3f}; {2 * 3958.8 * np.arcsin(np.sqrt(q)):.1f} miles in a straight line from Public Square (41.4993, -81.6944)")
