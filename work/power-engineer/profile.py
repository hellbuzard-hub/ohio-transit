"""Turns the raw heights along I-71 into the hills a car has to climb.

Run: python3 work/power-engineer/profile.py        Needs numpy. Under a second.
Reads:  data/i71_profile_raw.csv   (from fetch_profile.py: USGS ground heights every 0.1 mile)
Writes: data/i71_grade.csv         mile, lon, lat, height_m, grade_pct (going north; going south it is the opposite sign),
                                   heading_deg (compass direction of travel going north)

Three clean-up steps, each a choice of mine (guess), because the USGS model shows bare ground:
  1. Where the road is on a bridge the model shows the valley floor. Any dip narrower than 0.6 mile is filled level.
     (The deepest is the Little Miami River bridge near mile 35: 69 m.)
  2. Heights are averaged over 0.3 mile to take out bumps in the ground model.
  3. Grades are held to 4% up or down, the steepest the interstate rules allow in rolling country. The track is assumed to
     follow the highway. If the line engineer flattens a hill, the car needs less than this file says.
"""
import csv
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEP_M = 160.9344                 # 0.1 mile
FILL, SMOOTH, MAX_GRADE = 3, 1, 0.04   # samples each side for the dip fill and the averaging


def load():
    r = list(csv.DictReader(open(os.path.join(HERE, "data", "i71_profile_raw.csv"))))
    return (np.array([float(x[k]) for x in r]) for k in ("mile", "lon", "lat", "elev_m"))


def fill_dips(z, w):
    n = len(z)
    top = np.array([z[max(0, i - w):i + w + 1].max() for i in range(n)])
    return np.array([top[max(0, i - w):i + w + 1].min() for i in range(n)])


def clean(z):
    z1 = fill_dips(z, FILL)
    k = 2 * SMOOTH + 1
    z2 = np.convolve(np.pad(z1, SMOOTH, mode="edge"), np.ones(k) / k, mode="valid")
    g = np.clip(np.diff(z2) / STEP_M, -MAX_GRADE, MAX_GRADE)
    return z1, np.r_[z2[0], z2[0] + np.cumsum(g * STEP_M)], g


if __name__ == "__main__":
    mile, lon, lat, z = load()
    z1, zc, g = clean(z)
    k = math.cos(math.radians(40.2))
    head = np.degrees(np.arctan2(np.gradient(lon) * k, np.gradient(lat))) % 360
    with open(os.path.join(HERE, "data", "i71_grade.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mile", "lon", "lat", "height_m", "grade_pct", "heading_deg"])
        for i in range(len(mile)):
            w.writerow([f"{mile[i]:.1f}", f"{lon[i]:.6f}", f"{lat[i]:.6f}", f"{zc[i]:.1f}", f"{100 * g[min(i, len(g) - 1)]:.2f}", f"{head[i]:.0f}"])
    up = np.clip(np.diff(zc), 0, None).sum()
    down = -np.clip(np.diff(zc), None, 0).sum()
    print(f"{len(mile)} points, mile {mile[0]:.0f} to {mile[-1]:.0f}")
    print(f"height: {zc.min():.0f} m lowest (mile {mile[zc.argmin()]:.1f}), {zc.max():.0f} m highest (mile {mile[zc.argmax()]:.1f})")
    print(f"going north the road climbs {up:.0f} m and drops {down:.0f} m in all ({up * 3.281:,.0f} ft and {down * 3.281:,.0f} ft)")
    print(f"dips filled: {int(((z1 - z) > 5).sum())} points were more than 5 m below the road, the deepest {float((z1 - z).max()):.0f} m")
    raw = np.diff(z) / STEP_M
    print(f"grades held to 4%: {int((abs(np.diff(z1)/STEP_M) > MAX_GRADE).sum())} tenth-miles were steeper before averaging")
    for lim in (0.01, 0.02, 0.03):
        print(f"  miles steeper than {lim:.0%} (either way): {float((abs(g) > lim).sum()) / 10:.1f}")
    # the long climbs: runs where the grade stays above 1.5%
    runs, i = [], 0
    while i < len(g):
        if abs(g[i]) > 0.015:
            j = i
            while j < len(g) and g[j] * g[i] > 0 and abs(g[j]) > 0.010:
                j += 1
            rise = zc[j] - zc[i]
            if abs(rise) > 25:
                runs.append((mile[i], mile[j], rise))
            i = j
        else:
            i += 1
    print("climbs of more than 25 m (going north, + is up):")
    for a, b, rise in runs:
        print(f"  mile {a:5.1f} to {b:5.1f}: {rise:+4.0f} m in {b - a:.1f} mi, average {rise / ((b - a) * 1609.344):+.1%}")
