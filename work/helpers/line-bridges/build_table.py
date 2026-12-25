"""Builds bridges.csv: every bridge found that passes over I-71 in Ohio, and prints the counts the report quotes.

Run: python3 build_table.py        (about 20 s; needs only Python 3; reads the files in data/)
To refresh data/ from the web first: fetch_odot.py, fetch_overlap.py, fetch_named.py, fetch_nbi.py, in that order.

Where each column comes from
  bridge list, road on top, spans, lengths : Ohio DOT bridge inventory  https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0
  height under the bridge, side room       : federal National Bridge Inventory (NBI) items 54, 55, 56, as served by US DOT
                                             https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0
                                             ODOT's copy of item 54 fills in where the federal file has no record
  mile, median, lanes                      : Ohio DOT road inventory     https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
"""
import collections, csv, json, os, re
from lines71 import load, DATA, HERE
from sort_bridges import measure, first_pass

M = 0.3048                                           # metres in a foot, exact
SPEC = json.load(open(os.path.join(HERE, "..", "..", "..", "spec", "numbers.json")))
SLAB_RAIL_IN = 7                                     # top of rail above the ground on slab track: planning number in work/line-engineer/READ_FIRST.md (guess)
NEED_IN = SLAB_RAIL_IN + SPEC["box_floor_in"]["value"] + SPEC["box_height_in"]["value"] + SPEC["targets"]["bridge_spare_in"]["value"]
NEED_FT = NEED_IN / 12                               # 7 + 64 + 114 + 6 = 191 in = 15 ft 11 in

# Hand rulings, made by reading each record's own words. verdict: over / ramp (crosses only a ramp or side lane of I-71) / no / unsure
RULED = {
    # downtown Cincinnati, mile 0 to 3
    "3161226": ("no", "", "railroad viaduct by the river; I-71's own record 3105970 says I-71 goes over the railroads"),
    "3108791": ("no", "", "I-75's own bridge on the shared river approach"),
    "3108805": ("no", "", "I-75's own bridge on the shared river approach"),
    "3103293": ("no", "", "US 50 over US 42; the record does not name I-71"),
    "3103269": ("no", "", "on-ramp to I-71 south, over US 42"),
    "3105687": ("no", "", "on-ramp to I-71 north, over Broadway"),
    "3103307": ("no", "", "US 50 ramp over Broadway"),
    "3103110": ("over", "northbound only", "record says Broadway, 71 NB and ramp K"),
    "3103102": ("over", "northbound only", "record says Broadway, 71 NB and ramp K"),
    "3103137": ("over", "northbound only", "record says I-71 NB and the 3rd St ramp"),
    "3103412": ("no", "", "US 50 over streets and I-471; the record does not name I-71"),
    "3103420": ("no", "", "US 50 over streets and I-471; the record does not name I-71"),
    "3103390": ("no", "", "Columbia Parkway over I-471; the record does not name I-71"),
    "3106616": ("over", "both roads", "seen on the air photo data/air/3106616.jpg: the Sixth Street ramp crosses both roads; its record lists I-71 first"),
    "3100790": ("no", "", "seen on the air photo data/air/3100790.jpg: no bridge over I-71 at its map point; the ramp runs beside I-71 and crosses US 22, as its record says"),
    "3106659": ("ramp", "", "ramp over a ramp to I-71 north"),
    "3106683": ("over", "both roads", "seen on the air photo data/air/3106683.jpg: the ramp flies over all of I-71; its record names only ramps"),
    "3101207": ("over", "southbound only", "record says the I-71 south ramp and I-71 S"),
    "3106756": ("over", "both roads", "record says 'US42 ramp over IR 71', 8 lanes under"),
    "3101215": ("ramp", "", "over US 42 and a ramp from I-71 north"),
    "3101223": ("ramp", "", "over the I-71 south ramp, US 42 and Eden Park Drive"),
    # Cincinnati, mile 3 to 20
    "3110000": ("ramp", "", "over the southbound side lane only"),
    "3161374": ("no", "", "seen on the air photo data/air/3161374.jpg: footbridge beside I-71's own bridge, over Victory Parkway"),
    "3162827": ("no", "", "seen on the air photo data/air/3162827.jpg: old railroad bridge, now a trail, over Victory Parkway beside I-71"),
    "3162826": ("no", "", "same bridge as 3162827, filed a second time as the abandoned railroad"),
    "3114538": ("over", "both roads", "seen on the air photo data/air/3114538.jpg: Blair Avenue viaduct over I-71; found by name, its map point is 700 ft off"),
    "3114740": ("ramp", "", "trail bridge over the southbound ramp to Dana Avenue"),
    "3114112": ("ramp", "", "railroad over the SR 562 to I-71 south ramp"),
    "3115062": ("over", "northbound only", "record says SR 562 east and I-71 N"),
    "3115135": ("over", "northbound only", "record says I-71 N"),
    "3115259": ("over", "both roads", "seen on the air photo data/air/3115259.jpg: Ridge Road over I-71; its map point is off to one side"),
    "3115364": ("over", "both roads", "record says I-71 and a ramp, 7 lanes under"),
    "3107531": ("over", "both roads", "seen on the air photo data/air/3107531.jpg: the ramp crosses all of I-71; its record names only 'ramp A'"),
    "3107754": ("no", "", "ramp over Fields Ertel Road"),
    "8301905": ("no", "", "I-71 ramp over Western Row Road"),
    # Columbus, mile 101 to 120
    "2507270": ("no", "", "I-71 ramp over I-270"),
    "2510014": ("no", "", "new record with no data: I-70 eastbound through the west interchange"),
    "2504790": ("ramp", "", "ramp over a ramp"),
    "2510021": ("no", "", "new record with nothing filled in"),
    "2510023": ("over", "both roads", "Front Street over the shared I-70/I-71 trench; new record, no heights yet"),
    "2500639": ("over", "both roads", "Fourth Street over the shared I-70/I-71 trench; the record's text is cut short at 'OVER I-7'"),
    "2518791": ("ramp", "", "I-70 over the ramp to I-71 north; no data"),
    "2518929": ("no", "", "Mound Street ramp over other ramps"),
    "2504774": ("no", "", "I-70 over Parsons Avenue"),
    "2506661": ("ramp", "", "Parsons Avenue over the I-71 south to I-70 east ramp"),
    "2506696": ("ramp", "", "Parsons Avenue over the I-70 west to I-71 north ramp"),
    "2506440": ("ramp", "", "I-670 ramps over the ramp to I-71 north"),
    "2507706": ("no", "", "ramp over ramps"),
    "2507781": ("no", "", "I-71 ramp over I-670"),
    "2506432": ("no", "", "ramp over I-670"),
    "2517671": ("ramp", "", "I-670 over the I-71 south to I-670 east ramp"),
    "2507854": ("ramp", "", "ramp over a ramp"),
    "2511452": ("over", "both roads", "record says 'ramp over I-71'; its map point sits between the two roads; 7 lanes under"),
    "2511460": ("ramp", "", "ramp over a ramp"),
    "2511371": ("over", "both roads", "seen on the air photo data/air/2511371.jpg: both curved ramps north of I-270 cross all of I-71"),
    "2511223": ("over", "both roads", "seen on the air photo data/air/2511371.jpg: both curved ramps north of I-270 cross all of I-71"),
    "2506521": ("over", "both roads", "Spring Street: record says I-71 and a ramp, 10 lanes under"),
    "2518880": ("no", "", "new record with nothing filled in"),
    "2560267": ("no", "", "railroad over a street 400 ft west of I-71"),
    "2511320": ("ramp", "", "I-270 over the ramp to I-71 south"),
    "2511533": ("ramp", "", "I-270 over the ramp from I-71 north"),
    "3113329": ("ramp", "", "I-275 over its ramps to I-71 north"),
    "3113299": ("ramp", "", "I-275 over its ramps to I-71 north"),
    "1803158": ("no", "", "US 42 over Baldwin Creek"),
    # north of Columbus
    "5903238": ("over", "both roads", "SR 314 over I-71; new record, no heights yet"),
    # Cleveland, mile 238 to 248
    "1804839": ("ramp", "", "over the West 154th Street ramp to I-71"),
    "1804863": ("ramp", "", "over the West 154th Street ramp from I-71"),
    "1805193": ("over", "southbound only", "record says I-71 SB"),
    "1805401": ("over", "southbound only", "seen on the air photo data/air/1805401.jpg: a two-lane ramp bridge over the lanes heading south-west; filed under I-71 south, record says 'SR 176 SB over IR 71 SB', 2 lanes on top, 3 under"),
    "1805436": ("no", "", "SR 176 north viaduct: the federal record shows no lanes under it and 15 ft 2 in of room above it, so it runs under I-71's bridge, not over I-71"),
    "1809148": ("ramp", "", "seen on the air photo data/air/1809148.jpg: I-71 is the road on top here; the record's 'UP IR 71' and the 15 ft 3 in of room above its own deck say the same"),
    "1812009": ("ramp", "", "seen on the air photo data/air/1809148.jpg: I-71 is the road on top here; the record's 'UP IR 71' and the 15 ft 3 in of room above its own deck say the same"),
    "1812033": ("no", "", "ramp over I-490 and I-90 ramps"),
    "1812068": ("no", "", "West 14th Street over I-490"),
    "1807625": ("no", "", "I-71/I-90 over Starkweather Avenue"),
    "1807684": ("no", "", "I-90 over Kenilworth Avenue"),
}
RENAMED = {"2508354": "PARK ROAD (CR-19)", "1805401": "RAMP TO SR 176 SB (filed as IR 71 S.B.)"}          # ODOT's layer says "I-71" is on top; the federal record names the road
MEDIAN = {1: "none", 2: "open, no barrier", 3: "curbed", 4: "barrier", 5: "cable barrier", 6: "guardrail", 7: "concrete wall"}   # federal HPMS median-type codes

def ftin(ft):
    inches = round(ft * 12)
    return "%d ft %d in" % (inches // 12, inches % 12)

def r1(v): return "" if v is None else round(v, 1)

def build():
    L = load()
    rows = json.load(open(os.path.join(DATA, "odot_near.json")))
    far = os.path.join(DATA, "odot_named_far.json")
    if os.path.exists(far): rows += json.load(open(far))
    rows = measure(rows, L)
    nbi = {a["STRUCTURE_NUMBER_008"].strip(): a for a in json.load(open(os.path.join(DATA, "nbi_near.json")))}
    out, tally = [], collections.Counter()
    for x in rows:
        sfn = x["SFN"].strip()
        verdict, crosses, why = first_pass(x)
        if sfn in RULED: verdict, crosses, why = RULED[sfn][0], RULED[sfn][1], "ruled by hand: " + RULED[sfn][2]
        elif verdict == "ask": raise SystemExit("needs a ruling: %s %s / %s" % (sfn, x["STR_LOC_CARRIED"], x["INVENT_FEAT"]))
        tally[verdict] += 1
        if verdict not in ("over", "ramp", "unsure"): continue
        n = nbi.get(sfn); road = x["_road"] or {}
        top = RENAMED.get(sfn) or (x["STR_LOC_CARRIED"] or "").strip()
        kind = {"2": "railroad", "3": "footbridge or trail"}.get(x["TYPE_SERV1_CD"]) or ("ramp" if (x["NLFID"] or "")[4:6] == "RA" or re.search(r"RAMP|RMP|\bLANE\b", top, re.I) else "road")
        # --- height under the bridge
        odot = x["MINVRT_UNDCLR_C"] if (x["MINVRT_UNDCLR_C"] or 0) > 0 else None
        fed_m = n["VERT_CLR_UND_054B"] if n and n["VERT_CLR_UND_REF_054A"] == "H" and 0 < (n["VERT_CLR_UND_054B"] or 0) < 99 else None
        fed = fed_m / M if fed_m else None
        note = []
        if fed and odot and -0.02 <= fed - odot <= 0.11: h, src = fed, "federal NBI item 54 (to 0.01 m)"
        elif fed and odot: h, src = min(fed, odot), "lower of the two"; note.append("heights differ: ODOT %.1f ft, federal %.2f m = %.2f ft" % (odot, fed_m, fed))
        elif fed: h, src = fed, "federal NBI item 54 (to 0.01 m)"
        elif odot: h, src = odot, "ODOT item 54 (cut to 0.1 ft)"; note.append("ODOT's figure drops everything past a tenth of a foot, so the true height can be up to 1.2 in more")
        else: h, src = None, ""
        if h is None: u16 = u1511 = ""
        else:
            u16 = "yes" if h < 16 else "no"
            u1511 = "yes" if h < NEED_FT else "no"
            if src.startswith("ODOT") and h < NEED_FT <= h + 0.1: u1511 = "maybe"
        # --- legs
        spans = (x["MAIN_SPANS"] or 0) + (x["APPRH_SPANS"] or 0)
        longest = x["MAX_SPAN_LEN"] or (n and n["MAX_SPAN_LEN_MT_048"] / M) or None
        mw = road.get("MEDIAN_WIDTH_NBR"); mw = None if mw in (None, 9999) else mw
        sl, sr = road.get("SURFACE_WIDTH_LEFT"), road.get("SURFACE_WIDTH_RIGHT")
        across = (mw + sl + sr) if None not in (mw, sl, sr) else None        # outer lane edge to outer lane edge, ft
        left = n["LEFT_LAT_UND_MT_056"] if n else None
        right = n["LAT_UND_MT_055B"] if n and n["LAT_UND_REF_055A"] == "H" else None
        left_ft = None if not left or left >= 99.8 else left / M
        right_ft = None if not right or right >= 99.8 else right / M
        if verdict != "over" or crosses != "both roads": legs, basis = "", "not judged: the bridge does not cross both roads, or that is not settled"
        elif spans == 0: legs, basis = "not known", "span count missing"
        elif spans == 1: legs, basis = "no", "one span, wall to wall"
        elif across and longest and longest < across:
            legs, basis = "yes", "sum: longest span %.0f ft is less than the %.0f ft from outer lane edge to outer lane edge, so a leg must stand between the two roads" % (longest, across)
        elif left and left >= 99.8: legs, basis = "no", "federal record says the median side is open"
        elif left_ft and spans % 2 == 0: legs, basis = "likely", "%d spans, and the federal record gives %.0f ft from the inside lane edge to something solid" % (spans, left_ft)
        elif spans % 2 == 0: legs, basis = "likely", "%d spans: an even count puts a row of legs at the middle" % spans
        elif spans == 3 and across and longest and longest >= across: legs, basis = "likely not", "3 spans, and the longest (%.0f ft) clears the %.0f ft from outer lane edge to outer lane edge" % (longest, across)
        else: legs, basis = "not known", "%d spans; longest %s ft against %s ft across" % (spans, r1(longest), across if across else "an unknown width")
        if verdict == "over" and crosses == "both roads" and spans:
            outer = "legs" if spans >= 3 else ("end walls" if spans <= 2 else "")
        else: outer = ""
        lanes_nb = round(sr / 12) if sr else ""; lanes_sb = round(sl / 12) if sl else ""
        if road.get("_from_i70"): note.append("median and lanes are from I-70's record: shared road")
        if road.get("MEDIAN_WIDTH_NBR") == 9999: note.append("ODOT gives no median width here (code 9999): the two roads run apart")
        if lanes_nb != "" and lanes_sb != "" and road.get("LANES_NBR") and lanes_nb + lanes_sb != road["LANES_NBR"]: note.append("lane split is paved width / 12 ft and does not add up to ODOT's total")
        if not n: note.append("not in the federal file")
        yr = (n and n["YEAR_BUILT_027"]) or (1970 + int(x["YR_BUILT"] / 31556952000) if x.get("YR_BUILT") else "")
        q = "query?where=%s&outFields=*&returnGeometry=false&f=html"
        out.append({
            "i71_mile": round(x["_mile"], 2), "county": x["COUNTY_CD"], "bridge_number": sfn, "on_top": top, "kind": kind,
            "passes_over": {"over": "I-71 main lanes", "ramp": "an I-71 ramp or side lane only", "unsure": "not settled"}[verdict], "crosses": crosses,
            "record_says_under": (x["INVENT_FEAT"] or "").strip(), "how_sorted": why,
            "lowest_height_ft": "" if h is None else round(h, 2), "lowest_height": "" if h is None else ftin(h), "height_from": src,
            "odot_height_ft": "" if odot is None else odot, "federal_height_m": "" if fed_m is None else fed_m,
            "under_16ft": u16, "under_15ft11": u1511,
            "spans": spans or "", "longest_span_ft": r1(longest), "bridge_length_ft": r1(x["OVRL_STR_LEN"]) if x["OVRL_STR_LEN"] else "",
            "legs_in_median": legs, "legs_basis": basis, "outer_supports": outer,
            "room_median_side_ft": "open" if left and left >= 99.8 else r1(left_ft), "room_shoulder_side_ft": r1(right_ft),
            "median_width_ft": "" if mw is None else mw, "median_type": MEDIAN.get(road.get("MEDIAN_TYPE_CD"), ""),
            "lanes_northbound": lanes_nb, "lanes_southbound": lanes_sb, "lanes_total_odot": "" if road.get("LANES_NBR") is None else int(road["LANES_NBR"]),
            "lanes_under_bridge": x["LANES_UND"] if x["LANES_UND"] else "", "open_country": "yes" if str(road.get("AREA_CODE_NBR")) == "99999" else "no",
            "year_built": yr, "lat": round(x.get("_lat") or x["LATITUDE_DD"], 6), "lon": round(x.get("_lon") or x["LONGITUDE_DD"], 6),
            "link_odot": "https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0/" + q % ("SFN%3D%27" + sfn + "%27"),
            "link_federal": "" if not n else "https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0/" + q % ("STATE_CODE_001%3D%2739%27+AND+STRUCTURE_NUMBER_008%3D%27" + sfn + "%27"),
            "note": "; ".join(note),
        })
    out.sort(key=lambda r: (r["passes_over"] != "I-71 main lanes", r["i71_mile"]))
    return out, tally

def report(out, tally):
    P = print
    main = [r for r in out if r["passes_over"] == "I-71 main lanes"]
    P("records read near I-71: %d  ->  I-71's own bridges %d, not over I-71 %d, over main lanes %d, over a ramp or side lane only %d, not settled %d"
      % (sum(tally.values()), tally["own"], tally["no"], tally["over"], tally["ramp"], tally["unsure"]))
    c = collections.Counter(r["crosses"] for r in main); P("BRIDGES OVER I-71 MAIN LANES: %d  (%s)" % (len(main), ", ".join("%s %d" % kv for kv in c.most_common())))
    k = collections.Counter(r["kind"] for r in main); P("  by kind:", dict(k))
    hh = [r for r in main if r["lowest_height_ft"] != ""]
    P("HEIGHTS FOUND: %d of %d  (federal file %d, ODOT only %d, none %d)" % (len(hh), len(main), sum(r["height_from"].startswith("federal") or r["height_from"].startswith("lower") for r in hh),
                                                                              sum(r["height_from"].startswith("ODOT") for r in hh), len(main) - len(hh)))
    pair = [(r["federal_height_m"] / M - r["odot_height_ft"]) for r in main if r["federal_height_m"] != "" and r["odot_height_ft"] != ""]
    P("check, federal metres against ODOT feet: %d bridges have both; federal minus ODOT is between 0 and 0.11 ft on %d of them (ODOT's layer drops everything past a tenth of a foot)" % (len(pair), sum(-0.02 <= d <= 0.11 for d in pair)))
    P("height the car needs: %d + %d + %d + %d = %d in = %s = %.3f ft" % (SLAB_RAIL_IN, SPEC["box_floor_in"]["value"], SPEC["box_height_in"]["value"], SPEC["targets"]["bridge_spare_in"]["value"], NEED_IN, ftin(NEED_FT), NEED_FT))
    for name, rows in (("all of I-71", hh), ("open country only", [r for r in hh if r["open_country"] == "yes"]), ("built-up areas only", [r for r in hh if r["open_country"] == "no"])):
        P("  %-20s %3d with a height | UNDER 16 FT: %3d | UNDER 15 FT 11 IN: %3d (+%d maybe) | under 15 ft 5 in: %3d | under 14 ft 6 in: %3d | exactly 16.0 to 16.1 ft: %3d" % (
            name, len(rows), sum(r["under_16ft"] == "yes" for r in rows), sum(r["under_15ft11"] == "yes" for r in rows), sum(r["under_15ft11"] == "maybe" for r in rows),
            sum(r["lowest_height_ft"] < 185 / 12 for r in rows), sum(r["lowest_height_ft"] < 14.5 for r in rows), sum(16 <= r["lowest_height_ft"] < 16.1 for r in rows)))
    low = sorted(hh, key=lambda r: r["lowest_height_ft"])
    P("lowest five:"); [P("   mile %6.2f  %-22s %s (%s)" % (r["i71_mile"], r["on_top"][:22], r["lowest_height"], r["height_from"][:12])) for r in low[:5]]
    lowc = [r for r in low if r["open_country"] == "yes"]
    P("lowest five in open country:"); [P("   mile %6.2f  %-22s %s" % (r["i71_mile"], r["on_top"][:22], r["lowest_height"])) for r in lowc[:5]]
    both = [r for r in main if r["crosses"] == "both roads"]
    g = collections.Counter(r["legs_in_median"] for r in both)
    P("LEGS IN THE MEDIAN (of the %d that cross both roads): yes by the sum %d, likely %d, likely not %d, no %d, not known %d" % (len(both), g["yes"], g["likely"], g["likely not"], g["no"], g["not known"]))
    g2 = collections.Counter(r["legs_in_median"] for r in both if r["open_country"] == "yes")
    P("   open country only (%d): yes by the sum %d, likely %d, likely not %d, no %d, not known %d" % (sum(g2.values()), g2["yes"], g2["likely"], g2["likely not"], g2["no"], g2["not known"]))
    o = collections.Counter(r["outer_supports"] for r in both); P("OUTER SUPPORTS: legs near the shoulder (3 or more spans) %d, end walls only (1 or 2 spans) %d, not known %d" % (o["legs"], o["end walls"], o[""]))
    rs = sorted(r["room_shoulder_side_ft"] for r in both if r["room_shoulder_side_ft"] != "")
    if rs: P("   room from the outside lane edge to the nearest leg, wall or steep bank: %d bridges give it; middle value %.0f ft, least %.0f ft" % (len(rs), rs[len(rs) // 2], rs[0]))
    P("spans:", dict(sorted(collections.Counter(r["spans"] for r in both).items(), key=lambda kv: str(kv[0]))))
    P("blank cells in the main rows: " + ", ".join("%s %d" % (k, sum(r[k] == "" for r in main)) for k in ("lowest_height_ft", "spans", "median_width_ft", "lanes_northbound", "room_median_side_ft", "room_shoulder_side_ft", "link_federal")))

if __name__ == "__main__":
    out, tally = build()
    with open(os.path.join(HERE, "bridges.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0].keys())); w.writeheader(); w.writerows(out)
    report(out, tally)
    print("wrote bridges.csv:", len(out), "rows")
