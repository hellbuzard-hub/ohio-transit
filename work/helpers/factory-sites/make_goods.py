"""What Ohio buys from other countries that these sites could make.

Run: python3 make_goods.py           uses the copy of the tables saved in raw/clevfed_tables.txt
     python3 make_goods.py fetch     reads the page again first (needs the internet)
Writes goods.csv. Every dollar figure is read from the page by this script, none is typed in.
Source: Federal Reserve Bank of Cleveland, "Ohio's International Trade Relationships", November 28, 2025,
        tables A1 (imports) and A2 (exports), 2024, from U.S. Census trade data.
"""
import csv, html, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://www.clevelandfed.org/publications/cleveland-fed-district-data-brief/2025/cfddb-20251128-ohios-international-trade-relationships"
SAVED = os.path.join(HERE, "raw", "clevfed_tables.txt")

if "fetch" in sys.argv:
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (research-client)"})
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    t = re.sub(r"</t[dh]>", " | ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub(r"\s+", " ", t)
    a, b = t.find("Overview: Ohio"), t.find("Suggested Citation")
    with open(SAVED, "w", encoding="utf-8") as h:
        h.write(t[a:b if b > 0 else None])
text = open(SAVED, encoding="utf-8").read()


def table(title):
    """Reads one appendix table into {(group, line): billions of dollars}."""
    part = text[text.find(title):]
    part = part[:part.find("Source: Census Bureau")]
    cells = [c.strip() for c in part.split("|")][3:]          # skip the three header cells
    out, group = {}, ""
    for i in range(0, len(cells) - 2, 3):
        g, name, val = cells[i:i + 3]
        group = g or group
        out[(group, name)] = float(val)
    return out


imports, exports = table("Table A1."), table("Table A2.")
four = re.search(r"these four categories accounted for \$([\d.]+) billion worth of Ohio.s imports, equal to almost half \(([\d.]+) percent\)", text)
total_imports = float(four.group(1)) / (float(four.group(2)) / 100)

# good, table group, table line, fits in a box (my judgment), which of the 20 sites could make it (my judgment)
PICKS = [
    ("Medicines", "Chemicals", "Pharmaceuticals and Medicines", "yes, but light: few boxes for the dollars", "mason-farm braun-farm"),
    ("Motor vehicle parts", "Transportation Equipment", "Motor Vehicle Parts", "yes, heavy: the line's best case", "jeff-m2c2 jeff-outlets lodi-cp71 seville-greenwich"),
    ("General machinery such as pumps, valves, bearings and compressors", "Machinery, Except Electrical", "Other General Purpose Machinery", "yes, heavy", "mtsterling-84 marengo-140 mansfield-173 wilm-73"),
    ("Heating, cooling and refrigeration equipment", "Machinery, Except Electrical", "Heating, Ventilation, Air-Conditioning, and Commercial Refrigeration Equipment", "yes, bulky", "rathmell kingsview ashland-186"),
    ("Metalworking machines: machine tools, dies and molds", "Machinery, Except Electrical", "Metalworking Machinery", "yes, heavy", "n-royalton mtgilead-151"),
    ("Industrial machinery (I believe this group covers chip-making tools: guess)", "Machinery, Except Electrical", "Industrial Machinery", "yes; the biggest tools need special loads", "sunbury-blayney lebanon-cc"),
    ("Farm, construction and mining machinery", "Machinery, Except Electrical", "Agriculture, Construction, and Machinery", "parts yes; finished machines are too big for a box", "wilm-nelson cin-river cle-valley"),
    ("Basic chemicals", "Chemicals", "Basic Chemicals", "mostly no: liquids and bulk, which we do not count", ""),
    ("Oil and gas", "Oil and Gas", "Total", "no: pipeline freight", ""),
]
rows = []
for good, group, line, fits, sites in PICKS:
    imp = imports[(group, line)]
    exp = exports.get((group, line))
    rows.append({"good": good, "ohio_imports_2024_usd_billion": imp,
                 "ohio_exports_2024_usd_billion": "" if exp is None else exp,
                 "imports_minus_exports_usd_billion": "" if exp is None else round(imp - exp, 2),
                 "share_of_all_ohio_imports_pct": round(100 * imp / total_imports, 1),
                 "fits_in_a_box": fits + " (guess)", "sites_that_could_make_it": sites + (" (guess)" if sites else ""),
                 "table_line": f"{group}: {line}", "source": URL})
with open(os.path.join(HERE, "goods.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
fit = [r for r in rows if r["fits_in_a_box"].startswith(("yes", "parts"))]
print(f"All Ohio imports in 2024: about ${total_imports:.1f} billion ({four.group(1)} billion is {four.group(2)}% of it)")
for r in rows:
    print(f"  {r['good'][:62]:62} in ${r['ohio_imports_2024_usd_billion']:5.2f} bn  out ${r['ohio_exports_2024_usd_billion'] or '  n/a':>5} bn  gap {r['imports_minus_exports_usd_billion'] or 'n/a':>5}")
print(f"PROOF goods: {len(fit)} goods that fit a box, imports ${sum(r['ohio_imports_2024_usd_billion'] for r in fit):.2f} billion a year, "
      f"imports minus exports ${sum(r['imports_minus_exports_usd_billion'] for r in fit):.2f} billion a year")
