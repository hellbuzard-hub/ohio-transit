"""Is every part strong enough? Pull 50,000 lb in use, 100,000 lb with no lasting bend, and the planned break goes before anything else.

Run: python3 work/lock-engineer/strength.py      prints a table, writes strength.csv. Sizes and steels come from lock.py.
The hook plate gets a stress model (flat plate cut into 0.06 in squares). The other parts use the usual beam, pin and bolt sums.
Stress is force per square inch; 1 ksi = 1,000 lb per square inch. "Yield" is where steel stays bent. "Break" is where it parts.
"""
import csv
import math
import os

import numpy as np
import shapely

import lock as K

HERE = os.path.dirname(os.path.abspath(__file__))
USE, BEND = 50000.0, 100000.0
NECK_HI = K.NECK_LB * (1 + K.NECK_TOL)       # everything else must outlast the strongest neck
NECK_LO = K.NECK_LB * (1 - K.NECK_TOL)
G, V, B = K.GRADE_E, K.FORGED, K.BOLT8
rows = []


def add(part, where, ksi_at_use, steel, plastic=1.0, note=""):
    """ksi_at_use: worst stress at 50,000 lb. plastic: how much more a solid section carries in bending after its skin yields (1.5 flat bar, 1.7 round)."""
    y, u = steel["y"], steel["u"]
    bend_lb = USE * y / ksi_at_use                       # pull where the worst spot starts to stay bent
    break_lb = USE * u * plastic / ksi_at_use
    rows.append([part, where, round(ksi_at_use, 1), steel["name"], math.floor(bend_lb / 100) * 100, math.floor(break_lb / 100) * 100, note])     # rounded down


def disc_z(d):
    return math.pi * d ** 3 / 32


def pin_moment(load, grip, lug, gap):
    """Bending in a pin: load spread over the middle part (grip), held by two lugs."""
    span = grip + 2 * gap + lug
    return load * (span / 4 - grip / 8)


# ---- hook plate, stress model ------------------------------------------------------------------------------------------
def hook_plate_ksi(h=0.06):
    """Worst stress (ksi) in the hook plate at 50,000 lb of pull: 25,000 lb in the hook's seat, 25,000 lb on its own link's pin, the main pin holds both."""
    P = K.PLATE
    x0, y0, x1, y1 = P.bounds
    nx, ny = int((x1 - x0) / h) + 1, int((y1 - y0) / h) + 1
    cx, cy = np.meshgrid(x0 + (np.arange(nx) + 0.5) * h, y0 + (np.arange(ny) + 0.5) * h, indexing="ij")
    shapely.prepare(P)
    inside = shapely.contains_xy(P, cx.ravel(), cy.ravel()).reshape(nx, ny)
    ex, ey = np.nonzero(inside)
    nid = lambda i, j: i * (ny + 1) + j
    con = np.stack([nid(ex, ey), nid(ex + 1, ey), nid(ex + 1, ey + 1), nid(ex, ey + 1)], 1)
    used, inv = np.unique(con, return_inverse=True)
    con = inv.reshape(con.shape)
    X, Y = x0 + (used // (ny + 1)) * h, y0 + (used % (ny + 1)) * h
    n = len(used)
    E, nu = 30000.0, 0.3
    D = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])

    def Bm(a, b):
        dx = np.array([-(1 - b), (1 - b), (1 + b), -(1 + b)]) / 4 * 2 / h
        dy = np.array([-(1 - a), -(1 + a), (1 + a), (1 - a)]) / 4 * 2 / h
        m = np.zeros((3, 8))
        m[0, 0::2], m[1, 1::2], m[2, 0::2], m[2, 1::2] = dx, dy, dy, dx
        return m

    g = 1 / math.sqrt(3)
    Ke = sum(Bm(a, b).T @ D @ Bm(a, b) for a in (-g, g) for b in (-g, g)) * (h * h / 4) * K.PLATE_T
    dof = np.stack([2 * con, 2 * con + 1], 2).reshape(len(con), 8)
    f = np.zeros(2 * n)

    def press(c, r, mid, half, total, sign):
        """Spread a force along part of a round edge, most in the middle, square to the edge."""
        dx, dy = X - c[0], Y - c[1]
        rr, an = np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))
        off = (an - mid + 180) % 360 - 180
        on = (np.abs(rr - r) < h * 0.75) & (np.abs(off) < half)
        w = np.where(on, np.cos(np.radians(off) * 90 / half), 0.0)
        fx, fy = w * dx / rr, w * dy / rr
        s = total / abs(fy.sum()) * sign
        f[0::2] += s * (fx - np.where(on, fx.sum() / on.sum(), 0))
        f[1::2] += s * fy * np.sign(math.sin(math.radians(mid)))

    press((-K.R, 0), K.SEAT_R, 90, 55, 25.0, 1)       # the other link's bar, pulling forward in the seat
    press((K.R, 0), K.LINK_PIN_R, 90, 75, 25.0, 1)    # its own link's pin, pulling forward
    press((0, 0), K.PIN_R, -90, 75, 50.0, -1)         # the main pin holds back
    f[1::2] -= f[1::2].sum() / n
    mom = (X * f[1::2] - Y * f[0::2]).sum()
    f[1::2] -= mom * (X - X.mean()) / ((X - X.mean()) ** 2).sum()        # tiny leftover twist, spread out
    diag = np.bincount(dof.ravel(), np.tile(np.diag(Ke), len(con)), 2 * n)
    fixed = np.zeros(2 * n, bool)
    a = np.argmin(np.hypot(X, Y + 1.9))
    b = np.argmin(np.hypot(X - 3.5, Y + 1.2))
    fixed[[2 * a, 2 * a + 1, 2 * b + 1]] = True
    mul = lambda v: np.where(fixed, 0.0, np.bincount(dof.ravel(), (v[dof] @ Ke).ravel(), 2 * n))
    u, r = np.zeros(2 * n), np.where(fixed, 0.0, f)
    z = r / diag
    p, rz, r0 = z.copy(), r @ z, np.linalg.norm(r)
    for it in range(6000):
        q = mul(p)
        al = rz / (p @ q)
        u += al * p
        r -= al * q
        if np.linalg.norm(r) < 1e-6 * r0:
            break
        z = r / diag
        rz, old = r @ z, rz
        p = z + rz / old * p
    st = u[dof] @ (D @ Bm(0, 0)).T
    vm = np.sqrt(st[:, 0] ** 2 - st[:, 0] * st[:, 1] + st[:, 1] ** 2 + 3 * st[:, 2] ** 2)
    grid = np.zeros((nx, ny))
    cnt = inside.astype(float)
    grid[ex, ey] = vm
    s3 = sum(np.roll(np.roll(grid, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) / np.maximum(sum(np.roll(np.roll(cnt, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)), 1)
    s3 = np.where(inside, s3, 0)
    i, j = np.unravel_index(s3.argmax(), s3.shape)
    spread = u[1::2][np.argmin(np.hypot(X + K.R, Y - 1.5))] - u[1::2][np.argmin(np.hypot(X, Y + 1.05))]
    return float(s3.max()), (float(cx[i, j]), float(cy[i, j])), n, it, float(spread)


def main():
    ksi, at, n, it, give = hook_plate_ksi()
    add("Hook plate", f"worst spot, at ({at[0]:.1f}, {at[1]:.1f}) in from the main pin", ksi, V, 1.5, f"stress model, {n:,} points; hook gives {give * 1000:.0f} thousandths of an inch")
    half = USE / 2000                                                       # kips in each link
    a, zc = K.PLATE_T * K.HOOK_W, K.PLATE_T * K.HOOK_W ** 2 / 6
    e = K.SEAT_R + K.HOOK_W / 2
    add("Hook plate", "side of the hook, checked by hand as a curved bar", half / a + 1.35 * half * e / zc, V, 1.5, "1.35 = curved-bar factor for this bend (guess, usual tables)")
    add("Link", "two legs", half / (2 * K.LEG_T * K.LEG_W), V)
    m = pin_moment(half, K.PLATE_T, K.LEG_T, 0.10)
    add("Link", "bar, bending", m / disc_z(2 * K.BAR_R), V, 1.7)
    add("Link pin", "bending", m / disc_z(2 * K.LINK_PIN_R), V, 1.7)
    add("Main pin", "bending, held close to the plate by the bosses", pin_moment(USE / 1000, K.PLATE_T, 1.0, 0.0) / disc_z(2 * K.PIN_R), V, 1.7)
    add("Nose", "top and bottom webs beside the main pin", USE / 1000 / (2 * K.WEB_T * (2 * K.HALF_W - 2 * K.BOSS_R)) * 2.5, G, 1.0, "2.5 = crowding round the hole (guess, usual tables)")
    add("Nose", "back wall, where the neck rod pulls", USE / 1000 * ((2 * K.WEB_IN + K.WEB_T) / 4 - 3.5 / 8) / (8.0 * (K.WALL + 0.8) ** 2 / 6), G, 1.5)
    add("Neck rod", "plain part", USE / 1000 / (math.pi / 4 * K.ROD_D ** 2) * 1.3, V, 1.0, "1.3 = thread and shoulder (guess)")
    add("Eye", "beside the bearing", USE / 1000 / (2 * (K.EYE_R - K.BEAR["od"] / 2) * K.BEAR["outer_w"]) * 1.5, V)
    add("Ball bearing", "maker's static load against the pull", USE / 1000, dict(name=K.BEAR["name"], y=K.BEAR["static_lb"] / 1000, u=K.BEAR["static_lb"] / 1000), 1.0, "ksi column is the load in 1,000 lb; " + K.BEAR["src"])
    add("Pivot pin", "bending", pin_moment(USE / 1000, K.BEAR["inner_w"], K.LUG_T, K.LUG_IN - K.BEAR["inner_w"] / 2) / disc_z(K.PIVOT_D), V, 1.7)
    add("Fork", "lugs beside the pin", USE / 1000 / (2 * K.LUG_T * (K.LUG_W - K.PIVOT_D)) * 2.0, V, 1.0)
    tilt = math.sin(math.radians(K.TILT))
    root = math.sqrt(K.FORK_R ** 2 - K.LUG_IN ** 2) + math.sqrt(K.FORK_R ** 2 - (K.LUG_IN + K.LUG_T) ** 2)      # in, average width where a lug joins the round back end
    add("Fork", f"root of one lug, neck tilted {K.TILT} degrees", USE / 1000 * tilt * K.FORK_FACE / (root * K.LUG_T ** 2 / 6) + USE / 2000 / (root * K.LUG_T), V, 1.5, "one lug takes all the lean")
    add("Pull rod", "through the ring spring", USE / 1000 / (math.pi / 4 * K.PULL_D ** 2) * 1.3, V)
    up = K.TILT
    lean = math.hypot(6.8, up)                                               # worst swing with the lock shut (curves.py) and worst tilt together
    side = USE / 1000 * math.sin(math.radians(lean))
    ang = f"pulled {lean:.1f} degrees off straight"
    tube_a = math.pi / 4 * (K.TUBE_OD ** 2 - K.TUBE_ID ** 2)
    tube_z = math.pi * (K.TUBE_OD ** 4 - K.TUBE_ID ** 4) / (32 * K.TUBE_OD)
    reach = K.Y_PIVOT + K.TRAVEL - K.Y_PLATE
    add("Spring housing", "tube at the flange, " + ang, USE / 1000 / tube_a + side * reach / tube_z, G, 1.2)
    per = USE / 1000 / 8
    add("Housing flange", "between tube and worst bolt, " + ang, (per + side * reach * 4.75 / (6 * 4.75 ** 2)) * 1.7 / (math.pi * K.TUBE_OD / 8 * K.FLANGE_T ** 2 / 6), G, 1.5)
    bolt = per + side * reach * 4.75 / (6 * 4.75 ** 2)
    add("Eight 7/8 in bolts", "worst bolt, " + ang, bolt / K.BOLT_A, dict(B, y=B["proof"]), 1.0, f"{bolt * 1000:,.0f} lb on it")
    guide = K.CAP_FRONT - K.CAP_T - 0.375                                     # middle of the front pressure ring, which the plunger slides through
    zr = side * (K.Y_PIVOT + K.TRAVEL - guide) / (math.pi * (4.0 ** 4 - 3.0 ** 4) / (32 * 4.0))
    add("Plunger", "in its guide, spring pulled out 3 in, " + ang, zr + USE / 1000 / (math.pi / 4 * 7.0), V, 1.2)
    add("Housing cap", "holds the spring in when pulled", USE / 1000 / (2 * math.pi * 3.05) * 0.41 / (K.CAP_T ** 2 / 6), G, 1.5)

    neck_a = K.NECK_LB / 1000 / V["u"]
    print("THE PULL, PART BY PART (50,000 lb is each link's 25,000 lb twice)")
    print(f"{'part':20s}{'where':74s}{'ksi at 50,000':>14s}{'stays bent at':>15s}{'breaks at':>12s}   steel")
    for r in rows:
        print(f"{r[0]:20s}{r[1]:74s}{r[2]:14.1f}{r[4]:12,.0f} lb{r[5]:9,.0f} lb   {r[3]}{'; ' + r[6] if r[6] else ''}")
    weak = min(rows, key=lambda r: r[4])
    weak_b = min(rows, key=lambda r: r[5])
    neck_bend = math.floor(neck_a * V["y"] * 10) * 100
    print(f"\nPlanned break: the neck rod is turned down to {math.sqrt(4 * neck_a / math.pi):.2f} in across. It parts at {NECK_LO:,.0f} to {NECK_HI:,.0f} lb and starts to stretch at {neck_bend:,.0f} lb.")
    t = (K.SLEEVE_LB / 1000 / (6 * 47.2 * math.sqrt(4.2))) ** (2 / 3)
    print(f"Crumple sleeve: 4.2 in across, {t:.2f} in wall of mild steel folds at about {K.SLEEVE_LB:,.0f} lb of push ({K.SLEEVE_LB * (1 - K.SLEEVE_TOL):,.0f} to {K.SLEEVE_LB * (1 + K.SLEEVE_TOL):,.0f}). Textbook folding-tube sum, so a guess until one is crushed on a test press.")
    first = min(weak[4], neck_bend)
    print(f"First part to stay bent, not counting the neck: {weak[0]} ({weak[1]}) at {weak[4]:,.0f} lb. First to break after the neck: {weak_b[0]} ({weak_b[1]}) at {weak_b[5]:,.0f} lb.")
    ok = first >= BEND and weak_b[5] >= NECK_HI and NECK_LO >= 2 * USE
    print(f"\nHOLD: nothing stays bent below {first:,.0f} lb, nothing breaks below {NECK_LO:,.0f} lb. Need 50,000 in use and 100,000 in reserve: {'PASS' if ok else 'MISS'}")
    with open(os.path.join(HERE, "strength.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "where", "ksi_at_50000_lb", "steel", "stays_bent_at_lb", "breaks_at_lb", "note"])
        w.writerows(rows)
        w.writerow(["Neck rod", "planned break", round(USE / 1000 / neck_a, 1), V["name"], round(neck_bend, -3), K.NECK_LB, f"parts at {NECK_LO:,.0f} to {NECK_HI:,.0f} lb on purpose"])


if __name__ == "__main__":
    main()
