# Page test, Dec 25 2026, 21:13 to 21:42

Tested: `web/index.html` as served at localhost:8765. All 26 files of the page were the same at the end as at the start (`tested_version.txt`).
Pictures named below were kept in a temporary folder outside the project (`probe.js` says where).
Browser: hidden Edge, light and dark, with touch under 500 px. No real phone was used.

"Smallest change" is a suggestion. I changed nothing. Five of them (findings 1, 3, 8, 11, 12) and the white ring on the car's buttons (15) I tried in the hidden browser only, and they did what they should (`s_fixes.js`).

## Broken

### 1. The map answers off the screen (phones)
- Section `#day`, 390x844, 390x700, 320x640. Pictures `F_tap_390_700`, `F_follow_390_700` (both in `SF_1`).
- Saw: with the map in the middle of the screen I tapped it. The answer (`#mapsay`) was 0% on the screen at all three sizes. It sits 508 px under the map at 390 and 528 px at 360, below the key, six buttons and five numbers. Nothing on the map shows which place was picked, so a tap looks dead.
- Same for "Follow a box": when that button is at the foot of the screen, 3% of the map shows at 390x844 and 0% at the other two. With the map out of view the clock also stops (07:06 stayed 07:06 for 4 seconds), so the text says "leaves at 07:18" and stays there.
- Should be: tap, and see the answer.
- Cause: `web/index.html:111` (the answer line is in the second column) and `web/map.js:115` (Follow doesn't bring the map back).
- Smallest change: move `<p id="mapsay" ...>` from line 111 to right after the `<canvas id="map">` on line 107. In `map.js:115` add `cv.scrollIntoView({ block: 'center' })` to the Follow click. I tried the move in the browser at 390x700: 69% of the longest kind of answer (a mega project) then shows with the map in the middle, against 0% now (`X_mapsay`).

### 3. "Only if: ohio signs a lease"
- `#beat`, "What comes first", year 2028, every width. Picture `S390_5`.
- Cause: `web/china.js:40` makes the first letter small, also for names. "Congress" has the same risk.
- Smallest change: in `china.js:40` use `/^(Ohio|Congress|Washington)/.test(q.gate) ? q.gate : ...`.
- Same list, 2047: "Only if: the loop starts only when the boxes ... " says it twice. Cause: `work/lead/china/chain.py:97`. Start that text with "The boxes riding and signed pay for running both lines, ...".

## Fix it: numbers that disagree

### 4. "Try your own numbers" promises more than the rest of the page
- `#brief`, every width. Pictures `S390_10`, `G1280_brief`.
- Saw: it opens at 3,300 containers a day with $246 million left after upkeep. The number sheet (`first_line_carries`) and `pilot.json` say everything built is 3,326 a day on the first line, and that leaves $174 million (86 to 275). At 4,500 the tool shows $364 million left, so about $446 million earned. `#five` says all 4,520 earn about $298 million there. With the line's price in, the tool says −$25 million at 4,500; `#five` says the list gets to 62% of what is needed.
- Why: the tool gives every container the average trip ($330 each). The containers we can count go shorter trips and leave less.
- The tool's own sums are right: see "What works".
- Smallest change: at `web/index.html:200` add "It treats every container as an average trip of 122 miles. The ones we can count go shorter trips: everything in this plan, 3,326 a day on this line, leaves about $174 million."

### 5. "The line itself" has two prices
- `#cost`. Pictures `S390_8`, `SG_1`.
- Saw: the bar "The line itself" says $21 billion. Below it: "The containers pay for the cars and the ports. That leaves $23.2 billion for the line itself."
- Both sums are right (`work/lead/money5/money5.json`: line 20.8, public part 23.2). The second one also holds the power stations and the tests.
- Smallest change: `web/index.html:153`, "That leaves $23.2 billion for the line, its power stations and the tests."

### 6. When the research center may open: two rules
- `#mega`, card "Public research center": "only if the first two factories pass their test". `#center` and the order list: "at least one of the first two".
- By our own odds these are very different: 33 against 63 in 100.
- Cause: `web/mega.json:10`. Smallest change: "only if at least one of the first two factories passes its test".

### 7. The first line's upkeep needs 820 or 1,110 containers
- `#five` (`words_page.txt:381`) and the order list (`:432`) say "about 1,110 average boxes a day". The tool says "from about 820" (`:681`).
- Both are right: 820 with a loading spot at both ends, 1,110 with short truck trips at the city ends. The first two places don't say so.
- Smallest change: add "with short truck trips at the city ends" after 1,110 in both.

### 8. "−$0 million"
- `#brief` tool, 11 of the slider settings. Example: ports, trucks 20% cheaper, 1,200 a day.
- Cause: `web/index.html:227`, `mil` looks at the sign before it rounds.
- Smallest change: `mil=v=>(v=Math.round(v),(v<0?'−$':'$')+Math.abs(v).toLocaleString('en-US')+' million')`.

### 9. A test that no longer fits the plan
- `#tests`: "I-71 runs with the engines off". The car has no engine now. Label from `spec/check.py:121`.
- Same list: "31 %" has a space, the rest of the page writes "31%" (`web/index.html:224` or the tests line in `web/build_facts.py`).
- Two more leftovers of the old car, for a reader who never saw an engine: "They sit where the engine was" (3D model of the two cars, `web/scenes-more.js:93`) and "where the diesel engine used to be" (name tag Battery 2, `web/build_facts.py:14`).

## Fix it: looks and use

### 10. Real names come before "nobody agreed"
- `#day` and `#plan` show Whirlpool, Lockheed Martin, RTX, Amazon, Port Newark, Rickenbacker and more. The words "None of the companies named here has agreed to anything" come later, in `#mega` (line 119), and speak of companies only, not of ports or agencies. The Whirlpool card and the Amazon model never say it.
- Smallest change: add to `web/index.html:106` (under the map's heading): "It is only an idea. No company, port, city or agency named here has agreed to anything."

### 11. Eight headings stick to the block above
- `#day`, `#mega`, `#beat`, `#five`, `#sea`, `#tests`, `#cost`, `#brief`, every width. Pictures `SG_1`, `SG_2`, `SG_3`. Measured: 0 px of space. The others have 40 to 46 px.
- Cause: `web/index.html:34` (`main section{padding:44px 0 8px}`) loses to line 18 (`.wrap{padding:0 18px}`).
- Smallest change: after line 34 add `main section.wrap{padding-top:44px;padding-bottom:8px}`.

### 12. City names cut off on the small map, 320 px
- `#cost`, branch map. Picture `V320_branchmap` (`SV_1`): "Cleveland" loses part of its d, "Dayton" part of its D. Fine at 360 and up.
- Measured: Cleveland 3 px over the right edge, Dayton 5 px over the left.
- Cause: `web/branches.js:9`, margins of 22 and 12 px. Smallest change: `left = small ? 34 : 78`, and `(W - left - (small ? 24 : 12))`. Tried in the browser: both names then fit with 2 and 4 px to spare. 30 and 20 is just too little.

### 13. Map with several layers on: names over names
- `#day`, 390. Picture `P_all` (`SP_2`, third): "Iron plant" under "Lorain", "Second train yard" under "Rickenbacker", "Car plant, food and drinks" under "Cincinnati". One layer at a time is clean.
- Cause: `web/map.js:120` lets all six be on. Smallest change: when one goes on, turn the others off.

### 14. With 3D off, the page keeps saying "Loading"
- `#top`, `#plan`. Picture `SN_1`. The box says "This phone or browser can't show 3D", but "Loading the car…" and "Loading the model…" stay for good, and 5 + 26 buttons do nothing.
- Cause: `web/car3d.js:91` and the catch in `web/world.js:27`.
- Smallest change: in both, empty `#say` / `#wsay` and add `disabled` to the buttons.

### 15. The keyboard's focus ring is nearly invisible on the red parts
- `#top`, `#plan`. Picture `A_ring_pick`. Blue ring on dark red: contrast 1.4 to 1.8 to 1. It should be 3 to 1 or more. On white parts it is fine (7.1).
- Cause: `web/index.html:17`. Smallest change: add `#deck :focus-visible,#wdeck :focus-visible,#world :focus-visible{outline-color:#fff}`.

### 16. The state map's squares are small and faint
- `#beat`. 23 px wide at 320, 27 at 360, 29 at 390, with 11 to 12 px letters. A finger wants about 44. White on the middle blue is 3.97 to 1 in light and 3.2 to 4.4 in dark; small text wants 4.5.
- After a tap nothing marks the state you picked.
- Cause: `web/index.html:78`. Smallest change: darker blue at the low end (`calc(50% + 50%*var(--n))`), and `aria-pressed` plus an outline on the picked one.

### 17. Words a reader can't know
- "Swap yards" is never explained and has three names: "swap yards" (`#cost`, `#five`), "City-edge yard" (3D button), "short truck trips at the city ends" (tool).
- Not explained where first used: superconducting (nuclear card), megawatts, "3-2-2 rotation" (`index.html:129`), slag and "net zero on the books" (`:131`), siding, kilowatt-hours, center of gravity.
- "The loop" and "the first line" are used in `#five` before `#cost` says what they are.
- "Port" means a loading spot at a factory and also a harbor. "The containers pay for the cars and the ports" (`:153`) can be read as harbors. Use "loading spots" for the first.
- "Box" and "container" are mixed, sometimes in one paragraph.

## Note it

18. Same thing, slightly different numbers: 4,522 (factory slider) and 4,520; factories 746 a day (card, 350 days) and 870 (`#five`, 300 working days); mill 460 and 456 containers, 690 and 689 people; chips 85 and 84; second train yard $350 and $354 million; chain odds "35 in 100" and "1 in 3 at best"; fire tracks "27 to 29" and 28 on the sheet.
19. The tool has sliders only, in steps of 50. You can't choose 1, 92 or 4,520. Good side: nobody can type a wrong value.
20. The time slider in `#day` is 32 px high (`index.html:43`); the other four are 44. The time slider and the containers slider read out as bare numbers ("427") to blind readers. Set `aria-valuetext`, as the other three do.
21. Day map: the robot-arm pictures (the factory parks) have no name and are not in the key. "Chip plants" touches "Mingo Junction" at 390 (`SG_3`).
22. "See it in 3D" jumps far up the page and there is no way back. The keyboard's focus stays below, on the button.
23. `#beat`: the chance behind each kind of goods is only in a hover hint. A phone never shows it.
24. `#plate` at 320: "13 ft 4 in", "508 hp" and "67,200 lb" stick out up to 10 px past their lines (`SV_1`). Still on the screen.
25. The 3D title breaks as "I-" / "71" at 390 (`SM_1`). Use a non-breaking hyphen in `web/scenes-line.js:4`.
26. None of the five car buttons is marked as on at first (`aria-pressed` missing until the first tap).
27. The page is about 44,000 px tall at 390, some 52 screens, 8,400 words, with no list of sections.
28. `web/branches.js:16` draws even when its box is 0 px wide and then logs "negative value" errors. I saw it only while my tool took pictures. Guard: `if (host.clientWidth > 60 && ...)`.
29. "Look inside" showed no part names once, right after one of my pictures. In 33 more tries and 10 turns of the phone they always showed. I think it was my tool.
30. `favicon.ico` is missing (404).

## What works

- **Widths** 320, 360, 390, 768, 1280 in light, and 320, 390, 1280 in dark: nothing wider than the screen, no text over text, no empty number spots, no NaN, undefined, null, "$-" or "$$". Tables fit at 320 (`SV_1`).
- **Dark look:** there is one and it follows the phone's setting. Readable (`SG_3`).
- **3D:** all 26 models opened one after another at 390 with no error, all names visible and none overlapping. Tap a name, open the model, back, hide names, zoom, arrow keys, Enter and Space all work. A finger can still scroll the page over the 3D.
- **Car:** locks to a second car, slides the box off, shows sizes, looks inside.
- **Map:** runs, pauses, three speeds, time from 00:00 to 23:59, all six layers, follow a box.
- **Income slider:** $50,000 pays nothing new, $160,000 nothing, $175,000 $877, $10,000,000 $590,377.
- **Factory slider** at 0, 2 and 100, and all 24 mixes of the China buttons give sensible sentences.
- **Tool against its own script:** every value matched the sum to the rounded million. Against `pilot.json`, containers a day → left after upkeep, $ million:

  | Set to | Tool | pilot.json (for) |
  | --- | --- | --- |
  | 0 | −81 | −81.2 (0) |
  | 92 → goes to 100 | −71 | −71.9 (92) |
  | 4,520 → goes to 4,500 | 364 | 370.3 (4,520) |
  | 10,000 | 909 | 918.1 (10,000) |
  | 1,000,000 → stops at 10,000 | 909 | |
  | minus 50 → goes to 0 | −81 | |
  | empty or letters → goes to 5,000 | 414 | |

  The last four can only be set by a script, not by hand. The upkeep points fit too (820; 1,110; trucks 20% cheaper 1,200 against 1,190). Biggest gap: trucks 40% cheaper with truck trips at the ends, 7,800 against 7,150.
- **Numbers:** tax, dates, jobs, prices, the branches card, the 90-day trial and the research center all match their data files.
- **Keyboard:** 143 stops, every one reachable, no trap. All buttons and drawings have a name.
- **Reduce motion:** the map waits for Play and the 3D stands still.
- **3D off, or outside files blocked:** all words, the map, the charts and the tools still work.
- **Owner's name, email or folder names in `web/`:** none found.

## Weight

- First load: 30 files, 2.0 MB as this server sends them (it doesn't pack them). The page's own files are 1.82 MB, or 0.70 MB packed. `data/trips.js` alone is 1.04 MB (0.46 packed) and is only needed by the map.
- First words after 0.4 s on this laptop. With the processor slowed 4 times and a 1.6 Mbit/s line: first words 0.6 s, everything 11 s.
- Memory: 26 MB of script memory after loading. It rose to 405 MB while I opened all the models in a row, then fell back to 35 to 80 MB.

## Not tested

- A real phone, Safari or Firefox, and a real screen reader.
- Graphics memory on a phone. The 405 MB above is script memory only.
- The models one by one at other widths. All 26 at 390, only two at 1280, none looked at closely at 320.
- Whether the numbers in the data files are right. I only checked that the page shows them.
- The live public copy of the page. I looked at localhost only.
