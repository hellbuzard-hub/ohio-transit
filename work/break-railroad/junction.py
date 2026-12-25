"""Does the junction work at the peak hour, and how often do its switches move? Reads the log from traffic_rr.js (the traffic engineer's model plus a log).
Run: python3 junction.py     Two readings of swarm-control's rule 5:
 strict  = 'one string at a time' for the whole junction, asked for 2,200 ft + 15 s out, held until the tail is clear
 flat    = only paths that cross, split or meet wait for each other, 26.5 s plus the string's length (all tracks on one level)"""
import math, subprocess, collections, json, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
HUB="Cleveland,Elyria-Lorain,Mansfield,Columbus North,Columbus South,Jeffersonville,Cincinnati,Middletown,Dayton,Springfield,Sidney-Anna,Lima,Findlay,Toledo,Sandusky-Norwalk,Lordstown,Newark,Coshocton,Dennison,Mingo Junction".split(",")
LEG=[(0,1),(1,14),(14,13),(0,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,10),(10,11),(11,12),(12,13),(4,9),(9,8),(0,15),(4,16),(16,17),(17,18),(18,19)]
LON=[-81.8,-82.1,-82.4,-82.88,-82.93,-83.56,-84.4,-84.35,-84.19,-83.8,-84.18,-84.07,-83.68,-83.56,-82.62,-80.87,-82.4,-81.86,-81.33,-80.63]
LAT=[41.38,41.38,40.7,40.12,39.85,39.63,39.23,39.5,39.87,39.9,40.37,40.74,41.04,41.57,41.33,41.17,40.06,40.27,40.395,40.32]
FPS=66.; CLEAR=600/FPS      # 600 ft of junction to clear: guess
def run(boxes,fleet,seed):
    f=f"j{boxes}.txt"; r=json.loads(subprocess.run(["node","traffic_rr.js",f"boxes={boxes}","days=1",f"fleet={fleet}","slot=10","GAP=26.5","chaseto=0.000001",f"seed={seed}",f"log={f}"],capture_output=True,text=True).stdout)
    return r,[(float(a),int(b),int(c),int(d),int(e)) for a,b,c,d,e in (l.split() for l in open(f))]
def ang(h,e):   # direction of the far end of leg e (either way) from hub h
    a,b=LEG[e//2]; o=b if a==h else a; return math.atan2(LAT[o]-LAT[h],(LON[o]-LON[h])*.76)
def ports(h):
    ls=[i for i,l in enumerate(LEG) if h in l]; A=sorted((ang(h,2*i),i) for i in ls)
    g=max(range(len(A)),key=lambda k:(A[(k+1)%len(A)][0]-A[k][0])%(2*math.pi) or 2*math.pi); w=(A[(g+1)%len(A)][0]-A[g][0])%(2*math.pi) or 2*math.pi
    return {**{i:a for a,i in A},"port":A[g][0]+w/2}
def spot(P,leg,inward):  # keep right: the track in is a little clockwise of the center seen from outside, the track out a little the other way
    return (P[leg]+(.05 if inward else -.05))%(2*math.pi)
def cross(a,b,c,d):
    a,b=sorted((a,b)); return (a<c<b)!=(a<d<b)
def queue(ev,h,mode):
    P=ports(h); mv={}
    free={}; w=[]; busy=0; one=0
    for t,_,i,o,n in sorted(ev):
        il="port" if i<0 else i//2; ol="port" if o<0 else o//2; m=(il,ol); t*=3600
        if m not in mv: mv[m]=(spot(P,il,True),spot(P,ol,False))
        if mode=="strict":
            s=2200/FPS+15+n*43.67/FPS+CLEAR; st=max(t,one); one=st+s; w.append((t,st-t)); busy+=s
        else:       # take the first opening long enough, even one that a waiting string left behind
            s=26.5+n*43.67/FPS; iv=sorted(x for k,L in free.items() if k==m or k[0]==il or k[1]==ol or cross(*mv[k],*mv[m]) for x in L if x[1]>t); st=t
            for p,q in iv:
                if p-st>=s: break
                st=max(st,q)
            free.setdefault(m,[]).append((st,st+s)); w.append((t,st-t))
            if len(w)%200==0: free={k:[x for x in L if x[1]>t] for k,L in free.items()}
    return w,busy
if __name__=="__main__":
    out={}
    for boxes,fleet in ((10000,3900),(15000,6600)):
        r,L=run(boxes,fleet,1); by=collections.defaultdict(list); [by[x[1]].append(x) for x in L]
        rows=[]
        for h,ev in by.items():
            hr=collections.Counter(int(x[0]) for x in ev); pk=max(hr.values()); W,b=queue(ev,h,"strict"); F,_=queue(ev,h,"flat")
            li,lo,th={}, {},0; one=collections.Counter()
            for t,_,i,o,n in sorted(ev):
                if i>=0: c=li.get(i,o)!=o; th+=c; one[i]+=c; li[i]=o
                if o>=0: th+=lo.get(o,i)!=i; lo[o]=i
            rows.append((len(ev),HUB[h],pk,b/86400,max(x[1] for x in W)/60,sum(x[1] for x in F)/len(F)/60,max(x[1] for x in F)/60,th,max(one.values()),sum(26.5+x[4]*43.67/FPS for x in ev if int(x[0])==max(hr,key=hr.get))/3600))
        rows.sort(reverse=True); out[boxes]=rows; print(f"\n{boxes} a day: junction | strings and single cars a day | in the peak hour | strict: share of day used, longest wait min | flat: mean, longest wait min | switch moves a day")
        for x in rows[:6]: print(f"  {x[1]:15s} {x[0]:5d} {x[2]:4d} | {x[3]:.0%} {x[4]:.0f} | {x[5]:.1f} {x[6]:.0f} | {x[7]}, busiest way in {x[8]} | one string at a time at 26.5 s: {x[9]:.0%} of the peak hour")
        print("  whole network: switch moves a day",sum(x[7] for x in rows)); 
        H=collections.Counter(int(x[0])%24 for x in L if x[3]==11 or x[3]==10); print("  strings an hour onto Columbus North-South, both ways, hour 0 to 23:",[H[k] for k in range(24)])
    json.dump(out,open("junction.json","w"))
