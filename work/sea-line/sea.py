"""Columbus to a big East Coast container port: every sum behind report.md. 2026 dollars unless marked.

Run: python3 work/sea-line/sea.py      Needs numpy and shapely. Reads data/ (fetch_roads.py, fetch_trucks.py). Writes sea.json and route.geojson.
Three figures are always low, likely, high. A figure marked (guess) is one.
"""
import contextlib
import csv
import io
import json
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np
from shapely.geometry import LineString

H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H)
OUT = {}


# ---------------------------------------------------------------- prices, from the project's own sheets
def line_engineer():
    here = os.getcwd(); L = os.path.join(W, "line-engineer")
    os.chdir(L); sys.path.insert(0, L)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import costs as k
        return k
    finally:
        os.chdir(here); sys.path.remove(L)


K = line_engineer()
EARTH = [v["move_earth"] * (1 + v["setup"]) * v["extras"] for v in K.V]            # $ a cubic yard moved, all in
KIND = {"middle": (20.6, 25.5, 45.4), "tight": (21.7, 27.5, 48.5), "beside": (14.0, 17.8, 28.9),       # $M a mile, work/line-engineer/costs.csv
        "raised": (225.3, 310.2, 470.2), "bridge": (58.8, 89.7, 140.7)}
# Tunnel, two tracks, $M a mile, all in. Low: guess, small bore drilled and blasted for a 17 ft car. Likely: Semmering, EUR 4.2 billion for 27.3 km (https://en.wikipedia.org/wiki/Semmering_Base_Tunnel)
# at $1.17 a euro (guess). High: the Pennsylvania Turnpike's own estimate for a new Allegheny road tunnel, $628M over 6,070 ft (https://en.wikipedia.org/wiki/Allegheny_Mountain_Tunnel)
TUNNEL = (200.0, 4200 / 27.3 * 1.609 * 1.17, 628 / (6070 / 5280))
POWER = tuple(x / 227 for x in (421, 1349, 2987))                                   # $M a mile, ordinary cable and strips, spec/numbers.json
CLIMB_STRIP = tuple(x / 86 / 2 for x in (421, 1349, 2987))                          # $M a mile of extra strip on the climbing track only: half of what I-71 pays per strip mile (guess)
RESCUE = (.8, .8, 1.4)                                                              # $M a mile, a rescue track every 10 miles, work/line-engineer (high is a guess)
STOP = (15.9, 25.5, 41.6)                                                           # $M a stop, work/line-engineer
VIADUCT = [v["river_bridge"] * K.DECK_FT * 5280 * (1 + v["setup"]) * v["extras"] / 1e6 for v in K.V]     # $M a mile of high bridge deck up to 100 ft, line engineer's $ a sq ft
high = lambda h: 1 + max(0, h - 100) / 100                                          # taller piers cost more: double at 200 ft (guess)
STOPS = [("Zanesville", -82.013, 39.957), ("Wheeling", -80.72, 40.05), ("New Stanton, south of Pittsburgh", -79.61, 40.215), ("Carlisle", -77.20, 40.20), ("Harrisburg", -76.83, 40.33),
         ("Lehigh Valley warehouses", -75.55, 40.56), ("Port Newark and Elizabeth", -74.155, 40.68)]
RIVERS = [("Ohio River at Wheeling", -80.7245, 40.0577), ("Monongahela River at Speers", -79.886, 40.150), ("Youghiogheny River", -79.757, 40.186),
          ("Susquehanna River at Harrisburg", -76.915, 40.318), ("Susquehanna River, Turnpike", -76.79, 40.195), ("Delaware River at Phillipsburg", -75.200, 40.655),
          ("Delaware River, Turnpike", -74.83, 40.13), ("Delaware Water Gap", -75.13, 40.97), ("Susquehanna River, North Branch", -76.41, 41.02),
          ("Susquehanna River, West Branch", -77.04, 41.05), ("Allegheny River", -79.68, 41.19), ("Kanawha River", -81.83, 38.52), ("New River", -80.93, 37.83), ("James River", -77.43, 37.54)]
URBAN = [(-74.36, -74.0, 40.5, 40.85), (-75.35, -75.0, 39.8, 40.1), (-76.75, -76.4, 39.15, 39.45), (-76.42, -76.2, 36.80, 37.06)]


def kind(lon, lat, ref):
    """What the line follows here. Medians from data/hpms_*.json: Ohio I-70 36 to 76 ft, Pennsylvania I-70 and the Turnpike 4 to 20 ft, I-81 about 60 ft, I-78 20 to 84 ft."""
    if any(a < lon < b and c < lat < d for a, b, c, d in URBAN): return "raised"
    if "I 270" in ref: return "tight"
    if "I 470" in ref: return "beside"
    if "I 76" in ref or "I 276" in ref: return "beside"
    if "I 70" in ref: return ("tight" if -82.6 < lon < -81.7 else "middle") if lon < -80.52 else "beside" if lon < -78.2 else "middle"
    if "I 78" in ref: return "beside" if -76.3 < lon < -75.35 else "tight" if lon > -75.2 else "middle"
    if "I 64" in ref: return "tight" if lon < -80.3 else "middle"
    if any(r in ref for r in ("I 81", "I 80", "I 68", "I 79", "I 77", "I 95", "I 71")): return "middle"
    return "beside"


# ---------------------------------------------------------------- the cheapest line that never climbs over 3%
STEP, DX, GMAX = 5, 1320, .03                                                       # ft of height, ft a cell, steepest grade
FILL, CUT = 100, 120                                                                # ft: above this a fill becomes a bridge, a cut becomes a tunnel (guess)
earth = lambda h, i: (50 * h + 2 * h * h) / 27 * DX * EARTH[i]                       # $ a cell: 50 ft wide top, 2 to 1 sides (guess)


def load(name):
    road = json.load(open(os.path.join(H, f"data/road_{name}.json"))); P = road["points"]
    rows = [r for r in csv.reader(open(os.path.join(H, f"data/height_{name}.csv"))) if r and r[0].replace(".", "", 1).isdigit()]
    m = np.array([float(r[0]) for r in rows]); z = np.array([float(r[3]) if r[3] not in ("", "None") else np.nan for r in rows])
    ok = ~np.isnan(z); s = np.arange(0, m[-1], .25)
    g = np.interp(s, m[ok], z[ok]); g = np.array([np.median(g[max(0, i - 1):i + 2]) for i in range(len(g))])   # 3-point median drops single bad readings
    pm = np.array([p[0] for p in P]); j = np.clip(np.searchsorted(pm, s), 0, len(P) - 1)
    lon = np.interp(s, pm, [p[1] for p in P]); lat = np.interp(s, pm, [p[2] for p in P]); ref = [P[i][3] or "" for i in j]
    river = np.full(len(s), -1)
    for q, (nm, x, y) in enumerate(RIVERS):
        d = np.hypot((lon - x) * math.cos(math.radians(y)), lat - y) * 69.1
        if d.min() < 2:                                                             # the lowest ground within a mile of the marked spot is the river
            c = int(np.argmin(d)); near = [i for i in range(max(0, c - 4), min(len(s), c + 5))]; low = min(near, key=lambda i: g[i])
            for i in (low - 1, low, low + 1): river[max(0, min(len(s) - 1, i))] = q
    return dict(name=name, s=s, g=g, lon=lon, lat=lat, ref=ref, river=river, miles=road["miles"], road_h=road.get("drive_hours"))


def grade_line(R):
    """Dynamic program: the height of our track at every quarter mile, at the lowest likely cost, never over 3% either way."""
    g, river = R["g"], R["river"]; lo = math.floor((g.min() - 20) / STEP) * STEP; lev = np.arange(lo, g.max() + 160, STEP); n = len(lev)
    reach = int(round(GMAX * DX / STEP)); BIG = 1e12
    def cell(i):
        h = lev - g[i]; c = np.where(h >= 0, np.where(h <= FILL, earth(np.maximum(h, 0), 1), VIADUCT[1] * 1e6 * .25 * (1 + np.maximum(h - 100, 0) / 100)),
                                     np.where(-h <= CUT, earth(np.maximum(-h, 0), 1), TUNNEL[1] * 1e6 * .25))
        if river[i] >= 0: c = np.where(lev >= g[i] + 60, VIADUCT[1] * 1e6 * .25, BIG)      # clear 60 ft over the water (guess)
        return c
    best = cell(0); back = np.zeros((len(g), n), np.int16)
    for i in range(1, len(g)):
        nb = np.full(n, np.inf); arg = np.zeros(n, np.int16)
        for k in range(-reach, reach + 1):
            a = np.full(n, np.inf)
            if k >= 0: a[k:] = best[:n - k] + 5000 * abs(k) * STEP
            else: a[:k] = best[-k:] + 5000 * abs(k) * STEP                                          # $5,000 a foot of rise or fall, for the power it wastes over 40 years (guess)
            t = a < nb; nb[t] = a[t]; arg[t] = k
        back[i] = arg; best = nb + cell(i)
    z = np.zeros(len(g)); j = int(np.argmin(best))
    for i in range(len(g) - 1, -1, -1): z[i] = lev[j]; j -= int(back[i][j])
    return z


def price_cells(R, z):
    """Each quarter mile: what it is, and its price low, likely, high in $M."""
    out = []
    for i in range(len(z)):
        h = z[i] - R["g"][i]; k = kind(R["lon"][i], R["lat"][i], R["ref"][i])
        if R["river"][i] >= 0: c, w = VIADUCT, "river bridge"
        elif h > FILL: c, w = tuple(x * high(h) for x in VIADUCT), "viaduct"
        elif k == "raised": c, w = KIND["raised"], k
        elif -h > CUT: c, w = TUNNEL, "tunnel"
        else: c, w = tuple(KIND[k][q] + earth(abs(h), q) / 1e6 / .25 for q in range(3)), k
        out.append((w, tuple(x * .25 for x in c), h))
    return out


# ---------------------------------------------------------------- the car on that line
M_FULL, M_EMPTY = 98684 * .45359, 31484 * .45359                                    # kg, spec/numbers.json
G0, RHO, CRR, CDA, AUX, UP, DOWN, P_MAX = 9.81, 1.225, .002, 8.0, 5.0, .90, .85, 379.0    # work/lead/car2/energy.py; motors 4 x 127 hp
STRIP_KW, BATT, B_IN, B_OUT = 250.0, 120.0, .95, .96                                # kW from a strip, kWh in both batteries, battery loss each way
V_CRUISE, V_STEEP = 45 * .44704, 39 * .44704                                        # m/s; 39 mph down a 3% hill on wet rail


def drive(z, mass, order, extra_strip):
    """One trip. Returns hours, kWh from the wires per mile, lowest battery share, and the strip cells used."""
    dz = np.diff(z)[::1 if order == 1 else -1] * order * .3048; ds = DX * .3048
    idx = list(range(len(z) - 1)) if order == 1 else list(range(len(z) - 2, -1, -1))
    soc = .75 * BATT; lowest = soc; t_all = 0; grid = 0; used = []
    for n, i in enumerate(idx):
        s = math.atan(dz[n] / ds); down = dz[n] / ds < -.02
        v = V_STEEP if down else V_CRUISE
        F = lambda v: CRR * mass * G0 * math.cos(s) + .5 * RHO * CDA * v * v + mass * G0 * math.sin(s)
        while F(v) * v / 1000 > P_MAX and v > 5: v *= .98                          # slow down where 379 kW runs out
        P = F(v) * v / 1000; e = P / UP if P > 0 else max(P * DOWN, -P_MAX * DOWN)
        e += AUX; t = ds / v / 3600; t_all += t
        on = (n % 21 < 8) or (i in extra_strip)                                     # 2 miles of strip in every 5.25, as on I-71 (86 of 227)
        room = max(0, BATT * .98 - soc) / (t * B_IN)                                # kW the battery can still take over this cell
        if e < 0: gain = min(-e, 240, room); soc += gain * t * B_IN; room -= gain; e = 0
        if on:
            used.append(i); feed = min(e, STRIP_KW); charge = min(STRIP_KW - feed, 200, max(0, room)); grid += (feed + charge) * t; soc += charge * t * B_IN; e -= feed
        soc -= e * t / B_OUT; lowest = min(lowest, soc)
    return dict(hours=t_all, kwh_mi=grid / (len(idx) * .25) / .96, low=lowest / BATT, used=used)


def car(R, z):
    gr = np.diff(z) / DX; res = {}
    for need in (1, .025, .02, .015, .01, .005):                                             # add climbing strips on ever gentler grades until the battery never drops below 10%
        ex_e = {i for i in range(len(gr)) if gr[i] > need}; ex_w = {i for i in range(len(gr)) if gr[i] < -need}
        a = [drive(z, M_FULL, 1, ex_e), drive(z, M_FULL, -1, ex_w), drive(z, M_EMPTY, 1, ex_e), drive(z, M_EMPTY, -1, ex_w)]
        res = dict(climb_strip_miles=len(ex_e | ex_w) * .25, grade_needing_strip=None if need == 1 else need, hours_east=a[0]["hours"], hours_west=a[1]["hours"], kwh_mile_full=(a[0]["kwh_mi"] + a[1]["kwh_mi"]) / 2,
                   kwh_mile_empty=(a[2]["kwh_mi"] + a[3]["kwh_mi"]) / 2, lowest_battery=min(x["low"] for x in a))
        if res["lowest_battery"] >= .10: break
    return res


ROAD_TUNNELS = [(-78.8578, 39.9615), (-77.8450, 40.0890), (-77.6695, 40.1530), (-77.6533, 40.1461)]    # Allegheny, Tuscarora, Kittatinny, Blue Mountain, from OpenStreetMap


def road_steep(R, n=12):
    """Steepest grade of the ROAD held for 3 miles, %, with the mountain over the road's own tunnels replaced by a straight line between the portals."""
    g = R["g"].copy(); s = R["s"]
    for x, y in ROAD_TUNNELS:
        d = np.hypot((R["lon"] - x) * math.cos(math.radians(y)), R["lat"] - y) * 69.1
        if d.min() > 1: continue
        m = s[int(np.argmin(d))]; a, b = np.searchsorted(s, m - 1.1), min(np.searchsorted(s, m + 1.1), len(s) - 1); g[a:b + 1] = np.interp(s[a:b + 1], (s[a], s[b]), (g[a], g[b]))
    return round(float(np.max(np.abs(g[n:] - g[:-n])) / (n * DX) * 100), 1)


def tight_curves(R):
    """Miles of the road tighter than 1,350 ft of radius, the least our car takes at 45 mph (from the road shape, every 0.05 mile)."""
    P = json.load(open(os.path.join(H, f"data/road_{R['name']}.json")))["points"]; m = np.array([p[0] for p in P]); q = np.arange(.1, m[-1] - .1, .05)
    x = np.interp(np.r_[q - .1, q, q + .1], m, [p[1] for p in P]) * 69.1 * math.cos(math.radians(40)); y = np.interp(np.r_[q - .1, q, q + .1], m, [p[2] for p in P]) * 69.1; n = len(q)
    ax, ay, bx, by, cx, cy = x[:n], y[:n], x[n:2 * n], y[n:2 * n], x[2 * n:], y[2 * n:]
    a, b, c = np.hypot(bx - cx, by - cy), np.hypot(ax - cx, ay - cy), np.hypot(ax - bx, ay - by); area = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2
    rad = np.where(area > 1e-9, a * b * c / np.maximum(4 * area, 1e-9), 1e9) * 5280
    return round(float((rad < 1350).sum() * .05), 1), round(float((rad < 2144).sum() * .05), 1)


def summary(R, z, cells):
    gr = np.diff(z) / DX * 100; w = [c[0] for c in cells]; cost = [sum(c[1][q] for c in cells) for q in range(3)]
    tun = []; i = 0
    while i < len(w):
        if w[i] == "tunnel":
            j = i
            while j + 1 < len(w) and w[j + 1] == "tunnel": j += 1
            tun.append((round(R["s"][i], 2), round((j - i + 1) * .25, 2), round(max(-cells[q][2] for q in range(i, j + 1)))))
            i = j
        i += 1
    return dict(miles=round(float(R["s"][-1]) + .25, 1), line_musd=[round(x) for x in cost], top_ft=round(float(z.max())), top_ground_ft=round(float(R["g"].max())), steepest_1mi_pct=round(float(np.max(np.abs(z[4:] - z[:-4])) / 5280 * 100), 2),
                miles_over_2pct=float((np.abs(gr) > 2).sum() * .25), climb_ft=round(float(gr[gr > 0].sum() / 100 * DX)), tunnel_miles=round(w.count("tunnel") * .25, 2), viaduct_miles=round(w.count("viaduct") * .25, 2),
                river_miles=round(w.count("river bridge") * .25, 2), raised_miles=round(w.count("raised") * .25, 2), tunnels=tun)


# ---------------------------------------------------------------- the money engineer's inputs
def money_inputs():
    MA = os.path.join(W, "money-analyst"); src = open(os.path.join(MA, "costs.py"), encoding="utf-8").read().rstrip()[:-len("main()")]
    M = {"__file__": os.path.join(MA, "costs.py"), "__name__": "ma"}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "costs.py", "exec"), M)
    return M


MA = money_inputs(); IN = MA["IN"]; crf = MA["crf"]
val = lambda k, q: float(IN[k][q])                                                  # q 0 low, 1 likely, 2 high
FLEET10 = 4333 / (10000 * 300 * 135.1 * 1.082)                                      # cars a yearly car-mile in the Ohio model at 10,000 a day (work/lead/ten/load.json)
PORT_BOX = float(MA["swarm"](10000, MA["LIKE"])["ports"][0] + MA["swarm"](10000, MA["LIKE"])["parts"]["ports, running"][0])
EMPTY = (.05, .08, .15)                                                             # share of car trips with no box; sea boxes go back, full or empty (guess; Ohio model 0.08)
DAYS = 300


def yearly(miles, line, power, q):
    """$ a year whatever the traffic: repay over 40 years, upkeep, control room, rescue. q: 0 low, 1 likely, 2 high."""
    r = (.04, .05, .06)[q]
    return (line + power) * 1e6 * crf(r, 40) + (val("track_upkeep", q) + val("control_mile", q) + 27050) * miles + val("power_upkeep", q) * power * 1e6


def box(miles, hours, kwh, q):
    """$ a box end to end that grows with traffic: car, repairs, power, insurance, and the loading spots at both ends."""
    per_year = 300 * 24 * (.90, .80, .60)[q] / (hours + (3, 4, 6)[q]) * miles        # car-miles a car a year: running and waiting at each end, share of time in use (guess)
    price = val("car_with_engine", q) - val("engine_out", 2 - q) + val("battery_in", q) + (500, 2000, 5000)[q]
    mile = price * crf((.04, .05, .06)[q], val("car_years", 2 - q)) / per_year + val("car_repairs", q) + kwh * val("kwh_price", q) + val("insurance", q)
    return mile * miles * (1 + EMPTY[q]) + PORT_BOX, per_year


truck = lambda road, q: road / (1 - (.10, .17, .30)[q]) * val("truck_mile", q) + (0, 60, 120)[q]      # $ a load, the trucker's own cost; empty share for long trips is a guess, broke.py uses .17
TRAIN = (500, 742, 1000)                                                             # $ a box port to Columbus yard: Norfolk Southern's 2025 average for every box is $742; low and high are guesses
LEG = (180, 258, 350)                                                               # $ one short truck leg at the far end, work/money-analyst


def verdict(R, S, C):
    miles = S["miles"]; extra = [CLIMB_STRIP[q] * C["climb_strip_miles"] for q in range(3)]
    line = [S["line_musd"][q] + RESCUE[q] * miles + STOP[q] * len(STOPS) for q in range(3)]; power = [POWER[q] * miles + extra[q] for q in range(3)]
    hours = (C["hours_east"] + C["hours_west"]) / 2; kwh = C["kwh_mile_full"] / 1.08 + C["kwh_mile_empty"] * .08 / 1.08
    fix = [yearly(miles, line[q], power[q], q) for q in range(3)]; b, cy = zip(*(box(miles, hours, kwh, q) for q in range(3)))
    T = [truck(R["miles"], q) for q in range(3)]
    need = lambda price, q: fix[q] / (DAYS * (price - b[q])) if price > b[q] else math.inf
    # low need: cheap build, dear truck; high need: dear build, cheap truck
    return dict(line_musd=[round(x) for x in line], power_musd=[round(x) for x in power], total_musd=[round(x + y) for x, y in zip(line, power)], total_per_mile=[round((x + y) / miles, 1) for x, y in zip(line, power)],
                fixed_musd_year=[round(x / 1e6) for x in fix], box_running=[round(x) for x in b], car_miles_year=round(cy[1]), truck=[round(x) for x in T], train=list(TRAIN),
                need_truck=[round(need(T[2 - q], q)) if need(T[2 - q], q) < 1e6 else None for q in range(3)],
                need_truck_leg=[round(need(T[2 - q] - LEG[q], q)) if need(T[2 - q] - LEG[q], q) < 1e6 else None for q in range(3)],
                need_train=[round(need(TRAIN[2 - q], q)) if need(TRAIN[2 - q], q) < 1e6 else None for q in range(3)], fix=fix, b=b)


# ---------------------------------------------------------------- who would ride
# tons a year by truck, both ways, 2024, federal freight figures (FAF5) as shown on the four https://www.shipixy.com/ground-freight-to/... pages; one-way lanes are doubled (guess)
TONS = {"Ohio and New Jersey": (1653343 + 1484961, 1.0, "end to end"), "Ohio and the New York City area": (3792047 + 4067895, .40, "end to end"),
        "Ohio and eastern Pennsylvania": (13652557 + 17645384, .30, "about 330 miles"), "Indiana and New Jersey": (798506 + 566563, 1.0, "end to end"),
        "Indiana and the New York City area": (1535920 * 2, .40, "end to end"), "Indiana, Kentucky and eastern Pennsylvania": ((2386172 + 3402744) + 1859286 * 2, .30, "about 330 miles")}
ROUTE = {"Ohio": (.4, .6, .8), "Indiana": (.3, .5, .7)}                             # share whose best way runs through Columbus, not I-80 or I-90 (guess)
BOXABLE = (.45, .60, .75); TON_BOX = (22, 18, 14)                                   # share that fits a box; tons a box (guess)
WIN = (.10, .25, .45)                                                               # share we win when we are cheaper than a truck (guess)
RICK = 335607; INTL, EAST = .75, .45                                                # boxes lifted at Rickenbacker 2025 (Norfolk Southern); share sea boxes, share East Coast (Columbus airport authority, no date)
NYNJ, DRAYED, WIN_SEA = (.35, .5, .65), (0, .5, 1.0), (.10, .30, .60)                # share of East Coast sea boxes on New York and New Jersey, boxes trucked besides those by rail, share we win (guess)


def riders():
    rows = []; tot = [0, 0, 0]; long = [0, 0, 0]
    for n, (tons, part, trip) in TONS.items():
        r = ROUTE["Ohio" if n.startswith("Ohio") else "Indiana"]
        pool = [tons * part * r[q] * BOXABLE[q] / TON_BOX[q] / DAYS for q in range(3)]; ours = [pool[q] * WIN[q] for q in range(3)]
        rows.append(dict(what="trucks: " + n, trip=trip, pool=[round(x) for x in pool], ours=[round(x) for x in ours]))
        for q in range(3): tot[q] += ours[q]; long[q] += ours[q] * (1 if trip == "end to end" else .62)
    sea = [RICK * INTL * EAST * (1 + DRAYED[q]) * NYNJ[q] / DAYS for q in range(3)]; ours = [sea[q] * WIN_SEA[q] for q in range(3)]
    rows.append(dict(what="sea boxes, New York and New Jersey to Columbus and back", trip="end to end", pool=[round(x) for x in sea], ours=[round(x) for x in ours]))
    return rows, [round(tot[q] + ours[q]) for q in range(3)], [round(long[q] + ours[q]) for q in range(3)]


# ---------------------------------------------------------------- run
def main():
    names = {"nj_i70_i76_i78": "Newark and Elizabeth, by I-70, the Turnpike, I-81 and I-78", "nj_i70_i76_i95": "Newark and Elizabeth, by the Turnpike and I-95", "nj_i80": "Newark and Elizabeth, by I-80",
             "philadelphia": "Philadelphia, by I-70 and the Turnpike", "baltimore_i70": "Baltimore, by I-70 and the Turnpike", "baltimore_i68": "Baltimore, by I-79 and I-68", "norfolk_i64": "Norfolk, by US-35 and I-64"}
    routes = {}
    for n, label in names.items():
        R = load(n); z = grade_line(R); cells = price_cells(R, z); S = summary(R, z, cells); C = car(R, z); V = verdict(R, S, C)
        routes[n] = dict(label=label, road_miles=R["miles"], **S, car={k: (round(v, 3) if isinstance(v, float) else v) for k, v in C.items()}, money={k: v for k, v in V.items() if k not in ("fix", "b")})
        routes[n]["_"] = (R, z, cells, S, C, V); routes[n]["curves_under_1350_2144_ft_miles"] = tight_curves(R); routes[n]["road_steepest_3mi_pct"] = road_steep(R)
        print(f"   top {S['top_ft']} ft, steepest mile {S['steepest_1mi_pct']}%, climb {S['climb_ft']:,} ft, {S['miles_over_2pct']} mi over 2%; tunnels {S['tunnels']}; curves {routes[n]['curves_under_1350_2144_ft_miles']}; road's steepest 3 miles {routes[n]['road_steepest_3mi_pct']}%; climbing strips {C['climb_strip_miles']} mi; empty {C['kwh_mile_empty']:.2f} kWh")
        print(f"{label}: {S['miles']} mi, line and power ${V['total_musd'][1]/1000:.1f}B ({V['total_musd'][0]/1000:.1f} to {V['total_musd'][2]/1000:.1f}), {V['total_per_mile'][1]}M a mile; tunnels {S['tunnel_miles']} mi, viaducts {S['viaduct_miles']}, raised {S['raised_miles']}; "
              f"{C['hours_east']:.1f} h east, {C['hours_west']:.1f} h west, {C['kwh_mile_full']:.2f} kWh a mile, lowest battery {C['lowest_battery']:.0%}; box ${V['box_running'][1]}, truck ${V['truck'][1]}, need {V['need_truck']} a day against a truck, {V['need_train']} against a train")
    return routes


STRETCH = [("Rickenbacker to I-70, by I-270", "farmland, then the middle of I-270", lambda m, x, r: "I 270" in r or m < 11.4), ("I-70 across Ohio", "the middle of I-70", lambda m, x, r: m < 121.6),
           ("Down to the Ohio River and up past Wheeling", "beside I-470", lambda m, x, r: m < 141.8), ("I-70 through western Pennsylvania", "beside I-70", lambda m, x, r: "I 76" not in r and m < 230),
           ("Over the mountains", "beside the Pennsylvania Turnpike", lambda m, x, r: m < 351.95), ("Past Harrisburg", "I-76 and the middle of I-81", lambda m, x, r: m < 391.4),
           ("I-78 across eastern Pennsylvania", "beside and in the middle of I-78", lambda m, x, r: x < -75.2), ("I-78 across New Jersey", "the middle of I-78", lambda m, x, r: x < -74.36),
           ("Into the port", "raised over the city to Port Newark and Elizabeth", lambda m, x, r: True)]


def stretches(R, z, cells):
    """Split the chosen route, price each part, and write route.geojson for the map."""
    at = []; now = 0
    for i in range(len(z)):
        while not STRETCH[now][2](R["s"][i], R["lon"][i], R["ref"][i]) and now < len(STRETCH) - 1: now += 1
        at.append(now)
    feats, rows = [], []
    for k, (name, follows, _) in enumerate(STRETCH):
        q = [i for i in range(len(z)) if at[i] == k]
        if not q: continue
        a, b = q[0], q[-1]; L = (b - a + 1) * .25; line = [round(sum(cells[i][1][j] for i in q)) for j in range(3)]; w = [cells[i][0] for i in q]
        steep = float(max((abs(z[min(i + 4, len(z) - 1)] - z[i]) for i in q))) / 5280 * 100
        pw = [round(POWER[j] * L) for j in range(3)]
        rows.append(dict(name=name, follows=follows, miles=round(L, 1), steepest_mile_pct=round(steep, 1), tunnel_miles=w.count("tunnel") * .25, line_musd=line, power_musd=pw, high_ft=round(float(z[a:b + 1].max()))))
        pts = LineString([(R["lon"][i], R["lat"][i]) for i in range(a, min(b + 2, len(z)))]).simplify(.012)
        feats.append(dict(type="Feature", properties=dict(kind="stretch", name=name, miles=round(L, 1), follows=follows, steepest_mile_pct=round(steep, 1), line_low_musd=line[0], line_likely_musd=line[1], line_high_musd=line[2], power_likely_musd=pw[1]),
                          geometry=dict(type="LineString", coordinates=[[round(x, 4), round(y, 4)] for x, y in pts.coords])))
    spot = lambda i: [round(float(R["lon"][i]), 4), round(float(R["lat"][i]), 4)]
    for m0, L, deep in summary(R, z, cells)["tunnels"]:
        i = int(np.searchsorted(R["s"], m0 + L / 2)); near = min((("Allegheny Mountain", 248), ("Tuscarora Mountain", 312.5), ("Kittatinny Mountain", 323.8), ("Blue Mountain", 325)), key=lambda t: abs(t[1] - m0 - L / 2))[0]
        feats.append(dict(type="Feature", properties=dict(kind="tunnel", name=near + ", new bore beside the Turnpike's own", miles=L, deepest_ft=deep), geometry=dict(type="Point", coordinates=spot(i))))
    seen = set()
    for i in range(len(z)):
        r = int(R["river"][i])
        if r >= 0 and r not in seen: seen.add(r); feats.append(dict(type="Feature", properties=dict(kind="river bridge", name=RIVERS[r][0]), geometry=dict(type="Point", coordinates=spot(i))))
    for nm, x, y in [("Rickenbacker (joins the Ohio line)", -82.955, 39.815)] + STOPS: feats.append(dict(type="Feature", properties=dict(kind="stop", name=nm), geometry=dict(type="Point", coordinates=[x, y])))
    n = sum(len(f["geometry"]["coordinates"]) if f["geometry"]["type"] == "LineString" else 1 for f in feats)
    json.dump(dict(type="FeatureCollection", features=feats), open(os.path.join(H, "route.geojson"), "w"), indent=0)
    return rows, n


def partial(R, z, S, upto, name):
    """The same line stopped at mile `upto`: what it costs and the boxes a day it needs against a truck over the same road."""
    n = int(upto / .25); R2 = dict(R, s=R["s"][:n], g=R["g"][:n], lon=R["lon"][:n], lat=R["lat"][:n], ref=R["ref"][:n], river=R["river"][:n], miles=float(R["s"][n - 1]) + .25)
    cells = price_cells(R2, z[:n]); S2 = summary(R2, z[:n], cells); C2 = car(R2, z[:n]); V2 = verdict(R2, S2, C2)
    return dict(name=name, miles=S2["miles"], total_musd=V2["total_musd"], box_running=V2["box_running"], truck=V2["truck"], need_truck=V2["need_truck"], need_truck_leg=V2["need_truck_leg"])


def panhandle(parts):
    """Leave Ohio by the state-owned Columbus to Mingo Junction line (map/geo.json) instead of I-70, then down the Ohio River bank to the Wheeling bridge. $M, line only."""
    pts = json.load(open(os.path.join(os.path.dirname(W), "map/geo.json")))["lines"]["panhandle"]["points"]
    hav = lambda a, b: 7917.5 * math.asin(math.sqrt(math.sin(math.radians(b[1] - a[1]) / 2) ** 2 + math.cos(math.radians(a[1])) * math.cos(math.radians(b[1])) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2))
    L = sum(hav(a, b) for a, b in zip(pts, pts[1:])) + hav(pts[-1], (-80.7245, 40.0577)); bend = 1.05                    # the map points cut corners; 5% more track (guess)
    # beside the working track, land already the state's: farmland price less the land, plus one river bridge mile
    land = [120 * 5280 / 43560 * v["land"] * v["land_times"] * (1 + v["setup"]) * v["extras"] / 1e6 for v in K.V]
    way = [L * bend * (KIND["beside"][q] - land[q]) + VIADUCT[q] * .5 for q in range(3)]
    i70 = [sum(p["line_musd"][q] for p in parts[:3]) for q in range(3)]
    return dict(miles=round(L * bend, 1), line_musd=[round(x) for x in way], i70_to_the_same_place_musd=i70, i70_miles=sum(p["miles"] for p in parts[:3]))


def sooner():
    """Boxes by the train that runs today to Rickenbacker, then our cars across Ohio. $ a box, port to a factory door 60 miles from the yard."""
    s = {v: MA["swarm"](v, MA["LIKE"], "I-71" if v < 10000 else "whole", line=60) for v in (6000, 10000)}
    far = 531 + 60
    return dict(yard_spare_a_day=round((410000 - RICK) / DAYS), train=TRAIN, truck_all_the_way=[round(truck(far, q)) for q in range(3)], train_then_truck=[round(TRAIN[q] + LEG[q]) for q in range(3)],
                our_60_miles={v: {k: round(float(np.ravel(s[v][k])[0])) for k in ("a", "ap", "b")} for v in s}, train_then_our_car={v: round(TRAIN[1] + float(np.ravel(s[v]["b"])[0])) for v in s},
                model_as_is_530_miles={v: round(float(np.ravel(MA["swarm"](v, MA["LIKE"], "I-71", line=530)["b"])[0])) for v in (6000, 10000)})


if __name__ == "__main__":
    routes = main()
    rows, tot, eq = riders()
    print("\nWHO WOULD RIDE, boxes a day both ways, low / likely / high")
    for r in rows: print(f"  {r['what']:55s} on the road or rail {r['pool']}   ours {r['ours']}")
    print(f"  all: {tot}; as full-length trips: {eq}")
    N = routes["nj_i70_i76_i78"]; V = N["_"][5]
    price_all = [V["fix"][q] / DAYS / max(eq[2 - q], 1) + V["b"][q] for q in range(3)]
    print(f"  every box would have to pay ${price_all[1]:,.0f} (low ${price_all[0]:,.0f}, high ${price_all[2]:,.0f}) to pay the line back; a truck costs ${V['truck'][1]:,}, a train box about ${TRAIN[1]}")
    R, z, cells, S, C, V = N["_"]
    parts, npts = stretches(R, z, cells); print(f"\nTHE CHOSEN ROUTE, stretch by stretch ({npts} points in route.geojson)")
    for r in parts: print(f"  {r['name']:45s} {r['miles']:6.1f} mi, steepest mile {r['steepest_mile_pct']:.1f}%, tunnels {r['tunnel_miles']:.2f} mi, line ${r['line_musd'][1]:,}M ({r['line_musd'][0]:,} to {r['line_musd'][2]:,}), power ${r['power_musd'][1]:,}M")
    short = [partial(R, z, S, m, n) for m, n in ((196.0, "Columbus to New Stanton, south of Pittsburgh"), (372.0, "Columbus to Harrisburg"), (440.0, "Columbus to the Lehigh Valley"))]
    for x in short: print(f"  stop early: {x['name']} {x['miles']} mi, ${x['total_musd'][1]/1000:.1f}B, needs {x['need_truck']} a day against a truck, {x['need_truck_leg']} if each box also needs a truck leg")
    ph = panhandle(parts); print("  or leave Ohio on the state-owned line", json.dumps(ph))
    tot_pool = [sum((r["pool"][q] * (.62 if r["trip"] == "about 330 miles" else 1)) for r in rows) for q in range(3)]
    print(f"  every box and truck that fits, all of them, as full-length trips: {[round(x) for x in tot_pool]} a day; needed {V['need_truck']}")
    OUT["panhandle"] = ph; OUT["whole_pool_full_length"] = [round(x) for x in tot_pool]
    at = lambda n: V["fix"][1] / DAYS / n + V["b"][1]
    five = {n: round(at(n)) for n in (1000, 1332, 2500, 5000, 6000, 10000)}; print("  price a box end to end if this many ride a day:", five, "; truck", V["truck"][1])
    OUT["price_by_riders"] = five; OUT["model_line_miles_charged_times"] = round(227 / 135.1, 2)
    # what a skeptic would change, one at a time: boxes a day needed against a truck
    run = V["b"][1]; carmile = (val("car_with_engine", 1) - val("engine_out", 1) + val("battery_in", 1) + 2000) * crf(.05, val("car_years", 1)); cb = S["miles"] * (1 + EMPTY[1])
    hard = run + carmile * cb * (1 / 101200 - 1 / V["car_miles_year"])                    # cars work only as hard as in the Ohio model, 101,200 miles a year
    robot = R["miles"] / (1 - .17) * (val("truck_mile", 1) - val("driver_mile", 1) + val("robot_later", 1)) + .6 * 60    # a driverless truck at the later $0.25 fee, the money engineer's formula
    nd = lambda price, b: round(V["fix"][1] / DAYS / (price - b))
    tests = {"as planned": nd(V["truck"][1], run), "cars work no harder than in Ohio": nd(V["truck"][1], hard), "truck at October 2026 market rate, $3.58 a mile": nd(3.58 * R["miles"], run),
             "against a driverless truck, $0.25 a mile fee": nd(robot, run), "no tunnels or mountains cost (line at farmland price)": nd(V["truck"][1], run) - round((parts[4]["line_musd"][1] - 17.8 * parts[4]["miles"]) * 1e6 * crf(.05, 40) / DAYS / (V["truck"][1] - run)),
             "raised city end left out, truck the last 15 miles": round((V["fix"][1] - parts[-1]["line_musd"][1] * 1e6 * crf(.05, 40)) / DAYS / (V["truck"][1] - 258 - run))}
    print("  needed a day if:", tests); OUT["sensitivity"] = tests; OUT["driverless_truck"] = round(robot)
    sn = sooner(); print("\nSOONER", json.dumps(sn))
    OUT["stretches"] = parts; OUT["stop_early"] = short; OUT["sooner"] = sn
    OUT["routes"] = {k: {a: b for a, b in v.items() if a != "_"} for k, v in routes.items()}
    OUT["riders"] = dict(rows=rows, total=tot, full_length=eq, price_to_pay_back=[round(x) for x in price_all])
    json.dump(OUT, open(os.path.join(H, "sea.json"), "w"), indent=1, default=float)
