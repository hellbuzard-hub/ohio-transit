"""Draws the map of the strips, the one-page diagram and the cable cross-section, and writes the map file.

Run: python3 work/power-engineer/draw.py        About a second.
Writes strips.geojson (points as [longitude, latitude]), strip_map.svg, diagram.svg and cable.svg.
"""
import json
import math
import os
from html import escape

import numpy as np

import common as c

HERE = c.HERE
road = c.Road()
STRIPS, GRID = c.rows("strips.csv"), c.rows("grid.csv")
SIM = json.load(open(os.path.join(HERE, "results", "sim_all.json")))
CABLE = json.load(open(os.path.join(HERE, "results", "cable.json")))
COLD = SIM["January 30, 2019, coldest day, all on"]
FIRST_MILE = (66.6, 67.6)                 # beside the AES Fayette station and the L-H Battery plant
COOLERS = [round(3 + 243 / (CABLE["cooling_stations"] - 1) * k, 1) for k in range(CABLE["cooling_stations"])]
GREEN, ORANGE, BLUE, GRAY, INK = "#15803d", "#c2570c", "#1d4ed8", "#9ca3af", "#111827"


class Page:
    def __init__(self, w, h):
        self.w, self.h, self.out = w, h, []

    def add(self, s):
        self.out.append(s)

    def text(self, x, y, s, size=26, color=INK, anchor="start", bold=False):
        self.add(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{" font-weight=\"700\"" if bold else ""}>{escape(s)}</text>')

    def lines(self, x, y, rows, size=26, gap=1.28, **k):
        for i, s in enumerate(rows):
            self.text(x, y + i * size * gap, s, size, **k)

    def box(self, x, y, w, h, fill="#ffffff", stroke=INK, sw=2.5, r=10):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, color=INK, sw=3, dash=""):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{f" stroke-dasharray=\"{dash}\"" if dash else ""}/>')

    def circle(self, x, y, r, fill="none", stroke=INK, sw=2):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def path(self, pts, color, sw, fill="none", close=False):
        self.add(f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}{" Z" if close else ""}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')

    def save(self, name):
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" font-family="Segoe UI, Arial, sans-serif">\n'
                    f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n' + "\n".join(self.out) + "\n</svg>\n")


def write_geojson():
    peak, gridpk = COLD["strip_peak_mw"], COLD["grid_peak_mw"]
    f = []

    def point(mile, **p):
        lon, lat = road.point(mile)
        f.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(lon, 5), round(lat, 5)]}, "properties": dict(i71_mile=round(mile, 1), **p)})
    for s, mw in zip(STRIPS, peak):
        point(float(s["i71_mile_mid"]), kind="power strip", name=f"Strip {s['strip']}", from_mile=float(s["from_mile"]), to_mile=float(s["to_mile"]), tracks=2, station_mw=6,
              january_peak_mw=mw, note="point is the middle of the strip")
    for g, mw in zip(GRID, gridpk):
        lon, lat = float(g["lon"]), float(g["lat"])
        f.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]},
                  "properties": {"i71_mile": float(g["i71_mile"]), "kind": "grid connection", "name": g["station"], "utility": g["utility"], "kv": g["kv"], "miles_from_i71": float(g["miles_from_i71"]),
                                 "size_mw": 30, "january_peak_mw": mw, "source": g["source"] if "source" in g else "OpenStreetMap"}})
    point(67.1, kind="cooling station", name="First mile, Jeffersonville", option="the mix (my pick)", note="cools the one-mile superconducting test line")
    for i, m in enumerate(COOLERS):
        point(m, kind="cooling station", name=f"Cooling station {i + 1}", option="only if superconducting is built all the way", kilowatts=CABLE["station_kw_neighbor_down"])
    json.dump({"type": "FeatureCollection", "features": f}, open(os.path.join(HERE, "strips.geojson"), "w"), indent=0)
    return f


def strip_map():
    geo = json.load(open(os.path.join(HERE, "..", "..", "map", "geo.json"), encoding="utf-8"))
    p = Page(1200, 1440)
    k, cosl = 318, math.cos(math.radians(40.4))
    xy = lambda lon, lat: ((lon + 84.95) * cosl * k + 60, (41.80 - lat) * k + 200)
    at = lambda m: xy(*road.point(m))
    p.text(40, 58, "Where the power goes on I-71", 44, bold=True)
    gaps = [float(b["from_mile"]) - float(a["to_mile"]) for a, b in zip(STRIPS, STRIPS[1:])]
    p.text(40, 102, f"{len(STRIPS)} strips of 2 miles on both tracks. Between them cars use the battery, {max(gaps):.1f} miles at most.", 27)
    p.path([xy(*q) for q in geo["outline"]], "#d1d5db", 3, "#f9fafb", True)
    p.path([at(m) for m in np.arange(3, 246.1, 0.5)], GRAY, 7)
    for s in STRIPS:
        a, b = float(s["from_mile"]), float(s["to_mile"])
        p.path([at(m) for m in np.arange(a, b + 0.01, 0.25)], GREEN, 15)
    for m in COOLERS:
        (x0, y0), (x1, y1) = at(max(m - 1, 0)), at(min(m + 1, 247))
        d = math.hypot(x1 - x0, y1 - y0); x, y = at(m)
        p.circle(x - (y1 - y0) / d * -26, y - (x1 - x0) / d * 26 * -1 * -1, 7, "#ffffff", BLUE, 3)
    side = {9.5: (70, 60), 23.8: (90, 40), 67.1: (110, 60), 100.3: (120, 60), 130.3: (120, 20), 174.7: (110, 70), 210.0: (110, 40), 235.4: (110, 50)}
    for g, mw in zip(GRID, COLD["grid_peak_mw"]):
        m = float(g["i71_mile"]); x, y = at(m); dx, dy = side[m]
        d = math.hypot(dx, dy); bx, by = x + 30 * dx / d, y + 30 * dy / d
        p.line(x, y, x + dx, y + dy, ORANGE, 3)
        p.box(bx - 13, by - 13, 26, 26, ORANGE, "#ffffff", 3, 3)
        nm = g["station"].split(" (")[0]
        p.text(x + dx + 8, y + dy + 4, f"Mile {m:.0f}" + ("" if nm.startswith("unnamed") else f", {nm}"), 27, ORANGE, bold=True)
        p.text(x + dx + 8, y + dy + 34, f"up to {mw:.0f} MW", 24, "#4b5563")
    for nm, m, dx, dy in (("Cincinnati", 3, -120, 62), ("Jeffersonville", 65, -40, -8), ("Columbus South", 103, -40, 4), ("Columbus North", 119, -40, -6), ("Mansfield", 174, -44, -10), ("Cleveland", 246, -34, -14)):
        x, y = at(m); p.circle(x, y, 11, INK, "#ffffff", 3); p.text(x + dx, y + dy, nm, 29, INK, "start" if nm == "Cincinnati" else "end", True)
    x, y = at(67.1); p.circle(x, y, 26, "none", BLUE, 6)
    p.path([(x + 8, y + 26), (x + 118, y + 142)], BLUE, 4)
    p.lines(x + 128, y + 158, ["First superconducting", "mile, beside Honda's", "battery plant"], 27, color=BLUE, bold=True)
    y0 = 1345
    p.path([(44, y0), (84, y0)], GREEN, 15); p.text(98, y0 + 9, "power strip", 25)
    p.box(262, y0 - 12, 24, 24, ORANGE, "#ffffff", 3, 3); p.text(298, y0 + 9, "grid connection, 30 MW each, with its peak on January 30, 2019", 25)
    p.circle(63, y0 + 48, 7, "#ffffff", BLUE, 3); p.text(98, y0 + 57, f"where the {len(COOLERS)} cooling stations would sit if the superconducting line went all the way", 25)
    p.save("strip_map.svg")


def diagram():
    p = Page(1200, 1250)
    p.text(40, 58, "How the cars run with their engines off", 44, bold=True)
    p.text(40, 100, "Ordinary buried cable does the work. Superconducting starts with one mile.", 28)
    # grid stations
    for x, nm in ((40, "Grid connection, south"), (830, "Grid connection, north")):
        p.box(x, 135, 330, 122, "#fff7ed", ORANGE, 4)
        p.lines(x + 165, 173, [nm, "138,000 volts in", "34,500 volts out, 30 MW"], 26, anchor="middle")
    gm = [float(g["i71_mile"]) for g in GRID]; apart = np.diff(gm)
    p.lines(600, 170, [f"{len(GRID)} of these on I-71,", f"{apart.min():.0f} to {apart.max():.0f} miles apart.", "Any one can fail."], 26, anchor="middle", color="#4b5563")
    ya, yb = 320, 372
    p.line(40, ya, 1160, ya, ORANGE, 9); p.line(40, yb, 1160, yb, ORANGE, 9)
    p.line(1080, ya - 10, 1080, ya + 10, "#ffffff", 22)            # a gap where a wire passes over without touching
    p.line(120, 257, 120, ya, ORANGE, 6); p.line(1080, 257, 1080, yb, ORANGE, 6)
    p.text(600, ya - 14, "Cable A: power from the south", 25, ORANGE, "middle", True)
    p.text(600, yb + 32, "Cable B: power from the north", 25, ORANGE, "middle", True)
    p.lines(600, yb + 72, ["buried on opposite", "sides of the tracks"], 25, anchor="middle", color="#4b5563")
    # strip stations
    for x in (170, 790):
        p.line(x + 60, yb - 10, x + 60, yb + 10, "#ffffff", 22); p.line(x + 60, ya, x + 60, 450, ORANGE, 5); p.line(x + 180, yb, x + 180, 450, ORANGE, 5)
        p.box(x - 26, 450, 292, 104, "#f0fdf4", GREEN, 4)
        p.lines(x + 120, 484, ["Strip station", "two halves, 3 MW each", "1,500 volts DC out"], 24, anchor="middle")
        p.line(x + 120, 554, x + 120, 618, GREEN, 6)
        p.line(x - 60, 624, x + 300, 624, GREEN, 14)
    p.text(290, 668, "covered power strip, 2 miles", 25, GREEN, "middle", True); p.text(910, 668, "next strip", 25, GREEN, "middle", True)
    p.text(600, 612, "about 3 miles", 25, "#4b5563", "middle"); p.text(600, 642, "on the battery", 25, "#4b5563", "middle")
    # cars
    for x, lvl, note in ((130, 0.55, "charging, 250 kW"), (505, 0.80, "on the battery"), (850, 0.62, "charging again")):
        p.box(x, 694, 210, 62, "#e5e7eb", INK, 3, 4); p.text(x + 105, 734, "container", 24, anchor="middle")
        p.box(x + 8, 760, 194, 30, "#ffffff", INK, 3, 5); p.box(x + 11, 763, 188 * lvl, 24, GREEN, "none", 0, 3)
        for w in (28, 62, 148, 182):
            p.circle(x + w, 803, 13, "#374151", INK, 2)
        p.text(x + 105, 848, note, 24, anchor="middle")
    p.line(20, 817, 1180, 817, GRAY, 5)
    # failures
    worst = lambda key: min(v["lowest_level"] for n, v in SIM.items() if n.startswith(("hardest day", "coldest day")) and key in n)
    cells = [("A grid connection dies", ["The next ones north and south take over.", "For ten minutes the strips there run at half", f"power. Lowest battery: {worst('grid connection'):.0%}. Engines stay off."]),
             ("A strip dies", ["Cars slow to 35 mph there and cross on", f"the battery. Lowest: {worst('dead all day'):.0%}. The engine only", "starts at 10%."]),
             ("A digger cuts a cable", ["Switches open on both sides of the cut. The", "other cable, across the tracks, feeds every", "strip through its other half."]),
             ("The superconducting mile warms up", ["It is a test beside the ordinary cable, which", "carries on. No car ever depends on a", "cooling station."])]
    for i, (t, rows) in enumerate(cells):
        x, y = 30 + i % 2 * 578, 884 + i // 2 * 176
        p.box(x, y, 562, 160, "#f9fafb", GRAY, 2.5)
        p.text(x + 18, y + 38, t, 28, bold=True); p.lines(x + 18, y + 74, rows, 26)
    p.save("diagram.svg")


def cable():
    p = Page(1200, 1080)
    s = 46.0                                                         # picture units in one inch
    p.text(40, 58, "Two ways to feed the cars, at the same scale", 44, bold=True)
    p.text(40, 100, "Either way there are two of these, one on each side of the tracks, 4 ft down (guess).", 28)
    # superconducting
    cx, cy = 270, 440
    ring = lambda x, d, fill, stroke, sw=2: p.circle(x, cy, d / 2 * s, fill, stroke, sw)
    ring(cx, 7.9, "#e5e7eb", "#374151", 7); ring(cx, 5.35, "#93c5fd", "#374151", 6)
    core = cy + (5.1 - 1.77) / 2 * s - 6
    for d, fill in ((1.77, "#d6b38a"), (1.62, "#c2703d"), (1.46, "#1f2937"), (1.40, "#f5f5f4"), (1.24, "#1f2937"), (1.18, "#c2703d")):
        p.circle(cx, core, d / 2 * s, fill, "none", 0)
    p.text(cx, 178, "Superconducting", 34, BLUE, "middle", True)
    def tag(x1, y1, x2, y2, rows, color=INK):
        p.line(x1, y1, x2, y2, color, 2.5); p.lines(x2 + 6, y2 + 8, rows, 24, color=color)
    tag(cx + 60, cy - 60, 480, 296, ["liquid nitrogen,", "minus 341 F"])
    tag(cx + 3.3 * s, cy + 2, 480, 396, ["empty jacket, no air,", "keeps the heat out"])
    tag(cx + 0.66 * s, core - 4, 480, 496, [f"{CABLE['tapes_each_way_per_cable']} superconducting", f"tapes out, {CABLE['tapes_each_way_per_cable']} back,", "over a copper core"])
    dim = lambda x, d, y, t: (p.line(x - d / 2 * s, y, x + d / 2 * s, y, INK, 2.5), p.line(x - d / 2 * s, y - 12, x - d / 2 * s, y + 12, INK, 2.5), p.line(x + d / 2 * s, y - 12, x + d / 2 * s, y + 12, INK, 2.5), p.text(x, y + 36, t, 26, INK, "middle", True))
    dim(cx, 7.9, 675, "7.9 in outside")
    p.lines(cx, 743, ["pipe inside: 5.1 in. Cable: 1.8 in"], 24, anchor="middle")
    # ordinary
    ox = 965
    p.circle(ox, cy, 8.3 / 2 * s, "#ffffff", "#374151", 0.32 * s)     # 8-inch plastic pipe, 8.6 in outside, 8.0 inside
    r = 2.29 / 2 * s
    for a in (90, 210, 330):
        x, y = ox + 2 * r / 3 ** .5 * math.cos(math.radians(a)), cy + 2 * r / 3 ** .5 * math.sin(math.radians(a)) + 1.45 * s
        p.circle(x, y, r, "#374151", "#111827", 1.5); p.circle(x, y, 1.86 / 2 * s, "#f5f5f4", "none", 0); p.circle(x, y, 1.117 / 2 * s, "#a8b0ba", "#6b7280", 1.5)
    p.text(ox, 178, "Ordinary", 34, ORANGE, "middle", True)
    p.text(ox, 214, "three aluminum cables, 2.3 in each", 25, INK, "middle")
    dim(ox, 8.6, 675, "8.6 in plastic pipe")
    # table
    rows = [("", "Superconducting", "Ordinary"),
            ("Volts", "1,500, one-way current (DC)", "34,500, three-phase (AC)"),
            ("Most amps in January", f"{CABLE['amps_all_on']:,} in the two together", f"{COLD['feeder_amps']} in each"),
            ("Goes with it", f"{CABLE['cooling_stations']} cooling stations, 12 mi apart", f"{len(STRIPS)} transformers and rectifiers"),
            ("Power lost, day and night", f"{CABLE['cooling_mw'][1]:.1f} MW, to stay cold", f"{COLD['feeder_loss_mw']:.1f} MW, as heat"),
            ("Cable, a mile", "$15.1M (one real price)", "$1.5M")]
    for i, (a, b, d) in enumerate(rows):
        y = 800 + i * 48
        if i:
            p.line(40, y - 34, 1160, y - 34, "#d1d5db", 1.5)
        p.text(40, y, a, 26, "#4b5563"); p.text(365, y, b, 26, BLUE if not i else INK, bold=not i); p.text(805, y, d, 26, ORANGE if not i else INK, bold=not i)
    p.save("cable.svg")


if __name__ == "__main__":
    f = write_geojson()
    kinds = {}
    for x in f:
        kinds[x["properties"]["kind"]] = kinds.get(x["properties"]["kind"], 0) + 1
    print("strips.geojson:", kinds)
    strip_map(); diagram(); cable()
    print("strip_map.svg, diagram.svg and cable.svg written")
