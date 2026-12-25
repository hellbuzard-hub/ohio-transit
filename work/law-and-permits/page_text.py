"""Print the parts of a saved web page that match a pattern.  python3 -I page_text.py FILE REGEX [width]"""
import re,html,sys
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'<(script|style)[^>]*>.*?</\1>','',t,flags=re.S)
x=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)))
w=int(sys.argv[3]) if len(sys.argv)>3 else 400
last=-1; print('##',sys.argv[1],len(x))
for m in re.finditer(sys.argv[2],x):
    if m.start()<last: continue
    print('  >',x[max(0,m.start()-60):m.start()+w]); last=m.start()+w
