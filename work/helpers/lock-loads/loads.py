"""Forces on the locks in a string of 10 cars.

Run:  python3 work/helpers/lock-loads/loads.py        (needs numpy; writes loads.csv beside itself)

The cars are weights. Each lock is a spring that works both ways, with some free play ("slack")
in the middle and a damper (something that soaks up bounce). Every car has its own motors and
brakes, so a lock only carries the DIFFERENCE between what neighbours do. The script steps
through each case a fraction of a second at a time and keeps the biggest pull and push.

Car 1 is the front car. Lock 1 joins cars 1 and 2, lock 9 joins cars 9 and 10.
Mix letters, front to back: F = full box, E = empty box, N = no box.
Weights, speeds and the brake rate come from spec/numbers.json. Everything marked "guess" is mine.
"""
import copy
import csv
import json
import os
import sys
import time

import numpy as np

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = json.load(open(os.path.join(HERE, "..", "..", "..", "spec", "numbers.json")))
n = lambda key: SHEET[key]["value"]
G, LB, MPH, IN, LBF = 9.81, 0.45359237, 0.44704, 0.0254, 4.4482216   # SI per g, lb, mph, in, lb of force

# ---- from the shared sheet
N = int(n("string_cars"))
CAR_LB = n("car_lb")
WEIGHT = {"F": CAR_LB + n("box_full_lb"), "E": CAR_LB + n("box_empty_lb"), "N": CAR_LB}   # lb
FULL = WEIGHT["F"]
ROLL = n("rolling")
BRAKE_G = n("brake_g")                 # the "normal hard stop"
DESIGN = n("lock_strength_lb")
MOTOR_N = 4 * n("motor_peak_lbft") * n("gear") / (n("wheel_in") / 24) * LBF    # most the four motors can pull
MOTOR_W = 4 * n("motor_hp") * 745.7                                               # what they hold for long

# ---- from the car's part files (car/model/brake_caliper.part.txt, main.asm.txt)
CLAMP_LB, CALIPERS, PAD_RADIUS_IN = 7000, 4, 11.0   # "spring-applied, power-released, 7,000 lb clamp"; 4 of them; pads 11 in out
PAD_GRIP = 0.35                                     # guess: brake pad on an iron disc
SPRING_BRAKE = CALIPERS * 2 * CLAMP_LB * PAD_GRIP * PAD_RADIUS_IN / (n("wheel_in") / 2)   # lb at the rail, same for any load

# ---- grip of wheel on rail
GRIP_DRY = 0.35   # https://en.wikipedia.org/wiki/Adhesion_railway ("typically on railways it is between 0.35 and 0.5")
GRIP_WET = 0.10   # the sheet's own figure for wet rail (brake_g), a guess there too

# ---- my guesses about how evenly ten cars brake (low / likely / high in the table this prints)
ERR = 0.15        # guess: one car's brake force can be this far off what was asked, either way
DELAY = 0.1       # guess: s, how much later half the string starts to brake
RISE = 0.3        # guess: s for a brake to build (spec/check.py also uses 0.3 s)
GRAB_RISE = 0.15  # guess: s for a spring brake to clamp when it should not
DETECT = 0.5      # guess: s before the rest of the string reacts to a fault

# ---- the lock as modeled
GIVE_IN = 3.0     # in. The lock engineer's draft says "its own spring, 3 in of travel". I take that as 3 in at the design load.
K_LOCK = DESIGN / GIVE_IN   # lb per in, the same for pull and push
SLACK = 0.25      # guess: in of free play between pull and push
ZETA = 0.15       # guess: damping, as a share of what would stop all bounce between two full cars
SOLID = 10.0      # guess: how many times stiffer the lock is once its spring has no travel left (only used where it says so)
DT = 0.002        # s. A check below halves it.
T_RUN = 15.0      # s simulated. Peaks come in the first seconds; a check below runs the worst ones to a standstill.

STRETCHED, BUNCHED = 1, -1
SLACK_NAME = {1: "slack pulled out", -1: "slack pushed in"}


class Run:
    """One string in one situation. Forces in newtons inside, pounds in and out."""

    def __init__(self, case, what, mix, mph=n("cruise_mph"), grade=0.0, grip=GRIP_DRY, state=STRETCHED, label=None):
        self.case, self.what, self.mix, self.grade, self.state, self.t_end = case, what, mix, grade, state, T_RUN
        self.label = label or mix
        self.k, self.slack, self.zeta, self.dt = K_LOCK, SLACK, ZETA, DT
        self.m = np.array([WEIGHT[c] for c in mix]) * LB
        self.v0 = np.full(N, mph * MPH)
        self.grip = np.full(N, float(grip))
        self.cd = 0.5 * 1.2 * n("cda_m2") * np.where(np.arange(N) == 0, 1.0, n("swarm_drag"))
        need = self.m * G * (ROLL + grade) + self.cd * self.v0 ** 2     # what each car needs to hold its own speed
        self.x0 = {"tr": np.maximum(need, 0.0), "br": np.maximum(-need, 0.0)}   # motors hold it, or brakes downhill
        self.t = {k: np.full((2, N), np.inf) for k in ("tr", "br")}
        self.rise = {k: np.ones((2, N)) for k in ("tr", "br")}
        self.step = {k: np.zeros((2, N)) for k in ("tr", "br")}
        self.used = {k: np.zeros(N, int) for k in ("tr", "br")}
        self.open0 = np.zeros(N - 1, bool)      # lock not joined yet: can push, cannot pull
        self.relatch = np.zeros(N - 1, bool)    # ... and it latches when the faces meet
        self.t_rel = np.full(N - 1, np.inf)     # time a lock lets go
        self.gap = np.zeros(N - 1)
        self.preload = None
        self.ghosts = 0
        self.travel = np.inf                    # in of spring travel before it goes solid; inf = never

    def now(self, kind):
        return self.x0[kind] + self.step[kind].sum(0)

    def ramp(self, kind, cars, t, rise, value):
        """From time t, take the motor ("tr") or brake ("br") force of these cars to `value` over `rise` seconds."""
        cars = np.atleast_1d(cars)
        t = np.broadcast_to(np.asarray(t, float), cars.shape)
        value = np.broadcast_to(np.asarray(value, float), cars.shape)
        now = self.now(kind)
        for c, tt, val in zip(cars, t, value):
            j = self.used[kind][c]
            self.t[kind][j, c], self.rise[kind][j, c], self.step[kind][j, c] = tt, rise, val - now[c]
            self.used[kind][c] = j + 1

    def start_pulls(self):
        """Pull in each lock at the start, so the string begins in balance and the first jolt is real."""
        if self.preload is not None:
            return self.preload
        w = self.m * G
        lim = np.minimum(np.minimum(MOTOR_N, MOTOR_W / np.maximum(self.v0, 0.5)), self.grip * w)
        f = np.clip(self.x0["tr"], -lim, lim) - w * self.grade - self.cd * self.v0 ** 2 - np.minimum(self.x0["br"], self.grip * w) - ROLL * w
        a = f.sum() / self.m.sum()
        return np.cumsum((self.m * a - f)[::-1])[::-1][1:]


COUNT = [0]


def simulate(runs):
    """Step every run at once. Returns peak pull and push in each lock (lb) and the hardest touch at an open joint (mph)."""
    COUNT[0] += len(runs)
    A = lambda get: np.array([get(q) for q in runs], float)
    dt = runs[0].dt
    m = A(lambda q: q.m)
    w = m * G
    grip_w, roll = A(lambda q: q.grip) * w, ROLL * w
    v, x = A(lambda q: q.v0), np.zeros_like(m)
    slope, cd = w * A(lambda q: [q.grade]), A(lambda q: q.cd)
    k, half = A(lambda q: [q.k]) * LBF / IN, A(lambda q: [q.slack]) * IN / 2
    c = 2 * A(lambda q: [q.zeta]) * np.sqrt(k * FULL * LB / 2)
    travel = A(lambda q: [q.travel]) * IN
    hard = bool(np.isfinite(travel).any())
    pre, state = A(lambda q: q.start_pulls()), A(lambda q: [q.state])
    open_ = np.array([q.open0 for q in runs])
    relatch, t_rel = np.array([q.relatch for q in runs]), A(lambda q: q.t_rel)
    e0 = np.where(pre > 1, half + pre / k, np.where(pre < -1, pre / k - half, state * half))
    e0 = np.where(open_, half + A(lambda q: q.gap), e0)
    sched = {}
    for kind in ("tr", "br"):
        t0, rise, step = (A(lambda q: getattr(q, name)[kind]).transpose(1, 0, 2) for name in ("t", "rise", "step"))
        busy = np.isfinite(t0)
        sched[kind] = (A(lambda q: q.x0[kind]), t0, rise, step, t0[busy].min() if busy.any() else np.inf,
                       (t0 + rise)[busy].max() if busy.any() else -np.inf, A(lambda q: q.now(kind)))
    t_last = max(sched["tr"][5], sched["br"][5], t_rel[np.isfinite(t_rel)].max() if np.isfinite(t_rel).any() else 0.0)
    loose = bool(open_.any() or np.isfinite(t_rel).any())

    def force(kind, t):
        x0, t0, rise, step, first, last, end = sched[kind]
        if t <= first:
            return x0
        if t >= last:
            return end
        return x0 + step[0] * np.clip((t - t0[0]) / rise[0], 0, 1) + step[1] * np.clip((t - t0[1]) / rise[1], 0, 1)

    ppull, ppush, hit = (np.zeros((len(runs), N - 1)) for _ in range(3))
    for s in range(int(round(max(q.t_end for q in runs) / dt))):
        t = s * dt
        lim = np.minimum(np.minimum(MOTOR_N, MOTOR_W / np.maximum(np.abs(v), 0.5)), grip_w)
        f = np.clip(force("tr", t), -lim, lim) - slope - cd * v * np.abs(v)        # everything but brakes and locks
        hold = np.minimum(force("br", t), grip_w) + roll                         # brakes and rolling drag: they only resist
        e = x[:, :-1] - x[:, 1:] + e0
        rate = v[:, :-1] - v[:, 1:]
        pull, push = e - half, -e - half
        T = np.where(pull > 0, np.maximum(k * pull + c * rate, 0), np.where(push > 0, np.minimum(c * rate - k * push, 0), 0))
        if hard:
            T += (SOLID - 1) * k * (np.maximum(pull - travel, 0) - np.maximum(push - travel, 0))
        if loose:
            open_ |= t >= t_rel
            touch = push > 0
            np.maximum(hit, np.where(open_ & touch, -rate, 0), out=hit)
            open_ &= ~(touch & relatch)
            T = np.where(open_, np.minimum(T, 0), T)
        np.maximum(ppull, T, out=ppull)
        np.maximum(ppush, -T, out=ppush)
        f[:, :-1] -= T
        f[:, 1:] += T
        moving = np.abs(v) > 1e-9
        a = np.where(moving, f - np.sign(v) * hold, f - np.clip(f, -hold, hold)) / m
        vn = v + a * dt
        vn[moving & (vn * v < 0)] = 0.0          # a braked car that reaches zero stops there
        x += vn * dt
        v = vn
        if s % 500 == 499 and t > t_last + 1 and not v.any():
            break
    return ppull / LBF, ppush / LBF, hit / MPH


# ------------------------------------------------------------------ the cases

def stop(q, g=None, lb=None, lean=0, t0=1.0, none=()):
    """All cars brake from t0. g: each car weighs its load and aims for that many g. lb: the same force on every car.
    lean +1: the front half brakes ERR harder, the rear half ERR weaker and DELAY late (the rear runs in: push).
    lean -1: the other way round (the rear hangs back: pull). lean 0: every car does just what was asked."""
    cars = np.arange(N)
    side = np.where(cars < N // 2, 1.0, -1.0)
    want = (q.m * G * g if lb is None else np.full(N, lb * LBF)) * (1 + lean * ERR * side)
    want[list(none)] = q.x0["br"][list(none)]
    q.ramp("tr", cars, t0, 0.1, 0.0)
    q.ramp("br", cars, t0 + np.where(lean * side < 0, DELAY, 0.0), RISE, want)
    return q


def one_in(pos, special, rest):
    return rest * pos + special + rest * (N - 1 - pos)


def place(pos):
    return {0: "front car", N - 1: "rear car"}.get(pos, f"car {pos + 1}")


MIXES = ["F" * N, "E" * N, "FFFFFEEEEE", "EEEEEFFFFF", "FEFEFEFEFE", "FFFEEEEFFF", "EEEFFFFEEE",
         one_in(0, "E", "F"), one_in(N - 1, "E", "F"), one_in(0, "F", "E"), one_in(N - 1, "F", "E"), "NNNNNFFFFF", "FFFFFNNNNN"]
LEAN_NAME = {1: "front half brakes harder and sooner", -1: "rear half brakes harder and sooner", 0: "the other nine brake evenly"}
C1 = "1 Normal hard stop, 0.1 g, each car weighs its load"
C2A = "2a Emergency stop, spring brakes, same force on every car (today's car)"
C2B = "2b Emergency stop, spring brakes cut back to match each car's load"
JOINS = [("F", "F", False), ("F" * 9, "F", False), ("F" * 9, "E", False), ("E" * 9, "F", False), ("F", "F" * 9, False),
         ("FFFFF", "FFFFF", False), ("F" * 9, "F", True), ("F", "F" * 9, True), ("FFFFF", "FFFFF", True)]


def build(cases="12345678", mixes=MIXES, grips=((GRIP_DRY, "dry"), (GRIP_WET, "wet"))):
    runs = []
    add = runs.append
    for state in (STRETCHED, BUNCHED):
        tail = SLACK_NAME[state]
        for lean in (1, -1, 0):
            for mix in mixes if lean else []:
                if "1" in cases:
                    add(stop(Run(C1, f"{LEAN_NAME[lean]}; {tail}", mix, state=state), g=BRAKE_G, lean=lean))
                for grip, rail in grips if "2" in cases else []:
                    add(stop(Run(C2A, f"{rail} rail; {LEAN_NAME[lean]}; {tail}", mix, grip=grip, state=state), lb=SPRING_BRAKE, lean=lean))
                    add(stop(Run(C2B, f"{rail} rail; {LEAN_NAME[lean]}; {tail}", mix, grip=grip, state=state), g=SPRING_BRAKE / FULL, lean=lean))
            for pos in (0, N // 2 - 1, N - 1) if "3" in cases else []:
                for mix in ("F" * N, "E" * N, one_in(pos, "F", "E"), one_in(pos, "E", "F"), one_in(pos, "F", "N")):
                    what = f"{place(pos)} has no brakes; {LEAN_NAME[lean]}; {tail}"
                    even = "the other nine brake evenly" if lean == 0 else "the other nine brake unevenly"
                    add(stop(Run(f"3{'a' if lean == 0 else 'b'} One car with no brakes, normal hard stop, {even}", what, mix, state=state), g=BRAKE_G, lean=lean, none=[pos]))
                    add(stop(Run(f"3{'c' if lean == 0 else 'd'} One car with no brakes, emergency stop, {even}", what, mix, state=state), lb=SPRING_BRAKE, lean=lean, none=[pos]))
        for pos in range(N) if "4" in cases else []:
            for mix in ("F" * N, "E" * N, one_in(pos, "F", "E"), one_in(pos, "E", "F")):
                for case, lb in (("4a Brakes grab on one car at 45 mph (today's spring brake, 15% strong)", SPRING_BRAKE * (1 + ERR)),
                                 ("4b One axle seizes at 45 mph, dry rail", GRIP_DRY * WEIGHT[mix[pos]] / 2),
                                 ("4c All wheels of one car lock at 45 mph, dry rail (takes bigger brakes than today's)", GRIP_DRY * WEIGHT[mix[pos]])):
                    if case[1] != "a" and pos not in (0, N // 2 - 1, N - 1):
                        continue
                    q = Run(case, f"{place(pos)}; {tail}", mix, state=state)
                    q.ramp("br", [pos], 1.0, GRAB_RISE, lb * LBF)
                    q.ramp("tr", [pos], 1.0, 0.05, 0.0)
                    q.ramp("tr", [i for i in range(N) if i != pos], 1.0 + DETECT, 0.2, 0.0)     # the rest notice and coast
                    add(q)
        # towing: dead cars have no motors and no brakes (held off for the tow)
        for dead, where in ((range(N - 3, N), "dead cars at the rear"), (range(3), "dead cars at the front")) if "5" in cases else []:
            dead = list(dead)
            live = [i for i in range(N) if i not in dead]
            for live_box in "FE":
                mix = "".join("F" if i in dead else live_box for i in range(N))
                q = Run("5a Tow three dead full cars up 3%, standing start, motors flat out", f"{where}; {tail}", mix, mph=0, grade=0.03, state=state)
                q.x0["tr"][:] = 0.0
                q.x0["br"][live] = SPRING_BRAKE * LBF
                sag = np.where(np.isin(np.arange(N), dead), q.m * G * 0.03, 0.0)      # each dead car hangs on the lock uphill of it
                q.preload = np.cumsum(sag[::-1])[::-1][1:] if dead[0] else -np.cumsum(sag)[:-1]
                q.ramp("tr", live, 1.0, 1.0, MOTOR_N)
                q.ramp("br", live, 1.5, 0.5, 0.0)
                add(q)
                q = Run("5b Three full cars die at once, climbing 3% at 20 mph", f"{where}; {tail}", mix, mph=20, grade=0.03, state=state)
                q.ramp("tr", dead, 1.0, 0.05, 0.0)
                q.ramp("tr", live, 1.0 + DETECT, 1.0, MOTOR_N)
                add(q)
        mid = N // 2 - 1
        for mix in ("F" * N, "EEEEEFFFFF", "FFFFFEEEEE", "NNNNNFFFFF", "FFFFFNNNNN") if "6" in cases else []:
            for lean in (1, -1):
                q = Run("6a Middle lock lets go at 45 mph up 3%, then a normal hard stop", f"{LEAN_NAME[lean]}; {tail}", mix, grade=0.03, state=state)
                q.x0["tr"][:] = MOTOR_N                       # climbing flat out; the power limit caps it
                q.t_rel[mid] = 1.0
                add(stop(q, g=BRAKE_G, lean=lean, t0=1.0 + DETECT))
                q = Run("6b Middle lock lets go at 45 mph down 3%, then an emergency stop (today's car)", f"{LEAN_NAME[lean]}; {tail}", mix, grade=-0.03, state=state)
                q.t_rel[mid] = 1.0
                add(stop(q, lb=SPRING_BRAKE, lean=lean, t0=1.0 + DETECT))
        for mph in (1, 2):
            for front, rear, parked in JOINS if str(6 + mph) in cases else []:
                add(join(f"{6 + mph} Join at {mph} mph", front, rear, mph, parked, state))
    return runs


def join(case, front, rear, mph, parked=False, state=BUNCHED, **lock):
    """The rear group rolls into the front group, which stands still. The lock latches as the faces meet."""
    ghosts = N - len(front) - len(rear)             # cars that are not there: parked far ahead, never touched
    what = f"{len(rear)} rolling into {len(front)} standing{' with brakes on' if parked else ''}; {SLACK_NAME[state]} in both groups"
    q = Run(case, what, "F" * ghosts + front + rear, mph=0, state=state, label=f"{front} < {rear}")
    q.x0["tr"][:] = 0.0
    q.v0[ghosts + len(front):] = mph * MPH
    if parked:
        q.x0["br"][ghosts:ghosts + len(front)] = SPRING_BRAKE * LBF
    q.preload = np.zeros(N - 1)
    j = ghosts + len(front) - 1
    q.open0[:ghosts] = True
    q.gap[:ghosts] = 10.0
    q.open0[j], q.relatch[j], q.gap[j] = True, True, 0.005
    q.ghosts, q.key = ghosts, (mph, front, rear, parked)
    for name, val in lock.items():
        setattr(q, name, val)
    return q


def run_all(runs):
    """Simulate, grouping runs that share a length and a time step."""
    pull, push, hit = (np.zeros((len(runs), N - 1)) for _ in range(3))
    for key in sorted({(q.t_end, q.dt) for q in runs}):
        idx = [i for i, q in enumerate(runs) if (q.t_end, q.dt) == key]
        pull[idx], push[idx], hit[idx] = simulate([runs[i] for i in idx])
    return pull, push, hit


def peaks(runs, pull, push, hit, pick=lambda q: True):
    """Worst pull and push for each case: (lb, run, lock). A lock that let go is listed as its own case."""
    out = {}
    for i, q in enumerate(runs):
        if not pick(q):
            continue
        gone = np.isfinite(q.t_rel)
        for name, mask in ((q.case, ~gone), (q.case + ": where the two halves touch", gone)):
            if not mask.any():
                continue
            row = out.setdefault(name, {"pull": (0.0, None, 0), "push": (0.0, None, 0), "hit": 0.0})
            for key, arr in (("pull", pull[i]), ("push", push[i])):
                j = int(np.argmax(np.where(mask, arr, -1)))
                if arr[j] > row[key][0]:
                    row[key] = (float(arr[j]), q, j + 1 - q.ghosts)
            row["hit"] = max(row["hit"], float(hit[i][mask].max()) if gone.any() else 0.0)
    return out


def big(row):
    return max(row["pull"][0], row["push"][0])


def tell(p):
    lb, q, lock = p
    return f"{lb:8,.0f} lb" + (f"  lock {lock}, {q.label}, {q.what}" if q is not None and lb >= 1 else "")


def cells(row):
    return [x for key in ("pull", "push") for x in (round(row[key][0]), row[key][2], row[key][1].label if row[key][1] else "", row[key][1].what if row[key][1] else "")]


def retune(q, **change):
    q = copy.copy(q)
    for name, val in change.items():
        setattr(q, name, val)
    return q


def with_guess(**change):
    """Cases 1 and 2 again on their worst mixes, dry rail, with one guess changed."""
    old = {name: globals()[name] for name in change}
    old_weight = dict(WEIGHT)
    globals().update(change)
    if "CAR_LB" in change:
        WEIGHT.update({"F": CAR_LB + n("box_full_lb"), "E": CAR_LB + n("box_empty_lb"), "N": CAR_LB})
        globals()["FULL"] = WEIGHT["F"]
    try:
        return build("12", ["F" * N, "FFFFFNNNNN", "NNNNNFFFFF"], ((GRIP_DRY, "dry"),))
    finally:
        globals().update(old)
        WEIGHT.update(old_weight)
        globals()["FULL"] = WEIGHT["F"]


if __name__ == "__main__":
    rows = []
    print(f"LOCK LOADS IN A STRING OF {N}.  Full car {FULL:,.0f} lb, empty-box car {WEIGHT['E']:,.0f} lb, car with no box {CAR_LB:,.0f} lb.")
    print(f"Lock as modeled: {GIVE_IN:.0f} in of give at {DESIGN:,.0f} lb both ways ({K_LOCK:,.0f} lb per in), {SLACK} in slack, damping {ZETA}. See the tables for other values.")
    print(f"Spring brakes from the car model: {SPRING_BRAKE:,.0f} lb a car at any load = {SPRING_BRAKE / FULL:.3f} g full, {SPRING_BRAKE / WEIGHT['E']:.3f} g empty box, "
          f"{SPRING_BRAKE / CAR_LB:.3f} g no box.")

    # ---- every case with the lock as modeled
    runs = build()
    pull, push, hit = run_all(runs)
    table = peaks(runs, pull, push, hit)
    boxed = peaks(runs, pull, push, hit, lambda q: "N" not in q.mix)

    # ---- checks
    soft = 0.5 * (FULL * LB / 2) * MPH ** 2 / (2 * n("bumper_stroke_in") * IN) ** 2 * 2 * IN / LBF      # softest spring that fits two 4 in bumpers
    slow = stop(Run("check", "", "F" * N), g=BRAKE_G, none=[0])
    slow.rise["br"][:] = 5.0
    tow = Run("check", "", "F" * N, mph=5, grade=0.03)
    tow.x0["tr"][:] = np.where(np.arange(N) < N - 3, tow.x0["tr"].sum() / (N - 3), 0.0)
    cp, cs, _ = run_all([join("check", "F", "F", 1, zeta=0.0, slack=0.0, k=soft), retune(slow, slack=0.0, zeta=0.5, t_end=30.0), retune(tow, t_end=5.0)])
    worst = sorted({i for name in sorted({q.case for q in runs}) for arr in (pull, push)
                    for i in sorted((i for i, q in enumerate(runs) if q.case == name), key=lambda i: -arr[i].max())[:1]})
    was = np.array([max(pull[i].max(), push[i].max()) for i in worst])
    fp, fs, _ = run_all([retune(runs[i], dt=DT / 2) for i in worst])
    lp, ls, _ = run_all([retune(runs[i], t_end=75.0) for i in worst])
    fine, long_ = np.maximum(fp.max(1), fs.max(1)), np.maximum(lp.max(1), ls.max(1))
    print("\nCHECKS")
    hand = [(f"Two loose full cars meet at 1 mph on the softest spring ({soft:,.0f} lb per in): push", cs[0].max(),
             2 * 0.5 * (FULL * LB / 2) * MPH ** 2 / (2 * n("bumper_stroke_in") * IN) / LBF),
            ("Front car has no brakes, slow 0.1 g stop, 10 full cars: pull on lock 1", cp[1].max(), FULL * (BRAKE_G * (N - 1) / N + ROLL) - ROLL * FULL),
            ("Seven full cars tow three dead ones up 3% at 5 mph: pull on lock 7", cp[2].max(), 3 * FULL * (0.03 + ROLL))]
    bad = 0
    for name, sim, by_hand in hand:
        ok = abs(sim / by_hand - 1) < 0.03
        bad += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: {sim:,.0f} lb simulated, {by_hand:,.0f} lb by hand")
    for name, new in ((f"Half the time step ({DT / 2 * 1000:.0f} ms) on the {len(worst)} worst runs", fine), (f"Running those to a standstill, not just {T_RUN:.0f} s", long_)):
        off = np.abs(new / was - 1).max()
        bad += off > 0.03
        print(f"  {'PASS' if off <= 0.03 else 'FAIL'}  {name}: the peak moves by {off:.1%} at most")

    print(f"\nPEAKS, CASE BY CASE ({len(runs)} runs: worst mix, worst car, slack pulled out or pushed in)")
    for name in sorted(table):
        row = table[name]
        print(f"  {name}")
        if "touch" not in name:
            print(f"      pull {tell(row['pull'])}")
        print(f"      push {tell(row['push'])}" + (f"   (hardest touch {row['hit']:.1f} mph)" if "touch" in name else ""))
        if any(row[key][1] is not None and "N" in row[key][1].mix for key in ("pull", "push")) and name in boxed:
            print("      with empty boxes in place of no box: " + ("" if "touch" in name else f"pull {boxed[name]['pull'][0]:,.0f} lb, ") + f"push {boxed[name]['push'][0]:,.0f} lb")
        rows.append(["as modeled", name, round(K_LOCK), SLACK, ZETA] + cells(row))

    print("\nJOINING IN DETAIL (peak push / pull on the rebound, lb; worse of slack pulled out and pushed in)")
    for front, rear, parked in JOINS:
        line = []
        for mph in (1, 2):
            mine = [i for i, q in enumerate(runs) if getattr(q, "key", None) == (mph, front, rear, parked)]
            line.append(f"{mph} mph {max(push[i].max() for i in mine):7,.0f} / {max(pull[i].max() for i in mine):7,.0f}")
            rows.append(["join detail", f"{len(rear)} rolling into {len(front)} standing{' with brakes on' if parked else ''}, {mph} mph", round(K_LOCK), SLACK, ZETA,
                         round(max(pull[i].max() for i in mine)), "", f"{front} < {rear}", "", round(max(push[i].max() for i in mine)), "", f"{front} < {rear}", ""])
        print(f"  {len(rear)} rolling into {len(front)} standing{' with brakes on' if parked else '':15s} ({front} < {rear}):".ljust(64) + "   ".join(line))

    # ---- slack and stiffness: rerun the worst run of every case
    GIVES = [6.0, 3.0, 2.0, 1.0, 0.5]          # in of give at the design load
    SLACKS = [0.0, 0.25, 0.5, 1.0, 2.0]
    grid = [(DESIGN / give, s) for s in SLACKS for give in GIVES]
    sweep = [retune(runs[i], k=k, slack=s) for k, s in grid for i in worst]
    sp, ss, sh = run_all(sweep)
    cell = {}
    for g_i, (k, s) in enumerate(grid):
        part = slice(g_i * len(worst), (g_i + 1) * len(worst))
        cell[k, s] = peaks(sweep[part], sp[part], ss[part], sh[part])
        rows += [["sweep", name, round(k), s, ZETA] + cells(row) for name, row in sorted(cell[k, s].items())]
    groups = [("Stops, faults and towing with today's brakes (cases 1 to 6, without 4b and 4c)", lambda c: c[0] in "12356" or c.startswith("4a")),
              ("Planned running only (cases 1, 5: normal hard stop, towing)", lambda c: c[0] in "15"),
              ("Join at 1 mph (case 7)", lambda c: c[0] == "7"), ("Join at 2 mph (case 8)", lambda c: c[0] == "8")]
    print("\nSLACK AND STIFFNESS: larger of peak pull and peak push, thousand lb")
    print("  columns: how far the lock gives at 50,000 lb (softer to the left).  rows: slack, in")
    for title, pick in groups:
        print(f"  {title}")
        print("    slack " + "".join(f"{give:>7.1f} in" for give in GIVES))
        for s in SLACKS:
            print(f"    {s:5.2f} " + "".join(f"{max(big(r) for c, r in cell[DESIGN / give, s].items() if pick(c)) / 1000:>10.1f}" for give in GIVES))

    # ---- my other guesses, one at a time
    print("\nOTHER GUESSES, one at a time: larger of pull and push, thousand lb")
    print(f"  {'':46s}{'normal':>9s}{'emergency':>11s}{'emergency':>11s}")
    print(f"  {'':46s}{'hard stop':>9s}{'same force':>11s}{'by load':>11s}")
    tries = [("as modeled", {}), ("half the string 0 s late", {"DELAY": 0.0}), ("half the string 0.05 s late", {"DELAY": 0.05}),
             ("half the string 0.2 s late", {"DELAY": 0.2}), ("half the string 0.3 s late", {"DELAY": 0.3}),
             ("brakes build in 0.15 s", {"RISE": 0.15}), ("brakes build in 1 s", {"RISE": 1.0}), ("brakes build in 2 s", {"RISE": 2.0}),
             ("brake force off by 5%", {"ERR": 0.05}), ("brake force off by 25%", {"ERR": 0.25}),
             ("spring brakes 1.27 x (33 in wheels, same discs)", {"SPRING_BRAKE": SPRING_BRAKE * 42 / 33}),
             ("spring brakes 1.5 x today's", {"SPRING_BRAKE": SPRING_BRAKE * 1.5}),
             ("car 38,000 lb (the goal)", {"CAR_LB": 38000}), ("car 45,680 lb (today's count with locks)", {"CAR_LB": 45680})]
    sets = [with_guess(**change) for _, change in tries]
    gp, gs, gh = run_all([q for some in sets for q in some])
    at = 0
    for (name, _), some in zip(tries, sets):
        got = peaks(some, gp[at:at + len(some)], gs[at:at + len(some)], gh[at:at + len(some)])
        at += len(some)
        print(f"  {name:46s}{big(got[C1]) / 1000:9.1f}{big(got[C2A]) / 1000:11.1f}{big(got[C2B]) / 1000:11.1f}")
        rows += [["guess: " + name, c, round(K_LOCK), SLACK, ZETA] + cells(got[c]) for c in (C1, C2A, C2B)]
    for zeta in (0.05, 0.30):
        some = [retune(runs[i], zeta=zeta) for i in worst]
        got = peaks(some, *run_all(some))
        line = [max(big(r) for c, r in got.items() if pick(c)) / 1000 for _, pick in (groups[0], groups[2], groups[3])]
        print(f"  lock damping {zeta:.2f} (as modeled {ZETA}): stops and faults {line[0]:.1f}, join at 1 mph {line[1]:.1f}, join at 2 mph {line[2]:.1f}")
        rows += [[f"guess: lock damping {zeta}", c, round(K_LOCK), SLACK, zeta] + cells(r) for c, r in sorted(got.items())]

    # ---- the spring runs out of travel
    some = [retune(runs[i], travel=GIVE_IN) for i in worst]
    got = peaks(some, *run_all(some))
    print(f"\nIF THE LOCK'S SPRING GOES SOLID AT {GIVE_IN:.0f} in (that is, at {DESIGN:,.0f} lb) and is then {SOLID:.0f} times as stiff (guess)")
    for name in sorted(got):
        if big(got[name]) > 1.02 * big(table[name]):
            print(f"  {name}: {big(table[name]):,.0f} lb becomes {big(got[name]):,.0f} lb")
            rows.append([f"spring solid at {GIVE_IN:g} in", name, round(K_LOCK), SLACK, ZETA] + cells(got[name]))

    # ---- joining: how fast, and how much give
    speeds = [round(1.0 + 0.1 * i, 1) for i in range(11)]
    gives = [3.0, 3.5, 4.0, 4.5, 5.0, 6.0]
    js = [retune(join("join", f, r, mph, p, st), t_end=8.0) for mph in speeds for f, r, p in JOINS for st in (STRETCHED, BUNCHED)]
    jg = [retune(join("join", f, r, 2, p, st, k=DESIGN / give), t_end=8.0, give=give) for give in gives for f, r, p in JOINS for st in (STRETCHED, BUNCHED)]
    jp, jq, _ = run_all(js + jg)
    peak = np.maximum(jp.max(1), jq.max(1))
    by_speed = {mph: max(peak[i] for i, q in enumerate(js) if q.key[0] == mph) for mph in speeds}
    by_give = {give: max(peak[len(js) + i] for i, q in enumerate(jg) if q.give == give) for give in gives}
    print(f"\nJOINING: worst of the nine joins above, thousand lb (peak = closing speed x square root of stiffness x weight)")
    print(f"  by closing speed, {GIVE_IN:.0f} in lock:    " + "  ".join(f"{mph:.1f} mph {lb / 1000:.1f}" for mph, lb in by_speed.items()))
    print("  at 2 mph, by give at 50,000 lb: " + "  ".join(f"{give:.1f} in {lb / 1000:.1f}" for give, lb in by_give.items()))
    fastest = max([mph for mph, lb in by_speed.items() if lb <= DESIGN], default=None)
    least = min([give for give, lb in by_give.items() if lb <= DESIGN], default=None)
    print(f"  Fastest join that stays under {DESIGN:,.0f} lb with the {GIVE_IN:.0f} in lock: {fastest} mph.  Least give that keeps a 2 mph join under it: {least} in.")
    rows += [["join by speed", f"worst join at {mph} mph", round(K_LOCK), SLACK, ZETA, "", "", "", "", round(lb), "", "", "larger of push and pull"] for mph, lb in by_speed.items()]
    rows += [["join by give", "worst join at 2 mph", round(DESIGN / give), SLACK, ZETA, "", "", "", "", round(lb), "", "", "larger of push and pull"] for give, lb in by_give.items()]

    # ---- which case sets the design
    rank = sorted(((big(r), c) for c, r in table.items()), reverse=True)
    kind = lambda c: "planned" if c[0] in "157" else "bound" if c.startswith("4c") else "fault"
    print("\nWHICH CASE SETS THE DESIGN (lock as modeled; planned = meant to happen, fault = something went wrong, bound = cannot happen with today's brakes)")
    for lb, name in rank:
        print(f"  {lb:7,.0f} lb  {lb / DESIGN:4.0%} of {DESIGN:,.0f}  {kind(name):8s} {name}")
    u_lb, u_case = next(x for x in rank if kind(x[1]) == "planned")
    f_lb, f_case = next(x for x in rank if kind(x[1]) == "fault")
    over = [c.split(" ")[0] for lb, c in rank if kind(c) == "fault" and lb > DESIGN]
    print(f"  Planned running peaks at {u_lb:,.0f} lb = {u_lb / DESIGN:.0%} of the design load ({u_case}).")
    print(f"  The worst fault is {f_lb:,.0f} lb = {f_lb / DESIGN:.0%} of the design load and {f_lb / (2 * DESIGN):.0%} of the {2 * DESIGN:,.0f} lb no-bend load ({f_case}).")
    print(f"  Faults over the design load: cases {', '.join(sorted(set(over))) or 'none'}.")

    with open(os.path.join(HERE, "loads.csv"), "w", newline="") as fh:
        out = csv.writer(fh)
        out.writerow(["table", "case", "stiffness_lb_per_in", "slack_in", "damping", "peak_pull_lb", "pull_lock", "pull_mix", "pull_detail",
                      "peak_push_lb", "push_lock", "push_mix", "push_detail"])
        out.writerows(rows)
    print(f"\nWrote loads.csv ({len(rows)} rows). {COUNT[0]:,} runs in {time.time() - T_START:.0f} s.")
    sys.exit(1 if bad else 0)
