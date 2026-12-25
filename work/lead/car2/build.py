"""The car with no engine. A second battery takes the engine's place; the rest is the car engineer's car, untouched.

Run: python3 work/lead/car2/build.py          (about a minute, needs numpy)
It loads the car engineer's one shared part list (work/car-engineer/car.py), swaps the parts below, and runs that
engineer's own weight, frame, ride, brake, drawing and 3D scripts on the new car. Everything is written beside this
file. Nothing in work/car-engineer changes. The first test cars, on track with no power strips, keep the engine car.
"""
import contextlib, io, json, math, os, re, sys, types
MY = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(MY, "..", "..", ".."); CAR = os.path.join(ROOT, "work", "car-engineer")
J = lambda who: json.load(open(os.path.join(ROOT, "work", who, "numbers.json"), encoding="utf-8"))
PACK_LB, LOCK_LB = J("power-engineer")["battery_lb"]["value"], J("lock-engineer")["lock_lb_per_end"]["value"]
OUT = ("Engine,", "Exhaust", "Air filter", "Generator", "Fuel tank", "Drip pan", "Heat shield")   # what goes
WALL_LB = 60 + 25                                               # fire wall between the packs, and two vent ducts that let hot gas out at the sides (guess)
PACK_KWH, PACK_KW, ONBOARD = 60, 250, 5                          # one pack: work/power-engineer/numbers.json


def my_open(p, mode="r", *a, **k):                              # their scripts write beside themselves; send that here instead
    return open(os.path.join(MY, os.path.basename(p)) if "w" in mode else p, mode, *a, **k)


def load(name, main=False, fix=lambda s: s):
    m = types.ModuleType("__main__" if main else name); m.__file__ = os.path.join(CAR, name + ".py"); m.open = my_open
    if not main: sys.modules[name] = m
    exec(compile(fix(open(m.__file__, encoding="utf-8").read()), m.__file__, "exec"), m.__dict__)
    return m


def swap(car):
    P, bx = car.PARTS, car.bx
    gone = [p for p in P if p["name"].startswith(OUT)]; assert len(gone) == len(OUT), [p["name"] for p in gone]
    P[:] = [p for p in P if p not in gone and not p["name"].startswith("Allowance")]
    for p in P:
        if p["name"].startswith("Battery, 60"): p.update(name="Battery 1, 60 kWh, fast-charge kind", lb=PACK_LB, total=PACK_LB)
        if p["name"].startswith("End locks"): p.update(lb=LOCK_LB, total=2 * LOCK_LB)
        if p["name"].startswith("Backup battery"):              # was under the exhaust pipe; now beside the second computer
            p["shapes"][0] = bx("Backup battery", "computers", "#4b4f8f", (4, 20), (-46.5, -34.5), (28.4, 37.4)); p["at"] = p["shapes"][0]["at"]
        if p["name"].startswith("Cooling pack"): p["name"] = "Cooling pack: radiator, fans and battery heater"
    car.part("Battery 2, 60 kWh, fast-charge kind, where the engine was", PACK_LB, "other",
             [bx("Battery 2", "battery-2", "#3d6fb0", (-24, 24), (-31.5, 46.5), (13, 27)), bx("Battery 2 lid", "battery-2", "#6f97cc", (-24.6, 24.6), (-32.1, 47.1), (27, 27.9))], src="work/power-engineer/numbers.json")
    car.part("Battery fire wall and vent ducts", WALL_LB, "guess",
             [bx("Fire wall", "battery-2", "#c2c7ca", (-27, 27), (-41.5, -40.5), (13, 28)), bx("Vent duct", "battery-2", "#59626a", (24.6, 33), (-2, 4), (18, 24)), bx("Vent duct", "battery-2", "#59626a", (-33, -24.6), (-92, -86), (18, 24))])
    sub = sum(p["total"] for p in P)
    car.part("Allowance: wiring, pipes, welds, bolts, paint and coolant, 8%", .08 * sub, "guess", [], at=[0, 0, sum(p["total"] * p["at"][2] for p in P) / sub])
    return sum(p["total"] for p in gone)


car = load("car"); old = car.totals(); old_build = car.build; went = [0]
def build():
    old_build(); went[0] = swap(car); return car.PARTS
if "--old" not in sys.argv: car.build = build; car.build()

if __name__ == "__main__":
    t = car.totals(); fails = []; said = {}
    draw_words = lambda s: (s.replace('(105, 626, "Engine", 20, 32)', '(105, 626, "Battery 2", 8, 27)').replace('(180, 850, "Engine sits 6 5/8 in up", 20, 9)', '(180, 850, "Underside 6 5/8 in up", 20, 9)')
                            .replace('"Battery, 60 kWh", -92, 24)', '"Battery 1", -92, 24)').replace('(660, 940, "Fuel tank", -33, 18)', '(660, 940, "Fire wall", -41, 26)').replace('(810, 940, "Generator", -6, 26)', '(810, 940, "Battery 2", 8, 26)'))
    tags = lambda s: (s.replace('("Diesel engine, 142 hp", [0, 21, 42]), ("Generator", [0, -5, 33]), ("Battery, 60 kWh", [0, -89, 32]), ("Fuel tank, 50 gal", [0, -33, 25])',
                                '("Battery 1, 60 kWh", [0, -89, 32]), ("Battery 2, 60 kWh", [0, 8, 32]), ("Fire wall", [0, -41, 32])'))
    light = lambda s: s.replace("car_lb=38000.0", "car_lb=38000.0")   # ride keeps the heavy 38,000 lb car, the harder case
    for name, fix in (("weigh", None), ("frame", None), ("ride_model", light), ("ride", None), ("brakes", None), ("draw", draw_words), ("model3d", tags)):
        load(name, fix=fix or (lambda s: s))
        if name == "ride_model": continue
        b = io.StringIO()
        try:
            with contextlib.redirect_stdout(b): load(name, main=True, fix=fix or (lambda s: s))
        except SystemExit: pass
        said[name] = b.getvalue(); fails += [f"{name}: {ln.strip()}" for ln in b.getvalue().splitlines() if ln.strip().startswith("FAIL")]
    print("THE CAR WITH NO ENGINE")
    print(f"  taken out: {went[0]:,.0f} lb of engine, exhaust, filter, generator, fuel tank, pan and shield. Put in: a second {PACK_KWH} kWh battery, {PACK_LB:,} lb, and {WALL_LB} lb of fire wall and vents")
    print(f"  empty car {t['lb']:,.0f} lb ({t['lb'] * .95:,.0f} to {t['lb'] * 1.12:,.0f}), center of gravity {t['cg'][2]:.1f} in up, {t['cg'][1]:+.1f} in along")
    fit = car.check()
    for label, ok, got in fit: print(f"  {'PASS' if ok else 'FAIL'}  {label:<88s} {got}")
    m = load("motors"); full = t["lb"] + 67200; tops = {}
    print("HILLS  (3%, full box)")
    for n in (2, 1):
        kw = n * PACK_KW * 0.92 - ONBOARD * m.TO_WHEEL; tops[n] = m.climb_speed(full, .03, 4, kw)
        print(f"  {'both batteries' if n == 2 else 'one battery dead'}: {kw:.0f} kW at the wheels, {tops[n]:.1f} mph held for as long as the charge lasts")
    print(f"  one motor dead, both batteries: {m.climb_speed(full, .03, 3, 2 * PACK_KW * .92 - 4.5):.1f} mph")
    print("THE CAR ENGINEER'S OWN CHECKS ON THE NEW CAR")
    for k, v in said.items(): print(f"  {k:<8s} {v.count('PASS'):3d} pass, {sum(x.startswith(k + ':') for x in fails)} fail")
    for f in fails: print("   ", f[:200])
    if "--old" in sys.argv: sys.exit()
    json.dump(dict(car_lb=round(t["lb"]), low=round(t["lb"] * .95), high=round(t["lb"] * 1.12), cg_in=round(t["cg"][2], 1), taken_out_lb=round(went[0]), hill_mph=tops[2], hill_one_battery_mph=tops[1],
                   fits=all(ok for _, ok, _ in fit), fails=fails), open(os.path.join(MY, "car2.json"), "w"), indent=1)
    open(os.path.join(MY, "checks.txt"), "w", encoding="utf-8").write("\n\n".join(f"===== {k}.py\n{v}" for k, v in said.items()))
