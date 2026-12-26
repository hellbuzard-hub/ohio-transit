"""The yardstick every script here shares. A spot is named by two numbers: s, its route mile (0 by Mason, 227 by North Royalton, the scale all the other sums use),
and n, how many miles it lies east of the old route. n = 1 everywhere is the first sketch that work/lead/worries/own_land.py priced.
The old route is smoothed over about 4 miles first, exactly as work/lead/worries/fetch_side.py does it, so a line beside it has no kinks. Nothing to run here."""
import csv, json, math, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..")); LE = os.path.join(W, "line-engineer"); D = lambda n: os.path.join(H, "data", n)
LAT = 40.2; KX, KY = 69.172 * math.cos(math.radians(LAT)), 69.0                                      # map miles per degree of longitude and latitude at the middle of Ohio
def scale(lat): return math.cos(math.radians(lat)) / math.cos(math.radians(LAT))                     # a mile east or west at another latitude, against that
R = list(csv.DictReader(open(os.path.join(W, "lead", "power_route", "data", "i71_grade.csv")))); S, LON, LA = (np.array([float(r[k]) for r in R]) for k in ("mile", "lon", "lat"))
kx = 69.17 * math.cos(math.radians(40.2)); _x, _y = LON * kx, LA * 69.0; _k = np.hanning(43); _k /= _k.sum(); _sm = lambda v: np.convolve(np.pad(v, 21, mode="reflect", reflect_type="odd"), _k, "valid")
SX, SY = _sm(_x), _sm(_y); _tx, _ty = np.gradient(SX), np.gradient(SY); _L = np.hypot(_tx, _ty); TX, TY = _tx / _L, _ty / _L     # a unit step north along the old route; east of it is (TY, -TX)
END = float(S[-1]); FARM = (68.3, 134.8); GORGE = (7.7, 9.6); MIDDLE = 213.6                            # route miles: farmland round Columbus, the river bridge, where the line goes back into the middle of I-71
to71 = lambda m: m + 26.5 if m <= 68.3 else (m - 134.8 + 139.2 if m >= 134.8 else 94.8 + (m - 68.3) / 66.5 * 44.4); to_route = lambda m: m - 26.5 if m <= 94.8 else m - 139.2 + 134.8
def ll(s, n):
    """longitude and latitude of route mile s, n miles east of the old route"""
    s, n = np.broadcast_arrays(np.asarray(s, float), np.asarray(n, float)); f = lambda v: np.interp(s, S, v); tx, ty = f(TX), f(TY); q = np.hypot(tx, ty); return (f(SX) + n * ty / q) / kx, (f(SY) - n * tx / q) / 69.0
def sn(lon, lat, lo=0.0, hi=None):
    """the other way round: route mile and miles east, for points; looks only between route miles lo and hi"""
    hi = END if hi is None else hi; x, y = np.atleast_1d(np.asarray(lon, float)) * kx, np.atleast_1d(np.asarray(lat, float)) * 69.0; I = np.flatnonzero((S >= lo - 1e-9) & (S <= hi + 1e-9)); out = np.empty((len(x), 2))
    for a in range(0, len(x), 4000):
        X, Y = x[a:a + 4000, None], y[a:a + 4000, None]; d = np.hypot(X - SX[I], Y - SY[I]); j = d.argmin(1); i = I[j]; dx, dy = x[a:a + 4000] - SX[i], y[a:a + 4000] - SY[i]; along = dx * TX[i] + dy * TY[i]; out[a:a + 4000, 0] = S[i] + np.clip(along, -.06, .06) * .1 / (_L[i]); out[a:a + 4000, 1] = dx * TY[i] - dy * TX[i]
    return out[:, 0], out[:, 1]
MI = lambda lon, lat: (np.asarray(lon) * KX, np.asarray(lat) * KY)                                      # flat map miles for shapes
def true_miles(lon, lat):
    lon, lat = np.asarray(lon, float), np.asarray(lat, float); k = 69.172 * np.cos(np.radians((lat[1:] + lat[:-1]) / 2)); return np.hypot(np.diff(lon) * k, np.diff(lat) * 69.03)          # length of each step on the ground
