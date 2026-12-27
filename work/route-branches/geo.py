"""What every script here shares: the two branches, flat miles for each, the first line, and the map data as shapes. Nothing to run here.
Flat miles: x goes east and y goes north, true to about half a percent on each branch (a mile east-west is measured at the branch's own latitude)."""
import csv, json, math, os, struct, zlib
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..")); RO = os.path.join(W, "route-own"); LE = os.path.join(W, "line-engineer"); D = lambda n: os.path.join(H, "data", n)
NAME = {"toledo": "Cleveland to Toledo", "dayton": "Jeffersonville to Dayton"}; LAT0 = {"toledo": 41.30, "dayton": 39.66}; KY = 69.03
class Flat:
    def __init__(self, b): self.b, self.kx = b, 69.172 * math.cos(math.radians(LAT0[b]))
    def xy(self, lon, lat): return np.asarray(lon, float) * self.kx, np.asarray(lat, float) * KY
    def ll(self, x, y): return np.asarray(x, float) / self.kx, np.asarray(y, float) / KY
    def pts(self, c): c = np.asarray(c, float); return np.column_stack(self.xy(c[:, 0], c[:, 1]))
def true_miles(lon, lat): lon, lat = np.asarray(lon, float), np.asarray(lat, float); k = 69.172 * np.cos(np.radians((lat[1:] + lat[:-1]) / 2)); return np.hypot(np.diff(lon) * k, np.diff(lat) * 69.03)
def first_line():
    """the first line as it is drawn in route_own.geojson: longitude, latitude, and the true mile from its south end at each point"""
    g = sorted((f for f in json.load(open(os.path.join(RO, "route_own.geojson"), encoding="utf-8"))["features"] if f["geometry"]["type"] == "LineString"), key=lambda f: f["properties"]["miles_from_south_end"][0]); q = [p for f in g for p in f["geometry"]["coordinates"]]; q = np.array([p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]); return q, np.r_[0, np.cumsum(true_miles(q[:, 0], q[:, 1]))]
HWY = {k: np.array(v) for k, v in json.load(open(D("highway_lines.json"))).items()} if os.path.exists(D("highway_lines.json")) else {}
WATER_KIND = {390: "lake or pond", 436: "reservoir", 466: "swamp"}
class Land:
    """the map round one branch, as shapes in its flat miles"""
    def __init__(self, b, box=None):
        self.F = F = Flat(b); B = json.load(open(D("map_base.json"))); self.B = B; lon0, lon1 = (-83.8, -81.7) if b == "toledo" else (-84.4, -83.35); lat0, lat1 = (40.9, 41.8) if b == "toledo" else (39.4, 40.0)
        ok = lambda ps: any(lon0 < p[0] < lon1 and lat0 < p[1] < lat1 for q in ps for p in q[:: max(1, len(q) // 8)])
        poly = lambda r: unary_union([Polygon(F.pts([p[:2] for p in q])).buffer(0) for q in r["rings"] if len(q) > 3])
        self.towns = [(r["CORPORATION_NAME"].title(), r["POP_2020"], poly(r)) for r in B["towns"] if ok(r["rings"])]; self.urban = [(r["NAME20"], poly(r)) for r in B["urban"] if ok(r["rings"])]
        self.lakes = [((r["GNIS_NAME"] or "unnamed") + ", " + WATER_KIND.get(r["FTYPE"], str(r["FTYPE"])), r["AREASQKM"] * 247.105, r["FTYPE"], poly(r)) for r in B["lakes"] if ok(r["rings"])]
        self.parks = [((r["Unit_Nm"] or r["Loc_Nm"] or "?") + " (" + str(r["Des_Tp"]) + ", " + str(r["Mang_Type"]) + ")", r["GIS_Acres"], poly(r)) for r in B["parks"] if ok(r["rings"])]
        self.air = [(r["AIRPORT_NAME"], r["AIRPORT_USE"], Point(*F.xy(r["x"], r["y"]))) for r in B["air"] if lon0 < r["x"] < lon1 and lat0 < r["y"] < lat1]
        self.scenic = [(r["RIVER_NAME"], shapely.MultiLineString([F.pts([p[:2] for p in q]) for q in r["paths"] if len(q) > 1])) for r in B["scenic"] if ok(r["paths"])]
        self.rails = [r for r in B["rails"] if ok(r["paths"])]; self.places = [(r["PLACE_NAME"], r.get("COUNTY"), Point(*F.xy(r["x"], r["y"]))) for r in B["places"] if "x" in r and lon0 < r["x"] < lon1 and lat0 < r["y"] < lat1]
        self.roads = [x for x in json.load(open(D("roads.json"))) if ok(x[7])]; self.streams = [x for x in json.load(open(D("streams.json"))) if ok(x[1])]
        z = np.load(D("homes.npz")); u = (z["lon"] > lon0) & (z["lon"] < lon1) & (z["lat"] > lat0) & (z["lat"] < lat1); self.hx, self.hy = F.xy(z["lon"][u], z["lat"][u]); self.home, self.sq, self.kind = z["home"][u], z["sqft"][u], z["kind"][u]
def png(path, rgb):
    """writes a picture (rows, columns, 3 bytes) without any extra program"""
    h, w = rgb.shape[:2]; raw = b"".join(b"\0" + rgb[i].astype(np.uint8).tobytes() for i in range(h)); c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + c(b"IDAT", zlib.compress(raw, 6)) + c(b"IEND", b""))
class Picture:
    """a plain map to look at by eye: x0..x1 and y0..y1 in flat miles, s pixels a mile"""
    def __init__(self, x0, x1, y0, y1, s): self.x0, self.y1, self.s = x0, y1, s; self.a = np.full((int((y1 - y0) * s) + 1, int((x1 - x0) * s) + 1, 3), 255, np.uint8)
    def dots(self, x, y, c, r=0):
        i, j = ((self.y1 - np.asarray(y)) * self.s).astype(int), ((np.asarray(x) - self.x0) * self.s).astype(int)
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1): u, v = i + di, j + dj; ok = (u >= 0) & (u < self.a.shape[0]) & (v >= 0) & (v < self.a.shape[1]); self.a[u[ok], v[ok]] = c
    def line(self, p, c, r=0):
        p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(2, int(d[-1] * self.s * 1.5)); t = np.linspace(0, d[-1], n); self.dots(np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]), c, r)
    def area(self, g, c):
        x0, y0, x1, y1 = g.bounds; h, w = self.a.shape[:2]; j0, j1 = max(0, int((x0 - self.x0) * self.s)), min(w, int((x1 - self.x0) * self.s) + 2); i0, i1 = max(0, int((self.y1 - y1) * self.s)), min(h, int((self.y1 - y0) * self.s) + 2)
        if j1 > j0 and i1 > i0: jj, ii = np.meshgrid(np.arange(j0, j1), np.arange(i0, i1)); shapely.prepare(g); m = shapely.contains_xy(g, self.x0 + (jj + .5) / self.s, self.y1 - (ii + .5) / self.s); self.a[i0:i1, j0:j1][m] = c
    def save(self, f): png(f, self.a)
