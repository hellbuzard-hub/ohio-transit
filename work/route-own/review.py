"""Checks a finished path: what it still runs through, homes in the strip, the tightest curve. Own land and farmland are told apart in data/review.json. Run: python3 work/route-own/review.py final (the finished line, after line.py) or without "final" (the pieces before they are joined)      Reads data/align.json"""
from base import *
import shapely
from shapely.geometry import LineString
import hits
def fine(s, n, step=.02):
    """a smooth line through the path's points: rounds the corners the tiles leave, then a point every 0.02 route mile"""
    from numpy import convolve
    t = np.arange(s[0], s[-1] + 1e-9, step); m = np.interp(t, s, n); w = int(round(.15 / step)); k = np.hanning(2 * w + 3)[1:-1]; k /= k.sum(); r = len(k) // 2; q = np.pad(m, r, mode="reflect", reflect_type="odd"); return t, convolve(q, k, "valid")
def radius_ft(lon, lat, gap=6):
    x, y = np.asarray(lon) * KX, np.asarray(lat) * KY; a, b, c = (np.column_stack([x, y])[i] for i in (slice(0, -2 * gap), slice(gap, -gap), slice(2 * gap, None))); A, B, C_ = (np.hypot(*(p - q).T) for p, q in ((a, b), (b, c), (a, c))); area = abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2; return A * B * C_ / (4 * np.maximum(area, 1e-9)) * 5280
_z = np.load(D("homes.npz")); HP = shapely.points(_z["lon"] * hits.KX, _z["lat"] * hits.KY); HK = _z["home"]
def homes(L, reach=(60, 85, 250, 500, 1000, 1640)):
    d = shapely.distance(HP, L) * 5280; return {r: (int((d[HK] <= r).sum()), int((d[~HK] <= r).sum())) for r in reach}
def final():
    """the finished line (data/line.json): what it runs through and the homes beside it, for the own land beside I-71 and for the farmland part round Columbus"""
    J = json.load(open(D("line.json"))); lon, lat, s, k = (np.array(J[q]) for q in ("lon", "lat", "s", "kind")); out = {q: dict(touches=[], homes={}, runs={}) for q in ("own", "farm")}; XYp = np.column_stack([lon * hits.KX, lat * hits.KY]); cuts = np.r_[0, np.flatnonzero(k[1:] != k[:-1]) + 1, len(k)]
    for q, o in out.items():
        G = [LineString(XYp[a:b]) for a, b in zip(cuts[:-1], cuts[1:]) if k[a] == q]; o["homes"] = homes(shapely.union_all(G))                             # each house once, even where two pieces meet
        for a, b in zip(cuts[:-1], cuts[1:]):
            if k[a] != q: continue
            L = LineString(XYp[a:b]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(XYp[a:b], axis=0).T))]; o["touches"] += [list(x) for x in hits.check(L, lambda x, d=d, a=a, b=b: float(np.interp(x, d, s[a:b])))]; o["runs"][f"{s[a]:.1f} to {s[b - 1]:.1f}"] = homes(L)
    return out
if __name__ == "__main__" and "final" in __import__("sys").argv:
    f = final(); R_ = {}
    for q, nm, t in (("own", "own land beside I-71", ""), ("farm", "farmland round Columbus", "_farmland")):
        print(nm + ": homes and other buildings within feet of the middle of the line:", f[q]["homes"]); [print("   route mile", a, b) for a, b in f[q]["runs"].items()]; R_["homes" + t] = {str(a): b for a, b in f[q]["homes"].items()}; R_["touches" + t] = f[q]["touches"]
        for x in f[q]["touches"]:
            if x[0] != "place": print("  ", *x)
    json.dump(R_, open(D("review.json"), "w"), indent=0); raise SystemExit
if __name__ == "__main__":
    J = json.load(open(D("align.json")))
    for name, p in [("A north-west", J["a"]["-1"]), ("A south-east", J["a"]["1"]), ("B from north-west", J["b"]["-1"]), ("B from south-east", J["b"]["1"]), ("C", J["c"])]:
        t, m = fine(np.array(p["s"]), np.array(p["n"])); lon, lat = ll(t, m); L = LineString(np.column_stack([lon * hits.KX, lat * hits.KY])); d = np.r_[0, np.cumsum(np.hypot(np.diff(lon) * hits.KX, np.diff(lat) * hits.KY))]; z = np.array(p["rail"]); r = radius_ft(lon, lat)
        print(f"\n{name}: route mile {t[0]:.1f} to {t[-1]:.1f}, {p['miles']} true miles, tightest {r.min():,.0f} ft at {t[6 + r.argmin()]:.1f}; deepest cut {(z[:, 1] - z[:, 2]).max():.0f}, highest bank {(z[:, 2] - z[:, 1]).max():.0f} ft; homes, others by ft {homes(L)}")
        print("   n:", " ".join(f"{a:.0f}:{b:.2f}" for a, b in zip(t[::150], m[::150])))
        for q in hits.check(L, lambda q, d=d, t=t: float(np.interp(q, d, t))): print("  ", *q)
