"""Checks own_land_and_factories.md and prints the new wording for the two draft comments. Run: python3 check_own_land.py   (after own_land_sums.py and taxes.py)
1 every link points to a page saved in sources/  2 the words I lean on are really on those pages  3 the numbers match the two scripts  4 each old sentence is in the drafts exactly once"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "sources"); ROOT = os.path.dirname(os.path.dirname(H)); rd = lambda *p: open(os.path.join(*p), encoding="utf-8", errors="replace").read()
flat = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t))).replace("“", '"').replace("”", '"').replace("’", "'"))
MD = rd(H, "own_land_and_factories.md"); ok = lambda good, what: print(("PASS  " if good else "MISS  ") + what)

# 1 links
SAVED = [("356/1", "case_356us1.html"), ("2026-09-24-Packet", "ordc09.txt"), ("hnlcpa", "coatc.html"), ("bricker", "bricker_eminent.html"), ("wto.org", "wto_scm.html"), ("2018-15090", "tax_lines_by_code.json"), ("ustr.gov", "tax_lines_by_code.json"), ("2026-15181", "fr_2026-15181.html"),
         ("2026-24549", "fr_2026-24549.html"), ("2026-00327", "fr_2026-00327.html"), ("2025-04764", "fr_2025-04764_paper_plates_ad.txt"), ("Annex-I-B", "metal_list_june2026.txt"), ("mlex", "mlex_301.html"), ("uscode/text/15/13", "usc_15_13.html")]
def saved(u):
    for k, f in SAVED:
        if k in u: return f
    for pat, f in ((r"revised-code/section-([\d.]+)", "orc_%s.html"), (r"revised-code/(chapter-\d+)", "orc_%s.html"), (r"constitution/section-([\w.]+)", "const_%s.html"), (r"uscode/text/49/(\w+)", "usc49_%s.html"), (r"cfr/text/49/([\d.]+)", "cfr49_%s.html"), (r"cfr/text/29/([\d.]+)", "cfr_29_%s.html")):
        m = re.search(pat, u)
        if m: return f % m.group(1).replace("-", "")
links = set(re.findall(r"\]\((https?://[^)\s]+)\)", MD)); bad = [u for u in links if not saved(u) or not os.path.exists(os.path.join(S, saved(u)))]; ok(not bad, f"links whose page is saved in sources/: {len(links) - len(bad)} of {len(links)} {bad or ''}")

# 2 words on the pages
Q = [("orc_4981.06.html", "with the approval of the director of transportation, may appropriate real property"), ("orc_4981.02.html", "affirmative vote of six members"), ("orc_chapter163.html", "the governor has the veto authority"), ("orc_chapter163.html", "conveyance to a private commercial enterprise, economic development"),
     ("orc_chapter163.html", "not to exceed twenty-five thousand dollars"), ("orc_chapter163.html", "shall offer to acquire that remnant"), ("orc_chapter163.html", "carrying out any state highway project"), ("orc_chapter929.html", "more than ten acres or ten per cent of an individual property"), ("orc_chapter929.html", "shall not be taken for sixty days"),
     ("orc_chapter929.html", "commercial or industrial facilities"), ("orc_4955.27.html", "fifteen or more acres of land in one body"), ("orc_chapter4955.html", "right of way"), ("orc_chapter4959.html", "make and keep open ditches or drains along such roadbed"), ("const_1.19.html", "secured by a deposit of money"), ("cfr49_1105.6.html", "normally be prepared for rail construction proposals"),
     ("bricker_eminent.html", "well over a year"), ("const_8.13.html", "moneys raised by taxation shall not be obligated or pledged"), ("const_8.4.html", "stockholder"), ("orc_4582.31.html", "receipt of bids"), ("case_356us1.html", "all commodities produced or manufactured on the land"), ("usc49_10709.html", "specified services under specified rates and conditions"),
     ("ordc09.txt", "carloads commitment of 25"), ("ordc09.txt", "1074 carloads"), ("coatc.html", "state-owned rail line"), ("usc_15_13.html", "of like grade and quality"), ("cfr_29_778.104.html", "averaging of hours over 2 or more weeks"), ("cfr_29_778.105.html", "may begin on any day and at any hour of the day"), ("usc49_21105.html", "9 hours"), ("orc_4111.03.html", "forty hours"),
     ("fr_2026-15181.html", "12:01 a.m. eastern time on July 24, 2026"), ("hts_extra_tax_lines.json", "9903.05.31"), ("fr_2026-00327.html", "25 percent to 30 percent"), ("metal_list_june2026.txt", "A 25% ad valorem Section 232 tariff shall apply to the full value"), ("mlex_301.html", "skeptical"), ("fr_2025-04764_paper_plates_ad.txt", "267.63")]
miss = [(f, w) for f, w in Q if w.lower() not in flat(rd(S, f)).lower()]; ok(not miss, f"words found on the saved pages: {len(Q) - len(miss)} of {len(Q)} {miss or ''}")

# 3 numbers
O, T = json.load(open(os.path.join(H, "own_land_sums.json"), encoding="utf-8")), json.load(open(os.path.join(H, "taxes.json"), encoding="utf-8")); G = T["goods"]; r = lambda z, d=0: [f"{v:.{d}f}" for v in z]; yr = lambda k: "{1} ({0} to {2})".format(*O["leave"][k][0])
part = lambda g, w: next(p["added_pct"] for p in G[g]["parts"] if w in p["what"]); br, net, one = r(O["farm_cross"]["bridges_musd"]), r(O["farm_cross"]["net_musd"]), r(O["farm_bridge_musd"], 1); lk = lambda t: T["taxes"][t]["sure_2030_pct"][1]
want = [f"About {round(O['tracts'][1], -2):.0f} landowners ({round(O['tracts'][0], -1):.0f} to {round(O['tracts'][2], -1):.0f}, guess)", f"{O['acres_a_mile']:.0f} acres a mile", f"${one[1]} million ({one[0]} to {one[2]})", f"${br[1]} million ({br[0]} to {br[2]})", f"${net[1]} million ({net[0]} to {net[2]})", f"| {yr('before')} | {yr('own_part')} |",
        f"{.5 * O['overtime']['Monday'] / 84:.1%} more pay", f"{.5 * O['overtime']['Saturday'] / 84:.1%}", f"${O['bad_day_musd']:.0f} million a year", "$1,405 a ton", f"old taxes {lk('old25')}%, metal {lk('metal')}%, wood {lk('wood')}%, July's {lk('july')}%", f"all {len(G)} kinds"]
no = [w for w in want if w not in MD]; ok(not no and abs(O["steel_gap"] - 405) < 40, f"numbers that match the scripts: {len(want) - len(no)} of {len(want)} {no or ''}; steel is ${1405 - O['steel_gap']:.0f} a ton at the park (the page says about $1,000)")
R = {37.5: [("Beds, tables and shelves", "most beds"), ("Chairs and sofas", "most chairs"), ("Vinyl floors", "vinyl"), ("Car and safety glass", "safety"), ("Paper goods", "toilet paper"), ("Plastic housewares and tubs", "tubs")], 20: [("Plastic housewares and tubs", "household"), ("Fitness and sports gear", "exercise"), ("Paper goods", "paper diapers"), ("Mattresses and bedding", "pillows")],
     12.5: [("Toys", "toys"), ("Toilets and sinks", "porcelain"), ("Mattresses and bedding", "quilts"), ("Small kitchen appliances", "toasters")], 50: [("Chairs and sofas", "wood-framed"), ("Beds, tables and shelves", "steel racks"), ("Stoves and grills", "gas stoves"), ("Fridges and freezers", "home fridges"), ("Trailers and carts", "trailer parts")]}
wrong = [(g, w) for k, z in R.items() for g, w in z if part(g, w) != k]; ok(not wrong, f"rates in the page's table that match taxes.json: {sum(map(len, R.values())) - len(wrong)} of {sum(map(len, R.values()))} {wrong or ''}")
words = len(re.findall(r"\S*\w\S*", re.sub(r"\]\(https?://[^)\s]*\)", "]", MD))); ok(words <= 1200, f"length: {words} words, two pages")

# 4 the draft comments
MAY = "https://dam.assets.ohio.gov/image/upload/q_auto/v1778264846/rail.ohio.gov/meetings/2026-05-19-Packet.pdf"; MERGER = "https://www.govinfo.gov/content/pkg/FR-2026-12-14/html/2026-25371.htm"; NOBODY = "No railroad, company or agency has agreed to any part of it."
NEW = [("stb", "1", "[I am working on a personal idea for a state-owned freight line in Ohio. I have no money in either railroad.]", f"[I am working on a personal idea for a new state-owned freight line in Ohio. Most of it would run on its own land beside I-71, with new factories along it. {NOBODY} I have no money in either railroad.]"),
       ("stb", "5", "It reaches Springfield, and the state-owned line reaches Columbus.", "It reaches Springfield, and the Panhandle Line, which the state owns today, reaches Columbus."),
       ("stb", "5", "Rights in both directions would let freight pass between the state-owned line and western Ohio without depending on the merged company to carry it.", "Rights in both directions would let freight pass between the Panhandle Line and western Ohio without depending on the merged company to carry it."),
       ("stb", "7", "I have no traffic forecast of my own.", "I have no traffic forecast of my own for these 46.3 miles."),
       ("fra", "1", "[I am working on a personal idea for self-driving container cars on a state-owned line in Ohio. I have no money in the railroads or in Parallel Systems.]", f"[I am working on a personal idea for self-driving container cars on a new state-owned line in Ohio. Most of it would run on its own fenced land beside I-71. {NOBODY} I have no money in the railroads or in Parallel Systems.]"),
       ("fra", "3", f"A sister railroad of theirs runs the freight line that the State of Ohio owns ([merger notice]({MERGER})).", f"A sister railroad of theirs runs the Panhandle Line, a freight line the State of Ohio owns today ([merger notice]({MERGER}), [state packet]({MAY})).")]
plain = lambda t: re.sub(r"\s+([.,;:)])", r"\1", re.sub(r"([(\[])\s+", r"\1", flat(re.sub(r"\[([^\]]*)\]\(https?://[^)]*\)", r"\1", t)).replace("**", ""))); bad = []
for f, item, old, new in NEW:
    for name, t in ((f"deliver/comment_{f}.md", rd(ROOT, "deliver", f"comment_{f}.md")), (f"work/lead/report/comment_{f}.html", rd(ROOT, "work", "lead", "report", f"comment_{f}.html"))):
        n = plain(t).count(plain(old))
        if n != 1: bad.append((name, item, n))
ok(not bad, f"old sentences found exactly once in the drafts, as text and as page: {2 * len(NEW) - len(bad)} of {2 * len(NEW)} {bad or ''}")
hits = {f: re.findall(r"(?i)\b(?:I-71|highway|median|interstate land|farmland|factor(?:y|ies))\b", plain(rd(ROOT, "deliver", f"comment_{f}.md"))) for f in ("stb", "fra")}; ok(not any(hits.values()), f"words about the highway, farmland or factories in the drafts: {hits}")
print("\nNEW WORDING FOR THE TWO DRAFTS (they are for the owner to read; nobody sends them)")
for f, item, old, new in NEW: print(f"\n{f.upper()} draft, point {item}\n  old: {old}\n  new: {new}")
