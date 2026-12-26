# Read 9: the report and the pitch, read from first word to last

**The engineering holds and most sums hold, but two things must change before anyone else gets the report.** And it says a car fire would shut I-71 on 13 miles, when our own map says 40. After those come 31 things to fix, mostly one thing told with two numbers, and 15 small notes.

I read the report built at 21:09 on December 25 (67 pages) and the pitch. The lead changed the report's scripts at 21:30 (commit c527f78) and has not rebuilt it yet. What that change already mends is listed near the end. At 21:48 the page, `chain.py` and `public_copy.py` changed again. I looked at the findings that touch those files once more at 21:49, and they still stand. Page numbers are the printed ones of 21:09. "Where" names the script line as it stands now.

My own sums, all in `work/auditor/`: `read9_sums.py` (158 printed sums worked again: 129 right, 29 off), `read9_numbers.py` (1,706 sentences and rows with a number, sorted by subject), `read9_sheet.py` (the number sheet against the newest results), `read9_fire.py` (the line's distance from I-71), `read9_pages.py` (the page of a quote).

## Stops us (2)

**2. A car fire would shut I-71 on about 40 miles, not 13.**
- Where: ch1 p5 (report.py:47), ch9 p21 (report.py:215), ch18 p51 (worry_chapter.py:19), sheet key `fire_zone_ft`, readme line 33, `web/index.html`:192.
- Says, p5: "On its own land a burning car shuts only our line. On the last 13 miles before Cleveland it would shut I-71 too." Says, p21: "On its own land the line runs about a mile from I-71, so the highway stays open." Says, p51: "Burns away from the highway, but for the last 13 miles". Readme: "a fire there burns away from the traffic".
- Wrong: this is a safety promise the drawn route doesn't keep. The guide the report uses clears a third of a mile (1,640 ft). The line comes nearer than that to I-71 on 24 miles of its own land and on the 1.9-mile river bridge too.
- Proof: `work/route-own/numbers.json`, `fire_zone_beside_i71_mi` = 39.8. `work/route-own/report.md` line 37 says 40 miles. My own measure (`read9_fire.py`, other highway data, own code) gives 39.9. Half of the own land lies closer than 0.87 mile, a quarter closer than 0.47.
- Put, p5: "A burning car shuts our line. On about 40 of the 227 miles it would shut I-71 too: the last 13 before Cleveland, and about 26 where the line runs close beside the highway." Put, p21: "On most of its own land the line runs about a mile from I-71, so the highway stays open. On about 40 miles it is nearer than a third of a mile, the last 13 before Cleveland among them. There I-71 would close too." Put, p51: "Burns away from the highway, but for about 40 miles" and, for the old plan, "Shuts I-71 too, on about 161 miles". Put in the readme and the page: "and on all but about 40 miles a fire burns away from the traffic".

## Fix it (31)

**3. $741 a box is left over from the old plan. The number is now $722.**
- Where: ch1 p4, Figure 15 p22 (report.py:39, 229), sheet key `swarm_cost_box_all_in`, `web/data/facts.js`, the readme's table (filled from the sheet).
- Says: "If the boxes had to pay for the line as well, each would cost $741, more than a truck."
- Wrong: 741 (591 to 971) was worked out with the line in the middle of I-71.
- Proof: `money5.json` "ours, boxes pay for everything" = 721.6 (574.7 to 939.8), and `fixes.json` money/b says the same. The 741 is only in `money5_middle.json` and `fixes_middle.json`. Of the 105 sheet numbers I could match to a result file, this is the only one the move left behind.
- Put: "$722" (575 to 940) everywhere, and add "with a port at both doors", because the $361 just before it is with swap yards. Add "$741" to `work/lead/stale.py`.

**4. What the first line earns is told as $255, $298 and $370 million.**
- Where: ch2 p7, ch10 p24 and p25 (tax_section.py:15, report.py:257), ch13 p38, ch14 p41 and Figure 22 (sea_chapters.py), ch19 p54 and p55 (brief_chapter.py:6), readme line 28.
- Says, p24: "Our freight list earns $298 million". Says, p25: "The first line, everything built, 3,326, 255". Says, p25: "It falls about $180 million a year short on the first line". Says, p38: "three times its upkeep". Says, p41: "the list earns 3.7 times that". Says, p54: "4,520, everything built | $37 | $370 | −$27". Says, p55: "every project is built, 3,326, 174".
- Wrong: $298 million, 3.7 times, 62% and $180 million are true only when the loop is open and feeds the first line. The first line alone earns $255 million, 3.1 times. The $370 million is for average boxes with ports, on longer trips than the list has.
- Proof: `ramp.json`, "first line alone, everything built": 3,326 boxes, 255, 3.14 times; if shippers keep a quarter, 137. 477 − 255 = 222, not 180.
- Put, p24: "Before the loop opens our list earns the first line about $255 million a year at full truck prices, or $137 million if shippers keep a quarter off. Once the loop feeds it, $298 million, or $161 million." Put, p25: "It falls about $220 million a year short on the first line alone, $180 million once the loop feeds it, and $1.2 billion a year on all of it." Put, p41: "the list earns 3.1 times that before the loop opens and 3.7 times after". Put, p54: "4,520 average boxes", and under the table: "The boxes on our real list go shorter trips, and only 3,326 can ride before the loop. They leave $174 million (next table)." Readme: "3.1 times its upkeep, 3.7 once the loop is open".

**5. The loop is counted two ways and the report doesn't say so.**
- Where: ch10 p25 against p26 (branch_section.py), ch13 p38 (chain.py:59, 60), ch1 p5, ch17 p49, ch20 p58, pitch, readme.
- Says, p25: "brings in about $119 million", "about 10% of our draws", 4,522 boxes, $374 million. Says, p26: −54, 7%, 4,427 boxes, $369 million. Page 38 mixes them: "$119 million", then "the loop in 7".
- Proof: `ramp.json` (short 49, chance 0.099) and `branches.json` (left −54, chance 0.066). Both are right in their own way.
- Put under the table on p26: "This count goes town by town with measured road miles, so it differs a little from the one above: 4,427 boxes a day, not 4,522; $54 million a year short, not $49 million; it pays its way in 7 of 100 draws, not 10."

**6. The loop and the branches are priced on two different terms, side by side.**
- Where: ch16 p49 (report.py:330).
- Says: "$14.7 billion more" for the loop, "$5.6 billion more" for the branches.
- Wrong: the loop's price leaves out its power stations, the branches' price has them. It makes the loop look $1.4 billion cheaper than it is.
- Proof: `branches.json`, "to build, before cars and ports": 22,878 − 6,783 = 16,095; branches 5,623. The 14.7 is 20,800 − 6,100 from the sheet.
- Put: "$16.1 billion more, power stations counted" and "$5.6 billion more, power stations counted".

**7. The two marks in Figure 1 use two different kinds of trip.**
- Where: ch1 p5 (report.py:31), ch10 p22 and table p27.
- Says, p5: "1,110 average boxes pay its upkeep" next to "4,750 pays it back". Says, p22: "Its upkeep needs only about 1,110 boxes a day". The table on p27 says 820.
- Wrong: 1,110 is with swap yards, 4,750 and 820 are with a port at both doors.
- Proof: `money5.json`: upkeep 820 (ports), 1,106 (swap yards); all paid back 4,755 (ports), 6,591 (swap yards).
- Put in Figure 1: "820 pay its upkeep" and "4,750 pay it back", and in the caption "both with a port at both doors". Put, p22: "about 1,110 boxes a day with swap yards, 820 with ports". Add a row on p27: "The first line, upkeep only, swap yards at the city ends, 1,110, 670 to 1,900".

**8. The factories send 746 boxes a day in the text and 870 in the picture.**
- Where: ch13 p36 (china_chapter.py:58), Figure 22 p41, ch12 p31, readme line 21.
- Says, p36: "746 boxes a day." Figure 22: "870 a day". Says, p31: "1,617, more than half of them from the factories". Says, p41: "Without the automated factories the list is 3,650 boxes a day".
- Wrong: 746 is over 350 days, 870 is the same boxes over our 300. Nobody says so. With 746 the reader gets 46% of 1,617, and 4,522 − 746 = 3,776, not 3,650.
- Put, p36: "746 boxes a day over 350 days, or 870 over the 300 days this report counts". Put, p31: "1,617, 870 of them from the factories".

**9. It is about 73 miles from Jeffersonville to Intel, not 94.**
- Where: ch16 p48 (report.py:329), ch17 p49 (report.py:337), sheet note of `dig_gate_first_piece`.
- Says: "The first line, starting with 94 miles from Jeffersonville to Intel".
- Proof: `route_own.geojson` puts Jeffersonville at mile 41.6 and Intel at 114.9. Page 31 gives the water pipe between the same two places 74 miles. The 94 was 28 miles beside I-71 plus all 66 of the old way round Columbus (`work/build-planner/report.md`).
- Put: "starting with 94 miles: from Jeffersonville past Rickenbacker and Intel to a point north of Columbus". The 3,960 boxes and the dates are worked out for 94 miles, so they can stay.

**10. The side tracks cost $190 million on the first line, not $154 million.**
- Where: ch17 p49 and p50 (report.py:340, 353).
- Says: "One every 8 miles on the first line, every 10 on the loop. They cost $154 million on the first line." And: "Those fixes cost $219 million on the first line and $618 million on the whole line."
- Wrong: 154 is the price of the old 23 tracks, one every 10 miles.
- Proof: `fixes.json` `fix_parts_i71_musd`, "rescue tracks, one every 10 miles" = 153.7; `route-own/numbers.json` `spurs_all_musd` = 190 (152 to 297) for 29. The bill itself is right: `ideas_money.py` swaps the old price for the new.
- Put: "They cost about $190 million on the first line" and "$255 million on the first line and $654 million on the whole line".

**11. The worst-hour power sum gives the whole line less power than the first line alone needs.**
- Where: ch12 p31 and p29, ch13 p37, the stricter test on p58; `work/factory-planner/mega.py` line 55 (`line_avg, line_pk = 77, 131`).
- Says: "need about 3,053 megawatts on average", "three reactors fall about 700 short", "two spare gas plants of 200 each close the rest". The test says Pass.
- Wrong: the line's part is an old figure. Chapter 7 says 91 on average, not 77. It also says the first line alone peaks at 139.9 on the coldest day, more than the 131 used here for the whole line.
- Proof: 711 + 1,751 + 91 + 263 + 251 = 3,067, so 284 to spare, not 300. Scaled like the average (139.9 × 91 ÷ 48, my scaling), the whole line peaks near 265. Then three reactors fall about 830 short. The mill's 424 and two gas plants make 824, and in the mill's low case (342) only 742.
- Put: rerun `mega.py` and `power.py` with the line's own numbers. Then: "about 3,070 megawatts", "about 280 to spare", "about 830 short", and "three spare gas plants". Eight are bought anyway, so a third spare costs nothing new.

**12. The first reactor "can't run before 2041", but the table says 2039 to 2043.**
- Where: ch12 p31 (report.py:298), ch13 p37 (chain.py:55), against ch13 p40.
- Proof: `factories_first.json`, "first reactor runs": 2039.8, 2041.5, 2043.7.
- Put: "The first reactor will likely run about 2041 (2039 to 2043)", and on p37 "the first will likely not run before 2041".

**13. "$609 million of goods" and "$9.4 billion" are at two different prices.**
- Where: ch13 p37 (chain.py:48) against p36.
- Says: "18,250 containers a year, about $609 million of goods."
- Proof: two half-size plants, 9,125 boxes each. At China's port price (`beat.json` `value`: 16,412 and 36,495) that is $483 million. 609 uses the price at an Ohio door (23,201 and 43,558). The $9.4 billion for all 24 is at China's port price.
- Put: "about $483 million of goods at China's prices".

**14. The 24% is not for the 4,520 boxes.**
- Where: ch1 p4 (report.py:39), pitch, readme line 29.
- Says: "With the 4,520 or so we can count, fewer boxes share the upkeep… The first line alone then saves 24%."
- Wrong: only about 3,330 of them can ride the first line alone.
- Proof: `branches.json`, "first line alone, its own average trip": 3,334 boxes, 24%.
- Put: "The first line alone, with the 3,330 or so that can ride it, saves 24%."

**15. The upkeep in a box is $183 with 4,520 boxes, not $187.**
- Where: ch10 p22 (report.py:242). Says: "With the 4,520 or so a day we can count it would be about $187."
- Proof: 249 million ÷ (4,520 × 300) = $184; `ramp.json` 183. The 187 belongs to 4,427 boxes (`branches.json`).
- Put: "about $183".

**16. Figure 25's caption opens the whole line in 2041. Everywhere else the fast case is 2042.**
- Where: ch16 p48 (report.py:323). Says: "and the whole line in 2041".
- Proof: `dates.json` 2042.26, and chapter 13's table says 2042. The caption takes 2041.98 from an older run in `fixes.json` and cuts it.
- Put: "2042", from `dates.json`.

**17. One bill, two roundings: $24.5 and $24.6 billion.**
- Where: Figure 16 p23 and ch19 p55 (brief_chapter.py:38). Proof: 24.545 in `money5.json`; `pilot.json` keeps 24.55 and rounds it again.
- Put: "$24.5 billion" on p55.

**18. 24 factories and 22.5 factories, never explained.**
- Where: ch13 p36 (china_chapter.py:58), ch15 p46. Says: "four of the 22.5 full-size factories".
- Proof: `factories.json`: 6.5, 4.5 and 0.5 are among the counts, so three of the 24 are half size.
- Put on p36, after "All 24": "Three of the 24 are half size, so together they equal 22.5 full-size ones."

**19. "the line keeps moving when any one part fails" is too strong.**
- Where: ch1 p4 (report.py:34). Proof: page 21 says one burning car shuts both tracks, and Figure 12 only claims grid connections, cables and strips.
- Put: "and the line keeps running when any one grid connection, cable or power strip fails".

**20. The pitch makes the 92 boxes sound known.**
- Where: pitch.py:28. Says: "We put four named shippers at 92 boxes a day; the rest are guesses."
- Proof: chapter 11: "every count below is a guess, and none is proven".
- Put: "We put four named shippers at 92 boxes a day. That is a guess too, like all the rest."

**21. "Run flat" comes from the old route.**
- Where: Figure 13 p17 (report.py:173), ch20 p57 twice (extra_checks.py). Says: "At 45 mph the worst cars with old batteries would run flat", "at 60% aged packs ran flat", "at 45 mph the worst cars go flat".
- Proof: the sheet's `worst_battery_left` note says that was the old route. On the new route `old_packs.py` ran only the 35 mph rule, and packs that start at 60% keep 4.4%.
- Put: "On the old route, at 45 mph, the worst cars went flat. We haven't run that on the new one." And: "at 60% old packs fall to 4.4%, under our 10% floor".

**22. "walled in" is the old plan.**
- Where: ch2 p6 (report.py:56). Proof: chapter 6 and Figure 10 show fences on 212 miles; walls stand only on the last 13.
- Put: "fenced in".

**23. The gaps ambulances use do close on the last 13 miles.**
- Where: ch9 p21 (report.py:225), ch18 p51 (worry_chapter.py:19). Says, p21: "Ambulances keep the gaps they use in the middle of I-71." Says, p51: "Stay open". Proof: chapter 6 p16, on the last 13 miles: "the gaps police use to turn round close."
- Put, p21: "Ambulances keep the gaps they use in I-71, but for the last 13 miles." Put, p51: "Stay open, but for the last 13 miles".

**24. The 30 in is not for a 16 ft bridge.**
- Where: ch20 p56 (spec/check.py). Says: "6 in to spare under a 16 ft bridge | 30 in to spare". Proof: 30 is for the 16.44 ft bridge. A 16 ft one leaves 25. Page 59 gives 27.3 after bounce and track error.
- Put: "27 in to spare under the lowest one, 16.4 ft, after bounce".

**25. The 54 in 100 can't be reached from the numbers beside it.**
- Where: ch23 p64 (center_chapter.py:34). Says: "On robots alone that chance would have to be over 54 in 100."
- Proof: 836 ÷ half of the $2.2 billion just named = 76 in 100. The 54 needs the sofa and the plastic-box plants, 3,122 in `center.json`.
- Put: "Set against the sofa and the plastic-box plants, $3.1 billion together, that chance would have to be over 54 in 100."

**26. $250 million is not "about" $178 million.**
- Where: ch10 p25 (tax_section.py:24). Put: "A loan on Ohio's half of the first line would cost $178 million a year, so this could carry it."

**27. Stores sign for three years on pages 39 and 55, and five on page 61.**
- Where: report.py:414. Put: "three years, so many containers a month, at what price".

**28. "On the coldest day on record here".**
- Where: ch7 p16 (report.py:171). Proof: the weather file holds only the Januaries of 2016 to 2026 (`work/power-engineer/data/weather_jan.csv`). I remember colder days in January 1994, but I opened no source for that.
- Put: "On the coldest day in our weather data, January 30, 2019".

**29. The cost table doesn't add up, and doesn't say why.**
- Where: ch10 p22. 57 + 40 + 27 + 11 + 83 + 11 + 42 = 271, printed 276. Put under it: "Each line is the middle of its own draws, so they don't quite add up to the total."

**30. "That line can carry 3,326 at most before the loop exists".**
- Where: ch17 p49 (report.py:345). Wrong: the line can carry 10,000. Put: "Only 3,326 of the boxes on our list can ride before the loop exists".

**31. The leg to Lordstown is priced but not drawn.**
- Where: Figure 9 p14, Figure 18 p26, Figure 23 p44. Proof: `legs.json`: 111 + 57 + 150 + 70 + 55 (Lordstown) = 443. No map shows the 55. Draw it, or add: "The 443 miles hold 55 to Lordstown, not drawn here."

**32. Two test rows read backwards.**
- Where: ch20 p57 (extra_checks.py). Says: "0 of 7 has no height on record" and "0 of 7 do not… Undug, 7 don't".
- Put: "All 7 have a height on record" and "All 7 do, with the track dug 4.4 to 5.1 ft deeper. Undug, none does".

**33. The web versions hold the owner's Windows user name.**
- Where: 16 picture links in report.html and 1 in pitch.html are full paths on this computer. The pictures wouldn't load anywhere else either. The four PDFs are clean: I opened every packed part.
- Fix: write the links as `pics/name.png`, or never hand out the two html files.

## Note it (15)

34. ch15 p45: the stretches add to $17.7 billion, the text says $23.5. Add: "The power line, stops and rescue tracks are not in this table."
35. ch13 p33: the table shows +2% for bottles, glass and plastic with the older taxes, yet "those three" kinds win. Add: "The other three with a plus miss our bar of 3 tries in 4."
36. ch13 p38: "nine tries in ten fall inside" is not true of the line's own dates. Those run from the 1-in-10 to the 9-in-10 case (`dates.py`). Put: "eight or nine tries in ten".
37. ch10 p26: 95.0% on time with the branches needs 4,300 working cars. With the loop's 3,900 it is 94.2% (`branches.json`). Say so.
38. Readme line 19: sofas and plastic boxes "just miss our mark". Sofas get 61 in 100 against 75. Put: "miss our mark, plastic boxes only just".
39. ch4 p11, Figure 6: "This is the slow case", 1.91 s. The table's slowest is 2.74 s. Put: "This is a hard case".
40. ch11 p28: the 1,762 boxes of the big plants can't be rebuilt from the cards. It is 456 + 99 + 84 + 423 + 400 on the cards, plus 146 parts for Whirlpool, 34 motors and 120 other goods (`mega2.py`).
41. Small rounding: 93 printed as 92 (p28), 10,170 against 10,180 people (p36), 531 against 530 miles (p45), "Within 1%" is 1.2% (p58), $10.4 billion less is 10.47 (p5).
42. Words. Page 4 uses box, swap yard, port at both doors, loop and average box before chapter 2 explains them, and "draws" is never explained. Put in "Reading the numbers": "We drew every guess thousands of times; each go is a draw." Page 22, "comes out higher": say "higher than that $432". Page 32, "If China answers, on 7": say "on 7 of the 35". Page 6, engine "(chapter 7)": chapters 3 and 7. Page 23, "about 12": "about $12 billion". Page 55, "All three, and trucks get 30% cheaper": "All three, with trucks 30% cheaper, not 20%". Page 57, "-4 to +6%": "−4% to +6%".
43. Pictures: labels sit on lines in Figure 2 p6 (Power strip), Figure 4 p9 (697), Figure 9 p14 (the loop runs through "North end, Strongsville"), Figure 11 p16 ("Drain" points at a car) and Figure 20 p32 (axis labels touch). The state map in chapter 13 has no number.
44. ch23: the row for 2031 stands before the row for 2029 or 2030, and Albany has no source number.
45. Readme: the weather credit names only the Iowa Environmental Mesonet. The power sums use Open-Meteo. Add it.
46. `spec/check.py` still prints "Cooling for 243 miles". The line is 227.
47. `deliver/` still holds the 15:31 report and pitch, from before the last route, the branches and the second PDF. Replace both after the rebuild.
48. The mill can switch off "424" (p31) or "342 at least" (p58). Say "424, 342 at least" on p31.

## Already mended in the scripts at 21:30, not yet in the built report

The old bridge in Figure 10 (15 ft 2 in, on the old route); the year of the first test cars (now 2029 in both places); Figure 13's caption on three dead strips; the loop's 468 miles ("city ends counted"); 4,086 boxes from rounded numbers (p60); the nearly empty page 3. I read these changes in the code. I have not seen them built.

## What held

- `spec/check.py` runs: 11 of 12. `spec/extra_checks.py` runs: 23 of 35. Both match chapter 20 and the pitch.
- 129 of 158 sums, among them the car's weight, wheel load, balance, hill and stop; the bill; every tax row; $3.7 billion and 6.5 years; Ohio's half; the seven yeses; fires a year; the freight table; all of Figure 22; the train yard; the steel table's note; the research center's money.
- The number sheet: 115 numbers have a range. 104 agree with a result file (three of them describe the old plan on purpose). One is stale (item 3). Ten I could not match by script.
- All 25 page numbers in the contents, the figure numbers, and the chapter and source numbers I followed.
- The owner's choices are told as the owner made them. The old 3,390 rule and the 12% are told as old. No "22 models".
- Every named company carries a note that nobody has agreed. No person's name in the report or the pitch, and no email address in those, the readme or the log. No doubled words, no code left in the text.

## What I did not check

- No web link was opened: I checked that a source number points to the right entry, not what the page says.
- `public_copy.py` as a whole: I ran only its word check and its private-path check, in memory. The path check works: it would have stopped on my own text copies, so I cleaned those.
- The simulations and `--proofs` were not run again. I used their stored results.
- The web page, the 3D models and the public repository. I only searched `web/` for the findings above.
- The new pictures and pages after the 21:30 change.
- The two comments for February 16, 2027.
