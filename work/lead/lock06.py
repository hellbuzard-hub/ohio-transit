"""The lock engineer's 22 joining cases, at the 0.6 mph swarm control settled on (0.55 to 0.65). Run: python3 work/lead/lock06.py [mph]
Uses work/lock-engineer/join.py as it is; only the speed changes. Under a minute."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lock-engineer"))
import join as J
mph = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6
cases = [dict(c, mph=mph) for c in J.CASES if c.get("mph", 1.0) == 1.0]
r = J.run(cases); took = r["sure"] - r["touch"]; good = r["held"] & (r["pull"] > 49000)
for i in np.argsort(-np.where(good, took, 99))[:5]: print(f"  {cases[i]['name']:52s} {'%.2f s' % took[i] if good[i] else 'does not lock'}")
w = took[good].max()
print(f"AT {mph} MPH: {int(good.sum())} of {len(cases)} cases lock, slowest {w:.2f} s, limit 3.00 s: {'PASS' if w <= 3 else 'MISS'}; hardest push {r['peak'][good].max():,.0f} lb")
