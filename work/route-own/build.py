"""Writes route_own.geojson: the whole first line on the new route, in the same style as work/line-engineer/route.geojson, with the stops, the four factory parks, the rescue spurs and the flyovers.
Run: python3 work/route-own/build.py       After spurs.py, price_own.py and total.py. Also writes data/parks.json.
Two rules for whoever reads it: "miles" is the true length of a stretch and the stretches add up to the whole line; the I-71 miles only say which stretch of highway lies beside it."""
from spurs import *
TOT = json.load(open(D("total.json")))
OLDF = json.load(open(os.path.join(LE, "route.geojson"), encoding="utf-8"))["features"]; WT = [whole(v) for v in C.V]; T3 = lambda f: [round(f(v) / 1e6, 1) for v in C.V]
# ---------------------------------------------------------------- stretches
WHY = [(0, 7.7, "Beside I-71 on its north-west side, up to a mile out. The first sketch, a mile east, ran through South Lebanon, a golf course and the bottom land of the Little Miami, a national scenic river. This way slips between Lebanon and the highway; 1.8 miles of it is inside Lebanon's city limits."),
       (9.6, 14.2, "Stays on the north-west side until it is past Fort Ancient, a World Heritage site about a mile south-east of the gorge, then crosses over I-71 once."),
       (14.2, 37, "About a mile east of I-71, as in the first sketch, moved a little off Vandervorts Corners at mile 15 and further from Clinton Field, a public airport, at mile 23."),
       (37, 44, "Passes south of the US 35 exit and Jeffersonville, beside the spot we drew for the mill."),
       (44, 66.3, "About a mile east. Crosses Big Darby Creek, a scenic river, once, south of Harrisburg. The first sketch ran through 1.4 miles of Battelle Darby Creek Metro Park."),
       (66.3, 73.7, "Cuts the corner to the old plan's way round Columbus and meets it 5.4 miles in."),
       (127.2, 157, "Leaves the old plan's way round Columbus 7.6 miles before its end and cuts the corner, then runs about a mile to a mile and a half east of I-71, past Marengo and Chesterville. Touches the edge of a protected farm at mile 145."),
       (157, 163, "Through the open ground between Bellville and I-71; 0.3 mile is inside the village limits. Two valleys here need banks or bridges."), (163, 168, "About a mile to a mile and a half east, in the hills south of Mansfield."),
       (168, 177, "In close beside I-71, between Mansfield's houses and Charles Mill Lake. The first sketch ran straight over the lake. The dry gap I-71 uses is the only one, so 0.3 mile crosses the lake park's land."),
       (177, 196, "About a mile east again, past Ashland. Moved off Pleasant Home at mile 191."), (196, 208, "Between I-71 and Burbank, then between I-71 and Seville, and over I-76. The first sketch ran a mile through Seville and through a county park. 0.2 mile is inside Seville's limits."),
       (208, 213.6, "Close beside I-71, because houses fill the land further out near Medina. 0.6 mile crosses a private shooting club. A flyover then takes both tracks into the middle of I-71.")]
F_, near5 = [], lambda q: [round(float(x), 5) for x in q]
def stretch(a, b, kind, why, cost, i71, miles, coords=None):
    c_ = coords
    if c_ is None: u = (mile >= a) & (mile <= b); p = LineString(np.vstack([np.array(spot(a)), np.column_stack([lon[u], lat[u]]), np.array(spot(b))])).simplify(.00004); c_ = [near5(q) for q in p.coords]; c_ = [q for i, q in enumerate(c_) if i == 0 or q != c_[i - 1]]
    F_.append({"type": "Feature", "geometry": {"type": "LineString", "coordinates": c_}, "properties": {"layer": "stretch", "from_i71_mile": round(i71[0], 1), "to_i71_mile": round(i71[1], 1), "i71_mile": round(sum(i71) / 2, 2), "miles": round(miles, 1), "miles_from_south_end": [round(a, 1), round(b, 1)], "cross_section": kind, "base_plan": True, "why": why, "cost_low_musd_per_mile": round(cost[0], 1), "cost_likely_musd_per_mile": round(cost[1], 1), "cost_high_musd_per_mile": round(cost[2], 1)}})
lab = lambda x: to71(x) if x <= 68.3 or x >= 134.8 else 94.8 if x < 100 else 139.2;
ends = {7.7: RIV[0], 9.6: RIV[1], 73.7: FARM_[0], 127.2: FARM_[1], 213.6: MID, 0: 0.0}; M = lambda x: ends.get(x, m_at(x) if x not in ends else 0)
def own_part(x, y, why): a, b = M(x), M(y); c3 = [between(v, w, a, b + (1e-6 if y in ends else 0)) / 1e6 / (b - a) for v, w in zip(C.V, WT)]; homes_ = near_line(a, b); stretch(a, b, "own land", why + f" {homes_[0]} homes and {homes_[1]} other buildings stand within 85 ft of its middle.", c3, (lab(x), lab(y)), b - a)
def near_line(a, b): u = (mile >= a) & (mile <= b); d = shapely.distance(HP, LineString(XY[u])) * 5280; return int((d[HK] <= 85).sum()), int((d[~HK] <= 85).sum())
for q in WHY[:1]: own_part(*q)
stretch(*RIV, "river bridge", "The old plan's own bridge over the Little Miami, 300 ft north-west of I-71's twin bridges, 239 ft above the river. The line no longer climbs out of the highway and back in, so two flyovers are gone.", [x / 1.9 for x in TOT["parts"]["river bridge, its two flyovers taken out"]], (34.2, 36.1), RIV[1] - RIV[0])
for q in WHY[1:6]: own_part(*q)
OPT = json.load(open(D("farm_option.json"))); hf = near_line(*FARM_)
stretch(*FARM_, "farmland", f"Round Columbus through farmland, past Rickenbacker and Intel. The old plan's way, moved sideways by up to {OPT['moved']['farthest_moved_miles']:.1f} mile to miss houses: {hf[0]} homes and {hf[1]} other buildings stand within 85 ft of its middle. The old way had {OPT['as the old plan drew it']['homes']['85'][0]} homes.", [between(v, w, FARM_[0], FARM_[1] + 1e-6) / 1e6 / (FARM_[1] - FARM_[0]) for v, w in zip(C.V, WT)], (94.8, 139.2), FARM_[1] - FARM_[0])
for k, z in (("own", PIECES), ("farm", [FARM_])): assert abs(sum(between(C.V[1], WT[1], a, b + 1e-6) for a, b in z) / WT[1][k]["total"] - 1) < .002, "the stretches do not add up to the price"
for q in WHY[6:]: own_part(*q)
stay = [q for q in c.STRETCHES if q[3] and q[1] > 218]; left = mile[-1] - MID; t_ = sum(q[1] - max(q[0], 218.0) for q in stay); a = MID
for q in stay: lo = max(q[0], 218.0); w_ = (q[1] - lo) / t_ * left; stretch(a, a + w_, q[2], ("Towns fill both sides, so the line stays in the middle of I-71 for its last 13.4 miles. " if lo == 218.0 else "") + q[4], [x / (q[1] - lo) for x in T3(lambda v: C.stretch_cost((lo, q[1], q[2], q[3], q[4]), v))], (lo, q[1]), w_); a += w_
assert abs(sum(f["properties"]["miles"] for f in F_) - mile[-1]) < .6
# ---------------------------------------------------------------- rescue spurs: one every 8 miles or less, away from houses
SP, gaps = (lambda q: (q["spurs"], np.array(q["gaps"])))(json.load(open(D("spurs.json"))))
# ---------------------------------------------------------------- factory parks: a mile along the line and half a mile deep, on the side with fewer homes
PK = []
for nm, x in (("Clinton County", 25.0), ("Fayette County, beside the spot drawn for the mill", 40.5), ("Morrow County", 146.0), ("Ashland and Medina Counties", STOPS["Ashland and Medina"])):
    m = m_at(x); L = LineString(XY[(mile >= m - .5) & (mile <= m + .5)]); o = []
    for sd in (1, -1):
        g = L.buffer(sd * -.52, single_sided=True); g = g.difference(L.buffer(.02)); inn = shapely.contains_xy(g, shapely.get_x(HP), shapely.get_y(HP)); o.append((int((inn & HK).sum()), int((inn & ~HK).sum()), sd, round(g.area * 640), float(shapely.intersection(g, bad).area * 640)))
    b = min(o, key=lambda q: q[0] * 3 + q[1] + q[4] / 20); p = aside(m, b[2] * .28); PK.append(dict(name=nm, route_mile=x, mile=round(m, 1), side="east" if b[2] > 0 else "west", homes=b[0], other=b[1], acres=b[3], in_town_or_park_acres=round(b[4]), other_side_homes=[q for q in o if q is not b][0][0], at=[round(p[0] / KX, 5), round(p[1] / KY, 5)]))
# ---------------------------------------------------------------- points
def point(c_, **p): F_.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": near5(c_)}, "properties": {"layer": "point", **p}})
old = {f["properties"]["name"].split(" ")[0].strip(","): f for f in OLDF if f["properties"]["layer"] == "point"}; FE, FLY = T3(lambda v: C.all_in(C.farm_exit(v), v, False)), T3(lambda v: C.all_in(C.flyover(v), v)); moved = {}
def stop(key, m, what, cost, **more):
    f = old[key]; p0 = np.array(f["geometry"]["coordinates"]) * [KX, KY]; q = spot(m); moved[key] = round(float(np.hypot(*(np.array(q) * [KX, KY] - p0))), 2); pr = f["properties"]; point(q, name=pr["name"], what=what, **{k_: pr[k_] for k_ in ("i71_mile", "route_mile") if k_ in pr}, miles_from_south_end=round(m, 1), moved_miles=moved[key], cost_musd=cost, **more)
stop("South", 0.0, "end of the line, on its own land 0.3 mile north-west of I-71; no flyover needed", [0, 0, 0]); stop("Jeffersonville", m_at(40.5), "port exit beside our own track, plain switches, no bridge over traffic", FE)
fm_ = lambda key: m_at(68.3 + old[key]["properties"]["route_mile"]); stop("Rickenbacker", fm_("Rickenbacker"), "port exit in farmland, plain switches", FE); stop("Intel", fm_("Intel"), "port exit in farmland, plain switches", FE)
stop("Mansfield", m_at(STOPS["Mansfield"]), "port exit beside our own track, plain switches, no bridge over traffic", FE); stop("North", mile[-1], "end of the line: both tracks leave the middle", FLY)
x71 = next(r for r in WT[1]["rows"] if r["fix"] == "flyover over I-71"); point((x71["lon"], x71["lat"]), name="Over I-71", what="flyover for both tracks, from the north-west side to the east side", i71_mile=round(lab(s_at(x71["mile"])), 1), miles_from_south_end=round(x71["mile"], 1), cost_musd=FLY)
point(spot(FARM_[0]), name="Onto the farmland route", what="here the line turns off to go round Columbus, close to the old plan's way; no bridge needed", miles_from_south_end=round(FARM_[0], 1)); point(spot(FARM_[1]), name="Off the farmland route", what="here the line has gone round Columbus and turns back beside I-71; no bridge needed", miles_from_south_end=round(FARM_[1], 1)); point(spot(MID), name="Into the middle of I-71", what="flyover for both tracks", i71_mile=218.0, miles_from_south_end=round(MID, 1), cost_musd=FLY)
for q in PK: point(q["at"], name=f"Factory park, {q['name']}", what=f"idea only: factories right beside the line on its {q['side']} side, with a port on a side track of our own", route_mile=q["route_mile"], miles_from_south_end=q["mile"], side=q["side"], homes_in_a_mile_by_half_a_mile=q["homes"], cost_musd=FE)
S1, S2 = [5.2, 6.5, 10.1], [6.1, 8.0, 14.4]                                                             # $M each: work/lead/worries/ideas_money.json, a fire spur on our own land and a rescue track in the highway
SJ = json.load(open(os.path.join(W, "lead", "worries", "ideas_money.json"))); S1, S2 = SJ["a fire spur, $ million each"], SJ["a rescue track in the highway, $ million each"]
for i, q in enumerate(SP, 1): point(spot(q["mile"]), name=f"Rescue spur {i}" if q["kind"] != "middle" else f"Rescue track {i}", what=f"a third of a mile of side track, {q['side']} of the line" + (", away from I-71" if q["kind"] == "own" else "") if q["kind"] != "middle" else "a side track in the middle of I-71", miles_from_south_end=round(q["mile"], 1), homes_within_1640_ft=q["homes"], **({"far_end": q["end"]} if q["kind"] != "middle" else {}), cost_musd=[round(float(x), 1) for x in (S1 if q["kind"] != "middle" else S2)])
if __name__ == "__main__":
    json.dump({"type": "FeatureCollection", "name": "Ohio Swarm Line, first line on its own land beside I-71, work/route-own/build.py", "features": F_}, open(os.path.join(H, "route_own.geojson"), "w", encoding="utf-8"), separators=(",", ":")); json.dump(PK, open(D("parks.json"), "w"), indent=0)
    for f in F_:
        p = f["properties"]
        if p["layer"] == "stretch": print(f"  {p['miles_from_south_end'][0]:6.1f} {p['miles_from_south_end'][1]:6.1f}  I-71 {p['from_i71_mile']:6.1f} {p['to_i71_mile']:6.1f}  {p['cross_section']:13s} {p['cost_low_musd_per_mile']:6.1f} {p['cost_likely_musd_per_mile']:6.1f} {p['cost_high_musd_per_mile']:6.1f}  {len(f['geometry']['coordinates'])} points  {p['why'][-72:]}")
    print("miles", round(sum(f["properties"].get("miles", 0) for f in F_), 1), "of", round(mile[-1], 1), "| stops moved, miles:", moved); print("spurs at", [(q["mile"], q["kind"][0], q["homes"]) for q in SP], "\n  widest gap", round(float(gaps.max()), 2), "homes within 1,640 ft in all", sum(q["homes"] for q in SP), "worst", max(q["homes"] for q in SP)); [print("  park", q) for q in PK]; print(os.path.getsize(os.path.join(H, "route_own.geojson")) // 1000, "kB,", len(F_), "features")
