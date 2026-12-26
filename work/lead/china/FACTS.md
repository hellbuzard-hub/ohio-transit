# What every helper needs to know (lead, December 25, 2026)

The owner's new wish: "Do everything needed to make this logically possible. We need Ohio to be this way to outperform Chinese manufactured goods, a lot of factories automated."
Three givens from the owner: an automated steel mill with labor costs near net zero; robots mass-produced in Texas, about 300,000 a month, all types; every factory runs day and night on 12-hour shifts, 3-2-2 rotation, four crews.
Two things already settled with the owner: engines are gone, and the first line now runs on **its own land beside I-71**, not in the middle of it.

## The new route (first line, 227 miles)
- About 159 miles on its own land beside I-71 (within a mile or two of it), a 1.9 mile bridge over the Little Miami, 53 miles of farmland round Columbus, and the last 13 miles before Cleveland in the middle of I-71. Final numbers, from the line engineer: work/route-own/.
- $6.2 billion (4.6 to 8.6) instead of $7.1 billion. Never steeper than 2% on its own land; only 2 of its 227 miles are steeper, on the river bridge and near Cleveland. 66 homes stand within 85 ft of its middle, 25 of them round Columbus. 7 old bridges instead of 110. 45 power strips instead of 43. Nobody has walked it.
- Old way of running it, for comparison: `ROUTE=middle`.

## The factories (work/lead/china/)
- beat.py: 35 kinds of goods, China against Ohio, one 40 ft box. canada.py: the same with the prices Canada really paid (the lead shrinks to 1 to 11%, 5 of 7 still pass). mill.py: the mill. factories.py: how many, where, freight. reach.py: how far from Ohio they win. Results in the .json files beside them.
- 24 factories (22.5 full size), four parks right on the first line: Clinton County (mile 25 from the south end, 5 full-size factories), Fayette County beside the mill (mile 40.5, 4), Morrow County (mile 146, 10), Ashland and Medina Counties (mile 188, 3.5). About 10,180 people on four crews, 12,900 robots, 291,000 tons of steel a year, $6.9 billion (4.2 to 10.5).
- What they make, seven kinds: wood tables, desks and shelves (6.5 full-size factories); sofas and padded chairs (7); plastic boxes, bottles and bags (4.5); vinyl floors (2); paper cups and boxes (1); glass bottles and jars (1); car and safety glass (0.5).
- 746 boxes a day on the line, every day, spread evenly round the clock (flows in factories.json, "flows").
- 12,900 robots is 1.3 days of what Texas would make (the owner's 300,000 a month).

## The mill (work/lead/china/mill.json)
- 10 million tons a year at Jeffersonville, from melted scrap. About 689 people on the payroll on four crews with today's best automation, 357 with robots from Texas; the newest big American mill would need about 2,000 at this size. So about 120 to 170 people at work in any shift, most of them in control rooms and repair shops.
- The first piece, 1.5 million tons a year, opens about 2033.
- All of it is our idea. No company, mill, robot maker or town has agreed to anything. Never write it as if they had.

## House rules
CLAUDE.md applies: no made-up numbers, every number has a unit and a link or the word "guess"; sums in code that runs; plain English, short words. Write only inside your own folder. Never edit spec/numbers.json. No personal details about the owner anywhere, and none in web requests. Don't contact anyone, don't publish. This laptop has about 1 GB of free memory: one heavy program at a time, nothing left running when you finish, nothing over about two minutes unless you must.
