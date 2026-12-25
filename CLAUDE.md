# Ohio Swarm Line

Shipping containers that drive themselves across Ohio. Each one rides its own powered car. The cars talk to each other, lock together for the long run and split off at their stops, on a line the state builds just for them.

Design it as if Washington has just decided to turn Ohio into a manufacturing metropolis, and this is the freight system that feeds it. The full assignment is in START.md. Every agent reads this file.

## Already decided. Build on these.

1. Each car carries one shipping container. It has a heavy-duty servo motor at each of its four wheels, and an engine and alternator in the middle.
2. Cars talk to each other, lock together for the long run, and split off at their stops. Nobody drives.
3. The state builds a dedicated road, lane or line just for them.
4. It ties the state together: Cleveland, Columbus, Cincinnati, Dayton and Toledo.
5. We use superconducting lines.
6. It is for Ohio, not for profit: cheaper freight and more factory jobs.

## Where things are

- spec/numbers.json: the one shared number sheet. Each number has an owner. Only the lead edits it.
- spec/check.py: works out the results and tests them against 12 targets. Run `python3 spec/check.py`. The job is 12 of 12.
- car/: the 3D model's part files (car/model), a weight count (weigh.py, needs shapely) and scale drawings (views.svg).
- sim/: the traffic simulation (swarm.c), the cost model (costs.py) and their results.
- map/: Ohio, the routes and the hubs as data (geo.json), and the drawn map.
- docs/: build order (plan.md), what was already tried and dropped (history.md), and source links (sources.md).
- work/: one folder per agent. Nothing outside its own folder may be changed by an agent.
- web/: the web page for my phone.

## How the work runs

| Wave | What | Agents |
| --- | --- | --- |
| 1 | Design the pieces | car-engineer, lock-engineer, line-engineer, power-engineer, port-engineer, factory-planner |
| 2 | Make them work together | swarm-control, traffic-engineer, money-analyst, law-and-permits, build-planner, inventor |
| 3 | Try to break it | break-physics, break-safety, break-money, break-railroad |
| 4 | Check it blind | blind-checker |

After each wave the lead reads every report, settles disagreements by running the sums, updates spec/numbers.json, runs spec/check.py, and writes a short note in work/log.md. Then the next wave starts.

## Rules for everyone

- No made-up numbers or sources. Every number has a unit and a link, or the word "guess".
- Put the sums in code that runs. Don't do them in your head.
- If something I decided can't work, show me the sum and the closest thing that does.
- Plain English. Short words. Explain any technical term the first time you use it.
- Don't contact anyone, publish anything public, spend money or file anything without asking me first.
