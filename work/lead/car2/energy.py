"""Battery wear, and a state-wide blackout, for the car with two batteries and no engine. 10,000 boxes a day.
Run: python3 work/lead/car2/energy.py       (about 40 seconds). Reads the power test's own model in work/lead/power_route."""
import json, os, sys, time
from multiprocessing import Pool
MY = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(MY, "..", "power_route"))
import numpy as np
import common as c, traffic, power_sim as ps

KWH, LIFE, LIFE_YEARS = 120.0, 20000, 10     # full charges: Toshiba, "over 20,000 cycles" and "over 10 years", https://spectrum.ieee.org/lto-battery-lithium-ion-toshiba
SLEEP = 0.3                                    # kW, computers asleep, radio and brakes awake (guess)
load = json.load(open(os.path.join(MY, "..", "ten", "load.json")))


def job(a):
    x = traffic.day(10000, 1)
    return a[0], ps.run(day=a[1], cars=(x, traffic.drag_codes(x)), station_mw=10, grid_mw=50, kwh=a[2])


def worst_ahead(miles, kwh=False):
    """Most energy a full car needs for the next so many miles, anywhere on the line, either way, any hour of the coldest day, alone at 35 mph, kWh out of the battery."""
    P, road = c.P, ps.road; air = ps.Air(ps.COLDEST); best = (0, 0, "")
    kg = (P["box_full_lb"] + P["car_lb"]) * c.LB; v = air.speeds[2]; cap = P["motor_wheel_kw"] * 1000; n = int(miles * 10)
    for h in range(0, 24, 3):
        for d, s in ((0, 1.0), (1, -1.0)):
            f = kg * c.G * (air.roll[h] + road.grade * s) + air.air[2, d, h]
            w = np.minimum(f * v, cap) / 1000
            use = np.where(w > 0, w / P["drive_eff"], w * P["drive_eff"]) + P["onboard_kw"] + P["winter_kw"]
            e = np.where(use > 0, use / P["one_way_eff"], use * P["one_way_eff"]) * (0.1 * c.MI / v) / 3600
            run = np.convolve(e, np.ones(n), "valid"); i = int(run.argmax())
            if run[i] > best[0]: best = (float(run[i]), float(road.mile[i]), "north" if s > 0 else "south")
    return best


if __name__ == "__main__":
    t0 = time.time()
    with Pool(3) as p: r = dict(p.imap_unordered(job, [("mild day", ps.MILD, KWH), ("coldest day", ps.COLDEST, KWH), ("mild day, one battery", ps.MILD, 60.0)]))
    L = load["10000"]; out = {}
    keys = [k for k in L if "mile" in k or "car" in k or "empty" in k]; print("traffic keys:", {k: L[k] for k in keys} if len(keys) < 25 else keys)
    json.dump({k: v for k, v in r.items()}, open(os.path.join(MY, "energy_runs.json"), "w"), indent=1)
    for k, v in r.items(): print(f"  {k:<24s} strips cover {v['strip_share_of_miles']:.0%} of the miles; {v['kwh_per_mile']} kWh a mile from the strips, {v['battery_kwh_per_mile']} of it through the battery; lowest battery {v['lowest_level']:.0%}")
    print("NEXT SO MANY MILES, WORST PLACE, COLDEST DAY, FULL CAR ALONE")
    low = r["coldest day"]["lowest_level"] * KWH
    for mi in (5, 10, 15, 20):
        e, at, way = worst_ahead(mi); print(f"  {mi:2d} miles: {e:5.1f} kWh, from mile {at:.0f} going {way}; the emptiest car holds {low:.0f}, so {low - e:+.0f} left")
    gaps = np.diff(ps.strips()[0]); need, at, way = worst_ahead(float(gaps.max()))
    print(f"STUCK IN A BLACKOUT, COLDEST DAY: emptiest car {low:.0f} kWh, {need:.0f} kept back to reach the next strip ({gaps.max():.1f} miles at most), 5% never used; asleep it uses {c.P['winter_kw'] + SLEEP} kW: it can sit {(low - need - .05 * KWH) / (c.P['winter_kw'] + SLEEP):.0f} hours")
    print(f"{time.time() - t0:.0f} seconds")
