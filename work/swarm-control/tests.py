"""python3 tests.py : small tests of the rules. Prints PASS or FAIL a line."""
import numpy as np
from swarm_sim import *
from network import *
def say(nm, ok): print("PASS" if ok else "FAIL", nm)
R = run_stand(2400, 21); say("no hit over 1 mph with other random draws", R["worst"].max() <= 1)
ok = R["T"]["f1"] == 0; say("with nothing wrong every join touches between 0.5 and 1 mph", ((R["worst"][ok & (R["kind"] == 0)] >= .5) & (R["worst"][ok & (R["kind"] == 0)] <= 1)).all())
say("the test bites: trusting one position source gives a hard hit", run_stand(2400, 22, one_source=True)["worst"].max() > 1)
say("the test bites: joining at 45 mph gives a hard hit", run_moving(2000)[1].max() > 1)
q = run_stand(2400, 23); m = np.isin(q["T"]["f1"], [S["all power, radio and sensors lost"]]); say("a car that loses everything ends stopped", (q["vB"][m & (q["trip"] < 180)] < .01).all())
n, h, g, vm, x = drive(all_dead_at=3000); say("all masts and computers lost: every string stops, none touch", vm < .2 and g > 0)
