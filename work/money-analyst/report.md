# Money: what it costs, what it saves, who pays

**Answer.** If the public pays for the line, a box costs **$265 against $523 by truck, 49% cheaper**, at 10,000 boxes a day with a port at both doors. If the boxes must pay for the line, a box costs **$718, 38% dearer**. The bill is **$24.8 billion** ($16.9 to $45.0 billion). At 10,000 a day the savings cover 62% of what the public part costs each year. We can name 92 boxes a day, and that is a guess.

Rerun: `python3 costs.py` (all sums), `python3 check_money.py` (the proof lines). Inputs and links: `sources.csv`. One page for the governor: `governor_table.md`.

## The three prices, side by side

One box, 135 miles on our line or 122 by road. Middle, with low to high in brackets. (a) is running cost only, line, power and ports given by the state. (a+) also pays back the ports. (b) pays back everything at 5% interest.

| Boxes a day | (a) | (a+) | (b) |
| --- | --- | --- | --- |
| 92, whole line | $6,948 | $7,026 | $52,523 |
| 1,000, whole line | $796 | $856 | $5,102 |
| 1,000, I-71 only | $365 | $425 | $1,812 |
| 6,000, whole line | $261 | $305 | $1,041 |
| **10,000, whole line** | **$222 (187 to 262)** | **$265 (227 to 307)** | **$718 (572 to 940)** |
| 15,000, whole line | $208 | $250 | $566 |

**The truck:** $523 to the trucker (441 to 627). $692 to a shipper (587 to 834). Driverless, $471 at the [$0.85 a mile](https://www.investing.com/news/transcripts/aurora-at-goldman-sachs-conference-driverless-trucking-shifts-to-scale-93CH-4897020) Aurora expects to charge, and $358 (296 to 437) if that falls to $0.25 (guess).

## cheaper_pct, each case named (10,000 a day, against the trucker's own cost)

| Case | Low | Likely | High |
| --- | --- | --- | --- |
| (a) port at both doors, average trip: **the sheet's number** | 46 | **58** | 67 |
| (a) the six named flows, 106 line miles | 50 | 61 | 69 |
| (a+) ports paid back: **the number I would quote** | 37 | **49** | 60 |
| (a+) city ends by truck, with swap yards ($350 a box on average) | 18 | 33 | 46 |
| (a+) city ends by truck, no yards ($430) | -1 | 18 | 34 |
| (a+) one ordinary truck leg on every box | -25 | -1 | 20 |
| (a+) for light goods, by the pallet (our 20 against a truck's 26) | 17 | 34 | 48 |
| (b) everything paid back | -89 | -38 | -3 |

A box that ends in Cleveland or Cincinnati costs $400 with a swap yard and $527 without. **The target is met only when the public pays for the line and no ordinary truck leg is needed.**

## Break-even, boxes a day

| Stage | Covers its upkeep | Half paid by grants | All paid back (cheap to dear build) |
| --- | --- | --- | --- |
| 1. Test siding, 12 cars, $106M | never | never | never: it is a test |
| 2. Borrowed track, 53 cars, $156M | | | 241 (108 to 863); 109 at a shipper's price |
| 3. I-71, 227 miles | 505 | 2,503 | **4,410 (3,215 to 7,467)** |
| 4. Whole line, 695 miles | 1,545 | 8,061 | **14,198 (10,365 to 24,030)** |

- To be 25% cheaper with the line given and ports paid back takes 905 a day on I-71, or 2,772 on the whole line.
- **No version pays its way on the freight we can name.** The closest is stage 2, on track that already exists: 241 a day against 92.
- The smallest *new* line is one track, 15 to 45 miles, between two plants, run on the two batteries with no strips. It needs about 610 boxes a day from that one pair. Our biggest named pair ships 27.

## Who pays

The user says Washington and the people will back it. I use that as the base case. I found no page that commits a dollar.

- **Boxes** repay the cars and ports, $3.4 billion. **The public** pays the line, power and tests: $21.4 billion.
- **A split to aim for (guess): half federal, half Ohio bonds**, $10.7 billion each. Ohio's half costs $696 million a year for 30 years, **$59 for each Ohioan a year** (41 to 107). With no federal money it is $117. With 80% it is $23.
- **How that compares.** Our federal half is 6.5 times the [Brent Spence Bridge's $1.635 billion](https://enotrans.org/article/biden-administration-gives-1-6-billion-for-bridge-project-sought-by-mcconnell-portman/) and close to the [$12 billion](https://www.cbsnews.com/newyork/news/gateway-tunnel-project-funding) for the Hudson tunnel, part of it loans. It needs its own act of Congress.
- **Ohio's limit.** State debt payments may take [5% of the general fund and lottery money](https://codes.ohio.gov/ohio-constitution/section-8.17); they take [2.23%](https://www.ohiotreasurerbonds.com/the-state-of-ohio/i630). Our half would use about 55% of the room left.

| Federal program | Alive in December 2026? | What it could do |
| --- | --- | --- |
| [BUILD grants](https://www.hdrinc.com/node/11694) | Open to February 28, 2027 | $25 million at most; $145 million for the whole country. Fits stage 1 |
| [RRIF rail loans](https://www.law.cornell.edu/uscode/text/49/22402) | The law stands, and states may borrow. $35 billion limit nationwide | A loan, at the Treasury's rate or above |
| [Mega grants](https://www.law.cornell.edu/uscode/text/49/6701) | [Extended to March 19, 2027](https://www.govinfo.gov/content/pkg/BILLS-119hr1520enr/html/BILLS-119hr1520enr.htm), but [cut by half or more](https://www.hklaw.com/en/insights/publications/2026/12/the-36-billion-cliff-push-restore-transportation-funding). I found no open round | Up to 60% of a freight rail project, 80% federal in all |

## Driverless trucks

**Yes, they probably beat us, and before we open.** Aurora expected about 200 by the end of 2026; I-71 opens in 2039. My guess is Ohio by the early 2030s. We still win by 26% (6 to 43) if the line is free and both plants have ports. With swap yards it is a tie (2%). With one plain truck leg we lose by 47%. With the line in the price we lose by 101%.

## Beyond freight, at 10,000 a day

- 545 million truck-miles a year come off the roads. Less road wear, crashes, jams and noise is worth about $87 million a year ([federal rates](https://rosap.ntl.bts.gov/view/dot/13475/dot_13475_DS1.pdf), year 2000 dollars). The road fund loses about $39 million in diesel tax.
- **Jobs cut both ways.** The line needs about 1,407 people to run and 5,571 to build. About 6,300 truck-driving jobs are at stake. The case for jobs rests on new plants, and I can't prove any.
- The mega projects (a plan, not shippers): 548 more boxes a day would cut the all-in price by $21 a box ($6 to $42).

## What matters most, and what worries me

1. **Freight.** At 1,000 a day on the whole line we lose money on every box even with the line free.
2. **The guesses that move (a+) most:** how often trucks run empty (46% to 65% cheaper), the car's price (59% to 47%), and track upkeep (58% to 49%). Get a real car quote first.
3. **Superconducting all the way** adds about $457 a box, if 695 miles cost what the 227 do for each mile. One superconducting mile is already in the price.
4. **Interest is nearer 5% than the 4% others used.** [State bonds paid 4.7% to 5.1%](https://www.hennionandwalsh.com/other-investments/municipal-market-yields/) on December 24.

**Left out:** interest while building, price rises, land for ports, the trucks' answer to our prices. The I-71-only cases assume trips as long as the average. **Not opened, search summary only:** Ohio's population and the diesel tax. Ohio's $46.1 billion general fund and the Hudson loans come from ChatGPT's notes. The engine's price is still a guess.
