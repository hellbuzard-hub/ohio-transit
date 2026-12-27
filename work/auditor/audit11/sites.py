"""Audit 11: how far do the page's 20 new sites and 15 project places stand from today's track? Uses the drawn lines through my own geo.py.
Run: python -B sites.py"""
import contextlib, io, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, "..", "..", ".."))
with contextlib.redirect_stdout(io.StringIO()): import geo as G
T = [next(c for p, c in G.Lb if p["branch"] == b) for b in ("Cleveland to Toledo", "Jeffersonville to Dayton")]
t = open(os.path.join(R, "web", "data", "facts.js"), encoding="utf-8").read(); F = json.loads(t[t.find("{"):t.rfind("}") + 1])["layers"]
for k in ("sites", "fresh"):
    rows = sorted((round(min(G.to_line(q["at"], L)[0] for L in [G.FIRST] + T), 1), re.search(r"([\d.]+) miles? from the line|line, (\d+) miles", q["t"]), q["t"]) for q in F[k]) if False else sorted(((round(min(G.to_line(q["at"], L)[0] for L in [G.FIRST] + T), 2), q["t"]) for q in F[k]))
    print(f"\n{k}: {len(rows)}, within a mile {sum(m <= 1 for m, _ in rows)}, within 1.25 {sum(m <= 1.25 for m, _ in rows)}, within 5 {sum(m <= 5 for m, _ in rows)}")
    for m, s in rows: print(f"  {m:6.2f}  {s[:230]}")
S = json.load(open(os.path.join(R, "work", "mega-5000", "sites.geojson"), encoding="utf-8"))["features"]; print("\nside tracks the freight list pays for, beside the distance I measure to today's track (the project's rule is 1.2 times the straight distance, none under a mile)")
for f in S:
    p = f["properties"]; m = min(G.to_line(f["geometry"]["coordinates"], L)[0] for L in [G.FIRST] + T); print(f"  {p['name'][:46]:46s} straight {m:6.2f}  x1.2 {1.2 * m:6.2f}   list: off {p.get('miles_off_the_line')}  side track {p.get('spur_miles')}")
