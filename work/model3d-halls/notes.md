# Indoor scenes: how to use them

Load `cart.js`, then `halls.js`, `halls-2.js`, `halls-3.js`, `halls-4.js`. `bash work/model3d-halls/build.sh` makes halls-4 from `src/`; add `all` for the rest. `ASSET.<name>(L.M, L)` gives `group, tick(t), spots, foot, hold, hall`. Two point lights each. `hall: null` means outdoors. `hall.sky` sets the hour for `L.sky`.

| Scene | Call (k: 0 to 1) | Gives back | Triangles / draws, no cart |
| --- | --- | --- | --- |
| framehall | `jig(k)` | `at, pivot, roll`; put `CART.parts.frame` in `mount.frame` | 67,533 / 43 |
| assembly | `moves[name](k)`; `line(k)` moves all carts one station | `at`, `parts[name]` = shift of each part | 100,758 / 48 |
| testshed | `wash(k)`; `spin(t)` = meters rolled | `arch, gate, spray` | 34,326 / 30 |
| portbay | `slide(k)`, car to stand | `box` = x, box floor, z; `squat, locks, standLocks, carFree` | 64,195 / 43 |
| shop | `swap(k)` | `old, fresh`; hide `pack1` while `hidePack` | 87,318 / 41 |
| scrapline | `cut(k)`, `paint(hex)` | show your cart only while `cart` is true | 75,188 / 52 |
| meltshop | `charge(k)`, `arc(power)` | `roof, bucket, open, arc` | 84,693 / 41 |
| rollmill | `roll(k)` | `pieces, pass` | 76,802 / 37 |
| robotfactory | plays by itself, 18 s a round | | 79,523 / 40 |
| control | plays by itself | | 88,466 / 24 |

Stations: axles, power, packs, wiring, deck, ends. `moves`, `wash`, `cut`, `roll` let go with `null`; `.seconds` is a good show time (guess).

## PORTKIT (halls-2.js)

`machine(M)`: `group, seat, set({along, arm, lift, turn})`. Arm 0 is over the track, .505 over the aisle (home), 1 over the stand. `stand(M)`. `landing(M)`: turn it half round for the other end. Triangles: 7,798, 1,384, 1,358.

## Where sizes come from

- Loading spot: `work/port-engineer/model3d.json`, `dock.py`, `spec/numbers.json`.
- Cart, packs, wheels: `work/model3d-cart/cart.js`, `work/car-engineer`.
- Plants: `work/build-planner`, `web/scenes-*.js`.
- Wall map: `web/data/map.js` and `web/data/land/index.js`, thinned out.

## Guesses (usual machines of that kind)

- Halls, cranes, robots (2.8 m reach), lathe, jacks, swap machine, spray arch.
- Melt shop: furnace 8.6 m across, rods .68 m, ladle 4 by 4.6 m, bucket 4.9 by 4.7 m, crane 21.5 m up.
- Plate mill: stand 8.1 m tall, rolls 1.0 and 1.9 m, slab .25 by 2.2 by 5 m, plate .06 m by 21 m. Real plate for the cart is thinner.
- Robot factory: hall 57 by 20.5 m, board 2.5 by .82 m, flat box 2.58 by .95 m, human-shaped robots 1.7 m.
- Control room: 16.8 by 15 m, 48 screens. Route and stops are the project's; the rest on the screens is made up. Strings on the map run about 90 times too fast.

## Weak spots

- People are simple: fine from 3 m, not closer.
- Assembly and scrapline are a little over budget.
