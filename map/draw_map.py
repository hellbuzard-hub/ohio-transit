"""Draws map/ohio_map.svg from map/geo.json. Run: python3 map/draw_map.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = json.load(open(os.path.join(HERE, "geo.json")))
S, OX, OY = 2.62, 330, 326
LABEL = {  # name: dx, dy, anchor
    "Cleveland": (10, -9, "start"), "Mansfield": (11, 13, "start"), "New Albany": (10, -6, "start"), "Columbus": (10, 14, "start"),
    "Jeffersonville": (7, 17, "start"), "Cincinnati": (12, 12, "start"), "Middletown": (-10, 3, "end"), "Dayton": (-10, 14, "end"),
    "Springfield": (0, -10, "middle"), "Sidney, Anna": (-10, 4, "end"), "Lima": (-10, 4, "end"), "Findlay": (11, 8, "start"), "Toledo": (-11, 1, "end"),
    "Sandusky, Norwalk": (0, 20, "middle"), "Lorain, Elyria": (0, -11, "middle"), "Lordstown": (-4, 20, "middle"), "Newark": (4, 19, "middle"),
    "Dennison": (0, 19, "middle"), "Mingo Junction": (-2, 20, "middle")}
BIG = ("Cleveland", "Columbus", "Cincinnati", "Toledo", "Dayton")
TAGS = (("I-71", -81.90, 40.90), ("I-71", -84.02, 39.60), ("I-75", -83.72, 40.82), ("I-75", -84.42, 40.17), ("Turnpike", -83.03, 41.52), ("I-70", -83.42, 40.02))


def xy(p):
    return OX + (p[0] + 82.7) * 52.8 * S, OY - (p[1] - 40.2) * 69 * S


def smooth(pts):
    q = [xy(p) for p in pts]
    d = f"M{q[0][0]:.1f} {q[0][1]:.1f}"
    for i in range(len(q) - 1):
        a, b, c, e = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        d += f"C{b[0]+(c[0]-a[0])/7:.1f} {b[1]+(c[1]-a[1])/7:.1f} {c[0]-(e[0]-b[0])/7:.1f} {c[1]-(e[1]-b[1])/7:.1f} {c[0]:.1f} {c[1]:.1f}"
    return d


def svg():
    o, L = GEO["outline"], GEO["lines"]
    line = lambda pts, col, w, more="": f'<path d="{smooth(pts)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'
    s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 646" role="img" aria-label="Map of Ohio showing the planned line"><rect width="660" height="646" fill="#fff"/>'
    a, b = xy((-83.454, 41.733)), xy(o[3])
    s += f'<path d="M{a[0]:.1f} {a[1]:.1f}' + "".join("L%.1f %.1f" % xy(p) for p in o[4:19]) + f'L{xy((-80.519, 42.2))[0]:.1f} 4L{b[0]:.1f} 4Z" fill="#cfe5ea"/>'
    s += '<path d="M' + "L".join("%.1f %.1f" % xy(p) for p in o) + 'Z" fill="#eff1e3" stroke="#8fa39a" stroke-width="1.6" stroke-linejoin="round"/>'
    s += '<text x="430" y="44" font-size="15" font-style="italic" fill="#3f7f8c">Lake Erie</text>'
    for part in L["short_lines"]["parts"]:
        s += line(part, "#6f7d78", 2, 'stroke-dasharray="5 4"')
    s += line(L["panhandle"]["points"], "#0e6674", 5)
    for k in ("i75", "turnpike", "i70", "lordstown"):
        s += line(L[k]["points"], "#e8703f", 4.2)
    s += line(L["i71"]["points"], "#c23f12", 8)
    halo = 'paint-order="stroke" stroke="#eff1e3" stroke-width="4" stroke-linejoin="round"'
    for h in GEO["hubs"]:
        (x, y), big, (dx, dy, an) = xy((h["lon"], h["lat"])), h["name"] in BIG, LABEL[h["name"]]
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6.5 if big else 4.6}" fill="#fff" stroke="#10262c" stroke-width="{2.6 if big else 2}"/>'
        s += f'<g text-anchor="{an}" {halo}><text x="{x+dx:.1f}" y="{y+dy:.1f}" font-size="{17 if big else 13.5}" font-weight="{700 if big else 600}" fill="#10262c">{h["name"]}</text>'
        if h["note"]:
            s += f'<text x="{x+dx:.1f}" y="{y+dy+13:.1f}" font-size="12" fill="#3c5055">{h["note"]}</text>'
        s += "</g>"
    for t, lo, la in TAGS:
        x, y = xy((lo, la))
        s += f'<text x="{x:.1f}" y="{y:.1f}" font-size="12.5" font-weight="600" fill="#a8380f" text-anchor="middle" {halo}>{t}</text>'
    return s + "</svg>"


if __name__ == "__main__":
    open(os.path.join(HERE, "ohio_map.svg"), "w").write(svg())
