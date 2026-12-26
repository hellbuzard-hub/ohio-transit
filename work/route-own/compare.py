"""What else changes when the line leaves the highway: one number before and one now for each thing. Run: python3 work/route-own/compare.py       After build.py, tests_own.py and parcels.py. Writes data/compare.json"""
import shapely, shapely.ops
from shapely.geometry import LineString
from price_own import *
from review import HP, HK
import hazards as Z
with contextlib.redirect_stdout(io.StringIO()): import build as BD
Rz = {}; say = lambda k, **v: (Rz.__setitem__(k, v), print(f"{k}: " + "; ".join(f"{a} {b}" for a, b in v.items())))
L_ = lambda p: LineString(p); HW = BD.HW; XY, FT = BD.XY, 5280; OLDL = [f for f in BD.OLDF if f["properties"]["layer"] == "stretch" and f["properties"].get("base_plan")]
oldp = lambda f: np.array(f["geometry"]["coordinates"]) * [KX, KY]; step = np.r_[np.diff(mile), 0]
def dens(p, d=.02): q = L_(p); return np.array([q.interpolate(t).coords[0] for t in np.arange(0, q.length, d)])
# fire distance from drivers
zone = 1640 / FT; dn = shapely.distance(shapely.points(XY), HW); do = sum((shapely.distance(shapely.points(dens(oldp(f))), HW) < zone).sum() * .02 for f in OLDL)
say("fire, miles of line within 1,640 ft of I-71's drivers", before=round(do, 1), now=round(float(step[dn < zone].sum()), 1), own_land_only=round(float(step[(dn < zone) & (kind == "own")].sum()), 1), shut_I71_on="that share of fires")
# homes on the parts that moved, beside I-71 and round Columbus: the old line there, and the new
old_parts = [L_(oldp(f)) for f in OLDL if f["properties"]["cross_section"] != "river bridge" and f["properties"]["to_i71_mile"] <= 180.95]; g = next(f for f in OLDL if f["properties"]["to_i71_mile"] == 226.0); gp = L_(oldp(g)); cut = shapely.ops.substring(gp, 0, gp.project(shapely.Point(*XY[kind == "middle"][0])))
OLDU = shapely.union_all(old_parts + [cut]); pieces_ = lambda k: shapely.union_all([L_(XY[r]) for r in np.split(np.flatnonzero(kind == k), np.flatnonzero(np.diff(np.flatnonzero(kind == k)) > 1) + 1)]); OWNU, FARMU = pieces_("own"), pieces_("farm"); NEWU = shapely.union_all([OWNU, FARMU])
hd = {k: shapely.distance(HP[HK], u) * FT for k, u in (("before", OLDU), ("now", NEWU), ("own", OWNU), ("farm", FARMU))}; od = {k: shapely.distance(HP[~HK], u) * FT for k, u in (("own", OWNU), ("farm", FARMU))}; hw = shapely.distance(HP[HK], HW) * FT; N = Z.noise(); reach = N["farm_55_ft"]; n_ = lambda d, ft: int((d <= ft).sum())
say("homes within 1,640 ft, on the parts that moved", before=n_(hd["before"], 1640), now=n_(hd["now"], 1640), own_land=n_(hd["own"], 1640), farmland=n_(hd["farm"], 1640))
say("homes to buy", before=n_(hd["before"], 85), now=n_(hd["now"], 85), **{f"{nm}_{ft}_ft": [n_(hd[k], ft), n_(od[k], ft)] for k, nm in (("own", "own_land"), ("farm", "farmland")) for ft in (60, 85, 150)})
loud = hd["now"] <= reach; say("noise", before=f"adds {N['added_by_day']:.1f} dB by day and {N['added_at_night']:.1f} at night at a house 150 ft from the middle of I-71", reach_of_55_dBA_ft=round(reach), behind_a_bank_ft=round(N["farm_55_with_bank_ft"]), homes_inside=int(loud.sum()), on_own_land=n_(hd["own"], reach), on_farmland=n_(hd["farm"], reach), of_them_already_as_near_to_I71=int((loud & (hw <= reach)).sum()), homes_inside_if_banked=n_(hd["now"], N["farm_55_with_bank_ft"]), old_line_same_reach=n_(hd["before"], reach))
# rescue spurs
SPJ = json.load(open(D("spurs.json"))); mins = lambda mi, mph: 2 + 20 / 15 + mi / mph * 60; gmax = max(SPJ["gaps"]); I2 = json.load(open(os.path.join(W, "lead", "worries", "ideas_line2.json")))
say("rescue", before="23, one every 10 miles", now=f"{len(SPJ['spurs'])}, never more than {gmax} miles apart", minutes_before=[round(mins(10, 45), 1), round(mins(10, 40), 1)], minutes_now=[round(mins(gmax, 45), 1), round(mins(gmax, 40), 1)], musd_now=[round(sum(q["kind"] != "middle" for q in SPJ["spurs"]) * x + sum(q["kind"] == "middle" for q in SPJ["spurs"]) * y) for x, y in zip(BD.S1, BD.S2)], homes_near_all=sum(q["homes"] for q in SPJ["spurs"]), spurs_with_no_home_near=sum(q["homes"] == 0 for q in SPJ["spurs"]))
say("ambulances", before=I2["crossings"]["median"], now=I2["crossings"]["on_own_land"], saved_musd=I2["crossings"]["musd"], small_roads_closed=sum(r["fix"] == "closed" for r in BD.WT[1]["rows"]))
# snow: cuts fill with blown snow, banks blow clean
h = np.concatenate([p["h"] for p in BD.WT[1]["P"]]); mi_ = np.concatenate([np.full(len(p["h"]), p["miles"] / len(p["h"])) for p in BD.WT[1]["P"]]); SN = Z.snow(); say("snow", before=f"thrown into the strip between the tracks inside the walls; it holds {SN['worst_days_it_holds']:.1f} of the worst days", now_miles_in_cuts_over_6_ft=round(float(mi_[h < -6].sum()), 1), miles_on_banks_over_6_ft=round(float(mi_[h > 6].sum()), 1), miles_near_the_ground=round(float(mi_[abs(h) <= 6].sum()), 1))
# fence, lanes, trucks
v = C.V; wall = [C.all_in(sum(C.middle(x)[k] for k in ("walls", "screen")), x) / 1e6 for x in v]; fen = [C.all_in(x["fence"] * x["rise_2010"], x, False) / 1e6 for x in v]; own_mi = BD.WT[1]["own"]["miles"]; say("fence", before_musd_a_mile_walls_and_screens=[round(x, 2) for x in wall], now_musd_a_mile_fence=[round(x, 2) for x in fen], miles_of_fence_two_sides=round(2 * own_mi), saved_musd=[round((a - b) * own_mi) for a, b in zip(wall, fen)])
extra = [C.all_in(1, x) / C.all_in(1, x, False) for x in v]; hwm = [sum(p[2][i] for p in C.base_plan() if p[0].startswith("I-71 mile") and "218" not in p[0]) / 1e6 for i in range(3)]; last = [sum(C.stretch_cost((max(q[0], 218.0), q[1], q[2], q[3], q[4]), x) for q in c.STRETCHES if q[3] and q[1] > 218) / 1e6 for x in v]; say("work inside the highway", before_miles=160.5, now_miles=13.4, night_work_and_traffic_control_adds=[f"{x - 1:.0%}" for x in extra], that_share_of_the_old_price_musd=[round((a - b) * (1 - 1 / x)) for a, b, x in zip(hwm, last, extra)])
K = Z.crash(); MID_MI = Z.MIDDLE_MI; say("trucks landing on the line, one collision in years", before=round(K["likely"]["years_between"]), now=round(K["likely"]["years_between"] * MID_MI / 13.4), wall_hits_a_year_before=round(K["hits_a_year"]), wall_hits_now=round(K["hits_a_year"] * 13.4 / MID_MI))
# the power line: from the grid stations to the track
GS = list(csv.DictReader(open(os.path.join(W, "lead", "power_route", "data", "grid.csv")))); allo = shapely.union_all([L_(oldp(f)) for f in OLDL]); alln = L_(XY); a = [shapely.Point(float(r["lon"]) * KX, float(r["lat"]) * KY).distance(allo) for r in GS]; b = [shapely.Point(float(r["lon"]) * KX, float(r["lat"]) * KY).distance(alln) for r in GS]; say("power line, miles from the grid stations to the track, all added up", before=round(sum(a), 1), now=round(sum(b), 1), each_before=[round(x, 1) for x in a], each_now=[round(x, 1) for x in b])
PC = json.load(open(D("parcels.json"))); PF = PC["farmland"]; ac = {k: round(sum(p["acres"] for p in BD.WT[1][k]["P"])) for k in ("own", "farm")}
say("land", pieces_the_strip_touches=PC["65"], pieces_the_middle_line_cuts=PC["0"], a_mile=round(PC["65"] / PC["miles"], 1), the_law_helper_guessed="424 to 847", acres=ac["own"], farmland_pieces_touched=PF["65"], farmland_pieces_cut=PF["0"], farmland_a_mile=round(PF["65"] / PF["miles"], 1), farmland_acres=ac["farm"])
json.dump(Rz, open(D("compare.json"), "w"), indent=1)
