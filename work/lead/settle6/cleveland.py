"""How many boxes a day would use a track into Cleveland itself, on the corrected freight list (total.py). Audit 3 found the ports helper's 1,070 too high: it took Cleveland's share of every box in Ohio.
Here each listed flow counts only if it ends in Cleveland and rides the first line or a branch. The general freight goes town to town as in total.py, and the pairs with Cleveland in them count. Run: python3 work/lead/settle6/cleveland.py      Writes cleveland.json.
Before December 26, 2026 the general freight took Cleveland's share of the traffic model with the loop, towns included that the branches don't reach."""
from total import *
G5F = rd("work", "factory-planner", "mega_flows.csv"); listed = [f.n[1] for f in F if f.group in ("The steel mill", "The chip plants", "Shippers we can name") and "Cleveland" in f.what.split(":")[0].split(" to ")]
d_, PAT = NT.ways(), NT.pattern(); goes = {(w["group"], w["a"], w["b"]) for w in WANT if w["general"] and rides(w, d_) is not None}; into = lambda grp: sum(v for (a, b), v in PAT.items() if "Cleveland" in (a, b) and ({a, b} <= NT.FIRST_TOWNS or (grp, a, b) in goes))
now = [sum(listed) + into("Freight that moves today") * TODAY[i] * SWITCH[i] + into("Amazon") * (150, 400, 850)[i] for i in range(3)]
m5 = J("work", "mega-5000", "mega5000.json")["people_near"]; north = m5["Cleveland"]; people = sum(m5[k] for k in m5 if k in ("Cleveland", "Mansfield", "Cincinnati", "Dayton", "Middletown"))
coil_up = more_coil / coil * sum(float(q["boxes_per_day"]) * 350 / 300 for q in G5F if q["project"] == "steel" and q["to"] == "Cleveland" and q["what"].startswith("steel coil"))
yard = half * .5                                                              # the second train yard's boxes go to the people near Cleveland, Mansfield and Cincinnati: about half to Cleveland (guess, by people)
allin = now[1] + yard + coil_up
C = J("work", "ohio-ports", "ports.json")["links"]["cleveland"]; needs = C["pays_at"]
print(f"people near: {m5}")
print(f"boxes a day into Cleveland: in sight {now[1]:.0f} ({now[0]:.0f} to {now[2]:.0f}); with the second train yard and the full-size mill {allin:.0f}. The link pays at {needs[1]:.0f} ({needs[0]:.0f} to {needs[2]:.0f})")
json.dump(dict(in_sight=[round(v) for v in now], with_yard_and_mill=round(allin), pays_at=[round(v) for v in needs]), open(os.path.join(H, "cleveland.json"), "w"), indent=1)
