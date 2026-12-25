"""Slide port: runs everything and prints the four "done when" lines. About half a minute.
Run: python3 work/port-engineer/check_port.py
"""
import contextlib
import io
import json
import os

from design import *


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def main():
    import cost, dock, draw, forces, model, safety, spots, timing
    f = quiet(forces.main)
    stop = quiet(dock.main)
    t = quiet(timing.main)
    shape = quiet(model.main)
    quiet(draw.end_view), quiet(draw.plan_view), quiet(draw.public_port)
    fence = quiet(safety.main)
    s, c = quiet(spots.main), quiet(cost.main)
    import numpy as np
    p999, worst = float(np.quantile(stop["miss"], .999)), float(stop["miss"].max())
    slow = t["slowest_ordinary_min"]
    top = arm_z(FLOOR - SQUASH + LIFT)["outer"][1]
    ice = dock.run(5000, seed=21, weather="ice", late="all")
    say = lambda ok, a, b: print(f"{'PASS' if ok else 'MISS'}  {a:<44s} {b}")
    print("SLIDE PORT, DONE WHEN")
    say(slow <= 5, "5 minutes a box, on or off", f"typical {t['box off']['typical'] / 60:.1f} min off, {t['box on, port ready and waiting']['typical'] / 60:.1f} min on; slowest ordinary case {slow:.1f} min")
    say(shape and fence and f["passed"], "No crane, and nobody in the way", f"arms work from the side and stand {top:.0f} in above the rail; no step needs a person; {sum(1 for _ in open(os.path.join(HERE, 'safety.csv'), encoding='utf-8')) - 1} dangers listed")
    say(p999 <= 1 and stop["done"].all(), "Car stops within 1 in", f"99.9% within {p999:.2f} in, worst of 20,000 {worst:.2f} in. The carts would forgive 12 in")
    cold = f["passed"] and slow <= 5 and np.quantile(ice["miss"], .999) <= 1
    say(cold, "Works at 20 below", "by sums only: motors at 70% speed, iced corners, icy rail. No cold test has been done")
    print("\nALSO")
    print(f"  Any box floor from 46 to 64 in: {'yes' if shape else 'NO'}. The arm, posts and landing are built to the car's floor; the gaps stay the same")
    print(f"  A car that stops 12 in off its mark costs {move_s(12, V_ROLL_BOX, A_ROLL_BOX):.1f} s, because the carts go to the box")
    print(f"  Port pushes on the car's frame with 0 lb. Heaviest corner pull on a box {f['far']:,.0f} lb")
    print(f"  Ohio needs about {s['stands']['likely']:,.0f} stands ({s['stands']['low']:,.0f} to {s['stands']['high']:,.0f}) and {s['machines']['likely']:,.0f} machines, not 417 loading spots")
    print(f"  A stand costs about ${c['stand']['likely']:,.0f} (${c['stand']['low']:,.0f} to ${c['stand']['high']:,.0f}); a slide ${c['slide']['likely']:.0f} (${c['slide']['low']:.0f} to ${c['slide']['high']:.0f})")
    json.dump(dict(slowest_ordinary_min=slow, stop_p999_in=p999, stop_worst_in=worst, stands=s["stands"], machines=s["machines"], stand_cost=c["stand"], slide_cost=c["slide"], state_bill=c["state_bill"], peak_kw=f["peak_kw"], kwh_a_box=f["kwh"], cart_lb=f["cart_lb"], corner_lb=f["far"]), open(os.path.join(HERE, "port_result.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
