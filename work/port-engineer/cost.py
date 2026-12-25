"""Slide port: what one row costs to build, what one loading spot costs, and what one slide costs.
Run: python3 work/port-engineer/cost.py

A row is one machine, its stands, landings, slab and siding track. Every price is (low, likely, high) with a link or the word guess.
"""
import json
import os
import random

import forces
import spots
from design import BOX, HERE, LANDING, PITCH, SLOT
from spots import PER_ROW

TERRAPIN = "https://terrapincg.com/news/loading-dock-equipment-cost-per-door-2026"
VENTION = "vention.com part prices, found by the port-safety-cost helper"
IOWA = "https://iowadot.gov/media/12889/download"
MNDOT = "https://www.dot.state.mn.us/passengerrail/mwrri/files/Appendix%20E-Cost%20Estimating%20Methodology.pdf"
MIAMI = "Miami County, Ohio bid tab, May 2026, found by the port-safety-cost helper"

SLAB_WIDE_FT, SLAB_THICK_FT = 224 / 12, 1.5        # one slab under the track and the carts, x = -60 to 164 in
PLATFORM_SQFT = (PITCH - BOX["y"]) / 12 * (BOX["x"] + 12) / 12

# price per unit: (low, likely, high), where it is from
P = {
    "steel_lb": ((5, 8, 12), "$/lb, welded and machined steel, painted, put up", "guess"),
    "drives": ((80e3, 140e3, 220e3), "$ a machine: 8 motors, 6 screw jacks, gears, chains, battery", "guess"),
    "senses": ((90e3, 160e3, 280e3), "$ a machine: control computer, cameras, 8 safety scanners at $4,051, wiring", "guess; scanners " + VENTION),
    "design_share": ((50e3, 100e3, 200e3), "$ a machine: its share of design and load tests, over about 300 machines", "guess"),
    "cart_rail_ft": ((60, 100, 160), "$/ft of cart rail, bolted down", "guess"),
    "concrete_cy": ((516, 850, 1400), "$/cubic yard, in place", MIAMI),
    "rebar_lb": ((1.5, 1.9, 2.4), "$/lb, in place", MIAMI),
    "track_ft": ((180, 246, 400), "$/ft of siding track, $1.3 million a mile", IOWA),
    "switch": ((133e3, 200e3, 280e3), "$ a track switch; $133,000 in 2010, then a guess for prices since", MNDOT),
    "posts": ((8e3, 15e3, 25e3), "$ a stand: four posts, turning locks, lock sensors", "guess"),
    "platform_sqft": ((60, 90, 140), "$/sq ft of raised landing", "guess"),
    "wall_door": ((4500, 6500, 8800), "$ an insulated door", TERRAPIN),
    "shutter": ((12e3, 18e3, 28e3), "$ a fast fabric door, used as the shutter toward the box", TERRAPIN),
    "plate": ((9e3, 12e3, 16e3), "$ a hinged plate that bridges to the box (pit leveler price)", TERRAPIN),
    "locks_lights": ((4800, 9000, 14800), "$ a landing: two sets of controls and lights", TERRAPIN),
    "gate": ((2823, 2823, 3500), "$ a fence gate with a safety lock", VENTION),
    "fence_ft": ((40, 70, 120), "$/ft of 6 ft fence", "guess"),
    "extra": ((0.15, 0.25, 0.40), "added on top for site work, drains, power hookup and surprises", "guess"),
}
MONEY = ((0.035, 0.045, 0.06), (30, 25, 20))       # interest the state pays, years to pay back. Guess
UPKEEP = (0.03, 0.04, 0.05)                         # of the machine's price each year. Guess: a search summary gave 3 to 5% for reach stackers
TURNS = (6.0, 4.0, 2.0)                             # boxes through each stand on a working day. Guess: a 10 hour day, 2 h a box, 80% used
DAYS = (330, 300, 260)                              # working days a year. Guess
ROW_WATCH = (20e3, 40e3, 80e3)                      # $ a row a year: its share of one person watching many rows, and call-outs. Guess
KWH_PRICE = (0.07, 0.09, 0.12)                      # $/kWh. Guess


def row(price, stands, cart_steel_lb, paired=False):
    """Cost of one row in dollars, split into parts. Paired: two stands share one landing and boxes are sorted by which way their doors face."""
    lands = stands / 2 + 1 if paired else stands + 1
    length = (stands * (BOX["y"] + 2 * SLOT) + lands * LANDING) / 12
    cy = length * SLAB_WIDE_FT * SLAB_THICK_FT / 27
    parts = {
        "Machine: two carts with arms": 2 * cart_steel_lb * price["steel_lb"] + price["drives"] + price["senses"] + price["design_share"],
        "Slab, with steel": cy * (price["concrete_cy"] + 100 * price["rebar_lb"]),
        "Cart rails": 2 * length * price["cart_rail_ft"],
        "Siding track and two switches": (length + 400) * price["track_ft"] + 2 * price["switch"],
        "Stands": stands * price["posts"],
        "Landings with doors, shutters, plates": lands * (PLATFORM_SQFT * price["platform_sqft"] + price["wall_door"] + 2 * price["shutter"] + 2 * price["plate"] + price["locks_lights"]),
        "Fence and gates": (length * 2 + 60) * price["fence_ft"] + (lands + 2) * price["gate"],
    }
    parts["Site work and surprises"] = sum(parts.values()) * price["extra"]
    return parts


def yearly(total, machine, k, kwh):
    r, years = MONEY[0][k], MONEY[1][k]
    pay = total * r / (1 - (1 + r) ** -years)
    slides = PER_ROW[1] * TURNS[k] * 2 * DAYS[k]
    return (pay + machine * UPKEEP[k] + ROW_WATCH[k]) / slides + kwh * KWH_PRICE[k], slides


def main(n=20000):
    f = quiet(forces.main)
    steel = f["cart_lb"] - forces.BALLAST_LB
    n_st = PER_ROW[1]
    cols = [row({k: v[0][i] for k, v in P.items()}, n_st, steel) for i in range(3)]
    print(f"ONE ROW: one machine, {n_st} stands, {n_st + 1} landings, {n_st * PITCH / 12:,.0f} ft long, thousands of dollars")
    print("                                              low   likely     high")
    for k in cols[0]:
        print(f"  {k:<40s} {cols[0][k] / 1e3:8,.0f} {cols[1][k] / 1e3:8,.0f} {cols[2][k] / 1e3:8,.0f}")
    tot = [sum(c.values()) for c in cols]
    print(f"  {'Total':<40s} {tot[0] / 1e3:8,.0f} {tot[1] / 1e3:8,.0f} {tot[2] / 1e3:8,.0f}")
    rng = random.Random(3)
    sims = sorted(sum(row({k: rng.triangular(v[0][0], v[0][2], v[0][1]) for k, v in P.items()}, n_st, steel).values()) for _ in range(n))
    p10, p50, p90 = sims[n // 10], sims[n // 2], sims[n * 9 // 10]
    print(f"\n  With prices moving on their own the row lands between ${p10 / 1e6:.1f} and ${p90 / 1e6:.1f} million 8 times in 10, middle ${p50 / 1e6:.1f} million")
    spot = [tot[0] / n_st, p50 / n_st, tot[2] / n_st]
    print(f"  COST PER LOADING SPOT, one stand with its share of the row: low ${spot[0]:,.0f}, likely ${spot[1]:,.0f}, high ${spot[2]:,.0f}")
    pair = sum(row({k: v[0][1] for k, v in P.items()}, n_st, steel, True).values())
    print(f"  Cheaper layout: stands in pairs that share a landing, ${(tot[1] - pair) / n_st:,.0f} less a spot. The port must then sort boxes by which way their doors face")
    each = [yearly(t, sum(v for k, v in c.items() if k.startswith("Machine")), i, f["kwh"]) for i, (t, c) in enumerate(zip(tot, cols))]
    print("\nCOST PER SLIDE, one box on or off, state money paid back over 20 to 30 years")
    for name, (e, sl) in zip(("low", "likely", "high"), each):
        print(f"  one busy row, {name:<7s} ${e:6.2f}   with {sl:,.0f} slides a year")
    sp, per_day = quiet(spots.main), spots.boxes()
    state = []
    for i, k in enumerate(("low", "likely", "high")):
        r, years = MONEY[0][i], MONEY[1][i]
        machine = sum(v for kk, v in cols[i].items() if kk.startswith("Machine"))
        bill = sp["stands"][k] * spot[i]
        year = bill * r / (1 - (1 + r) ** -years) + sp["machines"][k] * (machine * UPKEEP[i] + ROW_WATCH[i])
        slides = per_day * 365 * (4, 3, 2)[i]
        state.append((bill, year / slides + f["kwh"] * KWH_PRICE[i]))
        print(f"  all Ohio, {k:<7s}     ${state[-1][1]:6.2f}   {sp['stands'][k]:,.0f} stands, ${bill / 1e9:.1f} billion to build")
    print("  Use the all-Ohio line in the freight price: stands are built for the busiest hours, so many sit empty on a slow day")
    small = row({k: v[0][1] for k, v in P.items()}, 1, steel)
    print(f"\n  A factory with only one stand would pay ${sum(small.values()) / 1e6:.1f} million for it, which is why small shops share a public port")
    print("  Not in here: land, the plant's own building, moving the 480 volt supply to the fence, taxes")
    out = dict(row=dict(low=p10, likely=p50, high=p90), stand=dict(zip(("low", "likely", "high"), spot)), paired_saving=(tot[1] - pair) / n_st,
               slide=dict(zip(("low", "likely", "high"), (x[1] for x in state))), state_bill=dict(zip(("low", "likely", "high"), (x[0] for x in state))), busy_row_slide=[e[0] for e in each], one_stand_alone=sum(small.values()), parts={k: [c[k] for c in cols] for k in cols[0]})
    json.dump(out, open(os.path.join(HERE, "cost_result.json"), "w"), indent=1)
    return out


def quiet(fn):
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return fn()


if __name__ == "__main__":
    main()
