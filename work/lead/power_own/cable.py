"""The superconducting cable all the way down I-71: how it is built, how it is kept cold, and what happens when a cooler dies.

Run: python3 work/power-engineer/cable.py         Under a second. Reads the amps from results/sim_all.json. Writes results/cable.json.

The design: two cold pipes, A and B, on opposite sides of the tracks. Each holds one cable with the plus wire inside and the minus
wire wrapped around it. Liquid nitrogen at about 66 K (minus 341 F) runs north in A and south in B. Every 12 miles a cooling station chills it
again. If a station dies, valves open and the nitrogen runs straight through to the next one, getting twice as warm on the way.
"""
import json
import math
import os

import numpy as np

import common as c

HERE = c.HERE
# --- inputs: low, likely, high -------------------------------------------------------------------------------------------------
LEAK = (1.0, 1.6, 1.9)        # W a meter into one cold pipe. 1.6 for a return pipe, 1.9 for a pipe with a cable in it: Noe, KIT, 2018, page 30.
                              # 1.0 is the old guess, close to the best factory pipes
POWER = (12.5, 15.0, 22.0)    # W of electricity per W of heat. 12.5: maker's figure for a 10 kW cooler (Taiyo Nippon Sanso, 2014).
                              # 22 to 25: 75 to 100 kW for 3.4 to 4 kW at Essen (KIT 2017). 15: between them (guess)
TAPE_A, TAPE_MM, TAPE_K = 4000 / 25, 4.4, 74.0   # Paris: 25 tapes, 4.4 mm wide, 4,000 A at most, liquid no warmer than 74 K (Berger, 2024)
T_LIMIT = 92.0                # K, where this kind of superconductor stops working. Current falls about in a straight line up to it (guess)
KEEP = 0.80                   # use at most 80% of what the tapes can carry (guess)
# --- choices -------------------------------------------------------------------------------------------------------------------
GAP_MI, T_COLD, RISE = 12.3, 66.0, 6.0           # miles between coolers, K leaving a cooler, K of warming on the way to the next
LAYERS, PER_LAYER = 4, 22                        # tapes each way: 22 of them, 4.4 mm wide, just fit around a 1.25 in copper core
PIPE_ID, CABLE_OD, PIPE_OD = 0.130, 0.045, 0.200 # m: inside of the cold pipe, the cable, outside of the vacuum jacket
EXTRA = 0.15                  # W a meter for joints, taps and stirring by the pumps (guess, checked below)
# --- liquid nitrogen near 70 K -------------------------------------------------------------------------------------------------
CP, RHO, MU, F = 2040.0, 840.0, 2.2e-4, 0.05     # J/kg K, kg/m3, Pa s (handbook values), friction factor of a ribbed pipe (guess)

road = c.Road()


# record tape order, 10,000 km: https://www.khaleejtimes.com/us-fusion-firm-orders-record-10000km-of-superconducting-tape-from-japans-fujikura


def tape_amps(kelvin):
    return TAPE_A * (T_LIMIT - kelvin) / (T_LIMIT - TAPE_K)


def main():
    r = json.load(open(os.path.join(HERE, "results", "sim_all.json")))
    cold = {k: v["feeder_amps"] for k, v in r.items() if k.startswith("superconducting") and "cooling" not in k}
    normal = next(v for k, v in cold.items() if k.endswith("all on"))
    worst_name, worst = max(((k, v) for k, v in cold.items() if k.endswith("out")), key=lambda x: x[1])
    leak = LEAK[1] + EXTRA
    gap = GAP_MI * c.MI
    line_m = 227 * c.MI
    t1, t2 = T_COLD + RISE, T_COLD + 2 * RISE
    each = max(normal, worst / 2)                                   # one cable alone carries a normal rush; both together a lost connection
    tapes = LAYERS * PER_LAYER
    assert tapes * tape_amps(t1) * KEEP >= each, f"needs {math.ceil(each / KEEP / tape_amps(t1))} tapes"
    can = lambda k: tapes * tape_amps(k) * KEEP
    kg_s = leak * gap / (CP * RISE)
    area = math.pi / 4 * (PIPE_ID ** 2 - CABLE_OD ** 2)
    v = kg_s / RHO / area
    drop = F / (PIPE_ID - CABLE_OD) * RHO * v * v / 2 * gap / 1e5     # bar over one gap
    n = int(round(GAP_MI * 10))
    hill = lambda k: float(np.abs(road.height[k:] - road.height[:-k]).max()) * RHO * 9.81 / 1e5
    liquid = area * RHO                                             # kg of nitrogen in each meter
    hours = (liquid * CP + 6 * 385 * 0.45 + 6 * 500 * 0.4) * 10 / leak / 3600   # liquid, copper, steel warming 10 K
    stations = int(round(227 / GAP_MI)) + 1
    heat_kw = 2 * leak * line_m / 1000
    mw = [2 * (l + EXTRA) * line_m * w / 1e6 for l, w in zip(LEAK, POWER)]
    km_tape = 2 * 2 * tapes * line_m / 1000
    per_station = 2 * leak * gap / 1000

    p = print
    p("THE SUPERCONDUCTING CABLE, ALL THE WAY, 1,500 V DC")
    p(f"  Amps in a January rush hour: {normal:,} with everything on, {worst:,} beside the worst lost grid connection ({worst_name.split(', ')[-1]})")
    p(f"  Each of the two cables: {tapes} tapes out and {tapes} back, {TAPE_MM} mm wide. Carries {can(t1):,.0f} A at {t1:.0f} K, its warmest normal point")
    p(f"  Tape for the whole line: {km_tape:,.0f} km. The record order is 10,000 km, so {km_tape / 10000:.0f} times that")
    p(f"  Copper instead, same amps, losing 10% of the volts over a 22-mile reach: {1.72e-8 * normal * 22 * c.MI / 150 * 1e6:,.0f} mm2 each way")
    p("KEEPING IT COLD")
    p(f"  Heat leaking in: {heat_kw:,.0f} kW over two pipes and 227 miles")
    p(f"  Cooling plants: {stations}, one every {GAP_MI} miles, {per_station:.0f} kW of cooling each in normal running, {1.5 * per_station:.0f} kW when a neighbor is down")
    p(f"  Electricity to keep it cold, day and night: {mw[1]:.0f} MW (low {mw[0]:.0f}, high {mw[2]:.0f})")
    p(f"  Nitrogen flow in each pipe: {kg_s:.1f} kg a second ({kg_s / RHO * 60000:.0f} liters a minute). Pressure lost in one gap {drop:.1f} bar, hills up to {hill(n):.0f} bar")
    ok = 2 * can(t2) >= normal
    p("A COOLING STATION DIES")
    p(f"  Valves open and the nitrogen runs {2 * GAP_MI:.0f} miles instead of {GAP_MI:.0f}. It arrives at {t2:.0f} K instead of {t1:.0f}")
    p(f"  At {t2:.0f} K the two cables together carry {2 * can(t2):,.0f} A. The rush hour needs {normal:,}")
    p(f"  Pump pressure needed: {2 * drop + hill(2 * n) + 3:.0f} bar (friction {2 * drop:.0f}, hills {hill(2 * n):.0f}, 3 to stop boiling)")
    p(f"  If the nitrogen stops moving altogether: {hours:.0f} hours before the cable warms by 10 K")
    p("A DIGGER CUTS ONE PIPE")
    p(f"  The other cable alone carries {can(t1):,.0f} A, enough for a normal rush of {normal:,}")
    vented = liquid * 2.5 * c.MI
    p(f"  With shut-off valves every 2.5 miles (guess), {vented / 1000:.0f} tonnes of liquid nitrogen boil off as {vented / 1.165:,.0f} cubic meters of gas that nobody can breathe")
    p(f"PROOF  any one cooling station can fail and the line still carries a January rush: {ok}")
    json.dump({"amps_all_on": normal, "amps_worst_connection_out": worst, "tapes_each_way_per_cable": tapes, "amps_each_cable": round(can(t1)),
               "amps_both_station_out": round(2 * can(t2)), "tape_km": round(km_tape), "cooling_stations": stations, "gap_mi": GAP_MI,
               "heat_kw": round(heat_kw), "cooling_mw": [round(x, 1) for x in mw], "station_kw_normal": round(per_station),
               "station_kw_neighbor_down": round(1.5 * per_station), "kelvin": [T_COLD, t1, t2], "hours_to_warm_10k": round(hours),
               "pump_bar": round(2 * drop + hill(2 * n) + 3), "vented_tonnes": round(vented / 1000), "cooling_station_can_fail": bool(ok)},
              open(os.path.join(HERE, "results", "cable.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
