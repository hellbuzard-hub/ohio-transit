"""Which paths jam Columbus South, whoever dispatches? For each hour, adds up the time asked for by paths that all block each other.
Over 100% means no order of trains can clear it. Run: python3 columbus.py (after junction.py)"""
import collections, itertools
from junction import *
def load(ev,h,paths_only=False,crossing=True,svc=lambda n:26.5+n*43.67/FPS):
    P=ports(h); D=collections.defaultdict(lambda:[0]*24)
    for t,_,i,o,n in ev:
        m=("port" if i<0 else i//2,"port" if o<0 else o//2)
        if paths_only and "port" in m: continue
        D[m][int(t)%24]+=svc(n)
    M=list(D); pt={m:(spot(P,m[0],True),spot(P,m[1],False)) for m in M}
    con=lambda a,b:a[0]==b[0] or a[1]==b[1] or (crossing and cross(*pt[a],*pt[b]))
    best=(0,None,0)
    def grow(c,rest):
        nonlocal best
        for hr in range(24):
            s=sum(D[m][hr] for m in c)
            if s>best[0]: best=(s,c,hr)
        for k,m in enumerate(rest):
            if all(con(m,x) for x in c): grow(c+[m],rest[k+1:])
    grow([],M); s,c,hr=best
    over=sum(sum(D[m][k] for m in c)>3600 for k in range(24))
    nm=lambda x:"port" if x=="port" else HUB[[z for z in LEG[x] if z!=h][0]]
    return s/3600,hr,over,[f"{nm(a)}>{nm(b)}" for a,b in c]
for boxes in (10000,15000):
    L=[(float(a),int(b),int(c),int(d),int(e)) for a,b,c,d,e in (l.split() for l in open(f"j{boxes}.txt"))]
    print(f"\n{boxes} a day. Worst hour's load on the tightest set of paths; hours over 100%")
    for h in (4,3,0,8):
        ev=[x for x in L if x[1]==h]; print(" ",HUB[h],"| cars through or stopping",sum(x[4] for x in ev))
        for nm,k in (("all on one level",{}),("same, port traffic on its own bridges",dict(paths_only=True)),("bridges everywhere, only splits and meets",dict(crossing=False))):
            s,hr,ov,c=load(ev,h,**k); print(f"     {nm:42s} {s:.0%} at hour {hr}, {ov} hours over; {', '.join(c)[:150]}")
