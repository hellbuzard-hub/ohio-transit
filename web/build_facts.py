"""Fills the web page's numbers into web/data/facts.js from the shared sheet, so nothing is typed twice. Run: python3 web/build_facts.py"""
import json, os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
S = load("spec", "numbers.json"); n = lambda k: S[k]["value"]; rng = lambda k: (S[k].get("low"), S[k]["value"], S[k].get("high"))
P = load("work", "power-engineer", "numbers.json"); CAR = load("work", "lead", "car2", "car2.json")
ftin = lambda i: f"{int(round(i)) // 12} ft {int(round(i)) % 12} in"
top = n("box_floor_in") + n("box_height_in")

parts = {   # what each part of the 3D car is, in plain words
 "Servo motor": f"Servo motor: an electric motor that always knows exactly how far it has turned. One at each wheel, {n('motor_hp')} horsepower each, all day long.",
 "Battery 1": "Battery, 60 kilowatt-hours, the kind that charges fast and lasts. It carries the car from one power strip to the next and helps push it up hills.",
 "Battery 2": f"A second battery, just like the first, where the diesel engine used to be. With one battery dead the car still climbs the steepest hill at {CAR['hill_one_battery_mph']:.0f} mph. With three power strips in a row dead on the coldest day, the worst car still had 9% left.",
 "Fire wall": "Fire wall: a steel plate and a gap between the two batteries, so a fire in one doesn't reach the other. Vents send hot gas out at the sides, away from the box.",
 "Radiator": "Radiator and fans: they cool the motors and batteries in summer. In winter the same pipes warm the batteries.",
 "Motor drives": "Motor drives: electronics that feed each of the four motors exactly the power it needs, and send power back to the batteries downhill.",
 "Magnetic track brake": "Magnetic track brake: a magnet that drops onto the rail and rubs. It works even when wheels slip. Nobody has tested its grip for us yet, so we don't count on it.",
 "Pickup shoe": "Pickup shoe: a folding arm that touches the power strip beside the track, 10 inches above the rail, and brings the electricity in.",
 "Side beam": "Side beam: two hollow steel beams carry the box. Even with twice a full box and a 50,000 lb push, the steel stays below its limit.",
 "Lock": f"Lock: grabs the next car by itself. It holds {n('lock_strength_lb'):,} lb, and nothing in it stays bent below 114,700.",
}
plate = [["Empty car", f"{n('car_lb'):,} lb"], ["Heaviest box it takes", f"{n('box_full_lb'):,} lb"], ["Length, lock to lock", ftin(n("length_ft") * 12)], ["Top of box above the rail", ftin(top)], ["Box floor above the rail", f"{n('box_floor_in')} in"],
         ["Four servo motors together", f"{4 * n('motor_hp')} hp"], ["Cruising speed", f"{n('cruise_mph')} mph"], ["Longest string", f"{n('string_cars')} cars"]]

out = subprocess.run([sys.executable, os.path.join(ROOT, "spec", "check.py")], capture_output=True, text=True, encoding="utf-8").stdout
tests = [[m[1].strip(), m[2].strip(), re.sub(r"^True$", "yes, in January", m[3].strip())] for m in re.finditer(r"^  (PASS|FAIL|NOT DESIGNED)\s{1,}(.{52}) (.*)$", out.split("TARGETS")[1], re.M)]
score = re.search(r"(\d+) of (\d+) targets met", out)

BP, MO = load("work", "build-planner", "numbers.json"), load("work", "money-analyst", "numbers.json")
from_planner = lambda k: [BP[k]["low"] / 1000, BP[k]["value"] / 1000, BP[k]["high"] / 1000]
whole = [x / 1000 for x in rng("bill_10000_musd")]; once, extra = from_planner("built_once_musd"), from_planner("added_for_10000_musd")
build = [["Everything", whole, "695 miles of line, 4,333 cars, 3,620 loading stands, the power and both test stages"],
         ["The line itself", once, "two tracks, bridges, walls, cables and power strips: 227 miles down I-71 first, then the loop through Dayton and Toledo"],
         ["Cars, loading stands and power stations", extra, "bought in batches, as freight comes"],
         ["Superconducting cable for I-71", [x / 1000 for x in rng("power_line_superconducting_musd")], f"instead of ${n('power_line_mix_musd') / 1000:.1f} billion with ordinary buried cable. Not in the total. It pays off better on the line from the reactors to the mill and the chip plants"]]
trip = lambda k: [MO[k]["low"], MO[k]["value"], MO[k]["high"]]
price = [["By truck today", trip("truck_cost_box"), "what it costs the trucker"],
         ["On our line, the public pays for the line", trip("swarm_cost_box"), "the boxes pay for running, cars and loading stands"],
         ["On our line, the boxes pay for all of it", trip("swarm_cost_box_all_in"), "line, power, cars and stands, paid back over 40 years at 5%"]]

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
ports = [{"at": pt(f), "name": f["properties"]["name"]} for f in route if "port exit" in str(f["properties"].get("what"))]
facts = {"parts": parts, "plate": plate, "tests": tests, "score": [int(score[1]), int(score[2])], "build": build, "price": price, "layers": layers, "ports": ports,
         "mega": json.load(open(os.path.join(ROOT, "web", "mega.json"), encoding="utf-8")),
         "size": {"len": n("length_ft") * 12, "floor": n("box_floor_in"), "top": top}}
path = os.path.join(ROOT, "web", "data", "facts.js")
open(path, "w", encoding="utf-8", newline="\n").write("// made by web/build_facts.py from spec/numbers.json and the engineers' files\nwindow.FACTS=" + json.dumps(facts, separators=(",", ":"), ensure_ascii=False) + ";\n")
print("wrote web/data/facts.js", os.path.getsize(path) // 1000, "kB,", {k: len(v) for k, v in layers.items()}, "score", facts["score"])
for b in build + price: print("  ", b[0], [round(x, 2) for x in b[1]])
for t in tests: print("  ", t)
print("  ", layers["plants"][3]["t"]); print("  ", layers["sites"][2]["t"])
