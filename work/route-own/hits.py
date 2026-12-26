"""What a line runs through: towns, built-up areas, lakes, parks, airports, scenic rivers. Used by align.py; run on its own it checks the first sketch, the line exactly one mile east of I-71 that own_land.py priced.
Run: python3 work/route-own/hits.py        Needs data/map_base.json and map_base_farm.json (fetch_map.py)"""
import csv, json, math, os
import numpy as np, shapely
from shapely.geometry import LineString, MultiLineString, Point, Polygon
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); KX, KY = 69.172 * math.cos(math.radians(40.2)), 69.0; xy = lambda lon, lat: (lon * KX, lat * KY)
B = json.load(open(os.path.join(H, "data", "map_base.json"))); _f = os.path.join(H, "data", "map_base_farm.json")
if os.path.exists(_f):                                                                                # the lakes and parks round the farmland part were fetched on their own
    _f = json.load(open(_f))
    for _k, _i in (("lakes", "PERMANENT_IDENTIFIER"), ("parks", "OBJECTID")): _have = {r[_i] for r in B[_k]}; B[_k] += [r for r in _f[_k] if r[_i] not in _have]
def poly(r): return unary_union([Polygon([xy(*p[:2]) for p in ring]).buffer(0) for ring in r["rings"] if len(ring) > 3])          # rings with holes: a hole ring only adds area here, which errs on the careful side
def lines(r): return MultiLineString([[xy(*p[:2]) for p in q] for q in r["paths"] if len(q) > 1])
TOWNS = [(r["CORPORATION_NAME"].title(), r["POP_2020"], poly(r)) for r in B["towns"]]; URBAN = [(r["NAME20"], poly(r)) for r in B["urban"]]
LAKE = {390: "lake or pond", 436: "reservoir", 466: "swamp"}; LAKES = [((r["GNIS_NAME"] or "unnamed") + ", " + LAKE.get(r["FTYPE"], str(r["FTYPE"])), r["AREASQKM"] * 247.105, r["FTYPE"], poly(r)) for r in B["lakes"]]
PARKS = [((r["Unit_Nm"] or r["Loc_Nm"] or "?") + " (" + str(r["Des_Tp"]) + ", " + str(r["Mang_Type"]) + ")", r["GIS_Acres"], poly(r)) for r in B["parks"]]
AIR = [(r["AIRPORT_NAME"], r["AIRPORT_USE"], Point(xy(r["x"], r["y"]))) for r in B["air"]]; SCENIC = [(r["RIVER_NAME"], lines(r)) for r in B["scenic"]]; PLACES = [(r["PLACE_NAME"], r.get("COUNTY"), Point(xy(r["x"], r["y"]))) for r in B["places"] if "x" in r]
def check(line, mile_at, near=.12):
    """line in map miles; mile_at(distance) gives the mile post. Returns a list of (what, name, from, to, miles inside or miles off)"""
    out = []
    def inside(kind, items):
        for it in items:
            g = it[-1]
            if not g.intersects(line): continue
            for part in getattr(line.intersection(g), "geoms", [line.intersection(g)]):
                if part.length > 0: a, b = sorted(line.project(Point(q)) for q in (part.coords[0], part.coords[-1])); out.append((kind, it[0], round(mile_at(a), 1), round(mile_at(b), 1), round(part.length, 2)))
    inside("town", TOWNS); inside("built-up area", URBAN); inside("lake", [(f"{n} ({a:.0f} acres)", g) for n, a, _, g in LAKES]); inside("park", [(f"{n} ({a or 0:.0f} acres)", g) for n, a, g in PARKS])
    for n, use, p in AIR:
        d = line.distance(p)
        if d < .75: out.append(("airport", f"{n}, {use}", round(mile_at(line.project(p)), 1), None, round(d, 2)))
    for n, g in SCENIC:
        if g.intersects(line):
            for p in getattr(line.intersection(g), "geoms", [line.intersection(g)]): out.append(("scenic river", n, round(mile_at(line.project(p)), 1), None, 0))
    for n, c, p in PLACES:
        d = line.distance(p)
        if d < .5: out.append(("place", f"{n}, {c}", round(mile_at(line.project(p)), 1), None, round(d, 2)))
    return sorted(out, key=lambda r: (r[2], r[0]))
def sketch():
    """the first sketch: one mile east, in three pieces, as (from route mile, line, mile_at)"""
    R = [r for r in csv.DictReader(open(os.path.join(W, "lead", "worries", "side_ground.csv"))) if r["side"] == "east"]; P = np.array([[float(r["route_mile"]), *xy(float(r["lon"]), float(r["lat"]))] for r in R]); out = []
    for a, b in ((0, 7.7), (9.6, 68.3), (134.8, 213.6)):
        q = P[(P[:, 0] >= a - .01) & (P[:, 0] <= b + .01)]; L = LineString(q[:, 1:]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, 1:], axis=0).T))]; out.append((a, b, L, lambda d, s=s, q=q: float(np.interp(d, s, q[:, 0]))))
    return out
if __name__ == "__main__":
    for a, b, L, at in sketch():
        print(f"\nroute mile {a} to {b}: {L.length:.1f} true miles")
        for r in check(L, at): print("  ", *r)
