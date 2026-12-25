# Audit 3, notes as I went (December 25, 2026)

The short answer is in audit3.md. This file holds the working notes behind it.

## How to run my sums again

- `python3 work/auditor/audit3_hills.py`: road length, the 3% limit, which tunnels are forced. Writes nothing.
- `python3 work/auditor/audit3_car.py`: energy, time and battery on that road, in 100 ft steps. Writes nothing.
- `python3 work/auditor/audit3_money.py`: the sea line's bill, boxes needed, "what works sooner", the new flows. 200,000 random draws. Writes audit3_money.json here.
- `python3 work/auditor/audit3_flows.py`: the mill's coil, boxes that reach Cleveland, train yard room, overlap, truck loads, the biggest box counts. Writes nothing.
- `python3 work/auditor/audit3_totals.py`: the lead's own list with each correction put in, one at a time and together. Works in a throw-away copy.

I ran the project's own scripts only in a private copy, because several of them write files.

## Did their scripts run, and print what the reports say?

| Script | Runs | Prints the report's numbers |
| --- | --- | --- |
| work/sea-line/sea.py | yes | yes |
| work/lead/settle6/sea_money.py | yes | yes: bill 23,488, 4,389 boxes a day |
| work/lead/settle6/model.py, flows.py, total.py | yes | yes: 536, 118, 402 ($ million a year) |
| work/mega-5000/mega5000.py | yes | yes |
| work/ohio-ports/ports.py | yes | yes, but the report sets a "likeliest guess" (1,070) beside a "middle of the draws" (980). Like for like: 1,072 and 922, or 932 and 983 |

flows.py's top note says it reads three other tables and writes flows.json. It does not; total.py does that job.

## My sums against theirs

| What | Theirs | Mine |
| --- | --- | --- |
| Road, Columbus to Newark, miles | 530.7 | 529.8 from its own points; 544 to 546 from a road router |
| Spot heights | 8 tried | 8 match the USGS height service |
| Forced tunnels | 4 | 4: Allegheny, Tuscarora, Kittatinny, Blue Mountain |
| Tunnel miles | 2.75 | about 3.0 by the same cut limit; the Turnpike's own four add to 3.88 (6,070 + 5,326 + 4,727 + 4,339 ft) |
| Hours, battery low point, kWh a mile | 12, 36%, 2.0 | 12.0, 36%, 1.95 to 2.04 |
| Pull up a 3% climb at 45 mph, loaded | both packs hold it | 363 kW needed, 500 kW there |
| Bill, $ million | 23,488 | 23,440 (17,468 to 33,092) |
| Boxes a day to match a truck | 4,389 | 4,345 (3,075 to 6,309), crew counted once |
| with interest while building | not counted | 4,740 with 4 years (the sheet's way for I-71), 5,177 with 8 (guess) |
| Boxes a day to match the train | 16,000 | 24,038 (11,528 to 188,576) at $742; 8,771 (5,747 to 14,254) at the one lane price found |
| Boxes a day to match a driverless truck | 6,900 | 8,201 (5,555 to 12,585) |
| Train, then our 60 miles, $ | 960 | 997 at 6,000 trips a day on I-71; 1,338 at 1,700; 1,375 and 1,715 at the lane price |
| Truck all the way, $ | 1,840 | 1,901 (1,734 to 2,119); 2,116 at the contract rate of $3.58 a mile |
| Iron, steel park, car parts, imports north, drinks, boxes a day | 239, 103, 89, 57, 69 | 239, 103, 89, 57, 69 |

"Lane price": Chicago to Elizabeth, October 2026, contract, door to door, fuel in: rail $2,220.92, truck $2,813.88, 808 rail miles. I took its price a mile, 540 to 660 rail miles from Columbus (guess) and two truck legs of $180 to $350 (guess).

## The list that "pays back Ohio's half" (audit3_totals.py)

| Correction | $ million a year | Share of I-71 | Share of Ohio's half | Chance it covers that half |
| --- | --- | --- | --- | --- |
| as the lead has it | 402 | 74% | 122% | 76% |
| mill's coil without its scrap | 393 | 73% | 119% | 73% |
| trucks carry 24 tons, coil trucks more | 359 | 66% | 109% | 61% |
| 25% of today's freight switches, not all | 353 | 65% | 107% | 59% |
| Lorain's 24 miles paid for | 351 | 65% | 107% | 58% |
| all four | 240 | 45% | 73% | 16% |

- boxable.py calls the 1,240 "could ride". total.py line 11 counts all of them as riding. sea.py line 263 wins 10, 25 or 45% of what fits, when cheaper than a truck (guess).
- 22 tons a truck is a box van. An open trailer carries about 24 at 80,000 lb (guess; a truckers' forum in search results says 25.5). Ohio's coil permit goes to 120,000 lb: Ohio Administrative Code 5501:2-1-01(W).
- mega5000.py line 252 picks every flow with "coil" in its name. "steel scrap, riding back in the coil boxes" is one. Coil is 457, not 556 (the shared sheet says "456 out and 99 in").
- Lorain: 24 miles at I-71's cost a mile is about $57 million a year; the iron boxes bring the loop about $7 million.

## Boxes counted in two units

- sea.json: pool 1,630 boxes (563 + 784 + 283) = 1,332 end to end. Likely wins: 422 boxes = 347 end to end. The report's answer uses 1,330 and 420.
- Rickenbacker: (410,000 - 335,607) / 300 = 248 lifts a day. One lift is one box on or off a train. mega5000.py line 271 counts two for each box and uses 214.

## Cleveland

- 34.7% is Cleveland's share of all trips in the traffic simulation at 6,000 a day, not a count.
- Named flows that start or end there: 162. Plus 34.7% of today's freight and Amazon: 569. Together 731.
- Same dice as ports.py: chance it is enough 6 in 100, not 38.

## Pages I opened, and they say it

- Newark 8,897,531 TEU; Baltimore 1,113,309; Virginia 3,239,638 and 55 ft; Savannah 5,691,480; Charleston 2,565,297 (2025)
- Norfolk Southern 10-K, 2025: intermodal $3,009M over 4,055,000 boxes, $742. Every lane, rail part only
- Norfolk Southern, Rickenbacker: 335,607 lifts in 2025, about 410,000 after the next two stages
- Newark's train to Columbus 59 hours (PNCT); 25 hours in 2010 (BLE-T)
- Semmering tunnel 27.3 km, 4.2 billion euros; Allegheny tunnel 6,070 ft, $332M and $628M (2020 estimates)
- Turnpike's bypass of that tunnel: 3.8 miles, $400M, up to $500M by the time it is built (Pittsburgh Union Progress, January 2023): https://www.unionprogress.com/2023/01/08/turnpike-moving-ahead-with-plan-to-build-bypass-around-allegheny-tunnel-in-somerset-county/ . "More than $300 million" in Roads & Bridges, May 7, 2026
- Tunnel lengths: https://en.wikipedia.org/wiki/Tuscarora_Mountain_Tunnel , https://en.wikipedia.org/wiki/Kittatinny_Mountain_Tunnel , https://en.wikipedia.org/wiki/Blue_Mountain_Tunnel
- Truck tons: all ten figures on Shipixy. Two of them are on its New Jersey page, not the Ohio page the report links
- Seaway: 4,160 + 4,124 = 8,284 trips in 1973; 3,931 in 2025; 296 days open; Cleveland's boxes 1,114 tonnes; 740 by 78 ft
- Ohio Maritime Plan sheet, 2022 tons: Toledo 10.2, Cleveland 9.2, Cincinnati 13.5, Mid-Ohio Valley 13, Conneaut 2.9, Sandusky 1.8, Ashtabula 1.1, Lorain 0.9 million
- Federal crossing file: the CSX track to Clark Yard shows 0 to 1 through trains and 0 to 1 switching trains a day at each street
- Ohioans out of work: 208,900 in June 2026, the report's figure; 200,800 in November (first count): https://www.bls.gov/EAG/eag.oh.htm
- Wikipedia gives New York and New Jersey's channels as 50 ft but does not name Newark or Elizabeth

## Not opened or not checked

- Philadelphia's page (refused). Search results repeat 889,268 TEU. Its depth not checked
- A rail price for New Jersey to Columbus: searched twice, none found
- How many shippers would switch: every share is a guess, mine too
- Ports: Kansas City yard, airport rule, crane and land sums, Cincinnati and Toledo spurs. Re-run only
- Mega: most site pages, power and water needs, jobs. Re-run only
- Truck price a mile (checked in earlier audits), euro rate, mountain side slopes
