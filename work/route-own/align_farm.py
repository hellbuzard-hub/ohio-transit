"""The farmland part round Columbus (route miles 73.7 to 127.2). Nobody had checked the old plan's way house by house: 141 homes stand within 85 ft of its middle. This moves it sideways, up to 0.57 mile, to miss them, with the same rules as align.py.
Run: python3 work/route-own/align_farm.py       After align.py c, and: fetch_map.py farm roads streams lakes parks ; fetch_map.py homes farm ; fetch_ground.py. One to two minutes. Adds "farm" to data/align.json (line.py reads it) and writes data/farm_option.json, the old way against the moved one.
It still passes Rickenbacker and Intel at their stops. It is part of the route since 19:00 on December 25, 2026 (the lead's call: 141 homes against 23)."""
import align as A_
from align import *
import hits, shapely, both_sides
from shapely.geometry import LineString
BF = json.load(open(D("map_base_farm.json"))); poly = lambda r: shapely.make_valid(shapely.polygons([[(p[0] * hits.KX, p[1] * hits.KY) for p in q] for q in r["rings"]][0])) if len(r["rings"]) == 1 else shapely.make_valid(shapely.geometry.Polygon([(p[0] * hits.KX, p[1] * hits.KY) for p in max(r["rings"], key=len)]))
def crowd(P):
    """homes within about 500 ft of each tile: 4 tiles each way along the line, 19 across"""
    G = np.zeros(P.A.shape); r = np.clip(((P.hs - P.a) / .025).astype(int), 0, G.shape[0] - 1); c = np.round((P.hn - N0) / DN).astype(int); u = P.hk & (c >= 0) & (c < NJ); np.add.at(G, (r[u], c[u]), 1)
    for ax, w in ((0, 4), (1, 19)): q = np.cumsum(np.pad(G, [(w + 1, w) if k == ax else (0, 0) for k in (0, 1)]), axis=ax); G = q[2 * w + 1:] - q[:-2 * w - 1] if ax == 0 else q[:, 2 * w + 1:] - q[:, :-2 * w - 1]
    return G
if __name__ == "__main__":
    t0 = time.time(); a, b = 73.7, 127.2; A_.MILE_OFF = A_.TOO_FAR = 0.0; A_.D = lambda n: D({"roads.json": "roads_farm.json", "streams.json": "streams_farm.json"}.get(n, n))
    A_.LAKES = [("lake", r.get("AREASQKM", 0) * 247, r.get("FTYPE"), poly(r)) for r in BF["lakes"]]; A_.PARKS = [(str(r.get("Unit_Nm")), r.get("GIS_Acres"), poly(r)) for r in BF["parks"] if "Pickway" not in str(r.get("Unit_Nm"))]      # the old power plant's land is where the old plan goes, on purpose, beside Rickenbacker
    A_.TOWNS = [q for q in TOWNS if not any(w in str(q) for w in ("New Albany",))]                        # the Intel stop lies in New Albany
    P = Piece(a, b); nf = nfarm(P.sf)[:, None]; off = np.abs(NG[None, :] - nf); P.A += np.where((np.abs(NG[None, :]) > .48), 50, .3 * .025 * off).astype(np.float32)
    for x in (79.8, 114.6): P.A[np.abs(P.sf - x) < .25] += (np.maximum(0, off[np.abs(P.sf - x) < .25] - .02) * 100).astype(np.float32)
    P.A += (.025 * TOWN * np.clip((crowd(P) - 8) / 8, 0, 1)).astype(np.float32)                            # a housing estate counts as a town, with or without a town line round it. Without this the lightest path slipped between two rows of houses in an estate east of Pataskala
    P.proxy = np.where(np.isfinite(P.proxy), P.proxy, 50); P.g = np.where(np.isfinite(P.g), P.g, 700)
    r = solve(P, [(0, tile(nfarm(a)), slope(nfarm, a), 0)], [(P.n, tile(nfarm(b)), slope(nfarm, b), 0)], farm_rail(a), farm_rail(b), say="farmland part, moved off the houses"); z = np.load(D("homes.npz")); HP = shapely.points(z["lon"] * hits.KX, z["lat"] * hits.KY)
    from review import fine, homes, radius_ft
    out = {}
    for nm, (t, m) in {"as the old plan drew it": (np.arange(a, b, .02), nfarm(np.arange(a, b, .02))), "moved": fine(r[1], r[2])}.items():
        lon, lat = ll(t, m); L = LineString(np.column_stack([lon * hits.KX, lat * hits.KY])); q = homes(L, (60, 85, 250, 1640)); d = np.r_[0, np.cumsum(np.hypot(np.diff(lon) * hits.KX, np.diff(lat) * hits.KY))]; rd = radius_ft(lon, lat); touch = [x for x in hits.check(L, lambda v: float(np.interp(v, d, t))) if x[0] not in ("place",)]
        out[nm] = dict(homes=q, miles=round(float(true_miles(lon, lat).sum()), 1), tightest_ft=round(float(rd.min())), touches=touch); print(nm, out[nm]["miles"], "miles, homes and others:", q, "tightest curve", round(float(rd.min())), "ft"); [print("    ", *x) for x in touch]
    out["moved"]["farthest_moved_miles"] = round(float(np.abs(np.interp(P.S, r[1], r[2]) - nfarm(P.S)).max()), 2); t, m = fine(r[1], r[2]); lon, lat = ll(t, m); out["line"] = [[round(float(x), 5), round(float(y), 5)] for x, y in zip(lon[::5], lat[::5])]; json.dump(out, open(D("farm_option.json"), "w"), separators=(",", ":")); J_ = json.load(open(D("align.json"))); J_["farm"] = pack(r); json.dump(J_, open(D("align.json"), "w"), separators=(",", ":")); print("homes on both sides within 500 ft, five worst places:", sorted(both_sides.look(lon, lat, t, np.full(len(t), "farm")), key=lambda q: -q["homes_within_500_ft"])[:5]); print("moved at most", out["moved"]["farthest_moved_miles"], "miles;", f"{time.time() - t0:.0f} s")
