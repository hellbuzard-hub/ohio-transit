# Floating the cars on magnets

**No, it is not worth it here.** The cheapest real line cost about $48 million a mile, two to five times our whole track, and at 45 mph a floating car would use about twice the power of one on steel wheels.

"Maglev" means the car floats on magnets and no wheel touches the track.

## What real lines and serious quotes cost

| Line | Kind | Price as given | A mile | Times our track |
| --- | --- | --- | --- | --- |
| [Changsha, China](https://railwaygazette.com/changsha-maglev-starts-trial-running/41864.article), trial runs 2015 | ordinary magnets, 75 mph top | 195 million yuan a km | $48 million | 2 to 5 |
| [Shanghai, China](https://en.wikipedia.org/wiki/Transrapid), [built 2001 to 2003](https://en.wikipedia.org/wiki/Shanghai_maglev_train) | ordinary magnets, fast | $43.6 million a km, with trains and stations | $70 million | 3 to 7 |
| [Los Angeles ports, freight](https://laist.com/news/npr-news/l-a-ports-eye-maglev-trains-to-cut-pollution), 2007 quote, not built | not said | "more than $100 million a mile" | $100 million | 4 to 10 |
| [Tokyo to Nagoya, Japan](https://global.jr-central.co.jp/en/news/_pdf/2025/0008.pdf), October 2025 forecast | superconducting, [86 to 90% in tunnel](https://en.wikipedia.org/wiki/Ch%C5%AB%C5%8D_Shinkansen) | 11.0 trillion yen for 285.6 km, trains included | $413 million | 17 to 41 |
| [Baltimore to Washington](https://wtop.com/maryland/2025/08/marylands-high-speed-maglev-train-project-is-not-happening), quote, cancelled August 2025 | superconducting | "nearly $20 billion" for [26.6 miles](https://foxbaltimore.com/news/local/trump-administration-cancels-maglev-funding-baltimore-washington-dc) | $752 million | 30 to 75 |

Our track is a guess of $10 to $25 million a mile (sim/costs.py). Prices are of their day. The yuan at 6.5 and the yen at 150 to the dollar are guesses.

## Energy at 45 mph

One ton of goods moved one mile, in a full car in the swarm. Every row is the same car and box, with the same weight and shape (guess).

| Car | kWh a ton-mile | Against steel wheels |
| --- | --- | --- |
| Steel wheels, today's design | 0.048 | |
| Floating that costs nothing, the best any magnet could do | 0.031 | 35% less |
| Ordinary magnets, the Shanghai kind | 0.098 | 105% more |
| Japan's superconducting kind | 0.090 (guess) | 88% more |

- Steel on steel wastes little: rolling takes 22 kW of the 62 kW a car draws.
- Holding the car up with ordinary magnets takes [1.7 kW a tonne](https://en.wikipedia.org/wiki/Transrapid), 86 kW for our 50 tonne car. That is four times what rolling takes.
- Japan's superconducting magnets lift the train only [above 93 mph](https://en.wikipedia.org/wiki/SCMaglev). Below that it rolls on rubber wheels. I guessed their drag at 0.7% of the weight, against 0.2% for steel.
- A newer superconducting kind has only a [165 m test track](https://www.engineering.org.cn/engi/EN/10.1016/j.eng.2021.06.001) in Chengdu, China. No price found.

## Is it worth it

- The most floating could save is 186 GWh a year (a GWh is a million kWh): $13 to $28 million at 7 to 15 cents a kWh.
- The cheapest real maglev track would add $16 to $26 billion over our 686 miles. At 4% over 40 years that is $0.8 to $1.3 billion a year, 29 to 102 times the most it could save. And that price is China's, from 2015.
- It would undo decision 1, a servo motor at each wheel. A floating car also cannot run on track that exists, which stages 1 and 2 in docs/plan.md need.

**Closest thing that works:** keep the steel wheels, and use superconductor only in the power line, where it can earn its place (report.md).

## Could not find

- A price for a superconducting maglev on flat open land (Japan's is mostly tunnel), or a measured energy figure for any maglev at 45 mph. The energy table is a sum from the car's own numbers.
- The General Atomics freight study for the Los Angeles ports. The copies I tried would not open.

Sums: `python3 work/helpers/power-maglev-and-test/sums.py`, parts 1 to 3. The helper wrote this page. The power engineer ran the sums again on December 25, 2026 and changed one line, the one that starts "Closest thing".
