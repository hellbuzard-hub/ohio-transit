"""If Ohio made at home what it now buys from other countries, how many boxes a day would that be?

Run: python3 work/factory-planner/new_plants.py        (no internet needed, about 1 second)
Dollars: Ohio's imports and exports in 2024, Federal Reserve Bank of Cleveland, copied by the factory-sites helper into
  work/helpers/factory-sites/goods.csv
  https://www.clevelandfed.org/publications/cleveland-fed-district-data-brief/2025/cfddb-20251128-ohios-international-trade-relationships
Dollars a ton: the 2002 freight survey for Ohio, truck rows, in data/cfs2002_ohio_lines.txt (link at the top of boxable.py)
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = 300
PRICES_SINCE_2002 = (1.9, 1.5, 1.2)     # guess: how much dearer a ton of the same goods is in 2024. Dearer means fewer tons.
TONS_A_BOX = (22, 18, 14)               # guess
# import group (first words in goods.csv) -> the survey's kind of goods
GROUPS = {"Motor vehicle parts": "36", "General machinery": "34", "Heating, cooling": "34", "Metalworking machines": "34",
          "Industrial machinery": "34", "Farm, construction": "34"}


def dollars_a_ton():
    out, code = {}, None
    for l in open(os.path.join(HERE, "data", "cfs2002_ohio_lines.txt"), encoding="utf-8"):
        head = re.match(r"^SCTG (\d\d)", l)
        if head:
            code = head.group(1)
        m = re.match(r"^Truck3 (\d[\d ]*) [\d.]+ (\d[\d ]*) [\d.]+ ", l)
        if m and code:
            value, tons = (int(x.replace(" ", "")) for x in m.groups())
            out[code] = value * 1e6 / (tons * 1e3)
    return out


def main():
    per_ton = dollars_a_ton()
    print(f"  dollars a ton in 2002: vehicles and parts ${per_ton['36']:,.0f}, machinery ${per_ton['34']:,.0f}")
    all_in, gap_in = [0, 0, 0], [0, 0, 0]
    for r in csv.DictReader(open(os.path.join(HERE, "..", "helpers", "factory-sites", "goods.csv"), encoding="utf-8")):
        code = next((c for k, c in GROUPS.items() if r["good"].startswith(k)), None)
        if not code:
            continue
        buys, sells = float(r["ohio_imports_2024_usd_billion"]), float(r["ohio_exports_2024_usd_billion"])
        boxes = lambda usd: [usd * 1e9 / (per_ton[code] * p) / t / DAYS for p, t in zip(PRICES_SINCE_2002, TONS_A_BOX)]
        a, g = boxes(buys), boxes(buys - sells)
        all_in, gap_in = [x + y for x, y in zip(all_in, a)], [x + y for x, y in zip(gap_in, g)]
        print(f"  {r['good'][:46]:46s} buys ${buys:.2f} billion, sells ${sells:.2f} billion: {a[1]:4.0f} boxes a day if all made here, {g[1]:3.0f} for the gap")
    print(f"PROOF making here everything Ohio imports in these six groups is about {all_in[1]:.0f} boxes a day of finished goods "
          f"({all_in[0]:.0f} to {all_in[2]:.0f}), to every buyer, on or off the line. Closing just the trade gap is about {gap_in[1]:.0f} "
          f"({gap_in[0]:.0f} to {gap_in[2]:.0f}). Prices and tons a box are guesses")


if __name__ == "__main__":
    main()
