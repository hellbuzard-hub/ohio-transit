"""Draws the line under the lowest of the seven old bridges it still passes (Grafton Road), with the track dug deeper, to scale.
Run from the project root: python3 work/lead/route/section_dug.py -> section_dug.svg. Heights and digging: work/route-own/data/tests.json; sizes: spec/numbers.json and work/line-engineer/draw.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", ".."); L = lambda *p: json.load(open(os.path.join(R, *p), encoding="utf-8")); q = min(L("work", "route-own", "data", "tests.json")["stay"], key=lambda b: b["height_ft"]); S = L("spec", "numbers.json")
S = {k: v for part in S.values() if isinstance(part, dict) for k, v in ([(k, v) for k, v in part.items() if isinstance(v, dict)] if "value" not in part else [])} | {k: v for k, v in S.items() if isinstance(v, dict) and "value" in v}
F = 12.2; LANE = 300; Y = lambda ft: LANE - ft * F; X = lambda ft: 500 + ft * F                                   # feet above the lanes, feet from the middle
BEAM = q["height_ft"]; RAIL0 = 7 / 12; RAIL = RAIL0 - q["dig_ft"]; TOP = RAIL + (46 + 114) / 12                      # the rail was 7 in above the lanes; box floor 46 in, box 9 ft 6 in
assert abs(BEAM - RAIL - 21) < .02, (BEAM, RAIL)
INK, SOFT, RED = "#1c2430", "#5b6675", "#c0392b"; o = []
rect = lambda x0, y1, x1, y0, fill, line=None, w=1.5, extra="": o.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1 - x0) * F:.1f}" height="{(y1 - y0) * F:.1f}" fill="{fill}"' + (f' stroke="{line}" stroke-width="{w}"' if line else "") + f' {extra}/>')
seg = lambda x0, y0, x1, y1, col=INK, w=2, extra="": o.append(f'<line x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}" stroke="{col}" stroke-width="{w}" {extra}/>')
word = lambda x, y, s, size=22, col=SOFT, an="start", bold="": o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="{size}" fill="{col}" text-anchor="{an}"{bold}>{s}</text>')
B = " font-weight='700'"; FLOOR = RAIL - 2.78; EDGE = 18; ft = lambda v: f"{int(v + 1 / 24)} ft {round((v - int(v + 1 / 24)) * 12)} in"
rect(-40, 0, 40, -13.5, "#efe9dc")                                                                                  # soil
for s in (-1, 1):
    a, b = sorted((s * 40, s * 30)); rect(a, 0, b, -1, "#c9ced6"); a, b = sorted((s * 30, s * (EDGE + 2))); rect(a, 0, b, -1, "#dfe3e8"); seg(s * 30, 0, s * 30, .15, "#d8a400", 6)
rect(-EDGE, 0, EDGE, FLOOR, "#fff"); rect(-EDGE, FLOOR + 1, EDGE, FLOOR, "#d9d4c7")                                  # the dug place, and its base
for s in (-1, 1):                                                                                                   # walls that hold the lanes, with the crash wall and screen on top
    o.append(f'<polygon points="' + " ".join(f"{X(s * a):.1f},{Y(b):.1f}" for a, b in ((EDGE, FLOOR), (EDGE, 4.75), (EDGE + .95, 4.75), (EDGE + 1.92, 0), (EDGE + 1.92, FLOOR))) + f'" fill="#8d97a5" stroke="{INK}" stroke-width="1.5"/>'); seg(s * (EDGE + .5), 4.75, s * (EDGE + .5), 8.75)
    for i in range(9): seg(s * (EDGE + .2), 4.75 + i * .45, s * (EDGE + .8), 4.75 + i * .45, SOFT, 1)
    c = s * 10; rect(c - 4.5, RAIL - .75, c + 4.5, RAIL - 1.75, "#b9b3a6", INK, 1)
    for d in (-2.47, 2.47): rect(c + d - .2, RAIL, c + d + .2, RAIL - .75, INK)
    rect(c - 3.9, RAIL + 3.84, c + 3.9, RAIL + 2.0, "#3c4654")
    for d in (-2.47, 2.47): rect(c + d - .23, RAIL + 2.75, c + d + .23, RAIL, "#111820")
    rect(c - 4, TOP, c + 4, RAIL + 3.84, "#2f6db5", INK, 2)
    for i in range(1, 8): seg(c - 4 + i, TOP - .35, c - 4 + i, RAIL + 4.2, "#5b8fcb", 1.5)
    k = -s; seg(c + k * 3.9, RAIL + 2.17, c + k * 5.66, RAIL + .66, INK, 4); rect(min(c + k * 4.9, c + k * 5.45), RAIL + 1.41, max(c + k * 4.9, c + k * 5.45), RAIL + .83, "#e0a100", INK, 1)
rect(-40, BEAM + 3.4, 40, BEAM, "#9aa3af", INK, 2); rect(-40, BEAM + 4.6, 40, BEAM + 3.4, "#c3c9d1", INK, 2)          # the old bridge, its leg, the leg's pad and the small piles that hold it now
for x in (-3.6, -1.2, 1.2, 3.6): rect(x - .22, -7, x + .22, -12.6, "#5b6675", INK, 1)
rect(-1.5, BEAM, 1.5, -5, "#aeb6c1", INK, 2); rect(-5, -5, 5, -7, "#aeb6c1", INK, 2); rect(-2, RAIL + 12, 2, FLOOR + 1, "#d6dae0", INK, 2, 'fill-opacity=".85"')
seg(-EDGE, 0, EDGE, 0, SOFT, 1.5, 'stroke-dasharray="7 6"')                                                          # where the ground was
def dim(x, y0, y1, col, w=2):
    seg(x, y0, x, y1, col, w); [seg(x - .55, y, x + .55, y, col, w) for y in (y0, y1)]
dim(-35, 0, BEAM, SOFT); word(-34, 9.4, ft(BEAM)); word(-34, 6.6, "over the", 20); word(-34, 4.1, "lanes", 20)
seg(14.8, RAIL, 34.6, RAIL, RED, 2, 'stroke-dasharray="8 6"'); dim(34, RAIL, BEAM, RED, 3); word(33, 9.4, "21 ft", 26, RED, "end", B); word(33, 6.6, "over the rail", 20, RED, "end")
dim(-16.4, RAIL, RAIL0, RED, 3); word(-38.6, -4.2, f"track {q['dig_ft']:.1f} ft", 22, RED, "start", B); word(-38.6, -7, "deeper", 22, RED, "start", B); seg(-25.4, -3.6, -17.1, -2.2, RED, 1.5)
word(21.6, -9.8, "small piles hold", 20, INK); word(21.6, -12.3, "the old leg", 20, INK); seg(21, -10.6, 4.1, -10.6, SOFT, 1.5)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 480" font-family="Arial, Helvetica, sans-serif" role="img" aria-label="Cut across the line under the lowest old bridge, with the track dug deeper"><title>Under the lowest old bridge, the track dug deeper</title>' + "".join(o) + "</svg>"
open(os.path.join(H, "section_dug.svg"), "w", encoding="utf-8", newline="\n").write(svg); print(q["bridge"], "beams", ft(BEAM), "above the lanes, rail", ft(-RAIL), "below them, box top to beam", ft(BEAM - TOP), "| dig ends", ft(-FLOOR), "down")
