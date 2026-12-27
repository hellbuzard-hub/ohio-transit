# The 3D: how it is put together (December 26, 2026)

**One picture machine.** The page runs one 3D picture at a time. The film (`web/real/life.js`) owns it and lends it to "Every place up close" (`web/real/spots.js`), with `lend` and `home`. Scroll back to the film and it goes on by itself, unless it was paused.

**The film.** `makeLife(host, {quality, dpr, debug, play, keep, base})`. `story()` picks about 26 moments out of one cart's life, `atDay(t)` gives the moment for any date, `after(p)` the next one in order. The life itself comes from `web/real/record.js`: one number in, the same life out every time. `node web/real/record-test.js` draws 300 lives and compares them with the plan.

**The land.** `build_world.py` packs heights every 50 m, fields, woods, roads, streams and houses from public maps for all 338 miles into `web/data/land/`, a piece at a time. After `python3 work/lead/world/build_world.py index`, always run `find_yards.py first`, `find_yards.py toledo` and `find_yards.py dayton`, then `truck_roads.py` (the road from every yard's gate to the nearest public road) and `i71_crossings.py` (which roads pass under I-71 near Cleveland and which go over it), because the index step drops all of these.

**Two mile scales on the first line. Mind this.** In `work/route-own/profile_own.csv` the column `mile` is the plan's fixed 227-mile scale. The true distance along the drawn line differs from it by up to 1.4 miles. Its longitude and latitude are true. We once read heights by that column as if it were the true distance, and the track lay up to 89 feet under or above the ground. `node work/lead/world/check_heights.js` now checks every 40 m of all three lines.

**Loading.** `L.prepare(cam, groups, {lights})` in `look.js` builds all graphics programs side by side. The land is built in steps, one at each change of view, while the first moments play indoors.

**Test pages** (they are not part of the page):
- `web/reallife.html?cart=2417&at=5&t=8`, or `&sheet=0:8,1:20&cols=3&n=1000` for many moments on one picture. `&cost=1` lists where the first load spends its time.
- `web/realplaces.html?n=1000&q=1&cols=3&sheet=cars:0,steel:1:evening:fall`: place, view, hour, season.
- `web/realland.html`, `web/realride.html`, `web/realtest.html`: a piece of land, one scene of a trip, one model.
- `film_check.js` plays a cart's whole film and lists every solid thing the camera goes through. `film_strip.js` takes pictures out of a film that really plays. How to run them stands on top of each file.
- Take pictures with `bash work/lead/world/shot.sh <folder> "<name>|<url>|<width>|<height>[|@script.js]"`. One hidden browser at a time.

**Cleveland's yard** stands at true mile 219.7, west of I-71, in Medina County, not at the end of the line: every strip nearer the end is a park or has homes close by. `work/lead/north_yard/find.py` (search), `parks.py` (parks and protected land), `farther.py` (what it costs), `work/lead/world/port_way.py` (its way out of the middle of the highway). The first line ends there. The tracks that go on north in the middle of I-71 come with the branch to Toledo; the 3D shows the finished plan, so they are drawn, and the text says they come later.

**Roads across I-71 near Cleveland.** Six roads and a river pass under the highway and our tracks, seven old bridges go over (`i71_crossings.py`, from Ohio's bridge list). The ground in `web/data/land/` doesn't know the openings, so `land.js` digs them (`roadLow`, `dug`) and `way.js` draws the bridges. How deep a road lies there is our guess: 16 ft of room.

**Truck roads.** Every yard has a gate and a road to the nearest public road, 4.2 miles in all. `truck_roads.py` finds the cheapest way over the real ground and keeps away from houses. Nobody has walked them.

**The camera is part of the world.** Cars and trucks change lanes round it (`dodge` in `way.js`). Under a road bridge it comes in close and low, between the posts (`under` in `ride.js`). The maps of buildings and roads don't fit to the meter, so houses that reach onto a road go back to the roadside, and what stands on a highway is left out (`settle` in `grow.js`). The banks of a road that crosses at a slant are cut back along the tracks (`foot` in `way.js`).

**Rivers** lie on the ground that is drawn. A named river has a width set by eye (guess). **Grass** close to the track is drawn blade by blade and thins out with distance.

**The report's pictures** all come from this 3D: `bash work/lead/report/pics.sh <folder> [cards|wide|cover|cut]`.

**Not real, and said so on the page:** every trip in a life is a play made with the plan's numbers; the plants are our own drawings on real ground; people in the halls look simple from closer than about ten feet.
