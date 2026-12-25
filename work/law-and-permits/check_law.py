"""Checks report.md and the drafts. Run: python3 check_law.py
1 every link points to a page saved in sources/ (so it was opened)  2 key words of the law are really on the saved pages
3 the drafts carry blanks, box and dockets  4 permits.py's printed years match the report"""
import re, os, html, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(here, 'sources')
rd = lambda p: open(p, encoding='utf-8', errors='replace').read()
def text(f):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', rd(os.path.join(S, f)), flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t)) if f.endswith('.html') else t
    return re.sub(r'\s+', ' ', t.replace('“', '"').replace('”', '"'))
OPEN = {'2026-25371': 'fr_2026-25371.txt', '2026-25484': 'fr_2026-25484.txt', '2025-02252': 'fr_2025-02252.txt', '2026-08098': 'fr_2026-08098.html',
 '2026-26022': 'fr_2026-26022.html', 'Decision.pdf': 'tc.txt', 'TexasCentralSTB': 'tc2020.txt', '2026-05-19': 'ordc05.txt', '2026-09-24': 'ordc09.txt',
 'gwrr.com/freight': 'gw_ohio.html', 'NS-Standards': 'ns_tracks.pdf', 'Section_700': 'odot_ld1_section_700.pdf', 'FONSI': 'bw.txt'}
def saved(u):
    for k, f in OPEN.items():
        if k in u: return f
    for a, b in ((r'uscode/text/(\d+)/(\w+)', 'usc%s_%s.html'), (r'cfr/text/(\d+)/([\d.]+)', 'cfr%s_%s.html')):
        m = re.search(a, u)
        if m: return b % m.groups()
    m = re.search(r'revised-code/section-([\d.]+)', u)
    if m: return 'orc_%s.html' % m.group(1)
    m = re.search(r'ohio-constitution/section-([\w.]+)', u)
    if m: return 'const_%s.html' % m.group(1)
    return None
bad = 0; n = 0
for f in ('report.md', 'comment_stb.md', 'comment_fra.md', 'permits.csv'):
    for u in set(re.findall(r'https?://[^\s)">,]+(?:\([^)]*\))?', rd(os.path.join(here, f)))):
        if u.rstrip('/') in ('https://www.stb.gov', 'https://www.regulations.gov'): continue
        n += 1; s = saved(u)
        if not s or not os.path.exists(os.path.join(S, s)): bad += 1; print('  not saved:', f, u)
print(f"{'PASS' if not bad else 'MISS'}  links whose page is saved in sources/: {n-bad} of {n}")
Q = [('usc49_20102.html', 'runs on rails'), ('usc49_10501.html', 'part of the interstate rail network'), ('orc_4957.35.html', 'built over the track of a railroad'),
 ('orc_4957.36.html', 'does not apply to the structures named'), ('orc_4963.42.html', 'eight feet in the clear from the center'), ('cfr23_710.405.html', 'Except for Interstate Highways'),
 ('orc_4933.83.html', 'exclusive right to furnish electric service'), ('orc_4906.01.html', 'one hundred kilovolts or more'), ('orc_4981.20.html', 'zoning, planning, and building regulations'),
 ('orc_5515.01.html', 'to build a new line of railroad'), ('orc_4981.06.html', 'may appropriate real property'), ('ordc09.txt', 'with eight votes in the affirmative'), ('ordc09.txt', '67,000 feet of rail capacity'),
 ('ordc05.txt', '100,000 in 2025'), ('fr_2026-25371.txt', '46.3 miles'), ('fr_2026-25371.txt', 'categorically excluded'), ('fr_2026-25484.txt', '25 consecutive traversals'), ('gw_ohio.html', '468 miles in Ohio'), ('fr_2026-26022.html', 'January 21, 2027')]
miss = [(f, q) for f, q in Q if q not in text(f)]
print(f"{'PASS' if not miss else 'MISS'}  words of law and fact found on the saved page: {len(Q)-len(miss)} of {len(Q)}", miss or '')
for f, need in (('comment_stb.md', ['NOTHING HAS BEEN SENT', 'FD 36873 (Sub-No. 15) and (Sub-No. 22)', '[NAME]', '[ADDRESS]', 'February 16, 2027', 'become public', 'service list']),
                ('comment_fra.md', ['NOTHING HAS BEEN SENT', 'FRA-2023-0066', '[NAME]', '[ADDRESS', 'February 16, 2027', 'become public'])):
    t = rd(os.path.join(here, f)); w = len(re.sub(r'\(https?://[^)]*\)', '', t).split())
    ok = all(k in t for k in need) and w <= 1000
    print(f"{'PASS' if ok else 'MISS'}  {f}: box, blanks, docket, date; {w} words (1,000 is about two pages)")
out = subprocess.run([sys.executable, os.path.join(here, 'permits.py')], capture_output=True, text=True).stdout
rep = rd(os.path.join(here, 'report.md'))
y = re.findall(r': (\d+\.\d) / (\d+\.\d) / (\d+\.\d)', out)[:3]
ok = all(' / '.join(q) in rep for q in y)
print(f"{'PASS' if ok else 'MISS'}  years in report.md match permits.py: {y}")
q = len(re.findall(r'^\d+\. ', rd(os.path.join(here, 'questions_for_a_lawyer.md')), re.M))
print(f"{'PASS' if q <= 10 else 'MISS'}  lawyer questions: {q}; report {len(re.sub(r'\(https?://[^)]*\)', '', rep).split())} words")
