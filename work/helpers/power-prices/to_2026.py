#!/usr/bin/env python3
"""
to_2026.py - brings the prices of the power line's pieces to 2026 US dollars.

Run:    python3 work/helpers/power-prices/to_2026.py
Reads:  projects.csv       one row per real project or published price, each with a link
Writes: projects_2026.csv  every row in 2026 dollars, and per mile where a length is known
        prices.csv         low, likely and high for each piece, each with a link or "guess"
        numbers.json       the same prices in the shape the engineers use

A price is brought to 2026 dollars in two steps:
  1. Other money to US dollars at the average exchange rate of the price year.
  2. Old dollars to 2026 dollars with the US consumer price index (CPI-U, all items).
The FRA rail report used below brings its own old prices forward with the same index.
Building prices have risen faster than shop prices since 2020, so an old building
price brought forward this way is more likely too low than too high.
"""
import csv
import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
MILE_M = 1609.344          # meters in a mile
LB_PER_KG = 2.2046226      # pounds in a kilogram

# ---------------------------------------------------------------------------
# The index. US consumer prices, all items, city buyers (FRED series CPIAUCSL).
# Yearly averages read 2026-12-24 from
#   https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL&fq=Annual&fam=avg
CPI = {
    2000: 172.192, 2001: 177.042, 2002: 179.867, 2003: 184.000, 2004: 188.908,
    2005: 195.267, 2006: 201.558, 2007: 207.344, 2008: 215.254, 2009: 214.565,
    2010: 218.076, 2011: 224.923, 2012: 229.586, 2013: 232.952, 2014: 236.715,
    2015: 237.002, 2016: 240.005, 2017: 245.121, 2018: 251.100, 2019: 255.653,
    2020: 258.856, 2021: 270.973, 2022: 292.626, 2023: 304.703, 2024: 313.698,
    2025: 321.962,
}
# 2026 is not over, so it is the average of the eleven months out so far (Jan to Nov), from
#   https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL&cosd=2025-01-01
CPI_2026_MONTHS = [326.588, 327.460, 330.293, 332.407, 333.979, 332.568,
                   332.813, 334.131, 336.298, 337.476, 337.196]
CPI[2026] = statistics.mean(CPI_2026_MONTHS)

# Exchange rates, yearly average, US dollars for one unit (FRED series AEXUSEU and AEXUSUK),
# read 2026-12-24 from https://fred.stlouisfed.org/graph/fredgraph.csv?id=AEXUSUK,AEXUSEU
USD_PER = {
    "EUR": {2005: 1.2449, 2006: 1.2563, 2007: 1.3711, 2008: 1.4726, 2009: 1.3935,
            2010: 1.3261, 2011: 1.3931, 2012: 1.2859, 2013: 1.3281, 2014: 1.3297,
            2015: 1.1096, 2016: 1.1072, 2017: 1.1301, 2018: 1.1817, 2019: 1.1194,
            2020: 1.1410, 2021: 1.1830, 2022: 1.0534, 2023: 1.0817, 2024: 1.0820,
            2025: 1.1306},
    "GBP": {2005: 1.8204, 2006: 1.8434, 2007: 2.0020, 2008: 1.8545, 2009: 1.5661,
            2010: 1.5452, 2011: 1.6043, 2012: 1.5853, 2013: 1.5642, 2014: 1.6484,
            2015: 1.5284, 2016: 1.3555, 2017: 1.2890, 2018: 1.3363, 2019: 1.2768,
            2020: 1.2829, 2021: 1.3764, 2022: 1.2371, 2023: 1.2440, 2024: 1.2781,
            2025: 1.3192},
}


def years(spec):
    """'2019' -> [2019];  '2002-2008' -> [2002, ..., 2008] (money spent over those years)."""
    spec = spec.strip()
    if "-" in spec:
        a, b = spec.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(spec)]


def cpi_of(spec):
    return statistics.mean(CPI[y] for y in years(spec))


def usd_per(currency, spec):
    if currency == "USD":
        return 1.0
    return statistics.mean(USD_PER[currency][y] for y in years(spec))


def to_usd_2026(price, currency, spec):
    """Price in its own money and year -> (US dollars of that year, US dollars of 2026)."""
    usd_then = price * usd_per(currency, spec)
    return usd_then, usd_then * CPI[2026] / cpi_of(spec)


def num(text):
    text = (text or "").strip()
    return float(text) if text else None


# ---------------------------------------------------------------------------
# Read the projects and bring each one to 2026 dollars.
PER_MILE_GROUPS = {"sc_cable", "sc_cable_part", "sc_cable_plan", "sc_paper",
                   "buried_dc", "buried_ac_grid", "buried_mv", "strip_over"}

projects = {}
with open(os.path.join(HERE, "projects.csv"), newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        p = dict(row)
        p["price"] = num(row["price_million"])
        p["len_m"] = num(row["length_m"])
        p["volts_n"] = num(row["volts"])
        p["amps_n"] = num(row["amps"])
        p["mva_n"] = num(row["mva"])
        p["amps_basis"] = "on the page" if p["amps_n"] else ""
        # Three-phase AC: amps = power / (1.732 x volts). Only where the page gives no amps.
        if p["amps_n"] is None and p["mva_n"] and p["volts_n"] and row["group"].startswith("sc_cable"):
            p["amps_n"] = p["mva_n"] * 1e6 / (math.sqrt(3) * p["volts_n"])
            p["amps_basis"] = "worked out: power / (1.732 x volts)"
        p["usd_then"] = p["usd_2026"] = p["per_mile_2026"] = None
        if p["price"] is not None:
            p["usd_then"], p["usd_2026"] = to_usd_2026(p["price"], row["currency"], row["price_year"])
            if p["len_m"] and row["group"] in PER_MILE_GROUPS:
                p["per_mile_2026"] = p["usd_2026"] / (p["len_m"] / MILE_M)
        projects[row["id"]] = p


def P(pid):
    """Whole price of a project in million 2026 dollars."""
    return projects[pid]["usd_2026"]


def PM(pid):
    """Price per mile of a project in million 2026 dollars."""
    return projects[pid]["per_mile_2026"]


def L(pid):
    return projects[pid]["link"]


def fmt(x, digits=3):
    """Round to a few figures that mean something."""
    if x is None:
        return ""
    if x == 0:
        return "0"
    places = max(0, digits - 1 - int(math.floor(math.log10(abs(x)))))
    out = round(x, places)
    return str(int(out)) if places == 0 else f"{out:.{places}f}"


with open(os.path.join(HERE, "projects_2026.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "group", "name", "length_m", "length_miles", "volts", "amps", "amps_basis",
                "price_year", "currency", "price_million", "usd_million_in_price_year",
                "usd_million_2026", "usd_million_2026_per_mile", "covers", "link", "note"])
    for pid, p in projects.items():
        w.writerow([pid, p["group"], p["name"], p["length_m"],
                    fmt(p["len_m"] / MILE_M, 4) if p["len_m"] else "",
                    p["volts"], fmt(p["amps_n"], 4) if p["amps_n"] else "", p["amps_basis"],
                    p["price_year"], p["currency"], p["price_million"],
                    fmt(p["usd_then"], 4), fmt(p["usd_2026"], 4), fmt(p["per_mile_2026"], 4),
                    p["covers"], p["link"], p["note"]])

# ---------------------------------------------------------------------------
# Low, likely and high for each piece. Every value names its link or says "guess".
GUESS = "guess"
WIKI_LTO = "https://en.wikipedia.org/wiki/Lithium-titanate_battery"
WIKI_LFP = "https://en.wikipedia.org/wiki/Lithium_iron_phosphate_battery"
SPECTRUM = "https://spectrum.ieee.org/lto-battery-lithium-ion-toshiba"
TNSC = "https://nsc.jp.nipponsanso.com/Portals/0/resources/jp/rd/giho/pdf/33/tnscgiho33_02.pdf"
BNEF = L("bnef_pack_china")

# Sums behind the rows that are not a single project.
first_tests = ["superrail", "bixby", "chicago_phase1", "lipa"]
first_test_mid = statistics.median(P(x) for x in first_tests)

SPARE_MVA = 80.0   # guess: two 40 MVA transformers at each grid connection, so one can fail
transformers = SPARE_MVA * P("miso_transformer_per_mva_high")
grid_low = P("fra_substation") + P("fra_utility_tie")
grid_likely = P("miso_138_ring") + transformers
grid_high = P("miso_345_ring") + transformers

dc_mid = (PM("soo_green") + PM("chpe")) / 2
ac_mid = math.sqrt(PM("eei_rural_low") * PM("eei_rural_high"))

BATTERY_KWH = 60.0                       # planning number in work/power-engineer/READ_FIRST.md
NA_OVER_CHINA = 1.44                     # BNEF: North America packs cost 44% more than China's
usd_kwh_low = P("bnef_pack_china") * 1e6 * NA_OVER_CHINA
usd_kwh_likely = 500.0 * 1.0             # guess: no price found for a fast-charge railway pack
usd_kwh_high = P("fra_battery_tender") * 1e6 / 6200.0   # 6.2 MWh battery car
wh_kg_low_weight, wh_kg_likely, wh_kg_high_weight = 110.0, 68.0, 60.0
lb_low = BATTERY_KWH * 1000 / wh_kg_low_weight * LB_PER_KG
lb_likely = BATTERY_KWH * 1000 / wh_kg_likely * LB_PER_KG
lb_high = BATTERY_KWH * 1000 / wh_kg_high_weight * 1.25 * LB_PER_KG   # 25% more for box and cooling

rows = [
    # piece, unit, low, low_source, likely, likely_source, high, high_source, note
    ["Superconducting cable, whole job at 1 km scale: cable, ends, cooling, laying",
     "million 2026 $ per mile",
     PM("irwa_paper_low"), L("irwa_paper_low"), PM("shingal"), L("shingal"),
     PM("ampacity"), L("ampacity"),
     "Likely = Shingal, Korea, built 2019 (1 km, 23 kV, about 1,255 A). High = AmpaCity, Essen, 2013 "
     "(1 km, 10 kV, about 2,310 A). Low = a maker's 2010 paper estimate for a 1,000-mile, 5,000 MW line; "
     "nothing that long was ever built. No built cable is longer than about 1 km. Ours must carry "
     "5,400 to 10,800 A, more than any of these."],
    ["Superconducting cable alone, no cooling plant",
     "million 2026 $ per mile",
     0.5 * PM("shingal_cable_only"), GUESS + ": half of likely, if made in long runs",
     PM("shingal_cable_only"), L("shingal_cable_only"),
     2.0 * PM("shingal_cable_only"), GUESS + ": twice likely, because ours carries 4 to 9 times the amps per conductor",
     "Only one project splits its price: Shingal, 7.2 of its 14.9 million dollars was cable."],
    ["First short test line, whole project (180 to 610 m built so far)",
     "million 2026 $ in all",
     P("superrail"), L("superrail"),
     first_test_mid, L("bixby") + " and " + L("chicago_phase1"),
     P("lipa"), L("lipa"),
     "Low = SuperRail, Paris, 2022. High = Long Island, 2008. Likely = the middle of four: Paris, "
     "Columbus (2006), Chicago (2021), Long Island. Most of this is fixed cost, so it hardly depends on length."],
    ["Cooling plant: one station, 10 kW of cooling at about 69 K, with a back-up cooler",
     "million 2026 $ each",
     0.5 * P("shingal_cooling"), GUESS + ": half of likely, if built in a series",
     P("shingal_cooling"), L("shingal_cooling"),
     1.5 * P("shingal_cooling"), GUESS + ": one and a half times likely",
     "One real price only: Shingal's cooling plant was 6.3 million dollars in 2019."],
    ["Cooling plant: power used",
     "W of electricity per W of heat removed",
     12.5, TNSC, 15.0, GUESS + ": the value in spec/numbers.json",
     22.0, GUESS + ": the power engineer's draft report says real plants use about 22; I did not open that source",
     "Low = maker's design figure: 125 kW in for 10 kW of cooling at 70 K (2014)."],
    ["Ordinary buried DC line at grid scale (1,250 to 2,100 MW) with its converter stations",
     "million 2026 $ per mile",
     PM("soo_green"), L("soo_green"), dc_mid, GUESS + ": halfway between low and high",
     PM("chpe"), L("chpe"),
     "High = Champlain Hudson, 339 miles, built, power flowing since June 2026. Low = SOO Green, 349 miles "
     "beside a railroad, a 2019 plan. Both carry 15 to 65 times what I-71 needs."],
    ["Ordinary buried AC cable at grid voltage (69 kV and up), rural",
     "million 2026 $ per mile",
     PM("eei_rural_low"), L("eei_rural_low"), ac_mid, GUESS + ": the middle of the range on a ratio scale",
     PM("eei_rural_high"), L("eei_rural_high"),
     "A 2013 range for overhead lines moved underground, quoted by DOE in 2024. I could not open the MISO cost guide."],
    ["Ordinary buried cable at railway voltage (15 to 35 kV, three-phase), rural",
     "million 2026 $ per mile",
     PM("wps_rural"), L("wps_rural"), PM("nhec_rural_a"), L("nhec_rural_a"),
     PM("nhec_rural_b"), L("nhec_rural_b"),
     "All three are overhead lines moved underground. A new cable laid in the track's own trench should sit near the low end (guess)."],
    ["Grid connection with its substation, 20 to 40 MW, AC side only",
     "million 2026 $ each",
     grid_low, L("fra_substation"), grid_likely, L("miso_138_ring"),
     grid_high, L("miso_345_ring"),
     "Low = railway substation plus utility tie from the FRA report. Likely = new 138 kV yard plus two 40 MVA "
     "transformers; high = the same at 345 kV. The yard prices are second-hand. No price found for the "
     "rectifier that turns it into 1,500 V DC at this size: add it."],
    ["Power strip over the track (overhead line), per mile of track",
     "million 2026 $ per track-mile",
     PM("uk_tram_low"), L("uk_tram_low"), PM("fra_ocs_1998"), L("fra_ocs_1998"),
     PM("caltrain_built"), L("caltrain_built"),
     "Low and likely are poles and wire only. High = Caltrain as built (2024), all electric work with substations. "
     "UK main lines, all in: 2.1 to 2.5."],
    ["Power strip beside the track (third rail), per mile of track",
     "million 2026 $ per track-mile",
     PM("uk_tram_low"), GUESS + ": no third-rail price found; set equal to a light overhead line",
     PM("fra_ocs_1998"), GUESS + ": no third-rail price found; set equal to overhead poles and wire",
     PM("uk_main_high"), GUESS + ": no third-rail price found; set equal to a UK main line, all in",
     "NOT FOUND. These three are overhead-line prices standing in for a third rail."],
    ["Railway battery, 60 kWh, takes 250 kW: price",
     "2026 $ each",
     BATTERY_KWH * usd_kwh_low, BNEF,
     BATTERY_KWH * usd_kwh_likely, GUESS + ": 500 $ per kWh; no price found for a fast-charge railway pack",
     BATTERY_KWH * usd_kwh_high, L("fra_battery_tender"),
     "Low = ordinary North American pack price, end of 2025 (125 $ per kWh in 2026 $). High = the price per kWh "
     "of a whole railway battery car in the FRA report."],
    ["Railway battery, 60 kWh, takes 250 kW: weight",
     "lb each",
     lb_low, WIKI_LTO,
     lb_likely, GUESS + ": 68 Wh per kg, a figure a search showed for ABB's railway pack; the page would not open",
     lb_high, GUESS + ": 60 Wh per kg cells plus a quarter more for box and cooling",
     "Low = 110 Wh per kg, the top of the range for fast-charge (titanate) cells. A lighter iron-phosphate pack wears out sooner."],
    ["Railway battery, 60 kWh, takes 250 kW: full charges before it wears out",
     "full charges",
     2500, WIKI_LFP, 20000, SPECTRUM, 45000, WIKI_LTO,
     "Low = iron-phosphate cells (2,500 to 9,000). Likely = Toshiba titanate cells, 'over 20,000'. High = small high-power titanate cells."],
]

with open(os.path.join(HERE, "prices.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["piece", "unit", "low", "low_source", "likely", "likely_source",
                "high", "high_source", "note"])
    for r in rows:
        w.writerow([r[0], r[1], fmt(r[2]), r[3], fmt(r[4]), r[5], fmt(r[6]), r[7], r[8]])

# numbers.json: the same prices in the shape the engineers use. None of these keys is in
# spec/numbers.json, and nothing in that sheet needs to change because of this work.
KEYS = ["price_sc_cable_musd_per_mile", "price_sc_cable_alone_musd_per_mile",
        "price_sc_first_test_musd", "price_cooling_station_10kw_musd", "cooling_w_per_w_found",
        "price_buried_dc_musd_per_mile", "price_buried_ac_grid_musd_per_mile",
        "price_buried_feeder_musd_per_mile", "price_grid_connection_musd",
        "price_strip_overhead_musd_per_track_mile", "price_strip_third_rail_musd_per_track_mile",
        "price_battery_60kwh_usd", "battery_60kwh_lb", "battery_60kwh_full_charges"]
assert len(KEYS) == len(rows)
out = {"about": "Power-prices helper, December 25 2026. No number in spec/numbers.json needs to change "
                "because of this work. These are prices for the power engineer, all in 2026 US dollars, "
                "written by to_2026.py. 'source' is where the likely value comes from; low and high have "
                "their own links in prices.csv."}
for key, r in zip(KEYS, rows):
    out[key] = {"value": float(fmt(r[4])), "low": float(fmt(r[2])), "high": float(fmt(r[6])),
                "unit": r[1], "why": r[0] + ". " + r[8], "source": r[5]}
with open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
    f.write("\n")

# ---------------------------------------------------------------------------
# Print what was worked out.
print(f"Index: US consumer prices (CPI-U). 2026 = {CPI[2026]:.3f}, the average of Jan to Nov 2026.")
print(f"  One 2019 dollar = {CPI[2026] / CPI[2019]:.3f} dollars of 2026.  One 2010 dollar = {CPI[2026] / CPI[2010]:.3f}.")
print()
print("Superconducting cables, real projects (million 2026 $)")
print(f"  {'project':46} {'m':>6} {'volts':>7} {'amps':>6} {'in all':>7} {'per mile':>9}")
for pid, p in projects.items():
    if p["group"] in ("sc_cable", "sc_cable_plan", "sc_paper"):
        print(f"  {p['name'][:46]:46} {fmt(p['len_m'], 4) or '?':>6} {fmt(p['volts_n'], 4) or '?':>7} "
              f"{fmt(p['amps_n'], 3) or '?':>6} {fmt(P(pid)) or 'none':>7} {fmt(PM(pid)) or '-':>9}")
print()
print("Prices: low / likely / high")
for r in rows:
    print(f"  {r[0][:74]:74} {fmt(r[2]):>7} {fmt(r[4]):>7} {fmt(r[6]):>7}  {r[1]}")

# ---------------------------------------------------------------------------
# Three sums for I-71, using the shared number sheet where it has the number.
sheet = {}
sheet_path = os.path.join(HERE, "..", "..", "..", "spec", "numbers.json")
if os.path.exists(sheet_path):
    with open(sheet_path, encoding="utf-8") as f:
        sheet = json.load(f)
i71_mi = sheet.get("i71_mi", {}).get("value", 243)
heat_sheet = sheet.get("cable_heat_w_per_m", {}).get("value", 1.0)
wpw_sheet = sheet.get("cooling_w_per_w", {}).get("value", 15)
PIPES = 2            # guess: one cold pipe out and one back; 2 pipes x 1 W/m x 15 gives the brief's "about 12 MW"
STATION_KW = 10.0    # the size of the one cooling plant with a price
print()
print(f"I-71, {i71_mi} miles, {PIPES} cold pipes (guess):")
for label, w_per_m, w_per_w in (("number sheet", heat_sheet, wpw_sheet),
                                ("power engineer's draft, 1.3 to 1.9 W/m and 22 W per W", 1.6, 22.0)):
    heat_kw = i71_mi * MILE_M * w_per_m * PIPES / 1000.0
    stations = math.ceil(heat_kw / STATION_KW)
    print(f"  Cooling, {label}: {heat_kw:,.0f} kW of heat, {heat_kw * w_per_w / 1000:.1f} MW of electricity, "
          f"{stations} stations of {STATION_KW:.0f} kW, {stations * P('shingal_cooling') / 1000:.2f} billion 2026 $ "
          f"({stations * P('shingal_cooling') / i71_mi:.1f} million per mile)")
sc = [i71_mi * rows[0][k] / 1000 for k in (2, 4, 6)]
mv = [i71_mi * rows[7][k] / 1000 for k in (2, 4, 6)]
print(f"  Superconducting, whole job at the 1 km price: {sc[0]:.1f} / {sc[1]:.1f} / {sc[2]:.1f} billion 2026 $")
print(f"  Ordinary 15 to 35 kV buried cable:            {mv[0]:.2f} / {mv[1]:.2f} / {mv[2]:.2f} billion 2026 $ "
      f"(likely is {sc[1] / mv[1]:.0f} times less)")

# Battery life. The brief says today's 30 kWh pack goes through a full charge about every 35 miles.
KWH_PER_MILE = 30.0 / 35.0
miles_per_charge = BATTERY_KWH / KWH_PER_MILE
print(f"  Battery: {KWH_PER_MILE:.2f} kWh a mile through the battery (from the brief), so a 60 kWh pack is "
      f"one full charge per {miles_per_charge:.0f} miles.")
for label, cycles, price in (("iron-phosphate, low price", 2500, BATTERY_KWH * usd_kwh_low),
                             ("titanate, guessed price", 20000, BATTERY_KWH * usd_kwh_likely)):
    life = cycles * miles_per_charge
    print(f"    {label}: {cycles:,} charges = {life:,.0f} miles, {100 * price / life:.1f} cents a mile "
          f"for a {price:,.0f} $ pack")

# ---------------------------------------------------------------------------
# Hand checks, done on paper first. If a number in this file is changed by mistake, these stop the run.
checks = [
    (CPI[2026], 332.837, 0.001),
    (P("shingal"), 19.40, 0.01),             # 14.9 x 332.837 / 255.653
    (PM("shingal"), 31.22, 0.01),            # 19.40 / 0.62137 miles
    (PM("ampacity"), 41.23, 0.01),           # 13.5 x 1.3281 x 332.837 / 232.952 / 0.62137
    (P("superrail"), 10.30, 0.01),           # 8.6 x 1.0534 x 332.837 / 292.626
    (PM("chpe"), 17.70, 0.01),               # 6000 / 339
    (PM("fra_ocs_1998"), 1.016, 0.001),      # 0.958 x 332.837 / 313.698
    (PM("uk_tram_low"), 0.569, 0.001),       # 0.150 x 1.5452 x 1.609344 x 332.837 / 218.076
    (grid_low, 8.49, 0.01),                  # (4.5 + 3.5) x 332.837 / 313.698
]
for got, want, tol in checks:
    assert abs(got - want) <= tol, (got, want)
for r in rows:
    assert r[2] <= r[4] <= r[6], r[0]
    for src in (r[3], r[5], r[7]):
        assert src.startswith("http") or src.startswith(GUESS), src
print()
print(f"CHECK: {len(checks)} hand sums agree, {len(rows)} pieces have low <= likely <= high, "
      f"and every price has a link or the word guess.")
