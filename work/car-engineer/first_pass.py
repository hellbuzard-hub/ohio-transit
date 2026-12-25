"""Quick first sums that settle box height, wheel size and wheelbase. Run: python3 work/car-engineer/first_pass.py
The careful versions are in frame.py, ride.py and height.py. This one only picks the starting point."""
E = 29e6                      # psi, steel
BOX, CAR = 67200, 38000       # lb
corner = BOX / 4
print("1. Smaller wheels pull harder. Three motors of 610 lb-ft through 4 to 1:")
for d in (42, 36, 33):
    pull = 3 * 610 * 4 / (d / 24)
    print(f"   {d} in wheel: {pull:,.0f} lb with one motor out (4,955 needed to start on 4%), wheel load per inch {(BOX+CAR)/4/d:,.0f} lb")
print("2. Overhang from axle to box corner, and what it does to the side beam (box full, standing still):")
for ft in (23, 25, 26, 27, 28, 29, 30):
    a, L = 235.93 - ft * 6, ft * 12
    m = corner * a
    k = a * a * (3 * L + 2 * a) / 6 + a * L * L / 8           # corner drop plus middle rise, times P/EI
    end_swing = ((246 / 12) ** 2 - (ft / 2) ** 2) / (2 * 300) * 12
    print(f"   {ft} ft wheelbase: overhang {a:5.1f} in, moment {m/1e6:.2f} million lb-in, corners sag {corner*k/(E*850):.2f} in below the middle (I = 850 in4), "
          f"end swings {end_swing:.1f} in on a 300 ft curve, wheel angle {ft/2/300*1000:.0f} thousandths")
print("3. Height: from the rail up, box empty, new 33 in wheels")
clear, wear, bump, settle = 2.75, 1.0, 1.5, 1.4
pan = clear + wear + bump + settle
print(f"   belly pan can sit at {pan:.2f} in: {clear} legal gap + {wear} wheel wear + {bump} bounce + {settle} settling under a full box")
print(f"   box floor 46 in, less 1 in pad, 1 in heat shield, 1.5 in air: engine top at 42.5, so the engine may be {42.5 - pan - 1:.1f} in tall")
print(f"   bridge: 16 ft - 26 in stone track - 46 - 114 = {192-26-46-114} in to spare")
