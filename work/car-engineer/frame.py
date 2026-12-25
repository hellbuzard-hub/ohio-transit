"""Is the frame strong enough? Run: python3 work/car-engineer/frame.py      (needs numpy, takes a few seconds)

The frame in car.py is cut into about 200 short beams in 3D (the finite element method: solve every joint at once).
It sits on its eight spring nests. Loads: its own weight and machinery, the box on its four corners, and the pull or
push of the lock at each end. For every short beam it adds up the stress from pull, bending both ways, shear and twist
at the worst corner of the section, and compares that with the steel's yield (the stress where it first bends for good).

Not in here: local stress right at weld ends, bolt holes, and crash loads. Those need a full plate model and a licensed engineer.
Pounds and inches.
"""
import math

import numpy as np

import car

E, NU = 29.0e6, 0.3                 # psi, steel
GS = E / (2 * (1 + NU))
YIELD, BREAK = 50000.0, 65000.0     # psi, A572 grade 50 plate, the usual published minimums (standard not opened: guess)
BOX_FULL, BOX_NEW = 67200.0, 79366.0   # lb: our limit, and the newest boxes (work/car-engineer/READ_FIRST.md)
PULL = 50000.0                      # lb, spec/numbers.json lock_strength_lb
NEST = car.SPRING["k2"] / 2          # lb/in, one spring nest with both coils working (ride.py)


class Frame:
    def __init__(self, stub=True):
        self.xyz, self.el, self.names = [], [], {}
        self.build(stub)

    # ---- joints and members
    def node(self, x, y, z):
        k = (round(x, 3), round(y, 3), round(z, 3))
        if k not in self.names:
            self.names[k] = len(self.xyz)
            self.xyz.append(k)
        return self.names[k]

    def bar(self, a, b, sec, group, lbin=None):
        self.el.append((a, b, sec, group, (sec["A"] * car.ST) if lbin is None else lbin))

    def rigid(self, a, b):
        self.el.append((a, b, dict(A=400.0, Iv=4e4, Ih=4e4, J=4e4, Aweb=300.0, Aflange=300.0, Am=1.0, tmin=1.0, cv=1.0, ch=1.0), None, 0.0))

    def build(self, stub):
        B = car.B
        y1 = sum(car.CROSS_OUT["y"]) / 2
        y2 = sum(car.CROSS_IN["y"]) / 2
        sp = (car.AXLE_Y - car.SPRING_DY, car.AXLE_Y + car.SPRING_DY)
        marks = {0.0, B["end"], car.CORNER_Y, y1, y2, *sp, B["taper_y"], *[abs(y) for y in car.HANGERS]}
        half = sorted(marks)
        fine = []
        for a, b in zip(half, half[1:]):
            n = max(1, int(math.ceil((b - a) / 12)))
            fine += [a + (b - a) * i / n for i in range(n)]
        fine.append(half[-1])
        ys = sorted({-y for y in fine} | set(fine))
        zc = lambda y: B["top"] - car.beam_depth(y) / 2
        self.beam = {}
        for s in (-1, 1):
            ids = [self.node(s * B["x"], y, zc(y)) for y in ys]
            self.beam[s] = dict(zip([round(y, 3) for y in ys], ids))
            for i in range(len(ys) - 1):
                self.bar(ids[i], ids[i + 1], car.beam_section(car.beam_depth((ys[i] + ys[i + 1]) / 2)), "side beam")
        at = lambda s, y: self.beam[s][round(y, 3)]
        # corners and springs sit off the middle of the beam: that twists it
        self.corner = [self._link(at(s, e * car.CORNER_Y), s * car.CORNER_X, e * car.CORNER_Y, B["top"]) for s in (-1, 1) for e in (-1, 1)]
        self.seat = [self._link(at(s, e * y), s * car.BEARING_X, e * y, B["bottom"]) for e in (1, -1) for s in (-1, 1) for y in sp]
        self.lock = {}
        for e in (1, -1):
            mids = {}
            for c, y, nm in ((car.CROSS_OUT, y1, "cross beam at the lock"), (car.CROSS_IN, y2, "cross beam inside the axle")):
                z = sum(c["z"]) / 2
                sec = car.tube_section(c["y"][1] - c["y"][0], c["z"][1] - c["z"][0], c["t"])
                xs = (-B["x_in"], -24.0, -12.0, 0.0, 12.0, 24.0, B["x_in"])
                ids = [self.node(x, e * y, z) for x in xs]
                for a, b in zip(ids, ids[1:]):
                    self.bar(a, b, sec, nm)
                for s, i in ((-1, ids[0]), (1, ids[-1])):
                    self.rigid(at(s, e * y), i)
                mids[nm] = ids[3]
            a, b = mids["cross beam at the lock"], mids["cross beam inside the axle"]
            if stub:
                z = self.xyz[a][2]
                sec = car.tube_section(12, 12, car.STUB["t"])
                pts = [a] + [self.node(0, e * (y1 + (y2 - y1) * t), z) for t in (.25, .5, .75)] + [b]
                for p, q in zip(pts, pts[1:]):
                    self.bar(p, q, sec, "center beam")
            self.lock[e] = self._link(a, 0.0, e * 200.0, 34.5)
        # ties over the machinery, hangers and rails under it
        tie = car.tube_section(car.TIES["w"], car.TIES["h"], car.TIES["t"])
        post, low = car.tube_section(3, 3, .25), car.tube_section(4, 3, .25)
        rail = {}
        for y in car.HANGERS:
            zb = car.PAN + 1.6
            pts = [self.node(x, y, zb) for x in (-33.9, -17.5, 0, 17.5, 33.9)]
            for a, b in zip(pts, pts[1:]):
                self.bar(a, b, low, "hangers")
            for s, i in ((-1, pts[0]), (1, pts[-1])):
                t = self.node(s * 33.9, y, zc(y))
                self.bar(i, t, post, "hangers")
                self.rigid(t, at(s, y))
            rail[y] = (pts[1], pts[3])
            if y in car.TIES["y"]:
                pts = [self.node(x, y, car.TIES["z"]) for x in (-B["x_in"], 0, B["x_in"])]
                for a, b in zip(pts, pts[1:]):
                    self.bar(a, b, tie, "ties")
                self.rigid(pts[0], at(-1, y))
                self.rigid(pts[2], at(1, y))
        # the rails between the hangers sit in long bolt holes and slide, so they carry machinery but none of the frame's bending
        self.rail = rail
        self.n = len(self.xyz)
        self.assemble()

    def _link(self, base, x, y, z):
        i = self.node(x, y, z)
        if i != base:
            self.rigid(base, i)
        return i

    # ---- the sums
    def local(self, a, b, s):
        p, q = np.array(self.xyz[a]), np.array(self.xyz[b])
        d = q - p
        ln = np.linalg.norm(d)
        ex = d / ln
        up = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([0, 1.0, 0])
        ey = np.cross(up, ex)
        ey /= np.linalg.norm(ey)                       # sideways
        ez = np.cross(ex, ey)                          # up
        rot = np.vstack([ex, ey, ez])
        k = np.zeros((12, 12))
        k[0, 0] = k[6, 6] = E * s["A"] / ln
        k[0, 6] = k[6, 0] = -E * s["A"] / ln
        k[3, 3] = k[9, 9] = GS * s["J"] / ln
        k[3, 9] = k[9, 3] = -GS * s["J"] / ln
        for (u, th, u2, th2), inertia, shear, sg in (((2, 4, 8, 10), s["Iv"], s["Aweb"], -1), ((1, 5, 7, 11), s["Ih"], s["Aflange"], 1)):
            f = 12 * E * inertia / (GS * shear * ln ** 2)          # shear makes short deep beams softer
            c = E * inertia / (ln ** 3 * (1 + f))
            ix = [u, th, u2, th2]
            m = c * np.array([[12, sg * 6 * ln, -12, sg * 6 * ln], [sg * 6 * ln, (4 + f) * ln ** 2, -sg * 6 * ln, (2 - f) * ln ** 2],
                              [-12, -sg * 6 * ln, 12, -sg * 6 * ln], [sg * 6 * ln, (2 - f) * ln ** 2, -sg * 6 * ln, (4 + f) * ln ** 2]])
            k[np.ix_(ix, ix)] += m
        t = np.zeros((12, 12))
        for i in range(4):
            t[3 * i:3 * i + 3, 3 * i:3 * i + 3] = rot
        return k, t

    def assemble(self):
        self.K0 = np.zeros((6 * self.n, 6 * self.n))
        self.parts = []
        for a, b, s, g, w in self.el:
            k, t = self.local(a, b, s)
            ix = [6 * a + i for i in range(6)] + [6 * b + i for i in range(6)]
            self.K0[np.ix_(ix, ix)] += t.T @ k @ t
            self.parts.append((ix, k, t, s, g))

    def solve(self, f, nest=NEST, side=5000.0, along=50.0, settle=None):
        """f: loads on joints. Springs hold it up. settle: how far each spring's foot has dropped (track twist)."""
        k, f = self.K0.copy(), f.copy()
        for j, i in enumerate(self.seat):
            k[6 * i + 2, 6 * i + 2] += nest
            k[6 * i, 6 * i] += side
            k[6 * i + 1, 6 * i + 1] += along
            if settle is not None:
                f[6 * i + 2] += nest * settle[j]
        return np.linalg.solve(k, f)

    def stress(self, u):
        """Worst stress (psi) in each group of members, and where."""
        out = {}
        for ix, k, t, s, g in self.parts:
            if g is None:
                continue
            q = k @ (t @ u[ix])
            for o in (0, 6):
                n, vh, vv, tw, mv, mh = np.abs(q[o:o + 6])
                sig = n / s["A"] + mv * s["cv"] / s["Iv"] + mh * s["ch"] / s["Ih"]
                tau = tw / (2 * s["Am"] * s["tmin"]) + max(vv / s["Aweb"], vh / s["Aflange"])
                vm = math.sqrt(sig ** 2 + 3 * tau ** 2)
                if vm > out.get(g, (0,))[0]:
                    i = ix[o] // 6
                    out[g] = (vm, self.xyz[i], sig, tau)
        return out

    # ---- loads
    def dead(self):
        """Own weight and everything hung on the springs, scaled to match weigh.py."""
        f = np.zeros(6 * self.n)
        for a, b, s, g, w in self.el:
            ln = math.dist(self.xyz[a], self.xyz[b])
            for i in (a, b):
                f[6 * i + 2] -= w * ln / 2
        for p in car.PARTS:
            if p["name"].startswith(("Engine", "Exhaust", "Air filter", "Generator", "Cooling", "Fuel", "Battery", "Power cabinet", "Voltage", "Computers", "Backup", "Brake oil", "Drip", "Heat", "Side covers")):
                self.on_rails(f, p["total"], p["at"][1])
            elif p["name"].startswith("Magnetic"):
                for y in (-109.0, 109.0):
                    self.on_rails(f, p["total"] / 2, y)
            elif p["name"].startswith("End locks"):
                for e in (1, -1):
                    f[6 * self.lock[e] + 2] -= p["lb"]
                    f[6 * self.lock[e] + 3] -= e * p["lb"] * 31.0          # its weight hangs 31 in out from the plate
            elif p["name"].startswith("Snow"):
                for e in (1, -1):
                    f[6 * self.lock[e] + 2] -= p["lb"]
            elif p["name"].startswith(("Sensor", "Corner pads")):
                for i in self.corner:
                    f[6 * i + 2] -= p["lb"]
        want = car.totals()["lb"] - car.totals()["unsprung"]
        return f * want / -f[2::6].sum()

    def on_rails(self, f, lb, y):
        h = car.HANGERS
        y = min(max(y, h[0]), h[-1])
        j = max(i for i in range(len(h) - 1) if h[i] <= y)
        t = (y - h[j]) / (h[j + 1] - h[j])
        for hy, share in ((h[j], 1 - t), (h[j + 1], t)):
            for i in self.rail[hy]:
                f[6 * i + 2] -= lb * share / 2

    def box(self, lb, shift=0.0, side=0.0):
        """lb on the four corners. shift: share of the box's weight moved to the +y end (0.1 = loaded 60/40). side: sideways push, lb."""
        f = np.zeros(6 * self.n)
        for i in self.corner:
            end = 1 if self.xyz[i][1] > 0 else -1
            f[6 * i + 2] -= lb * (0.25 + end * shift / 2)
            f[6 * i] += side / 4
        return f

    def locks(self, lb, deg=0.0, same=True):
        """+ pulls the two ends apart, - pushes them together. deg: the pull comes at an angle, to one side."""
        f = np.zeros(6 * self.n)
        a = math.radians(deg)
        for e in (1, -1):
            f[6 * self.lock[e] + 1] += e * lb * math.cos(a)
            f[6 * self.lock[e]] += lb * math.sin(a) * (1 if same else e)
        return f

    def sag(self, u):
        """Inches: box corners below the frame over the axles, and the middle of the frame above it."""
        ax = np.mean([u[6 * i + 2] for i in self.seat])
        return ax - np.mean([u[6 * i + 2] for i in self.corner]), np.mean([u[6 * self.beam[s][0.0] + 2] for s in (-1, 1)]) - ax

    def twist_rate(self):
        """lb-in of twist for each radian, from one axle to the other."""
        f = np.zeros(6 * self.n)
        for i in self.seat:
            x, y, _ = self.xyz[i]
            f[6 * i + 2] += 1000.0 * (1 if x > 0 else -1) * (1 if y > 0 else -1)
        torque = 1000.0 * 4 * car.BEARING_X
        u = self.solve(f, nest=1.0, side=1.0, along=1.0)
        roll = {e: np.mean([u[6 * i + 2] / self.xyz[i][0] for i in self.seat if (self.xyz[i][1] > 0) == (e > 0)]) for e in (1, -1)}
        return torque / abs(roll[1] - roll[-1])


def cases(fr):
    d, one, new = fr.dead(), fr.box(BOX_FULL), fr.box(BOX_NEW)
    return [
        ("Standing still, full box", d + one, YIELD, 2.0),
        ("Full box bouncing 30% on rough track, 50,000 lb pull", 1.3 * (d + one) + fr.locks(PULL), YIELD, 2.0),
        ("TWICE a full box on the corners", d + 2 * one, YIELD, 2.0),
        ("TWICE a full box and a 50,000 lb pull", d + 2 * one + fr.locks(PULL), YIELD, 2.0),
        ("TWICE a full box and a 50,000 lb push", d + 2 * one + fr.locks(-PULL), YIELD, 2.0),
        ("The same pull, 7 degrees to one side", d + 2 * one + fr.locks(PULL, 7), YIELD, 2.0),
        ("Box loaded 60/40 end to end, twice over, and the pull", d + fr.box(2 * BOX_FULL, 0.1) + fr.locks(PULL), YIELD, 1.5),
        ("Box shoved sideways at 0.3 of its weight, and the pull", d + fr.box(BOX_FULL, side=0.3 * BOX_FULL) + fr.locks(PULL), YIELD, 1.5),
        ("Lock proof: full box and a 100,000 lb pull", d + one + fr.locks(100000), YIELD, 1.0),
        ("Lock proof: full box and a 100,000 lb pull, 7 degrees", d + one + fr.locks(100000, 7), YIELD, 1.0),
        ("Lock limit: full box and a 150,000 lb pull, 7 degrees (against breaking)", d + one + fr.locks(150000, 7), BREAK, 1.0),
        ("Twice the newest 79,366 lb box and the pull", d + 2 * new + fr.locks(PULL), YIELD, 1.5),
    ]


def worst(fr, f):
    st = fr.stress(fr.solve(f))
    g = max(st, key=lambda k: st[k][0])
    return st[g][0], g, st


def report():
    fr = Frame()
    B = car.B
    sec = car.beam_section(car.beam_depth(0))
    print("FRAME STRENGTH")
    print(f"  Side beam: {B['x_out'] - B['x_in']:.0f} in wide, {car.beam_depth(0):.0f} in deep, {B['flange']} in top and bottom, {B['web']} in sides; "
          f"area {sec['A']:.1f} in2, stiffness {sec['Iv']:,.0f} in4, {sec['A'] * car.ST * 12:.0f} lb a foot")
    print(f"  Model: {fr.n} joints, {len(fr.el)} short beams. Steel: A572 grade 50, yields at 50,000 psi, breaks at 65,000")
    bal = -fr.dead()[2::6].sum()
    print(f"  Weight on the springs without a box: {bal:,.0f} lb (weigh.py says {car.totals()['lb'] - car.totals()['unsprung']:,.0f})")
    u = fr.solve(fr.dead() + fr.box(BOX_FULL))
    held, load = -sum(u[6 * i + 2] for i in fr.seat) * NEST, bal + BOX_FULL
    print(f"  Check: the eight springs hold up {held:,.0f} lb of {load:,.0f} ({'PASS' if abs(held / load - 1) < .001 else 'FAIL'})")
    # hand check: a plain overhanging beam. Section just outside the outer spring, twice a full box, center beams left out
    fh = Frame(stub=False)
    u = fh.solve(2 * fh.box(BOX_FULL))
    arm = car.CORNER_Y - (car.AXLE_Y + car.SPRING_DY)
    m_hand = 2 * BOX_FULL / 4 * arm
    i1, i2 = [fh.beam[1][y] for y in sorted(k for k in fh.beam[1] if car.AXLE_Y + car.SPRING_DY <= k)[:2]]
    k_ = next(p for p, (a, b, *_) in zip(fh.parts, fh.el) if {a, b} == {i1, i2})
    q = k_[1] @ (k_[2] @ u[k_[0]])
    m_fe = max(abs(q[4]), abs(q[10]))
    print(f"  Check by hand: 33,600 lb x {arm:.1f} in of overhang = {m_hand / 1e6:.2f} million lb-in at the outer spring; the model says {m_fe / 1e6:.2f} "
          f"({'PASS' if abs(m_fe / m_hand - 1) < .03 else 'FAIL'}, within 3%)\n")
    print(f"  {'Load':<74s}{'worst stress':>13s}{'times as strong':>17s}   where")
    res, ok_all = {}, True
    for name, f, limit, need in cases(fr):
        s, g, st = worst(fr, f)
        x, y, _ = st[g][1]
        ok = limit / s >= need
        ok_all &= ok
        res[name] = (s, limit / s, ok)
        print(f"  {name:<74s}{s:>9,.0f} psi{limit / s:>11.2f} x   {'PASS' if ok else 'FAIL'} (need {need:g})  {g}, {abs(y) / 12:.1f} ft from mid-car")
    d, one = fr.dead(), fr.box(BOX_FULL)
    print("\n  By part, twice a full box and the pull: " + ", ".join(f"{g} {v[0]:,.0f}" for g, v in sorted(worst(fr, d + 2 * one + fr.locks(PULL))[2].items(), key=lambda t: -t[1][0])) + " psi")
    s0 = fr.sag(fr.solve(d))
    print("\nSAG  (box corners below the frame over the axles; middle of the frame above it; from the empty car)")
    sag = {}
    for name, f in (("full box", d + one), ("twice a full box", d + 2 * one), ("twice a full box and the pull", d + 2 * one + fr.locks(PULL))):
        s = fr.sag(fr.solve(f))
        sag[name] = (s[0] - s0[0], s[1] - s0[1])
        print(f"  {name:<34s} corners {s[0] - s0[0]:.2f} in down, middle {s[1] - s0[1]:.2f} in up")
    # does the bent frame touch the box? A box stands on its corner castings, its belly about 1/2 in higher (usual ISO box, standard not opened: guess)
    close = 1.3 * sum(sag["full box"])
    top = car.TIES["z"] + car.TIES["h"] / 2
    print(f"  {'PASS' if close + 0.2 < 1.5 else 'FAIL'}  side beams clear the box's bottom rails: bouncing 30%, they close {close + 0.2:.2f} in of a 1.5 in gap (0.2 in is the box's own bend, guess)")
    print(f"  {'PASS' if close + 0.73 < car.FLOOR - top + 0.5 else 'FAIL'}  ties clear the box's floor: they close {close + 0.73:.2f} in of a {car.FLOOR - top + 0.5:.1f} in gap (0.73 in is the most a box floor may bend in its own test, guess)")
    # thin plates: do they buckle before they yield?
    lam_f, lam_w = (B["web_gap"] - 2 * B["web"]) / B["flange"], (car.beam_depth(0) - 2 * B["flange"]) / B["web"]
    lim_f, lim_w = 1.40 * math.sqrt(E / YIELD), 5.70 * math.sqrt(E / YIELD)
    print(f"\n  {'PASS' if lam_f < lim_f else 'FAIL'}  bottom plate is thick enough not to buckle first: width over thickness {lam_f:.0f}, limit {lim_f:.0f} (steel building code rule, AISC 360, not opened: guess)")
    print(f"  {'PASS' if lam_w < lim_w else 'FAIL'}  side plates are thick enough not to buckle first: {lam_w:.0f}, limit {lim_w:.0f} (same rule)")
    # wear-out from repeated bending
    s1 = worst(fr, d + one)[0]
    sb = max(v[0] for v in fr.stress(fr.solve(one)).values())
    rng = 2 * 0.3 * s1
    trips, yrs = 3 * 365, 25
    life = 44e8 / (sb / 1000) ** 3
    print(f"\nWEARING OUT  (steel cracks if bent often enough; US bridge rule for ordinary cross welds, 'category C': seen in a search result, page not opened, so guess)")
    print(f"  {'PASS' if rng < 10000 else 'FAIL'}  bouncing 30% each way swings the stress by {rng:,.0f} psi; below 10,000 it never cracks")
    print(f"  {'PASS' if life > trips * yrs else 'FAIL'}  loading and unloading swings it by {sb:,.0f} psi: good for {life / 1e6:.1f} million loads; {yrs} years at 3 a day is {trips * yrs:,}")
    kt = fr.twist_rate()
    print(f"\nTWIST  the frame gives {kt / 1e6:.1f} million lb-in per radian: a 2.25 in twist between axles would take {kt * 2.25 / 59.5 / (2 * 29.75):,.0f} lb off a wheel if the springs were solid (ride.py uses this)")
    # the plate the lock bolts to
    dia = 2 * 13.4 * car.CROSS_OUT["t"]
    weld = 4 * 12 * 0.265
    print(f"\nLOCK PLATE  50,000 lb goes into two plates behind it: {PULL / dia:,.0f} psi of shear; into 48 in of 3/8 in weld: {PULL / weld:,.0f} psi, {3 * PULL / weld:,.0f} at 150,000 lb (21,000 allowed on 70 ksi weld metal, usual rule, guess)")
    pull = "TWICE a full box and a 50,000 lb pull"
    key = max((k for k in res if k.startswith(("TWICE a full box", "The same pull"))), key=lambda k: res[k][0])      # the worst of them, pull, push or at an angle
    print("\nDONE WHEN")
    print(f"  {'PASS' if res[key][2] else 'FAIL'}  Frame at least twice as strong as the worst load: {res[key][1]:.2f} times under yield, {res[key][0]:,.0f} psi with {key.replace('TWICE', 'twice')} ({res[pull][1]:.2f} times with the pull)")
    print(f"  {'PASS' if ok_all else 'FAIL'}  every load in the table above")
    return dict(kt=kt, res=res, sag=sag, worst=key)


if __name__ == "__main__":
    report()
