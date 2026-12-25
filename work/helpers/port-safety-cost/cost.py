"""What one slide-port loading spot costs, and what one shared public port costs, built up from parts.

Run: python3 cost.py          Needs only Python 3 and safety.py beside it. Takes a few seconds.

Every price is (low, likely, high) with a link to a page that was opened on December 24 or 25, 2026, or the
word guess. Low, likely and high in the answers are the 5%, middle and 95% results of 20,000 random draws,
each part drawn between its own low and high. The plain sum of the likely column is printed beside them.

The spot priced here is the port engineer's draft of December 25, 2026 (work/port-engineer/report.md): two
arms pin into the end holes of the box's bottom corners, lift it and carry it sideways onto four posts.
NOT counted: the track, its switches (public port: counted, as a guess), land at a factory, the factory's
own building work, and the power line to the site.
"""
import json
import os
import random
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import safety as SAFE  # noqa: E402  the sums that size the fence and the spacing

with open(os.path.join(HERE, "..", "..", "..", "spec", "numbers.json"), encoding="utf-8") as f:
    SPEC = json.load(f)
n = lambda k: SPEC[k]["value"]

random.seed(7)
DRAWS = 20_000
tri = lambda t: t if isinstance(t, (int, float)) else random.triangular(t[0], t[2], t[1])
mid = lambda t: t if isinstance(t, (int, float)) else t[1]
crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1)   # yearly payment per dollar borrowed

# ------------------------------------------------------------------ sources (pages opened)
BID = "Ohio county bridge bids, May 2026: https://www.miamicountyohio.gov/wp-content/uploads/2026/05/Swailes-Bridge-02.48-Replacement-Project-Bid-Tab.pdf"
FENCE = "https://vention.com/designs/fenced-safety-perimeter-with-front-infeed-260230"
CURTAIN = "https://vention.com/parts/datalogic-light-curtain-kit-750mm-safety-module-compatible-1750"
SCANNER = "https://vention.com/parts/keyence-laser-area-scanner-parent-stand-alone-1870"
SHELL = "http://terrapincg.com/news/pre-engineered-metal-building-cost-per-square-foot-usa"
WAGE = "https://www.bls.gov/regions/midwest/news-release/2026/occupationalemploymentandwages_toledo_20260721.htm"
MODEL = "sim/costs.py (the project's own cost model)"

# ------------------------------------------------------------------ unit prices
CONCRETE_CY = (516, 650, 1400)      # $ a cubic yard in place: abutment seat 516-675, pier wall 650-925, wingwalls 948-1,400. BID
REBAR_LB = (1.50, 1.90, 2.40)       # $ a lb in place. BID
BASE_CY = (70, 95, 110)             # $ a cubic yard, 9 in stone base. BID
DIG_CY = (10, 25, 28)               # $ a cubic yard, excavation. BID
FILL_CY = (13, 15, 40)              # $ a cubic yard, embankment. BID
ASPHALT_CY = (262, 300, 384)        # $ a cubic yard, asphalt courses. BID
RAIL_FT = (27, 90, 155)             # $ a ft: highway guardrail 27, bridge railing 150-155; the middle is a guess. BID
STEEL_LB = (2.50, 4.00, 6.00)       # $ a lb of welded machine steel, set in place: guess. Floor: plain steel piles at $61-65 a ft of 53 lb = $1.15-1.23 a lb. BID
FENCE_FT = tuple(round(k * 14945.72 / (2 * (5.029 + 6.089)) / 3.28084) for k in (0.7, 1.0, 1.5))
#                                     $ a ft of 7 ft fence with its gates: $14,945.72 for a 5.029 x 6.089 m pen. FENCE. The 0.7 and 1.5 are guesses.
CURTAIN_EACH = 1643.72              # $ for a 750 mm tall safety light curtain. CURTAIN
SCANNER_EACH = 4050.71              # $ for a safety laser scanner with 8.4 m reach, indoor. SCANNER
SHELL_SF = (18, 30, 49)             # $ a square foot, steel building shell put up; the middle is a guess. SHELL
WAGE_HR = 24.08                     # $ an hour, lift-truck drivers, Toledo, May 2025. WAGE
PAVE_SF = tuple(a / 54 + b / 36 + d * 15 / 12 / 27 for a, b, d in zip(ASPHALT_CY, BASE_CY, DIG_CY))
#                                     $ a square foot of truck paving: 6 in asphalt on 9 in stone, 15 in dug out. BID

# ------------------------------------------------------------------ one loading spot
ZONE_FT = SAFE.ZONE_FT              # fenced length along the track, from safety.py
DEEP_FT = 23.5 + 8                  # ft: 23.5 on the port side (port engineer's draft) + 8 on the far side of the track (guess)
FENCE_WALL_FT = 2 * (ZONE_FT + DEEP_FT) - 2 * 12 - ZONE_FT   # the factory wall stands in for the back run; two 12 ft track openings
FENCE_FREE_FT = 2 * (ZONE_FT + DEEP_FT) - 2 * 12
CONCRETE_LIKELY = (2 * 8 * 16 * 4 + 4 * 3 * 3 * 3 + 50 * 18 * 0.75) / 27   # two arm footings, four post pads, a 9 in slab: guess at sizes

# (group, part, how many, price each, S = sourced price / G = guess / M = sourced price times a guessed amount, note)
SPOT = [
 ("ground", "Concrete: arm footings, post pads, slab", (0.7 * CONCRETE_LIKELY, CONCRETE_LIKELY, 1.5 * CONCRETE_LIKELY), CONCRETE_CY, "M", "cubic yards; " + BID),
 ("ground", "Reinforcing steel in it", (4500, 150 * CONCRETE_LIKELY, 20000), REBAR_LB, "M", "lb, at 150 lb a cubic yard (guess); " + BID),
 ("ground", "Stone base under the slab", (20, 25, 35), BASE_CY, "M", "cubic yards; " + BID),
 ("ground", "Digging", (100, 140, 200), DIG_CY, "M", "cubic yards; " + BID),
 ("arms", "Steel in the two arms, carriages and rails", (16000, 28000, 44000), STEEL_LB, "G", "lb: guess, no drawing yet"),
 ("arms", "Four posts the box rests on", (2000, 4000, 8000), STEEL_LB, "G", "lb: guess"),
 ("arms", "Oil pump unit, about 25 kW", 1, (8000, 15000, 28000), "G", "guess; 10 hp units showed at $7,229 to $14,026 in search results whose pages would not open"),
 ("arms", "Lift cylinders and valves", 4, (1500, 3000, 6000), "G", "guess"),
 ("arms", "Sideways drives: motor, gearbox, brake, rack", 2, (8000, 15000, 25000), "G", "guess"),
 ("arms", "Pins with 'pin home' switches", 4, (1000, 2500, 5000), "G", "guess"),
 ("arms", "Weight sensors", 4, (800, 1500, 3000), "G", "guess"),
 ("controls", "Control cabinet: computer, screen, motor drives, wiring", 1, (15000, 25000, 40000), "G", "guess"),
 ("controls", "Sensors that find the car and the box corners", 1, (3000, 6000, 12000), "G", "guess"),
 ("controls", "Radio and network link to the swarm", 1, (2000, 5000, 10000), "G", "guess"),
 ("safety", "Fence 7 ft high with two gates", (0.95 * FENCE_WALL_FT, FENCE_WALL_FT, FENCE_FREE_FT), FENCE_FT, "S", "ft, sized by safety.py; " + FENCE),
 ("safety", "Locks that hold the gates shut until standstill", 2, (600, 1000, 1500), "G", "guess"),
 ("safety", "Light curtains across the track, two openings", (2, 4, 6), CURTAIN_EACH, "S", "two stacked at each opening is likely; " + CURTAIN),
 ("safety", "Sensors that switch a curtain off while a car passes", 2, (300, 500, 1000), "G", "guess"),
 ("safety", "Floor scanners", (2, 3, 4), tuple(k * SCANNER_EACH for k in (1.0, 1.5, 2.5)), "M", "indoor price times 1 to 2.5 for an outdoor, cold-proof one (guess); " + SCANNER),
 ("safety", "Stop buttons", 6, (100, 150, 250), "G", "guess"),
 ("safety", "Safety computer and relays", 1, (1500, 3000, 5000), "G", "guess"),
 ("safety", "Lights, horn, signs, paint", 1, (1000, 2000, 4000), "G", "guess"),
 ("safety", "Railing on open edges", (30, 40, 60), RAIL_FT, "M", "ft; " + BID),
 ("safety", "Powered gate where the box meets the wall", 1, (8000, 15000, 30000), "G", "guess"),
 ("weather", "Roof over the spot", (1500, round(ZONE_FT * 32), 2500), SHELL_SF, "M", "square feet; " + SHELL),
 ("weather", "Heat for pins, rails and walkways", 1, (5000, 15000, 30000), "G", "guess"),
]
FIT = (0.30, 0.40, 0.60)        # fitting, wiring and start-up, as a share of arms + controls + safety: guess
DESIGN = (0.10, 0.15, 0.25)     # design and safety sign-off, with the stop time measured on site: guess
SPARE = (0.10, 0.20, 0.30)      # set aside for surprises: guess
LONG_LIVED = ("ground", "weather")   # paid off over 40 years at 4%, like the track in sim/costs.py; the rest over 15 years at 5%
RATE_LONG, YEARS_LONG, RATE_SHORT, YEARS_SHORT = 0.04, 40, 0.05, 15   # 15 years is a guess; sim/costs.py uses 5% over 12 for cars

def spot_draw(f=tri):
    g = {}
    for group, _, qty, price, _, _ in SPOT:
        g[group] = g.get(group, 0) + f(qty) * f(price)
    fit = f(FIT) * (g["arms"] + g["controls"] + g["safety"])
    soft = (1 + f(DESIGN)) * (1 + f(SPARE))
    longp = sum(g[k] for k in LONG_LIVED) * soft
    total = (sum(g.values()) + fit) * soft
    return total, longp

def yearly(total, longp, upkeep):
    return longp * crf(RATE_LONG, YEARS_LONG) + (total - longp) * crf(RATE_SHORT, YEARS_SHORT) + upkeep

# ------------------------------------------------------------------ one shared public port
BAYS = 2                          # loading spots, one entered by road trailer from each end
LEAD_FT = 150                     # ft of siding beyond the spots at each end, to the switch: guess
PORT = {  # all guesses unless a source is named
 "longer_arms": (40000, 80000, 140000),   # $ a spot: arms that reach 10 ft further to the truck slot and lift about 10 in
 "yard_sf": (25000, 35000, 50000),        # square feet of truck paving
 "shed_sf": (6000, 8000, 10000),          # square feet of shared shed for part loads
 "shed_fit_sf": (10, 20, 35),             # $ a square foot on top of the shell: floor, lights, heat
 "dock_doors": 6, "dock_door": (15000, 25000, 40000),   # $ a door with leveler and truck lock
 "track_ft": (300, 600, 1200),            # $ a ft of siding on slab: the line engineer's number should replace this
 "switch": (250000, 400000, 700000),      # $ each, two of them: the line engineer's number should replace this
 "site": (100000, 200000, 400000),        # $: gate kiosk, outer fence, lights, cameras, small office
 "tractor": (90000, 130000, 180000),      # $: one yard tractor
 "trailers": 6, "trailer": (12000, 20000, 30000),       # $ each: the port's own road trailers for boxes
 "acres": (2.0, 3.5, 5.0), "acre": (30000, 75000, 150000),
 "people": (2, 2, 3),                     # on site while open
 "hours": (10, 12, 16),                   # open hours a day
 "burden": (1.3, 1.4, 1.5),               # pay plus benefits and overhead, times the wage
 "upkeep": (0.02, 0.03, 0.05),            # share of the build cost a year
 "other": (20000, 40000, 80000),          # $ a year: power, snow, insurance
 "car_visit_min": (6, n("berth_minutes"), 20),   # minutes: spec/numbers.json has 12 as a guess
 "trailer_min": (3, 5, 8),                # minutes to back a trailer in and pull it out
 "wait_min": (5, 15, 45),                 # minutes a box waits in the bay for its car or its trailer
 "use": (0.24, 0.40, 0.60),               # share of open time a bay is working: 0.6 is spec/check.py's best, 0.24 is that with a 2.5x rush
}
DAYS = 300                        # working days a year, as in sim/costs.py

def slot_cost(floor_in, f=tri):
    """Raise the truck slot so a road trailer's deck meets the box floor: fill, two curb walls, paving, one ramp at 5%."""
    h = max(0.0, (floor_in + SAFE.RAIL_TO_GROUND_IN - SAFE.CHASSIS_DECK_IN) / 12)
    ramp = h / 0.05
    fill = 14 * (ZONE_FT * h + ramp * h / 2) / 27
    walls = 2 * ZONE_FT * h * 1 / 27
    return fill * f(FILL_CY) + walls * f(CONCRETE_CY) + 14 * (ZONE_FT + ramp) * f(PAVE_SF)

def port_draw(floor_in, f=tri):
    P = PORT
    spots = [spot_draw(f) for _ in range(BAYS)]
    soft = (1 + f(DESIGN)) * (1 + f(SPARE))
    arms = BAYS * f(P["longer_arms"]) * (1 + f(FIT)) * soft
    slot = BAYS * slot_cost(floor_in, f) * soft
    yard = f(P["yard_sf"]) * f(PAVE_SF) * soft
    shed = (f(P["shed_sf"]) * (f(SHELL_SF) + f(P["shed_fit_sf"])) + P["dock_doors"] * f(P["dock_door"])) * soft
    track_ft = BAYS * SAFE.PITCH_FT + 2 * LEAD_FT
    track = (track_ft * f(P["track_ft"]) + 2 * f(P["switch"])) * soft
    site = f(P["site"]) * soft
    wheels = f(P["tractor"]) + P["trailers"] * f(P["trailer"])
    land = f(P["acres"]) * f(P["acre"])
    parts = {"the loading spots": sum(s[0] for s in spots), "longer arms": arms, "raised truck slots": slot, "truck yard paving": yard,
             "shared shed and dock doors": shed, "siding track and two switches": track, "gate, fence, lights, office": site,
             "yard tractor and six trailers": wheels, "land": land}
    build = sum(parts.values())
    longp = sum(s[1] for s in spots) + slot + yard + shed + track + site
    staff = f(P["people"]) * f(P["hours"]) * DAYS * WAGE_HR * f(P["burden"])
    run = staff + f(P["upkeep"]) * build + f(P["other"])
    pay = longp * crf(RATE_LONG, YEARS_LONG) + land * RATE_LONG + (build - longp - land) * crf(RATE_SHORT, YEARS_SHORT)
    minutes = f(P["car_visit_min"]) + f(P["trailer_min"]) + f(P["wait_min"])
    boxes = BAYS * f(P["hours"]) * 60 / minutes * f(P["use"])
    return {"build": build, "run": run, "pay": pay, "boxes": boxes, "parts": parts, "staff": staff, "minutes": minutes, "track": track}

def lmh(xs):
    xs = sorted(xs)
    return xs[len(xs) // 20], st.median(xs), xs[-len(xs) // 20]

money = lambda x: f"${x / 1e6:.2f}M" if x >= 1e6 else f"${x / 1e3:,.0f}k" if x >= 1e4 else f"${x:,.0f}"

def results(floor_in=None):
    """Everything the report and the drawing use, worked out once."""
    floor_in = n("box_floor_in") if floor_in is None else floor_in
    random.seed(7)
    spot = [spot_draw() for _ in range(DRAWS)]
    port = [port_draw(floor_in) for _ in range(DRAWS)]
    spots_state = 2 * n("boxes_per_day") / 24 * 2.5 / (60 / n("berth_minutes") * 0.6)   # spec/check.py's sum with the lead's 2.5x rush
    slides_year = 2 * n("boxes_per_day") / spots_state * DAYS
    per_slide = [yearly(t, lp, random.triangular(0.02, 0.06, 0.04) * t + random.triangular(500, 4000, 1500)) / slides_year for t, lp in spot]
    return {"floor_in": floor_in, "spot": lmh([s[0] for s in spot]), "spot_plain": spot_draw(mid)[0],
            "spots_state": spots_state, "slides_day": slides_year / DAYS, "per_slide": lmh(per_slide),
            "port": lmh([p["build"] for p in port]), "port_plain": port_draw(floor_in, mid),
            "boxes": lmh([p["boxes"] for p in port]), "run": lmh([p["run"] for p in port]),
            "price_full": lmh([(p["run"] + p["pay"]) / (p["boxes"] * DAYS) for p in port]),
            "price_run": lmh([p["run"] / (p["boxes"] * DAYS) for p in port]),
            "year_full": st.median([p["run"] + p["pay"] for p in port]),
            "track_share": st.median([p["track"] / p["build"] for p in port])}

def main():
    R = results()
    print("ONE LOADING SPOT AT A FACTORY WALL, part by part (likely column; S = sourced price, M = sourced price x guessed amount, G = guess)")
    by, tag = {}, {"S": 0.0, "M": 0.0, "G": 0.0}
    for group, part, qty, price, src, note in SPOT:
        x = mid(qty) * mid(price)
        by[group] = by.get(group, 0) + x
        tag[src] += x
        print(f"  {src} {group:8s} {part:52s} {mid(qty):>9,.0f} x ${mid(price):>9,.2f} = {money(x):>8s}   {note}")
    parts = sum(by.values())
    fit = mid(FIT) * (by["arms"] + by["controls"] + by["safety"])
    print(f"  G {'':8s} {'Fitting, wiring and start-up, 40% of arms, controls and safety':52s} {'':23s} = {money(fit):>8s}   guess")
    print(f"  G {'':8s} {'Design and safety sign-off 15%, then 20% set aside':52s} {'':23s} = {money((parts + fit) * (1.15 * 1.2 - 1)):>8s}   guess")
    print("  by group: " + ", ".join(f"{k} {money(v)}" for k, v in by.items()))
    print(f"  of the parts' {money(parts)}: sourced price {tag['S'] / parts:.0%}, sourced price x guessed amount {tag['M'] / parts:.0%}, guess {tag['G'] / parts:.0%}")
    lo, li, hi = R["spot"]
    print(f"\nONE LOADING SPOT: low {money(lo)}, likely {money(li)}, high {money(hi)}   (plain sum of the likely column: {money(R['spot_plain'])})")
    print(f"  the state needs {R['spots_state']:.0f} spots at a 2.5x rush: {money(lo * R['spots_state'])} to {money(hi * R['spots_state'])}, likely {money(li * R['spots_state'])}")
    a, b, c = R["per_slide"]
    print(f"  each spot then makes {R['slides_day']:.1f} moves a day; paid off at 4% over 40 years (ground, roof) and 5% over 15 (machines), with upkeep: ${a:.0f}, ${b:.0f}, ${c:.0f} a move (low, likely, high)")
    print(f"  sim/costs.py allows $20, $50, $100 a move. If a box holds a spot for an hour, not {n('berth_minutes')} minutes, five times the spots are needed: about ${b * 5:.0f} a move")

    print(f"\nONE SHARED PUBLIC PORT, {BAYS} loading spots, box floor {R['floor_in']} in above the rail (likely column)")
    plain = R["port_plain"]
    for k, v in plain["parts"].items():
        print(f"  {k:34s} {money(v):>8s}")
    lo, li, hi = R["port"]
    print(f"ONE PUBLIC PORT: low {money(lo)}, likely {money(li)}, high {money(hi)}   (plain sum of the likely column: {money(plain['build'])})")
    print(f"  siding track and switches are {R['track_share']:.0%} of that, and both prices are guesses the line engineer should replace")
    other = results(46 if R["floor_in"] != 46 else 64)
    print(f"  with the box floor at {other['floor_in']} in: low {money(other['port'][0])}, likely {money(other['port'][1])}, high {money(other['port'][2])} (only the raised truck slot changes)")
    a, b, c = R["boxes"]
    print(f"  boxes a day: low {a:.0f}, likely {b:.0f}, high {c:.0f}   (plain: {plain['minutes']:.0f} minutes a box, {mid(PORT['hours'])} hours open, bays working {mid(PORT['use']):.0%} of the time)")
    a, b, c = R["run"]
    print(f"  running cost a year: low {money(a)}, likely {money(b)}, high {money(c)} (staff likely {money(plain['staff'])})")
    a, b, c = R["price_full"]
    print(f"  price a box if users pay for everything: low ${a:.0f}, likely ${b:.0f}, high ${c:.0f}")
    a2, b2, c2 = R["price_run"]
    print(f"  price a box if the state pays for building it, as it does for roads: low ${a2:.0f}, likely ${b2:.0f}, high ${c2:.0f}")
    print(f"  to get the full price down to the $50 a move that sim/costs.py allows, the port needs about {R['year_full'] / DAYS / 50:.0f} boxes a day")
    return R

if __name__ == "__main__":
    main()
