"""What it costs if Cleveland's boxes change to trucks at the nearest clear ground we found, in Medina County, and not at the end of the line, mile 227.3. The yard's spot is the one drawn in the 3D (yards_check.py writes its true mile and its place on the map).
From mile 220.3 to the end every strip big enough for one yard is park land or has 26 or more buildings within 150 m (find.py crowd, parks.py). So each Cleveland box would go that much farther by truck (more_miles), and as much less on our line.
Those last miles would carry nothing until the branch to Toledo opens, so they could wait for it: what_can_wait_musd.
Same draws as every other money number (money5.py). The truck's hour, speed on the highway and full returns are guesses.
Run: python3 work/lead/north_yard/farther.py     Writes farther.json. It is not in the 27%."""
import contextlib, io, json, math, os, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "money5"))
with contextlib.redirect_stdout(io.StringIO()): import money5 as M
sys.path.insert(0, os.path.join(H, "..", "legs")); import near
np, D = M.np, M.D; rng = np.random.default_rng(219); n = len(M.T); tri = lambda a, b, c: rng.triangular(a, b, c, n); P3 = lambda z, d=0: [round(float(v), d) for v in np.percentile(z, (5, 50, 95))]
HERE = next(q for q in json.load(open(os.path.join(H, "yards_check.json"), encoding="utf-8")) if q["yard"] == "North end"); END, YARD, AT = 227.317, HERE["true_mile"], HERE["lon_lat"]; tip = max((p for q in near.LINES["the first line"] for p in q), key=lambda p: p[1]); town = lambda p: round(math.hypot((41.4995 - p[1]) * near.M_LAT, (-81.6937 - p[0]) * near.M_LON * math.cos(math.radians(41.35))), 1)          # Public Square: 41.4995 north, 81.6937 west
mid = json.load(open(os.path.join(H, "..", "..", "route-own", "data", "total.json"), encoding="utf-8"))["parts"]["last 13.4 miles, in the middle of I-71"]; more = END - YARD; stands = json.load(open(os.path.join(H, "..", "legs", "stands.json"), encoding="utf-8"))["towns"]; share = stands["Cleveland"]["stands"] / (stands["Cleveland"]["stands"] + stands["Cincinnati"]["stands"])
hour, mph, back = tri(80, 95, 110), tri(40, 50, 60), tri(.2, .5, .8)                                # $ an hour and full returns: work/inventor/ideas.py. Miles an hour on I-71: guess
truck = 2 * more / mph * hour / (1 + back)                                                         # there and back, shared with the box it brings home
X = M.X10; parts = M.b["parts"]; ours = more * sum(parts[k] for k in ("cars", "repairs", "power", "insurance")) / X["line"]      # what those miles cost on our own line
leg = truck - ours; a_box = M.b["ends"] * share * leg; new = M.yard + a_box; ch = lambda z: 100 * (1 - z / M.T)
near_end = [json.load(open(os.path.join(H, f), encoding="utf-8")) for f in ("crowd_220.3_223.8.json", "crowd_223.8_227.3.json")]; R = dict(yard_true_mile=YARD, buildings_within_490_ft=HERE["buildings_150m"], buildings_within_985_ft=HERE["buildings_300m"], nearest_protected_land_ft=round(HERE["park_m"] / .3048, -2), fewest_buildings_nearer_the_end=min(q["least_crowded"][0]["buildings_150m"] for q in near_end), more_miles=round(more, 1), city_legs_a_box=round(float(M.b["ends"]), 3), of_them_cleveland=round(share, 3), a_cleveland_box=P3(leg), an_average_box=P3(a_box, 1), door_to_door=[round(float(np.median(M.yard))), round(float(np.median(new)))], cheaper_pct=[P3(ch(M.yard)), P3(ch(new))], cheaper_pct_exact=[round(float(np.median(ch(M.yard))), 1), round(float(np.median(ch(new))), 1)],
         straight_miles_to_public_square=dict(end=town(tip), yard=town(AT)), what_can_wait_musd=[round(v / 13.4 * more) for v in mid], the_way_out_musd=[round(v / 3, 1) for v in json.load(open(os.path.join(H, "..", "..", "route-own", "data", "total.json"), encoding="utf-8"))["parts"]["3 flyovers: over I-71 after the gorge, into the middle, out at the end"]])
if __name__ == "__main__":
    json.dump(R, open(os.path.join(H, "farther.json"), "w", encoding="utf-8"), indent=1); [print(f"  {k:36s} {v}") for k, v in R.items()]
