# Factory-south: named shippers at the nine southern hubs

**Answer: 0 boxes a day are proven hub to hub. About 64 a day are a fair guess on the line. About 104 more are guessed but miss the line at one end.** The state target is 1,000. I could prove that most plants are open and what they make. For none could I prove where its freight goes between two of our hubs, or how much.

Proof: `python3 work/helpers/factory-south/flows.py` (300 days, at most 29 tons a box) prints `TOTAL on the line (flows.csv): sourced 0.0 boxes a day guess 64.1 boxes a day`, `TOTAL off the line (off_line.csv): sourced 0.0 ... guess 103.9`, and `CHECK ... PASS` for the columns, the hub names in sim/swarm.c and the box weight.

| From, to | Boxes a day (low to high) | Shipper and freight | Proven by a page I opened | Guessed |
| --- | --- | --- | --- | --- |
| Middletown to Columbus South | 34 (9 to 93) | Cleveland-Cliffs steel coil to its own coating line | Columbus coats coils "supplied by other Cleveland-Cliffs facilities" | Tons, Middletown's share, that a coil can ride in a box |
| Lima to Dayton | 30 (4 to 120) | P&G laundry soap to its Union warehouse | What Lima makes | Truckloads out, share to Union |
| Sidney-Anna to Columbus North, **off the line** | 27 (13 to 43) | Honda engines to its two Ohio car plants | The car plants' capacity; Anna's engines go in those cars | Cars really built, engines in a box |
| Columbus South to and from 5 hubs, **far end not named** | 58 (5 to 233) | Boxes on and off trains at Rickenbacker | Room for 250,000 lifts a year (a lift is one box on or off a train) | How full, box size, where they go |
| Columbus North to 4 cities, **far end not checked** | 17 (6 to 39) | Anheuser-Busch beer | The brewery is open | Barrels, each city's share |
| Jeffersonville to Columbus North, **off the line** | 2 (1 to 3) | Honda and LG hybrid battery cells | The plant makes hybrid cells | Buyer, weight |

**Fits with factory-north:** its Cleveland to Columbus South row and my Middletown row split the same guessed 450,000 tons a year, half each. Count both, but the two shares must add to 1.

## The plants you named, as of December 2026

- **Intel:** no chips before 2030 or 2031. Count 0. The site is 9 to 12 miles east of I-71 (guess).
- **Anduril Arsenal-1:** open since March 2026, room for 150 Fury drones a year. A plane does not ride in a box. Count 0.
- **Rickenbacker rail yard:** open, growing from 250,000 to 410,000 lifts a year. Real volume is not published.
- **Honda:** open. Anna can make 1,180,000 engines a year. A third car plant opens in 2029 and adds 14 boxes a day. **The line goes around Honda.** Anna to Marysville is about 45 miles by road (guess) and 124 by our line, plus a 34 mile truck trip (guess). The closest thing that works is a new leg along US-33.
- **Honda and LG battery plant:** open, making grid-storage cells since July 2026. The electric-car plan was dropped. No Ohio buyer is named.
- **Cleveland-Cliffs Middletown:** open, about 3 million tons of raw steel a year. The factory-planner has 2.7 million from the annual report, which I did not open. Ore, coke and stone going in are loose bulk and do not fit a box.
- **GE Aerospace:** Evendale is open, no tons found. A new $350 million plant is planned for the early 2030s at Washington Court House, about 9 miles from the Jeffersonville hub (guess).
- **P&G Lima:** open, $501 million expansion finished June 2026. Output is not public.
- **Springfield:** International's truck work was due to end September 30, 2026, with the plant sold to Roshel. Count 0.

## Could not find

- Any public count of freight between two named Ohio plants. Federal freight tables give tons between Ohio's metro areas, with no company names. I did not pull them.
- Output of P&G Lima, the Columbus brewery, Cliffs Columbus, the battery plant and GE. Anything on Ford's Lima engine plant.
- Would not open, so not used: Axios on Intel (October 22, 2026; my newest opened page is March 2025), the Cliffs Columbus fact sheet, the brewery's own page, a 2005 Toledo Blade story on P&G Lima's trucks.
- Not re-checked for 2026: P&G's Union warehouse, Fuyao's glass plant in Moraine.

Files: flows.csv (2 rows, safe for the traffic model), off_line.csv (16 rows, do not count without a spur), plants.csv (15 plants with links), flows.py, numbers.json.
