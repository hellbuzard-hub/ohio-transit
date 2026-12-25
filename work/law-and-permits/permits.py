"""Permit timing, odds and the Georgia statistics. Run: python3 permits.py   (needs numpy)
Reads permits.csv, prints the sums used in report.md, writes permit_chart.svg."""
import csv, os
from datetime import date
from html import escape
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
P = {r['id']: r for r in csv.DictReader(open(os.path.join(here, 'permits.csv'), encoding='utf-8'))}

def months(a, b): return (b - a).days / 30.4375
print("MEASURED (dates from the notices)")
print(f"  FRA, Georgia: asked Aug 10 2023, allowed to test Jan 15 2025: {months(date(2023,8,10), date(2025,1,15)):.0f} months")
print(f"  FRA, Georgia: asked Aug 10 2023, still asking for more tests Nov 17 2026: {months(date(2023,8,10), date(2026,11,17))/12:.1f} years")
print(f"  STB, Green Eagle, 1.3 miles of new freight line: asked Dec 14 2023, notice Apr 24 2026: {months(date(2023,12,14), date(2026,4,24)):.0f} months")

# timing: each step starts when the step(s) it follows end
def finish(kind, rng=None, n=20000):
    f = {}
    def dur(r):
        lo, mid, hi = (float(r[k]) for k in ('low_yr', 'likely_yr', 'high_yr'))
        return rng.triangular(lo, mid, hi, n) if rng is not None else {'low': lo, 'likely': mid, 'high': hi}[kind]
    def end(i):
        if i not in f:
            a = P[i]['after']
            f[i] = (end(a) if a else 0) + dur(P[i])
        return f[i]
    for i in P: end(i)
    return f
BUILD = ['LAW', 'ORDC', 'STB', 'FHWA', 'ODOT', 'PUCO', 'LAND', 'OPSB', 'WATER']
PILOT = ['HOST', 'TEST']
RUN = ['HOST', 'TEST', 'RUN']
rng = np.random.default_rng(1)
S = finish(None, rng)
print("YEARS FROM TODAY (steps are mostly guesses; 10th, 50th, 90th percentile)")
for name, ids in (('first test on the Columbus short line', PILOT), ('leave to build on I-71', BUILD),
                  ('leave to haul freight with nobody aboard', RUN), ('all of it', BUILD + RUN)):
    m = np.maximum.reduce([S[i] for i in ids]); q = np.percentile(m, [10, 50, 90])
    print(f"  {name}: {q[0]:.1f} / {q[1]:.1f} / {q[2]:.1f}")
o = lambda ids: [float(P[i]['odds_pct_guess']) / 100 for i in ids]
print("ODDS (all guesses). If every step is separate, multiply. If they rise and fall together, take the worst one.")
for name, ids in (('test on the short line', PILOT), ('build on I-71', BUILD), ('build and run', BUILD + RUN)):
    print(f"  {name}: {np.prod(o(ids)):.1%} to {min(o(ids)):.0%}")
print("GEORGIA NUMBERS (sum: failure rate p that zero failures in n passes can't rule out at 95%: 1 - 0.05^(1/n))")
for n in (25, 980):
    print(f"  {n} clean passes: true failure rate could still be {1-0.05**(1/n):.2%}, or 1 in {1/(1-0.05**(1/n)):.0f}")
print(f"  passes with none failed to show better than 1 in 100: {np.log(.05)/np.log(.99):.0f}")

# chart: earliest-likely-latest bars on the likely start
L, T, W, X0, SC = finish('likely'), 74, 1200, 455, 62
ids = list(P); H = T + 46 * len(ids) + 70
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial,sans-serif" font-size="15"><rect width="{W}" height="{H}" fill="#fff"/>',
     '<text x="20" y="32" font-size="22" font-weight="bold">Who has to say yes, and how long (years from today)</text>',
     '<text x="20" y="54" fill="#555">Dark = likely time. Light = if it runs late. Odds are guesses. Red = could kill the plan.</text>']
for y in range(0, 12):
    s.append(f'<line x1="{X0+y*SC}" y1="{T-4}" x2="{X0+y*SC}" y2="{H-48}" stroke="#ddd"/><text x="{X0+y*SC}" y="{H-28}" text-anchor="middle" fill="#555">{y}</text>')
short = dict(LAW='Ohio lawmakers: the line law', ORDC='Rail commission: own it', STB='Surface board: certificate, study', FHWA='Federal highways: use of I-71', ODOT='ODOT: lease of the middle', PUCO='State utility board: bridges, side room',
             LAND='Farmland, 66.5 miles', OPSB='Power siting board: big feeds', WATER='Streams and wetlands', HOST='Short line: test on its track', TEST='Federal rail agency: tests', RUN='Federal rail agency: nobody aboard')
for k, i in enumerate(ids):
    y = T + 46 * k; r = P[i]; mid = float(r['likely_yr']); hi = float(r['high_yr']); a = L[i] - mid
    c, l = ('#b3261e', '#f2b8b5') if i in ('FHWA', 'RUN') else ('#1f5f99', '#b9d3ea')
    s.append(f'<text x="20" y="{y+22}">{escape(short[i])}</text><text x="{X0-14}" y="{y+22}" text-anchor="end" fill="#333">{r["odds_pct_guess"]}%</text>')
    s.append(f'<rect x="{X0+a*SC:.1f}" y="{y+6}" width="{hi*SC:.1f}" height="22" fill="{l}"/><rect x="{X0+a*SC:.1f}" y="{y+6}" width="{mid*SC:.1f}" height="22" fill="{c}"/>')
s.append('</svg>')
open(os.path.join(here, 'permit_chart.svg'), 'w', encoding='utf-8').write('\n'.join(s))
print(f"wrote permit_chart.svg; last bar ends at year {max(L[i]-float(P[i]['likely_yr'])+float(P[i]['high_yr']) for i in P):.1f}")
missing = [i for i in P if not P[i]['link']]
print("rows with no link:", missing or 'none')
n = __import__('json').load(open(os.path.join(here, '..', '..', 'spec', 'numbers.json'), encoding='utf-8'))
g = n['line_cost_musd_per_mile']['value']
print(f"CITY END, 10 to 15 miles: ground track at our ${g}M a mile ${10*g:.0f} to ${15*g:.0f} million; raised in I-71 at $310M a mile ${3.10:.1f} to ${4.65:.2f} billion. Land, bridges and the host's price are not in the first figure")
