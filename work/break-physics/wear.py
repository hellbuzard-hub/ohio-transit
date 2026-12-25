"""Wheel wear a year on our curves, by the energy rubbed away (T-gamma). Run: python3 work/break-physics/wear.py   (seconds; run curves.py first)
Wear law: Pearce and Sherratt's three bands, as listed in a second-hand source found by search, original not opened. Take the answer as good to a factor of 3 (guess)."""
import json, os, numpy as np
from curves import model, rm, H
D = 838.0; R = np.array(json.load(open(os.path.join(H, "radii.json")))["radii"], float)
law = lambda T: np.where(T < 100, .25 * T / D, np.where(T < 200, 25 / D, (1.19 * T - 154) / D))    # mm2 lost per km
MI_YR = 101000.0                 # lead's note
TRIPS = MI_YR / 135.1; PORT_FT = 500.0    # ft of 300 ft curve per port call: guess
BUDGET = 250.0                   # mm2 of flange that can go before the wheel must be recut: 10 mm off a 25 mm face, guess
m = model("full box"); Q = m.q0
def T_gamma(ft, mu, steer):
    ang = 14 / ft * (1 - steer); f22 = m.creep(Q)[1]
    u = min(1.0, f22 * ang / (3 * mu * Q)); F = mu * Q * (1 - (1 - u) ** 3)
    return F * 4.448 * ang
for mu, tag in ((.45, "dry"), (.15, "greased curve")):
    main = sum(float(law(np.array(T_gamma(r, mu, min(1, .74 * r / 2524) if r > 2524 else .74)))) for r in R) / len(R) * MI_YR * 1.609
    t300 = T_gamma(300, mu, 0); port = float(law(np.array(t300))) * TRIPS * PORT_FT / 5280 * 1.609
    port6 = float(law(np.array(T_gamma(600, mu, 0)))) * TRIPS * PORT_FT * 2 / 5280 * 1.609
    print(f"{tag:14s} main line {main:6.0f} mm2 a year; 300 ft port curves (T-gamma {t300:,.0f} N, {TRIPS * PORT_FT / 5280:.0f} mi a year) {port:6.0f}; the same turn at 600 ft {port6:5.0f}. Leading wheels last {BUDGET / (main + port):.1f} years")
print("\nGREASE AND CLIMBING ON A 300 FT CURVE, 3 mph, class 2 track, L/V on the leading outer wheel")
for mu in (.5, .4, .3, .2):
    print(f"  grip {mu}: " + ", ".join(f"{b} {model(b).curve(300, 3, rm.TRACK[2]['twist'], 57.75, None, mu)[0]:.2f}" for b in rm.BOXES) + f"   (climbs at {rm.nadal(mu):.2f} by Nadal, 1.0 is the rule)")
