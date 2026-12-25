"""How low can the box ride with the engine in the middle, and what does it buy? Run: python3 work/car-engineer/height.py   (numpy, about 20 seconds)

Floor = the underside of the box above the rail, with an empty box on board. Four things stop it going lower: the engine under it,
the wheels, the room the axle needs to move under the frame, and the frame's own depth. The frame is worked out again for every height.
"""
import copy
import csv
import os

import car
import frame

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGES = os.path.join(HERE, "..", "helpers", "line-bridges", "bridges.csv")      # measured heights over I-71, line-bridges helper
SLAB, BOX_H, SPARE = 7, 114, 6                                                    # in: rail above ground on slab track (line-engineer); tall box; spare room
WEAR = 1.0                                                                        # in the car sinks as wheels wear 2 in smaller (guess)


def frame_at(floor, flange):
    """Frame with the box floor at this height: the beam's bottom can't come down, so the beam gets shallower."""
    keep = copy.deepcopy((car.B, car.CROSS_OUT, car.CROSS_IN, car.TIES))
    try:
        car.B.update(top=floor - 1, flange=flange, tip_bottom=min(36.0, floor - 10))
        for c in (car.CROSS_OUT, car.CROSS_IN):
            c["z"] = (28.0, min(42.0, floor - 2))
        car.TIES["z"] = floor - 5
        fr = frame.Frame()
        d, one = fr.dead(), fr.box(frame.BOX_FULL)
        s = frame.worst(fr, d + 2 * one + fr.locks(frame.PULL))[0]
        a, b = fr.sag(fr.solve(d + one)), fr.sag(fr.solve(d))
        n = 480
        lb = sum(car.beam_section(car.beam_depth(-car.B["end"] + (i + .5) * 2 * car.B["end"] / n))["A"] for i in range(n)) * 2 * car.B["end"] / n * car.ST * 2
        return frame.YIELD / s, a[0] - b[0] + a[1] - b[1], lb
    finally:
        for old, new in zip(keep, (car.B, car.CROSS_OUT, car.CROSS_IN, car.TIES)):
            new.clear()
            new.update(old)


def low_bridges(floor):
    rows = [float(r["lowest_height_ft"]) for r in csv.DictReader(open(BRIDGES, encoding="utf-8")) if "main lanes" in r["passes_over"] and r["lowest_height_ft"]]
    need = (SLAB + floor + BOX_H + SPARE) / 12
    return sum(h < need for h in rows), len(rows)


def report():
    e = [car.edges(s) for p in car.PARTS for s in p["shapes"] if s["group"] == "engine" and s["name"].startswith("Engine")]
    engine_top = max(x[2][1] for x in e)
    f46 = frame_at(car.FLOOR, car.B["flange"])
    close = 1.3 * f46[1]
    bearing_top = car.Z_AXLE + 5.3
    print("HOW LOW CAN THE BOX RIDE?")
    print(f"  Under the car: 49 CFR 229.71 wants 2.5 in above the rail. {car.PAN} in, less {car.SPRING['stop']} in to the spring stops, less {WEAR} in of wheel wear = {car.PAN - car.SPRING['stop'] - WEAR:.2f} in "
          f"({'PASS' if car.PAN - car.SPRING['stop'] - WEAR >= 2.5 else 'FAIL'})")
    lim = {"the engine (31 in tall, lying as low as the law lets it)": engine_top + 1.0 + 0.1 + close + 0.73 - 0.5,
           "the wheels (33 in, plus 1 in flange) coming up under the box": 2 * car.R + 1 + car.SPRING["stop"] + 0.2 + 0.5 + close + 0.73 - 0.5}
    for k, v in lim.items():
        print(f"  Lowest floor allowed by {k}: {v:.1f} in")
    print(f"  Bottom of the side beams can't go under {bearing_top + car.SPRING['stop'] + 1:.1f} in: axle bearing top {bearing_top:.1f}, {car.SPRING['stop']} of spring travel, 1 spare. The beam now starts at {car.B['bottom']:.0f}")
    print(f"\n  {'floor':>7s}{'beam depth':>12s}{'plates needed':>15s}{'times as strong':>17s}{'frame closes on box':>21s}{'side beams':>13s}{'low bridges on I-71':>22s}")
    base = f46[2]
    out = {}
    for floor in (46, 45, 44, 43, 42, 41):
        fl = car.B["flange"]
        while True:
            s, sag, lb = frame_at(floor, fl)
            if (s >= 2.0 and 1.3 * sag + 0.2 < 1.5) or fl > 2:
                break
            fl += 0.125
        low, n = low_bridges(floor)
        out[floor] = (fl, s, lb - base, low)
        print(f"  {floor:>4d} in{floor - 1 - 26:>9d} in{fl:>12.3f} in{s:>15.2f} x{1.3 * sag + .2:>13.2f} of 1.5 in{lb:>10,.0f} lb{low:>14d} of {n}")
    floor_min = max(41, *[int(v + .999) for v in lim.values()])
    print(f"\n  So {floor_min} in is about the lowest floor that works. It needs {out[floor_min][0]:.3f} in plates, {out[floor_min][2]:,.0f} lb more steel, and saves {out[46][3] - out[floor_min][3]} of the {out[46][3]} low bridges.")
    print(f"  Pick: {car.FLOOR:.0f} in. Today's car is 64 in, too tall for {low_bridges(64)[0]} bridges; {car.FLOOR:.0f} in is too tall for {low_bridges(car.FLOOR)[0]}.")
    rows = sorted((float(r["lowest_height_ft"]), r["on_top"].strip(), r["i71_mile"]) for r in csv.DictReader(open(BRIDGES, encoding="utf-8")) if "main lanes" in r["passes_over"] and r["lowest_height_ft"])
    print("  The low ones: " + "; ".join(f"{n} at mile {float(m):.1f}, {ft:.2f} ft, {SLAB + car.FLOOR + BOX_H + SPARE - ft * 12:.1f} in short" for ft, n, m in rows[:low_bridges(car.FLOOR)[0]])
          + f". Setting the track that much lower there clears them all, with {SPARE} in to spare.")
    print(f"  Under a 16 ft bridge on slab track a tall box has {16 * 12 - SLAB - car.FLOOR - BOX_H:.0f} in to spare.")
    return dict(lowest=floor_min, table=out)


if __name__ == "__main__":
    report()
