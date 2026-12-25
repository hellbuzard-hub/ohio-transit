# Rule book

**One idea: never be closer than you can stop, unless you are locked together or moving at a walk toward a parked car.**
Every number is from `swarm_sim.py`, `network.py` or `ops.py`. "Choice" means we picked it and the test accepts it.

**1. Space.** Treat the string ahead as a wall. Count on only 0.045 g of braking (choice). At 45 mph that is 1,752 ft on the flat, 2,200 down 1%, 2,979 down 2%, 4,676 down 3%, plus the string's own length. A car takes the most careful of three separate readings (radar, laser, track position), never the average.

**2. Join.** Only in a port or side track with a slope of 0.2% or less, gusts under 45 mph, rail grip measured at 0.05 or better.
1. The front car is parked: brakes on, motor contactor (the big power switch) open, hook swung and read ready.
2. The back car comes in on the wall rule, which leaves it 40 ft short even with one failure.
3. At 60 ft and under 3 mph it switches in the creep resistor, a part that caps the push of all four motors at 1,000 lb. No proof it switched, no join.
4. It walks in, 2 mph at most, and touches at 0.6 mph. A second computer opens the motor contactor within 0.2 s if it goes 0.15 mph too fast.
5. Lock, tug, then share power. If the hook doesn't catch, push while touching. After two tries, travel alone.

**3. Split.** Stop first. Both cars agree, both hooks open, the back block keeps its brakes on. The front walks 40 ft clear on the creep resistor, then leaves.

**4. Sort.** Build strings in port in blocks by exit: next stop at the back, farthest at the front. The back block is dropped and the front leaves without waiting. New cars bound for nearer stops join at the back.

**5. Junctions.** The computer site for that zone gives the junction to one string at a time, first to ask, first served; a string going to the same exit as the one ahead may jump the line. The ask goes in at least 2,200 ft plus 15 s out (about 0.6 mile). A string gets through only on two separate proofs: the switch reads locked, and the axle counters in the slab read empty. No proof, it stops 40 ft short. Junctions sit on slopes of 1% or less.

**6. Leases.** A string holds a lease: track proven clear and given to nobody else, up to 5 miles. Silence is safe, because it stops where its lease ends. It is never sent into a known radio hole unless its lease reaches out the far side.

**7. When things drop out**

| Lost | What the car does |
| --- | --- |
| Radio | Runs to the end of its lease, stops, calls on the other band |
| One sensor or one position source | Uses the others, finishes the trip, goes to the shop |
| Two of the three | Stops |
| One of its two computers | The other stops it |
| Power, oil, or everything | The springs put the brakes on |
| Its hook, at speed | Both halves brake. Half a second later the front half rolls on and the back half stops |

**8. Hackers, jammers, fakes** (choices, untested)
- Every message is signed with a key locked in the car, numbered and timed; old, unsigned or repeated ones are dropped. [Federal rules](https://www.law.cornell.edu/cfr/text/49/236.1033) ask train-control radio for the same.
- A message can only make a car more careful. "Clear" also needs the axle counters and the car's own radar.
- A jammer can stop the line. It can't cause a crash. Fiber links the sites, with no path from the internet to the brakes.
- A car with no key gets no lease. The axle counters still see it, so nobody is sent toward it.

**9. Control room.** It sees every string, lease, switch, slope and gust, every car's health, and any block where the axle counters and the cars disagree. One person can stop a zone, slow it, close a track or send a pusher. No one can lengthen a lease, skip a proof or let off a brake alone; that takes two people and a worker's own lock is never overridden.

**10. Dead car.** The string behind stops, walks up, locks on, powers the dead car's brake pump through the lock (the lock carries 800 V), and pushes it to the next side track at 20 mph: 22 minutes with a side track every 5 miles (guess). If a worker has to drive out and free it by hand, 52 minutes: a miss.
