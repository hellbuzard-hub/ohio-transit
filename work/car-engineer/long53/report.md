# The long car: one 53 ft box

**The car works. Today's lock doesn't work for it yet.** Bolt a 6.5 ft steel nose onto each end of today's car and it carries a 53 ft box, with a strong enough frame and the same stopping distance. But locked in a string, going through a 2 in dip (the deepest the track rules allow at 45 mph), the lock's neck has to tilt up to 7 degrees. Its bearing turns 5. Fix that first. The loading port also needs new stands.

| | 40 ft car | Long car |
|---|---|---|
| Length over the locks | 43 ft 8 in | 56 ft 8 in |
| Empty weight | 31,445 lb | 33,215 lb (31,555 to 37,201) |
| Frame strength, twice a full box plus a 50,000 lb pull | 2.53 times the load | 2.39 times |
| Parked, empty box: wind that tips it | 88 mph | 79 mph |
| Gusts, empty box: slow to 30 mph / stop | 65 / 75 mph | 55 / 65 mph |
| Full box: wet stop from 45 mph; speed up a 3% hill | 697 ft; 59 mph | 697 ft; 57 mph |
| Tightest curve: alone / locked / joining | 300 / 220 / 310 ft | 300 / 400 / 660 ft |
| Price | $400,000 (guess) | $14,600 more ($10,600 to $19,200, guess) |

**The box** is 53 ft long, 102 in wide, 9 ft 6 1/2 in tall, about 10,300 lb empty (10,000 to 11,070) and 67,200 lb at most. Some are rated 71,650 lb, too heavy for this car. Extra fittings 40 ft apart match our corner locks to 0.02 in, so it rides on the locks we have and sticks out 6.5 ft at each end.

**The car** keeps its wheels, motors, brakes and batteries, and still takes a 40 ft box. My first version failed twice. Welded nose ties broke at a 170,000 lb pull, so they are now pinned. An empty box pushed too hard on the rail in a 300 ft curve (1.02, limit 1.0), so the stiff spring starts a little later, the best of 15 settings I tried. A full box still reaches 0.98, the same as today. Leave 28 ft between axles alone: at 36 ft the wheels scrub 29% more, and long cars still can't join on a 300 ft curve.

**Curves.** Going into a 300 ft curve, the long ends swing 12.1 in apart and the lock reaches 6. So join on 660 ft or gentler (the 1,000 ft sidings are fine), and split up before anything under 400 ft, or 630 ft where a curve runs straight into one bending the other way.

**The lock, and a mistake of mine.** In my first job I measured the lock's height at its plate, not at its face 62 in further out. Under a full box the face sits 31.9 in up, not the 32.2 I gave the lock engineer. So today's strings have this problem too:

| Neck tilt in a 2 in dip, heavier car on worn wheels | Two 40 ft cars | With a long car |
|---|---|---|
| No box, next to a full box | 6.2 degrees | 7.0 |
| Empty box, next to a full box | 5.3 | 6.1 |
| No box, next to light goods | 4.8 | 5.8 |
| Light goods, next to a full box | 4.5 | 5.3 |

The lock needs a bearing that turns 7.5 degrees, and guide lips (the slopes that line two locks up) that take 6.6 in of height difference, not 5.65. A full box with 60% of its load at one end needs 8.5 degrees and 7.8 in. Until then: no dips over 1 in where strings run, never lock a car with no box to a full one, and keep empties away from the heavy end of a badly loaded box. These sums leave out bounce, so a real dip could be worse.

**Beside the track.** Walls 8 ft from the middle of the track leave 45 in, not 48, and 35 instead of 44 on a 300 ft factory curve. The lowest bridge leaves 14.4 in. The pickup shoe doesn't change: the box passes 32 in above the power strip.

**The port.** Today's posts can stay. The landings move 78 in further out at each end, stands go 70 ft apart instead of 57, and the pins reach 48 in from the middle instead of 44.5. Stands also move back 9 in, or a passing car clears the box by 8 in instead of 14. A stand costs about $510,000 ($280,000 to $820,000, mostly guesses), 8% more. A siding built for ten 40 ft cars holds seven long ones. **One question could stop it:** the port lifts a box by its four bottom end corners, and a full 53 ft box held that way bends twice as hard as when lifted at its 40 ft spots. I found no maker that says this is allowed. Get a maker's word and a load test first.

| Average trip, both ports included | 40 ft car | Long car | Truck |
|---|---|---|---|
| Amazon pallet, 1,000 lb (guess) | $17.74 | **$14.37** | $20.04 |
| Washer | $3.69 | **$2.96** | $4.14 |
| Ton of steel coil | **$12.32** | $13.15 | $23.69 |

**What rides in it.** Washers, Amazon pallets and other light goods: 28% cheaper than a truck (13 to 42), against 11% in a 40 ft box, as the inventor found. Steel coil, motors and chip plant supplies are heavy and stay in 40 ft boxes; chips themselves hardly fill one (work/factory-planner/mega.md). If every big project is built, that is about 410 long cars (170 to 660, guess).

**Also unsure:** prices are mostly guesses and leave out design and testing. The fit on our corner locks rests on a trade site and a patent, not a maker's drawing. I found no real two-axle car this long to compare with.

`python3 work/car-engineer/long53/long53.py` prints every PASS and FAIL in about a minute. Links opened: [Sea Box](https://www.seabox.com/products/detail/SB5531.9-53ft-dry-freight), [Union Pacific](https://www.up.com/shipping/intermodal/emp/empcont), [STG](https://www.stgusa.com/wp-content/uploads/2024/03/Domestic-Container-Specification.pdf), [Norfolk Southern](https://qawww.norfolksouthern.com/content/dam/nscorp/pdf/intermodal-equipment-specifications.pdf), [RXO](https://rxo.com/resources/shipper/intermodal-containers/), [Discover Containers](https://www.discovercontainers.com/?p=8586), [patent US8689424](https://patents.google.com/patent/US8689424), [DB Cargo two-axle wagon](https://gueterwagenkatalog.dbcargo.com/catalogue/by-wagon-category/Lgns-583-9121250). Dip limit: 49 CFR 213.63, from my first job.
