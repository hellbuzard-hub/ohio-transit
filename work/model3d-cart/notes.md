# The cart and its box (cart.js)

`web/real/cart.js` is an exact copy.

## From the engineers

From `spec/numbers.json` unless another file is named.

- 43.67 ft over the locks, 28 ft between axles, 96 in wide, box floor 46 in up, 31,484 lb empty.
- 33 in wheels, 56.5 in gauge. Four 127 hp motors, 9.5 to 1 gears. Two 60 kWh battery packs. No engine.
- Lock: shape and movement from `work/lock-engineer/lock.py`. 50,000 lb in use.
- Frame, springs, brakes, packs: `work/lead/car2/build.py`.

## Drawn by me (guesses)

Hoses, cable paths and trays, brackets, bolts, steps, hand levers, stop buttons, radio tags, sensor covers, lamps, signs, dirt, the box's door gear.

- The worn battery drops 64 in straight down into a pit, on its own cradle.
- The gear that slides the box belongs to the port, not the cart. So `slide` only opens the four box locks.

## How to use it

- `cart.seat.add(box.group)` sets the box on the springs.
- Extra `set` keys: `shoeLeft` (the other power shoe), `grime` (0 is factory new, 1 is filthy), and `doors` on the box.
- Dirt and letters are in the part `plates`: show it last.
- The lamps have a halo but throw no light. Add a spotlight for night.
- With `look.js`, wrap your own materials in `L.air()`, or they will not show.

## Materials

No new names. Signs, dirt and lamp halo are pictures made in code.

## Counts, with limits in brackets

- cart: 44,925 triangles (45,000), 35 draw calls (35)
- mid: 3,988 (4,000), 12 draw calls
- far: 296 (300), 1 draw call
- box: 13,818 (14,000), 6 draw calls (10)
- boxMid: 904 (1,200), 3 draw calls

## Watch out

- I lettered the full name, not "OSL": from memory, the real Oregon Short Line used it. Not checked.
- The box code, QOHU 241706 2, is invented. Not checked against the official list.
- The folded power shoe stands 1.5 in past the box's side (49.5 in from the middle). Port walls need that room.
- The shared "cast" surface looks like bark closer than 3 ft, so only wheels and axles use it.
- `look.js` ignores shade from anything closer than 36 cm (`bias` -.0004 times 899 m). So slivers of sun show on the shaded side of boxes. `bias` -.00002 with `normalBias` .02 cured it in my tests: `shots/r3/shadow_*`.
