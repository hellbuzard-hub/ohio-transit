"""What the line costs: quantities from the drawings times unit prices, as low, likely and high. 2026 dollars.

Run: python3 work/line-engineer/costs.py           Needs numpy. Writes costs.csv (every stretch) and prints the summary.
All three figures add up all the lows, all the likelies, or all the highs, so the true spread is narrower than low to high.
Left out: the superconducting power cable and its cooling, the power strips and substations (power-engineer), cars, and the ports themselves.
"""
import csv
import os
import sys

import bridges
import corridor as c
import farmland
import hazards

HERE = os.path.dirname(os.path.abspath(__file__))
IOWA = "https://iowadot.gov/media/12889/download"                       # Iowa DOT planning prices, 2026
OHIO = "https://ftp.dot.state.oh.us/pub/contracts/Attach/LIC-95445/REFERENCE%20FILES/LIC-95445-(260041)_BidTab.pdf"     # Ohio DOT bids, February 2026
ARK = "https://media.ark.org/ardot/2025-CPM-Report.pdf"                 # Arkansas DOT, revised January 2026
MO = "https://epg.modot.org/forms/general_files/DE/Cost_Estimate_Guide_for_Scoping.pdf"                                 # Missouri DOT, January 2026
MN10 = "https://www.dot.state.mn.us/passengerrail/mwrri/files/Appendix%20E-Cost%20Estimating%20Methodology.pdf"        # Midwest rail study, 2010
PIKE = "https://www.ohioturnpike.org/docs/default-source/Procurement/resultsd7ab89f6cc96651db1daff000092862f.pdf?sfvrsn=0"  # Ohio Turnpike bids, 2018
SLAB = "https://en.wikipedia.org/wiki/Ballastless_track"
USDA = "https://esmis.nal.usda.gov/sites/default/release-files/795999/land0726.txt"
INDEX = "https://news.constructconnect.com/infrastructure-construction-facing-major-cost-increases"

# key: (low, likely, high, unit, where it comes from)
P = {
    "rise_2010": (1.26, 1.68, 2.38, "times", f"2010 prices to 2026. Low: what track itself did between the 2010 study and Iowa 2026. Likely: 68% since 2021, {INDEX}. High: guess, halfway to the 3.36 the same index shows since 2003"),
    "track": (1.9e6, 1.9e6, 3.27e6, "$ per track-mile, stone", f"{IOWA}; high from https://www.freightwaves.com/news/commentary-do-you-want-to-build-a-freight-railroad, two tracks at $6.0M in 2020, x 1.68, less the add-ons"),
    "slab": (1.28, 1.30, 1.50, "times stone track", f"{SLAB}; high is a guess"),
    "wall": (165, 189, 300, "$ per ft of tall concrete barrier", f"{OHIO}: winner, second bid, and the second bid for one-sided barrier in a short run"),
    "wall_end": (5000, 5000, 7160, "$ per barrier end", OHIO),
    "screen": (173e3, 173e3, 198e3, "$ per mile, both sides, 2010", f"{MN10}: 6 ft and 10 ft chain link; ours is a 4 ft screen on the wall"),
    "fence": (173e3, 198e3, 198e3, "$ per mile, both sides, 2010", MN10),
    "dig": (9, 15, 28.5, "$ per cubic yard", f"{OHIO}: winner and second bid; likely is a guess between"),
    "move_earth": (9, 12.5, 25, "$ per cubic yard dug, hauled and packed", f"{OHIO}: winner's digging 9 plus fill 3.50; low and high are guesses"),
    "stone": (70, 72, 74, "$ per cubic yard of stone base", OHIO),
    "pipe24": (200, 318, 435, "$ per ft", OHIO),
    "inlet": (14000, 14500, 15000, "$ each, in the barrier", OHIO),
    "underdrain": (8, 9.4, 10.75, "$ per ft", OHIO),
    "bore": (630, 645, 660, "$ per ft bored under the lanes", OHIO),
    "signals": (339e3, 339e3, 339e3, "$ per mile of double track, 2010", MN10),
    "watch_wire": (5, 10, 20, "$ per ft of wall: break wire, cameras, radar", "guess"),
    "crossover": (563e3, 563e3, 563e3, "$ each, 2010", MN10),
    "turnout": (133e3, 133e3, 282e3, "$ each, slow switch (number 10), 2010; high uses the fast one", MN10),
    "gate": (25e3, 50e3, 100e3, "$ per emergency gate", "guess"),
    "clear_middle": (50e3, 150e3, 300e3, "$ per mile to take out cable barrier, signs and lights", "guess"),
    "bridge": (200, 340, 500, "$ per sq ft of deck", f"{MO} (typical), {ARK} (new bridge); high is a guess"),
    "bridge_over_traffic": (340, 500, 750, "$ per sq ft, curved, over open lanes", f"low {ARK}; others are guesses"),
    "river_bridge": (400, 600, 850, "$ per sq ft", f"{MO} (major river crossing); likely is what the highway's own bridge cost there, about $355 in 2010 to 2016 (https://en.wikipedia.org/wiki/Jeremiah_Morrow_Bridge), x 1.68"),
    "crash_wall": (600, 1100, 2000, "$ per cubic yard of concrete", "guess: the tall barrier works out at $490 to $560 a cubic yard, small formed walls at about twice that"),
    "pipe_check": (20e3, 50e3, 150e3, "$ per existing pipe strengthened", "guess"),
    "retaining": (71, 143, 166, "$ per sq ft of wall face, all in", f"{PIKE}: 71 to 99 in 2018; likely and high x 1.68"),
    "culvert": (215, 215, 215, "$ per sq ft of top", ARK),
    "raised": (17904, 17904, 17904, "$ per ft, two tracks on a raised structure, 2010", MN10),
    "local_road": (3.9e6, 3.9e6, 3.9e6, "$ per mile, two-lane rural road", ARK),
    "land": (10100, 10100, 10100, "$ per acre, Ohio cropland, 2026", USDA),
    "land_times": (1.5, 3, 5, "times the land price, for split farms and legal work", "guess"),
    "lane_shift": (10, 17, 30, "$ per sq ft of new pavement", f"likely: Iowa's $6.9M a mile to rebuild four lanes over 78 ft of width, {IOWA}; others guesses"),
    "leg_care": (100e3, 300e3, 800e3, "$ per bridge to shore up the legs beside a deep dip", "guess"),
    "dip_drain": (30e3, 60e3, 150e3, "$ per dip for its own drain", "guess"),
    "new_road_bridge": (6.3e6, 6.3e6, 6.3e6, "$ each, all in, two-lane road over an interstate", IOWA),
    "spur": (1.3e6, 1.3e6, 1.3e6, "$ per track-mile, track to a factory", IOWA),
    "interchange": (20.2e6, 20.2e6, 20.2e6, "$ each, all in, a new rural highway interchange, only to compare", IOWA),
    "traffic": (.018, .053, .10, "share of the direct cost, for work-zone traffic control", f"{OHIO}: second bid and winner; high is a guess"),
    "setup": (.05, .05, .08, "share of the direct cost, for moving in", f"{OHIO}; high is a guess"),
    "night": (1.15, 1.15, 1.15, "times, for work beside open interstate lanes", IOWA),
    "extras": (1.54, 1.54, 1.54, "times: 30% for the unknown, 24% for design, permits and management", MN10),
}
V = [{k: v[i] for k, v in P.items()} for i in range(3)]                  # V[0] low, V[1] likely, V[2] high
DECK_FT = 36                                                             # two tracks 20 ft apart with 8 ft each side
DRAIN = hazards.drain()
MI = 5280


def three(f):
    return [f(v) for v in V]


def all_in(direct, v, highway=True):
    return direct * (1 + v["setup"] + (v["traffic"] if highway else 0)) * (v["night"] if highway else 1) * v["extras"]


# ---------- one plain mile of each cross-section, direct cost, no bridges ----------
def middle(v, wide=False, track=None):
    """A mile of trough between the lanes. The wide middle keeps its grass ditches, so it needs about half the pipe."""
    t = c.TROUGH
    wet = .5 if wide else 1
    dig_cy, base_cy = 40 * 1.5 * MI / 27, 36 * 1.0 * MI / 27             # 1.5 ft deep on average (the ground lies 0.7 to 1.5 ft below the lanes, median_depth.py), 1 ft of stone
    return {"track": 2 * v["track"] * v["slab"] if track is None else track, "walls": 2 * MI * v["wall"] + 16 * v["wall_end"], "screen": v["screen"] * v["rise_2010"], "digging and base": dig_cy * v["dig"] + base_cy * v["stone"],
            "drains": wet * (MI * v["pipe24"] + DRAIN["inlets_a_mile"] * v["inlet"] + DRAIN["outlets_a_mile"] * 60 * v["bore"]) + 2 * MI * v["underdrain"],
            "signals, watch wire, gates": v["signals"] * v["rise_2010"] + 2 * MI * v["watch_wire"] + 8 * v["gate"] + .2 * v["crossover"] * v["rise_2010"], "clearing": v["clear_middle"]}


def open_ground(v, earth_cy, slab=False):
    """A mile on its own ground: stone track, bank or cut, fence, service road, signals."""
    acres = 120 * MI / 43560
    return {"track": 2 * v["track"] * (v["slab"] if slab else 1), "earth": earth_cy * v["move_earth"], "fence and service road": v["fence"] * v["rise_2010"] + 12 * .667 * MI / 27 * v["stone"],
            "signals, watch wire, gates": v["signals"] * v["rise_2010"] + .2 * v["crossover"] * v["rise_2010"], "land": acres * v["land"] * v["land_times"]}


# ---------- single items, direct cost ----------
RISE = 17 + 5 + 2 - .6                                                   # ft up from the trough to pass over open lanes: 17 clear, 5 of beams, 2 of deck and rail
RAMP = RISE / .03                                                        # at 3%


def flyover(v):
    """Both tracks leave the middle over one side of the highway: a walled ramp up, 400 ft of bridge, a walled ramp down."""
    return 2 * (2 * RAMP * RISE / 2 * v["retaining"] + DECK_FT * RISE / 2 * RAMP / 27 * v["move_earth"]) + 400 * 40 * v["bridge_over_traffic"]


V20 = 282e3                                                              # a switch good for 45 mph (number 20), 2010, Midwest rail study


def exit_ramp(v):
    """A port exit: a middle track between the mains with eight switches (into it and out of it, both ways), a ramp, one single-track bridge over a main
    and the lanes, trough 12 ft wider for 2,000 ft. The middle track lets a car stop and turn back up the ramp without standing on a main."""
    walls = 2 * (2 * RAMP * RISE / 2 * v["retaining"] + 14 * RISE / 2 * RAMP / 27 * v["move_earth"])
    return walls + 300 * 18 * v["bridge_over_traffic"] + .5 * v["track"] * v["slab"] + 4 * (V20 + v["turnout"]) * v["rise_2010"] + 2 * (2000 + 840) * 6 * v["lane_shift"] + 2000 * 12 * v["lane_shift"]


def farm_exit(v):
    """A port exit on farmland: half a mile of side track joined to the near main at both ends, a crossover each side so cars on the far main reach it, and
    two slow switches into the port. Cars from the far main cross the near one rail to rail. That is fine at a string every 9 minutes, not at 15,000 boxes a day."""
    return .5 * v["track"] + (2 * V20 + 2 * v["turnout"] + 2 * v["crossover"]) * v["rise_2010"]


def spur_mile(v):
    """A mile of single stone track from the port exit to a plant, fenced, before any road bridges. Half the main line's earth and 60 ft of land (both guesses)."""
    return v["spur"] + 32e3 * v["move_earth"] + v["fence"] * v["rise_2010"] + .5 * v["signals"] * v["rise_2010"] + 60 * MI / 43560 * v["land"] * v["land_times"]


def crash_wall(v):
    # 12 ft above the rail, 4 ft below ground, 6 in clear of the legs: Wisconsin sheet 38.01, https://www.wisconsindot.gov/dtsdManuals/strct/manuals/bridge/std3801.pdf
    # 38 ft long and three quarters solid are my guesses; so is the 3 ft leg inside it, which makes the wall 4 ft thick
    return 38 * 17 * 4 * .75 / 27 * v["crash_wall"]


def dip(v, depth):
    """Lower the trough under one bridge. 2% slopes, 100 ft of easing each end, both trough walls deeper, a drain, and care for the legs if it passes 2 ft."""
    if depth <= 0:
        return 0
    face = 2 * (depth * 60 + depth * (depth / .02 + 100))                # sq ft of extra wall, both sides
    return face * v["retaining"] + 40 * face / 2 / 27 * v["dig"] + (v["leg_care"] if depth > 2 else 0) + v["dip_drain"]


def road_over(v):
    """A two-lane road on a new bridge over the line in farmland: 120 x 36 ft of bridge, 56,000 cubic yards of bank, 1,500 ft of new road."""
    return 120 * 36 * v["bridge"] + 56000 * v["move_earth"] + 1500 / MI * v["local_road"]


INTERCHANGES = [28, 32, 36, 45, 50, 58, 65, 69, 75, 84, 94, 140, 151, 165, 169, 173, 176, 186, 196, 198, 204, 209, 218, 220, 222, 226, 231]      # exits on the base plan, https://en.wikipedia.org/wiki/Interstate_71


def side_of_highway(v, crossings_per_mile, own_ft_per_mile, exits_per_mile):
    """The same line on its own ground beside I-71 instead: stone track, land, one wall, every road bridge given a new end span, every interchange's ramps jumped."""
    d = sum(open_ground(v, 64e3).values()) + MI * v["wall"] + own_ft_per_mile * DECK_FT * v["bridge"]
    d += crossings_per_mile * 2.152e6 * v["rise_2010"]                  # rework a two-lane road bridge so a track fits under it, 2010, Midwest rail study
    d += exits_per_mile * 2 * 120 * 40 * v["bridge_over_traffic"]       # two bridges over the ramps on that side
    return all_in(d, v)


def farm_items(v):
    rows = farmland.crossings()
    line = farmland.grade_line(rows)
    cut, fill, _, viaduct = farmland.earth(line)
    n = lambda what, fix: sum(r["what"] == what and r["fix"] == fix for r in rows)
    big = sum(r["fix"] == "bridge" and any(w in r["name"] for w in ("Scioto River", "Big Walnut", "Walnut Creek")) and "Little" not in r["name"] for r in rows)
    return {"earth_cy_per_mile": max(cut, fill) / c.bypass_miles(), "road over": n("road", "road over") * road_over(v), "roads closed": n("road", "closed") * .25 * v["local_road"] * (.2 if v is V[0] else 1 if v is V[1] else 2),
            "line over roads": n("road", "line over") * 250 * 40 * v["bridge_over_traffic"], "line over railroads": n("railroad", "line over") * 120 * 40 * v["bridge_over_traffic"],
            "stream bridges": (big * 300 + (n("stream", "bridge") - big) * 80) * 40 * v["bridge"], "culverts": n("stream", "culvert") * 8 * 100 * v["culvert"], "long bridges": viaduct * 40 * v["bridge"]}


OVER, UNDER = bridges.over(), bridges.under()


def stretch_cost(s, v, track=None):
    """All-in dollars for one stretch of I-71, its own bridges included."""
    a, b, kind, base, _ = s
    miles = b - a
    if kind == "raised":
        return all_in(miles * MI * v["raised"] * v["rise_2010"], v)
    here = [u for u in UNDER if a <= u["i71_mile"] < b]
    above = [o for o in OVER if a <= o["i71_mile"] < b]
    own = sum(u["length_ft"] * DECK_FT * v["bridge"] for u in here if u["kind"] == "bridge") + sum(v["pipe_check"] for u in here if u["kind"] == "pipe")
    if kind == "river bridge":
        d = 2252 * DECK_FT * v["river_bridge"] + (miles - 2252 / MI) * sum(open_ground(v, 100e3, slab=True).values()) + 2 * flyover(v)
        return all_in(d, v)
    if kind == "split roads":
        return all_in(miles * sum(open_ground(v, 96e3, slab=True).values()) + own, v)
    fix = sum(crash_wall(v) + (dip(v, max(0, c.SPARE - o["spare_in_new_car_slab"]) / 12) if o["height_ft"] != "" else 0) for o in above)
    return all_in(miles * sum(middle(v, kind == "wide middle", track).values()) + own + fix, v)


def farm_cost(v):
    f = farm_items(v)
    d = c.bypass_miles() * sum(open_ground(v, f["earth_cy_per_mile"]).values()) + sum(x for k, x in f.items() if k != "earth_cy_per_mile")
    return all_in(d, v, highway=False)


def base_plan():
    """Every part of the base plan, all in: list of (name, miles, [low, likely, high])."""
    out = [(f"I-71 mile {s[0]:g} to {s[1]:g}, {s[2]}", s[1] - s[0], three(lambda v: stretch_cost(s, v))) for s in c.STRETCHES if s[3]]
    out.append(("farmland round Columbus", c.bypass_miles(), three(farm_cost)))
    out.append(("4 flyovers for both tracks: two ends, and in and out of the farmland", 0, three(lambda v: all_in(4 * flyover(v), v))))
    out.append(("2 port exits from the middle: Jeffersonville and Mansfield", 0, three(lambda v: all_in(2 * exit_ramp(v), v))))
    out.append(("2 port exits on farmland: Rickenbacker and Intel", 0, three(lambda v: all_in(2 * farm_exit(v), v, False))))
    return out


TRACK_SAVES = {1000: 35, 3000: 67, 6000: 114, 15000: 256}                # $ thousand a mile a year that track saves over a paved lane, by boxes a day: work/helpers/line-lane-price/lane_result.txt
LANE_CATCHES = {1000: .7, 3000: 1.3, 6000: 2.3, 15000: 5.1}              # $ million a mile of extra work for track at which the lane catches up, same table


M = lambda t, n=1: " / ".join(f"{x / 1e6:,.{n}f}" for x in t)

if __name__ == "__main__":
    print("One plain mile, both tracks, all in, $ million: low / likely / high")
    for name, f, hw in (("middle of I-71, 54 to 62 ft", lambda v: sum(middle(v).values()), True), ("wide middle, 84 ft", lambda v: sum(middle(v, True).values()), True)):
        print(f"  {name:34} {M(three(lambda v: all_in(f(v), v, hw)))}   before bridges")
    d = middle(V[1])
    print("  where a likely mile in the 60 ft middle goes, $ million direct:", ", ".join(f"{k} {x / 1e6:.2f}" for k, x in d.items()), f"= {sum(d.values()) / 1e6:.1f}")
    rows = []
    print("\nEvery mile of I-71, bridges included, $ million a mile")
    for s in c.STRETCHES:
        t = [x / (s[1] - s[0]) for x in three(lambda v: stretch_cost(s, v))]
        rows.append({"from_mile": s[0], "to_mile": s[1], "cross_section": s[2], "base_plan": "yes" if s[3] else "no", "low_musd_per_mile": round(t[0] / 1e6, 1), "likely_musd_per_mile": round(t[1] / 1e6, 1), "high_musd_per_mile": round(t[2] / 1e6, 1), "why": s[4]})
        print(f"  {s[0]:6.1f} to {s[1]:6.1f}  {s[2]:13} {'base' if s[3] else '-':4}  {M(t)}")
    t = [x / c.bypass_miles() for x in three(farm_cost)]
    rows.append({"from_mile": c.LEAVES, "to_mile": c.RETURNS, "cross_section": "farmland", "base_plan": "yes", "low_musd_per_mile": round(t[0] / 1e6, 1), "likely_musd_per_mile": round(t[1] / 1e6, 1), "high_musd_per_mile": round(t[2] / 1e6, 1),
                 "why": f"{c.bypass_miles():.1f} miles of new route on farmland, past Rickenbacker and Intel, in place of I-71 miles {c.LEAVES} to {c.RETURNS}"})
    print(f"  farmland, {c.bypass_miles():.1f} miles          base  {M(t)}")
    f = farm_items(V[1])
    print("  farmland crossings, likely, $ million direct:", ", ".join(f"{k} {x / 1e6:.0f}" for k, x in f.items() if k != "earth_cy_per_mile"))
    with open(os.path.join(HERE, "costs.csv"), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    B = base_plan()
    tot, miles = [sum(x[2][i] for x in B) for i in range(3)], sum(x[1] for x in B)
    print("\nBase plan, $ million")
    for name, mi, t in B:
        print(f"  {name:70} {mi:6.1f} mi   {M(t, 0)}")
    print(f"  {'TOTAL':70} {miles:6.1f} mi   {M(tot, 0)}  = {M([x / miles for x in tot])} a mile")
    print(f"\nOne flyover for both tracks {M(three(lambda v: all_in(flyover(v), v)))}; one port exit {M(three(lambda v: all_in(exit_ramp(v), v)))}; one new road bridge in farmland {M(three(lambda v: all_in(road_over(v), v, False)))}")
    print(f"One farmland port exit {M(three(lambda v: all_in(farm_exit(v), v, False)))}; a mile of spur to a plant {M(three(lambda v: all_in(spur_mile(v), v, False)))}, plus a bridge at every road it meets")
    print(f"Check on the add-ons: Iowa sells main track at $1.9M a mile bare and $3.1M with land and design, {3.1 / 1.9:.2f} times; mine on farmland is {all_in(1, V[1], False):.2f} times")
    mid = [s for s in c.STRETCHES if s[3] and "middle" in s[2]]
    mm = sum(s[1] - s[0] for s in mid)
    K = [o for o in OVER if o["base_plan"] == "yes" and o["height_ft"] != "" and "middle" in o["cross_section"]]
    law = {q: three(lambda v: all_in(sum(dip(v, o[q]) for o in K), v)) for q in ("short_of_21_ft_law", "short_of_23_ft_rule")}
    print(f"\nIf a rail height law binds the {len(K)} bridges over the middle: dig down for 21 ft {M(law['short_of_21_ft_law'], 0)}; for 23.3 ft {M(law['short_of_23_ft_rule'], 0)}; rebuild them all at $6.3M {len(K) * 6.3:,.0f}")
    stone = three(lambda v: all_in(2 * v["track"] * (v["slab"] - 1), v))
    dips = lambda q: three(lambda v: all_in(sum(dip(v, max(0, c.SPARE - o[q]) / 12) for o in K), v))
    n = lambda q: sum(o[q] < c.SPARE for o in K)
    s_new, s_old = dips("spare_in_new_car_stone"), dips("spare_in_old_car_slab")
    print(f"Slab costs {M(stone)} a mile more than stone track. Stone under the 46 in car needs dips at {n('spare_in_new_car_stone')} bridges, {M(s_new)}")
    print(f"Lower car (46 in floor against 64): on slab it saves dips at {n('spare_in_old_car_slab')} bridges, {M(s_old)}, or {M([x / mm for x in s_old], 2)} a mile over {mm:.0f} miles")
    print(f"  or it lets stone replace slab: net {M([(a * mm - b) / mm for a, b in zip(stone, s_new)], 2)} a mile, {M([a * mm - b for a, b in zip(stone, s_new)], 0)} in all")
    taller = three(lambda v: all_in(2 * MI * v["wall"] * (c.TROUGH["stone_rail_above_lane_in"] - c.TROUGH["rail_above_lane_in"]) / c.TROUGH["wall_tall_in"], v))
    print(f"  but on stone the rail stands 19 in higher, so the walls must too, to shield the car as well: {M(taller)} a mile. Net saving of stone: {M([a - b for a, b in zip(stone, taller)])}")
    n_mid, own_mid = len(K) / mm, sum(u["length_ft"] for u in UNDER if u["base_plan"] == "yes" and u["kind"] == "bridge" and "middle" in u["cross_section"]) / mm
    mid_cost = [sum(stretch_cost(s, v) for s in mid) / mm for v in V]
    side = three(lambda v: side_of_highway(v, n_mid, own_mid, len(INTERCHANGES) / mm))
    print(f"\nWhere to put it, $ million a mile, over the same {mm:.0f} miles: middle {M(mid_cost)}; beside the highway {M(side)}; own farmland route {M([farm_cost(v) / c.bypass_miles() for v in V])}; raised {M([V[i]['raised'] * MI * V[i]['rise_2010'] * all_in(1, V[i]) for i in range(3)], 0)}")
    print(f"  beside the highway means {120 * MI / 43560 * mm:,.0f} acres to buy, {len(K)} road bridges to rework and {len(INTERCHANGES)} interchanges to jump; farmland the same acres and about {(55 + 21) / c.bypass_miles() * mm:.0f} more road crossings")
    farm = [farm_cost(v) / c.bypass_miles() for v in V]
    print(f"  farmland all the way instead of the middle would save {M([(a - b) * mm / 1e3 for a, b in zip(mid_cost, farm)])} billion, if the hills north of Mansfield cost no more than the flat land round Columbus (they likely do)")
    lane = three(lambda v: all_in(sum(middle(v).values()) - sum(middle(v, track={0: 3.5e6, 1: 6.1e6, 2: 9.8e6}[V.index(v)] / 1.54).values()), v))
    print(f"Track against a paved lane in the same trough: track costs {M([lane[1]])} a mile more to build, likely (the lane helper's lane price, add-ons taken out)")
    dig21 = law["short_of_21_ft_law"][1] / mm / 1e6
    print(f"If the 21 ft law binds, digging down costs {dig21:.2f} a mile of middle. The lane catches up at: " + "; ".join(f"{x} at {n:,} boxes a day, so {'track still wins' if x > dig21 else 'the lane wins'}" for n, x in LANE_CATCHES.items()))
    if "-v" in sys.argv:
        for k, x in P.items():
            print(f"{k:20} {x[0]:>10,} {x[1]:>10,} {x[2]:>10,}  {x[3]} | {x[4]}")
