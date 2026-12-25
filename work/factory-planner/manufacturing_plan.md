# Manufacturing plan: what to make, where, and how it fills the line

**Make heavy things that fit in a box, out of steel Ohio already makes, in plants with their own port on I-71. Start with vehicle parts.** But replacing imports won't fill the line by itself. Making here all that Ohio imports in the first six groups below is about 460 boxes a day (300 to 745, a guess), to every buyer, on or off the line. So new plants must also sell to the rest of the country.

## What to make

| Make here | Ohio bought from abroad, 2024 | Sold abroad, 2024 | Boxes a day if all of it were made here (guess) | Fit for the line |
| --- | --- | --- | --- | --- |
| Vehicle parts | $8.77 billion | $5.33 billion | 258 | Best: heavy, and the car plants are here |
| Pumps, valves, bearings, compressors | $4.04 billion | $2.45 billion | 96 | Heavy |
| Machine tools, dies and molds | $1.26 billion | $0.72 billion | 30 | Heavy |
| Industrial machines | $1.16 billion | $0.70 billion | 28 | The biggest need special loads |
| Heating, cooling and refrigeration | $1.11 billion | $0.25 billion | 26 | Bulky, so it needs a longer trip |
| Farm and construction machines | $1.06 billion | $0.55 billion | 25 | Parts only |
| Medicines | $8.95 billion | $1.00 billion | few | Good jobs, little freight |

Dollars: [Cleveland Fed, November 2025](https://www.clevelandfed.org/publications/cleveland-fed-district-data-brief/2025/cfddb-20251128-ohios-international-trade-relationships). Boxes: `new_plants.py`, using 2002 dollars a ton and two guesses.

## Where: 20 sites on I-71

**These ten come first.** The state's listing shows power, water and sewer at each one. Links are in `sites.geojson`.

| Rank | I-71 mile | Site, county | Acres | Make |
| --- | --- | --- | --- | --- |
| 1 | 66.7 | Mid-West Mega Commerce Center, Fayette | 1,228 | Battery modules and materials |
| 2 | 27.9 | Kingsview Drive, Warren | 80 | Heating and cooling equipment |
| 3 | 26.5 | Mason Farm, Warren | 61 | Medicines |
| 4 | 203.9 | Commerce Park 71, Medina | 125 | Vehicle parts |
| 6 | 29.3 | Lebanon Commerce Center, Warren | 48 | Industrial machines |
| 7 | 186.4 | 58.64 acre site, Ashland | 59 | Heating and cooling equipment |
| 8 | 247.2 | Cuyahoga Valley Industrial Center, Cuyahoga | 41 | Steel parts for farm and construction machines |
| 9 | 120.0 | Braun Farm, Franklin | 32 | Medicines |
| 12 | 231.4 | North Royalton, Cuyahoga | 118 | Machine tools |
| 13 | 48.6 | North Nelson Avenue, Clinton | 501 | Farm and construction machines |

- **Ask the owner first (six):** miles 0.0, 65.7, 101.5, 131.6 and 209.6, where the listing doesn't say, and mile 45.3, which has power but no water or sewer.
- **Bare exits (four, all guesses):** miles 84, 140, 151 and 173. Nothing is listed there. They fill the long gaps.
- **Workers:** 332,000 to 1.4 million live within a 45-minute drive of each site (the state site database's labor report).
- **Tight spots:** at miles 0.0, 101.5, 120.0 and 247.2 the middle of I-71 has no room for the line (line-engineer's draft).

## How to fill the line

1. **Pick plants in pairs.** A new plant needs its supplier or its customer at another port: 55 miles off for an ordinary load, 34 for a heavy one. Closer than that, a truck wins.
2. **Put the steel first.** Coil from Cleveland or Middletown goes to a parts plant near Columbus or Jeffersonville, and the parts go on to an assembly plant.
3. **Know the size of the job.** To reach 1,000 boxes a day, each of the 20 sites must put 45 a day on the line. For scale, P&G's whole Lima plant ships about 150 truckloads a day in all directions (guess).
4. **Write the port into the deal.** One truck trip at one end pushes an ordinary load's break-even from 55 miles to 184.
