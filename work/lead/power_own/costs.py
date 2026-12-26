"""What the power line down I-71 costs, three ways, for the same job: 10,000 boxes a day in January with the engines off.

Run: python3 work/power-engineer/costs.py       Under a second. Needs results/sim_all.json and results/cable.json.
Writes results/costs.csv and results/costs.json. Million 2026 dollars. Every price has a low, a likely and a high.
A total adds up all the lows, all the likelies or all the highs, so the real answer should land inside the range.
"""
import csv
import io
import json
import contextlib
import os
import sys

import common as c

sys.path.insert(0, os.path.join(c.ROOT, "spec") if hasattr(c, "ROOT") else os.path.join(c.HERE, "..", "..", "..", "spec"))
with contextlib.redirect_stdout(io.StringIO()):
    from check import R                                   # the shared sheet's worked-out results, only for miles per gallon

BOXES, STATION_MW, GRID_MW = 10000, 10, 50               # what run_all.py tested
bigger = lambda price, times: tuple(round(x * times ** e, 2) for x, e in zip(price, (0.6, 0.6, 0.8)))
load = lambda f: json.load(open(os.path.join(c.HERE, "results", f)))
SIM, CABLE = load("sim_all.json"), load("cable.json")
MILES, STRIPS = 227, c.rows("strips.csv")
N_STRIP, TRACK_MI = len(STRIPS), 2 * sum(float(s["miles"]) for s in STRIPS)
GRID = c.rows("grid.csv")
LINK_MI = sum(float(g["miles_from_i71"]) for g in GRID)
COOL_KW = CABLE["station_kw_neighbor_down"]              # what each cooling station must be able to do

DOE = "https://www.energy.gov/sites/default/files/2024-11/111524_Undergrounding_Transmission_and_Distribution_Lines.pdf"
FRA = "https://www.railwayage.com/wp-content/uploads/2026/10/CB-Framework-Rail-Electrification-Options.pdf"
KOREA = "https://snf.ieeecsc.org/files/ieeecsc/slides/AP5-1-INV_C-Lee_SNF%20presentation.PDF"
TWIN = "https://progressiverailroading.com/passenger_rail/news/First-of-14-substations-installed-along-Central-Corridor-lightrail-line-in-Minnesota--32294"
LA = "https://www.masstransitmag.com/rail/infrastructure/news/55413674/railworks-projects-inc-railworks-to-design-construct-two-new-traction-power-substations-for-la-metro-k-line"
YARD = "https://www.irecruit.co/guides/substation-construction-cost"
PJM = "https://www.pjm.com/-/media/DotCom/committees-groups/committees/teac/2026/20261201/20261201-item-03---aep-supplemental-projects---presentation.pdf"
PAPER = "https://eweb.irwaonline.org/eweb/upload/may_web_SuperConductor.pdf"
TAPE = "https://www.energy-daily.com/reports/Compact_fusion_boom_propels_PLD_REBCO_tape_production_while_spotlighting_cost_and_stability_hurdles_999.html"

big = [p * (COOL_KW / 10) ** e for p, e in zip((4.10, 8.20, 12.3), (0.6, 0.6, 0.8))]
# piece, how many, unit, (low, likely, high) each, where the price is from
PIECES = {
    "strip": ("Power strips on both tracks", TRACK_MI, "track-mile", (0.569, 1.02, 2.47), f"guess: overhead-wire prices stand in, no contact-rail price found. {FRA}"),
    "grid": (f"Grid connections, {GRID_MW} MW each", len(GRID), "each", bigger((8.49, 11.2, 18.3), GRID_MW / 30), f"30 MW: low {FRA}, likely and high {YARD}. Made bigger by the six-tenths rule (guess)"),
    "link": ("Buried 138 kV line from I-71 to each grid station", LINK_MI, "mile", (1.57, 4.97, 15.7), DOE),
    "feeder": ("Two buried 34.5 kV cables", 2 * MILES, "cable-mile", (0.217, 1.54, 2.76), DOE),
    "station": (f"Strip stations: transformer, rectifiers, switches, {STATION_MW} MW", N_STRIP, "each", bigger((1.45, 4.2, 12.25), STATION_MW / 6), f"6 MW: low {TWIN} (small, 2012), high {LA}, likely: guess, the middle. Made bigger by the six-tenths rule (guess)"),
    "cold": ("Two superconducting cables in cold pipes", 2 * MILES, "cable-mile", (7.54, 15.1, 30.2), f"likely {KOREA} (cable alone, 1 km), low and high: guess, half and double"),
    "cooler": (f"Cooling stations, {COOL_KW} kW of cooling each", CABLE["cooling_stations"], "each", tuple(big), f"10 kW plant {KOREA}, made bigger by the six-tenths rule (guess)"),
    "bigrect": (f"Rectifiers at the grid connections, {GRID_MW} MW each", len(GRID), "each", (0.2 * GRID_MW, 0.5 * GRID_MW, 1.0 * GRID_MW), "guess: 0.2, 0.5 and 1.0 million dollars a MW"),
    "tap": ("Strip switches and breakers", N_STRIP, "each", bigger((0.7, 2.1, 6.1), STATION_MW / 6), "guess: half a strip station"),
    "mile1": ("First superconducting mile, tested for two years", 1, "job", (40, 60, 97), "guess, sums in work/helpers/power-maglev-and-test/sums.py"),
    "pipe": ("Empty pipe beside each cable, for later", 2 * MILES, "mile", (0.05, 0.10, 0.20), "guess"),
}
WAYS = {
    "Superconducting all the way": ("strip", "grid", "link", "cold", "cooler", "bigrect", "tap"),
    "Ordinary cable": ("strip", "grid", "link", "feeder", "station"),
    "The mix (my pick)": ("strip", "grid", "link", "feeder", "station", "mile1", "pipe"),
}
DEBT = 0.04 * 1.04 ** 40 / (1.04 ** 40 - 1)              # yearly payment per dollar, 4% over 40 years, as in sim/costs.py
KWH = (0.07, 0.10, 0.15)                                 # dollars, as in sim/costs.py
UPKEEP = (0.010, 0.015, 0.025)                           # share of the build cost a year (guess)
DAYS = 300                                               # working days a year, as in sim/costs.py


def total(way):
    return [sum(PIECES[k][1] * PIECES[k][3][j] for k in WAYS[way]) for j in range(3)]


def main():
    out, tot = {}, {w: total(w) for w in WAYS}
    p = print
    p("BUILDING IT, million 2026 dollars            how many      low   likely     high")
    for k, (name, n, unit, price, src) in PIECES.items():
        p(f"  {name[:50]:50s} {n:6.1f} {unit:10s} " + " ".join(f"{n * x:8,.0f}" for x in price))
    with open(os.path.join(c.HERE, "results", "costs.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["piece", "how_many", "unit", "low_each_million_usd_2026", "likely_each", "high_each", "source"] + list(WAYS))
        for k, (name, n, unit, price, src) in PIECES.items():
            w.writerow([name, round(n, 1), unit] + [round(x, 3) for x in price] + [src] + ["yes" if k in WAYS[x] else "" for x in WAYS])
    year_day, worst = SIM["a mild day, for the yearly sums, all on"], SIM["January 30, 2019, coldest day, all on"]
    lost = {"Superconducting all the way": CABLE["cooling_mw"], "Ordinary cable": [worst["feeder_loss_mw"]] * 3, "The mix (my pick)": [worst["feeder_loss_mw"] + 0.08] * 3}
    boxes = BOXES * DAYS
    p(f"\n{'SAME JOB, SIDE BY SIDE':32s} {'build, $ billion':>24s} {'MW to cool or lost':>20s} {'$ million a year':>22s} {'a box':>14s}")
    for w, t in tot.items():
        year = [t[j] * (DEBT + UPKEEP[j]) + lost[w][j] * 8760 * KWH[j] / 1000 for j in range(3)]
        out[w] = {"build_million_usd": [round(x) for x in t], "mw_cooling_or_lost": lost[w], "million_usd_a_year": [round(x) for x in year], "usd_a_box": [round(x * 1e6 / boxes) for x in year]}
        p(f"  {w:30s} {t[1] / 1000:8.1f} ({t[0] / 1000:.1f} to {t[2] / 1000:.1f}) {lost[w][1]:14.1f} {year[1]:12,.0f} ({year[0]:,.0f} to {year[2]:,.0f}) {year[1] * 1e6 / boxes:6.0f} dollars")
    ratio = tot["Superconducting all the way"][1] / tot["Ordinary cable"][1]
    p(f"  Superconducting costs {ratio:.1f} times as much to build. A year = debt at 4% over 40 years, upkeep, and power to cool or lost. Not the cars' own power")
    # what the cars' engines would burn instead, for the same work
    per_gal = R["kwh_mi_swarm"] * R["mpg_swarm"]            # the shared sheet's own rate: kWh from a strip that do the work of one gallon
    kwh = year_day["car_miles"] * DAYS * year_day["kwh_per_mile"]
    diesel, power = kwh / per_gal * 5.4 / 1e6, kwh * 0.10 / 1e6
    save = diesel - power
    p(f"\nDIESEL IT SAVES  {year_day['car_miles']:,} car-miles a day on I-71 at {year_day['kwh_per_mile']} kWh a mile, {DAYS} days. {per_gal:.1f} kWh does the work of a gallon")
    p(f"  ${diesel:.0f}M a year of diesel at $5.40 becomes ${power:.0f}M of power at 10 cents. Saves ${save:.0f}M a year at {BOXES:,} boxes a day")
    for w in WAYS:
        y = out[w]["million_usd_a_year"][1]
        out[w]["breaks_even_boxes_a_day"] = round(BOXES * y / save, -2)
        p(f"  {w:30s} costs ${y:,}M a year. The saving pays {save / y:.0%} of it. Even at about {BOXES * y / save:,.0f} boxes a day")
    # the battery: 60 kWh, 250 kW
    through, miles = year_day["battery_kwh_per_mile"], 150e3
    p(f"\nTHE BATTERY, 60 kWh, 250 kW: {through:.2f} kWh through it each mile. A car that runs {miles:,.0f} miles a year on lines like this makes {through * miles / 60:,.0f} full charges a year")
    out["battery"] = {"kwh_through_a_mile": through, "charges_a_year": round(through * miles / 60)}
    for kind, life, usd, lb in (("iron phosphate, the ordinary cheap kind", 2500, 7503, None), ("titanate, the fast-charge kind (my pick)", 20000, 30000, 1945)):
        years, each = life * 60 / through / miles, usd / (life * 60 / through)
        out["battery"][kind.split(",")[0]] = {"years": round(years, 1), "usd_a_mile": round(each, 3)}
        p(f"  {kind:42s} {life:6,d} charges, {years:4.1f} years, ${usd:,}, {each * 100:.1f} cents a mile")
    rest = tot["Superconducting all the way"][1] - 2 * MILES * PIECES["cold"][3][1]
    p("\nHOW FAR THE PRICE MUST FALL")
    p(f"  Without its cable, the superconducting line still costs ${rest / 1000:.2f}B. The whole ordinary line costs ${tot['Ordinary cable'][1] / 1000:.2f}B")
    fit = (tot["Ordinary cable"][1] - rest) / (2 * MILES)
    p(f"  So to match it, the cold cable would have to cost ${fit:.2f}M a mile laid. The one real price is $15.1M a mile")
    tape = [CABLE["tape_km"] * 1000 * x / 1e9 for x in (15, 30)]
    p(f"  The tape alone: {CABLE['tape_km']:,} km at $15 to $30 a meter = ${tape[0]:.1f}B to ${tape[1]:.1f}B ({TAPE.split('/')[2]})")
    # price against megawatts: where superconducting wins
    p("\nWHERE SUPERCONDUCTING WINS: dollars a mile for the power one line can carry")
    kv, amp = 34.5, 550
    table = [("Overhead 345 kV line, Ohio, December 2026", 1841, 29.5 / 5.0, "one of its two circuits down, " + PJM),
             ("Buried DC line, the size of a big power plant", 1250, 6000 / 339, "Champlain Hudson, built 2026"),
             ("Our two 34.5 kV cables", 2 * kv * amp * 3 ** .5 / 1000, 2 * 1.54, "this file"),
             ("Superconducting, as built in Korea, 1 km", 23 * 1.255 * 3 ** .5, 31.2, KOREA),
             ("Superconducting, on paper, 5,000 MW", 5000, 12.2, PAPER)]
    out["dollars_against_megawatts"] = []
    for name, mw, cost, src in table:
        p(f"  {name:48s} {mw:6,.0f} MW  ${cost:5.1f}M a mile = ${cost * 1e6 / mw:9,.0f} for each MW and mile")
        out["dollars_against_megawatts"].append({"line": name, "mw": round(mw), "million_usd_a_mile": round(cost, 2), "usd_per_mw_mile": round(cost * 1e6 / mw), "source": src})
    # a superconducting DC line at plus and minus 100 kV: the pipe, cooling and laying cost the same at any size, the tape grows with the power
    amps_per_tape = 160 * (92 - 72) / (92 - 74) * 0.8
    per_mw = 1e6 / 200e3 / amps_per_tape * 2 * c.MI * 22.5 / 1e6     # million dollars a mile for each MW, tape at $22.50 a meter
    buried, over = 13.5 / 1675, 5.9 / 1841
    for label, base in (("at the built price, $31.2M a mile", 31.2), ("at the lowest paper price, $12.2M", 12.2)):
        b, o = base / (buried - per_mw), base / (over - per_mw)
        p(f"  Beats buried DC above {b:6,.0f} MW, and overhead wires above {o:7,.0f} MW, {label}")
        out["beats_buried_dc_above_mw" + ("" if base > 20 else "_paper")] = round(b, -2)
        out["beats_overhead_above_mw" + ("" if base > 20 else "_paper")] = round(o, -2)
    p(f"  The cars on I-71 need {worst['peak_mw']:.0f} MW at the peak of the coldest day")
    room = 2 * CABLE["amps_each_cable"] * 1500 / 1e6
    p(f"  At 1,500 volts the two cold cables carry {room:.0f} MW in all. A 300 MW battery plant would need {300e6 / 1500:,.0f} A, {300e6 / 1500 / CABLE['amps_each_cable']:.0f} times one cable")
    spare = (amp - max(r["feeder_amps"] for k, r in SIM.items() if k.startswith(("hardest day", "coldest day")))) * kv * 3 ** .5 / 1000
    p(f"  Room left in the ordinary cables with a grid connection out: {spare:.0f} MW a stretch, for small factories")
    out.update({"times_dearer": round(ratio, 1), "saves_million_usd_a_year": round(save), "cold_line_without_cable_million": round(rest), "match_price_million_a_mile": round(fit, 2), "spare_mw_for_factories": round(spare, 1),
                "peak_mw": worst["peak_mw"]})
    json.dump(out, open(os.path.join(c.HERE, "results", "costs.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
