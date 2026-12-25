# Copied unchanged from work/helpers/car-stability/stability.py (that helper was cut off before its report). ride.py feeds it the final car.
"""Does a two-axle container car stay on worn track at 45 mph?

Run:  python3 work/helpers/car-stability/stability.py          (about half a minute, numpy only)
      python3 work/helpers/car-stability/stability.py --scan   (adds the spring and damper tables)

One model. The inputs are in car() below: car weight, box weight, center of gravity, box floor
height, wheelbase, wheel size, spring rate (one or two stages) and damping.
Units: inch, pound, second. Corners: 0 front left, 1 front right, 2 rear left, 3 rear right.

For each box state (full box, empty box, no box) it prints: the check, the number, the limit,
where the limit comes from, and PASS or FAIL.

What the model is and is not:
- Springs: one spring and one damper at each wheel. The car body is one stiff piece (worst case
  for track twist) unless frame_twist is set.
- Wheels going light: the body bounces, pitches and rolls on its four springs while the wheels
  follow the rail. Stepped through time for every dip and twist listed in TRACK.
- Sway (hunting): the standard straight-line sum for two wheelsets and a body (7 motions), wheels
  taken as plain cones. It finds the speed at which a small sway starts to grow.
- Curves: a standing balance. The leading wheels are taken as sliding sideways at full grip, which
  is the worst case, so the side force is an upper limit, not a forecast.
- It is a first check, not a replacement for a full vehicle simulation or a test on real track.
"""
import math
import sys

import numpy as np

G = 386.089        # in/s2
MPH = 17.6         # in/s per mph
FT = 12.0
E0 = 59.5 / 2      # in, half the distance between the two wheel-on-rail contact points (same 59.5 the auditor uses)
RHO = 1.225        # kg/m3, air

# ---------------------------------------------------------------- where the limits come from (pages opened Dec 24-25, 2026)
SRC = {
    "213.9": "49 CFR 213.9, speed by track class: https://www.law.cornell.edu/cfr/text/49/213.9",
    "213.53": "49 CFR 213.53, gage: https://www.law.cornell.edu/cfr/text/49/213.53",
    "213.57": "49 CFR 213.57, curves, 3 in cant deficiency, 60% wheel load: https://www.law.cornell.edu/cfr/text/49/213.57",
    "213.63": "49 CFR 213.63, track surface (dips, crosslevel, twist): https://www.law.cornell.edu/cfr/text/49/213.63",
    "213.345": "49 CFR 213.345, test 5 mph above top speed: https://www.law.cornell.edu/cfr/text/49/213.345",
    "AAR": "AAR M-1001 chapter 11 limits as quoted in FRA report DOT/FRA/ORD-23/27 (2023), section 5.1: "
           "https://www.railwayage.com/wp-content/uploads/2023/09/Vehicle-Dynamics-Report.pdf",
    "Nadal": "Nadal's formula: https://en.wikipedia.org/wiki/Nadal_formula (flange angle 75 degrees from the FRA report above)",
    "Klingel": "Klingel's formula for the sway wavelength: https://en.wikipedia.org/wiki/Hunting_oscillation",
    "sheet": "spec/numbers.json, targets.wind_mph",
    "auditor": "work/auditor/start.md, the stricter wind test (its 10% is a guess)",
    "guess": "guess",
}

# 49 CFR 213.63 (inches) and 213.9 (mph, freight), 213.53 (widest gage, inches). Class 1 is there for the factory curve.
TRACK = {
    1: dict(mph=10, dip=3.0, xlev0=3.0, twist=3.0, gage=58.0),
    2: dict(mph=25, dip=2.75, xlev0=2.0, twist=2.25, gage=57.75),
    3: dict(mph=40, dip=2.25, xlev0=1.75, twist=2.0, gage=57.75),
    4: dict(mph=60, dip=2.0, xlev0=1.25, twist=1.75, gage=57.5),
    5: dict(mph=80, dip=1.25, xlev0=1.0, twist=1.5, gage=57.5),
}
STAGGER = 1.25          # in, footnote 2 of 213.63: most crosslevel difference allowed at seven low staggered joints in a row, classes 2 to 5
RAIL_FT = 39.0          # ft, usual length of jointed rail in the US. guess (not opened); it sets the spacing of low joints
MIN_LOAD = 0.10         # AAR: a wheel below 10% of its standing load for more than 50 ms means wheel lift
LV_WHEEL = 1.0          # AAR: side force over wheel load above 1.0 for 50 ms means the wheel can climb the rail
LV_RAIL = 0.6           # AAR: side force over load on one rail above 0.6 means the rail can roll over
CURVE_LOAD = 0.60       # 213.57: no wheel below 60% of its standing load in a steady curve
FLANGE_DEG = 75.0       # AAR-1B and AAR-2A wheels, from the FRA report
MU = 0.5                # grip of dry steel on steel used for the worst case. guess (the usual dry-rail figure, not opened)
WIND_TARGET = 75.0      # mph, spec/numbers.json
CD_SIDE = 1.35          # side wind factor. guess: the same 1.35 spec/check.py uses. One wind tunnel paper was opened
                        # (https://people.eng.unimelb.edu.au/imarusic/proceedings/16/Alam%20F.pdf) but gives its numbers only as a plot
CATCH_UP_MPH = 50.0     # work/car-engineer/READ_FIRST.md
CRUISE_MPH = 45.0       # spec/numbers.json
FREE_PLAY_IN = 0.75     # in, side play of a new wheelset in new 56.5 in track. guess
RAIL_CROWN_IN = 10.0    # in, rounding of the rail top. guess
MAIN_CURVE_FT, FACTORY_CURVE_FT, WALK_MPH = 1350.0, 300.0, 3.0   # from the task
DEFICIENCY_IN = 3.0     # 213.57: the most a car may run short of the banking it needs, without special approval


def car(**change):
    """Every input in one place. Change any of them by name."""
    p = dict(
        car_lb=38000.0,            # the weight goal (work/car-engineer/READ_FIRST.md). Today's model is 45,680
        car_cg_in=28.0,            # guess for the lowered car. Today's model: 36 in with a 64 in floor (car/weigh.py)
        box_floor_in=46.0,         # work/car-engineer/numbers.json, settled
        box_height_in=114.0,       # spec/numbers.json
        box_full_lb=67200.0,       # spec/numbers.json
        box_empty_lb=8800.0,       # spec/numbers.json (guess there)
        box_cg_frac=0.5,           # box weight centered at half its height, as spec/check.py has it
        wheelbase_ft=28.0,         # work/car-engineer/numbers.json, settled Dec 24 (was 23)
        wheel_in=33.0,             # work/car-engineer/numbers.json, settled
        length_ft=43.67,           # spec/numbers.json
        # --- springs and dampers, one of each per wheel
        spring=(2000.0, 10500.0, 5000.0),   # lb/in soft stage, lb per spring where the stiff stage starts, lb/in stiff stage
        damp=250.0,                # lb per in/s, each damper
        spring_half_in=40.0,       # in from the middle of the car to each spring. guess: inside the new 96 in width
        frame_twist=None,          # lb-in per radian of twist along the frame. None = stiff frame (worst case)
        # --- how the axle is held to the frame (matters for sway only)
        hold_long=40000.0,         # lb/in fore-and-aft, each axle bearing. guess: a rubber bush at the arm pin
        hold_side=20000.0,         # lb/in sideways, each axle bearing. guess
        hold_damp=0.01,            # s; damping of those bushes = this x stiffness. guess
        hold_half_in=40.0,         # in from the middle of the car to each arm
        # --- weight that does not ride on the springs
        unsprung_axle_lb=5500.0,   # per axle: wheels, axle, discs, gears, bearing housings, most of the arms and motors. guess
        #                            (today's 42 in model counts to about 7,900 lb in car/weigh.py)
        wheelset_gyr_in=30.0,      # in, how far out that weight sits on average, for turning. guess
        car_roll_gyr_in=30.0,      # in, same idea for the sprung car rolling. guess
        car_yaw_gyr_in=135.0,      # in, for the sprung car turning or pitching. guess
        taper=0.05,                # wheel tread slope, 1 in 20 when new (FRA report). Worn wheels: 0.2 to 0.4, guess
    )
    for k in change:
        if k not in p:
            raise KeyError(k)
    p.update(change)
    return p


BOXES = ("full box", "empty box", "no box")


class Model:
    def __init__(self, p, box):
        self.p, self.box = p, box
        self.a = p["wheelbase_ft"] * FT / 2
        self.r0 = p["wheel_in"] / 2
        self.bs = p["spring_half_in"]
        box_lb = {"full box": p["box_full_lb"], "empty box": p["box_empty_lb"], "no box": 0.0}[box]
        self.box_lb = box_lb
        wu = p["unsprung_axle_lb"]
        self.wu = wu
        car_s = p["car_lb"] - 2 * wu                                         # sprung part of the car
        z_car_s = (p["car_lb"] * p["car_cg_in"] - 2 * wu * self.r0) / car_s    # its center of gravity
        z_box = p["box_floor_in"] + p["box_cg_frac"] * p["box_height_in"]
        self.wb = car_s + box_lb                                              # all sprung weight, lb
        self.m = self.wb / G
        self.zcg = (car_s * z_car_s + box_lb * z_box) / self.wb               # sprung center of gravity above the rail
        self.zcg_all = (p["car_lb"] * p["car_cg_in"] + box_lb * z_box) / (p["car_lb"] + box_lb)
        self.hc = self.zcg - self.r0                                          # above the axles, where side force passes
        w, h, ln = 96.0, p["box_height_in"], 480.0
        if box == "full box":                                                 # solid block
            bx, bz = (w * w + h * h) / 12, (ln * ln + w * w) / 12
        else:                                                                 # empty shell (ends left out)
            bx = (2 * w * (h / 2) ** 2 + 2 * w ** 3 / 12 + 2 * h * (w / 2) ** 2 + 2 * h ** 3 / 12) / (2 * (w + h))
            bz = ln * ln / 12 + w * w / 6
        ix = car_s * (p["car_roll_gyr_in"] ** 2 + (z_car_s - self.zcg) ** 2) + box_lb * (bx + (z_box - self.zcg) ** 2)
        iz = car_s * p["car_yaw_gyr_in"] ** 2 + box_lb * bz
        self.ix_cg, self.iz = ix / G, iz / G
        self.ix = self.ix_cg + self.m * self.hc ** 2      # rolling about the axle line
        self.iy = self.iz                                 # pitching: near enough the same as turning
        self.q0 = (p["car_lb"] + box_lb) / 4              # standing load on each wheel
        self.p0 = self.wb / 4                             # standing load on each spring
        self.d0 = float(self.squeeze(self.p0))
        self.x = np.array([self.a, self.a, -self.a, -self.a])
        self.y = np.array([self.bs, -self.bs, self.bs, -self.bs])

    # ---- the spring
    def force(self, d):
        k1, knee, k2 = self.p["spring"]
        dk = knee / k1
        d = np.asarray(d, float)
        return np.maximum(np.where(d < dk, k1 * d, knee + k2 * (d - dk)), 0.0)   # a spring cannot pull

    def squeeze(self, f):
        k1, knee, k2 = self.p["spring"]
        return f / k1 if f <= knee else knee / k1 + (f - knee) / k2

    def rate(self):
        k1, knee, k2 = self.p["spring"]
        return k1 if self.p0 <= knee else k2

    def bounce_hz(self):
        return math.sqrt(4 * self.rate() / self.m) / (2 * math.pi)

    def roll_hz(self):
        k = 4 * self.rate() * self.bs ** 2 - self.wb * self.hc
        return math.sqrt(k / self.ix) / (2 * math.pi) if k > 0 else 0.0

    # ---- standing balance
    def statics(self, twist_in=0.0, side=(), acc_g=0.0):
        """Wheel loads with the car at rest or in a steady state.
        twist_in: crosslevel difference between the two axles, measured at the rails; + takes load off the front left wheel.
        side: (pounds, height above rail) pushes on the body, + toward the left.
        acc_g: steady sideways pull felt in the plane of the track, in g, + toward the left."""
        w = self.bs * twist_in / (4 * E0)
        zb = np.array([-w, w, w, -w])
        m_ext = sum(f * (z - self.r0) for f, z in side) + self.wb * acc_g * self.hc
        kf = self.p["frame_twist"]
        u = np.zeros(4)

        def res(u):
            z, th, ph, tau = u
            roll = ph + np.array([0.5, 0.5, -0.5, -0.5]) * tau
            f = self.force(self.d0 + zb - (z + self.x * th + self.y * roll))
            mf, mr = (self.y[:2] * f[:2]).sum(), (self.y[2:] * f[2:]).sum()
            r4 = tau if kf is None else ((mf - mr) / 2 - kf * tau) / (self.bs * self.p0)
            return np.array([(f.sum() - self.wb) / self.p0, (self.x * f).sum() / (self.a * self.p0),
                             (mf + mr - m_ext + self.wb * self.hc * ph) / (self.bs * self.p0), r4]), f

        for _ in range(200):
            r, f = res(u)
            if np.abs(r).max() < 1e-10:
                break
            jac = np.empty((4, 4))
            for j in range(4):
                du = np.zeros(4)
                du[j] = 1e-7
                jac[:, j] = (res(u + du)[0] - r) / 1e-7
            step = np.linalg.solve(jac, -r)
            big = np.abs(step[[0, 2]]).max()          # keep each step small enough to cross one spring stage at a time
            u = u + step * min(1.0, 0.5 / max(big, 1e-12) if big > 0.5 else 1.0)
        else:
            return None                               # no balance: the car is going over
        r, f = res(u)
        h_axle = (sum(fs for fs, _ in side) + self.wb * acc_g) / 2 + self.wu * acc_g   # side force each axle passes to the rails
        q = np.empty(4)
        for i in (0, 2):
            s = f[i] + f[i + 1] + self.wu
            d = (self.bs * (f[i] - f[i + 1]) + self.r0 * h_axle) / E0
            q[i], q[i + 1] = (s + d) / 2, (s - d) / 2
        self.last_roll_deg = math.degrees(u[2])
        return q

    # ---- moving over dips and twists, many runs at once
    def run(self, runs, dx=0.6):
        """runs: list of dict(mph, dip, xl, wave_ft, n). dip = depth of a dip in both rails (in); xl = crosslevel swing, peak to
        peak (in); wave_ft = length of one dip, or of one left-low plus right-low pair; n = how many in a row.
        Returns, for each run, the least wheel load as a share of standing load, held for 50 ms, and the most body roll."""
        v = np.array([r["mph"] * MPH for r in runs])
        dip = np.array([r.get("dip", 0.0) for r in runs])
        xl = np.array([r.get("xl", 0.0) for r in runs]) / 2
        wave = np.array([r["wave_ft"] * FT for r in runs])
        n = np.array([float(r.get("n", 1)) for r in runs])
        dt = dx / v
        steps = int((float((n * wave).max()) + 2 * self.a + 80 * FT) / dx)
        nr = len(runs)
        z, th, ph, vz, vth, vph = (np.zeros(nr) for _ in range(6))
        c, mu_w = self.p["damp"], self.wu / 2 / G
        iu = self.wu / G * self.p["wheelset_gyr_in"] ** 2            # axle rolling
        hist = np.empty((steps, nr), np.float32)
        roll_max = np.zeros(nr)
        k1w, k2w = 2 * math.pi / wave, 4 * math.pi / wave
        end = n * wave

        def rail(s):
            inside = (s >= 0) & (s <= end)
            zc = np.where(inside, -dip * 0.5 * (1 - np.cos(k1w * s)), 0.0)
            zc1 = np.where(inside, -dip * 0.5 * k1w * np.sin(k1w * s), 0.0)
            zc2 = np.where(inside, -dip * 0.5 * k1w ** 2 * np.cos(k1w * s), 0.0)
            sg = np.where(np.floor(2 * s / wave) % 2 == 0, 1.0, -1.0) * inside
            fa = sg * xl * 0.5 * (1 - np.cos(k2w * s)) / (2 * E0)        # axle roll angle, + = left rail high
            fa1 = sg * xl * 0.5 * k2w * np.sin(k2w * s) / (2 * E0)
            fa2 = sg * xl * 0.5 * k2w ** 2 * np.cos(k2w * s) / (2 * E0)
            return zc, zc1 * v, zc2 * v * v, fa, fa1 * v, fa2 * v * v

        pos = -self.a - 10.0                                            # car center; the front axle starts 10 in before the defect
        for i in range(steps):
            fr, rr = rail(pos + self.a), rail(pos - self.a)
            q_min = None
            f_all, acc = [], None
            for (zc, zc_v, zc_a, fa, fa_v, fa_a), xi in ((fr, self.a), (rr, -self.a)):
                pair = []
                for yj in (self.bs, -self.bs):
                    d = self.d0 + zc + yj * fa - (z + xi * th + yj * ph)
                    dv = zc_v + yj * fa_v - (vz + xi * vth + yj * vph)
                    pair.append(self.force(d) + c * dv)
                f_all.append((pair, xi, zc_a, fa, fa_a))
            fz = sum(p[0] + p[1] for p, *_ in f_all)
            az = (fz - self.wb) / self.m
            ath = sum(xi * (p[0] + p[1]) for p, xi, *_ in f_all) / self.iy
            aph = (sum(self.bs * (p[0] - p[1]) for p, *_ in f_all) + self.wb * self.hc * ph) / self.ix
            for p, xi, zc_a, fa, fa_a in f_all:
                s = p[0] + p[1] + self.wu + 2 * mu_w * zc_a
                h_ax = self.m * self.hc * aph / 2 - (self.wb / 2 + self.wu) * fa      # side force through this axle
                d = (self.bs * (p[0] - p[1]) + self.r0 * h_ax + iu * fa_a) / E0
                lo = np.minimum(s + d, s - d) / 2
                q_min = lo if q_min is None else np.minimum(q_min, lo)
            hist[i] = q_min / self.q0
            vz += az * dt
            vth += ath * dt
            vph += aph * dt
            z += vz * dt
            th += vth * dt
            ph += vph * dt
            roll_max = np.maximum(roll_max, np.abs(ph))
            pos = pos + dx
        out = []
        for j in range(nr):
            win = max(1, int(math.ceil(0.050 / dt[j])))
            h = hist[:, j]
            if win > 1:
                h = np.lib.stride_tricks.sliding_window_view(h, win).max(axis=1)   # the load it stays under for 50 ms
            out.append((float(h.min()), float(hist[:, j].min()), math.degrees(float(roll_max[j]))))
        return out

    # ---- sway on straight track
    def creep(self, wheel_lb):
        """Grip stiffness of one wheel on the rail (Hertz contact patch, Kalker's factors 4.12 and 3.67; textbook values, guess)."""
        e_star = 29e6 / (2 * (1 - 0.3 ** 2))
        patch = (3 * wheel_lb * math.sqrt(self.r0 * RAIL_CROWN_IN) / (4 * e_star)) ** (1 / 3)
        shear = 29e6 / 2.6
        return shear * 4.12 * patch ** 2, shear * 3.67 * patch ** 2

    def sway(self, mph, taper=None, grip=1.0):
        """Returns (fastest growth rate 1/s, least damping share) of the car's sway at this speed."""
        p = self.p
        lam = p["taper"] if taper is None else taper
        v = mph * MPH
        f11, f22 = (grip * f for f in self.creep(self.q0))
        w_axle = 2 * self.q0
        mw = self.wu / G
        iw = mw * p["wheelset_gyr_in"] ** 2
        mm = np.diag([mw, iw, mw, iw, self.m, self.iz, self.ix_cg])
        kk, cc = np.zeros((7, 7)), np.zeros((7, 7))
        kx, ky, bx = p["hold_long"], p["hold_side"], p["hold_half_in"]
        for yi, pi, xi in ((0, 1, self.a), (2, 3, -self.a)):
            cc[yi, yi] += 2 * f22 / v
            kk[yi, pi] += -2 * f22
            cc[pi, pi] += 2 * f11 * E0 ** 2 / v
            kk[pi, yi] += 2 * f11 * E0 * lam / self.r0
            kk[yi, yi] += -w_axle * lam / E0           # plain cones: the weight pushes the wheelset further off center
            kk[pi, pi] += -w_axle * lam * E0
            b = np.zeros(7)
            b[yi], b[4], b[5], b[6] = 1, -1, -xi, -self.hc      # sideways stretch between axle and body
            kk += 2 * ky * np.outer(b, b)
            cc += 2 * ky * p["hold_damp"] * np.outer(b, b)
            b = np.zeros(7)
            b[pi], b[5] = 1, -1                                 # turning stretch between axle and body
            kk += 2 * kx * bx ** 2 * np.outer(b, b)
            cc += 2 * kx * p["hold_damp"] * bx ** 2 * np.outer(b, b)
        kk[6, 6] += 4 * self.rate() * self.bs ** 2 - self.wb * self.hc
        cc[6, 6] += 4 * p["damp"] * self.bs ** 2
        mi = np.linalg.inv(mm)
        top = np.hstack([np.zeros((7, 7)), np.eye(7)])
        bot = np.hstack([-mi @ kk, -mi @ cc])
        ev = np.linalg.eigvals(np.vstack([top, bot]))
        osc = ev[np.abs(ev.imag) > 1e-6]
        zeta = float((-osc.real / np.abs(osc)).min()) if len(osc) else 1.0
        return float(ev.real.max()), zeta

    def sway_speed(self, taper, top=120):
        """Lowest speed, mph, at which a sway doubles in under 10 s; least damping share up to 55 mph."""
        crit, zmin = None, 1.0
        for mph in range(2, top + 1):
            grow, zeta = self.sway(mph, taper)
            if mph <= CATCH_UP_MPH + 5:
                zmin = min(zmin, zeta)
            if crit is None and grow > math.log(2) / 10:
                crit = mph
        return crit, zmin

    def klingel_hz(self, mph, taper):
        """Sway rate of a stiff two-axle frame on coned wheels (Klingel's wavelength times the stiff-frame factor)."""
        one = 2 * math.pi * math.sqrt(self.r0 * E0 / taper)
        return mph * MPH / (one * math.sqrt(1 + (self.a / E0) ** 2))

    # ---- side wind
    def wind_push(self, wind_mph, car_mph=0.0):
        p = self.p
        q = 0.5 * RHO * ((wind_mph * 0.44704) ** 2 + (car_mph * 0.44704) ** 2) * 1.45038e-4     # lb/in2
        low = p["box_floor_in"] - 4.0                                                           # the car's own side, 4 in above the rail to the floor
        side = [(CD_SIDE * q * p["length_ft"] * FT * low, 4.0 + low / 2)]
        if self.box != "no box":
            side.append((CD_SIDE * q * 480.0 * p["box_height_in"], p["box_floor_in"] + p["box_height_in"] / 2))
        return side

    def wind_limit(self, keep, car_mph=0.0, acc_g=0.0):
        """Side wind, mph, that leaves `keep` of the standing load on the lightest wheel."""
        lo, hi = 0.0, 400.0
        for _ in range(40):
            mid = (lo + hi) / 2
            q = self.statics(side=self.wind_push(mid, car_mph), acc_g=acc_g)
            if q is not None and q.min() / self.q0 > keep:
                lo = mid
            else:
                hi = mid
        return lo

    # ---- curves
    def curve(self, radius_ft, mph, twist_in, gage_in, deficiency_in=None, mu=MU):
        """Leading outer wheel on a curve to the right (outer rail on the left). Returns side force over wheel load, wheel loads."""
        r = radius_ft * FT
        acc = (mph * MPH) ** 2 / (r * G)
        if deficiency_in is not None:
            acc = min(acc, deficiency_in / (2 * E0))          # banking takes the rest
        q = self.statics(twist_in=twist_in, acc_g=acc)
        if q is None:
            return None
        play = FREE_PLAY_IN + (gage_in - 56.5)
        angle = self.a / r + play / (2 * self.a)              # how far the leading axle points off the curve, radians
        f22 = self.creep(max(q[1], 1.0))[1]
        u = min(1.0, f22 * angle / (3 * mu * max(q[1], 1.0)))
        slide = 1 - (1 - u) ** 3                              # share of full grip used sideways
        h_axle = (self.wb + 2 * self.wu) * acc / 2 + mu * (q[2] + q[3]) * E0 / (2 * self.a)   # banking shortfall + the rear axle fighting the turn
        side = mu * slide * q[1] + h_axle
        return side / max(q[0], 1e-9), q, math.degrees(angle)


# ---------------------------------------------------------------- the checks
def nadal(mu=MU, deg=FLANGE_DEG):
    t = math.tan(math.radians(deg))
    return (t - mu) / (1 + mu * t)


def track_runs(m, cls):
    """Every dip and twist tested for one track class. Shortest dip tried is 31 ft: the rule sets no shortest length (guess)."""
    t = TRACK[cls]
    runs = []
    for wave in (31.0, 39.0, 50.0, 62.0):
        for mph in (CRUISE_MPH, CATCH_UP_MPH):
            runs.append(dict(kind="dip", mph=mph, dip=t["dip"], wave_ft=wave, n=1))
    for mph in range(10, 51, 5):
        runs.append(dict(kind="dips5", mph=mph, dip=t["dip"], wave_ft=RAIL_FT, n=5))
    wb = m.p["wheelbase_ft"]
    for lobe in (wb, RAIL_FT / 2, 31.0):
        for mph in (10, 20, 30, 40, CRUISE_MPH, CATCH_UP_MPH):
            runs.append(dict(kind="twist", mph=mph, xl=t["twist"], wave_ft=2 * lobe, n=1))
    if cls >= 2:
        for mph in np.arange(5, 50.1, 2.5):
            runs.append(dict(kind="joints", mph=float(mph), xl=STAGGER, wave_ft=RAIL_FT, n=3.5))
    return runs


def check_car(p, classes=(2, 3, 4), dynamic=True):
    """All checks for the three box states. Returns {box: [(name, number, limit, source, ok, key)]}."""
    out = {}
    for box in BOXES:
        m = Model(p, box)
        rows = []

        def add(key, name, number, limit, src, ok):
            rows.append((name, number, limit, src, bool(ok), key))

        # 1. sway
        for taper, tag in ((0.05, "new wheels, 1 in 20"), (0.2, "worn wheels, taper 0.2"), (0.4, "badly worn, taper 0.4")):
            crit, zmin = m.sway_speed(taper)
            top = CATCH_UP_MPH + 5
            add(f"sway{taper}", f"Sway (hunting), {tag}",
                (f"starts to grow at {crit} mph" if crit else "no growing sway up to 120 mph") + f"; least damping to 55 mph {zmin * 100:.0f}%",
                f"none at or below {top:.0f} mph (50 catch-up + 5)", "213.345 for the +5; the rest is the model", crit is None or crit > top)
        # 2. twist, standing
        for cls in classes:
            t = TRACK[cls]["twist"]
            q = m.statics(twist_in=t)
            add(f"twist{cls}", f"Twist, standing or slow, class {cls} ({t} in across the wheelbase)",
                f"lightest wheel keeps {q.min() / m.q0 * 100:.0f}% of its load", "at least 10%", "213.63 + AAR", q.min() / m.q0 >= MIN_LOAD)
        # 3. dips and twists at speed
        if dynamic:
            for cls in classes:
                runs = track_runs(m, cls)
                res = m.run(runs)
                t = TRACK[cls]
                names = (("dip", f"One {t['dip']} in dip in both rails, 45 and 50 mph, class {cls}"),
                         ("twist", f"One {t['twist']} in twist, 10 to 50 mph, class {cls}"),
                         ("joints", f"Seven low staggered joints, {STAGGER} in, 5 to 50 mph, class {cls}"),
                         ("dips5", f"Five {t['dip']} in dips in a row, 39 ft apart, 10 to 50 mph, class {cls} (harsher than any rule)"))
                for kind, name in names:
                    pick = [(r[0], run) for r, run in zip(res, runs) if run["kind"] == kind]
                    if not pick:
                        continue
                    worst, at = min(pick, key=lambda t2: t2[0])
                    add(f"{kind}{cls}", name, f"lightest wheel keeps {worst * 100:.0f}% (worst at {at['mph']:.0f} mph, {at['wave_ft'] if kind != 'twist' else at['wave_ft'] / 2:.0f} ft long)",
                        "at least 10% for 50 ms", "213.63 + AAR", worst >= MIN_LOAD)
        # 4. wind
        still = m.wind_limit(0.0)
        add("wind_still", "Side wind, standing still on level track", f"tips at {still:.0f} mph", f"at least {WIND_TARGET:.0f} mph", "sheet", still >= WIND_TARGET)
        acc = DEFICIENCY_IN / (2 * E0)
        mov0 = m.wind_limit(0.0, CRUISE_MPH, acc)
        mov10 = m.wind_limit(MIN_LOAD, CRUISE_MPH, acc)
        add("wind_curve", f"Side wind at 45 mph in the {MAIN_CURVE_FT:,.0f} ft curve, {DEFICIENCY_IN:.0f} in short of banking",
            f"inner wheels down to 10% at {mov10:.0f} mph (tips at {mov0:.0f})", f"at least {WIND_TARGET:.0f} mph with 10% left", "sheet + auditor", mov10 >= WIND_TARGET)
        # 5. curves
        q = m.statics(acc_g=acc)
        add("curve_load", f"Steady in the {MAIN_CURVE_FT:,.0f} ft curve at 45 mph, {DEFICIENCY_IN:.0f} in short of banking",
            f"lightest wheel keeps {q.min() / m.q0 * 100:.0f}%, body leans {abs(m.last_roll_deg):.1f} deg", "at least 60%", "213.57", q.min() / m.q0 >= CURVE_LOAD)
        for cls in classes:
            if TRACK[cls]["mph"] < CRUISE_MPH and cls != max(classes):
                pass
            lv, q, ang = m.curve(MAIN_CURVE_FT, CRUISE_MPH, TRACK[cls]["twist"], TRACK[cls]["gage"], DEFICIENCY_IN)
            add(f"lv_main{cls}", f"Side force over wheel load, {MAIN_CURVE_FT:,.0f} ft curve, 45 mph, dry rail, class {cls} twist",
                f"{lv:.2f} on the leading outer wheel (it carries {q[0] / m.q0 * 100:.0f}%)", f"at most {LV_WHEEL:.1f} (Nadal's formula gives {nadal():.2f})", "AAR, Nadal", lv <= LV_WHEEL)
        for cls in (1, 2):
            lv, q, ang = m.curve(FACTORY_CURVE_FT, WALK_MPH, TRACK[cls]["twist"], TRACK[cls]["gage"])
            add(f"lv_fact{cls}", f"Side force over wheel load, {FACTORY_CURVE_FT:.0f} ft factory curve, {WALK_MPH:.0f} mph, dry rail, class {cls} twist",
                f"{lv:.2f} on the leading outer wheel (it carries {q[0] / m.q0 * 100:.0f}%)", f"at most {LV_WHEEL:.1f}", "AAR, Nadal", lv <= LV_WHEEL)
        lv, q, ang = m.curve(FACTORY_CURVE_FT, WALK_MPH, 0.0, 56.5)
        add("rail_roll", f"Push on one rail, {FACTORY_CURVE_FT:.0f} ft factory curve, dry rail, perfect track",
            f"{lv:.2f} of the wheel's load, wheel angled {ang:.1f} deg to the rail", f"at most {LV_RAIL} where spikes alone hold the rail", "AAR", lv <= LV_RAIL)
        out[box] = (m, rows)
    return out


def show(title, p, result, only_fail=False):
    print(f"\n{title}")
    k1, knee, k2 = p["spring"]
    one = k1 == k2 or knee > 1e8
    print(f"  wheelbase {p['wheelbase_ft']:g} ft | car {p['car_lb']:,.0f} lb, center of gravity {p['car_cg_in']:g} in | box floor {p['box_floor_in']:g} in | "
          f"{p['wheel_in']:g} in wheels")
    print("  spring at each wheel: " + (f"{k1:,.0f} lb/in" if one else f"{k1:,.0f} lb/in up to {knee:,.0f} lb, then {k2:,.0f} lb/in")
          + f" | damper {p['damp']:g} lb per in/s | springs {2 * p['spring_half_in']:g} in apart")
    for box in BOXES:
        m, rows = result[box]
        bad = sum(not r[4] for r in rows)
        print(f"\n  {box.upper()}: {4 * m.q0:,.0f} lb on the rails, {m.q0:,.0f} lb a wheel, center of gravity {m.zcg_all:.0f} in, "
              f"spring squeezed {m.d0:.1f} in, bounce {m.bounce_hz():.1f} a second, roll {m.roll_hz():.1f} a second -> "
              f"{len(rows) - bad} of {len(rows)} pass")
        for name, number, limit, src, ok, key in rows:
            if only_fail and ok:
                continue
            print(f"    {'PASS' if ok else 'FAIL'} | {name} | {number} | limit: {limit} | from: {src}")


def fails(result):
    return sorted({r[5] for box in BOXES for r in result[box][1] if not r[4]})


def main():
    scan = "--scan" in sys.argv
    print("OHIO SWARM LINE: does the two-axle car stay on worn track at 45 mph?")
    print("Every line: PASS or FAIL | the check | the number | its limit | where the limit comes from. Sources are listed at the end.")
    print(f"\n0. SPEED AND TRACK CLASS (49 CFR 213.9): freight may run {TRACK[2]['mph']} mph on class 2, {TRACK[3]['mph']} on class 3, {TRACK[4]['mph']} on class 4.")
    print(f"   So {CRUISE_MPH:.0f} mph cruise and {CATCH_UP_MPH:.0f} mph catch-up need class 4 track by the speed table alone, whatever the car does.")

    coil = 11.5e6 * 1.9 ** 4 / (8 * 7.6 ** 3 * 4.25)     # lb/in: wire 1.9 in, coil 7.6 in, 4.25 working turns (car/model/coil_spring.part.txt); steel shear 11.5e6 psi, guess
    drawn = (coil, 1e9, coil)
    rec = car()["spring"]
    print(f"\n   The spring drawn in car/model/coil_spring.part.txt works out at {coil:,.0f} lb/in. "
          f"The car-engineer's '1.7 in lower under a full box' means about {(67200 - 8800) / 4 / 1.7:,.0f} lb/in.")

    results = {}
    for wb in (28.0, 23.0):
        tag = "settled by the car-engineer Dec 24" if wb == 28.0 else "the wheelbase this job was asked about"
        p = car(wheelbase_ft=wb)
        results[("rec", wb)] = r = check_car(p)
        show(f"A{'1' if wb == 28 else '2'}. SUGGESTED TWO-STAGE SPRING, wheelbase {wb:g} ft ({tag})", p, r)
    for wb in (28.0, 23.0):
        p = car(wheelbase_ft=wb, spring=drawn)
        results[("drawn", wb)] = r = check_car(p)
        show(f"B{'1' if wb == 28 else '2'}. SPRING AS DRAWN TODAY, wheelbase {wb:g} ft: only the checks that FAIL", p, r, only_fail=True)

    print("\nC. WHICH TRACK CLASS")
    for wb in (28.0, 23.0):
        r = results[("rec", wb)]
        for cls in (2, 3, 4):
            keys = [k for k in fails(r) if k.endswith(str(cls)) and not k.startswith(("lv_fact", "dips5"))]
            print(f"   wheelbase {wb:g} ft, suggested spring, on class {cls} dips and twists at 45 to 50 mph: " + ("all pass" if not keys else "FAILS " + ", ".join(keys)))

    if scan:
        print("\nD. ONE-RATE SPRINGS: which rate passes what (standing checks and sway only; wheelbase 28 ft)")
        print("   rate lb/in | floor drop empty box to full, in | twist cl.4 no box | L/V main cl.4 no box | L/V factory cl.2 no/empty/full | wind empty | sway worn")
        for k in (1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000):
            p = car(spring=(k, 1e9, k))
            r = check_car(p, dynamic=False)
            f = {box: {row[5]: row[4] for row in r[box][1]} for box in BOXES}
            drop = (67200 - 8800) / 4 / k
            ok = lambda b: "pass" if b else "FAIL"
            print(f"   {k:6,d} | {drop:5.1f} | {ok(f['no box']['twist4'])} | {ok(f['no box']['lv_main4'])} | "
                  f"{ok(f['no box']['lv_fact2'])}/{ok(f['empty box']['lv_fact2'])}/{ok(f['full box']['lv_fact2'])} | {ok(f['empty box']['wind_curve'])} | "
                  f"{ok(all(f[b]['sway0.4'] and f[b]['sway0.2'] for b in BOXES))}")
        print("\nE. DAMPERS with the suggested spring, wheelbase 28 ft: lightest wheel over all class 4 dips and twists, and sway damping")
        for c in (100, 150, 250, 400, 600):
            p = car(damp=c)
            line = []
            for box in BOXES:
                m = Model(p, box)
                res = m.run([r for r in track_runs(m, 4) if r["kind"] != "dips5"])
                zs = min(m.sway_speed(t)[1] for t in (0.05, 0.2, 0.4))
                line.append(f"{box}: wheel {min(x[0] for x in res) * 100:.0f}%, sway damping {zs * 100:.0f}%")
            print(f"   {c:4d} lb per in/s | " + " | ".join(line))

    print("\nSOURCES")
    for k, v in SRC.items():
        print(f"   {k}: {v}")


if __name__ == "__main__":
    main()
