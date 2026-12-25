"""Lose any one radio mast or zone computer site and keep moving; lose everything and stop safely. Run: python3 network.py
A string holds a LEASE: a stretch of track proven clear and given to nobody else. It never drives past the end of its lease, so silence is safe."""
import numpy as np
from swarm_sim import curve, MOTOR, PLAN_G, MPH, MARGIN
FT_MI, LINE = 5280, 227.0
RANGE = 984 / FT_MI                       # mi: 300 m each way, Utah road test (rules.md, sources)
MASTS = np.arange(0, LINE + RANGE, RANGE) # one mast every 300 m, so every spot hears two
ZONES = np.arange(5, LINE, 10.0)          # a computer site every 10 miles; each can cover its neighbors
D, V = curve(4 * MOTOR, PLAN_G, 0, 45 * MPH)
N, STR_FT = 24, 437


def hears(x, dead):
    """Does a car at mile x hear a live mast?"""
    i = np.clip((x / RANGE).astype(int), 0, len(MASTS) - 2)
    ok = np.zeros(len(x), bool)
    for j in (i, i + 1): ok |= (np.abs(MASTS[j] - x) <= RANGE + 1e-9) & ~dead[j]
    return ok


def drive(dead_mast=(), dead_zone=(), all_dead_at=None, wreck_at=None, dt=2.0):
    dm = np.zeros(len(MASTS), bool); dm[list(dead_mast)] = True
    dz = np.zeros(len(ZONES), bool); dz[list(dead_zone)] = True
    q = np.linspace(0, LINE - .01, 40001); mute = q[~hears(q, dm)] * FT_MI                # the known radio hole, if there is one
    x = -np.arange(N) * 1.5 * FT_MI; v = np.zeros(N); lease = x.copy(); t, least = 0.0, 1e9   # nose of each string, ft; string 0 leads
    end = LINE * FT_MI; gone = np.zeros(N, bool)
    while t < 40000 and not gone.all():
        mi = np.clip(x / FT_MI, 0, LINE - .01)
        z = np.clip((mi / 10).astype(int), 0, len(ZONES) - 1)
        lead = ~dz[z] | ~dz[np.clip(z - 1, 0, len(ZONES) - 1)] | ~dz[np.clip(z + 1, 0, len(ZONES) - 1)]
        live = hears(mi, dm) & lead
        if all_dead_at and t >= all_dead_at: live[:] = False
        clear = np.concatenate([[1e12], np.where(gone[:-1], 1e12, x[:-1] - STR_FT)])      # the tail of the string ahead
        give = np.minimum(clear, x + 5 * FT_MI)
        if len(mute): give = np.where((give > mute[0]) & (give < mute[-1] + 200), mute[0] - 50, give)   # never sent into a hole unless the lease reaches out of it
        lease = np.where(live & ~gone, np.maximum(lease, give), lease)   # leases reach at most 5 miles
        allow = np.interp(lease - x - MARGIN, D, V, left=0) * .95
        v = np.where(v > allow, allow, np.minimum(v + .05 * 32.17 * dt, allow))
        if wreck_at and t >= wreck_at: v[0] = 0
        x = np.where(gone, x, x + v * dt); gone |= x >= end
        g = (x[:-1] - STR_FT - x[1:])[~gone[:-1] & ~gone[1:]]
        if len(g): least = min(least, g.min())
        t += dt
        if (all_dead_at or wreck_at) and t > (all_dead_at or wreck_at) + 900: break
    return gone.sum(), t / 3600, least, v.max(), x


if __name__ == "__main__":
    p = np.linspace(0, LINE - .001, 200001); none = np.zeros(len(MASTS), bool)
    bad = 0
    for i in range(len(MASTS)):
        d = none.copy(); d[i] = True; q = p[np.abs(p - MASTS[i]) < 2 * RANGE]; bad += (~hears(q, d)).sum()
    print(f"masts {len(MASTS)}, computer sites {len(ZONES)}; spots with no radio after losing any one mast: {bad}")
    n, h, g, *_ = drive(); print(f"all well: {n} of {N} strings arrive in {h:.2f} h, closest {g:,.0f} ft")
    r = [drive(dead_zone=[k]) for k in range(len(ZONES))]
    print(f"each of {len(ZONES)} computer sites lost in turn: fewest arriving {min(a[0] for a in r)} of {N}, slowest {max(a[1] for a in r):.2f} h, closest {min(a[2] for a in r):,.0f} ft  {'PASS' if min(a[0] for a in r) == N else 'FAIL'}")
    r = [drive(dead_mast=range(k, k + 8)) for k in (100, 600, 1000)]
    print(f"eight masts in a row lost (1.3 mi hole), three places: fewest arriving {min(a[0] for a in r)} of {N}, slowest {max(a[1] for a in r):.2f} h")
    n, h, g, vm, x = drive(all_dead_at=9000)
    print(f"every mast and computer lost at 2.5 h: top speed 15 minutes later {vm / MPH:.1f} mph, closest {g:,.0f} ft  {'PASS' if vm < .15 and g > 0 else 'FAIL'}")
    n, h, g, vm, x = drive(wreck_at=9000)
    print(f"first string stops dead at 2.5 h: closest {g:,.0f} ft  {'PASS' if g > 0 else 'FAIL'}")
