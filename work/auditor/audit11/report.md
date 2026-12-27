# Audit 11: two branches in place of the loop

December 26, 2026. Every sum is in a script in this folder.

**Yes, the new plan holds on paper.** I worked its main sums again from the inputs with my own code. I land within 2% on the main dollar figures and within a point on the percentages. Nothing here stops it. **The biggest worry:** nothing is signed, and 54% of what the branches earn comes from one steel mill nobody has agreed to build. By the plan's own rule the branches wait for that mill, so all five cities are joined about 2048, not 2043.

## What is wrong, most serious first

1 to 9 are "fix it". 10 and 11 are "note it".

1. **10,000 boxes a day was filled up, and nothing people read says so.** Only 57.6% of the loop plan's trips still have track and beat a truck. The rest were multiplied by 1.689 (`work/lead/legs/nets/plan_10000.json`). So chapter 11, "the line would have to win about one in five of the trucks on I-71", is the loop's number. Right: **one in three** (5,118 boxes a day on an average mile, 15,462 trucks; the state's own road table gives me the same count). Of the trucks whose goods fit a box it is about 8 in 10, not 5 (guess). The 27% rests on this load. With the 5,760 boxes that are left I get 22%. Fix: say so in chapters 1, 10 and 11 and on the page.
2. **Cleveland's port, the busiest, stands in two places.** 4,448 of the 10,000 boxes start or end there. The sums and the page's map have it at mile 227, where the Toledo branch now leaves the middle of I-71. I found no study that draws a yard or prices an exit there. The film's land search allows no yard inside I-71, so `web/data/life.js` has it at mile 210.9, 29 miles from downtown, not 14. The film says Cincinnati to Cleveland is 207 miles, the report 227. If the film is right, the average box costs me $403, not $386, and is 24% cheaper, not 27: the target fails (truck speed is my guess). Fix: pick one spot for film, map and sums.
3. **"All five cities joined: 2043" breaks two of the plan's own rules.** `web/index.html` lines 154 and 160, chapter 10's table, Figure 26, sheet `branches_open` and `ready_10000`.
   - The branches are dug when signed boxes pay their upkeep, $40 million a year. With the mill at 3 of 10 million tons the list brings $34 million. The full mill runs in 2046; digging and trial runs take 2.3 years. Right: **about 2048**, as chapters 10 and 16 say themselves. 2043 needs the mill's buyers to sign by 2041.
   - "Every cart built: 2043." At 750 a year, 2,655 of 4,333 exist by then. Right: **2045.6**; the film builds its last cart in January 2045. The two fast columns use this rule (`work/lead/fix3/fixes.py` line 125), the likely one (`work/lead/route/dates.py`) doesn't.
4. **"About 3,090" boxes in sight still counts the loop's towns.** Chapters 1 and 11, Figure 1, the page's worries. By the plan's own pattern of towns about 2,300 have track at both ends and 2,170 beat a truck. `work/branch-plan/report.md` line 43 says "First line only, unchanged". It isn't. The strict 3,970 is right.
5. **The page's map gives 21 of 25 factories a wrong distance** (`web/data/facts.js`, `plants`, measured to the old route). Cleveland Works "1.4 miles from the line" is 12.6, Goodyear Findlay "0.7" is 35, Mingo Junction "2.6" is 83. Chapter 11's "Thirteen of the twenty new sites" within a mile is ten. Fix: measure to today's lines in `web/build_facts.py`.
6. **Chapter 10: "With no federal help it wouldn't fit."** It would: 2 × $343 million is 54% of the $1,276 million of room, 77% in the high case. Only the loop didn't fit.
7. **"Only 35 of those still have our track at both ends"** (chapter 11, pitch, page). None does: the plants stand 8 to 14 miles off. Right: "go between two towns with a port of ours".
8. **"90 of 100"** in the pitch and `public_readme.md` has lost its condition: every project built, the whole mill too. With the mill at 3 million tons it is 32.
9. **Driverless trucks.** Chapter 10, "$358, and with swap yards that is a tie"; chapter 13 and `web/data/china.js`, "about what our line does". Ours is now $388: $30 dearer.
10. **Old numbers.** Chapter 20, "at 26% or less": 31%. Chapters 9 and 21, "537 million miles", "157 people": about 521 and 129. Chapter 11, line miles 143, 127, 70: 147, 112, 60. Chapter 7, Figure 14 (11,970 amps, 21 cooling stations, 47 transformers) fights the table under it (10,974, 19, 45). Both use an old January peak, 140 megawatts, not 214.
11. **Small.** Chapter 6, "Homes to buy, 12 + 3, side tracks": "Homes to buy, 15 side tracks". Page: Whirlpool "4 miles south of the line" is 2.6; Lorain's iron by truck, "25 miles", ends when the branch opens. Film: "Door to door it took" is port to port. Its cart works at Jeffersonville is in no report; `work/build-planner/report.md` wants it near Springfield, which has no track now.

## My numbers beside yours

| | Mine | Yours |
| --- | --- | --- |
| Whole bill, $ billion | 14.2 (10.1 to 20.2) | 14.2 (10.1 to 20.2) |
| Public part, $ billion | 10.5 (7.5 to 14.9) | 10.5 (7.6 to 15.1) |
| Years of the tax | 2.9 (1.9 to 4.7) | 2.9 (1.9 to 4.7) |
| Upkeep, whole line, $ million a year | 121 (87 to 162) | 121 (87 to 162) |
| 3,970 boxes earn, $ million a year | 314 (214 to 433) | 314 (213 to 433) |
| Branches bring in, upkeep, left | 58.5, 39.5, 18.8 | 58, 40, 19 |
| They pay their way; mill at 3 million tons | 90%; 32% | 90%; 32% |
| Truck trips at Dayton, Toledo, $ million | 6.4, 9.0 | 6.4, 9.0 |
| Cheaper, 10,000 a day | 27% (11 to 41) | 27% (10 to 41) |
| Cheaper, 3,970 boxes | 17% (-3 to 33) | 16% (-3 to 33) |
| Empty truck miles needed for 25% cheaper | 30.6% | 31.1% |
| Trucks 16.7% empty: 10,000 a day; 3,970 | 12%; **0%** | 11%; not given |

At 10,000 a day the chance of 25% cheaper is 60%.

## What holds

- `spec/check.py` gives 11 of 12 and `spec/extra_checks.py` 24 of 35, as claimed. I mark "25% cheaper" doubtful, because of 1 and 2.
- 90 of 100 stands even when the box counts vary too (92, some ranges my guess).
- The film's test passes. Its weights, speeds, minutes and bridge heights match the sheet, and it says it is a play.
- The branches' miles, stops, hours and straight-line distances hold.
- Every company and agency reads as our idea, not their promise.
- Four sources opened, all right: truck cost a mile, 16.7% empty miles, Ohio's 2.23% debt share, the state's truck counts.

## What I did not check

The proofs behind the lock, port and crash targets. The traffic and power runs (read, not run). The car's physics and the China sums. The guesses themselves: prices, box counts, the odds of the seven yeses. Other source links. The 3D pictures. The land.
