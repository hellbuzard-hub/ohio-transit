"""Writes numbers.json, the changes I want in the shared sheet, straight from the results files so nothing is typed twice.

Run: python3 work/power-engineer/make_numbers.py       After power_sim.py --all, cable.py and costs.py.
"""
import json
import os

import common as c

load = lambda f: json.load(open(os.path.join(c.HERE, "results", f)))
sim, cold, cost = load("sim_all.json"), load("cable.json"), load("costs.json")
strips, grid = c.rows("strips.csv"), c.rows("grid.csv")
day = {k: sim[n] for k, n in (("middling", "January 29, 2021, middling day, all on"), ("coldest", "January 30, 2019, coldest day, all on"),
                              ("hardest", "January 13, 2024, hardest day, all on"), ("mild", "a mild day, for the yearly sums, all on"))}
all_on = [day[k] for k in ("middling", "coldest", "hardest")]
fails = {w: [v for k, v in sim.items() if k.startswith(("hardest day", "coldest day")) and w in k] for w in ("grid connection", "dead all day", "cable cut")}
low = lambda runs: min(r["lowest_level"] for r in runs)
passed = all(r["engine_starts"] == 0 for r in all_on + fails["grid connection"] + fails["dead all day"] + fails["cable cut"]) and cold["cooling_station_can_fail"]
RUN = "work/power-engineer/power_sim.py"
CB, CO = "work/power-engineer/cable.py", "work/power-engineer/costs.py"
NOE = "https://indico.cern.ch/event/663949/sessions/275479/attachments/1709921/2756321/Noe-Cables-2018-08-31-print.pdf"
TSN = "https://nsc.jp.nipponsanso.com/Portals/0/resources/jp/rd/giho/pdf/33/tnscgiho33_02.pdf"
SCIB = "https://spectrum.ieee.org/lto-battery-lithium-ion-toshiba"
miles = sum(float(s["miles"]) for s in strips)
ways = {k: cost[k]["build_million_usd"] for k in ("Superconducting all the way", "Ordinary cable", "The mix (my pick)")}


def e(value, unit, why, source, lo=None, hi=None):
    d = {"value": value, "unit": unit}
    if lo is not None:
        d.update(low=lo, high=hi)
    return dict(d, why=why, source=source)


out = {
    "i71_engines_off": e(passed, "", f"no engine starts on three January days, nor with any one of {len(fails['grid connection'])} grid connections or {len(fails['dead all day'])} strips out. "
                         f"Lowest battery on the worst car: {low(all_on):.0%} with everything on, {low(fails['grid connection']):.0%} with a connection out, {low(fails['dead all day']):.0%} with a strip out, {low(fails['cable cut']):.0%} with a cable cut", RUN + " --all"),
    "battery_kwh": e(60, "kWh", "crosses a dead strip on the hardest of 341 January days. The 30 kWh battery fails on a middling day", RUN + " --all", 45, 60),
    "battery_kw": e(250, "kW in and out", "fills the battery on the 2-mile strips at 45 mph", RUN, 200, 300),
    "battery_lb": e(1945, "lb", "titanate kind, 68 Wh per kg. Replaces my first guess of 1,300. The cheap iron phosphate kind weighs less but wears out in about a year here", "guess, from the helper's prices.csv; life from " + SCIB, 1203, 2756),
    "battery_charges": e(20000, "full charges", f"about {cost['battery']['titanate']['years']} years at 150,000 miles a year", SCIB, 2500, 45000),
    "pickup_kit_lb": e(640, "lb per car", "two fold-out arms, 120 lb each, and a 1,500 to 800 volt converter, 400 lb", "guess", 450, 900),
    "car_lb_change": e(1945 + 640 - 780 - 1400, "lb to add to car/weigh.py's sum", "battery 1,945 and pickup kit 640, where weigh.py now has 780 and 1,400", "sum"),
    "grid_connections": e(len(grid), "on I-71", "at miles " + ", ".join(f"{float(g['i71_mile']):.0f}" for g in grid) + ". Any one can fail", RUN + " --all"),
    "grid_connection_mw": e(30, "MW each", f"the busiest one gives {max(day['coldest']['grid_peak_mw']):.0f} MW, or {max(max(r['grid_peak_mw']) for r in fails['grid connection']):.0f} with another one out", RUN + " --all"),
    "strips_i71": e(len(strips), "strips of 2 miles, both tracks", f"{miles:.0f} route-miles, {miles / 243:.0%} of the line. Positions in strips.geojson", "work/power-engineer/place_strips.py"),
    "strip_station_mw": e(6, "MW, in two halves", "one half on each cable, so a cut cable leaves every strip half its power", RUN),
    "strip_volts": e(1500, "V DC", "the most a low rail beside the track normally carries. Not changed", "https://en.wikipedia.org/wiki/List_of_railway_electrification_systems"),
    "strip_center_in": e(62, "in from the middle of the track, on the side between the two tracks", "not changed", "car/model part files"),
    "strip_contact_in": e(10, "in above the rail, touched from below", "not changed", "https://cbsnews.com/newyork/news/investigators-examine-unique-feature-of-metro-north-third-rail-after-accident"),
    "start_level_pct": e(60, "% battery before a car may enter I-71", f"a rule for swarm-control and port-engineer. In the simulation ports had to top up {day['middling']['topped_up_cars']} to {max(r['topped_up_cars'] for r in all_on)} cars a day. New cars and cars from lines without strips need it too", "my rule"),
    "cable_volts": e(34500, "V AC, three-phase", "two ordinary buried cables, one on each side of the tracks", "https://cabletechsupport.southwire.com/tile/26/spec/80214/?country=US"),
    "feeder_volts": e(1500, "V DC", "not changed. For the superconducting cable and the strips only. The ordinary cables run at 34,500", "https://snf.ieeecsc.org/files/ieeecsc/slides/Berger%20annotated%20presentation.pdf"),
    "feeder_ka_january": e(round(cold["amps_all_on"] / 1000, 1), "thousand amps, both superconducting cables together", f"{cold['amps_worst_connection_out'] / 1000:.1f} beside a lost grid connection. The sheet works out 5.4, and with 8 connections it would say 3.4, because it spreads the load evenly. Please use this number instead", CB),
    "cable_heat_w_per_m": e(1.75, "W/m per pipe", "1.6 measured in real pipes, plus 0.15 for joints and pumps (guess)", NOE, 1.15, 2.05),
    "cooling_w_per_w": e(15, "W of power per W of heat", "value not changed. Low is a maker's figure, high is Essen", TSN, 12.5, 22),
    "cooling_stations_if_all_superconducting": e(cold["cooling_stations"], "on I-71", f"one every {cold['gap_mi']} miles, so that any one can fail. {cold['cooling_mw'][1]} MW of power day and night", CB),
    "i71_mw_january": e(day["coldest"]["mean_mw"], "MW, average of the coldest day", f"{day['middling']['mean_mw']} on a middling January day, {day['mild']['mean_mw']} on a mild one. The sheet works out 32", RUN),
    "i71_peak_mw_january": e(round(day["coldest"]["peak_mw"]), "MW, busiest 15 minutes", "the sheet works out 81", RUN),
    "kwh_mi_january": e(day["coldest"]["kwh_per_mile"], "kWh a car-mile at the strip", f"{day['middling']['kwh_per_mile']} on a middling January day, {day['mild']['kwh_per_mile']} on a mild one. Counts battery losses, cold, hills, wind, a 45,680 lb car and full 67,200 lb boxes", RUN),
    "i71_drag_seen": e(day["middling"]["drag_share"], "of solo drag, on I-71 at 6,000 boxes a day", "a note for traffic-engineer, who owns swarm_drag (0.56). Cars drive alone near each hub and when their battery is low", "work/power-engineer/traffic.py and power_sim.py"),
    "power_line_ordinary_musd": e(ways["Ordinary cable"][1], "million 2026 dollars", "all of I-71: strips, stations, cables, grid connections", CO, ways["Ordinary cable"][0], ways["Ordinary cable"][2]),
    "power_line_superconducting_musd": e(ways["Superconducting all the way"][1], "million 2026 dollars", "the same job, superconducting all the way", CO, ways["Superconducting all the way"][0], ways["Superconducting all the way"][2]),
    "power_line_mix_musd": e(ways["The mix (my pick)"][1], "million 2026 dollars", "my pick: ordinary cable, one superconducting mile, an empty pipe for later", CO, ways["The mix (my pick)"][0], ways["The mix (my pick)"][2]),
}
json.dump(out, open(os.path.join(c.HERE, "numbers.json"), "w", encoding="utf-8"), indent=1)
print(f"numbers.json: {len(out)} entries. i71_engines_off = {passed}")
