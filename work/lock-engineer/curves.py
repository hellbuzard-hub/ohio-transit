"""How far the lock has to reach and swing, from the track under two cars.

Run: python3 work/lock-engineer/curves.py
Each car rides on two axles 28 ft apart, both centered on the track. From that this works out
  1. free cars: how far apart sideways, and at what angle, the two lock faces meet
  2. locked cars: how far each drawbar swings, and how much room it needs under the car
Inches and degrees. Needs numpy. Takes about two seconds.
"""
import numpy as np

AXLE = 168.0     # middle of car to axle, in (work/car-engineer/numbers.json: wheelbase 28 ft)
FACE = 262.0     # middle of car to the face where two cars meet, in (same as today's bumpers)
END = 246.0      # middle of car to the outside of the frame's end beam, in
F = 12.0


class Line:
    """Track centerline from pieces of (length in, radius in; 0 = straight; minus = curves the other way)."""

    def __init__(self, pieces):
        k = np.concatenate([np.full(int(n), 0.0 if r == 0 else 1.0 / r) for n, r in pieces])
        h = np.concatenate([[0.0], np.cumsum(k)])
        mid = (h[1:] + h[:-1]) / 2
        self.x = np.concatenate([[0.0], np.cumsum(np.sin(mid))])
        self.y = np.concatenate([[0.0], np.cumsum(np.cos(mid))])
        self.s = np.arange(len(self.x), dtype=float)

    def at(self, s):
        return np.stack([np.interp(s, self.s, self.x), np.interp(s, self.s, self.y)], axis=-1)

    def car(self, s):
        """Center and forward unit vector of cars whose rear axles are at s (an array)."""
        a = self.at(s)
        lo, hi = s + 2 * AXLE - 5, s + 2 * AXLE + 25
        for _ in range(26):
            m = (lo + hi) / 2
            short = np.linalg.norm(self.at(m) - a, axis=-1) < 2 * AXLE
            lo, hi = np.where(short, m, lo), np.where(short, hi, m)
        b = self.at(m)
        f = (b - a) / np.linalg.norm(b - a, axis=-1, keepdims=True)
        return (a + b) / 2, f


def side(f, d):
    """Sideways part of d for someone facing along f; right is plus."""
    return f[..., 1] * d[..., 0] - f[..., 0] * d[..., 1]


def ang(f, d):
    return np.degrees(np.arctan2(side(f, d), (f * d).sum(-1)))


def scan(pieces, pivot):
    """Slide a pair of cars over the track by the foot and keep the worst of everything."""
    ln = Line(pieces)
    s = np.arange(60.0, ln.s[-1] - 1200, 12.0)
    c1, f1 = ln.car(s)
    lo, hi = s + 500, s + 560                      # free: front car placed so the two lock faces are just level
    for _ in range(24):
        m = (lo + hi) / 2
        c2, f2 = ln.car(m)
        gap = (((c2 - FACE * f2) - (c1 + FACE * f1)) * f1).sum(-1)
        lo, hi = np.where(gap > 0, lo, m), np.where(gap > 0, m, hi)
    soff = side(f1, (c2 - FACE * f2) - (c1 + FACE * f1))          # plus = the front car's face sits to the right
    sdeg = -ang(f1, f2)                                          # plus = the front car is turned to the left
    off, deg = np.abs(soff), np.abs(sdeg)
    lo, hi = s + 480, s + 575                      # locked: pivot to pivot is two drawbars long
    for _ in range(24):
        m = (lo + hi) / 2
        c2, f2 = ln.car(m)
        far = np.linalg.norm((c2 - pivot * f2) - (c1 + pivot * f1), axis=-1) > 2 * (FACE - pivot)
        lo, hi = np.where(far, lo, m), np.where(far, m, hi)
    d = (c2 - pivot * f2) - (c1 + pivot * f1)
    swing = np.maximum(np.abs(ang(f1, d)), np.abs(ang(f2, d)))
    return dict(offset=off.max(), face_deg=deg.max(), swing=swing.max(), pairs=np.stack([soff, sdeg, swing], 1))


CASES = {
    "Straight track": [(3000, 0)],
    "Main line curve, 5,000 ft radius": [(1500, 0), (2500, 5000 * F)],
    "Siding, straight into a 1,000 ft curve": [(1500, 0), (2500, 1000 * F)],
    "Turnout to a plant, straight into 500 ft": [(1500, 0), (2500, 500 * F)],
    "Steady 300 ft factory curve": [(4000, 300 * F)],
    "Straight into a 300 ft factory curve": [(1500, 0), (2500, 300 * F)],
    "300 ft S curve with 50 ft straight between": [(1500, 300 * F), (600, 0), (1500, -300 * F)],
    "300 ft S curve, no straight between": [(1500, 300 * F), (1500, -300 * F)],
}

def worst_pairs(name, pivot=227.0):
    """Offset (in) and angle (deg) that really happen together: where the offset is largest, where the arm swings most, where the angle is largest."""
    p = scan(CASES[name], pivot)["pairs"]
    out = []
    for i in (np.abs(p[:, 0]).argmax(), p[:, 2].argmax(), np.abs(p[:, 1]).argmax()):
        q = (round(float(p[i, 0]), 1), round(float(p[i, 1]), 1))
        if q not in out:
            out.append(q)
    return out


if __name__ == "__main__":
    for pivot in (227,):
        print(f"\nDrawbar pivot {pivot} in from mid-car, drawbar {FACE - pivot:.0f} in long")
        print(f"{'track':44s} {'faces off by':>13s} {'faces meet at':>14s} {'drawbar swings':>15s} {'room at the car end':>20s}")
        for name, p in CASES.items():
            r = scan(p, pivot)
            print(f"{name:44s} {r['offset']:10.1f} in {r['face_deg']:10.1f} deg {r['swing']:11.1f} deg "
                  f"{(END - pivot) * np.tan(np.radians(r['swing'])):10.1f} in a side")
    print("\nOffset and angle that happen together (in, deg), front car's face to the right = plus, front car turned left = plus")
    for name in CASES:
        print(f"{name:44s} " + "  ".join(f"({a:+.1f}, {b:+.1f})" for a, b in worst_pairs(name)))
