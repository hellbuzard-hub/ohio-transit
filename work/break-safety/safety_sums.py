"""break-safety: the sums behind report.md. Run: python3 work/break-safety/safety_sums.py   (needs only Python 3)"""
import math

BOXES, LINE_MI, EMPTY, STRING = 10_000, 135.1, .082, 5.429          # a day, miles a trip, share run empty, cars a string: work/lead/ten/load.json
LEG_ONE_WAY = 1945                                                  # cars a day each way, busiest leg, same file
ROAD_MI = 121.7                                                     # truck miles a trip replaces, same file
PITCH, MPH = 43.67, 45                                              # ft a car takes in a string; cruise
STOP = {"flat, wet": 697, "3% down, one slow brake": 1066, "planned (rules.md), flat": 1752}   # ft
car_miles = BOXES * LINE_MI / (1 - EMPTY) * 365
string_miles = car_miles / STRING
print(f"TRAVEL  {car_miles/1e6:.0f} million car miles a year, {string_miles/1e6:.0f} million string miles")

print("\n1 FIRE")
truck_fire = 6917 / 223                                             # truck fires a year / billion truck miles, 2003-08: https://rosap.ntl.bts.gov/view/dot/9671/dot_9671_DS1.pdf table 2
for name, share in (("low", .1), ("likely", .3), ("high", 1)):      # guess: our car burns this often against a truck (no engine, fuel or tires; big batteries)
    n = truck_fire * share * car_miles / 1e9
    print(f"  {name:6} {n:5.1f} fires a year, one every {365/n:4.0f} days; {n*160.5/227:.1f} of them beside I-71 lanes")
# Hydrogen fluoride, a poison gas: 20 to 200 mg per Wh, https://pmc.ncbi.nlm.nih.gov/articles/PMC5577247/ (titanate not tested, so this range is a stand-in)
# Danger level 30 ppm = 0.025 g/m3, same paper. Plain ground-level plume, class D air, 2 m/s wind: NO lift from the heat, so it reads far too long for a hot fire.
def reach(kwh, mg, minutes, u=2, limit=.025):
    q, x = kwh * 1000 * mg / 1000 / (minutes * 60), 1.
    while q / (math.pi * u * .08 * x / math.sqrt(1 + .0001 * x) * .06 * x / math.sqrt(1 + .0015 * x)) > limit: x += 1
    return x * 3.281
for name, k, mg, m in (("low", 60, 20, 60), ("likely", 60, 60, 45), ("high", 120, 200, 30)):    # kWh burnt, mg/Wh, minutes: likely and minutes are guesses
    print(f"  {name:6} {k*mg/1000:5.1f} kg of hydrogen fluoride; danger level out to {reach(k,mg,m):5.0f} ft with no lift. Nearest lane is about 25 ft from the track (guess); six lanes end about 100 ft out")
VEH = 61383                                                         # vehicles a day, I-71 average: work/line-engineer/hazards.py
for h, what in ((14.5, "Tesla Semi, I-80, 2024 (NTSB HWY24FH015: 14 and 15 h)"), (40, "about 40 h, Baker, I-15 (guess at the Friday start; it reopened Sunday 3 a.m., Caltrans)")):
    print(f"  I-71 shut {h} h = {VEH*h/24:,.0f} vehicles sent elsewhere   [{what}]")
print(f"  1/3 mile zone (ERG guide 147) covers {2*1640/5280:.2f} miles of both tracks and of I-71")

print("\n2 BATTERIES AS FREIGHT")
box = 40000 / 2.2046 * 160 / 1e6                                    # MWh: 40,000 lb of packs (guess) at 160 Wh/kg (guess)
print(f"  one box holds {box:.1f} MWh, {box*1000/120:.0f} times the car's own batteries, and {40000/5900:.0f} times the 5,900 lb load that cleared a mile in Columbus")

print("\n4 THINGS ON THE TRACK")
SEE = 656                                                           # ft: laser scanner, 200 m on a dark target, https://ouster.com/products/hardware/os2-lidar-sensor
for k, v in STOP.items():
    left = max(0, 1 - SEE / v); print(f"  {k:28} stop {v} ft, sees {SEE} ft: hits at {MPH*math.sqrt(left):.0f} mph")
R = 2524; print(f"  tightest curve {R} ft: a low object behind the inside wall shows at {math.sqrt(8*R*8):.0f} ft")
apart = MPH * 5280 / (LEG_ONE_WAY / 24 / STRING)
for name, trucks, over, stop in (("low", 3.59, .01, 697), ("likely", 10.77, .03, 1066), ("high", 84.8, .05, 1373)):       # trucks hitting the wall a year and share getting in: hazards.py, unchanged
    into = trucks * over; caught = min(1, 2 * (stop + STRING * PITCH) / apart)
    print(f"  {name:6} a truck gets in every {1/into:5.1f} years. With the wall alarm wired to the strings, {caught:.0%} are hit: once in {1/(into*caught):6.1f} years")
print(f"  alarm on the 66.5 farmland miles: ${66.5*2*5280*10/1e6:.1f} million at the line engineer's $10 a ft (guess; $5 to $20)")

print("\n5 PEOPLE ON THE TRACK, AGAINST LIVES SAVED")
us = 794 / 500e6                                                    # 794 deaths 2025, https://oli.org/track-statistics/trespassing-casualties-state ; 500 million U.S. train miles a year (guess, high-end railroads' order of size)
saved = BOXES * ROAD_MI * 365 * 5340 / 330e9                         # 5,340 deaths 2024 (IIHS); 330 billion truck miles 2023 (NHTSA, seen in a search result, not opened)
print(f"  truck miles taken off the road: {BOXES*ROAD_MI*365/1e6:.0f} million a year, about {saved:.1f} deaths a year at the U.S. rate")
print(f"  an unfenced line with our string miles, at the U.S. rate: {us*string_miles:.0f} deaths a year. To come out ahead, the fence must stop {1-saved/(us*string_miles):.0%} of them")

print(f"  strings moving at once, on average: {string_miles/8760/MPH:.0f}. One bad update or a jammer reaches them all")

print("\n6 FIREFIGHTERS AND 1,500 VOLTS")
print("  Metro, Washington 2015: 44 minutes from breaker trip to power off (CBS). Any one strip can be shut with no loss: 97 failure runs pass with two neighbors dead")

print("\n7 A LONG BLOCK")
for h in (2, 14.5, 40):
    n = LEG_ONE_WAY / 24 * h; print(f"  {h:4} h with one track shut and no way round: {n:5.0f} cars held each way, {n*PITCH/5280:4.1f} miles nose to tail")
print(f"  one track, turn about, 33 s apart on the flat: {3600/33*STRING:.0f} cars an hour in all against {2*LEG_ONE_WAY/24:.0f} needed on an average hour, so crossovers clear it unless the fire shuts both tracks")
