# The web page

Open `index.html` through a small web server (`python3 -m http.server 8765 --directory web`), not by double-clicking it.

| File | What it is |
| --- | --- |
| `index.html` | the page: all its words, and the few lines that fill in numbers |
| `data/facts.js` | every number on the page, made by `build_facts.py` from `spec/numbers.json` |
| `data/map.js`, `data/trips.js`, `map.js` | the moving map: the route (`build_map.py`) and one simulated day (`build_trips.py`) |
| `data/life.js`, `real/record.js` | the facts and dates of a cart's life (`build_life.py`), and one whole life for any cart number |
| `data/land/` | the real land along the line, in pieces: heights, fields, woods, roads, streams and houses from public maps (`work/lead/world/`) |
| `real/look.js` | light, sky, weather and surfaces for the 3D |
| `real/land.js`, `real/grow.js`, `real/way.js`, `real/stops.js` | ground, trees and crops, the track with its bridges and the roads it crosses, the ports |
| `real/cart.js` | the cart, part by part, to scale |
| `real/halls*.js` | the insides: welding, assembly, tests, repairs, scrapping, the steel mill, a robot factory, the control room |
| `real/places*.js`, `real/plants.js` | the big plants, and where each stands on the real land |
| `real/runs.js`, `real/ride.js` | carts that pass by, and the scenes of a trip: load, lock, leave, run, split, unload, break down |
| `real/life.js` | the film at the top of the page: one random cart from flat steel to scrap |
| `real/spots.js` | "Every place up close" |
| `branches.js`, `sea.js`, `china.js` | the small branch map, the line to the sea, the goods against China |

`real*.html` are test pages for the 3D. The page itself does not use them.
