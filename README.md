# Ohio Transit: the Ohio Swarm Line

**Manufacturing Transportation metropolis.** Shipping containers that drive themselves across Ohio. Each one rides its own powered car. The cars talk to each other, lock into strings for the long run and split off at their stops, on a line the state builds just for them: Cleveland, Columbus, Cincinnati, Dayton and Toledo.

**This is a hypothetical plan.** No company, agency or government has agreed to any of it. Numbers marked "guess" are guesses. The others should have a source link or a script that works them out. Tell us when one doesn't.

## Where it stands

**11 of 12 tests pass.** The miss: 1,000 boxes a day from named shippers: 92 boxes.

| | Likely | Low to high |
| --- | --- | --- |
| The whole line, 10,000 containers a day | $24.8 billion | $16.9 billion to $45.0 billion |
| One container by truck today | $523 | $441 to $627 |
| On our line, if the public pays for the line | $265 | $227 to $307 |
| On our line, if the containers pay for everything | $718 | $572 to $940 |
| Containers a day for I-71 to pay itself back | 4,410 | 3,215 to 7,467 |

The design in short: a 31,445 lb car with a motor at each of its four wheels and two batteries, no engine. 45 mph on its own fenced track, mostly down the middle of I-71. Two miles of power strip every few miles fill the batteries on the move. Boxes slide off sideways at the factory wall, no crane.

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
4. **Fire and rescue.** 120 kWh of batteries on each car, between the lanes of I-71. How would you reach a fire?
5. **Truck drivers and dispatchers.** What do trips really cost, and how many miles run empty?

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
