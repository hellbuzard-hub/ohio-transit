"""Where the line has homes close on both sides, so it would split a neighborhood: for every tenth of a mile, the homes within 500 ft on its west and on its east side.
Run: python3 work/route-own/both_sides.py       After line.py. Writes data/both_sides.json. The count at 85 ft does not show this: a line can slip between two rows of houses."""
import numpy as np, shapely
from shapely.geometry import LineString
from base import *
import hits
def look(lon, lat, s, kind, ft=500, least=4):
    """stretches of our own land with at least so many homes within ft on each side of a half-mile piece of line"""
    z = np.load(D("homes.npz")); h = z["home"]; hx, hy = z["lon"][h] * KX, z["lat"][h] * KY; L = LineString(np.column_stack([lon * KX, lat * KY])); P = shapely.points(hx, hy); shapely.prepare(L); g = shapely.dwithin(L, P, ft / 5280); hx, hy, P = hx[g], hy[g], P[g]; m = shapely.line_locate_point(L, P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.column_stack([lon * KX, lat * KY]), axis=0).T))]
    i = np.searchsorted(d, m).clip(1, len(d) - 1); tx, ty = (lon[i] - lon[i - 1]) * KX, (lat[i] - lat[i - 1]) * KY; side = np.sign((hx - lon[i - 1] * KX) * ty - (hy - lat[i - 1] * KY) * tx); hs = np.interp(m, d, s); hk = kind[i]; out = []          # + east of the line, - west
    for q in np.arange(0, 227, .1):
        u = np.abs(hs - q) <= .25; e, w = int((u & (side > 0)).sum()), int((u & (side < 0)).sum()); k = kind[np.abs(s - q).argmin()]
        if min(e, w) >= least and k in ("own", "farm"): out.append((round(float(q), 1), k, w, e))
    r = []
    for q in out:
        if r and q[0] - r[-1]["to"] <= .15 and r[-1]["part"] == q[1]: r[-1]["to"] = q[0]; r[-1]["west"] = max(r[-1]["west"], q[2]); r[-1]["east"] = max(r[-1]["east"], q[3])
        else: r.append(dict(part=q[1], **{"from": q[0]}, to=q[0], west=q[2], east=q[3]))
    for x in r: u = (hs >= x["from"] - .25) & (hs <= x["to"] + .25); x["homes_within_500_ft"] = int(u.sum())
    return r
if __name__ == "__main__":
    J = json.load(open(D("line.json"))); r = look(*(np.array(J[k]) for k in ("lon", "lat", "s", "kind"))); json.dump(r, open(D("both_sides.json"), "w"), indent=0); print("four or more homes within 500 ft on each side of a half-mile piece:")
    for x in r: print(f"  route mile {x['from']:.1f} to {x['to']:.1f}, {x['part']}: at most {x['west']} west and {x['east']} east in half a mile, {x['homes_within_500_ft']} in all")
