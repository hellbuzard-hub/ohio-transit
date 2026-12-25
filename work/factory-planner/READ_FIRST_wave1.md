# Read this first: a note from the lead

**You are picking this job up part way.** An earlier try was cut off by the usage limit. Before anything else, read these in your folder: RESEARCH_SO_FAR.md (the pages you opened, what they said, your own notes, what your scripts printed), then your numbers.json, report.md, FROM_LEAD.md and scripts if you have them. Trust that research. Don't open those pages again unless a number that moves a result rests on one.

**Be lean, so you can finish.** Every step resends everything you have read so far. So never print a whole file, page or data set: pull out the lines you need. Write a full rough report.md within your first 15 steps, then improve it. Aim to be done in about 60 steps. A finished, honest report beats a perfect half.

**Save as you go.** A usage limit can still cut everyone off. What is saved survives, and a rerun picks up from it.

**This laptop.** It has 8 GB of memory with about 1 GB free, and up to thirty agents share it.
- Keep each script under about 200 MB and about a minute. Run one script at a time.
- `python3` works (3.15, with numpy and shapely). Node 22 works. There is no gcc: for C, use `bash work/lead/cc.sh in.c out.js`, then `node out.js`. Do without other packages.
- To look at a drawing: `bash work/lead/shot.sh in.svg out.png 1200 800`, then open the PNG. Don't use the app's browser pane, because everyone would share it.
- Search with WebSearch (load it with ToolSearch if you don't see it). Read pages with WebFetch or the web-fetch agent. A page you have not opened is not a source.

**Don't commit, and don't start helpers.** The lead does the first and has started the helpers there is room for.

**Planning numbers.** Use these until the owner decides, and say in your report where yours differ.

| Thing | Use for now | Who decides |
| --- | --- | --- |
| Car, empty, with locks, bigger battery and pickup | 38,000 lb is the goal; today it is 45,680 | car |
| Box floor above the rail | 64 in today, may drop | car |
| Track | slab track, top of rail 7 in above the ground | line |
| Battery | 60 kWh, 250 kW in and out | power sizes it, car carries it |
| Power pickup | beside the track, low down | power picks height and side, car finds the room |
| Lock | on the centerline, height open | lock picks height and pocket size, car's end frame carries 50,000 lb with twice that in reserve |
| Miles along I-71 | highway mile markers: 0 at the Ohio River in Cincinnati, rising north to Cleveland | line |
| Town names in data files | exactly the 20 hub names in sim/swarm.c | factory |

**Files others will read.** Map layers are GeoJSON, points as [longitude, latitude], with `i71_mile` on anything along I-71. Drawings are SVG on white, sized in feet and inches, readable on a phone.

**An auditor checks everything.** It re-runs your scripts and opens your links before any number is accepted. It has already gone through the starting numbers: see work/auditor/start.md. A target counts only when its proof runs, so name the script that proves each "done when" line and the line it prints. If you miss one, say so plainly. A true miss is worth more than a soft pass.

## For you

- `demand.csv` starts with the columns from, to, boxes_per_day, what, source. `from` and `to` must be exactly the hub names in sim/swarm.c, because the traffic model reads them. Add any other columns after those: shipper, plant, and whether the count is sourced or a guess.
- The total has to add up from that file. Report two totals: boxes a day that rest on a source, and boxes a day that rest on a guess. The user must be able to see the split.
- A link that proves what a plant makes does not prove its freight runs between two of our hubs. Say which part is proven.
- Count a flow only if both ends sit on or near the line. If one end needs a local truck trip, say so, because that trip wipes out the savings.
- The map file is `sites.geojson`: the 25 plants, the three for day one, and the 20 new sites.
