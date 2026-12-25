"""Prices from the line engineer's own cost sheet. Run: python3 prices.py"""
import os,sys; sys.dont_write_bytecode=True
L=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","line-engineer"); os.chdir(L); sys.path.insert(0,L)
import costs as k
def side(v): return .5*v["track"]*v["slab"]+4*k.V20*v["rise_2010"]+(2*(2000+840)*6+2000*12)*v["lane_shift"]     # half-mile middle track, four 45 mph switches, road moved over: his port exit without its ramp
def m(f,n=1): lo,mid,hi=[x*n/1e6 for x in k.three(f)]; return f"${mid:.1f} million ({lo:.1f} to {hi:.1f})"
print("rescue track in the middle of I-71, each:",m(lambda v:k.all_in(side(v),v)))
for gap in (5,10): print(f"  one every {gap} miles of 160.5, less the 2 at port exits:",m(lambda v:k.all_in(side(v),v),160.5/gap-2))
print("flyover for both tracks, each:",m(lambda v:k.all_in(k.flyover(v),v)))
print("crossover each:",m(lambda v:k.all_in(v["crossover"]*v["rise_2010"],v)))
import hazards; print("snow:",hazards.snow()); print("trough width ft",hazards.T["width_ft"],"wall ft",hazards.T["wall_ft"], {a:b for a,b in hazards.T.items() if 'h' in a})
