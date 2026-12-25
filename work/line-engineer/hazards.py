"""Snow, drainage, noise, deer, crashes and fire: the sums behind question 5.

Run: python3 work/line-engineer/hazards.py        Needs only Python 3. drain() is also used by costs.py for the pipe and inlet counts.
"""
import math

import corridor as c

# ---------- shared facts ----------
CARS_A_DAY = 2409                                      # busiest I-71 leg, both ways, at 6,000 boxes a day: sim/legs_6000.csv (Columbus North to South)
CARS_IN_A_STRING = 7.6                                 # average at 6,000 boxes a day: sim/swarm_result.txt
MPH = 45
STOP_FT = (697, 1066, 1373)                            # wet rail on the flat; slow brake on a 3% hill; leaves on the flat (car-engineer, lead's notes)
VEHICLES_A_DAY, TRUCKS_A_DAY = 61383, 14283            # I-71, mile 19.5 to 234.3, average: ODOT road file, 2025 counts (data/i71_road_C.csv)
BASE = [(a, b, k) for a, b, k, base, _ in c.STRETCHES if base]
MIDDLE_MI = sum(b - a for a, b, k in BASE if "middle" in k)
T = c.TROUGH


def drain(rain_in_hr=6.58, slope=0.005, pipe_in=24, runoff=0.95):
    """Rain on the inside half of each road plus the trough, carried by one pipe down the middle.
    rain: the 10-minute storm that comes once in 50 years at Wilmington, the worst of three towns on the route (NOAA Atlas 14, https://hdsc.nws.noaa.gov/)
    runoff 0.95 and the 0.5% pipe slope are guesses; the pipe sum is the standard Manning formula with n = 0.013"""
    half_road = 18 + 10                                # half of three lanes, plus the inside shoulder, ft
    width = 2 * half_road + T["width_ft"]
    flow_per_ft = runoff * rain_in_hr * width / 43560  # cubic feet a second for each foot of line
    pipe = 0.463 / 0.013 * (pipe_in / 12) ** (8 / 3) * slope ** 0.5
    outlet_ft = pipe / flow_per_ft
    inlet_ft = 300                                     # my design; the water then spreads this far onto the shoulder:
    q = runoff * rain_in_hr * half_road / 43560 * inlet_ft
    spread = (q / (0.56 / 0.016 * 0.04 ** 1.67 * slope ** 0.5)) ** (1 / 2.67)          # gutter formula, shoulder leaning 4%
    return {"width_ft": width, "flow_cfs_per_1000ft": 1000 * flow_per_ft, "pipe_cfs": pipe, "outlet_every_ft": outlet_ft, "outlets_a_mile": 5280 / outlet_ft,
            "inlets_a_mile": 2 * 5280 / inlet_ft, "spread_ft": spread}


def snow(worst_in=9.2, packed=1 / 3):
    """Worst 24 hours in 11 Januaries on the route: 9.2 in at Cincinnati (work/power-engineer/data/weather_jan.csv). Packed to a third by the plow: guess."""
    trough = T["width_ft"] - 2 * T["wall_ft"]
    fell = trough * worst_in / 12 * packed             # sq ft of packed snow across the trough
    free = T["track_spacing_ft"] - 2 * c.CAR["shoe_in"] / 12       # between the two pickup shoes
    room = free * 2.5                                  # piled 2.5 ft high (guess)
    between = 24 * 60 / (CARS_A_DAY / 2 / CARS_IN_A_STRING)      # minutes between strings on one track
    return {"packed_sqft": fell, "room_sqft": room, "worst_days_it_holds": room / fell, "minutes_between_strings": between, "inches_between_strings": worst_in / 24 / 60 * between}


def noise():
    """Federal rail noise formula: level at 50 ft = 82 + 10 log(cars an hour) + 20 log(mph/50) - 35.6. Rail car source 82 dBA; +3 on a hard slab; -5 behind a wall.
    Existing highway noise by distance: Table 5-7 of the same manual. https://libraryarchives.metro.net/DPGTL/usdot/2006-transit-noise-and-vibration-impact-assessment-may.pdf"""
    hour = CARS_A_DAY / 24
    at50 = 82 + 10 * math.log10(hour) + 20 * math.log10(MPH / 50) - 35.6
    slab_wall = at50 + 3 - 5
    house = 150                                        # ft from the middle of I-71 to a house by the fence (guess), so 50 to 100 ft from the road: 70 dBA by day, 60 at night in the table
    line = slab_wall - 15 * math.log10(house / 50)
    add = lambda road: 10 * math.log10(10 ** (road / 10) + 10 ** (line / 10)) - road
    reach = lambda level, src: 50 * 10 ** ((src - level) / 15)
    return {"cars_an_hour": hour, "at_50ft": at50, "middle_at_50ft": slab_wall, "at_house": line, "added_by_day": add(70), "added_at_night": add(60), "farm_55_ft": reach(55, at50), "farm_55_with_bank_ft": reach(55, at50 - 5)}


def crash():
    """Real hits on a middle barrier in Ohio: 354 in three years on 14.5 miles of I-75 with a 60 ft middle and 92,000 vehicles a day, 22% of them trucks.
    https://aii.transportation.org:443/Documents/Ohio3YearEvaluationofBrifen(12-2005).pdf   Its crash list names a vehicle 236 times; 2 of them are trucks.
    Steel cable stopped 85.9% of heavy trucks (2,209 Ohio crashes, University of Dayton,
    https://udayton.edu/news/articles/transportation_engineering_lab_study_shows_ohio_freeway_median_cable_barriers_stop_vehicles_from_crashing_into_oncoming_traffic.php).
    A 54 in concrete wall held a 79,000 lb truck at 50 mph and 15 degrees (Texas A&M, https://library.ctr.utexas.edu/hostedPDFs/tti/0-6948-PSR.pdf). Ours is 57 in."""
    here = 354 / 3 / 14.5 * VEHICLES_A_DAY / 92000
    hits = here * MIDDLE_MI
    out = {"hits_a_mile_year": here, "hits_a_year": hits}
    # closer: our wall stands nearer the lanes than the cable did (guess); heavy: share of hits by heavy trucks (1 or 2 of 236 on the list; high is a guess);
    # over: share of those that get over or through a tall concrete wall (guess); string: cars in a string; stop: ft to stop
    for name, closer, heavy, over, string, stop in (("low", 1, 1 / 236, .01, 10, STOP_FT[0]), ("likely", 1.5, 2 / 236, .03, CARS_IN_A_STRING, STOP_FT[1]), ("high", 2, .05, .05, 3, STOP_FT[2])):
        trucks = hits * closer * heavy
        in_trough = trucks * over
        apart = MPH * 5280 / (CARS_A_DAY / 2 / 24 / string)              # ft between the strings on one track
        caught = min(1, 2 * (stop + string * 43.67) / apart)            # chance that a string on either track is already too close to stop
        out[name] = {"heavy_hits": trucks, "in_trough": in_trough, "caught": caught, "years_between": 1 / (in_trough * caught)}
    return out


def derailed():
    """Can the same wall hold one of our own cars? Same sideways energy as the Texas test, against the sharpest angle a car can reach in 4 ft of room."""
    test = 79000 * (50 * math.sin(math.radians(15))) ** 2
    holds = math.degrees(math.asin(math.sqrt(test / 105200) / MPH))
    room = T["track_to_wall_ft"] - c.CAR["half_width_in"] / 12
    reach = math.degrees(math.asin(room / (28 + (43.67 - 28) / 2)))
    return {"wall_holds_deg": holds, "car_can_reach_deg": reach}


def fire():
    """Gates every quarter mile on each side. A pumper parks on the highway's inside shoulder, or on the service road in farmland."""
    gate = 1320
    return {"gate_every_ft": gate, "farthest_walk_ft": gate / 2, "hose_on_a_pumper_ft": 1200}


if __name__ == "__main__":
    d, s, n, k, f, x = drain(), snow(), noise(), crash(), fire(), derailed()
    print(f"DRAIN  {d['width_ft']:.0f} ft of pavement drains to the middle: {d['flow_cfs_per_1000ft']:.1f} cubic ft a second per 1,000 ft in a 50-year storm. A 24 in pipe carries {d['pipe_cfs']:.1f}, "
          f"so an outlet every {d['outlet_every_ft']:,.0f} ft ({d['outlets_a_mile']:.1f} a mile) and {d['inlets_a_mile']:.0f} inlets a mile; water spreads {d['spread_ft']:.1f} ft onto the shoulder")
    print(f"SNOW   the worst day packs to {s['packed_sqft']:.1f} sq ft across the trough; the strip between the tracks holds {s['room_sqft']:.0f}, or {s['worst_days_it_holds']:.1f} such days. "
          f"A string passes each spot about every {s['minutes_between_strings']:.0f} minutes, so {s['inches_between_strings']:.2f} in falls between strings")
    print(f"NOISE  {n['cars_an_hour']:.0f} cars an hour: {n['at_50ft']:.0f} dBA at 50 ft in farmland, {n['middle_at_50ft']:.0f} in the middle of I-71. At a house 150 ft from the middle the line makes {n['at_house']:.0f} dBA: "
          f"it adds {n['added_by_day']:.1f} dB to the highway by day and {n['added_at_night']:.1f} at night. In farmland 55 dBA reaches {n['farm_55_ft']:.0f} ft, {n['farm_55_with_bank_ft']:.0f} ft behind a bank")
    print(f"CRASH  {k['hits_a_mile_year']:.1f} wall hits a mile a year, {k['hits_a_year']:.0f} a year on {MIDDLE_MI:.0f} miles of trough, if hit as often as Ohio's I-75 cable was")
    for q in ("low", "likely", "high"):
        v = k[q]
        print(f"       {q:6}: {v['heavy_hits']:5.1f} heavy trucks a year, {v['in_trough']:.3f} get in, {v['caught']:.0%} chance a string is too close to stop: one collision in {v['years_between']:,.0f} years")
    print(f"       a car of ours that jumps the track meets the wall at {x['car_can_reach_deg']:.1f} degrees at most; the wall is good to {x['wall_holds_deg']:.1f} at 45 mph")
    print(f"DEER   wall {T['wall_tall_in']} in plus a 4 ft screen stands {(T['wall_tall_in'] + 48) / 12:.1f} ft above the road. Tall fence and underpasses cut deer crashes about 70% on Ohio's Nelsonville Bypass; "
          "the state has about 20,000 a year (https://spectrumnews1.com/oh/columbus/news/2026/11/26/odot-deer-crash-prevention-)")
    print(f"FIRE   gate every {f['gate_every_ft']:,} ft on each side: nobody is more than {f['farthest_walk_ft']:.0f} ft from one; a pumper carries about {f['hose_on_a_pumper_ft']:,} ft of hose (guess)")
