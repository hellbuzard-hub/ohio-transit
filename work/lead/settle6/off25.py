"""If the shipper is to keep a quarter off the truck price, how many boxes a day pay I-71 back? Writes off25.json. The rest of the sums: model.py."""
import json
from model import *
N = need71(); T = truck(121.7, D)["own"]; _s = swarm(6000, D, "I-71"); e = _s["ends"]; CL = _s["cle"]; R = {}
for name, legs in (("port at both doors", 0), ("swap yards", e)):
    for off in (0, .1, .25): w = left(135.1, 121.7, legs) - off * T; z = np.where(w > 0, N / 300 / np.maximum(w, 1e-9), 1e9); R[f"{name}, {off:.0%} off"] = [round(v) for v in q(z)]; print(f"{name}, {off:.0%} off the truck price: {R[f'{name}, {off:.0%} off']}, no count is enough in {np.mean(w <= 0):.1%} of draws")
json.dump(R, open(os.path.join(H, "off25.json"), "w"), indent=1)
