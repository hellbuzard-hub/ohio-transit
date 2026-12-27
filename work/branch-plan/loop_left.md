# Where the loop still shows

You mended most of my first list while I was still working. I looked again on December 26, 2026 at 04:34. 2 places are left:

| Place | Now | Change to |
| --- | --- | --- |
| `web/scenes-ohio.js:60` | the old scale model has carts through Lima and Findlay and a label "The rest of the loop". Only worldtest.html loads it, and the report no longer shows its picture | leave it, or drop the file |
| `docs/plan.md:8, 10` | stage 2 borrows a loop by way of Springfield, Lima and Toledo, stage 4 closes it | stage 4: the two branches, 110.5 miles, dug from about 2041. Stage 2 is yours to choose |

Your newest `report.py` and `pitch.py` run to the end on the new sums, and no check of theirs fails. I also searched the finished report for loop-era numbers. Only history and the first line's own numbers came up.

You also rebuilt the page's data after the copy (`facts.js`, `life.js`, `trips.js`), so nothing is left to run.

## "Loop" that may stay

History, right as it stands, or the research center's own test loop:

- `web/index.html`: 146, 147, 148, 155, 196, 198
- `web/flat-test.html`: 146, 147, 148, 155, 196, 198
- `web/branches.js`: 1, 14
- `web/build_map.py`: 64
- `web/build_facts.py`: 21, 92, 93
- `work/lead/report/branch_section.py`: 1, 3, 7, 21, 22, 23
- `work/lead/report/kit.py`: 309, 320
- `work/lead/report/report.py`: 45, 271, 277, 352, 353
- `work/lead/report/center_chapter.py`: 11, 20, 22, 25, 35, 36

`web/scenes-*.js` use the word for moving pictures and for the test loop. `web/mega.json` doesn't use it.

## For `work/lead/stale.py`

Old numbers to hunt for. The table that sets the loop beside the branches may keep them.

```python
"$27.0 billion": "bill, now 14.2",
"$27 billion": "bill, now 14.2",
"$24.5 billion": "likeliest bill, now 13.0",
"$20.8 billion": "the line itself, now 9.1",
"$5.9 billion": "cars, ports and power stations, now 4.8",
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
"164 miles": "branches, now 110.5"
```
