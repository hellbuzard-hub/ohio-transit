"""Print the text of saved Ohio Revised Code pages (sources/orc_*.html), tags stripped.
Usage: python3 read_orc.py 4957.35 [more sections]
"""
import re, html, sys, os
here = os.path.dirname(os.path.abspath(__file__))
def text_of(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r'<section class="laws-body">(.*?)</section>', t, re.S)
    head = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
    info = re.search(r'<div class="laws-section-info">(.*?)</div>\s*</div>', t, re.S)
    body = m.group(1) if m else t
    def clean(x):
        x = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', x, flags=re.S)
        x = re.sub(r'</p>|<br ?/?>', '\n', x)
        x = re.sub(r'<[^>]+>', '', x)
        return re.sub(r'[ \t]+', ' ', html.unescape(x)).strip()
    return (clean(head.group(1)) if head else '?'), (clean(info.group(1)) if info else ''), clean(body)
for s in sys.argv[1:]:
    p = os.path.join(here, 'sources', 'orc_%s.html' % s)
    h, i, b = text_of(p)
    print('=== ORC', s, '|', h)
    print(re.sub(r'\s*\n\s*', ' | ', i)[:300])
    print(b[:6000])
    print()
