"""Every car breaks down sometimes. Puts real commuter-train breakdown rates into the traffic engineer's own model (traffic_rr.js).
Run: python3 breakdowns.py   about a minute.
Rate: Long Island Rail Road electric cars, last 12 months in data/mdbf_lirr.csv (a failure = train late over 5 min 59 s at the end of its trip).
Mix of failures and minutes below are guesses, built on swarm-control's 2, 10, 25 minute steps."""
import json, random, subprocess, math
FLOW=json.loads(subprocess.run("node traffic_rr.js boxes=10000 days=1 fleet=3900 slot=10 GAP=26.5 chaseto=0.000001 seed=1".split(),capture_output=True,text=True).stdout)["legs"]
from junction import LEG
MI=[24,32,55,58.4,54,34.8,39.3,40.5,33,24,38,34,33,45,44,26,55,33,36,33,45]
push=lambda d:d/20*60-d/45*60          # min the string behind loses while a dead car is pushed d miles at 20 mph
def mins(kind,side): return {"easy":5,"hand":25+2+10+push(side/2),"stuck":300}[kind]
def day(seed,mdbf,mix,side,boxes=10000,fleet=3900,cap=None):
    R=random.Random(seed); rows=[]
    for e in range(42):
        lam=FLOW[e][3]*boxes/10000*MI[e//2]/mdbf*2      # two days: the counted one and the run-out
        k=0; t=R.expovariate(1)
        while t<lam:
            u=R.random(); kind="easy" if u<mix[0] else "hand" if u<mix[0]+mix[1] else "stuck"; m=mins(kind,side)
            if cap and m>cap: m=cap
            rows.append((e,24+48*t/lam,m/60,R.random()*MI[e//2])); t+=R.expovariate(1)
    open("brk.txt","w").write("".join("%d %.4f %.4f %.3f\n"%r for r in rows))
    r=json.loads(subprocess.run(["node","traffic_rr.js",f"boxes={boxes}","days=1",f"fleet={fleet}","slot=10","GAP=26.5","chaseto=0.000001",f"seed={seed}","brk=brk.txt"],capture_output=True,text=True).stdout)
    return len(rows)/2,r["within_hour"],r["rrheld"],r["worst_late_h"]
if __name__=="__main__":
    miles=sum(FLOW[e][3]*MI[e//2] for e in range(42)); print(f"car-miles a day {miles:,.0f}; sheet says 4,333 x 101,000 / 365 = {4333*101000/365:,.0f}")
    for n,m in (("LIRR M-9, newest",590143),("LIRR M-7",279648),("whole LIRR fleet",155931),("M-3, oldest",45159)): print(f"  {n}: one failure in {m:,} miles = {miles/m:.1f} a day on our line")
    for nm,md,mix,side,cap in (("no failures",1e12,(1,0),5,None),("M-7 rate, 70/25/5, side track every 5 mi",279648,(.7,.25),5,None),("same, side tracks only at the 4 port exits (57 mi)",279648,(.7,.25),57,None),
        ("same, 57 mi, stuck car passed on the other track in 60 min",279648,(.7,.25),57,60),("M-7, side track 10 mi, stuck car passed in 60 min",279648,(.7,.25),10,60),("whole LIRR rate, 57 mi",155931,(.7,.25),57,None),("M-9 rate, 57 mi",590143,(.7,.25),57,None)):
        q=[day(s,md,mix,side,cap=cap) for s in range(1,11)]; w=[x[1] for x in q]; print(f"{nm:60s} {sum(x[0] for x in q)/10:4.1f} a day | within an hour: mean {sum(w)/10:.1%}, worst of 10 days {min(w):.1%} | cars held a day {sum(x[2] for x in q)/10:,.0f}")
