"""Off-center box, a car stopped on a banked curve, a settled slab end, wind. Run: python3 work/break-physics/loads.py  (seconds)"""
from curves import model, rm
E0, G = rm.E0, rm.G
print("FULL BOX OFF CENTER, class 4 twist, lightest wheel keeps (needs 10%):")
for off in (0, 4, 8, 12):
    m = model("full box"); f = 67200 * off / 1e5          # a small side force 100,000 in up = the same turning effect
    row = []
    for bank in (0.0, 3.2, 6.0):                          # in of banking under a car standing still, leaning the same way as the load
        q = m.statics(twist_in=1.75, side=[(f, 1e5)], acc_g=bank / (2 * E0)); row.append("falls" if q is None else f"{q.min() / m.q0:.0%}")
    print(f"  {off:2d} in: level {row[0]}, standing on 3.2 in of banking {row[1]}, 6 in {row[2]}")
print("SETTLED SLAB END at a bridge, one dip, 45 and 50 mph, lightest wheel keeps:")
for wave in (15.0, 20.0, 31.0):
    out = []
    for d in (1.0, 2.0, 3.0):
        lows = []
        for b in rm.BOXES:
            m = model(b); r = m.run([dict(kind="dip", mph=v, dip=d, wave_ft=wave, n=1) for v in (45, 50)]); lows.append(min(x[0] for x in r))
        out.append(f"{d:.0f} in: " + "/".join(f"{x:.0%}" for x in lows))
    print(f"  {wave:.0f} ft long (full/empty box/no box)  " + "; ".join(out))
print("CAR WEIGHT, if the guessed 18% is wrong. Empty box, wind at 45 mph in the curve leaving 10%; parked tipping:")
for lb in (28600, 31445, 35218):
    m = model("empty box", car_lb=float(lb)); print(f"  {lb:,} lb: {m.wind_limit(.10, 45, 3 / (2 * E0)):.0f} and {m.wind_limit(0, 0, 0):.0f} mph")
