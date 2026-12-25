"""How many boxes a day would use a track into Cleveland itself, on the corrected freight list (total.py). Audit 3 found the ports helper's 1,070 too high: it took Cleveland's share of every box in Ohio.
Here each listed flow counts only if it ends in Cleveland, and the general freight takes Cleveland's share in the traffic simulation. Run: python3 work/lead/settle6/cleveland.py      Writes cleveland.json."""
from total import *
hub = next(x for x in J("work", "traffic-engineer", "results.json")["6000"]["hubs"] if x[0] == "Cleveland"); SHARE = (hub[1] + hub[2]) / 6000      # a box is counted once at each end; 6,000 boxes have 12,000 ends, and either end in Cleveland uses the link
G5F = rd("work", "factory-planner", "mega_flows.csv"); listed = [float(q["boxes_per_day"]) * 350 / 300 for q in G5F if "Cleveland" in (q["from"], q["to"])] + [float(q["boxes_per_day"]) for q in rd("work", "factory-planner", "demand.csv") if "Cleveland" in (q["from"], q["to"])]
gen = [sum(f.n[i] for f in F if f.group in ("Freight that moves today", "Amazon")) for i in range(3)]
now = [sum(listed) + SHARE * g for g in gen]
m5 = J("work", "mega-5000", "mega5000.json")["people_near"]; north = m5["Cleveland"]; people = sum(m5[k] for k in m5 if k in ("Cleveland", "Mansfield", "Cincinnati", "Dayton", "Middletown"))
coil_up = more_coil / coil * sum(float(q["boxes_per_day"]) * 350 / 300 for q in G5F if q["project"] == "steel" and q["to"] == "Cleveland" and q["what"].startswith("steel coil"))
yard = half * .5                                                              # the second train yard's boxes go to the people near Cleveland, Mansfield and Cincinnati: about half to Cleveland (guess, by people)
allin = now[1] + yard + coil_up
C = J("work", "ohio-ports", "ports.json")["links"]["cleveland"]; needs = C["pays_at"]
print(f"people near: {m5}")
print(f"boxes a day into Cleveland: in sight {now[1]:.0f} ({now[0]:.0f} to {now[2]:.0f}); with the second train yard and the full-size mill {allin:.0f}. The link pays at {needs[1]:.0f} ({needs[0]:.0f} to {needs[2]:.0f})")
json.dump(dict(in_sight=[round(v) for v in now], with_yard_and_mill=round(allin), pays_at=[round(v) for v in needs]), open(os.path.join(H, "cleveland.json"), "w"), indent=1)
