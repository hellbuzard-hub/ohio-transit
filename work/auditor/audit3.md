# Audit 3: the sea line, the big list, the ports

**Answer.** The scripts run and print what the reports say. But two headlines are too rosy. The list probably doesn't pay back Ohio's half, and train plus our car isn't shown to cost half what a truck does.

"Page" is work/lead/settle6/new.json. "Sheet" is spec/numbers.json.

## What is wrong, worst first

| | What | Where | Right value | How sure | What it moves |
| --- | --- | --- | --- | --- | --- |
| 1 | The list "pays back Ohio's half with some to spare". Four faults, a to d | page `fiveafter`; sheet `list_earns_musd` | **$240M a year, not $402M**; 3,680 boxes, not 4,680 | Likely; a and b use guesses | 122% of Ohio's half becomes **73%**; 74% of I-71 becomes 45% |
| a | Every box that *could* ride is counted as riding | total.py line 11 | A quarter, as the sea line's own sum has it | Share is a guess | Alone: 107% of Ohio's half |
| b | A heavy box replaces 1.33 truckloads. That's steel in a box van | flows.py line 9 | 1.22 on an open trailer. About 0.9 for coil, which Ohio permits up to 120,000 lb | Law sure; 0.9 a guess | Alone: 109% |
| c | Nobody pays for Lorain's 24 miles of loop | total.py | About $50M a year; its iron earns $43M | Fairly sure | Alone: 107% |
| d | Scrap counted as coil | mega5000.py line 252 | +467 boxes, not +542; 5,058, not 5,132 | Sure | Alone: 119% |
| 2 | $960 by train and our car, $1,840 by truck | sea-line report line 64; page `hub` | $1,000 to $1,700, against $1,900. The $742 is the railroad's average for all boxes everywhere, and our leg assumes 6,000 trips a day | No price found for this lane | Saving of 48% becomes 10% to 48% |
| 3 | 4,390 boxes a day only matches a truck | page `seapay`; sheet `sea_line_boxes_a_day` | To match the train: 8,800 to 24,000 | Fairly sure | 2 to 5.5 times harder |
| 4 | "Room for 250 more" counts lifts (a box on or off a train) | page `hub`; sheet `rickenbacker_start_musd`; sea-line and ohio-ports reports | 124 boxes in and back. The list already uses all but 17 | Sure | Halves it |
| 5 | Cleveland link: 1,070 boxes in sight | ohio-ports report line 30 | About 730, counted flow by flow. It needs 980 | Fairly sure | Chance it's enough: 38% becomes 6% |
| 6 | Rescue crew counted twice; interest while building not mentioned | sea_money.py line 16 | 4,345 a day; 4,740 with four years' interest, which the sheet does note for I-71 | Sure | Down 1%, or up 8% |
| 7 | 1,330 fit, 420 won: two units | sea-line report line 3; page; sheet | 1,630 boxes and 420, or 1,330 full trips and 350 | Sure | Little |
| 8 | "What works now" | sea-line report line 3 | Train, then a truck, $1,000. Our cars start about 2039 | Sure | Wording |
| 9 | Mountains at $19M a mile | sea-line report line 28 | Can't size it. The Turnpike's bypass there: $79M to $132M a mile | Likely too low | Each $10M a mile adds $1.5B |
| 10 | Imports, food and paper may be today's freight again | mega-5000 flows.csv | Up to 302 of the 865 | Can't tell | Up to $33M a year |
| 11 | Rescue tracks, stops, power: $3.2B | sea-line report line 34 | $3.8B | Sure | Nothing; total is right |
| 12 | 208,900 out of work is June's | mega-5000 report line 48 | 200,800, November | Sure | Nothing |

## Checked and right

- Route, 530 miles; heights; never over 3%; all four tunnels are needed
- Our car there: 12 hours, 2.0 kWh a mile, 45 mph up every climb
- The bill: I get $23.4 billion, they have $23.5 billion. Its prices match the engineers' own lists
- Splitting a trip's money by miles is fair, once someone pays for the loop
- Counts of iron, steel, car parts, drinks and imports
- Pages for Newark, Baltimore and Norfolk boxes, the $742, the 335,607 lifts, Seaway ships, state port tons, and trains on Cleveland's track
- No company or port is made to look as if it agreed

## Not checked

- The price by train from New Jersey to Columbus. I found none
- How many shippers would switch. Every share is a guess, mine too
- Philadelphia's page wouldn't open
- Cranes, land, airport limits, site power and water: re-run only, sources not opened

Scripts and links: RESEARCH_SO_FAR_3.md
