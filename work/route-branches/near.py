"""Lists every home and big building close to a branch, to look at one by one. Run: python3 work/route-branches/near.py toledo|dayton [feet] [file in data with the line; the finished line if left out]"""
import sys
from geo import *
def near(b, ft=95, src=None):
    L = Land(b); J = json.load(open(D(src or f"line_{b}.json"))); c = np.array(J["line"]) if "line" in J else np.column_stack([J["lon"], J["lat"]]); P = L.F.pts(c); ln = LineString(P); shapely.prepare(ln); d = shapely.distance(ln, shapely.points(L.hx, L.hy)) * 5280; run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; out = []
    for i in np.flatnonzero(d <= ft): m = ln.project(Point(L.hx[i], L.hy[i])); k = int(np.searchsorted(run, m).clip(3, len(P) - 4)); t = P[k + 3] - P[k - 3]; v = np.array([L.hx[i], L.hy[i]]) - P[k]; side = "left" if t[0] * v[1] - t[1] * v[0] > 0 else "right"; lo, la = L.F.ll(L.hx[i], L.hy[i]); out.append((round(float(m), 2), "home" if L.home[i] else "other", int(L.sq[i]), round(float(d[i])), side, round(math.degrees(math.atan2(t[1], -t[0]))), round(float(lo), 5), round(float(la), 5), L.kind[i]))
    return sorted(out)
if __name__ == "__main__":
    for r in near(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 95, sys.argv[3] if len(sys.argv) > 3 else None): print(f"  mile {r[0]:6.2f} {r[1]:5s} {r[2]:7,d} sq ft, {r[3]:3d} ft to the {r[4]:5s} | the line heads {r[5]:4d} deg north of west | {r[6]}, {r[7]} {r[8]}")
