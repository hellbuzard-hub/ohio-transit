"""How wrong can I be before an engine starts? The hardest January day again, with cars that need more power than planned.

Run: python3 work/power-engineer/margin.py       About a minute. Writes results/margin.json.
"""
import json
import os

import common as c
import power_sim as s
import traffic

if __name__ == "__main__":
    cars = traffic.day(6000, 1); cars = (cars, traffic.drag_codes(cars))
    plan, out = dict(c.P), {}
    cases = [("cars need 10% more push at the wheels", dict(drive_eff=plan["drive_eff"] / 1.1)),
             ("cars need 20% more", dict(drive_eff=plan["drive_eff"] / 1.2)),
             ("cars need 30% more", dict(drive_eff=plan["drive_eff"] / 1.3)),
             ("wind at the car as strong as at 33 ft up, not 80% of it", dict(wind_at_car=1.0)),
             ("old batteries, 48 of 60 kWh left", dict(battery_kwh=48)),
             ("cars come onto I-71 at 50%, not 60%", dict(start=0.50))]
    for name, change in cases:
        c.P.update(plan); c.P.update(change)
        r = s.run(s.WINDIEST, cars=cars)
        out[name] = {k: r[k] for k in ("lowest_level", "engine_starts", "slowed_cars", "mean_mw", "peak_mw")}
        print(f"  {name:58s} lowest battery {r['lowest_level']:4.0%}, {r['engine_starts']} engine starts, {r['mean_mw']} MW average", flush=True)
    json.dump(out, open(os.path.join(c.HERE, "results", "margin.json"), "w"), indent=1)
