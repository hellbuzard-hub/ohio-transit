"""Makes data/sea.js for the page: the map from Columbus to the sea, the bars that add up to 5,000 a day, and the words that carry numbers.
Run from the project root: python3 web/build_sea.py   Reads the shared sheet, work/lead/settle6/new.json, work/sea-line and work/lead/sea_map."""
import json, math, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); J = lambda *p: json.load(open(os.path.join(R, *p), encoding="utf-8"))
geo = J("work", "sea-line", "route.geojson")["features"]; states = J("work", "lead", "sea_map", "states.json"); NEW = J("work", "lead", "settle6", "new.json") if os.path.exists(os.path.join(R, "work", "lead", "settle6", "new.json")) else {}
route = []
for f in geo:
    if f["geometry"]["type"] == "LineString": p = [[round(x, 3), round(y, 3)] for x, y, *_ in f["geometry"]["coordinates"]]; route += p[1:] if route and math.dist(route[-1], p[0]) < .05 else p
pt = lambda f: [round(v, 3) for v in f["geometry"]["coordinates"][:2]]; pts = [f for f in geo if f["geometry"]["type"] == "Point"]; kind = lambda k: [f for f in pts if f["properties"]["kind"] == k]
# name on the map, where the word sits (dx, dy, anchor), an end of the line?, left off a phone?, where it sits on a phone
SAY = {"Rickenbacker": ["Columbus", [2, 26, "middle"], True, False, [4, 24, "middle"]], "Zanesville": ["Zanesville", [0, -11, "middle"], False, True, None], "Wheeling": ["Wheeling", [-6, 22, "middle"], False, True, None], "New Stanton": ["Pittsburgh", [0, -12, "middle"], False, False, [0, -10, "middle"]], "Carlisle": None, "Harrisburg": ["Harrisburg", [0, -12, "middle"], False, False, [0, -10, "middle"]], "Lehigh": ["Allentown", [-2, -12, "middle"], False, True, None], "Port Newark": ["Port Newark", [8, -16, "end"], True, False, [2, -13, "end"]]}
stops = []
for f in kind("stop"):
    k = next((k for k in SAY if k in f["properties"]["name"]), None); q = SAY.get(k)
    if q: stops.append(pt(f) + [q[0], q[1], q[2], q[3], q[4]])
others = [[-76.61, 39.28, "Baltimore", [8, 14, "start"]], [-75.15, 39.93, "Philadelphia", [-9, 14, "end"]], [-76.33, 36.95, "Norfolk", [-9, -6, "end"]]]
out = dict(window=[-85.0, 36.80, -73.6, 42.05], states=states, route=route, tunnels=[pt(f) for f in kind("tunnel")], stops=stops, others=others, trains=[[[-76.33, 36.95], [-82.94, 39.77], -.55], [[-74.17, 40.68], [-82.94, 39.77], 1.25]],
           alt="Map of a line from Columbus, Ohio, east through Wheeling, past Pittsburgh and Harrisburg, to Port Newark beside New York", need=NEW.get("need", []), rows=NEW.get("rows", []), say=NEW.get("say", {}), sea=NEW.get("sea", []), ports=NEW.get("ports", []))
open(os.path.join(R, "web", "data", "sea.js"), "w", encoding="utf-8", newline="\n").write("window.SEA=" + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n"); print("web/data/sea.js", os.path.getsize(os.path.join(R, "web", "data", "sea.js")), "bytes,", len(route), "points on the route,", len(stops), "stops,", len(out["rows"]), "bars")
