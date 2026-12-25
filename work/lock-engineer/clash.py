"""Does anything touch that shouldn't? Two locked noses, hooks shut and open; and the neck tilted and swung on its bearing.

Run: python3 work/lock-engineer/clash.py            both checks, under a minute. Reads model3d.json (run model3d.py first)
     python3 work/lock-engineer/clash.py --margin   also finds how far the neck can tilt before the first touch
Started from work/lead/lock_clash.py. It fills each part with random points, moves them, and counts the ones that land inside another part.
Limit: 0.02 cubic inch. Parts that are meant to meet are listed in MEET and left out.
"""
import json
import math
import os
import sys

import numpy as np
import shapely

import lock as K

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 0.02
AX = {"x": 0, "y": 1, "z": 2}
NOSE = ("nose", "hook-plate", "link", "servo", "power-head", "power-lid")
rng = np.random.default_rng(2)


def load(path):
    return [prep(p) for p in json.load(open(path, encoding="utf-8"))["parts"]]


def prep(p):
    """Add a bounding box (lo, hi) to a part, and points spread evenly inside it."""
    q = dict(p)
    if p["shape"] == "extrude":
        a, b = [AX[c] for c in p["plane"]]
        g = shapely.Polygon(p["points"], p.get("holes") or [])
        g = g if g.is_valid else g.buffer(0)
        shapely.prepare(g)
        x0, y0, x1, y1 = g.bounds
        lo, hi = np.zeros(3), np.zeros(3)
        lo[a], hi[a], lo[b], hi[b], lo[3 - a - b], hi[3 - a - b] = x0, x1, y0, y1, p["from"], p["to"]
        q.update(ab=(a, b), g=g)
    elif p["shape"] == "box":
        lo, hi = [np.array(p["at"]) + s * np.array(p["size"]) / 2 for s in (-1, 1)]
    else:
        e = np.full(3, p["radius"], float)
        e[AX[p["axis"]]] = p["length"] / 2
        lo, hi = np.array(p["at"]) - e, np.array(p["at"]) + e
    q.update(lo=lo, hi=hi)
    vol = float(np.prod(hi - lo))
    n = int(np.clip(vol / 0.002, 8000, 160000))
    P = rng.uniform(lo, hi, (n, 3))
    q.update(pts=P[inside(q, P)], each=vol / n)
    return q


def inside(q, P):
    ok = np.all((P >= q["lo"]) & (P <= q["hi"]), axis=1)
    if q["shape"] == "box" or not ok.any():
        return ok
    i = np.where(ok)[0]
    S = P[i]
    if q["shape"] == "extrude":
        ok[i] = shapely.contains_xy(q["g"], S[:, q["ab"][0]], S[:, q["ab"][1]])
    else:
        o = [z for z in range(3) if z != AX[q["axis"]]]
        ok[i] = ((S[:, o] - np.array(q["at"])[o]) ** 2).sum(1) <= q["radius"] ** 2
    return ok


# ---- a move is (turn matrix, shift): new = turn @ old + shift
def turn(axis, deg, about=(0, 0, 0)):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    R = np.eye(3)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    R[i, i], R[i, j], R[j, i], R[j, j] = c, -s, s, c
    a = np.array(about, float)
    return R, a - R @ a


def slide(x, y, z):
    return np.eye(3), np.array([x, y, z], float)


def then(first, *more):
    R, t = first
    for R2, t2 in more:
        R, t = R2 @ R, R2 @ t + t2
    return R, t


STILL = slide(0, 0, 0)


def overlap(a, ma, b, mb):
    """Cubic inches of part a (moved by ma) inside part b (moved by mb)."""
    if not len(a["pts"]):
        return 0.0
    R = mb[0].T @ ma[0]                                        # from a's own place to b's own place
    t = mb[0].T @ (ma[1] - mb[1])
    mid, half = (a["lo"] + a["hi"]) / 2, (a["hi"] - a["lo"]) / 2
    m, h = R @ mid + t, np.abs(R) @ half
    if np.any(m + h < b["lo"]) or np.any(m - h > b["hi"]):
        return 0.0
    return float(inside(b, a["pts"] @ R.T + t).sum() * a["each"])


def both(a, ma, b, mb):
    return max(overlap(a, ma, b, mb), overlap(b, mb, a, ma))


# ---- 1. two locked noses --------------------------------------------------------------------------------------------
def meant_to_meet(a, b):
    A, B, ga, gb = a["name"], b["name"], a["group"], b["group"]
    return (ga in ("hook-plate", "link") and gb in ("hook-plate", "link")) or A.startswith("Spring face pad") or B.startswith("Spring face pad") \
        or (A.startswith("Power") and B.startswith("Power")) or (A == B and A in ("Earth contact", "Data and pilot pins"))


def pose(p, phi, beta):
    """Where a nose's part goes when its hook plate stands phi degrees open and its link swings beta degrees on its pin."""
    pin = (0, K.Y_PIN, 0)
    if p["group"] == "hook-plate":
        return turn("z", phi, pin)
    if p["group"] == "link":
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        return then(turn("z", beta, (K.R, K.Y_PIN, 0)), slide(K.R * (c - 1), K.R * s, 0))
    if p["name"].startswith("Dog ring"):
        return turn("z", phi, pin)
    if p["group"] == "power-lid":
        return turn("x", 180, (0, K.Y_FACE, K.Z_EMPTY + 11.8))
    return STILL


def noses(parts, phi_a, phi_b, gap):
    """Overlaps between nose A and nose B, faces gap in apart. An open link is free to swing, so it gets the best of a few angles."""
    N = [p for p in parts if p["group"] in NOSE]
    half_round = then(turn("z", 180), slide(0, 2 * K.Y_FACE + gap, 0))
    hits = {}

    def go(pa, pb, beta_a, beta_b):
        return both(pa, pose(pa, phi_a, beta_a), pb, then(pose(pb, phi_b, beta_b), half_round))

    for a in N:
        for b in N:
            if meant_to_meet(a, b) or a["group"] == "link" or b["group"] == "link":
                continue
            v = go(a, b, 0, 0)
            if v > LIMIT:
                hits[a["name"], b["name"]] = round(v, 2)
    for own, phi in ((True, phi_a), (False, phi_b)):                          # each link against everything on the other nose
        best = None
        for beta in ((0,) if phi == 0 else (0, 4, 8, 12, 16, 20, 25, -4)):
            h = {}
            for l in (p for p in N if p["group"] == "link"):
                for q in N:
                    if not meant_to_meet(l, q):
                        v = go(l, q, beta, 0) if own else go(q, l, 0, beta)
                        if v > LIMIT:
                            h[l["name"], q["name"]] = round(v, 2)
            if best is None or sum(h.values()) < sum(best.values()):
                best = h
        hits.update(best)
    return hits


def locked(parts):
    print("TWO LOCKED NOSES (cubic inches where solid parts overlap; limit 0.02)")
    bad = 0
    for a, b in ((0, 0), (15, 15), (30, 30), (50, 50), (0, 15), (0, 30), (0, 50)):
        row = []
        for gap in (0.0, 0.4, 0.6):
            h = noses(parts, a, b, gap)
            bad += len(h)
            row.append(f"faces {gap} in apart: " + ("clear" if not h else "; ".join(f"{x} in {y} {v}" for (x, y), v in sorted(h.items(), key=lambda q: -q[1])[:4])))
        print(f"  hooks {a:2d} and {b:2d} degrees open: " + ", ".join(row))
    print(f"LOCKED CLASH: {bad} overlaps over {LIMIT} cubic in in 21 positions: {'PASS' if not bad else 'MISS'}")
    return not bad


# ---- 2. the neck on its bearing ---------------------------------------------------------------------------------------
def neck_ok(a, b):
    """Neck part a may touch fixed part b."""
    return (a["name"].startswith("Ball bearing") and b["name"].startswith(("Pivot pin", "Spacer"))) or (a["name"].startswith("Neck rod") and b["group"] == "soft-pad")


def tilted(parts, car, tilts, swings, slides=(-3.0, 0.0, 3.0), partner=True):
    """Neck turned up or down and to the side, with the ring spring pushed in 3 in, at rest and pulled out 3 in. Returns the overlaps."""
    move = [p for p in parts if p["group"] in NOSE + ("neck",)]
    stem = [p for p in parts if p["group"] == "spring-stem"]
    fixed = [p for p in parts if p["group"] in ("mount", "soft-pad")] + car
    pv = (0, K.Y_PIVOT, K.Z_EMPTY)
    half_round = then(turn("z", 180), slide(0, 2 * K.Y_FACE, 0))
    hits = {}

    def note(a, ma, b, mb, where):
        v = both(a, ma, b, mb)
        if v > LIMIT and v > hits.get((a["name"], b["name"]), (0,))[0]:
            hits[a["name"], b["name"]] = (round(v, 2), where)

    for s in slides:
        out = slide(0, s, 0)
        for a in stem:
            for b in fixed:
                note(a, out, b, STILL, f"spring at {s:+.0f} in")
        rod = slide(0, max(s, 0.0), 0)                                    # the pull rod only follows a pull; a push slides the plunger over it
        for a in (p for p in parts if p["group"] == "pull-rod"):
            for b in car:
                note(a, rod, b, STILL, f"spring at {s:+.0f} in")
        for up in tilts:
            for sw in swings:
                m = then(turn("x", up, pv), turn("z", sw, pv), out)       # tilt first, then swing round the upright pivot pin
                w = f"tilt {up:+.1f}, swing {sw:+.1f}, spring at {s:+.0f} in"
                for a in move:
                    for b in fixed:
                        if not neck_ok(a, b):
                            note(a, m, b, STILL, w)
                    if a["group"] == "neck":
                        for b in stem:
                            if not neck_ok(a, b):
                                note(a, m, b, out, w)
                    if partner and a["group"] in ("nose", "servo", "power-head"):          # the other car's nose, locked to this one
                        for b in fixed:
                            note(a, then(half_round, m), b, STILL, w + ", the other car's")
    return hits


def main():
    parts = load(os.path.join(HERE, "model3d.json"))
    car = [p for p in load(os.path.join(HERE, "..", "lead", "car2", "model3d.json")) if p["group"] in ("frame", "box") and p["hi"][1] > 185 and p["shape"] != "cylinder" or p["name"].startswith("Shipping box")]
    ok = locked(parts)
    print(f"\nTHE NECK ON ITS BEARING (tilt up and down, swing to each side, ring spring pushed in, at rest and pulled out; against {len(car)} parts of the car too)")
    t, w = K.TILT, K.SWING
    h = tilted(parts, car, (-t, -t / 2, 0, t / 2, t), (-w, -w / 2, 0, w / 2, w))
    for (a, b), (v, where) in sorted(h.items(), key=lambda q: -q[1][0]):
        print(f"  {v:6.2f}  {a} in {b}  ({where})")
    print(f"TILT: neck at {t} degrees up and down, with {w:.0f} degrees of swing each way and 3 in of spring each way, 75 positions, {len(h)} overlaps over {LIMIT} cubic in: {'PASS' if not h else 'MISS'}")
    if "--margin" in sys.argv:
        for more in np.arange(9.0, 17.1, 0.5):
            h = tilted(parts, car, (-more, more), (-w, 0, w))
            if h:
                (a, b), (v, where) = max(h.items(), key=lambda q: q[1][0])
                print(f"MARGIN: first touch at {more:.1f} degrees: {a} in {b} ({where})")
                break
    return ok


if __name__ == "__main__":
    main()
