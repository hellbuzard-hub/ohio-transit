"""Auditor, read9. Pulls every sentence with a number out of the report, the pitch and the readme, sorts them by subject, and shows where one subject carries more than one number.
Reads read9_report.txt and read9_pitch.txt (made by read9_text.py) and work/lead/public_readme.md. Changes nothing.
Run: python3 work/auditor/read9_numbers.py          all subjects
     python3 work/auditor/read9_numbers.py loop     only subjects with that word in the name, with the sentences"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..")
FILES = {"report": os.path.join(H, "read9_report.txt"), "pitch": os.path.join(H, "read9_pitch.txt"), "readme": os.path.join(W, "lead", "public_readme.md")}
S = []                                                                       # (file, line, chapter, sentence, first row of its table)
for name, path in FILES.items():
    ch, head = "0", ""
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        m = re.match(r"\[id=ch(\d+)\]", line)
        if m: ch = m[1]
        line = line.strip().removeprefix("svg: ")
        if line.startswith("|"): head = head or line; parts = [line]          # a table row stays whole, and its table's first row helps to tell what it is about
        else: head = ""; parts = re.split(r"(?<=[a-z)%\]])[.?!]\s+(?=[A-Z])", re.sub(r"(\$\d+M)(?=[\d,]+ a day)", r"\1 ", line))
        S += [(name, i, ch, p, head) for p in parts if re.search(r"\d", p)]
print(f"{len(S)} sentences, table rows and labels with a number: " + ", ".join(f"{sum(s[0] == n for s in S)} in the {n}" for n in FILES))
# subject: (words that must all be there, the number to pull out, what we expect: one value or a short reason why there are more)
Q = {
 "first line, miles": (r"first line|first piece|First:", r"\b(2[12]\d) miles", "227; 212 is the land to buy"),
 "loop, miles": (r"[Ll]oop|New line after", r"\b(4[46]\d) miles", "443 and 468 are both used for the loop"),
 "first line, price, $ billion": (r"first line|first piece|first 227|Price, ready|Own land|costs about \$6", r"\$([67]\.\d) billion", "6.1; 7.1 is the old plan"),
 "whole line, price, $ billion": (r"whole line|bill|five cities|everything", r"\$(2[4-8]\.\d) billion", "27.0 middle; 24.5 or 24.6 at the likeliest prices"),
 "public part, $ billion": (r"[Pp]ublic", r"\$(23\.\d|12\.\d) billion", "23.2 with the loop, 12.8 with the branches"),
 "boxes pay for everything, $ a box": (r"box", r"\$(7[0-9]{2})\b(?! million)", "741 printed; the newest sum says 722"),
 "freight we count, boxes a day": (r"[Bb]ox|containers|freight|list|count", r"\b(4,[45]\d\d)\b", "4,522 or 4,520; 4,427 is the second way of counting"),
 "first line alone, boxes a day": (r"first line|[Ff]irst line|on the first|every project", r"\b(3,3\d\d)\b", "3,326"),
 "first line's freight earns, $ million a year": (r"earns|earn|list|Earns|every", r"\$?\b(255|298|402|370|174)\b(?= million|M| \(| \|)", "255 before the loop, 298 after it, 370 for average boxes"),
 "times the first line's upkeep": (r"upkeep|keep", r"\b(3\.\d|three|2\.0) times", "3.1 before the loop, 3.7 after it"),
 "loop brings in, $ million a year": (r"[Ll]oop", r"\$?\b(119|113)\b", "119 by one count, 113 by the other"),
 "loop short, $ million a year": (r"[Ll]oop|new part", r"(?:\$|−)(49|54)\b(?= million| \()", "49 by one count, 54 by the other"),
 "loop pays its way, draws in 100": (r"[Ll]oop|new part|pays its own", r"\b(10|7)%|does in (7)|the loop in (7)", "10 by one count, 7 by the other"),
 "loop to build, $ billion more": (r"[Ll]oop|branches", r"\$(14\.7|16\.\d|5\.6|10\.\d) billion", "14.7 leaves out power stations; 5.6 holds them"),
 "upkeep only, boxes a day": (r"upkeep|keep", r"\b(820|1,110|585)\b", "820 with ports, 1,110 with swap yards"),
 "pays the first line back, boxes a day": (r"back|need|pay", r"\b(4,750|6,590|5,420|4,086|3,960)\b", "4,750 ports, 6,590 swap yards"),
 "factory boxes a day": (r".", r"\b(746|870)\b", "746 on 350 days, 870 on 300"),
 "factories": (r"factor", r"\b(24|22\.5|22)\b(?= (?:of them|factories|automated|full|would))", "24 buildings, 22.5 full size"),
 "upkeep in each box, $": (r"upkeep|count it would be", r"\$(83|183|184|187)\b", "83 at 10,000; 184 at 4,520; 187 at 4,427"),
 "saving at the freight we count, %": (r"saves?|cheaper|own trips", r"\b(12|15|19|24|44)%", "24 first line, 0 whole line, 19 with ports; 12 is told as old"),
 "miles of the line next to I-71 in a fire": (r"fire|burn|it would close", r"\b(13|40|24|26) miles", "13 told; 40 in the route engineer's own count"),
 "first piece, miles": (r"Jeffersonville|first piece|Pipe", r"\b(94|7[0-9]) miles", "94 told; 73 on the drawn route, 74 for the pipe"),
 "side tracks, $ million": (r"side tracks|spur|Rescue", r"\$(1[59]\d) million", "154 is for 23 of them; 29 cost 190"),
 "spare under the lowest bridge, in": (r"to spare|bridge there|[Uu]nder the lowest", r"\b(14\.9|27\.3|27|30|6) in\b", "27.3 with bounce, 30 without; 14.9 is the old route"),
 "first reactor": (r"first reactor|first of four reactors|2039 to 2043", r"\b(20(?:39|41|43))\b", "not before 2041 in words, 2039 to 2043 in the table"),
 "first line opens": (r"opens|open", r"\b(203[4-9]|204[0-6])\b", "2040 (2037 to 2045)"),
 "whole line opens": (r"whole line|five cities|All five", r"\b(20[45]\d)\b", "2047; the fast case is 2041 in one place, 2042 in another"),
 "test cars": (r"test cars run", r"\b(20[23]\d)\b", "2030 in the table, 2029 in the picture"),
 "tax, years": (r"tax|Tax", r"\b(\d\.\d) years", "6.5; 3.6 with the branches; 1.7 for the first line"),
 "power needed, megawatts": (r"megawatts|MW|power", r"\b(3,0\d\d)\b", "3,053"),
 "people in the factories": (r"people|People|crews", r"\b(10,1\d\d)\b", "10,180; the four parks add to 10,170"),
 "goods from the first two factories, $ million": (r"goods", r"\$(\d{3}) million of goods", "609 is at an Ohio door; 9.4 billion for all is at China's port"),
}
want = sys.argv[1].lower() if len(sys.argv) > 1 else ""
for k, (words, num, why) in Q.items():
    if want and want not in k.lower(): continue
    hit = {}
    for f, i, ch, t, head in S:
        if not re.search(words, t if words == "." else head + " " + t): continue
        for m in re.finditer(num, t):
            g = next(k for k in range(1, m.re.groups + 1) if m[k]); a, z = m.span(g)
            if re.search(r"\d[,.]$", t[:a]) or re.match(r",\d{3}|\.\d", t[z:]): continue           # part of a longer number, such as the 870 in 3,870
            hit.setdefault(m[g], []).append((f, i, ch, t))
    print(f"\n{'MORE THAN ONE' if len(hit) > 1 else 'one number   '}  {k}      ({why})")
    for v, where in sorted(hit.items(), key=lambda q: -len(q[1])):
        spots = sorted({(f, c) for f, _, c, _ in where}, key=lambda q: (q[0], int(q[1]))); print(f"    {v:>7s}  {len(where):3d} times: " + ", ".join(f"{f} ch{c}" if f == "report" else f for f, c in spots))
        if want: [print(f"             line {i}: {t[:230]}") for f, i, c, t in where]
