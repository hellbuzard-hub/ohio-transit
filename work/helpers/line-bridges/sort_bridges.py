"""Step 1 of the table: which of the bridge records near I-71 pass OVER its main lanes?

Two tests, then a short list of hand rulings (RULED below) for the ones the tests can't settle:
  text test  - the record's "feature crossed" names I-71 (or I-70 on the shared stretch in downtown Columbus)
  shape test - the bridge is long enough, and close enough, to reach across the northbound line, the southbound line, or both
Run: python3 sort_bridges.py            prints the counts and the ones that needed a ruling
"""
import json, os, re
from lines71 import load, nearest, DATA

I71 = re.compile(r"(?<![1-9])0?71(?!\d)")
I70 = re.compile(r"(?<![1-9])0?70(?!\d)")
REACH = 40          # ft of slack on half the bridge length: the map point is not always dead centre. guess

def measure(rows, L):
    for x in rows:
        lon, lat = x.get("_lon") or x["LONGITUDE_DD"], x.get("_lat") or x["LATITUDE_DD"]
        dc, mc, ac = nearest(L["C"], lon, lat); dn, mn, an = nearest(L["N"], lon, lat)
        x["_dc"], x["_dn"] = dc, dn
        x["_mile"] = mc if dc <= dn + 300 else mn
        x["_road"] = nearest(L["C"], lon, lat)[2] if mc is not None else an
        x["_shared"] = 106.475 <= (x["_mile"] or 0) <= 107.752
        half = (x["OVRL_STR_LEN"] or 0) / 2 + REACH
        x["_nb"], x["_sb"] = dc <= half, dn <= half
    return rows

def first_pass(x):
    """Returns (verdict, crosses, why). verdict: over / ramp / own / no / ask. crosses: both roads / ''."""
    feat, top, nlf, rec = x["INVENT_FEAT"] or "", x["STR_LOC_CARRIED"] or "", x["NLFID"] or "", x["INVENT_ON_UND_CD"]
    on_main = nlf[4:11] == "IR00071" or (x["_shared"] and nlf[4:11] == "IR00070")
    names = bool(I71.search(feat)) or (x["_shared"] and bool(I70.search(feat)))
    top_is_main = bool(I71.search(top)) or bool(I70.search(top) and x["_shared"])
    is_ramp = nlf[4:6] == "RA" or bool(re.search(r"RAMP|RMP|\bRP\b|\bLANE\b", top, re.I))
    ramp_under = bool(re.search(r"RAMP|RMP|\bRP\b|C/D", feat, re.I))
    L = x["OVRL_STR_LEN"] or 0
    far = max(x["_dc"], x["_dn"]); half_both = x["_nb"] and x["_sb"]
    if on_main and rec in ("2", "A", "B"):
        if far <= L + REACH: return "over", "both roads", "ODOT files it as a bridge over I-71 (record type %s)" % rec
        return "ask", "", "filed as over I-71 but the map point is too far off"
    if on_main and (top_is_main or not names): return "own", "", "I-71's own bridge"
    if names and half_both and not (ramp_under and is_ramp): return "over", "both roads", "names I-71; its middle is within half its length of both roads"
    if names and not is_ramp and not ramp_under and far <= L + REACH: return "over", "both roads", "names I-71; a through road, and long enough to reach both roads"
    if names: return "ask", "", "names I-71, but a ramp is involved or the map point is far off"
    if half_both and x["TYPE_SERV2_CD"] in ("1", "4", "6", "8") and (x["LANES_UND"] or 0) >= 3:
        return "ask", "", "does not name I-71 but sits across both roads with %s lanes under" % x["LANES_UND"]
    return "no", "", "does not name I-71 and does not reach across it"

if __name__ == "__main__":
    L = load()
    rows = measure(json.load(open(os.path.join(DATA, "odot_near.json"))), L)
    rows.sort(key=lambda x: x["_mile"] or 0)
    import collections
    c = collections.Counter()
    for x in rows:
        v, why = first_pass(x); c[(v, why)] += 1
        if v == "ask":
            print("%7.2f|%s|%s|on:%s|und:%s|loc:%s|%s|s%s/%s|l%s/%s|sp%s+%s|L%s|vc%s|d%d/%d|%s" % (x["_mile"], x["SFN"], x["INVENT_ON_UND_CD"], x["STR_LOC_CARRIED"], x["INVENT_FEAT"], x["STR_LOC"], x["NLFID"], x["TYPE_SERV1_CD"], x["TYPE_SERV2_CD"], x["LANES_ON"], x["LANES_UND"], x["MAIN_SPANS"], x["APPRH_SPANS"], x["OVRL_STR_LEN"], x["MINVRT_UNDCLR_C"], x["_dc"], x["_dn"], why[:28]))
    for k, v in sorted(c.items()): print(v, k)
