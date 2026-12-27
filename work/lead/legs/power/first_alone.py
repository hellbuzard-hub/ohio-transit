"""Until the branch to Toledo is built, the first line ends at Cleveland's yard, mile 219.7, and its last grid connection, at mile 226.4, isn't there yet. Do the strips, cables and batteries still hold?
The power engineer's own test (work/lead/power_own/power_sim.py: the coldest day of eleven Januaries, every connection out and every cable cut in turn) with the first line alone: its own towns' boxes, Cleveland's end moved to the yard, no strip past it. Boxes a day: 6,000, the number his own test used, well over the 3,330 we can count for the first line alone.
Three designs: "nine" leaves the last connection out. "early" adds the one at mile 181.8, which the plan builds later anyway (points.json), from the start. "yard" puts the last one at a real substation near the yard instead (picked here from work/power-engineer/data/substations_raw.json, OpenStreetMap, 138,000 volts or more, within 7 miles of the line).
Run: python3 work/lead/legs/power/first_alone.py nine|early|yard 55        seconds to work; say it again until nothing is left. Writes first_alone.json."""
import json, math, os, sys, time
design, secs = sys.argv[1], float(sys.argv[2]); sys.argv = [sys.argv[0], "0", "now"]; import day_plan as D, numpy as np
ps, c, X, HP = D.ps, D.c, D.X, D.HP; W = os.path.join(HP, "..", "..", ".."); YARD = next(q for q in json.load(open(os.path.join(W, "lead", "north_yard", "yards_check.json"), encoding="utf-8")) if q["yard"] == "North end")["true_mile"]; BOXES = 6000
_r = c.rows("strips.csv"); KEEP = [x for x in _r if float(x["i71_mile_mid"]) + float(x["miles"]) / 2 < YARD]; ps.strips = lambda: (np.array([float(x["i71_mile_mid"]) for x in KEEP]), np.array([float(x["miles"]) for x in KEEP])); mids = ps.strips()[0]
nine = [float(x["i71_mile"]) for x in c.rows("grid.csv") if float(x["i71_mile"]) < YARD]; KX, KY = math.cos(math.radians(41.2)) * 69.17, 69.05; road = c.Road(); RX, RY = road.lon * KX, road.lat * KY; CAND = []
for e in json.load(open(os.path.join(W, "power-engineer", "data", "substations_raw.json"), encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); kv = [int(v) for v in t.get("voltage", "").split(";") if v.strip().isdigit()]; p = e.get("center", e)
    if not kv or max(kv) < 138000 or "lat" not in p: continue
    d = np.hypot(RX - p["lon"] * KX, RY - p["lat"] * KY); i = int(np.argmin(d)); m = float(road.mile[i])
    if d[i] <= 7 and 208 < m <= YARD: CAND.append(dict(route_mile=round(m, 1), miles_off=round(float(d[i]), 2), name=t.get("name", "no name on the map"), kv=max(kv) // 1000, link=f"https://www.openstreetmap.org/{e['type']}/{e['id']}"))
pick = min(CAND, key=lambda q: q["miles_off"] + .25 * (YARD - q["route_mile"])) if CAND else None; EARLY = json.load(open(os.path.join(HP, "points.json"), encoding="utf-8"))["added"][1]["route_mile"]; CON = dict(nine=nine, yard=sorted(nine + [pick["route_mile"]]), early=sorted(nine + [EARLY]))[design]; ps.grid = lambda: np.array(CON)
c.HUBS = dict(c.HUBS, Cleveland=YARD - .3); D.END = lambda t: "Cleveland" if t in ("Cleveland", "North end") else "Cincinnati" if t in ("Cincinnati", "South end") else t
D.FLOW = [(a, b, v) for a, b, v in D.FLOW if a in X.FIRST_TOWNS and b in X.FIRST_TOWNS]; x = D.day(BOXES); far = (x["a"] > YARD) | (x["b"] > YARD); x = {k: v[~far] for k, v in x.items()}
for t in np.arange(-24, 24, .5):                                                             # his test cars, from end to end
    for a, b in ((.5, YARD - .3), (YARD - .3, .5)):
        for k, v in zip(("t", "a", "b", "full", "home", "probe"), (t, a, b, True, False, True)): x[k] = np.append(x[k], v)
o = np.argsort(x["t"], kind="stable"); CARS = {k: v[o] for k, v in x.items()}; CARS = (CARS, D.traffic.drag_codes(CARS)); C = ps.COLDEST; dark = (7.9, 7.9 + 1 / 6)
J = [("all on", {})] + [(f"connection at mile {CON[i]:.0f} out", dict(dead_grid=(i,), dark=dark)) for i in range(len(CON))] + [(f"cable cut north of mile {CON[i]:.0f}", dict(cut=i)) for i in range(len(CON) - 1)] + [(f"strip at mile {mids[i]:.0f} dead", dict(dead_strips=(i,))) for i in range(len(mids) - 3, len(mids))]
F = os.path.join(HP, "first_alone.json"); ALL = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}; me = ALL.get(design, {}); me = me if me.get("connections") == CON and me.get("boxes") == BOXES else dict(connections=CON, boxes=BOXES, strips=len(mids), cars_a_day=int(((CARS[0]["t"] >= 0) & ~CARS[0]["probe"]).sum()), near_the_yard=pick, amps_allowed=ps.AC_AMPS, cases={}); t0 = time.time()
for nm, k in J:
    if nm in me["cases"]: continue
    if time.time() - t0 > secs: break
    r, loads, feed = ps.run(keep_loads=True, cars=CARS, day=C, station_mw=10.0, grid_mw=50.0, **k); a, v, _ = ps.feeder(loads, feed, "two"); me["cases"][nm] = dict(lowest_battery=r["lowest_level"], amps=a, volts_lost_pct=v, busiest_connection_mw=max(r["grid_peak_mw"]), peak_mw=r["peak_mw"], mean_mw=r["mean_mw"]); ALL = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}; ALL[design] = me; json.dump(ALL, open(F, "w", encoding="utf-8", newline="\n"), indent=1)
q = me["cases"]; print(design, CON, "boxes", BOXES, "cars", me["cars_a_day"], "| near the yard:", pick); [print(f"  {k:36s} {v}") for k, v in sorted(q.items(), key=lambda z: -z[1]["amps"])[:7]]; print("lowest battery", min(v["lowest_battery"] for v in q.values()), "| most amps", max(v["amps"] for v in q.values()), "of", ps.AC_AMPS, "| most volts lost %", max(v["volts_lost_pct"] for v in q.values()), "|", len(J) - len(q), "runs left")
