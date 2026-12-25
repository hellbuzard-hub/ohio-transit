"""Mile by mile: which cross-section every tenth of a mile of I-71 gets, and whether it fits between the lanes.

Run: python3 work/line-engineer/corridor.py       Needs only Python 3 and the files in data/. Writes data/corridor.csv and prints the stretches.
Other scripts here import CAR, TROUGH, STRETCHES and height_needed_in() from this file, so each number is written down once.

Middle width = lane edge to lane edge (yellow line to yellow line).
  photo  measured on the state's air photos (measure_median.py)
  lines  distance between the two roadways in ODOT's road file, less the lanes; the offset is checked against photo spots next to it
Sources: ODOT road inventory, https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
         Ohio Statewide Imagery Program, https://maps.ohio.gov/image/rest/services/osip_most_current/ImageServer
"""
import csv
import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(HERE, "data", n)
END_OF_I71 = 248.02                                   # Ohio River to the end at Cleveland, highway miles (ODOT road file)

# ---- the car, from work/car-engineer/numbers.json (settled) and work/power-engineer/numbers.json ----
CAR = {"top_in": 160,                                 # box floor 46 + box 114, empty car on new wheels
       "half_width_in": 48, "shoe_in": 68,            # nothing wider than the box; one pickup shoe reaches 68 on the side between the tracks
       "strip_center_in": 62, "bounce_in": 2}         # bounce: the car engineer's springs give 1.9 on the roughest track the law allows at 45 mph (check_line.py)
OLD_CAR_TOP = 178                                     # box floor 64 in, the shared sheet's car
SPARE = 6                                             # inches to spare that the assignment asks for

# ---- the trough: my design ----
TROUGH = {"rail_above_lane_in": 7,                    # slab track: the slab's top sits about 2 in below the lane edge, the rail and its clip stand 9 in
          "stone_rail_above_lane_in": 26,             # shared sheet: ordinary stone track
          "track_error_in": 1,                        # guess: how far slab track may sit above its drawing
          "wall_ft": 23 / 12,                         # ODOT's one-sided concrete barrier shape, 12 in at the top, made 57 in tall: 12 + 57 x 0.19
          "wall_tall_in": 57,
          "track_to_wall_ft": 8.0,                    # Ohio Revised Code 4963.42 asks 8 ft from the middle of a track to anything built beside it
          "track_spacing_ft": 20.0}                   # 8 + 4 + 8: a 3 ft bridge leg in a crash wall 6 in thicker each side fits between the tracks
TROUGH["width_ft"] = 2 * TROUGH["wall_ft"] + 2 * TROUGH["track_to_wall_ft"] + TROUGH["track_spacing_ft"]
WALL_SHAPE = "https://dam.assets.ohio.gov/image/upload/transportation.ohio.gov/roadway/ld1/figures/603-2"


def height_needed_in(top=CAR["top_in"], rail=TROUGH["rail_above_lane_in"], spare=SPARE):
    """Height a bridge must have above the lanes: rail, car, spring bounce, track error, and the inches to spare."""
    return rail + top + CAR["bounce_in"] + TROUGH["track_error_in"] + spare


# ---- the stretches: from mile, to mile, cross-section, in the base plan?, why ----
STRETCHES = [
    (0.0, 25.4, "raised", False, "Cincinnati. The middle is full: 26 to 37 ft with a concrete wall to mile 22.6, about 40 ft to mile 25.4. Only a raised line fits."),
    (25.4, 26.5, "middle", False, "Open 60 ft middle, but the first port site with room is at mile 26.5, so the line starts there."),
    (26.5, 28.3, "middle", True, "60 ft middle, three lanes each way. Starts beside the 61 acre Mason Farm site, listed by the state."),
    (28.3, 34.2, "wide middle", True, "84 ft middle, two lanes each way."),
    (34.2, 36.1, "river bridge", True, "The two roads close up to twin bridges 239 ft above the Little Miami River with 15 ft between them. The line steps out to the north side on its own bridge."),
    (36.1, 61.5, "wide middle", True, "84 ft middle, two lanes each way."),
    (61.5, 71.1, "middle", True, "60 ft middle, three lanes each way."),
    (71.1, 80.0, "wide middle", True, "84 ft middle, two lanes each way."),
    (80.0, 91.1, "middle", True, "84 ft in the photos, but the state is adding a third lane each way now, so I plan on 60 ft."),
    (91.1, 94.8, "tight middle", True, "56 ft middle, three lanes each way. Uses I-71's own crossing of Big Darby Creek, a protected river."),
    (94.8, 100.5, "tight middle", False, "Fits, but the line has already left for Rickenbacker and Intel."),
    (100.5, 122.5, "raised", False, "Columbus. The middle is full: 12 to 40 ft. The base plan goes round the east side on farmland instead."),
    (122.5, 139.2, "middle", False, "Fits in 56 to 60 ft, but the four lowest open-country bridges are here and the farmland route is still off to the east."),
    (139.2, 178.4, "middle", True, "57 to 61 ft middle, three lanes each way."),
    (178.4, 180.9, "split roads", True, "The two roads run up to 431 ft apart round a wooded hill. The line gets its own ground between them, back at lane level before the bridge at mile 181.05."),
    (180.9, 226.0, "middle", True, "57 to 62 ft middle, three lanes each way."),
    (226.0, 231.4, "tight middle", True, "54 to 56 ft middle, three lanes each way. Ends beside a 118 acre site listed by the state, just short of the Turnpike."),
    (231.4, 234.3, "tight middle", False, "48 to 56 ft and a deep river valley. Lanes would have to move out 1 to 4 ft."),
    (234.3, END_OF_I71, "raised", False, "Cleveland. The middle is full: 14 to 30 ft. Only a raised line fits."),
]
LEAVES, RETURNS = 94.8, 139.2                          # where the farmland route round Columbus starts and ends (bypass.py)
FULL = [(a, b) for a, b, kind, _, _ in STRETCHES if kind == "raised"]


def stretch_at(m):
    return next(s for s in STRETCHES if s[0] <= m < s[1] or (s[1] == END_OF_I71 and m >= s[0]))


def bypass_miles():
    return json.load(open(D("bypass_line.json")))["miles"]


BY_EYE = {70.5: 61.0,                                  # the photo script read 47.5 here: it took the guardrail for the yellow line (look.py 70.5)
          163.0: 60.0}                                 # the road lines gave 53; the photo shows 60 (look.py 163.0), so "lines" can read up to 7 ft low


def spots():
    """Middle width every half mile, from the photo where the photo could be read, else from the road lines."""
    roads = [(float(r["STL_BEGIN_NBR"]), float(r["STL_END_NBR"]), r) for r in csv.DictReader(open(D("i71_road_C.csv")))]
    at = lambda m: next((r for a, b, r in roads if a <= m < b), roads[-1][2])
    rows = list(csv.DictReader(open(D("median_measured.csv"))))
    seen = [(float(r["mile"]), float(r["roadway_gap_ft"]) - float(r["yellow_to_yellow_ft"])) for r in rows if r["yellow_to_yellow_ft"] and r["roadway_gap_ft"]]
    out = []
    for r in rows:
        m = float(r["mile"])
        road = at(m)
        lanes = int(float(road["LANES_NBR"] or 0))
        if m in BY_EYE:
            w, how = BY_EYE[m], "photo"
        elif r["yellow_to_yellow_ft"]:
            w, how = float(r["yellow_to_yellow_ft"]), "photo"
        else:
            s = stretch_at(m)
            near = [o for q, o in seen if s[0] <= q < s[1] and abs(q - m) < 12]
            off = statistics.median(near) if len(near) >= 3 else 6 * min(lanes, 6)          # half the lanes of each road, 12 ft each
            w, how = float(r["roadway_gap_ft"] or 0) - off, "lines"
        out.append({"mile": m, "middle_ft": round(w, 1), "how": how, "lanes": lanes, "area": "open country" if road["AREA_CODE_NBR"] == "99999" else "built up"})
    return out


def corridor():
    S = spots()
    out = []
    for k in range(int(math.ceil(END_OF_I71 * 10))):
        m = round(k / 10, 1)
        near = min(S, key=lambda s: abs(s["mile"] - m - .05))
        a, b, kind, base, _ = stretch_at(m)
        w = near["middle_ft"]
        if 80.0 <= m < 91.1:
            w = min(w, 60.0)                          # after the state's widening
        room = round((w - TROUGH["width_ft"]) / 2, 1) if "middle" in kind else ""
        out.append({"i71_mile": m, "section": kind, "base_plan": "yes" if base else "no", "lanes_now": near["lanes"], "area": near["area"],
                    "middle_ft": w, "width_from": near["how"], "inside_shoulder_left_ft": room})
    return out


if __name__ == "__main__":
    C = corridor()
    with open(D("corridor.csv"), "w", newline="") as h:
        w = csv.DictWriter(h, list(C[0]))
        w.writeheader()
        w.writerows(C)
    print(f"trough {TROUGH['width_ft']:.1f} ft wide; a bridge must stand {height_needed_in() / 12:.2f} ft above the lanes ({height_needed_in()} in)")
    print(f"{'miles':>13} {'cross-section':14} {'plan':5} {'middle ft: low / usual':>22} {'inside shoulder ft: low / usual':>32}  read from photo")
    for a, b, kind, base, why in STRETCHES:
        r = [c for c in C if a <= c["i71_mile"] < b]
        w = sorted(c["middle_ft"] for c in r)
        s = sorted(c["inside_shoulder_left_ft"] for c in r if c["inside_shoulder_left_ft"] != "")
        print(f"{a:6.1f}-{b:6.1f} {kind:14} {'base' if base else '-':5} {w[0]:10.1f} / {statistics.median(w):5.1f}     " + (f"{s[0]:14.1f} / {statistics.median(s):4.1f}" if s else " " * 21)
              + f"        {sum(c['width_from'] == 'photo' for c in r) / len(r):4.0%}")
    on = sum(b - a for a, b, _, base, _ in STRETCHES if base)
    print(f"base plan: {on:.1f} miles on I-71 + {bypass_miles():.1f} miles of farmland round Columbus = {on + bypass_miles():.1f} miles, for I-71 miles {STRETCHES[2][0]} to {STRETCHES[-3][1]}")
    print(f"the middle of I-71 is full for {sum(b - a for a, b in FULL):.1f} miles: " + ", ".join(f"{a:g} to {b:g}" for a, b in FULL))
