"""Two bridge lists for the line.

  bridges_over_route.csv      every road or railroad bridge that crosses over I-71: height, inches to spare, legs, and what has to be done
  bridges_carrying_i71.csv    every place where I-71 itself is on a bridge or a pipe: the line needs its own bridge there

Run: python3 work/line-engineer/bridges.py        Needs only Python 3. Prints the counts. Add -v for the lowest ones, or --owners (needs a network) for who maintains them.
Heights: Ohio DOT and federal records gathered by the helper (work/helpers/line-bridges), copied to from_helper/bridges_over.csv.
They are measured over the travel lanes. The track's height is set from the same lane edge, so the sum holds in the middle too.

Ohio's own height rules (state design manual, volume 1, all three opened December 25, 2026):
  bridge that stays over a rural interstate   16.0 ft   Figure 302-2   https://dam.assets.ohio.gov/image/upload/transportation.ohio.gov/roadway/ld1/figures/302-2
  new or rebuilt bridge over an interstate    16.5 ft   Figure 302-1   https://dam.assets.ohio.gov/image/upload/transportation.ohio.gov/roadway/ld1/figures/302-1
  new bridge over a railroad                  23 ft     section 701.4  https://www.dot.state.oh.us/Divisions/Engineering/Roadway/DesignStandards/roadway/Location%20and%20Design%20Manual/Section_700.pdf?ID=181
  rebuilt bridge over a railroad              23 ft if the cost is reasonable, never lower than it was (section 701.4.2)
"""
import csv
import os
import sys

import corridor as c

HERE = os.path.dirname(os.path.abspath(__file__))
RAIL_FT = c.TROUGH["rail_above_lane_in"] / 12
LAW_FT, FED_FT = 21.0, 23.3                            # Ohio Revised Code 4957.35; 23 CFR 646 subpart B appendix (7.1 m). Ohio's manual says 23
OHIO_NEW_FT = 16.5                                     # Ohio design manual, Figure 302-1: a new bridge over an interstate
NO_HEIGHT = {155.06: {"replaced_ft": 5.18 / .3048,     # the bridge that stood here before, number 5903211 in the federal bridge file: 5.18 m
                      "note": "Ohio's bridge list and its inspection report leave the height blank (bridge 5903238, inspected October 20, 2026). The bridge it replaced stood 17.0 ft clear."}}


def over():
    """One row for each bridge over I-71's main lanes, all 248 miles."""
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, "from_helper", "bridges_over.csv"), encoding="utf-8")):
        if not r["passes_over"].startswith("I-71 main"):
            continue
        m = float(r["i71_mile"])
        a, b, kind, base, _ = c.stretch_at(m)
        h = float(r["lowest_height_ft"]) if r["lowest_height_ft"] else None
        row = {"i71_mile": m, "bridge": r["on_top"].strip(), "height_ft": "" if h is None else h, "legs_in_middle": r["legs_in_median"], "cross_section": kind, "base_plan": "yes" if base else "no",
               "spare_in_new_car_slab": "", "spare_in_new_car_stone": "", "spare_in_old_car_slab": "", "short_of_21_ft_law": "", "short_of_23_ft_rule": "", "work": "", "link": r["link_odot"]}
        if h is not None:
            row["spare_in_new_car_slab"] = round(12 * h - c.height_needed_in(spare=0), 1)
            row["spare_in_new_car_stone"] = round(12 * h - c.height_needed_in(rail=c.TROUGH["stone_rail_above_lane_in"], spare=0), 1)
            row["spare_in_old_car_slab"] = round(12 * h - c.height_needed_in(top=c.OLD_CAR_TOP, spare=0), 1)
            row["short_of_21_ft_law"] = round(max(0, LAW_FT + RAIL_FT - h), 2)
            row["short_of_23_ft_rule"] = round(max(0, FED_FT + RAIL_FT - h), 2)
        if kind == "raised":
            row["work"] = "none: a raised line goes over the top"
        elif h is None:
            row["work"] = f"measure it: no height on record. Needs {c.height_needed_in() / 12:.2f} ft; Ohio's rule for a new one is {OHIO_NEW_FT} ft. " + NO_HEIGHT.get(m, {}).get("note", "")
        else:
            dip = c.SPARE - row["spare_in_new_car_slab"]
            row["work"] = ("crash wall round the legs" if kind not in ("river bridge", "split roads") else "none: the line is not between the lanes here, a new span if needed") if dip <= 0 else f"dip the track {dip:.0f} in, crash wall round the legs"
        out.append(row)
    return sorted(out, key=lambda r: r["i71_mile"])


def under():
    """One row for each place where I-71 is on a bridge or pipe. Lengths missing from new records are set to 100 ft (guess)."""
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, "data", "own_bridges.csv"), encoding="utf-8")):
        m, name = float(r["i71_mile"]), r["name"].strip()
        if name.upper().replace(" ", "").startswith("IR-71"):
            continue                                                                    # a bridge over I-71, filed under the wrong road
        if out and abs(out[-1]["i71_mile"] - m) < 0.02 and out[-1]["crosses"].upper() == name.upper():
            continue                                                                    # the same bridge listed twice
        L = float(r["length_ft"])
        a, b, kind, base, _ = c.stretch_at(m)
        out.append({"i71_mile": m, "crosses": name, "under": r["under"] or "water", "kind": r["kind"], "length_ft": int(L or 100), "length_from": "record" if L else "guess", "cross_section": kind, "base_plan": "yes" if base else "no"})
    return out


def owners():
    """Asks Ohio's bridge list who maintains each bridge over the base plan. Code 01 is the state highway department (federal bridge item 21)."""
    import collections
    import json
    import urllib.parse
    import urllib.request
    raw = [r for r in csv.DictReader(open(os.path.join(HERE, "from_helper", "bridges_over.csv"), encoding="utf-8")) if r["passes_over"].startswith("I-71 main")]
    ids = [r["bridge_number"] for r in raw if c.stretch_at(float(r["i71_mile"]))[3]]
    got = {}
    for i in range(0, len(ids), 55):
        q = {"where": "SFN IN (" + ",".join(f"'{x}'" for x in ids[i:i + 55]) + ")", "outFields": "SFN,MAINT_RESP_CD", "returnGeometry": "false", "f": "json"}
        url = "https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0/query"
        for f in json.load(urllib.request.urlopen(url, data=urllib.parse.urlencode(q).encode(), timeout=90))["features"]:
            got[f["attributes"]["SFN"]] = f["attributes"]["MAINT_RESP_CD"]
    print(f"who maintains the {len(ids)} bridges over the base plan: {len(got)} found in the state's list, by code {dict(collections.Counter(got.values()))} (01 = the state)")


def save(rows, name):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    O, U = over(), under()
    save(O, "bridges_over_route.csv")
    save(U, "bridges_carrying_i71.csv")
    B = [r for r in O if r["base_plan"] == "yes"]
    K = [r for r in B if r["height_ft"] != ""]
    low = min(K, key=lambda r: r["height_ft"])
    print(f"{len(O)} bridges over I-71, {len(B)} of them over the base plan, {len(K)} with a height on record, {len(B) - len(K)} without: " + ", ".join(f"mile {r['i71_mile']} {r['bridge']}" for r in B if r["height_ft"] == ""))
    print(f"lowest on the base plan: {low['height_ft']} ft, {low['bridge']}, mile {low['i71_mile']}: {low['spare_in_new_car_slab']:.1f} in to spare after bounce and track error")
    print(f"under the base plan, too low with 6 in to spare: new car on slab {sum(r['spare_in_new_car_slab'] < 6 for r in K)}, new car on stone {sum(r['spare_in_new_car_stone'] < 6 for r in K)}, old 64 in car on slab {sum(r['spare_in_old_car_slab'] < 6 for r in K)}")
    print(f"short of Ohio's 21 ft: {sum(r['short_of_21_ft_law'] > 0 for r in K)} of {len(K)}, by up to {max(r['short_of_21_ft_law'] for r in K):.1f} ft; short of 23.3 ft: {sum(r['short_of_23_ft_rule'] > 0 for r in K)}, by up to {max(r['short_of_23_ft_rule'] for r in K):.1f} ft")
    print(f"legs in the middle: {sum(r['legs_in_middle'] in ('yes', 'likely') for r in B)} of {len(B)}")
    V = [r for r in U if r["base_plan"] == "yes"]
    print(f"I-71's own bridges on the base plan: {sum(r['kind'] == 'bridge' for r in V)} ({sum(r['length_ft'] for r in V if r['kind'] == 'bridge'):,} ft), pipes {sum(r['kind'] == 'pipe' for r in V)}")
    if "--owners" in sys.argv:
        owners()
    if "-v" in sys.argv:
        for r in sorted(K, key=lambda r: r["height_ft"])[:12]:
            print(r["i71_mile"], r["bridge"], r["height_ft"], r["spare_in_new_car_slab"], r["work"])
