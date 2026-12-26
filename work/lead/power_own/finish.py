"""Prices the power line on the chosen route and writes what the sheet, the report and the web map need. Run: python3 work/lead/power_route/finish.py"""
import contextlib, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as c, cable
with contextlib.redirect_stdout(io.StringIO()) as t1: cable.main()
import costs
with contextlib.redirect_stdout(io.StringIO()) as t2: costs.main()
open(os.path.join(HERE, "results", "cable.txt"), "w", encoding="utf-8").write(t1.getvalue()); open(os.path.join(HERE, "results", "costs.txt"), "w", encoding="utf-8").write(t2.getvalue())
load = lambda f: json.load(open(os.path.join(HERE, "results", f))); sim, k, cab = load("sim_all.json"), load("costs.json"), load("cable.json")
S, G = c.rows("strips.csv"), c.rows("grid.csv"); low = lambda f: min(r["lowest_level"] for n, r in sim.items() if f(n)); three = lambda w: dict(zip(("low", "value", "high"), k[w]["build_million_usd"]))
jan = [r for n, r in sim.items() if n.startswith("January")]
N = {"strips": len(S), "strip_route_miles": sum(float(s["miles"]) for s in S), "grid_connections": len(G), "january_average_mw": max(r["mean_mw"] for r in jan), "january_peak_mw": max(r["peak_mw"] for r in jan),
     "lowest_battery_all_on": low(lambda n: n.startswith("January")), "lowest_battery_connection_out": low(lambda n: "day, grid" in n), "lowest_battery_strip_out": low(lambda n: "dead all day" in n), "lowest_battery_cable_cut": low(lambda n: "cable cut" in n),
     "ordinary_musd": three("Ordinary cable"), "superconducting_musd": three("Superconducting all the way"), "mix_musd": three("The mix (my pick)"), "superconducting_costs_times_more": k["times_dearer"], "cooling_mw": k["Superconducting all the way"]["mw_cooling_or_lost"],
     "cooling_stations": cab["cooling_stations"], "saves_musd_a_year_against_diesel": k["saves_million_usd_a_year"], "mix_musd_a_year": k["The mix (my pick)"]["million_usd_a_year"], "mix_breaks_even_boxes_a_day": k["The mix (my pick)"]["breaks_even_boxes_a_day"],
     "engine_starts": sum(r["engine_starts"] for n, r in sim.items()), "runs": len(sim), "car_lb_in_this_test": c.P["car_lb"]}
json.dump(N, open(os.path.join(HERE, "numbers.json"), "w"), indent=1)
point = lambda r: {"type": "Point", "coordinates": [float(r["lon"]), float(r["lat"])]}
F = [{"type": "Feature", "geometry": point(s), "properties": {"kind": "power strip", "route_mile": float(s["i71_mile_mid"]), "miles": float(s["miles"])}} for s in S]
F += [{"type": "Feature", "geometry": point(g), "properties": {"kind": "grid connection", "route_mile": float(g["i71_mile"]), "station": g["station"], "kv": g["kv"], "utility": g["utility"], "miles_off": float(g["miles_from_i71"]), "source": g["source"]}} for g in G]
json.dump({"type": "FeatureCollection", "features": F}, open(os.path.join(HERE, "strips.geojson"), "w"))
print(json.dumps(N, indent=1))
