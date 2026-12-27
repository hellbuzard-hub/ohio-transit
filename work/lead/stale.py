"""Looks for numbers we have dropped in everything the user sees. Run: python3 work/lead/stale.py"""
import glob, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OLD = {"31,445": "car, now 31,484", "31,616": "car, now 31,484", "30,841": "car, now 31,484", "33,215": "longer car, now 33,254", "114,700": "lock, now 112,400", "24,661": "wheel, now 24,671", "2.69 s": "lock time, now 2.64",
       "$24.8 billion": "bill, now 25.4", "$46.9 billion": "high bill, now 48.1", "$21.4 billion": "public part, now 22.0", "$265": "box, now 276", "$718": "box all in, now 741", "$59 a person": "now 60",
       "4,410": "break-even, now 4,626", "4,615": "break-even, now 4,626", "14,198": "whole line, now 14,890", "33% cheaper": "now 31", "49% cheaper": "now 47", "47 strips": "now 43", "8 grid connections": "now 10", "3,667 cars": "now 4,333", "2,200 a day": "gate, now 3,630", "3,450": "gate, now 3,630", "1,407 people": "now about 1,600",
       # wave 4: all money moved to the middle of the draws
       "$25 billion": "bill, now 28", "$22.0 billion": "public part, now 24.3", "$22 billion": "public part, now 24.3", "3,630": "gate, now 4,270", "6,250": "gate, now 7,520", "4,626": "break-even, now 5,420", "14,890": "whole line, now 17,630", "$427": "public money a box, now 464", "$60 a person": "now 66", "about 390 a day": "mill, now 456", "about 70 a day": "chips, now 84", "19,952": "now 21,900", "$716": "now 769", "38% of": "now 35",
       # December 25, 2026: the first line moved out of the middle of I-71 onto its own land, and the automated factories came in
       "$28.0 billion": "bill, now 27.0", "$28 billion": "bill, now 27.0", "$24.3 billion": "public part, now 23.2", "$7.1 billion": "first line, now 6.1", "5,420": "break-even, now 4,750", "7,520": "break-even with yards, now 6,590", "4,270": "gate, now 1,110", "17,630": "whole line, now 16,930", "$464": "public money a box, now 444", "$789": "Ohio's half, now 756",
       "3,650": "the list, now 4,522", "3,651": "the list, now 4,522", "$536 million": "must earn, now 477", "$328 million": "half of it, now 299", "4.5 to 10.9": "tax years, now 4.3 to 10.4", "4.4 to 10.6": "tax years, now 4.3 to 10.4", "4.4 to 10.7": "tax years, now 4.3 to 10.4", "160 of them": "no longer in the middle", "fifteen 3D": "now 26 models", "lowest import tax": "each kind now has its own tax",
       # the goods picked again after the audit: seven kinds, not the first list
       "$842": "mill, now 995", "8,972": "people, now 10,180", "8,970": "people, now 10,180", "12,224": "robots, now 12,900", "12,200": "robots, now 12,900", "$5.8 billion": "factories, now 6.9", "980 boxes": "now 746 a day", "840 boxes": "now 746 a day", "4,631": "the list, now 4,522", "4,630": "the list, now 4,522",
       "$332 million": "the list earns, now 298", "$57 million": "factories earn the line, now 23", "11 kinds": "now 7 of 35", "25 kinds": "now 35 priced", "237 megawatts": "now 263", "331 megawatts": "now 368", "810 megawatts": "to spare, now 549", "576": "to spare, now 549", "856,189": "steel, now 291,317", "toys": "failed the audit", "mattress": "failed the audit", "toilets": "failed the audit",
       "in the middle of I-71": "the line now has its own land; fine only where the old plan or the last 13 miles are meant", "2039": "opens, now 2040",
       # the drawn route and 45 power strips, not my sketch and 43
       "$27.4 billion": "bill, now 27.0", "$23.7 billion": "public part, now 23.2", "$6.5 billion": "first line, now 6.1", "$21.3 billion": "line itself, now 20.8", "5,020": "break-even, now 4,750", "6,960": "break-even with yards, now 6,590", "17,190": "whole line, now 16,930", "17,200": "whole line, now 16,930", "4,090": "gate if freight paid, now 3,960", "$452": "public money a box, now 444", "$453": "public money a box, now 444",
       "$769 million": "Ohio's half, now 756", "$770 million": "Ohio's half, now 756", "$299 million": "the list earns, now 298", "$501 million": "must earn, now 477", "$311 million": "half of it, now 299", "$203 million": "the gift, now 180", "43 strips": "now 45", "43 power strips": "now 45", "of 43": "strips, now 45", "17% if": "a sixth empty, now 16", "145 of": "own land, now 158.5 miles", "145 miles": "own land, now 158.5", "$259 million": "proving factories, now 276",
       # the last refresh: the final drawn route, homes round Columbus bought too, the loop's real account
       "$27.1 billion": "bill, now 27.0", "$23.3 billion": "public part, now 23.2", "$6.2 billion": "first line, now 6.1", "4,810": "break-even, now 4,750", "6,660": "break-even with yards, now 6,590", "16,990": "whole line, now 16,930", "$446": "public money a box, now 444", "$759 million": "Ohio's half, now 756", "$183 million": "the gift, now 180 on the first line and 1,207 on the whole line", "$1,212": "the gift, now 1,207",
       "$1,405": "U.S. steel, now 1,415", "1,405": "U.S. steel, now 1,415", "2,144": "sharpest curve, now 3,101 on the line; the test loop keeps 2,144", "now 22 models": "now 26", "22 models": "now 26", "in 2046": "whole line, now 2047", "about 7 years": "tax, now 6.5", "about 6 years": "tax, now 6.5", "58.3": "nose to nose, now 58.4",
       # the ninth audit, December 25: numbers left behind by the route move, the power sum, the fire distance
       "$741": "box all in, now 722", "$154 million": "side tracks on the first line, now 190", "$219 million": "fixes on the first line, now 255", "$618 million": "fixes on the whole line, now 654", "$609 million": "the two test factories' goods, now 483 at China's prices", "$14.7 billion": "the loop, now 16.1 with its power stations", "$187": "upkeep in a box, now 183", "$24.6 billion": "likeliest bill, 24.5",
       "3,053": "power on average, now 3,204", "4,047": "power at the peak, now 4,375", "megawatts to spare": "three reactors are now about even with the average", "two spare gas": "now six", "two stay as spares": "now six", "five spare gas": "now six, sized for the high guess", "five gas plants kept": "now six", "five stay as spares": "now six", "5 of the 8": "now 6", "coldest day on record": "say: the coldest day in our weather data", "old batteries would run flat": "on the new route they fall to 1.4% at 45 mph", "walled in": "fenced; walls only on the last 13 miles", "can't run before": "the reactor's date is a guess: will likely not run before",
       # the saving on the boxes' own trips, and the branches after the auditor's changes
       "it is 12%": "the countable saving, now 0 on the whole line and 24 on the first", "saving is 12%": "the same", "be 12% cheaper": "the same", "$12.4 billion": "branches, public money, now 12.8", "8,000 a day": "the branches pass at 10,000 a day now", "69 in 100": "branches pay, now 81", "$168 million": "the loop's upkeep, now 167", "4,750": "break-even with ports, now 4,760",
       # December 26, 2026: two branches took the loop's place
       "$27.0 billion": "bill, now 14.2",
       "$27 billion": "bill, now 14.2",
       "$24.5 billion": "likeliest bill, now 13.0",
       "$20.8 billion": "the line itself, now 9.1",
       "$33.9 billion": "45% over, now 17.2",
       "$46.2 billion": "doubled, now 22.7",
       "$35.6 billion": "45% over on everything, now 18.8",
       '$756 million': "Ohio's half, now 343",
       "$63 a person": "now 29",
       "$444": "public money a box, now 198",
       "$722": "box all in, now 472",
       "$276": "box, now 273",
       "$361": "box with swap yards, now 388",
       "$523": "truck, now 530",
       "$162": "saved a box, now 142",
       "16,930": "whole line, now 7,910",
       "24,090": "whole line with swap yards, now 13,630",
       "31% cheaper": "now 27",
       "47% cheaper": "now 49",
       "4,522": "the list, now 3,970",
       "4,520": "the list, now 3,970",
       "3,620": "stands, now 3,530",
       '$249 million': "whole line's upkeep, now 121",
       "$374 million": "the whole line earns, now 314",
       "$298 million": "the list on the first line, now 295",
       "$1,208": "the gift, now 397",
       "$1.2 billion": "the gift, now 0.4 (a tax office number too)",
       "4.3 to 10.4": "tax years, now 1.9 to 4.7",
       "2,304": "test days, now 3,744",
       "ne box in ten": "out of the rush, now one in six",
       "ne container in ten": "out of the rush, now one in six",
       "121.7": "road miles, now 123.7",
       "80.6 megawatts": "coldest day on the first line, now 124",
       "139.9": "its peak, now 214",
       "5.5 cars": "a string, now 6.4",
       "5,571": "builders, now 4,690 at most",
       "$12.8 billion": "branches, public money, now 10.5",
       "81 of 100": "branches pay, now 90",
       "163.5": "branches, now 110.5 miles",
       "164 miles": "branches, now 110.5",
       # the eleventh audit: freight counted on the track of the branches, the date by the plan's own rule
       "3,090": "in sight, now 2,150", "3,100": "in sight, now 2,150", "157 people": "unfenced, now 129", "537 million": "car miles, now 521", "$471": "driverless truck today, now 478", "$358": "driverless truck later, now 364", "that is a tie": "ours is $24 dearer", "one in five of the trucks": "now one in three", "wouldn't fit": "it would take 54% of the room", "26% or less": "now below 31%",
       "Thirteen of the twenty": "now ten", "track at both ends now": "say: go between two towns with a port of ours", "2043": "all five cities, now 2048 by the rule", "2047": "the loop's date", "4 miles south": "Whirlpool, now 2.6 miles from the branch",
       # the first line ends at Cleveland's yard, the last 7.6 miles come with the branch to Toledo
       "$6.1 billion": "first line, now 5.9", "4,760": "break-even with ports, now 4,560", "6,590": "break-even with yards, now 6,430", "7,910": "whole line, now 7,960", "$142": "saved a box, now 135", "$273": "box, now 274", "$388": "box with swap yards, now 395", "$472": "box all in, now 474", "27% cheaper": "now 26", "27% less": "now 26", "110 miles": "branches, now 118", "110.5": "branches, now 118.1; fine for the measured part", "90 of 100": "branches pay, now 94", "40 of the 227": "fire near the highway, now 32 of 220", "last 13 miles": "say: about 13 miles near Cleveland, on both sides of the yard", "1,110": "gate, now 1,090", "820 boxes": "gate, now 790", "337.5": "drawn: 337.8", "1,312": "the ramp's sharpest bend, now 1,361 ft"}
# places where an old number is right: the old plan set beside the new one, the last 13 miles, Amazon's own list of goods, years that belong to something else
FINE = {"in the middle of I-71": r"Left: on its own land|a longer list, 4,621 boxes a day|the old plan|last 13|last miles|except the last|needed 7,234|keep the gaps they use|not its middle|interstates we cross|The last 6 miles run|Near Cleveland, in|7\.6 miles in the middle|take no homes|stay in the middle|Bend the line", "6,660": r"1,910 6,660", "$168 million": r"once the branches feed it", "110.5": r"They come to 110\.5", "110 miles": r"110 miles up the line", "mattress": r"own.brand|own brands", "$7.1 billion": r"the plan now", "5,420": r"5,420 4,7\d0|needed 7,234|1,380 5,420", "6,960": r"20% \$418", "4,750": r"raise the 4,350", "7,520": r"The middle of all draws", "3,650": r"[Ww]ithout the automated factories", "980 boxes": r"Pays at about 980", "2,144": r"test loop|half circles", "in 2046": r"10 million tons", "$1,405": r"was", "2039 ": r".", "2039": r"\"year\":2039|\"low\":2039|\"ready_fast\":2039|2039 to 20\d\d|2039 20\d\d to 20\d\d|Whole line, 10,000 a day 2039|whole line in 2039", "$276": r"\$276 million", "$523": r"Nothing \$523", "4,522": r"falls from 4,522", "4,520": r"Morrow County", "$1.2 billion": r"[Tt]ax office expected", "4.3 to 10.4": r"Years of the megalopolis tax 6.5", "164 miles": r"first guessed 164", "163.5": r"first guessed", "3,100": r"With the loop we had counted|from the time of the loop|Without the automated factories", "$471": r"10% \$471", "2043": r"\"high\":2043|\"low\":2043|\"brsooner\":2043|2043 to 20\d\d|\(20\d\d to 2043\)|could be 2043|could open in 2043|We had said 2043|2047 2043|line in 2043|2043\)|20\d\d to 2043", "2047": r"\"loopopen\":2047|2047 2043|\"high\":2047|\"low\":2047|2047 to 20\d\d|to 2047"}
def words(p):
    t = open(p, encoding="utf-8").read(); return re.sub(r"<[^>]+>", " ", t) if p.endswith(".html") else t
bad = 0; files = [f for pat in ("web/*.html", "web/*.js", "web/data/facts.js", "web/data/china.js", "web/mega.json", "deliver/*.md", "deliver/*.html", "work/lead/public_readme.md", "work/lead/report/report.html", "work/lead/report/pitch.html") for f in glob.glob(os.path.join(ROOT, pat))]
for f in files:
    t = words(f)
    for k, why in OLD.items():
        for m in re.finditer(r"(?<![\d,])" + re.escape(k) + r"(?!\d)", t):
            if k in FINE and re.search(FINE[k], " ".join(t[max(0, m.start() - 110):m.end() + 90].split())): continue
            bad += 1; print(os.path.relpath(f, ROOT), "|", k, "|", why, "|", " ".join(t[max(0, m.start() - 60):m.end() + 40].split()))
print(f"{len(files)} files looked at, {bad} old numbers left"); sys.exit(bool(bad))
