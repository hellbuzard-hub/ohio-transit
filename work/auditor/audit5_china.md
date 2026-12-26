# Audit 5: the factories, the mill and China

**Answer.** The sums run and the typed numbers are right, but they are made to say too much. Ohio's 12% lead is at a door in Ohio. At the average American's door it is 5.5%, and only if China does nothing. If China buys the same robots and cuts its price a tenth, Ohio is 11% dearer there with no import tax, level with only the older taxes, and 8% cheaper with all of today's. The import taxes win this, not the plan alone.

With faults 3, 4, 7 and 9 and each maker's real margin put right together, the lead is 7.6% in Ohio and 2.4% at the average American's door, China still doing nothing.

I checked the results as they stood at 17:18 on December 25, 2026, frozen in `audit5_inputs/`. Later edits aren't checked. Averages count each good by its factories.

## Must fix

| | What is wrong | The sum | What it moves | Fix |
| --- | --- | --- | --- | --- |
| 1 | **China's answer isn't in the test that picks the goods** (flows24.py), though chain.py shows it | Chance Ohio still wins at its own door with all of today's taxes: toys 40%, small appliances 49%. At the average American's door fitness gear is only even | 5 of 22.5 factories. With only the older taxes 10.5, because plastics and toilets lose too | Third test: 75 chances in 100 at the average American's door, China answering |
| 2 | **"Cheaper where 79% or more of Americans live"** (reach.py, report) counts a win of one dollar over a China that stands still | Ohio buys 117,000 boxes a year of these goods from abroad. The factories make 410,625 | 5.5%, not 12.3%. If China answers and there is no tax: 0% of Americans for 8 goods, 10 to 21% for the other 3 | "7 to 24% at a door in Ohio, about 6% at the average American's, if China doesn't answer" |
| 3 | **The freight saving is spent twice** | beat.py charges the factory $276 a trip. factories.py books the line's income at the truck's $523 | At $276 the line keeps $4M a year, not $57M: 89% of Ohio's half, not 106%. At $523 the lead drops 0.4 to 1.0 points | One price in both |
| 4 | **Pay is turned into hours at $48.92**, the average of all US factories | The same government table gives furniture $30.34, clay ware $34.87, plastics $42.97. [LG's](https://www.koreaherald.com/article/10937510) real robot plant takes 114 hours a box; beat.py says 55 | 13,200 people, not 9,000; 17,600 robots, not 12,200. Lead down 1.0 point, or 3.4 if everyone does earn $48.92 | Each industry's own pay an hour |
| 5 | **Toilets, the 24% at the top**, don't match the US plant beat.py cites | [TOTO](https://www.totousa.com/press/toto-opens-224m-georgia-manufacturing-facility): $224M, 420 people on the site, 300,000 more a year. Ours: $217M, 169 people, 7.4 million pieces, 10 times the weight (42 kg a toilet, guess). By Huida's books ours costs $380M | With TOTO's hours 11% cheaper, not 24. With its plant cost too, 67% dearer. "An ordinary Ohio plant wins on toilets" falls | Take toilets out of the headline. The top is then 18%, glass |

How sure: 2, 3 and 4, sure. 1, the sums are sure, but I didn't check the law helper's tax table. 5, likely.

## Should fix

| | What is wrong | The sum | What it moves | Fix |
| --- | --- | --- | --- | --- |
| 6 | "Net zero labor" isn't a fair name | Side income covers 42% of the pay of 690 people, never all; 81% for 360, all of it 20 times in 100. The same grid price takes $85M a year on the mill's own bill and gives back $46M. Donawitz's "14 people" leave out [about 300](https://www.inkl.com/news/how-just-14-people-make-500-000-tons-of-steel-a-year-in-austria) who ship and run its railway | At the newest big US mill's rate, 2,000 people, it covers 15% | "Almost no labor: $11 of pay in an $846 ton, against $134 in the average US mill" |
| 7 | A ton leaves out about $125 (95 to 161, mostly guesses) | Paid back as the factories are: $57. Busy 80% of the time: $30. Interest while building: $18. Office and insurance: $17 | $967, not $842. The US price is $1,405. Lead down 0.7 | One payback rule for both |
| 8 | Ohio's imported parts pay no import tax | Half of them imported (guess), taxed 12.5% | 14 of 22.5 factories fail the flat 12.5% test. With each good's own tax, only the 2 for small appliances | Add it |
| 9 | Importers declare too little | China's price for the same toilets, piece for piece, is 1.25 times ours. [The Fed](https://www.federalreserve.gov/econres/notes/feds-notes/did-the-us-bilateral-goods-deficit-with-china-increase-or-decrease-during-the-us-china-trade-conflict-20210621.html) puts most of the gap on this | Value up a quarter: lead down 2.4. China's values for everything: 12.3 becomes 8.7 | Let value run 1 to 1.25 times |
| 10 | $5.8 billion for the factories is low | LG's plant cost $500M, not $380M | $6.8 billion by the Chinese makers' books, $10.9 billion at LG's rate, plus $0.4 billion of robots | "About $7 billion, up to 11" |
| 11 | Costs nobody pays | Freight on parts. Part of a third train yard, for 675 boxes a working day. Cincinnati gets 2.6 times what its people buy abroad | Lead down 1.4. $3M a year. Up to $7M of the $57M | Charge them |
| 12 | Borrowed cost tables | Chahua's plants ran at 29% of capacity. Fuyao's table includes its Ohio plant. Toys and paper are guesses | The first leans against Ohio: at 75% busy, plastics 16% cheaper, not 12 | Say so beside them |

## Fine

- All four result files came back byte for byte. My own build-up gives the same lead within 0.1 point on all 11 goods.
- Typed numbers match the pages: cost shares, trip shares, dollars a kilogram, pay shares, $48.92, 12.5%, $325.
- $4,000 a box is fair: $3,000 gives 13.3%, $5,000 gives 11.6%. So is using China's weights. Our own would give Ohio 1 to 4 points more.
- Office pay left out and profit counted twice cancel, about 4 points each on beds. `over / .8` makes the plain-plant column 1 to 3 points too harsh; the headline isn't touched.
- 840 boxes a day by my count too. At most 45 are on the list already, under $5M a year. After fault 3 the line still covers its upkeep: $279M a year against $81M.

## Not checked

The tax table, chain.py, power.py, sheet.py; inland prices in reach.py; the Sterilite, Ashley, Sinton and slag pages; steel prices, Chinese wages, robot price and pace. The grid's 91% has no link: can't tell. The $325, the July tax and Donawitz's 300 are from search text, not the pages.

Other links are in the scripts: `python3 work/auditor/audit5_goods.py` and `audit5_mill.py`, seconds each.
