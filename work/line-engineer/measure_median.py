"""Measures how wide the middle of I-71 really is, from the state's own aerial photos.

At each spot it takes a 200 ft square photo, turns it to line up with the road, averages it along the road,
and finds the two yellow lines that mark the inside edge of the lanes. The distance between them is the room we have.
Why: ODOT's coded median width counts only the grass in some counties and lane edge to lane edge in others.

Run: python3 work/line-engineer/measure_median.py [from_mile] [to_mile] [step]     Needs numpy and a network.
Photos: Ohio Statewide Imagery Program, 2017 to 2024, https://maps.ohio.gov/image/rest/services/osip_most_current/ImageServer
Writes: data/median_measured.csv   (rows already there are kept, so it can be run in pieces)
"""
import csv
import json
import math
import os
import sys
import urllib.parse
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "median_measured.csv")
C = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape.json"))))
N = np.array(json.load(open(os.path.join(HERE, "data", "i71_shape_N.json"))))
SIDE, PX = 200, 2                       # feet across the photo, pixels per foot
FT_LAT = 364_567.0


def png(b):
    """Bare PNG reader: 8-bit RGB or RGBA, no interlace. Returns height x width x 3."""
    p, z = 8, b""
    while p < len(b):
        n = int.from_bytes(b[p:p + 4], "big")
        kind, body = b[p + 4:p + 8], b[p + 8:p + 8 + n]
        if kind == b"IHDR":
            w, h, depth, color = int.from_bytes(body[:4], "big"), int.from_bytes(body[4:8], "big"), body[8], body[9]
        elif kind == b"IDAT":
            z += body
        p += 12 + n
    ch = {2: 3, 6: 4}[color]
    assert depth == 8
    raw = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * ch)
    out, prev = np.zeros((h, w * ch), np.int32), np.zeros(w * ch, np.int32)
    for y in range(h):
        f, x = raw[y, 0], raw[y, 1:].astype(np.int32)
        if f == 0:
            r = x
        elif f == 1:
            r = np.cumsum(x.reshape(w, ch), 0).reshape(-1) & 255
        elif f == 2:
            r = (x + prev) & 255
        else:
            q, u, r = x.tolist(), prev.tolist(), [0] * (w * ch)
            for i in range(w * ch):
                a, c = (r[i - ch], u[i - ch]) if i >= ch else (0, 0)
                if f == 3:
                    v = (a + u[i]) >> 1
                else:
                    e = a + u[i] - c
                    pa, pb, pc = abs(e - a), abs(e - u[i]), abs(e - c)
                    v = a if pa <= pb and pa <= pc else u[i] if pb <= pc else c
                r[i] = (q[i] + v) & 255
            r = np.array(r, np.int32)
        out[y] = prev = r
    return out.reshape(h, w, ch)[:, :, :3]


def spot(m):
    """Middle point between the two roadways at log mile m, and the road's bearing in radians from north."""
    lon, lat = np.interp(m, C[:, 0], C[:, 1]), np.interp(m, C[:, 0], C[:, 2])
    k = math.cos(math.radians(lat))
    a = [(np.interp(q, C[:, 0], C[:, 1]) * k, np.interp(q, C[:, 0], C[:, 2])) for q in (m - .015, m + .015)]
    brg = math.atan2(a[1][0] - a[0][0], a[1][1] - a[0][1])
    X, Y = (N[:, 1] - lon) * k * FT_LAT, (N[:, 2] - lat) * FT_LAT
    sx, sy = np.diff(X), np.diff(Y)
    t = np.clip(-(X[:-1] * sx + Y[:-1] * sy) / np.maximum(sx * sx + sy * sy, 1e-9), 0, 1)
    px, py = X[:-1] + t * sx, Y[:-1] + t * sy
    j = int(np.hypot(px, py).argmin())
    return lon + px[j] / 2 / k / FT_LAT, lat + py[j] / 2 / FT_LAT, brg, float(math.hypot(px[j], py[j]))


def photo(lon, lat):
    R = 6378137.0
    x, y = math.radians(lon) * R, math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R
    h = SIDE / 2 * 0.3048 / math.cos(math.radians(lat))
    q = dict(bbox=f"{x-h},{y-h},{x+h},{y+h}", bboxSR=3857, imageSR=3857, size=f"{SIDE*PX},{SIDE*PX}", format="png",
             interpolation="RSP_BilinearInterpolation", f="image")
    u = "https://maps.ohio.gov/image/rest/services/osip_most_current/ImageServer/exportImage?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(u, timeout=60) as r:
        return png(r.read())


def lines(img, brg):
    """Offsets, in feet from the photo's middle, of the narrow yellow lines, after lining up with the road."""
    n = img.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    e, no = (xx - (n - 1) / 2) / PX, ((n - 1) / 2 - yy) / PX
    yellow = (img[:, :, 0] + img[:, :, 1]) / 2.0 - img[:, :, 2]
    best = None
    for d in np.radians(np.arange(-2.4, 2.41, .2)):
        b = brg + d
        u, v = e * math.cos(b) - no * math.sin(b), e * math.sin(b) + no * math.cos(b)
        keep = (abs(v) < 50) & (abs(u) < 95)
        i = np.round((u[keep] + 95) * PX).astype(int)
        prof = np.bincount(i, yellow[keep], 95 * 2 * PX + 1) / np.maximum(np.bincount(i, minlength=95 * 2 * PX + 1), 1)
        w = 4                                      # look 2 ft to each side
        peak = prof[w:-w] - np.maximum(prof[:-2 * w], prof[2 * w:])
        score = np.sort(peak)[-3:].sum()
        if best is None or score > best[0]:
            best = (score, peak, prof)
    _, peak, prof = best
    at = (np.arange(len(peak)) + 4) / PX - 95
    found = []
    for j in np.argsort(-peak):
        if peak[j] < 9:
            break
        if all(abs(at[j] - f[0]) > 3 for f in found):
            found.append((float(at[j]), float(peak[j])))
    return found, prof


def one(m):
    try:
        lon, lat, brg, gap = spot(m)
        f, _ = lines(photo(lon, lat), brg)
        left, right = [x for x in f if x[0] < 0], [x for x in f if x[0] > 0]
        a = max(left, key=lambda x: x[1]) if left else None
        b = max(right, key=lambda x: x[1]) if right else None
        return [m, round(gap), round(b[0] - a[0], 1) if a and b else "", round(min(a[1], b[1])) if a and b else "", round(lon, 6), round(lat, 6)]
    except Exception as err:                       # a missing photo should not stop the run
        return [m, "", "", str(err)[:40], "", ""]


if __name__ == "__main__":
    lo, hi, step = (float(x) for x in (sys.argv[1:] + ["1", "247", "0.5"][len(sys.argv) - 1:])[:3])
    done = {}
    if os.path.exists(OUT):
        done = {float(r[0]): r for r in list(csv.reader(open(OUT)))[1:]}
    todo = [round(float(m), 2) for m in np.arange(lo, hi + 1e-9, step) if round(float(m), 2) not in done]
    with ThreadPoolExecutor(3) as pool:
        for r in pool.map(one, todo):
            done[r[0]] = r
    with open(OUT, "w", newline="") as h:
        w = csv.writer(h)
        w.writerow(["mile", "roadway_gap_ft", "yellow_to_yellow_ft", "peak", "lon", "lat"])
        w.writerows(done[k] for k in sorted(done))
    got = [float(r[2]) for r in done.values() if r[2] not in ("", None)]
    print(f"{len(todo)} new spots, {len(done)} in all, {len(got)} measured")
