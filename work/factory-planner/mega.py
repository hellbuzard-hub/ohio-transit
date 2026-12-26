"""Every sum behind mega.md. Prints each number, writes mega_flows.csv, mega.geojson, mega_out.json and the mega block
in numbers.json. (low, likely, high). 'guess' marks a number with no page behind it. Tons are short tons, 2,000 lb."""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); R = {}
def say(k, v, unit=""):
    R[k] = v; r = lambda x: round(x, 1) if isinstance(x, float) and abs(x) < 100 else (round(x) if isinstance(x, (int, float)) else x)
    print(f"{k}: {tuple(map(r, v)) if isinstance(v, tuple) else r(v)} {unit}")
tri = lambda f: tuple(f(i) for i in range(3))
CARGO_T, DAYS = 58400 / 2000, 350
NUCOR = "https://nucor.com/westvirginia"; TSMC = "https://www.kbtx.com/2026/11/24/tsmc-arizona-offers-look-what-could-come-brazos-county/"
MDPI = "https://www.mdpi.com/2227-9717/9/2/402"; WS = "https://worldsteel.org/wp-content/uploads/Water-management-in-the-steel-industry.pdf"
MICRON = "https://www.nist.gov/system/files/documents/2025/11/07/2025_1105_MicronNY_FEIS_Final.pdf"; MIT = "https://web.mit.edu/kshirvan/www/research/ANP201%20TR%20CANES.pdf"; EIS = "https://www.energy.gov/sites/prod/files/EIS-0476-FEIS_Part1-2012.pdf"
PARCEL = "https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0"
USGS3D = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"

print("\n-- STEEL, 10 million short tons of coil a year")
T = 10e6; crude = T / 0.94                                   # 94% of melted steel ends as coil: guess
say("steel_boxes_if_all_rode", T / CARGO_T / DAYS, "full boxes a day")
say("steel_acres", (3000, 4500, 1700 / 3 * 10), "acres; high = Nucor West Virginia's 1,700 acres for 3 million tons, others guess")
# electricity, kWh per metric ton: melting from MDPI table 2 (scrap 340-390, mostly-DRI 530-680), mixed 75/25; rolling and the rest are guesses
melt = tri(lambda i: .75 * (340, 365, 390)[i] + .25 * (530, 605, 680)[i]); rest = (150, 220, 320)
kwh = tri(lambda i: (melt[i] + rest[i]) * .9072); say("steel_kwh_per_ton", kwh, "kWh a short ton melted")
steel_avg = tri(lambda i: crude * kwh[i] / 8760 / 1000); say("steel_mw_avg", steel_avg, "MW")
steel_pk = tri(lambda i: steel_avg[i] * (1.4, 1.6, 1.8)[i]); say("steel_mw_peak", steel_pk, "MW (peak is 1.4 to 1.8 times average: guess)")
used = tri(lambda i: T / 365 * .9072 * (28.1 - 26.5) * 264.17 / 1e6 * (.7, 1, 1.4)[i]); say("steel_water_used_mgd", used, "million gallons a day used up; worldsteel 28.1 in, 26.5 out, m3 a tonne; spread is a guess")
say("steel_water_supply_mgd", tri(lambda i: used[i] * (1.2, 1.4, 1.6)[i]), "million gallons a day to bring in, water reused on site; extra is a guess")
say("steel_scrap_mt", crude / .92 * .75 / 1e6, "million tons a year; 92% yield (MDPI 90-94), 75% scrap: guess")
say("steel_iron_mt", crude / .92 * .25 / 1e6, "million tons a year of pig iron or hot-briquetted iron")
say("steel_scrap_pct_of_us_exports", 100 * R["steel_scrap_mt"] / (13 * 1.1023), "% of all the scrap the US exports, 13 million metric tons in 2025, USGS")
say("steel_workers", (600 / 3 * 10, 800 / 3 * 10, 1300 / 2.98 * 10), "from Sinton, Nucor West Virginia, Hyundai")
say("steel_cost_busd", (9.0, 4.0 / 3 * 10, 5.8 / 2.98 * 10), "$ billion; likely = Nucor WV per ton, high = Hyundai with ironmaking, low = guess")
use = 95 * 1.1023; say("us_steel_use_mt", use, "million short tons, 2025, USGS"); say("mill_pct_of_us_use", 10 / use * 100, "%")
say("mill_pct_of_imports", 10 / (24 * 1.1023) * 100, "% of all US steel imports, 2025, USGS"); say("cliffs_ohio_mt", 3.5 + 2.7, "million tons a year, Cleveland plus Middletown, Cliffs 10-K")
say("us_mills_running_pct", 82 / 105 * 100, "% of US steelmaking room in use, 2025, USGS")

print("\n-- what really rides")
ride = (.10, .40, .70); coil = tri(lambda i: R["steel_boxes_if_all_rode"] * ride[i]); say("coil_boxes", coil, "a day out (10, 40, 70% of the tons ride: guess)")
sc = tri(lambda i: R["steel_scrap_mt"] * 1e6 * (.03, .10, .30)[i] / CARGO_T / DAYS); say("scrap_boxes", sc, "a day in (3, 10, 30% of the scrap: guess)")

say("trains_a_day", (T * (1 - ride[1]) + R["steel_scrap_mt"] * 1e6 * .9 + R["steel_iron_mt"] * 1e6) / DAYS / 10000, "loaded trains a day for what doesn't ride (10,000 tons a train: guess)")
print("\n-- CHIPS, New Albany")
F = 8; say("fabs", F, "factories: my pick")
mic = 15674e3 / 8760 / 4; say("micron_mw_avg_per_fab", mic, "MW; Micron New York, 15,674 GWh a year for four, federal study")
fab = (1880 / 10, 500 / 2, mic / .85); say("chip_mw_per_fab_peak", fab, "MW; low = TSMC Phoenix 1,880 MW over ten, likely = AEP's 500 MW for Intel's two, high = Micron")
chip_pk = tri(lambda i: F * fab[i] + (40, 60, 100)[i]); say("chip_mw_peak", chip_pk, "MW, with a wafer plant of 40/60/100 MW (guess)")
chip_avg = tri(lambda i: chip_pk[i] * .85); say("chip_mw_avg", chip_avg, "MW; 85% of peak: guess")
raw = 4.75 / (1 - .65); say("chip_water_mgd", (F * raw * .10, F * raw * .20, F * 48 / 4), "million gallons a day; TSMC takes 4.75 for one working fab reusing 65%: low 90% reuse, likely 80%; high = Micron's 48 for four")
say("chip_acres", (1200, 2000 / 10 * F, 2000), "acres; likely = TSMC's 2,000 for 10 fabs"); say("chip_workers", (1500 * F, 2000 * F, 2300 * F), "TSMC says 6,000 for three")
say("chip_cost_busd", (14 * F, 20 * F, 26.5 * F), "$ billion; low = Intel's $28bn for two, high = TSMC's $265bn over ten, likely guess")
waf = F * 40000; say("wafers_month", waf, "a month (40,000 a fab: guess)"); say("chip_boxes_month", waf * .128 * 2.2046 / 58400, "boxes a month of finished wafers by weight, 128 g each")
say("polysilicon_boxes_year", waf * 12 * .3 * 2.2046 / 58400, "boxes a year of polysilicon, 300 g a wafer: guess")
cin = tri(lambda i: F * (2., 6., 15.)[i]); cout = tri(lambda i: F * (1., 3., 8.)[i]); say("chip_in", cin, "boxes a day (2, 6, 15 a fab: guess)"); say("chip_out", cout, "boxes a day (1, 3, 8 a fab: guess)")

print("\n-- NUCLEAR, Perry")
# the line's own part, from the shared sheet and the day-long power run on the drawn route (the ninth audit, December 25: this still held 77 and 131, an older and shorter plan)
_S = json.load(open(os.path.join(H, "..", "..", "spec", "numbers.json"), encoding="utf8")); _P = json.load(open(os.path.join(H, "..", "lead", "power_own", "numbers.json"), encoding="utf8"))
line_avg = _S["power_avg_mw"]["value"]; line_pk = _P["january_peak_mw"] * line_avg / 48                       # the first line takes 48 MW on an ordinary day (the sheet) and 139.9 at the worst minute of the coldest day in our weather data; the whole line is scaled the same way
say("line_mw_peak", line_pk, "MW, the whole line on the coldest day: the first line's 140, scaled from 48 to its whole average")
avg = tri(lambda i: steel_avg[i] + chip_avg[i] + line_avg); pk = tri(lambda i: steel_pk[i] + chip_pk[i] + line_pk); say("all_mw_avg", avg, "MW"); say("all_mw_peak", pk, "MW, all peaks at once")
U = 1117; n = 0
def need(mw):
    k = 1
    while (k - 1) * U < mw * 1.05: k += 1                    # 5% lost on the way: guess
    return k
say("reactors_needed_average", tri(lambda i: need(avg[i])), "AP1000s to carry the average with one down"); say("reactors_needed", tri(lambda i: need(pk[i])), "AP1000s to carry all peaks at once with one down"); n = R["reactors_needed_average"][1]
say("three_reactors_spare_one_down", 2 * U - avg[1] * 1.05, "MW to spare on the average if only three are built")
say("reactors", n); mw = n * U; say("nuclear_mw", mw, "MW"); say("nuclear_mw_one_down", mw - U, "MW"); say("short_at_peak_one_down", max(0, pk[1] * 1.05 - (mw - U)), "MW from the grid"); say("short_at_peak_all_up", max(0, pk[1] * 1.05 - mw), "MW")
say("spare_average_all_up", mw - avg[1] * 1.05, "MW left to sell on an average hour"); say("nuclear_acres", 324 / 2 * n, "acres built on for good; Vogtle's pair 324"); say("nuclear_water_mgd", .021 * 3000 * .6463 / 2 * n, "million gallons a day of lake water used up; Vogtle's pair is 2.1% of 3,000 cubic feet a second")
say("nuclear_cost_busd", tri(lambda i: mw * (6200, 9300, 11625)[i] / 1e6), "$ billion before interest; likely and high = MIT new site; low = guess"); say("nuclear_cost_with_interest_busd", tri(lambda i: mw * (6200, 9300, 11625)[i] * 1.23 / 1e6), "$ billion; 1.23 is Vogtle's, MIT")
say("nuclear_years", (4 + 80 / 12, 5 + 88 / 12 + 1.5, 6 + 96 / 12 + 4), "years to the last one; building 80-96 months is MIT's, the rest guess"); say("nuclear_workers", (450 * n, 600 * n, 800 * n), "guess")

print("\n-- FLOWS"); rows = []
def add(a, b, x, what, p): rows.append([a, b, round(x, 1), what, p, "guess"])
D = {"Columbus South": 14, "Columbus North": 12, "Cleveland": 15, "Toledo": 14, "Sidney-Anna": 9, "Dayton": 8, "Cincinnati": 10, "Findlay": 5, "Sandusky-Norwalk": 4, "Lordstown": 4, "Mansfield": 3, "Mingo Junction": 2}
for h, w in D.items(): add("Jeffersonville", h, coil[1] * w / 100, "steel coil" + (", some to go on by lake, river or rail" if h in ("Cleveland", "Toledo", "Cincinnati", "Mingo Junction") else ""), "steel")
for h, w in {"Cleveland": 30, "Columbus South": 25, "Cincinnati": 20, "Toledo": 15, "Dayton": 10}.items(): add(h, "Jeffersonville", sc[1] * w / 100, "steel scrap, riding back in the coil boxes", "steel")
for h, w in {"Cleveland": 35, "Toledo": 25, "Cincinnati": 25, "Dayton": 15}.items(): add(h, "Columbus North", cin[1] * w / 100, "chip factory supplies, spare parts and packing; nothing dangerous", "chips"); add("Columbus North", h, cout[1] * w / 100, "empty packing, scrap parts, plain waste", "chips")
hubs = json.dumps(open(os.path.join(H, "..", "..", "sim", "swarm.c"), encoding="utf8").read()); assert all(r[0] in hubs and r[1] in hubs for r in rows)
csv.writer(open(os.path.join(H, "mega_flows.csv"), "w", newline="", encoding="utf8")).writerows([["from", "to", "boxes_per_day", "what", "project", "source"]] + rows)
tot = tri(lambda i: coil[i] + sc[i] + cin[i] + cout[i]); say("mega_boxes", tot, "a day"); say("times_too_small_for_10000", 10000 / tot[1], "of these programs needed for 10,000 a day"); say("csv_total", sum(r[2] for r in rows), "a day in the file")
say("pct_of_1000", tuple(t / 10 for t in tot), "%"); say("pct_of_10000", tuple(t / 100 for t in tot), "%"); say("with_todays_1240", tot[1] + 1240, "a day, adding the 1,240 that could ride today (guess)")
say("everything_rides", R["steel_boxes_if_all_rode"] + R["steel_scrap_mt"] * 1e6 / CARGO_T / DAYS + cin[2] + cout[2], "a day if every ton of coil and scrap rode, and chips came in high")
for name, out_, in_ in (("Jeffersonville", coil, sc), ("New Albany", cout, cin)):
    hr = tri(lambda i: (out_[i] + in_[i]) / 24); say(f"port_{name}_per_hour", hr, "boxes an hour"); say(f"port_{name}_busy", tri(lambda i: 2.5 * (out_[i] * 1.1 + in_[i] * 1.9) / 24 / 60 / .6), "slides needed at 2.5 times the average hour, 60% busy (guesses)")

print("\n-- LAND AND TIME"); par = json.load(open(os.path.join(H, "mega_parcels.json")))
say("steel_years", (5, 9, 14), "guess"); say("chip_years", (8, 12, 18), "guess"); say("mall_acres", 41.78 + 7.57, "acres at the outlet mall's address, parcel map (mega_owner_check.py)")
say("four_biggest_farm_addresses", sum(t["acres"] for t in par["Jeffersonville"]["top"][:4]), "acres near Jeffersonville"); intel = next(t["acres"] for t in par["New Albany (Intel)"]["top"] if "SANTA CLARA" in t["mail"]); say("intel_acres", intel, "acres, parcel map"); say("chip_acres_short", 1600 - intel, "acres")
say("cliffs_named_boxes", 26.7 * 2, "of the 92, from demand.csv")
print("\n-- MAP"); feats = []
flat = json.load(open(os.path.join(H, "mega_flat.json"))) if os.path.exists(os.path.join(H, "mega_flat.json")) else {}
def pt(name, kind, lon, lat, what, acres, mw_, o, i, why, miss, src):
    f = flat.get(name.split(",")[0].split(" ")[0]); feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, "properties": dict(name=name, kind=kind, what=what, acres=acres, megawatts=mw_, boxes_out=o, boxes_in=i, why_here=why, missing=miss, easy_ground_pct_of_9_sq_mi=f["easy_pct"] if f else None, sources=src)})
q = lambda x: round(x)
pt("Perry", "nuclear", -81.1433, 41.8008, f"{n} AP1000 reactors beside the one running", q(R["nuclear_acres"]), mw, 0, 0, "A reactor runs here now, a second was begun, and Lake Erie cools it", "An owner willing to build, a licence, a lake water permit, and power lines south", [EIS, MIT, "https://en.wikipedia.org/wiki/Perry_Nuclear_Generating_Station"])
pt("Jeffersonville", "steel", -83.60, 39.605, "10 million ton electric arc furnace mill", 4500, q(steel_avg[1]), q(coil[1]), q(sc[1]), "The flattest ground of six sites, on the line, by a 345 kV station", "Land from many farm owners, about 15 million gallons of water a day, and iron by rail", [PARCEL, USGS3D, NUCOR])
pt("New Albany", "chips", -82.712, 40.1149, f"{F} chip factories and a wafer plant", 1600, q(chip_avg[1]), q(cout[1]), q(cin[1]), "Intel is building here and the line stops here", "Customers for the chips, about 770 more acres, water and power", [TSMC, MICRON, PARCEL])
pt("Conneaut", "turned down", -80.555, 41.945, "steel mill, runner-up", 4500, q(steel_avg[1]), 0, 0, "Lake water, an ore dock and rail", "Much of the old U.S. Steel shore is now park land, and it is 56 miles in a straight line from our nearest stop, Lordstown", [PARCEL, USGS3D])
pt("Lorain", "turned down", -82.125, 41.45, "steel mill", 4500, q(steel_avg[1]), 0, 0, "Old steel town with a lake port", "The mill land is split and far too small, with homes around it", [PARCEL, USGS3D])
pt("Piketon", "turned down", -83.0, 39.01, "steel mill", 4500, q(steel_avg[1]), 0, 0, "Big federal site with rail", "Promised to a 10,000 MW data center, hilly, and not on our line", ["https://wtop.com/national/2026/03/trump-officials-announce-10-gigawatt-data-center-gas-plants-for-former-ohio-uranium-site/", USGS3D])
pt("Conesville", "turned down", -81.862, 40.18, "steel mill", 4500, q(steel_avg[1]), 0, 0, "River water, a 345 kV station, rail, near our Coshocton stop", "Only 500 acres on offer now, and hills round it. Good for a smaller mill", ["https://conesvilleindustrialpark.com/utilities/", USGS3D])
pt("Haverhill", "turned down", -82.825, 38.59, "steel mill", 4500, q(steel_avg[1]), 0, 0, "Ohio River water and barges", "Split owners, hills behind, not on our line", [PARCEL, USGS3D])
json.dump({"type": "FeatureCollection", "about": "Plans, not named shippers. Boxes are guesses.", "features": feats}, open(os.path.join(H, "mega.geojson"), "w", encoding="utf8"), indent=1)
json.dump(R, open(os.path.join(H, "mega_out.json"), "w"), indent=1)
b = lambda k, u, why: {"low": round(R[k][0], 1), "value": round(R[k][1], 1), "high": round(R[k][2], 1), "unit": u, "status": "guess", "why": why, "source": "work/factory-planner/mega.py"}
N = os.path.join(H, "numbers.json"); d = json.load(open(N, encoding="utf8"))
d["mega"] = {"about": "Three plans the user asked for on December 25, 2026. Plans, never named shippers: keep apart from the 92.", "boxes": b("mega_boxes", "boxes a day", "coil and scrap at Jeffersonville, supplies at New Albany; nuclear ships none"),
 "steel_mw_avg": b("steel_mw_avg", "MW at Jeffersonville", "average"), "steel_mw_peak": b("steel_mw_peak", "MW at Jeffersonville", "peak"), "chip_mw_avg": b("chip_mw_avg", "MW at New Albany", "average"), "chip_mw_peak": b("chip_mw_peak", "MW at New Albany", "peak"),
 "all_mw_avg": b("all_mw_avg", "MW", f"with the line's {line_avg}"), "all_mw_peak": b("all_mw_peak", "MW", f"with the line's {line_pk:.0f}, all peaks at once"),
 "nuclear_mw": {"value": mw, "unit": "MW at Perry", "status": "design", "why": f"{n} AP1000 reactors of 1,117 MW: carries the average with one down", "source": "work/factory-planner/mega.py"}, "nuclear_cost": b("nuclear_cost_busd", "$ billion before interest", "MIT's cost for a new site"), "steel_cost": b("steel_cost_busd", "$ billion", "scaled from Nucor and Hyundai"), "chip_cost": b("chip_cost_busd", "$ billion", "scaled from Intel and TSMC"),
 "steel_acres": b("steel_acres", "acres", "scaled from other mills"), "chip_acres": b("chip_acres", "acres", "scaled from TSMC"), "steel_water": b("steel_water_supply_mgd", "million gallons a day", "water reused on site"), "chip_water": b("chip_water_mgd", "million gallons a day", "scaled from TSMC")}
json.dump(d, open(N, "w", encoding="utf8"), indent=1)
