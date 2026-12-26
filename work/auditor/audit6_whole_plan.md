# Audit 6: the whole plan

**Answer.** On paper Ohio can beat China on seven kinds of goods, if today's import taxes last, robots do 85% of the work and stores sign. The sums behind that are right. I worked out the price of the goods, the freight count and the first line's money again by another path, and got the same answers.

What was wrong was mostly what the words made of the sums. The loop had a start rule it could never pass. Numbers for the first line were told as the whole line's. The power gap was called closed, and it wasn't. Permission was told as 1 chance in 3, but all seven yeses together are under 1 in 100 if each is separate.

The lead mended most of the big ones while I was still writing. What is open now sits mostly in the pitch, the China chapter and the public readme. Three slips are new, made while mending (one in finding 2, two in finding 11).

**Mended** means I read the new words and they are right. **Open** means the old words still stood at 19:28 on December 25, 2026. Line numbers are from then. My sums: `python3 work/auditor/audit6.py`, about a second.

## Findings, worst first

**1. The loop to Dayton and Toledo never earns its own upkeep.** Stops the loop as it was drawn.
- It said: the loop starts when 3,390 boxes a day ride the first line, and that pays the upkeep of all of it.
- Right: the first line can carry 3,330 at most, and about 2,570 when it opens. The loop costs $167 million a year to keep up and brings in $119 to 129 million.
- How I know: I added up every flow's miles from the .csv files. The lead's `ramp.py` got there its own way.
- Mended: the new rule, the yearly loss and a table of four cases (report.py:253-254, :327, :341; chain.py:60, :95; index.html:152-153).
- Open: report.py:327 says the new rule takes 67% of everything on the list. That is with the full steel mill. In 2041 the mill makes 3 of its 10 million tons, and then it takes 91%. If the loop waits for the full mill, the whole line opens about 2053, not 2047. Both numbers are in ramp.json. Say them there.

**2. The first line's upkeep is $81 million in one place and $121 million in another.** Fix it first. New.
- Open: write.py:26 and :29 (the page's freight section), sea_chapters.py:15 (chart label) and :27. Two paragraphs later, sea_chapters.py:29 says $81 million.
- Right: $81 million. The $121 million also holds the price of the power stations (total.py:73), and the tax buys those (megalopolis.py:72).
- Fix: in write.py:26 take the first line's upkeep from ramp.json, not from total.json.

**3. One chance in 3 is only the last of seven yeses.** Fix it.
- Open: report.py:45, pitch.py:28, report.py:317 ("One of these could end the project"). Mended: chain.py:71.
- Right: the report's own table holds 45, 55, 80, 45, 40, 65 and 35%. Together that is 0.8% if each is separate, and 35% at best. A no from lawmakers, the railroad board or the test office ends it too.
- How I know: permits.csv, multiplied. The law report (work/law-and-permits/report.md:42) says the same.
- Right words: "Seven yeses are needed, each a guess. All of them: under 1 in 100 if each is separate, 1 in 3 at best."

**4. "An ordinary Ohio plant loses on every one."** Fix it.
- Open: pitch.py:25, china_chapter.py:28, public_readme.md:19. Mended: report.py:38, index.html:119, chain.py:44.
- Right: "**With no import tax**, an ordinary Ohio plant loses on every one." With today's taxes the plan's own sums have it beating China on 19 of 35 kinds. All seven of ours are among them, 9 to 13% cheaper at an Ohio door.
- How I know: the price grid in beat.json. The page's own buttons show it.

**5. The first line's shortfall told as the whole plan's.** Fix it.
- Open: china_chapter.py:54 says that with every project built, the freight falls $183 million a year short.
- Right: that is the first line alone. The whole line falls about $1.2 billion a year short.
- How I know: the public's $23.3 billion at 5% over 40 years is $1,358 million a year. Add $249 million of upkeep and take off the $374 million the list earns.
- Mended: index.html:153, report.py:256, chain.py:60.

**6. The digging rule counts boxes, but upkeep is paid in dollars.** Fix it.
- Open: pitch.py:30, and the chart label at report.py:31. Mended: report.py:49, :326, index.html:152, chain.py:60, :89.
- Right: "$81 million a year signed, or about 1,110 average boxes a day". A box from our own factories leaves $88, not $248. All 870 of them pay $23 million.
- Untold: that is with shippers paying the full truck price and saving nothing. If they keep a tenth it takes about 1,390 boxes a day, and if they keep a quarter about 2,310 (ramp.json).

**7. "31% less than a truck" needs a full line.** Fix it.
- Open: pitch.py:26 and the readme's table. Mended: report.py:241, index.html:148.
- Right: 31% at 10,000 boxes a day. With the 4,520 we can count, 12% on the whole line, or 28% with a port at both doors.
- How I know: $83 of the $361 is upkeep spread over 10,000 a day. Over 4,522 it is $183.

**8. The lead over China is a sum over guesses, and only one harder case is told.** Fix it.
- Open: china_chapter.py:40 tells one: if robots do 60% of the work, 4 of 7 kinds still pass. Not told, though beat.json has them: parts 20% dearer, 2 pass. The ocean trip falls to $4,500, 2 pass. All three at once, none without a tax and all seven with today's.
- Open: one guess fails against real trade. beat.py:59 has US goods at about 1.27 times China's price. Canada paid about 1.55 times in 2025 (UN Comtrade, five goods, rough). The lead's own new canada.json then puts the lead at 1 to 11%, not 5 to 13%, and sofas and plastic boxes drop below 3 chances in 4. That is told nowhere yet.
- Open: three headlines say it as done (index.html:118, pitch.py:25, public_readme.md:17). Right: "could be made in Ohio for less".
- "84 to 98% sure" (extra_checks.py:55) is a share of draws over our own guesses, not the chance it comes true.

**9. The odds that the import taxes last.** Fix it.
- Mended: chain.py:46 tells them, and what to build if Congress says no.
- Open: china_chapter.py:32, index.html:123 and public_readme.md:20 still say only "in court". Add: "our guess is 1 chance in 3 that the new one still stands in 2030" (taxes.py:10).
- The wood tax rises from 25 to 30% on January 1, 2027 (taxes.py:12), so the sofas' 42.3% is out of date in a week.

**10. "Net zero is about an even bet."** Fix it.
- Open: index.html:128, report.py:73 ("may cover even that").
- Right: 57% needs robots from Texas (360 people, not the 690 it is drawn for), the mill at full size (about 2046) and the grid price set for 2028, which sits at its legal cap. At the prices of the last few years it is 23%. With 690 people it is 0%.
- Right words: "Pay falls to about 1% of a ton. On the books it could reach zero only with robots from Texas: 1 chance in 4 at recent grid prices, about even at the price set for 2028."

**11. Three wrong numbers in the chain and the list of fixes.** Fix it. The last two are new.
- chain.py:73: trucks carry the factories' boxes "at about $250 more each". That is the average trip of 122 miles. Theirs go 39 to 108 miles to the train yard. Right: about $90 more each (ramp.json says a factory box leaves $88).
- report.py:342: the chip plants "would have waited ten years for the reactors". The plan's own dates are 2033 and mid 2041. Right: about eight and a half years.
- report.py:342: the ten projects' power "was in no sum". mega5000.py:287 had it, without the 24 factories. Right: "was never in one sum with the factories' power".

**12. Power at the worst hour.** Mended, but for one line.
- It said: three reactors fall 345 megawatts short and the mill can switch off 424, "which closes the gap". The ten later projects were left out. With them it is about 700 short, so 272 stay open.
- Mended: report.py:295-296 and chain.py:55. Two spare gas plants (400 megawatts) close it, and their price is told, $4.8 billion for all eight (3.2 to 6.4, guess). Both new sources say what the plan says.
- Open: web/mega.json:2, "unless the mill switches its furnaces off". Add "and two spare gas plants run".

**13. The factories need a train yard the plan hadn't placed.** Mended (chain.py:66 and :90, the card at report.py:289).
- Today's yard at Rickenbacker has room for about 4.6 full-size factories. By 2039 the plan has 15.5 running. The new yard opens about 2036.
- Still small: total.json prices the second yard for 1,000 boxes a day ($281 million). The chain now needs 1,600 ($354 million).

**14. Links that don't say it.** Fix it.

| Where | What is wrong | Right |
| --- | --- | --- |
| kit.py:82, taxes.py:8 | A July 2018 proposal of 10%, not the 25% tax | [May 9, 2019](https://www.govinfo.gov/content/pkg/FR-2019-05-09/html/2019-09681.htm), 10 to 25% |
| kit.py:85 | The page isn't there (404) | [BLS](https://data.bls.gov/timeseries/CMU2013000000000D), $48.92 |
| kit.py:92, mill.py:35 | $1,405 isn't on the page. It has Nucor's $1,345 (November 30) | Steel Market Update's average was $1,440 on December 22. The $1,405 is fair, the link isn't |
| kit.py:90 | The Texas page has the 600 jobs, not the 3 million tons | Add [FreightWaves](https://www.freightwaves.com/news/steel-dynamics-to-build-1-9-billion-mill-in-south-texas-near-gulf-of-mexico) |
| china_chapter.py:39 | "About half a million" robots in 2025 | About 600,000: 354,000 in China is 59% of the world (IFR) |

**15. The same fact, two numbers.** Fix it.

| Fact | Where it differs | Use |
| --- | --- | --- |
| Years of tax | 6 in pitch.py:27 (Python rounds 6.5 down), 7 in public_readme.md:27, 6.5 elsewhere | About 6.5 |
| Whole line, fast case | 2041 in report.py:320 (it cuts 2041.98 down), 2042 on the page | 2042 |
| "Everyone behind it" | 2037 on the page (index.html:155), 2034 in report.py:69 | Say which: 1 chance in 10, or every agency at its fastest |
| The list against upkeep | "Nearly four times" (public_readme.md:28) | 3.7 times for the first line, 1.5 for the whole line |
| Boxes for the upkeep | 1,110 (index.html:152), 820 (index.html:159) | Both right. Add "with swap yards" and "with a port at both doors" |
| A link with a condition | "Weak" (china_chapter.py:23), "Holds with a condition" (web/china.js) | One of the two |
| Blind check, "now" | 28.0; 7,520; 810 and 1,100 (blind.json:29, :35, :41) | 27.1; 6,660; 820 and 1,110 |
| Robots' share of the work | 85% for everything (index.html:162), 64% on a sofa (public_readme.md:51) | "85%, less for sofas" |
| Boxes that wait out the rush | 3.3% (numbers.json:158, extra_checks.py), 1 in 10 in the report | 9.9%. The sheet must be written again before the last build |

**16. Smaller.** Note it.
- The mill's switch-off is used twice: it covers our own worst hour, and it is sold to the grid as income. In one hour it can't do both.
- "Sofas" are mostly padded chairs that sell for $15 to 44 at China's port. Vietnam's cost $44 to 130, so "half the pay, same goods" is rough.
- Factory boxes are 53 ft long, and the report defines a box as 40 ft.
- The mill's table adds up to $990 and prints $995 (china_chapter.py:21). Say that each line is its own middle.
- An `ntad_layer.json` in work/helpers/line-bridges/data/ holds a federal worker's work mail address on line 1. The public copy's check looks for only four mail companies (public_copy.py:10).

## The chain, link by link

| Link | Verdict | Why |
| --- | --- | --- |
| Price | Holds with a condition | My sums match within 0.4 points. Robots must do 85% of the work |
| China's answer, import tax | Holds with a condition | Needs 18 to 34% that lasts, pays 37.5 to 42.3% now. July's part has a 35% chance of standing in 2030 (guess) |
| Vietnam | Doesn't hold if it copies the robots | None of seven win. One tax of 29% (38% on sofas) on every low-wage country would do |
| Buyers | Missing | $609 million of goods a year for the first two factories alone |
| Robots | Count holds, the work is a condition | 12,900 is 1.3 days of Texas, or 3.5 months of today's orders |
| People | Holds with a condition | 10,180 with robots from Texas, 20,900 without |
| Parts | Holds with a condition | Fine at 6% dearer. At 20% dearer only 2 of 7 kinds pass |
| Steel | Holds with a condition | 97% must be sold to outsiders. At 2024's $695 the mill loses about $300 a ton |
| Power | Holds with a condition | 298 megawatts spare on average. The worst hour needs two gas plants. No owner |
| Water | Holds, but tight | 37 and 3 of the 40 million gallons a day Columbus has named |
| Permission | Missing | Under 1% to 35% for all seven yeses |
| The factories' money | Missing | $6.9 billion (4.2 to 10.5, guess), and nobody asked |
| The line's money | First line: with a condition. Loop: doesn't hold alone | The tax law has 45% odds. Signed freight must bring $81 million a year |
| Train yard | Holds with a condition | Needs a second yard by 2036. No railroad asked |
| Driverless trucks | Holds with a condition | At 25 cents a mile a truck ties with us (guess) |
| Time | Holds with a condition | Every gate the first time. The loop about 2053 if it waits for the full mill |

**Needed before it exists?** Early prices don't lean on the line: every step is charged the truck's $523, and no factory waits for the mill or the reactors. The train yard and power before 2041 were the two gaps, and both are mended.

**The same year?** Builders peak in 2038 at 32,100, 11% of Ohio's. Ironworkers are the pinch: 2,130 of the state's 2,290.

## The last audit, point by point

- Dealt with: 1, 3, 4, 5, 7, 8, 9, 10 and 11.
- In part: 2 (the average American's door, -4 to +6% with no tax, is in the report but not the page, pitch or readme) and 6 (finding 10).
- Not: 12. The report doesn't say that plastic boxes use a tableware maker's costs, or that safety glass uses the books of a car-glass maker with a plant in Ohio.

## Checked and right

- The seven goods' prices, in my own code with one middle value for each guess: within 0.4 points of theirs. They are exactly the kinds that pass both tests.
- The freight count, flow by flow: 4,522 boxes on the whole line and 3,327 on the first line alone. Theirs are 4,522 and 3,326.
- First line's upkeep $81 million, whole line's $248 to 249 million, and the money sums against the sheet.
- 17% of imports from China and 28% from Vietnam. The trip is 19 to 41% of the price. $134, $29, $11 and $6 of pay in a ton.
- Sources that say what we say: UN Comtrade, the July 2026 tax, the wood tax, steel mill pay, China's pay, the grid's $325, 10,989 robot orders, the Texas mill's 600 jobs, and the two new gas-plant pages.
- spec/check.py: 11 of 12. The miss is 92 boxes a day from named shippers. spec/extra_checks.py: 22 of 31 at 19:25, before the sheet had the new line-money numbers.
- No private words in the 787 tracked files and about 200 new ones. No line says a real company has agreed.

## Could not check

- The $695 steel price (behind the open part of the page), the LG page, and the page with the old train yard's building dates. The last two refused us.
- The Federal Register's own site asks for a robot test, so I read those notices on govinfo.gov.
- Canada's prices for sofas, tables and plastic boxes: only estimated weights.
- The new route, the 3D scenes, and the rebuilt report, pitch and page data. The report and pitch were still the 18:25 build.
- I ran none of the lead's scripts. I didn't read permits.py, the lawyer's questions or most of the traffic results.

## What can't be made true on paper

The loop paying its own upkeep on this freight. The freight paying back the line. The seven goods winning if China answers and there is no import tax. Net zero pay with 690 people. Signed buyers, owners' money and the federal yes.
