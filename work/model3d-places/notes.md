# The seventeen big places

Load `look.js`, `places.js` (shared builders), then `places-2.js`, `places-3.js`, `places-4.js`. Then `ASSET.millyard(L.M, L, opt)`.

`places-4.js` is made by `build4.sh` from `p4-a.js` to `p4-g.js`. Edit those.

**Counts** are triangles/far version/draw calls. Ground in meters.

| Place | Ground | Counts | Main sizes, m |
|---|---|---|---|
| millyard | 1460x940 | 113,100/2,902/39 | from the old scene |
| carworks | 1100x660 | 75,900/1,319/32 | hall 360x110 |
| factorypark | 1520x640 | 100,700/1,285/35 | six halls 195x427 |
| trainyard | 1260x300 | 49,600/946/32 | |
| nuclear | 1520x1120 | 101,800/2,662/35 | towers 157 high |
| chips | 1420x960 | 110,500/2,707/36 | halls 244x152 |
| appliance | 1440x1020 | 89,800/760/29 | four halls 610x350 |
| defense | 900x700 | 52,200/330/28 | halls 329x195, 305x195 |
| warehouse | 1180x740 | 93,000/642/32 | center 305x183 |
| research | 680x660 | 70,700/767/35 | loop 122 radius |
| water | 880x500 | 43,000/1,308/28 | round tanks 35 wide |
| converter | 400x320 | 48,400/488/22 | hall 91x64 |
| seaport | 1040x520 | 89,700/2,848/36 | ship 366 (1,200 ft) |
| lakeport | 700x460 | 64,500/2,740/36 | ore boat 305 (1,000 ft), box ship 140 |
| tunnel | 560x440 | 81,000/2,416/27 | ridge 118 high |
| swapyard | 620x380 | 85,700/1,982/36 | trucks change boxes every 200 s |
| railhub | 1300x330 | 89,100/1,540/33 | 44 stands, train of 47 cars |

**Where sizes come from.** The old scenes in `web/`, which are mostly guesses. Car length and box floor (46 in) come from `spec/numbers.json`. Everything else: guess. The swap yard's clock runs fast: the plan's guess is an hour and a half a turn.

**What you get back.** `group`, `far`, `tick(t)`, `foot`, `spots`, `port`, `free()`. More: `carworks.cars` and `.loop`; `factorypark.ports`; `warehouse.ports`; `research.loop`; `trainyard.tracks` and `.pad`; `lift` (how high the yard stands above the land or water) on seaport, lakeport and swapyard.

**Options.** `{ track: false }` no track beside the port. `{ lake: false }` no lake at nuclear. `{ px: 1024 }` smaller ground picture, for phones. `{ wide: false }` no country round seaport, lakeport or swapyard.

**Good to know**
- The track lies on the side of negative z, rail top at y = 0.66, box floor at y = 1.828.
- From over a mile away set the camera's near limit to 1 m or more.
- Names on the boxes are made up: sixteen words, one for each color.
- `places-4.js` also gives the first twelve places our orange cart, as in `cart.js`.

**Tests in this folder.** `spots.sh` and `late.sh` take pictures, `check.js` tests all places, `all.js` counts, `err.js` finds broken surfaces. Last run: 0 problems.

**Weak spots.** Five of the first twelve are over 90,000 triangles. Within about 15 m, trees, people and trucks look simple. City blocks are painted flat.
