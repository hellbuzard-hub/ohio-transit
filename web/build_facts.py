"""Fills the web page's numbers into web/data/facts.js from the shared sheet, so nothing is typed twice. Run: python3 web/build_facts.py"""
import csv
import json, os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
S = load("spec", "numbers.json"); n = lambda k: S[k]["value"]; rng = lambda k: (S[k].get("low"), S[k]["value"], S[k].get("high"))
FIX = load("work", "lead", "fix3", "fixes.json"); P = load("work", "power-engineer", "numbers.json"); CAR = load("work", "lead", "car2", "car2.json"); M5 = load("work", "lead", "money5", "money5.json")
ftin = lambda i: f"{int(round(i)) // 12} ft {int(round(i)) % 12} in"
top = n("box_floor_in") + n("box_height_in")

parts = {   # what each part of the 3D car is, in plain words
 "Servo motor": f"Servo motor: an electric motor that always knows exactly how far it has turned. One at each wheel, {n('motor_hp')} horsepower each, all day long.",
 "Battery 1": "Battery, 60 kilowatt-hours, the kind that charges fast and lasts. It carries the car from one power strip to the next and helps push it up hills.",
 "Battery 2": f"A second battery, just like the first, where the diesel engine used to be. With one battery dead the car still climbs the steepest hill at {CAR['hill_one_battery_mph']:.0f} mph. With three power strips in a row dead on the coldest day, a car with worn batteries still had 10% left.",
 "Fire wall": "Fire wall: a steel plate and a gap between the two batteries, so a fire in one doesn't reach the other. Vents send hot gas out at the sides, away from the box.",
 "Radiator": "Radiator and fans: they cool the motors and batteries in summer. In winter the same pipes warm the batteries.",
 "Motor drives": "Motor drives: electronics that feed each of the four motors exactly the power it needs, and send power back to the batteries downhill.",
 "Magnetic track brake": "Magnetic track brake: a magnet that drops onto the rail and rubs. It works even when wheels slip. Nobody has tested its grip for us yet, so we don't count on it.",
 "Pickup shoe": "Pickup shoe: a folding arm that touches the power strip beside the track, 10 inches above the rail, and brings the electricity in.",
 "Side beam": "Side beam: two hollow steel beams carry the box. Even with twice a full box and a 50,000 lb push, the steel stays below its limit.",
 "Lock": f"Lock: grabs the next car by itself. It holds {n('lock_strength_lb'):,} lb, and nothing in it stays bent below {n('lock_bends_lb'):,}.",
}
plate = [["Empty car", f"{n('car_lb'):,} lb"], ["Heaviest box it takes", f"{n('box_full_lb'):,} lb"], ["Length, lock to lock", ftin(n("length_ft") * 12)], ["Top of box above the rail", ftin(top)], ["Box floor above the rail", f"{n('box_floor_in')} in"],
         ["Four servo motors together", f"{4 * n('motor_hp')} hp"], ["Cruising speed", f"{n('cruise_mph')} mph"], ["Longest string", f"{n('string_cars')} cars"]]

out = subprocess.run([sys.executable, os.path.join(ROOT, "spec", "check.py")], capture_output=True, text=True, encoding="utf-8").stdout
tests = [[m[1].strip(), m[2].strip(), re.sub(r"^True$", "yes, in January", m[3].strip())] for m in re.finditer(r"^  (PASS|FAIL|NOT DESIGNED)\s{1,}(.{52}) (.*)$", out.split("TARGETS")[1], re.M)]
score = re.search(r"(\d+) of (\d+) targets met", out)

whole, once, extra = ([x / 1000 for x in rng(k)] for k in ("bill_10000_musd", "line_itself_musd", "bought_in_batches_musd"))
build = [["Everything", whole, "695 miles of line, 4,333 cars, 3,620 loading stands, the power and both test stages"],
         ["The line itself", once, "two tracks, bridges, walls, cables and power strips: 227 miles down I-71 first, then the loop through Dayton and Toledo"],
         ["Cars, loading stands and power stations", extra, "bought in batches, as freight comes"],
         ["Superconducting cable for I-71", [x / 1000 for x in rng("power_line_superconducting_musd")], f"instead of ${n('power_line_mix_musd') / 1000:.1f} billion with ordinary buried cable. Not in the total. On paper it pays off on the line from the reactors to the mill and the chip plants, but nobody has built one that size"]]
trip = lambda k: list(rng(k))
price = [["By truck today", trip("truck_cost_box"), "what it costs the trucker"],
         ["On our line, the public pays for the line", trip("swarm_cost_box"), "the containers pay for running, cars and loading stands"],
         ["On our line, containers pay for all of it", trip("swarm_cost_box_all_in"), "line, power, cars and stands, paid back over 40 years at 5%"]]

pt = lambda f: [round(c, 4) for c in f["geometry"]["coordinates"][:2]]
sites = load("work", "factory-planner", "sites.geojson")["features"]; strips = load("work", "lead", "power_route", "strips.geojson")["features"]; route = load("work", "line-engineer", "route.geojson")["features"]
clean = lambda s: re.sub(r"\s*\(.*?\)", "", str(s or "")).strip()
layers = {"plants": [], "sites": [], "power": []}
for f in sites:
    p = f["properties"]
    if p["layer"] == "plant": layers["plants"].append({"at": pt(f), "t": f"{clean(p['owner'])}, {clean(p['name'])}: {clean(p['makes'])}. " + (f"First freight: {p['first_freight']}. " if p.get("first_freight") else "") + f"{p['miles_off']} miles from the line."})
    else: layers["sites"].append({"at": pt(f), "t": f"New factory site: {clean(p['name'])}, {float(p['acres']):,.0f} acres, {p['county']} County, I-71 mile {p['i71_mile']}. Could make: {clean(p['make']).lower()}." if p.get("acres") else f"New factory site: {clean(p['name'])}, I-71 mile {p['i71_mile']}."})
for f in strips:
    p = f["properties"]
    if p["kind"] == "power strip": layers["power"].append({"at": pt(f), "s": 1, "t": f"Power strip, {p['miles']:g} miles long, {p['route_mile']:.0f} miles up the line. Cars fill their batteries here at 45 mph."})
    else: layers["power"].append({"at": pt(f), "t": f"Grid connection, 50 megawatts, {p['route_mile']:.0f} miles up the line and {p['miles_off']:.1f} miles from a {p['kv'].split(';')[0]} kV grid station. Any one can fail and the line keeps running."})
# more projects near the first line, and Ohio's own ports (the owner's wish of December 25). Where: work/mega-5000 and work/ohio-ports. How many boxes: the flows file, likely counts
flows = {}
for q in csv.DictReader(open(os.path.join(ROOT, "work", "mega-5000", "flows.csv"), encoding="utf-8")): flows[q["project"]] = flows.get(q["project"], 0) + float(q["boxes_likely"])
IDEA = {"Lake iron plant": "a plant that turns lake ore into iron for the steel mill. Trucks bring the iron to our line, 25 miles", "Steel users' park": "a park for tube mills and rack makers", "Car plant and its parts makers": "a car plant and the makers of its parts", "Food and drinks campus": "a campus for bottled drinks and packaged food", "Import warehouses at both ends": "warehouses for goods off the sea trains", "Scrap yards at the ports": "yards that collect scrap for the steel mill", "Four makers of bulky goods": "makers of furniture and other bulky goods", "Recycled paper mill": "a mill that turns old boxes into new cardboard", "Farm goods in the boxes going back": "a loading place for farm goods", "Data center gear": "server racks for the data centers"}
TAGS = {"Republic Steel": (["Iron plant"], [4, -13, "right"]), "Commerce Park 71": (["Steel users"], [-12, 9, "right"]), "5669 Greenwich": (["Car parts"], [13, 5, "left"]), "North Nelson": (["Car plant,", "food and drinks"], [10, 21, "left"]), "North Royalton": (["Warehouses"], [13, 5, "left"]), "Ontario Commerce": (["Paper mill"], [-12, 5, "right"]), "58.64 acre": (["Farm goods"], [13, 8, "left"]), "Rickenbacker South": (["Second train yard"], [13, 18, "left"]), "Mason Farm": (["Goods", "makers"], [-13, -14, "right"]), "SoftBank": (["Server racks"], [0, 24, "center"])}
layers["fresh"] = []
for f in load("work", "mega-5000", "sites.geojson")["features"]:
    p = f["properties"]; ks = [k.strip() for k in p["project"].split(";")]; k = p.get("main_site_of") or ks[0]; tag, label = next((v for a, v in TAGS.items() if p["name"].startswith(a)), (None, None))
    if p["name"].startswith("Rickenbacker"): what = "Idea: a second train yard for sea containers, beside the one that is there now. It could bring about 750 containers a day to our line (guess)."
    else: what = f"Idea: {IDEA[k]}, {flows[k]:,.0f} containers a day from this kind of project (guess)." + (" That is too few to pay for its own side track, so it is not in our count." if k == "Four makers of bulky goods" else "")
    layers["fresh"].append({"at": pt(f), "tag": tag, "label": label, "wide": int(k == "Data center gear"), "t": {"North Royalton 118 acres": "A site at North Royalton", "58.64 acre site, Ashland": "A site at Ashland"}.get(p["name"], p["name"]) + (f", {float(p['acres']):,.0f} acres" if p.get("acres") else "") + f". {what} The owner has not been asked."})
layers["fresh"].sort(key=lambda q: "Republic" not in q["t"])
PT = load("work", "ohio-ports", "ports.geojson")["features"]; DO = {"yes, first": "Connect it first: it is where the sea trains stop.", "wait": "Hold a strip of land for a short track, and wait for a box ship to promise to come.", "no track; truck": "No track. Trucks can carry a box from Mason, 28 miles.", "no": "No track. Nothing here rides in containers."}
SIDE = {"Rickenbacker": (["Rickenbacker"], [12, 17, "left"]), "Cleveland": (["Cleveland"], [12, 3, "left"]), "Toledo": (["Toledo"], [-12, 2, "right"]), "Cincinnati": (["Cincinnati"], [13, 6, "left"]), "Conneaut": (["Conneaut"], [-12, 4, "right"]), "Sandusky": (["Sandusky"], [0, 38, "center"]), "Ashtabula": (["Ashtabula"], [12, 20, "center"]), "Fairport Harbor": (["Fairport Harbor"], [-12, -3, "right"]), "Lorain": (["Lorain"], [0, -13, "center"]), "Mid-Ohio Valley": (["Marietta side"], [-13, 4, "right"]), "Portsmouth and Wheelersburg": (["Portsmouth"], [0, -13, "center"])}
layers["ports"] = []
for f in PT:
    p = f["properties"]
    if p["layer"] != "port": continue
    tag, label = SIDE[p["name"]]; do = next((v for k, v in DO.items() if p["build"] == k), None) or "Connect it second, once about 1,000 containers a day go to Cleveland. The docks alone could not pay for a track."
    layers["ports"].append({"at": pt(f), "tag": tag, "label": label, "yes": int(p["build"].startswith(("yes", "second"))), "t": f"{p['name']}. Handles {p['goods']}. Now: {p['handles_now']}. {do}"})
layers["links"] = [{"pts": [[round(a, 4), round(b, 4)] for a, b in f["geometry"]["coordinates"]], "wait": int(f["properties"]["build"] == "wait")} for f in PT if f["geometry"]["type"] == "LineString"]
ports = [{"at": pt(f), "name": f["properties"]["name"]} for f in route if "port exit" in str(f["properties"].get("what"))]
say = {"cheaper": S["results"]["cheaper_pct"]["value"], "public": f"{n('public_part_musd') / 1000:.1f}", "each": re.search(r"\$(\d+) a person", S["ohio_half_musd_a_year"]["note"])[1], "even71": f"{n('break_even_i71'):,}", "keep71": re.search(r"Upkeep alone needs ([\d,]+)", S["break_even_i71"]["note"])[1], "even71y": f"{n('break_even_i71_yards'):,}", "sixth": n("cheaper_pct_sixth_empty"), "likely": f"{M5['the whole line, ready for 10,000 a day'][3] / 1000:.1f}",
       "gate1": f"{n('dig_gate_first_piece'):,}", "sight": f"{n('freight_in_sight'):,}", "savebox": n("save_usd_a_box"), "pubbox": n("public_usd_a_box"), "opens": n("i71_opens"), "opens_fast": S["i71_opens"]["low"], "ready": n("ready_10000"), "ready_fast": S["ready_10000"]["low"], "stuck": n("dead_car_by_hand_min"),
       "bill": f"{n('bill_10000_musd') / 1000:.0f}", "over": f"{FIX['bill_45pct_over']:.1f}", "fast71": round(FIX["full_support"]["I-71, 1 in 10"]), "fastall": round(FIX["full_support"]["whole line, 1 in 10"]), "first": int(FIX["full_support"]["first test"]), "dig": int(FIX["full_support"]["leave to dig"] + .1),
       "fires": n("car_fires_a_year"), "late": round(100 * n("long_block_on_time")), "lost": f"{n('driving_jobs_lost'):,}", "jobs": f"{n('jobs_running'):,}", "named": 92}
sys.path.insert(0, os.path.join(ROOT, 'spec')); import extra_checks as X          # the stricter tests: how far a car needs to stop down a hill, and how slow it must go until the track brakes are proven
hill = next(t for t in X.rows if "even with a slow brake" in t[1]); say["stop"] = re.search(r"needs [\d,]+ flat, ([\d,]+) down 3%", hill[2])[1]; say["slow"], say["slowflat"] = S["wet_mph"]["low"], n("wet_mph")
WM = json.load(open(os.path.join(ROOT, "work", "lead", "worries", "ideas_money2.json"), encoding="utf-8")); odds = lambda k: round(100 * next(v for q, v in WM.items() if q.strip() == k)["chance"])
say.update(rush=round(1e4 * n("rush_moved"), -1).__int__(), worstday=f"{100 * S['on_time_track_shut']['low']:.1f}", days=json.load(open(os.path.join(ROOT, "work", "lead", "worries", "robust.json")))["3% of boxes out of the rush"]["days"], joins=f"{n('lock_test_joins'):,}", own=f"{n('own_land_musd') / 1000:.1f}", first71=f"{n('i71_built_musd') / 1000:.1f}", crossings=n("ambulance_crossings"), release=n("brake_release_musd"), crew=n("crew_usd_box"), odds0=odds("in the middle of I-71"), odds1=odds("own land with ChatGPT's extra costs and a spur every 8 miles"), odds2=odds("and the state pays for the truck miles at their federal worth"))
TX = json.load(open(os.path.join(ROOT, "work", "lead", "tax", "counties.json"), encoding="utf-8"))["our split, middle"]; assert [q[0] for q in TX["counties short"]] == ["Delaware"]          # the page names the one county
say.update(taxpct=n("megalopolis_tax_pct"), taxline=f"{n('megalopolis_tax_line'):,}", taxbn=f"{n('megalopolis_tax_musd') / 1000:.1f}", taxyears=round(n("megalopolis_tax_years")), taxspan=f"{S['megalopolis_tax_years']['low']} to {S['megalopolis_tax_years']['high']}", delaware=round(TX["owed_musd"]), taxlost=round(100 * json.load(open(os.path.join(ROOT, "work", "lead", "tax", "megalopolis.json"), encoding="utf-8"))["lost to reaction"]["used"][1]))
low = next(t for t in X.rows if "21 ft above the rail" in t[1]); say["low"], say["seen"] = re.match(r"(\d+) of (\d+) do not", low[2]).groups()
facts = {"say": say, "tax": [n("megalopolis_tax_line"), n("megalopolis_tax_pct") / 100], "parts": parts, "plate": plate, "tests": tests, "score": [int(score[1]), int(score[2])], "build": build, "price": price, "layers": layers, "ports": ports,
         "mega": json.load(open(os.path.join(ROOT, "web", "mega.json"), encoding="utf-8")),
         "size": {"len": n("length_ft") * 12, "floor": n("box_floor_in"), "top": top}}
curl = lambda o: {k: curl(v) for k, v in o.items()} if isinstance(o, dict) else [curl(v) for v in o] if isinstance(o, list) else re.sub(r"(?<=\w)'(?=\w|\s)", "’", o) if isinstance(o, str) else o   # typographer's apostrophes in the words; the keys stay as they are
path = os.path.join(ROOT, "web", "data", "facts.js")
open(path, "w", encoding="utf-8", newline="\n").write("// made by web/build_facts.py from spec/numbers.json and the engineers' files\nwindow.FACTS=" + json.dumps(curl(facts), separators=(",", ":"), ensure_ascii=False) + ";\n")
print("wrote web/data/facts.js", os.path.getsize(path) // 1000, "kB,", {k: len(v) for k, v in layers.items()}, "score", facts["score"])
for b in build + price: print("  ", b[0], [round(x, 2) for x in b[1]])
for t in tests: print("  ", t)
print("  ", layers["plants"][3]["t"]); print("  ", layers["sites"][2]["t"])
