"""What the lock does when something is wrong: hit too fast, springs broken, power off, one link snapped. Model: sim2d.py through join.py.

Run: python3 work/lock-engineer/faults.py      about half a minute, writes faults.csv
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import join as J                                # noqa: E402
import lock as K                                # noqa: E402

DOG_LB_FT = 4000.0                              # what the block is built to hold: it leans on a stop on the gearbox housing, not on the gears

CASES = [
    J.C("Power off in both cars: springs only, slow case", -5.6, -4.1, mu=0.3, dead=2, **J.ICE),
    J.C("Power off in both cars: springs only, 300 ft curve", 0, -8.3, mu=0.1, dead=2),
    J.C("One closing spring broken, slow case", -5.6, -4.1, mu=0.3, springA=0.0, **J.ICE),
    J.C("Both closing springs broken, straight", 0, 0, mu=0.2, springA=0.0, springB=0.0),
    J.C("Hit at 2 mph, straight, full into bare", 0, 0, mu=0.2, mph=2.0),
    J.C("Hit at 2 mph, slow case", -5.6, -4.1, mu=0.3, mph=2.0, **J.ICE),
    J.C("Hit at 3 mph, straight, full into bare", 0, 0, mu=0.2, mph=3.0),
    J.C("Hit at 3 mph, slow case", -5.6, -4.1, mu=0.3, mph=3.0, **J.ICE),
    J.C("Hit at 2 mph, full into nine full", 0, 0, mu=0.2, mph=2.0, lbB=9 * J.FULL),
]


def main():
    r = J.run(CASES, t_max=7.0)
    rows = []
    print(f"{'what is wrong':54s}{'locked and sure in':>19s}{'hardest push':>15s}{'pulled, with bounce':>21s}   held   parts sink in")
    for i, c in enumerate(CASES):
        s = r["sure"][i] - r["touch"][i]
        good = bool(r["held"][i]) and r["pull"][i] > 49000
        rows.append([c["name"], None if np.isnan(s) else round(float(s), 2), round(float(r["peak"][i])), round(float(r["pull"][i])), "yes" if good else "no"])
        print(f"{c['name']:54s}{'did not lock' if np.isnan(s) else f'{s:.2f} s':>19s}{r['peak'][i]:12,.0f} lb{r['pull'][i]:18,.0f} lb   {'yes' if good else 'NO '}   {r['sunk'][i]:.2f} in")
    one = DOG_LB_FT * 12 / K.R
    twist = 16 * DOG_LB_FT * 12 / (np.pi * (2 * K.PIN_R) ** 3) / 1000
    print(f"\nOne link snapped: the other link takes the whole pull and twists its own hook plate toward open. The block holds {DOG_LB_FT:,.0f} lb-ft, so the joint still holds {one:,.0f} lb "
          f"(main pin twisted to {twist:.0f} ksi, steel stays bent at about {0.58 * K.FORGED['y']:.0f}). Above that it lets go and both halves brake.")
    print(f"POWER OFF: {'PASS' if rows[0][4] == 'yes' and rows[1][4] == 'yes' else 'MISS'}, the springs and the shape hold 50,000 lb with no servo at all.")
    with open(os.path.join(HERE, "faults.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["what is wrong", "locked and sure, s", "hardest push, lb", "then pulled to, with bounce, lb", "held"])
        w.writerows(rows)
        w.writerow(["One link snapped", "", "", round(one), "yes, up to this pull"])


if __name__ == "__main__":
    main()
