# Ohio Transit: the Ohio Swarm Line

**Manufacturing Transportation metropolis.** Shipping containers that drive themselves across Ohio. Each one rides its own powered car. The cars talk to each other, lock into strings for the long run and split off at their stops, on a line the state builds just for them: Cleveland, Columbus, Cincinnati, Dayton and Toledo.

**This is a hypothetical plan.** No company, agency or government has agreed to any of it. Numbers marked "guess" are guesses. The others should have a source link or a script that works them out. Tell us when one doesn't.

## Where it stands

**11 of 12 tests pass.** The miss: 1,000 boxes a day from named shippers: 92 boxes.

| | Likely | Low to high |
| --- | --- | --- |
| The whole line, 10,000 containers a day | $28.0 billion | $20.4 billion to $40.3 billion |
| One container by truck today | $523 | $441 to $627 |
| On our line, if the public pays for the line | $276 | $237 to $319 |
| On our line, if the containers pay for everything | $741 | $591 to $971 |
| Containers a day for I-71 to pay itself back | 5,420 | 3,460 to 9,000 |

The design in short: a 31,484 lb car with a motor at each of its four wheels and two batteries, no engine. 45 mph on its own fenced track, mostly down the middle of I-71. Two miles of power strip every few miles fill the batteries on the move. Boxes slide off sideways at the factory wall, no crane.

## New: who pays, more freight, a line to the sea, Ohio's ports

- **Who pays: the megalopolis tax.** Ohio's top 10% of earners pay 6 cents more on each dollar above about $160,000 a year. We make that about $3.7 billion a year (2.6 to 4.5, partly a guess). It pays for the whole line in about 7 years (4.5 to 10.9) with no loan, then it ends. It doesn't bring freight, and some people may move to miss it. `work/lead/tax/`
- **Getting to 5,000 a day.** Nine more kinds of projects on real sites, more of the steel mill's freight and a second train yard at Rickenbacker bring the count to about 3,650 containers a day (guess). That earns about half of what the first line must earn to pay itself back, or three times its upkeep if the tax pays for the line. Nobody who owns or lists that land has been asked. `work/mega-5000/`, `work/lead/settle6/`
- **A line to the sea.** Columbus to Port Newark, 530 miles, about $23.5 billion. Too few containers go that way to pay for it yet. `work/sea-line/`
- **Ohio's ports.** Rickenbacker first, Cleveland second, Toledo when a container ship promises to come. `work/ohio-ports/`
- **What worries us, and what could fix it.** We gave our worries to ChatGPT and tested its answers. Moving 3% of containers out of the rush keeps even the worst day 95% on time. Slower speeds on wet rail, brakes freed through the lock and 300,000 test joins are in the plan too. Its biggest idea, building beside I-71 instead of in its middle, would cost about $6.5 billion instead of $7.1. That is still open. `work/lead/worries/`

## Try it

```
pip install numpy shapely
python spec/check.py          # the 12 tests
python spec/extra_checks.py   # stricter ones
```

For the 3D car and the moving map, run `python -m http.server` in `web/` and open http://localhost:8000.

## How you can help

Open an issue. Say what is wrong, show the sum or the link, and we will fix it or explain it. The things we need most:

1. **Freight.** Do you ship containers between Ohio plants, or know how many move on a given lane? We can name only 92 a day, all guesses. This is the test we fail.
2. **Rail people.** Look at the ride, the wheels and the switches: `work/car-engineer/`, `work/line-engineer/`. A two-axle car with 28 ft between axles is unusual. Tell us what we missed.
3. **Power people.** 1,500 volt power strips, ice, blackouts: `work/power-engineer/`, `work/lead/power_route/`.
4. **Fire and rescue.** 120 kWh of batteries on each car, between the lanes of I-71. How would you reach a fire? Our best idea is a side track every 8 miles that ends a third of a mile away. How would you attack it?
5. **Truck drivers and dispatchers.** What do trips really cost, and how many miles run empty?
6. **Tax people.** How much of a new top rate is lost when people move or shift their income? We count 71 cents of each dollar, a guess.

Please don't post anything private or secret about a real shipper, plant or shipment.

## What is where

| Folder | What |
| --- | --- |
| `spec/` | The shared numbers, and the script that tests them |
| `work/log.md` | What was decided and why, wave by wave |
| `work/<name>/` | Each engineer's report, scripts and numbers |
| `web/` | The page: 3D car, moving map, costs |
| `car/`, `sim/`, `map/` | The first model, traffic simulation and map |
| `docs/` | Build order, history, sources |

The work was done with AI agents, checked by scripts and by each other. That is not the same as a licensed engineer's review. **Nothing here is ready to build.**

Map data © OpenStreetMap contributors, under the [ODbL](https://www.openstreetmap.org/copyright). Bridge data: Ohio Department of Transportation and the National Bridge Inventory. Weather: Iowa Environmental Mesonet.
