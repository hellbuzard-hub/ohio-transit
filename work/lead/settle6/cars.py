"""What one car costs, and the extra cars that keep the worst day on time, on the same 60,000 draws as all the project's other money. Run: python3 work/lead/settle6/cars.py      Writes cars.json."""
import json
from model import *
q = json.load(open(os.path.join(W, "traffic-new", "traffic_new.json"), encoding="utf-8"))["cars"]["10,000 on the old pattern"]["owned"]; own = json.load(open(os.path.join(W, "lead", "ten", "load.json"), encoding="utf-8"))["10000"]["owned"]
price = D["car_with_engine"] - D["engine_out"] + D["battery_in"]; at = lambda x: [round(float(v), 1) for v in np.percentile(x, (5, 50, 95))]
R = dict(one_car_kusd=at(price / 1e3), extra_cars=q - own, extra_cars_musd=at((q - own) * price / 1e6)); json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cars.json"), "w", encoding="utf-8", newline="\n"), indent=1); print(R)
