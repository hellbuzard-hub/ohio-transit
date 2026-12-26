# Last look at the finished words

*December 25, 2026. The texts read are `work/auditor/last/` page.txt, pitch.txt and report.txt; "report:757" means line 757 of report.txt. Sums: `work/auditor/audit7.py`. Every number was searched for by script; I did not read all 34,000 words.*

**Answer. The old list is nearly closed, and the traffic chapter says what its files say, but for one waiting time. What is still wrong sits mostly in the newest part, the research center: its numbers are copied right, but four of its arguments don't hold.**

## Fix before it goes out

1. **The one a careful reader would laugh at. The hall's exam passes the very robot it is meant to catch.** The pass mark is 45% of the work (report:757, page:649). The hall is "worth its price" because robots that stall at 60% would sink $3.1 billion of factories (report:776, page:658). A robot at 60% passes. Also, 7 of those 11 plants, $2.2 of the $3.1 billion, make sofas, and the hall never tries a sofa (report:764 puts that in the big center). All later factories wait for the first two anyway, so what a fail at 45% saves is those two, $276 million. On that, with the report's own guess that half would be lost, the hall pays if a fail is likelier than 49 in 100, not 4 in 100. *Cheapest fix:* add a second, higher mark for plastic boxes before the later plants, and drop "worth its price" and "over 4 in 100". Source: `center_chapter.py:5` and `:30`, `web/index.html:183` and `:186`.
2. **The tax can't pay for something that must be finished before the tax starts.** report:772 says Ohio's $160 million "could come from the megalopolis tax". That tax starts in January 2035, and only once the tests have passed (report:279, page:615, pitch:19). The center opens in 2033 and runs those tests. *Fix:* say it needs other state money. `center_chapter.py:26`.
3. **A car that just meets the plan's own target fails the loop test 95 times in 100.** The target is one breakdown in 300,000 miles (report:231). The test is none in 900,000 (report:762, page:651), and digging waits for it. Starting over after each breakdown, such a car needs about 2.8 years on average, not "about 5 months". So "moves no date" (report:779) is too strong; the center's own report already has the answer coming late in 11 of 100 draws. *Fix:* say how much better than the target a car must be: about 1 in 3 million miles to pass 3 times in 4. Or allow a few breakdowns over more miles. `center_chapter.py:10` and `:33`.
4. **Interest on a loan the plan doesn't have.** report:778 values the loop by "$305 million of interest a year". report:630 says "there is no loan", as do page:615 and pitch:11. *Fix:* "$6.1 billion standing idle, worth $305 million a year at 5%". `center_chapter.py:32`.
5. **The hall's "no" is wired to nothing.** page:649 says that without 45% "no factory should open". The order of work lets the two factories go on one thing only: "stores sign for 70% of three years of goods" (page:406, report:477). *Fix:* add the hall's test to that gate. `work/lead/china/chain.py:83`.
6. **Both factories, or one?** "Only if the first two factories pass" (page:172, page:651, report:753) against "at least one of the first two factories has passed" (page:425, report:482). By our own sums that is 33 against 63 in 100. *Fix:* "at least one" everywhere.
7. **The hall opens before its own law.** It opens in 2028 "only if a law names who runs it and who pays" (page:402, report:476). The sheet guesses that law for 2029, 2028 to 2031 (`center_opens`). *Fix:* start the hall on a contract, or move it to 2029.

## The same thing told with two numbers

8. **15,000 a day.** report:64: "Tested at 15,000, which stays on time if one box in ten leaves the rush." report:211 and :214: 9 of 1,152 days fall under 95%, and "even one in six leaves a day just under". The files agree with the second. `report.py:62`.
9. **The second train yard.** 1,600 boxes a day for about $350 million (page:384, page:432, report:468, report:547) against a yard for 1,000 a day at $281 million (page:526, report:552).
10. **Room in today's yard.** "Four full-size factories" (page:383, report:468) against "5 or so" (report:448, report:547). The sum gives 4.6, so four fit. report:547 also says the import warehouses "already need nearly all" of that room, while report:468 gives it to the first park.
11. **The 24 factories' containers.** 746 a day on their card (page:122) against 870 in the list (page:470). Same boxes: one is spread over 350 days a year, the other over 300. Nobody tells the reader. The blind checker caught this same slip on the steel mill (report:702).
12. **What upkeep needs.** 1,110 containers a day (page:615) and, nine lines on, 820 (page:624). The 820 needs a port at both ends of every trip. Say so. `web/index.html:160`.
13. **300,000 lock joins.** On rigs in 2027 for $9 million (pitch:17, report:577, report:747) and again in the 2028 hall (page:401, page:649, report:476, report:759). If it is one test, give it one date. If the 2027 run does it, report:779 can't count "whether the lock holds" as the center's gain.
14. **What the saving covers.** 35% of the public money in the blind-check table (report:698), 36% everywhere else (report:263, report:590). $162 of $444 is 36%.

## Traffic on the final heights

The whole table (report:209 to :212), 99.7%, 96.2%, 95.3%, 75 and 91%, 61 and 77%, the climbs, the wet rail and the dip near Cleveland match `work/traffic-final/`. Two slips:

15. report:215 says the longest wait at a junction is 7.5 minutes. That is the old route's. The final runs give 6.0. The sheet's `junction_wait_min` needs it too.
16. report:515 says a longer list ran "over the real hills" and came out 100% on time. Those were the old route's hills (`work/traffic-new/`). With a track shut that run gave 94.8%, under our own 95%. Say both. `sea_chapters.py:37`.

## My list of 16

Mended: 1 to 7, 10 to 13, 15 (but for point 12 above) and 16; the mail address no longer goes to the public copy. 14 is mended too: the steel price ($1,415), the Texas mill's 3 million tons and the robot count now stand on pages that say so; I opened all three. Still open, all mild:

- **8, words.** Three headlines still tell it as done: "Made in Ohio for less than China" (page:182), "Goods made here for less than China" (pitch:6), "goods made in Ohio for less than in China" (`public_readme.md:17`). Nothing has been made. "Could be made" is enough.
- **8, sofas.** "Just miss our mark" (page:268, report:416, report:594) is fair for plastic boxes, 74 in 100 against 75. Sofas stand at 61.
- **9.** Sofas "today pay 42.3%" (page:348, report:393, report:456). The wood tax goes up on January 1, 2027, a week from now. Only the source list says it (report:860).

## Right

21 main facts (the bill, the tax, homes, cars, stands, jobs, savings, steel, the sea line, the center) read the same everywhere and match the sheet. Every number in chapter 22 and on the page's last section matches `work/research-center/center.json`. The law does ask others for half or more of a federal manufacturing center (15 U.S.C. 278s (e)(7), opened).

## Not checked

The words inside drawings and 3D scenes, the numbers that change with the page's buttons, the other sources of the research center's report, and `public_readme.md` beyond its headline and its lines on the center.
