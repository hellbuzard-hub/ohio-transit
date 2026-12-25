"""Water for the mill and the chip plants without touching a lake. Run: python3 work/lead/water.py
Needs come from work/factory-planner/mega_out.json. City supply: Columbus treats 179 million gallons a day,
https://www.columbus.gov/Services/Columbus-Water-Power/About-Columbus-Water-Power/The-Division-of-Water-Reclamation/Wastewater-Treatment-Process (opened by the factory engineer)."""
import json, math
SUPPLY = 179                                                     # million gallons a day, link above
NEED = {"steel mill, Jeffersonville": (9, 15, 24), "chip plants, New Albany": (11, 22, 96)}   # low, likely, high: work/factory-planner/mega.md
HUB = {"Columbus South": 79.8, "steel mill, Jeffersonville": 40.5, "chip plants, New Albany": 114.6}   # route miles, work/lead/power_route/setup.py
SPEED = 5.0                                                      # feet a second in the pipe (guess, a usual design speed)
tot = [sum(v[i] for v in NEED.values()) for i in range(3)]
print(f"need {tot[1]} million gallons a day ({tot[0]} to {tot[2]}) of {SUPPLY}: {tot[1] / SUPPLY:.0%} ({tot[0] / SUPPLY:.0%} to {tot[2] / SUPPLY:.0%})")
miles = 0
for k, v in NEED.items():
    d = abs(HUB[k] - HUB["Columbus South"]); miles += d
    inch = [12 * math.sqrt(4 * q * 1e6 / 7.48052 / 86400 / SPEED / math.pi) for q in v]
    print(f"  {k}: {d:.0f} miles of pipe beside the track, {inch[1]:.0f} in across inside ({inch[0]:.0f} to {inch[2]:.0f})")
print(f"  all pipe: {miles:.0f} miles")
