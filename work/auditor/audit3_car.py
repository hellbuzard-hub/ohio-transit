"""Auditor's own energy and time sum for the loaded car on the Newark line, stepping every 100 ft (sea.py steps every quarter mile).
Uses only the line's heights as sea.py built them (its output, the thing being tested), and the car's own numbers from spec/numbers.json.
Run: python3 work/auditor/audit3_car.py    Needs a run of sea.py's grade line, taken read-only through its functions; writes nothing."""
import importlib.util, json, math, os, sys
import numpy as np
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); N = json.load(open(os.path.join(W, "..", "spec", "numbers.json"), encoding="utf-8"))
sp = importlib.util.spec_from_file_location("sea_ro", os.path.join(W, "sea-line", "sea.py")); sea = importlib.util.module_from_spec(sp); sp.loader.exec_module(sea)
R = sea.load("nj_i70_i76_i78"); z = sea.grade_line(R); s = R["s"] * 5280
kg = (N["car_lb"]["value"] + N["box_full_lb"]["value"]) * .45359; cda = N["cda_m2"]["value"]; crr = N["rolling"]["value"]; kw = 4 * N["motor_hp"]["value"] * .7457
print(f"loaded car {kg:,.0f} kg, drag area {cda} m2, rolling {crr}, motors {kw:.0f} kW, battery {N['battery_kwh']['value']} kWh, battery power {N['battery_kw']['value']} kW (sheet)")
f45 = kg * 9.81 * (crr * math.cos(math.atan(.03)) + math.sin(math.atan(.03))) + .5 * 1.225 * cda * (45 * .44704) ** 2; print(f"3% climb at 45 mph needs {f45 * 45 * .44704 / 1000:.0f} kW at the wheels, {f45 * 45 * .44704 / 1000 / .9 + 5:.0f} kW from batteries and strips together")
for way in (1, -1):
    hs = np.interp(np.arange(0, s[-1], 100), s, z) * .3048; hs = hs if way == 1 else hs[::-1]; soc, low, t, grid = 90.0, 90.0, 0.0, 0.0; full = float(N["battery_kwh"]["value"])
    for k in range(len(hs) - 1):
        g = (hs[k + 1] - hs[k]) / 30.48; v = (39 if g < -.02 else 45) * .44704; F = kg * 9.81 * (crr + g) + .5 * 1.225 * cda * v * v; Pw = F * v / 1000; dt = 30.48 / v / 3600
        draw = Pw / .90 + 5 if Pw > 0 else 5 - min(-Pw * .85, 240); on = (k * 100 / 5280) % 5.25 < 2
        if on: give = min(250, max(0, draw) + min(200, max(0, (full * .98 - soc) / dt))); grid += give * dt; draw -= give
        soc += -draw * dt * .95 if draw < 0 else -draw * dt / .96; soc = min(soc, full * .98); low = min(low, soc); t += dt
    print(f"{'east' if way == 1 else 'west'}: {t:.2f} hours, {grid / .96 / (s[-1] / 5280):.2f} kWh a mile from the grid, battery never below {low / full:.0%}")
