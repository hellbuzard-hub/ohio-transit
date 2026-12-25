"""People, snow, wheels, switches, and a dead car minute by minute. Run: python3 upkeep.py    Inputs marked guess are guesses."""
import json, random, subprocess
from junction import LEG
CARS=4333; MI=101000; LINE=227; ALL=695; HRS=6.5; COVER=365/225     # hours of real work in a shift, days a job must be covered over days a person works: guesses
print("== dead car, car 6 of 10, 2 am. Minutes until strings behind move")
J=json.load(open("junction.json"))
push=lambda d:d/20*60
for nm,first in (("A. power dead, neighbors let its brakes off, nine cars carry it to its port",5),("B. brakes stuck: 2 find + 25 drive + 10 free by hand",37)):
    print(f"  {nm}: {first} min"+("" if first==5 else f"; then 20 mph to a side track: clear at {first+push(2.5):.0f} min (one each 5 mi, half way on average), {first+push(28.4):.0f} (4 on 227 mi, half of 57), {first+push(57):.0f} worst"))
n=(23+26+21+19)/4/2; print(f"  strings an hour each way there from midnight to 4 am: {n:.0f}, one each {60/n:.1f} min, not 26.5 s. Caught behind a 37 min stop: {37/60*n:.0f}")
print(f"  bases so a worker is there in 25 min (50 mph in snow, 5 min to dress, guess): one per {2*50*20/60:.0f} mi = {ALL/(2*50*20/60):.0f}; two people round the clock (4.5 shifts): {ALL/(2*50*20/60)*2*4.5:.0f} jobs")
print("== daily look-over, if each car counts as a locomotive (49 CFR 229.21)")
for m in (8,15,25): h=.9*CARS*m/60; print(f"  {m} min a car (guess): {h:,.0f} hours a day = {h/HRS*COVER:.0f} jobs, of 361 car mechanics planned")
print("== track inspection, 45 mph needs class 4 (class 3 stops at 40): twice a week")
h=2*LINE/10+2*8*4*.25; print(f"  I-71, both tracks at once at 10 mph (guess): {h:.0f} hours a week, all 695 miles {h*ALL/LINE:.0f}. Two people a truck: {h*ALL/LINE*2/ (HRS*5):.0f} jobs. Fits in 278")
print("== snow. The line engineer counts only what falls between the walls")
for ft in (0,10,22,34): 
    a=(36+2*ft)*9.2/12/3; print(f"  plus {ft} ft of highway each side plowed in: {a:.1f} sq ft a day, strip holds {21.67/a:.1f} days")
print("== wheels")
for life in (250e3,487.5e3): print(f"  life {life:,.0f} mi: {life/MI:.1f} years, {CARS*2/(life/MI):,.0f} axles a year, {CARS*2/(life/MI)/365:.1f} a day")
for y in (.7,2.4): print(f"  port curves (break-physics): lead axles recut every {y} years = {CARS/y/250:.0f} to {2*CARS/y/250:.0f} axles a working day")
print("  a locked wheel sliding from 45 mph on ice: slide ft, flat in inches at wear factor 1e-4 and 1e-3 (guess), limit 2.5 in")
for mu in (.05,.1):
    d=20.12**2/(2*9.81*mu); f=[(k*mu/mu*109e3*d/3e9*12*.419/.04)**(1/3)*39.37 for k in (1e-4,1e-3)]; print(f"    grip {mu}: {d*3.28:.0f} ft, {f[0]:.1f} to {f[1]:.1f} in")
print("== switches"); b=J["10000"][0]; print(f"  busiest way into {b[1]}: {b[8]} moves a day, a million in {1e6/b[8]/365:.1f} years. Swedish heater trouble: 1,000 a year / 12,000 switches = {1000/12000:.2f} each a year; ours at 500 switches (guess) {500/12:.0f} a year")
MI_=[24,32,55,58.4,54,34.8,39.3,40.5,33,24,38,34,33,45,44,26,55,33,36,33,45]
for hrs in (1,2,3):
  for boxes,fl in ((10000,3900),(15000,6600)):
    w=[]
    for s in (1,2,3,4):
        open("brk.txt","w").write("".join(f"{e} 34 {hrs} {MI_[e//2]}\n" for e in (10,13,29,35)))
        r=json.loads(subprocess.run(["node","traffic_rr.js",f"boxes={boxes}","days=1",f"fleet={fl}","slot=10","GAP=26.5","chaseto=0.000001",f"seed={s}","brk=brk.txt"],capture_output=True,text=True).stdout); w.append((r["within_hour"],r["rrheld"],r["worst_late_h"]))
    print(f"  every way into Columbus South shut {hrs} h from 10 am, {boxes:,} a day: within an hour {sum(x[0] for x in w)/4:.1%}, cars held {sum(x[1] for x in w)/4:,.0f}, latest box {max(x[2] for x in w):.1f} h")
print("== one track shut, both ways share the other. Crossovers are one per 5 mi and each leans one way (priced at two switches), so the shared piece is 10 mi")
for nm,s in (("night, 12 strings an hour each way",12),("busiest hour, 47 each way",47)):
    q=2*s/60*(26.5+5.4*43.67/66)/60; T=2*10/45*60/(1-q); print(f"  {nm}: a full turn takes {T:.0f} min, so the longest wait is about that")
