"""Two locks meeting, seen from above, stepped through time. Used by join.py and release.py.

What moves: both cars (along the track), both noses (each swings at its pivot and pushes back on its ring spring),
both hook plates (each turns on its main pin against a closing spring), both links (each swings on its own plate).
What touches: nose on nose, link bar on hook plate, bar on walls, bar on bar, face on face (spring pads, then ice or steel).
Every touch is a stiff spring with a little damping and rubbing. Shapes come from lock.py, turned into distance maps.
Units: inches, pounds of force, seconds, radians. All cases run side by side as arrays: first axis = case, second = 0 for car A, 1 for car B.
"""
import math

import numpy as np
import shapely

import lock as K

G = 386.09
MPH = 17.6            # in/s


class Field:
    """Distance from any point to a shape's edge (minus inside it), on a grid, with the direction away from the shape."""

    def __init__(self, shape, pad=3.0, h=0.05):
        x0, y0, x1, y1 = shape.bounds
        self.x0, self.y0, self.h = x0 - pad, y0 - pad, h
        gx = np.arange(self.x0, x1 + pad, h)
        gy = np.arange(self.y0, y1 + pad, h)
        shapely.prepare(shape)
        edge = shape.boundary
        rows = []
        for x in gx:
            p = shapely.points(np.full(len(gy), x), gy)
            d = shapely.distance(p, edge)
            rows.append(np.where(shapely.contains(shape, p), -d, d))
        self.d = np.array(rows)
        self.nx, self.ny = self.d.shape

    def at(self, x, y):
        u, v = (x - self.x0) / self.h, (y - self.y0) / self.h
        i = np.clip(u.astype(int), 0, self.nx - 2)
        j = np.clip(v.astype(int), 0, self.ny - 2)
        a, b = u - i, v - j
        d00, d10, d01, d11 = self.d[i, j], self.d[i + 1, j], self.d[i, j + 1], self.d[i + 1, j + 1]
        far = (a < 0) | (a > 1) | (b < 0) | (b > 1)
        val = np.where(far, 9.0, (1 - a) * (1 - b) * d00 + a * (1 - b) * d10 + (1 - a) * b * d01 + a * b * d11)
        gx = ((1 - b) * (d10 - d00) + b * (d11 - d01)) / self.h
        gy = ((1 - a) * (d01 - d00) + a * (d11 - d10)) / self.h
        g = np.sqrt(gx * gx + gy * gy) + 1e-9
        return val, gx / g, gy / g


def edge_points(shape, step=0.3):
    """Points along the outside that can meet the other nose: everything ahead of the middle of the main pin."""
    out = []
    geoms = [shape] if shape.geom_type == "Polygon" else shape.geoms
    for g in geoms:
        for ring in [g.exterior] + list(g.interiors):
            n = max(8, int(ring.length / step))
            out += [ring.interpolate(k / n, normalized=True).coords[0] for k in range(n)]
    p = np.array(out)
    keep = (p[:, 1] > 1.0) & (np.hypot(p[:, 0], p[:, 1]) > 2.0) & ~((np.abs(p[:, 0]) < 6.4) & (p[:, 1] < K.F - 2.6))
    return p[keep]


OUTLINE = K.outline()
NOSE, PLATE = Field(OUTLINE), Field(K.PLATE_OUT, h=0.03)
PTS = edge_points(OUTLINE)

# ---- how heavy the moving parts are
_g = {}
for _n, _grp, _w in K.parts():
    _g[_grp] = _g.get(_grp, 0) + _w
NOSE_LB = _g["nose"] + _g["lock"] + _g["servo"] + _g["power"] * 0.8
NECK_LB = _g["arm"]
STEM_LB = 60.0                                                        # fork, plunger, pull rod and pivot pin slide with the neck
M_AX = (NOSE_LB + NECK_LB + STEM_LB) / G                              # what slides when the ring spring squeezes
I_YAW = (NOSE_LB * ((K.ARM - K.F) ** 2 + 36.0) + NECK_LB * 12.0 ** 2) / G     # about the pivot
_q = np.arange(-7, 7, 0.05)
_X, _Y = np.meshgrid(_q, _q)
_in = shapely.contains_xy(K.PLATE, _X.ravel(), _Y.ravel())
J_PLATE = float(((_X.ravel() ** 2 + _Y.ravel() ** 2) * _in).sum() * 0.05 ** 2 * K.PLATE_T * K.STEEL / G)
LINK_LB = dict((n, w) for n, _, w in K.parts())["Link"]
J_P = J_PLATE + LINK_LB / G * K.R ** 2 * 0.6 + 0.10                   # plate, its share of the link, and the crank on top (guess 0.10)
I_LINK = LINK_LB / G * K.LINK ** 2 / 2.6

# ---- stiffness of touches (guesses: stiff enough that parts sink in by hundredths of an inch)
K_PT, C_PT = 4.0e4, 25.0            # nose on nose, each point
K_BAR, C_BAR = 3.0e5, 60.0          # link bar in the hook
K_FACE, C_FACE = 6.0e5, 150.0       # face on face, after the pads
SUNK_MAX = 0.10                     # in
K_STOP, C_STOP = 4.0e6, 900.0       # plate against its stops, lb-in per rad
K_EL = 1.5e5                        # ring spring before its rings start to slide
SWING_K = K.CENTER_K * K.ARM ** 2   # centering springs
SWING_C = 2 * 0.3 * math.sqrt(SWING_K * I_YAW)
SWING_STOP = math.radians(12.0)     # rubber-faced stops on the bracket, each side
K_SWING_STOP = 3.0e7                # lb-in per rad, about 9,000 lb at the face per inch past the stop (guess)


def pack(s, sp):
    """Friction ring spring. s = how far the nose is pushed in (minus = pulled out); sp = how far the rings have slid.
    Loading follows preload + stiffness x travel. Unloading follows a third of that. Returns force and new sp."""
    b, P0, k = K.PACK_BACK, K.PACK_P0, K.PACK_K
    a, side = np.abs(sp), np.where(sp != 0, np.sign(sp), np.sign(s))
    x = s * side
    f = K_EL * (x - a)
    load = f > P0 + k * a
    unload = (a > 0) & (f < b * (P0 + k * a))
    a2 = np.where(load, (K_EL * x - P0) / (K_EL + k), np.where(unload, np.maximum((K_EL * x - b * P0) / (K_EL + b * k), 0.0), a))
    a2 = np.minimum(a2, K.TRAVEL)
    f = K_EL * (x - a2) + np.where(a2 >= K.TRAVEL, 1.0e6 * np.maximum(x - a2 - (P0 + k * K.TRAVEL) / K_EL, 0), 0.0)
    return f * side, a2 * side


def cross(ax, ay, bx, by):
    return ax * by - ay * bx


class Pair:
    """n cases of two locks meeting. Each case is a dict; see DEFAULT for what can be set."""

    DEFAULT = dict(name="", off=0.0, turn=0.0, mph=1.0, lbA=105200.0, lbB=105200.0, mu=0.2, mu_pin=0.12, face_ice=0.0, dragA=0.0, dragB=0.0,
                   gap0=14.5, push=4000.0, hold=6000.0, springA=1.0, springB=1.0)

    def __init__(self, cases, dt=1.0e-4):
        self.cases = [dict(self.DEFAULT, **c) for c in cases]
        n = self.n = len(cases)
        self.dt, self.t = dt, 0.0
        get = lambda k: np.array([c[k] for c in self.cases], float)
        z = lambda: np.zeros((n, 2))
        self.th, self.thd, self.s, self.sd, self.sp, self.ph, self.phd, self.be, self.bed, self.Y, self.V = (z() for _ in range(11))
        self.off, self.turn = get("off"), np.radians(get("turn"))
        self.v0 = get("mph") * MPH
        self.V[:, 0] = self.v0
        self.M = np.stack([get("lbA"), get("lbB")], 1) / G
        self.mu, self.mu_pin, self.ice = get("mu"), get("mu_pin"), get("face_ice")
        self.drag = np.stack([get("dragA"), get("dragB")], 1) * 12.0            # lb-ft to lb-in, always against the motion
        self.spring = np.stack([get("springA"), get("springB")], 1)
        self.push, self.hold = get("push"), get("hold")
        self.base = np.stack([np.zeros(n), np.pi + self.turn], 1)
        self.ax, self.ay = -np.sin(self.base), np.cos(self.base)                # the way each car faces
        g0 = get("gap0")
        self.px0 = np.stack([np.zeros(n), self.off - K.ARM * self.ax[:, 1]], 1)
        self.py0 = np.stack([np.zeros(n), K.ARM + g0 - K.ARM * self.ay[:, 1]], 1)
        self.motor = z()                       # set by the caller each step, lb, plus = toward the other car
        self.servo = z()                       # lb-in on each plate, plus = opening
        self.stop = np.full((n, 2), math.radians(K.PHI_MAX))    # the servo's blocking dog lowers this to a few degrees
        self.fpack = z()
        self.near, self.count = [None, None], 0
        self.seat = np.full((n, 2), 99.0)      # how far each bar is from the middle of the other hook's seat, in
        self.dog = z()                         # torque on the servo's blocking dog, lb-in
        self.touch = np.full(n, np.nan)
        self.gap = g0.copy()
        self.pinpull = z()
        self.peak = np.zeros(n)
        self.sunk = np.zeros(n)                # deepest any part has sunk into another, in. Over SUNK_MAX the run can't be trusted: parts may be passing through each other

    def step(self):
        n, dt = self.n, self.dt
        G_ = self.base + self.th
        c, s_ = np.cos(G_), np.sin(G_)
        ex, ey = -s_, c                                    # the way each nose points
        pvx, pvy = self.px0 + self.ax * self.Y, self.py0 + self.ay * self.Y
        reach = K.ARM - K.F - self.s
        Px, Py = pvx + ex * reach, pvy + ey * reach        # main pins
        Qt, Qs, Qp, Qb = (np.zeros((n, 2)) for _ in range(4))
        plate_f = np.zeros((n, 2))

        def vel(k, x, y):
            """Speed of a point fixed to nose k."""
            rx, ry = x - pvx[:, k, None], y - pvy[:, k, None]
            vx = self.V[:, k, None] * self.ax[:, k, None] - self.thd[:, k, None] * ry - self.sd[:, k, None] * ex[:, k, None]
            vy = self.V[:, k, None] * self.ay[:, k, None] + self.thd[:, k, None] * rx - self.sd[:, k, None] * ey[:, k, None]
            return vx, vy

        def out(k, lx, ly):
            return Px[:, k, None] + c[:, k, None] * lx - s_[:, k, None] * ly, Py[:, k, None] + s_[:, k, None] * lx + c[:, k, None] * ly

        def into(k, x, y):
            dx, dy = x - Px[:, k, None], y - Py[:, k, None]
            return c[:, k, None] * dx + s_[:, k, None] * dy, -s_[:, k, None] * dx + c[:, k, None] * dy

        def load(k, x, y, fx, fy):
            """Add forces (fx, fy) at points (x, y) to nose k."""
            Qt[:, k] += cross(x - pvx[:, k, None], y - pvy[:, k, None], fx, fy).sum(1)
            Qs[:, k] -= (fx * ex[:, k, None] + fy * ey[:, k, None]).sum(1)

        def rub(fn, nx, ny, vx, vy, mu):
            tx, ty = -ny, nx
            vt = vx * tx + vy * ty
            ft = -mu * fn * np.tanh(vt / 0.5)
            return fn * nx + ft * tx, fn * ny + ft * ty

        hit = np.zeros(n)
        mu = self.mu[:, None]
        # ---- nose on nose
        if self.gap.min() < 15.0:
            look = self.count % 20 == 0
            self.count += 1
            for a, b in ((0, 1), (1, 0)):
                pts = PTS if look else PTS[self.near[a]]
                if len(pts) == 0:
                    continue
                x, y = out(a, pts[None, :, 0], pts[None, :, 1])
                lx, ly = into(b, x, y)
                d, gx, gy = NOSE.at(lx, ly)
                if look:
                    self.near[a] = (d < 0.5).any(0)            # nothing moves half an inch in 20 steps
                pen = np.maximum(-d, 0.0)
                self.sunk = np.maximum(self.sunk, pen.max(1))
                if pen.any():
                    nx, ny = c[:, b, None] * gx - s_[:, b, None] * gy, s_[:, b, None] * gx + c[:, b, None] * gy
                    va, vb = vel(a, x, y), vel(b, x, y)
                    vx, vy = va[0] - vb[0], va[1] - vb[1]
                    fn = np.where(pen > 0, np.maximum(K_PT * pen - C_PT * (vx * nx + vy * ny), 0.0), 0.0)
                    fx, fy = rub(fn, nx, ny, vx, vy, mu)
                    load(a, x, y, fx, fy)
                    load(b, x, y, -fx, -fy)
                    hit += fn.sum(1)
        # ---- face on face: spring pads first, then ice or steel
        fpx = np.array([[-6.6, 0.0, 6.6]])
        x, y = out(0, fpx, np.full((1, 3), K.F))
        lx, ly = into(1, x, y)
        gap = ly - K.F
        self.gap = gap.mean(1)
        va, vb = vel(0, x, y), vel(1, x, y)
        close = -((va[0] - vb[0]) * -ex[:, 1, None] + (va[1] - vb[1]) * -ey[:, 1, None])
        nx, ny = ex[:, 1, None], ey[:, 1, None]            # away from B's face
        vn = (va[0] - vb[0]) * nx + (va[1] - vb[1]) * ny
        ice2 = 2 * self.ice[:, None]
        fpad = np.where(gap < K.PAD_OUT + ice2, K.PAD_K / 3 * (K.PAD_OUT + ice2 - gap), 0.0)
        fhard = np.where(gap < ice2, np.maximum(K_FACE / 3 * (ice2 - gap) - C_FACE * vn, 0.0), 0.0)
        fn = np.maximum(fpad - np.where(fpad > 0, 8.0 * vn, 0.0), 0.0) + fhard
        fx, fy = rub(fn, nx, ny, va[0] - vb[0], va[1] - vb[1], mu)
        load(0, x, y, fx, fy)
        load(1, x, y, -fx, -fy)
        hit += fn.sum(1)
        self.face = fn.sum(1)
        # ---- links and hook plates
        cp, sp_ = np.cos(self.ph), np.sin(self.ph)
        plx, ply = K.R * cp, K.R * sp_                      # own link's pin, nose axes
        dlx, dly = -np.sin(self.be), np.cos(self.be)
        blx, bly = plx + K.LINK * dlx, ply + K.LINK * dly   # bar, own nose axes
        BX, BY = Px + c * blx - s_ * bly, Py + s_ * blx + c * bly
        # bar speed in own nose axes, then in the open
        vlx = -self.phd * ply - self.bed * (bly - ply)
        vly = self.phd * plx + self.bed * (blx - plx)

        def bar_speed(k):
            v = vel(k, BX[:, k, None], BY[:, k, None])
            return v[0][:, 0] + c[:, k] * vlx[:, k] - s_[:, k] * vly[:, k], v[1][:, 0] + s_[:, k] * vlx[:, k] + c[:, k] * vly[:, k]

        def push_bar(k, fx, fy):
            """Force on the bar of link k, in the open. The part along the link goes to its own plate and main pin, the rest swings the link."""
            lx_, ly_ = c[:, k] * fx + s_[:, k] * fy, -s_[:, k] * fx + c[:, k] * fy
            along = lx_ * dlx[:, k] + ly_ * dly[:, k]
            Qp[:, k] += cross(plx[:, k], ply[:, k], along * dlx[:, k], along * dly[:, k])
            Qb[:, k] += cross(blx[:, k] - plx[:, k], bly[:, k] - ply[:, k], lx_, ly_)
            ax_, ay_ = along * dlx[:, k], along * dly[:, k]
            load(k, Px[:, k, None], Py[:, k, None], (c[:, k] * ax_ - s_[:, k] * ay_)[:, None], (s_[:, k] * ax_ + c[:, k] * ay_)[:, None])
            plate_f[:, k] += np.abs(along)

        for k, m in ((0, 1), (1, 0)):
            ox, oy = into(m, BX[:, k, None], BY[:, k, None])
            ox, oy = ox[:, 0], oy[:, 0]                     # bar of link k in the other nose's axes
            qx, qy = cp[:, m] * ox + sp_[:, m] * oy, -sp_[:, m] * ox + cp[:, m] * oy     # ... in the other plate's axes
            self.seat[:, m] = np.hypot(qx + K.R, qy)        # how far the bar is from the middle of the hook's seat
            vb = bar_speed(k)
            # on the hook plate
            d, gx, gy = PLATE.at(qx, qy)
            pen = K.BAR_R - d
            self.sunk = np.maximum(self.sunk, pen)
            if (pen > 0).any():
                nlx, nly = cp[:, m] * gx - sp_[:, m] * gy, sp_[:, m] * gx + cp[:, m] * gy
                nx, ny = c[:, m] * nlx - s_[:, m] * nly, s_[:, m] * nlx + c[:, m] * nly
                cx, cy = ox - nlx * K.BAR_R, oy - nly * K.BAR_R                             # touching point, nose m axes
                vm = vel(m, BX[:, k, None], BY[:, k, None])
                wx, wy = -self.phd[:, m] * cy, self.phd[:, m] * cx
                vx = vb[0] - vm[0][:, 0] - (c[:, m] * wx - s_[:, m] * wy)
                vy = vb[1] - vm[1][:, 0] - (s_[:, m] * wx + c[:, m] * wy)
                fn = np.where(pen > 0, np.maximum(K_BAR * pen - C_BAR * (vx * nx + vy * ny), 0.0), 0.0)
                fx, fy = rub(fn, nx, ny, vx, vy, self.mu_pin)
                push_bar(k, fx, fy)
                lx_, ly_ = -(c[:, m] * fx + s_[:, m] * fy), -(-s_[:, m] * fx + c[:, m] * fy)
                Qp[:, m] += cross(cx, cy, lx_, ly_)
                load(m, Px[:, m, None], Py[:, m, None], -fx[:, None], -fy[:, None])
                plate_f[:, m] += np.abs(fn)
            # on the other nose's walls and pin bosses
            d, gx, gy = NOSE.at(ox, oy)
            pen = K.BAR_R - d
            self.sunk = np.maximum(self.sunk, pen)
            if (pen > 0).any():
                nx, ny = c[:, m] * gx - s_[:, m] * gy, s_[:, m] * gx + c[:, m] * gy
                vm = vel(m, BX[:, k, None], BY[:, k, None])
                vx, vy = vb[0] - vm[0][:, 0], vb[1] - vm[1][:, 0]
                fn = np.where(pen > 0, np.maximum(K_PT * pen - C_PT * (vx * nx + vy * ny), 0.0), 0.0)
                fx, fy = rub(fn, nx, ny, vx, vy, self.mu)
                push_bar(k, fx, fy)
                load(m, BX[:, k, None], BY[:, k, None], -fx[:, None], -fy[:, None])
                hit += fn
        # ---- bar on bar, tip to tip
        dx, dy = BX[:, 0] - BX[:, 1], BY[:, 0] - BY[:, 1]
        dist = np.hypot(dx, dy) + 1e-9
        pen = 2 * K.BAR_R - dist
        self.sunk = np.maximum(self.sunk, pen)
        if (pen > 0).any():
            nx, ny = dx / dist, dy / dist
            v0, v1 = bar_speed(0), bar_speed(1)
            vx, vy = v0[0] - v1[0], v0[1] - v1[1]
            fn = np.where(pen > 0, np.maximum(K_PT * pen - C_PT * (vx * nx + vy * ny), 0.0), 0.0)
            fx, fy = rub(fn, nx, ny, vx, vy, self.mu)
            push_bar(0, fx, fy)
            push_bar(1, -fx, -fy)
            hit += fn
        # ---- the peg keeps its own link in a slot: 0.2 in of room outward, 2.35 in inward. A side spring holds it outward.
        u = blx - K.R
        fu = np.where(u > 0.2, -K_PT * (u - 0.2), np.where(u < -2.35, -K_PT * (u + 2.35), 0.0)) + np.where(u < 0.2, K.SIDE_P0 + K.SIDE_K * (0.2 - u), 0.0) - 1.5 * vlx
        Qb += -fu * (bly - ply) + 0 * u
        # ---- springs, stops, rubbing and the servo on each plate
        ph, phd = self.ph, self.phd
        Qp -= 12.0 * self.spring * (K.SPRING_SHUT + (K.SPRING_OPEN - K.SPRING_SHUT) * ph / math.radians(45.0))
        Qp += np.where(ph < 0, -K_STOP * ph - C_STOP * phd, 0.0)
        self.dog = np.where(ph > self.stop, np.maximum(K_STOP * (ph - self.stop) + C_STOP * phd, 0.0), 0.0)
        Qp -= self.dog
        Qp += self.servo
        rubbing = self.drag + self.mu_pin[:, None] * plate_f * (K.PIN_R + 0.0)
        Qp -= 2.0 * phd
        # ---- ring springs and motion
        self.fpack, self.sp = pack(self.s, self.sp)
        push = self.fpack * (ex * self.ax + ey * self.ay)
        self.pinpull = -self.fpack
        self.peak = np.maximum(self.peak, self.fpack.max(1))
        self.V += (self.motor - push) / self.M * dt
        self.sd += (Qs - self.fpack - 6.0 * self.sd) / M_AX * dt
        over = np.sign(self.th) * np.maximum(np.abs(self.th) - SWING_STOP, 0.0)
        self.thd += (Qt - SWING_K * self.th - K_SWING_STOP * over - SWING_C * self.thd) / I_YAW * dt
        go = self.phd + Qp / J_P * dt                        # rubbing can only stop the plate, never push it: below the grip it sticks
        self.phd = np.sign(go) * np.maximum(np.abs(go) - rubbing / J_P * dt, 0.0)
        self.bed += (Qb - 12.0 * self.bed) / I_LINK * dt
        self.Y += self.V * dt
        self.s += self.sd * dt
        self.th += self.thd * dt
        self.ph += self.phd * dt
        self.be += self.bed * dt
        self.t += dt
        self.touch = np.where(np.isnan(self.touch) & (hit > 1.0), self.t, self.touch)
        self.hit = hit
