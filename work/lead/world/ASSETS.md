# How to make a model for the realistic 3D world

The owner's words: "the 3d modeling needs to be improve completely it needs to be realistic". So: like a photo of a real place, not a tabletop model.

**Files.** `web/real/look.js` (lead's; read it, don't change it) makes sun, sky, haze, shadows, soft shade in corners and about 40 photo-like surfaces. `web/realtest.html` shows one model in that light. three.js r128, global `THREE`, plain JavaScript, no modules, no downloads, no picture files.

**Your file** adds to one table: `window.ASSET = window.ASSET || {}; ASSET.name = (M, L, opt) => ({ group, tick(t), far, foot: [x, z], spots: {...} });`
- Units are meters, true scale. y is up, y = 0 is the finished ground. Every size comes from the project's files or a real plant of that kind (put the source or the word "guess" in your notes).
- `M('paint:#b23a1e')` gives a surface; the names are the keys of `KIND` in look.js (paint, box, clean, galv, steel, alu, cast, rust, rail, rubber, plastic, hv, cable, copper, grease, concrete, asphalt, gravel, ballast, soil, grass, wood, siding, lap, brick, shingle, roof, plaster, line, glass, window, lens, lamp, tail, glow, lit). Most take `:#hex`. `M(name, wear)` with wear 0 to 1. Surfaces find their own way round a shape, in meters: no uv needed. Ribs of `siding` run up and down on walls. Colors are what the eye sees; keep big things muted, as real ones are.
- Merge everything that doesn't move into one geometry per surface. Things that repeat (more than about 12) are `THREE.InstancedMesh`. Hard edges on boxes, smooth normals on round things.
- `far` is the same place for a view from over a mile away: at most 3,000 triangles.
- `tick(t)` moves what moves, t in seconds: steam (soft sprites made from a small canvas picture), cranes, trucks, robots.
- `spots` names good camera views: `{ name: { at: [x,y,z], from: [x,y,z], fov, say: 'one plain sentence' } }`.
- No real company's name, logo or trade dress. No weapons anywhere, and nothing about military loads.

**What makes it look real.** Details at every size: big shape, then doors, windows, downpipes, vents, ladders, railings, pipe racks, light poles, then bolts, stains and small clutter near a camera. Nothing perfectly clean, nothing perfectly spaced. People-sized things (doors 2.1 m, rails 1.1 m, cars 4.7 m) so the eye reads the scale. Roofs have rows of fans and pipes. Yards have cracks, tire marks, stop bars, parked cars, fences, grass strips.

**Look at your work.** `bash work/lead/world/shot.sh <out folder> "<picture name>|http://localhost:8765/realtest.html?n=12&quiet=1&js=<path from web/>&thing=<name>&view=yaw,pitch,dist&at=x,y,z&hour=10&ground=concrete|1400|800"`, run from the project root. Several jobs in one call are faster than several calls. It waits for the one hidden browser this laptop can carry, and prints triangles, draw calls and ms a frame. Other settings: day (0 to 365), cloud, haze, snow, wet, fov, wear, hall=.7 (indoor light, `L.hall`), warm, sh (half width of the shadow picture in meters). Leave out `quiet=1` to see the numbers on the page. An error shows as `ERROR ...`. The server at port 8765 is already running and serves web/; reach your folder from there as `js=../work/...` only if a copy sits in web/ (the server does not go above web/), so write your file straight into `web/real/`.
