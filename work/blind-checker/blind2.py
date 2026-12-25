#!/usr/bin/env python3
"""Blind check of the Ohio Swarm Line: all 28 questions, from blind_inputs.json alone.

Reads   blind_inputs.json (nothing else of the project).
Writes  answers.json      (run with --save; refuses to overwrite a frozen file).
Every value that is NOT in blind_inputs.json sits in OWN below, with a low, likely, high
and a link or the word "guess".
"""
import hashlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = json.load(open(os.path.join(HERE, "blind_inputs.json"), encoding="utf-8"))
DES, PRI = RAW["design"], {r["number"]: r for r in RAW["prices"]}


def d3(k):
    x = DES[k]
    return (x.get("low", x["value"]), x["value"], x.get("high", x["value"]))


def p3(k):
    r = PRI[k]
    return (float(r["low"]), float(r["likely"]), float(r["high"]))


def V(k):
    return DES[k]["value"]


# ---------------------------------------------------------------- my own added values
OWN = {
    # name: (low, likely, high, unit, source)
    "contact_in": (59.0, 59.5, 60.0, "in between the two wheel contact points",
                   "guess: standard 56.5 in track plus about one rail head"),
    "side_coef": (1.0, 1.2, 1.6, "side force coefficient of a long box",
                  "guess; side force is highest at 70-90 degrees of yaw, "
                  "https://me.buet.ac.bd/public/old/icme/icme2007/Proceedings/PDF/ICME07-FL-16.pdf"),
    "box_len_ft": (40.0, 40.0, 40.0, "ft", "a 40 ft box"),
    "deck_side_ft2": (40.0, 65.0, 90.0, "sq ft of car side in the wind, middle at 33 in", "guess"),
    "gear_eff": (0.95, 0.97, 0.98, "motor shaft to wheel", "guess"),
    "mix_full": (0.35, 0.50, 0.65, "share of boxes that are full", "guess: a full box out, an empty box back"),
    "batt_eff": (0.88, 0.92, 0.95, "battery, in and out again",
                 "https://www.energy-storage.news/beyond-314ah-a-comparison-of-large-format-lfp-battery-cells-for-bess/ "
                 "gives 90-95%; a little less at this fast charge is a guess"),
    "grid_eff": (0.92, 0.95, 0.97, "meter to strip", "guess"),
    "stops": (1.0, 2.0, 4.0, "slow-downs a trip to join and split", "guess"),
    "fill_min": (5.0, 10.0, 20.0, "min a car waits at a port for its string", "inputs: strings leave about every 10 min; range guess"),
    "box_wait_min": (0.0, 60.0, 120.0, "min a box may wait for a car in the rush", "guess: half of the 2 h it sits on the stand"),
    "shop": (0.06, 0.10, 0.15, "share of cars in the shop", "inputs, guess; range guess"),
    "rush": (1.6, 2.5, 2.5, "busiest hour over average hour", "inputs; low is a guess for the whole state"),
    "stand_h": (1.0, 2.0, 4.0, "h a box sits on a stand", "inputs"),
    "stand_life": (15.0, 25.0, 40.0, "years a stand lasts", "guess"),
    "loop_scale": (0.45, 1.0, 1.0, "loop power price a mile over I-71's",
                   "1.0 = by the mile, since strips and stations come every few miles whatever the traffic; "
                   "0.45 = by traffic, (0.47/443)/(0.53/227)"),
}
o = {k: v[1] for k, v in OWN.items()}

G, KWH, HPK, MPH = 32.174, 2_655_224.0, 0.745700, 5280 / 3600   # ft/s2, ft-lb in a kWh, kW in a hp, ft/s in a mph
LBF = 4.448222
WF = V("box_full_lb") + V("car_lb")
WE = V("box_empty_lb") + V("car_lb")
A = {}   # answers


def put(q, name, value, unit, low=None, high=None, how=""):
    A[q] = {"what": name, "value": value, "unit": unit, "low": low, "high": high, "how": how}


def crf(rate, years):
    """Yearly payment on each dollar borrowed."""
    return rate / (1 - (1 + rate) ** (-years))


def air_lb(mph, factor=1.0, rho=1.225):
    ms = mph * 0.44704
    return 0.5 * rho * V("cda_m2") * factor * ms ** 2 / LBF


def climb_mph(weight, grade, wheel_hp, factor=1.0, cars=1):
    lo, hi = 0.5, 150.0
    for _ in range(80):
        m = (lo + hi) / 2
        need = (weight * (grade + V("rolling")) + cars * air_lb(m, factor)) * m / 375
        lo, hi = (m, hi) if need < wheel_hp else (lo, m)
    return lo


# ================================================================= THE CAR
put("1", "loaded weight", WF, "lb", V("box_full_lb") + d3("car_lb")[0], V("box_full_lb") + d3("car_lb")[2], "box + car")

motor_wheel = 4 * V("motor_hp") * o["gear_eff"]


def pack_wheel(n):   # each pack gives battery_kw; computers and pumps take onboard_kw first
    return (n * V("battery_kw") - V("onboard_kw")) * V("engine_to_wheel") / HPK


two_raw = climb_mph(WF, .03, min(motor_wheel, pack_wheel(2)))
one_raw = climb_mph(WF, .03, min(motor_wheel, pack_wheel(1)))
hvy = V("box_full_lb") + d3("car_lb")[2]
put("2a", "up 3%, full, both packs", min(two_raw, V("cruise_mph")), "mph",
    min(climb_mph(hvy, .032, min(4 * 127 * .95, pack_wheel(2))), 45), 45,
    f"motors limit it, {motor_wheel:.0f} hp at the wheels; could do {two_raw:.1f}, held to 45")
put("2b", "up 3%, full, one pack", one_raw, "mph", climb_mph(hvy, .032, pack_wheel(1)), climb_mph(WF, .03, pack_wheel(1), .604),
    f"pack limits it, {pack_wheel(1):.0f} hp at the wheels")

v0 = 45 * MPH
b = V("brake_g")
flat = v0 * .3 + v0 ** 2 / (2 * b * G)


def down(v, delay=1.5, grade=.03, bg=b):
    """During the delay the car still gains speed, then brakes against the hill."""
    a = (grade - V("rolling")) * G
    v1 = v + a * delay
    return v * delay + .5 * a * delay ** 2 + v1 ** 2 / (2 * (bg - grade) * G)


put("3a", "stop from 45, flat, 0.3 s", flat, "ft", v0 * .3 + v0 ** 2 / (2 * .12 * G), v0 * .3 + v0 ** 2 / (2 * .08 * G), "v*t + v^2/2a; range is grip 0.12 to 0.08 g (guess)")
put("3b", "stop from 45, down 3%, 1.5 s", down(v0), "ft", down(v0, bg=.12), down(v0, bg=.08), "brakes less the hill; it speeds up during the delay")
lo, hi = 1., v0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if down(m) < 750 else (lo, m)
put("3c", "speed that stops in 750 ft down 3%, 1.5 s", lo / MPH, "mph", None, None, "same sum turned round")


def cg(car, h):
    return (V("box_full_lb") * (V("box_floor_in") + V("box_height_in") / 2) + car * h) / (V("box_full_lb") + car)


put("4", "balance point, loaded", cg(V("car_lb"), V("car_cg_in")), "in above rail", cg(35262, 23), cg(29909, 26), "weights times heights")


def tip(coef, contact, deck, w=WE):
    hold = w * contact / 2
    push = .00256 * coef * (o["box_len_ft"] * V("box_height_in") / 12 * (V("box_floor_in") + V("box_height_in") / 2) + deck * 33)
    return math.sqrt(hold / push)


put("5", "side wind that tips it, empty box, parked", tip(1.2, 59.5, 65), "mph", tip(1.6, 59, 90, 29909 + 8800), tip(1.0, 60, 40, 35262 + 8800),
    "0.00256 v^2 x 1.2 on 380 sq ft of box at 103 in, against half the wheel spacing")
top = V("box_floor_in") + V("box_height_in")
put("6a", "box top above rail", top / 12, "ft", how="46 + 114 in")
put("6b", "box top above ground, slab track", (top + V("rail_to_ground_in")) / 12, "ft", how="plus 7 in of rail")
put("6c", "room under the lowest bridge", V("bridge_clear_ft") * 12 - top - V("rail_to_ground_in"), "in", how="bridge height taken as measured from the ground")
need = WF * (.04 + V("rolling"))
one_wheel = V("motor_peak_lbft") * V("gear") / (V("wheel_in") / 24) * o["gear_eff"]
put("7a", "pull to start on 4%", need, "lb", WF * .042, WF * .045, "weight x (hill + rolling); high has cold bearings, 0.005 (guess)")
put("7b", "pull, four motors", 4 * one_wheel, "lb", b * WF, 4 * one_wheel / o["gear_eff"], "low is the wet-rail grip limit, 0.1 of the weight")
put("7c", "pull, three motors", 3 * one_wheel, "lb", b * WF * .75, 3 * one_wheel / o["gear_eff"], "low is the wet-rail grip limit on three wheels")

# ================================================================= STRINGS AND LOCK
sd = V("swarm_drag")
v_s = min(climb_mph(10 * WF, .03, 7 * motor_wheel, sd, 10), 45)
pull = 3 * (WF * (.03 + V("rolling")) + air_lb(v_s, sd))
put("8", "pull through the lock, 7 haul 3 dead up 3%", pull, "lb", 3 * WF * .032, 3 * hvy * .033 + 3 * air_lb(45), f"three dead cars' hill, rolling and air at {v_s:.0f} mph")


def bump(mph, stroke_ft, eff=.5):
    """Two equal free cars: energy to soak up is half of (m/2)v^2; a plain spring gives F = E/(0.5 x)."""
    return .5 * (WF / G / 2) * (mph * MPH) ** 2 / (eff * stroke_ft)


x = 2 * V("bumper_stroke_in") / 12
f1 = bump(1, x)
put("9a", "push at 1 mph", f1, "lb", bump(1, x, .8), bump(1, x, .4), "both springs used up, 6 in in all")
put("9b", "push at 0.6 mph", f1 * .6, "lb", bump(.6, x), .65 * bump(1, x, .4), "same springs, so push goes with speed; under 50,000 lb both times")
gap = d3("switch_gap_s")
put("10a", "longest string", V("string_cars") * V("length_ft"), "ft", how="10 cars end to end")


def track_boxes(g, n=5.4):
    return 86400 / (g + n * V("length_ft") / v0) * n


put("10b", "boxes a day one way, one track", track_boxes(gap[1]), "boxes a day", track_boxes(gap[2]) * .75, 86400 / gap[1] * 5.4,
    "gap taken tail to nose, no slack, every car with a box; high is nose to nose; low is a 71 s gap and 75% use")

# ================================================================= POWER
strip_share = 86 / V("i71_mi")


def use_mi(weight, factor, mph=45.):
    """kWh a mile the car uses, before battery losses."""
    return (weight * (V("rolling") + V("hill_allowance")) + air_lb(mph, factor)) * 5280 / KWH / V("engine_to_wheel") + V("onboard_kw") / mph


def strip_mi(weight, factor, eff=None):
    """kWh a mile taken from the strips; what is not used on the strip goes in and out of the battery."""
    e = eff or o["batt_eff"]
    return use_mi(weight, factor) * (strip_share + (1 - strip_share) / e)


def avg_w(full):
    return V("car_lb") + full * V("box_full_lb") + (1 - full) * V("box_empty_lb")


WA = avg_w(o["mix_full"])
e_alone, e_str = strip_mi(WA, 1), strip_mi(WA, sd)
put("11a", "kWh a car-mile, alone", e_alone, "kWh", strip_mi(avg_w(.35), 1, .95), strip_mi(avg_w(.65), 1, .88), "half the boxes full, half empty")
put("11b", "kWh a car-mile, in a string", e_str, "kWh", strip_mi(avg_w(.35), .563, .95), strip_mi(avg_w(.65), .656, .88), "same, with string drag")
car_mi_day = V("boxes_per_day") * V("avg_trip_mi") * (1 + V("empty_run"))
mw = car_mi_day * e_str / 24 / 1000
put("12a", "average power, whole line", mw, "MW", mw * A["11b"]["low"] / e_str * 95 / 135.1, mw * A["11b"]["high"] / e_str * 153 * 1.26 / 135.1 / 1.082, "car-miles x kWh / 24 h")
put("12b", "average power, I-71", mw * V("i71_share"), "MW", None, None, "53% of it")
put("12c", "amps for I-71 through one place", mw * V("i71_share") * 1e6 / V("feeder_volts"), "A", None, None, "watts / 1500 V")


def strip_need(kwh_mi, packs):
    return V("i71_mi") * kwh_mi * 45 / (packs * V("battery_kw"))


full_alone = strip_mi(WF, 1)
put("13a", "miles of strip, mild day", strip_need(full_alone, 2), "mi", strip_need(e_str, 2), strip_need(full_alone, 1), "full car alone, both packs; high is on one pack")
put("13b", "miles of strip, coldest day", strip_need(full_alone * 1.25, 2), "mi", strip_need(e_str * 1.25, 2), strip_need(full_alone * 1.25, 1), "same, a quarter more; high (one pack) is over 86")

# 14: three dead strips. Strip middles 3-7.5 mi apart, 5.4 on average; the port can join anywhere.
rng = np.random.default_rng(71)
gaps = rng.triangular(3, 5.7, 7.5, (4000, 42))
mid = np.cumsum(np.c_[np.ones(4000), gaps], axis=1)
port = rng.uniform(0, 200, 4000)
start = mid - 1
j = np.array([np.searchsorted(start[i], port[i]) for i in range(4000)])
ok = j + 3 < 43
dist = start[np.arange(4000)[ok], j[ok] + 3] - port[ok]
link = d3("end_link_mi")
old_full = V("battery_kwh") * .8
have = V("start_charge") * old_full
kick = .5 * (WF / G) * v0 ** 2 / KWH / V("engine_to_wheel")   # getting up to 45 mph


def left(miles, kwh_mi):
    return (have - kick - miles * kwh_mi) / old_full


cold_full = use_mi(WF, 1) * 1.25
mean_d = float(dist.mean()) + link[1]
put("14", "charge left at the fourth strip", left(mean_d, cold_full), "share of an old pack's full charge",
    left(4 * 7.5 + link[2], cold_full), left(mean_d, use_mi(WA, sd) * 1.25),
    f"full car alone, {mean_d:.1f} mi: {link[1]} of end link, {dist.mean():.1f} on the line. Low: every gap 7.5 mi, {4*7.5+link[2]:.0f} mi. High: average box in a string. No big hill counted")
A["14"]["share_that_run_dry"] = float((have - kick - (dist + link[1]) * cold_full < 0).mean())
A["14"]["without_end_link"] = left(float(dist.mean()), cold_full)
A["14"]["miles_it_can_go"] = (have - kick) / cold_full
A["14"]["worst_case_at_30_mph"] = left(4 * 7.5 + link[2], use_mi(WF, 1, 30.) * 1.25)

cable_m = 243 * 1609.344
q, c = d3("cable_heat_w_per_m"), d3("cooling_w_per_w")
put("15", "cooling, two pipes, 243 mi", cable_m * 2 * q[1] * c[1] / 1e6, "MW", cable_m * 2 * q[0] * c[0] / 1e6, cable_m * 2 * q[2] * c[2] / 1e6, "metres x 2 x W/m x W per W")

# ================================================================= TRAFFIC
BOX, DAYS = V("boxes_per_day"), 300


def fleet(cycle_min, wait_min, rush):
    """Smallest fleet that never makes a box wait longer than wait_min.
    The day is a bell curve whose top is `rush` times the average; 1-minute steps, 4 days run-in."""
    T, n = int(round(cycle_min)), 1440 * 5
    sig = 1440 / (rush * math.sqrt(2 * math.pi))
    t = np.arange(1440)
    day = np.exp(-.5 * ((t - 720) / sig) ** 2)
    arr = np.tile(day / day.sum() * BOX, 5)
    ca = np.cumsum(arr)

    def worst(F):
        out, busy, qn = np.zeros(n), 0., 0.
        for i in range(n):
            if i >= T:
                busy -= out[i - T]
            qn += arr[i]
            s = min(qn, max(F - busy, 0.))
            qn -= s
            busy += s
            out[i] = s
        cs = np.cumsum(out)
        lvl = np.linspace(ca[1440 * 3], min(ca[1440 * 4], cs[-1] - 1), 400)
        return float((np.interp(lvl, cs, np.arange(n)) - np.interp(lvl, ca, np.arange(n))).max())

    lo_, hi_ = BOX * T / 1440, BOX * T / 1440 * 2.6
    for _ in range(11):
        m_ = (lo_ + hi_) / 2
        lo_, hi_ = (lo_, m_) if worst(m_) <= wait_min + 1 else (m_, hi_)
    return hi_


run_min = V("avg_trip_mi") / 45 * 60
berth, stopm = d3("berth_minutes"), d3("minutes_per_stop")
trip_min = berth[1] * 2 + o["fill_min"] + run_min + o["stops"] * stopm[1]
cycle = trip_min + run_min * V("empty_run")
even = BOX * cycle / 1440 / (1 - o["shop"])
busy_f = fleet(cycle, o["box_wait_min"], o["rush"])
PF = busy_f / (BOX * cycle / 1440)          # rush factor for cars, after letting boxes wait an hour
cars = busy_f / (1 - o["shop"])
nowait = fleet(cycle, 0, o["rush"]) / (1 - o["shop"])
put("16a", "cars Ohio must own", cars, "cars", even, nowait, "covers the rush, a box waits at most 1 h. Low: boxes spread evenly round the clock. High: no box waits")
put("16b", "one trip, door to door", trip_min / 60, "h", (berth[0] * 2 + 5 + 95 / 45 * 60 + stopm[0]) / 60, (berth[2] * 2 + 20 + 153 / 45 * 60 + 4 * stopm[2]) / 60,
    "5 min on, 10 min for the string, the run, two slow-downs of 2.6 min, 5 min off; time on the stands not counted")
stands = BOX * 2 * o["stand_h"] / 24 * o["rush"]
put("17", "stands, statewide", stands, "stands", stands / 2, stands * 2, "10,000 boxes x 2 ends x 2 h / 24 h x 2.5; none spare")
resc = V("rescue_track_every_mi")
put("18a", "track clear after stuck brakes, average", 2 + 25 + 10 + resc / 2 / 20 * 60, "min", how="find, drive, free, push 5 mi at 20 mph")
put("18b", "track clear after stuck brakes, worst", 2 + 25 + 10 + resc / 20 * 60, "min", how="same, push 10 mi")

# ================================================================= MONEY
LINE, I71, LOOP, ENDS = 695., 227., 443., 25.
TESTS, FIX_ALL, FIX_71, JOBS, CARFIX, LEGS = 106. + 156., 594., 196., 188 * .1, 2000., .63

R = {  # low, likely, high for every money input
    "trip_mi": d3("avg_trip_mi"), "empty_run": d3("empty_run"), "truck_mile": p3("truck_mile"), "truck_empty": p3("truck_empty"),
    "dwell": p3("truck_dwell"), "car": p3("car_with_engine"), "engine_out": p3("engine_out"), "batt_in": p3("battery_in"),
    "car_years": p3("car_years"), "repairs": p3("car_repairs"), "insurance": p3("insurance"), "kwh": p3("kwh_price"),
    "kwh_mi": (A["11b"]["low"], e_str, A["11b"]["high"]), "grid_eff": OWN["grid_eff"][:3], "track": p3("track_upkeep"), "control": p3("control_mile"),
    "power_up": p3("power_upkeep"), "stand": p3("port_stand"), "stand_run": p3("stand_run"), "stand_h": OWN["stand_h"][:3],
    "stand_life": OWN["stand_life"][:3], "leg_plain": p3("leg_plain"), "leg_yard": p3("leg_yard"), "rate": p3("rate"),
    "line": d3("line_cost_musd_per_mile"), "p71": d3("power_line_mix_musd"), "loop_scale": OWN["loop_scale"][:3],
    "rush_cars": (1.0, PF, 2.4), "fill": OWN["fill_min"][:3], "shop": OWN["shop"][:3],
}


def money(x):
    per_year = BOX * DAYS
    trip = x["trip_mi"]
    truck_mi = trip * V("truck_trip_mi") / V("avg_trip_mi")           # the two lengths move together
    truck = truck_mi / (1 - x["truck_empty"]) * x["truck_mile"] + x["dwell"]
    car_mi = trip * (1 + x["empty_run"])
    cyc = 2 * berth[1] + x["fill"] + car_mi / 45 * 60 + o["stops"] * stopm[1]
    n_cars = BOX * cyc / 1440 * x["rush_cars"] / (1 - x["shop"])
    car_price = x["car"] - x["engine_out"] + x["batt_in"] + CARFIX
    c_cars = n_cars * car_price * crf(x["rate"], x["car_years"]) / per_year
    c_energy = car_mi * x["kwh_mi"] / x["grid_eff"] * x["kwh"]
    c_rep, c_ins = car_mi * x["repairs"], car_mi * x["insurance"]
    n_st = BOX * 2 * x["stand_h"] / 24 * 2.5
    c_port = n_st * (x["stand"] * crf(x["rate"], x["stand_life"]) + x["stand_run"]) / per_year
    p_all = x["p71"] * (1 + (LOOP + ENDS) / I71 * x["loop_scale"])
    up_all = LINE * (x["track"] + x["control"]) / 1e6 + x["power_up"] * p_all + JOBS            # $M a year
    up_71 = I71 * (x["track"] + x["control"]) / 1e6 + x["power_up"] * x["p71"] + JOBS * I71 / LINE
    c_up = up_all * 1e6 / per_year
    ours = c_cars + c_energy + c_rep + c_ins + c_port + c_up
    public = LINE * x["line"] + FIX_ALL + TESTS + p_all
    cap40 = crf(x["rate"], 40)
    pub_box = public * 1e6 * cap40 / per_year
    yard, plain = LEGS * x["leg_yard"], LEGS * x["leg_plain"]
    keep = truck - (c_cars + c_energy + c_rep + c_ins + c_port) - yard      # what each box leaves for the line
    cap71 = I71 * x["line"] + FIX_71 + TESTS + x["p71"]
    carsM, portsM = n_cars * car_price / 1e6, n_st * x["stand"] / 1e6
    saving = truck - ours - yard
    return {
        "truck": truck, "ours": ours, "ours_all": ours + pub_box, "cheaper_yard": 100 * (1 - (ours + yard) / truck),
        "cheaper_plain": 100 * (1 - (ours + plain) / truck), "pay_71": np.where(keep > 5, (cap71 * cap40 + up_71) * 1e6 / DAYS / np.maximum(keep, 5), np.inf),
        "upkeep_71": np.where(keep > 5, up_71 * 1e6 / DAYS / np.maximum(keep, 5), np.inf), "bill": public + carsM + portsM, "public": public,
        "ohioan": public / 2 * 1e6 * crf(x["rate"], 30) / RAW["more"]["Ohioans"], "pub_box": pub_box, "pub_box_no_interest": public * 1e6 / (per_year * 40),
        "covered": 100 * saving / pub_box, "covered_no_interest": 100 * saving / (public * 1e6 / (per_year * 40)), "saving": saving, "keep": keep,
        "cars": n_cars, "c_cars": c_cars, "c_energy": c_energy, "c_repairs": c_rep, "c_insurance": c_ins, "c_upkeep": c_up, "c_ports": c_port,
        "yard": yard, "plain": plain, "cap71": cap71, "up_71": up_71, "up_all": up_all, "p_all": p_all, "carsM": carsM, "portsM": portsM,
    }


mid_x = {k: v[1] for k, v in R.items()}
M = {k: float(v) for k, v in money(mid_x).items()}
N = 20000
smp = {k: (rng.triangular(*v, N) if v[0] < v[1] < v[2] else rng.triangular(v[0], v[1], v[2], N) if v[0] < v[2] else np.full(N, v[1])) for k, v in R.items()}
MC = money(smp)


def band(k):
    return float(np.percentile(MC[k], 5)), float(np.percentile(MC[k], 95))


MAP = [("19", "truck", "truck trip, cost to the trucker", "$ a box", "121.7 mi / (1 - 0.33 empty) x $2.50 + $60"),
       ("20", "ours", "our cost, public pays line and power", "$ a box", "cars, energy, repairs, insurance, upkeep, two ports"),
       ("21", "ours_all", "our cost, boxes pay for everything", "$ a box", "plus line, power, fixes and tests at 5% over 40 years"),
       ("22a", "cheaper_yard", "cheaper than the truck, swap yards", "%", "0.63 of a city leg at $133"),
       ("22b", "cheaper_plain", "cheaper than the truck, ordinary legs", "%", "0.63 of a city leg at $258"),
       ("23a", "pay_71", "boxes a day that pay I-71 back in 40 years", "boxes a day", "average-length trips, swap yards, the whole saving goes to the line, 5% interest"),
       ("23b", "upkeep_71", "boxes a day that cover I-71's upkeep", "boxes a day", "same, upkeep only"),
       ("24a", "bill", "the whole bill", "$ million", "line, fixes, tests, power (loop by the mile), cars, ports"),
       ("24b", "public", "the public part", "$ million", "without cars and ports"),
       ("24c", "ohioan", "Ohio's half, each Ohioan", "$ a year", "half the public part at 5% over 30 years"),
       ("25a", "pub_box", "public money a box", "$ a box", "with 5% interest over 40 years; without interest see extra"),
       ("25b", "covered", "share the shipper's saving covers", "%", "saving with swap yards over public money with interest")]
for qn_, key, name, unit, how in MAP:
    put(qn_, name, M[key], unit, *band(key), how)
A["25a"]["no_interest"] = M["pub_box_no_interest"]
A["25b"]["no_interest"] = M["covered_no_interest"]

# ================================================================= BIG PROJECTS
load = 711 + 1751 + mw / o["grid_eff"]
three = 3 * 1117
cable_loss = 232 * 1609.344 * 2 * q[1] * c[1] / 1e6 + .014 * (711 + 1751)      # cooling plus 1.4% in the converters (guess)
put("26", "spare with one reactor down", three - load, "MW", three - (711 * 1.2 + 1751 * 1.1 + 2.5 * mw / .95) - cable_loss, three - (711 + 1751), "3 x 1,117 less mill, chips and line on average; low is all at their peaks (guess) less cable losses")
A["26"]["after_cable_losses"] = three - load - cable_loss
put("27a", "Columbus water to spare", 40 - 15 - 22, "million gal a day", how="40 less 15 less 22: enough, 7% to spare")
flow = 37e6 * .13368056 / 86400
put("27b", "pipe for the total at 5 ft/s", math.sqrt(4 * flow / 5 / math.pi) * 12, "in", how="37 million gallons a day; a 48 in pipe is the next size")
pay_tons = (V("box_full_lb") - V("box_empty_lb")) / 2000
put("28a", "mill boxes a day", 10e6 * .3 / pay_tons / DAYS, "boxes a day", 10e6 * .3 / pay_tons / 365, 10e6 * .3 * 1.10231 / pay_tons / DAYS, "29.2 short tons a box, 300 days; low 365 days; high metric tons")
put("28b", "washer boxes a day", 16e6 / 96 / DAYS, "boxes a day", 16e6 / 96 / 365, 16e6 / 96 / DAYS, "96 a box, 300 days; low 365 days")

# ================================================================= THINGS I WANT ON RECORD BEFORE LOOKING
X = {}
for e in (1 / 3, 1 / 2):
    fair = (M["ours"] + M["yard"]) / (1 - e)
    X[f"cheaper_if_{e:.2f}_of_boxes_ride_empty_%"] = 100 * (1 - fair / M["truck"])
no_driver = dict(mid_x, truck_mile=2.5 - p3("driver_mile")[1] + p3("robot_later")[1])
X["cheaper_than_a_driverless_truck_%"] = float(money(no_driver)["cheaper_yard"])
X["cheaper_if_trucks_run_16.7%_empty_%"] = float(money(dict(mid_x, truck_empty=.167))["cheaper_yard"])
X["cheaper_if_boxes_come_evenly_%"] = float(money(dict(mid_x, rush_cars=1.0))["cheaper_yard"])
X["even_day_cars"], X["no_wait_cars"], X["rush_factor_for_cars"], X["cycle_min"] = even, nowait, PF, cycle
X["kwh_mi_used_full_alone"], X["kwh_mi_used_avg_string"] = use_mi(WF, 1), use_mi(WA, sd)
X["parts"] = {k: M[k] for k in ("c_cars", "c_energy", "c_repairs", "c_insurance", "c_upkeep", "c_ports", "yard", "plain", "saving", "keep", "cap71", "up_71", "up_all", "p_all", "carsM", "portsM", "cars")}
X["I71_boxes_in_average_trips_at_10000_statewide"] = BOX * V("i71_share")
X["chance_I71_pays_if_it_gets_10000_average_trips"] = float((MC["pay_71"] <= 10000).mean())
X["chance_I71_pays_at_its_53_percent_share"] = float((MC["pay_71"] <= BOX * V("i71_share")).mean())
swing = {}
for k, (l, m_, h) in R.items():
    if l < h:
        a_, b_ = money(dict(mid_x, **{k: l})), money(dict(mid_x, **{k: h}))
        swing[k] = [float(a_["cheaper_yard"]), float(b_["cheaper_yard"]), float(a_["pay_71"]), float(b_["pay_71"])]
X["swing_cheaper_pct_then_payback"] = dict(sorted(swing.items(), key=lambda kv: -abs(kv[1][0] - kv[1][1]))[:9])

if __name__ == "__main__":
    for k, a in A.items():
        f = lambda z: "" if z is None else f"{z:,.3f}" if abs(z) < 10 else f"{z:,.1f}"
        print(f"{k:>4} {a['what'][:46]:46} {f(a['value']):>10} {a['unit'][:18]:18} [{f(a['low'])} - {f(a['high'])}]")
    print(json.dumps(A["14"], indent=0)[:900])
    print(json.dumps(X, indent=1))
    if "--save" in sys.argv:
        path = os.path.join(HERE, "answers.json")
        if os.path.exists(path):
            sys.exit("answers.json is already frozen; not touching it")
        body = json.dumps({"answers": A, "extra": X, "own_values": {k: list(v) for k, v in OWN.items()}}, indent=1)
        open(path, "w", encoding="utf-8", newline="\n").write(body)
        h_ = hashlib.sha256(body.encode()).hexdigest()
        open(os.path.join(HERE, "answers.sha256"), "w").write(h_ + "\n")
        print("saved answers.json", h_)
