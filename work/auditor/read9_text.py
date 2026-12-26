"""Fresh read (read9): turn report.html and pitch.html into plain text, one block a line,
so every word can be read and searched. Changes nothing outside work/auditor/."""
import re, sys, html, os
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = {"p","div","h1","h2","h3","h4","h5","li","tr","table","section","figure","figcaption",
         "ul","ol","header","footer","article","aside","nav","br","thead","tbody","caption","dl","dt","dd","blockquote","svg","details","summary"}

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out=[]; self.skip=0; self.svg=0; self.buf=""
        self.tag_stack=[]
    def flush(self, pre=""):
        t=re.sub(r"\s+"," ",self.buf).strip()
        if t: self.out.append(pre+t)
        self.buf=""
    def handle_starttag(self,t,a):
        a=dict(a)
        if t in("script","style"): self.skip+=1; return
        if t=="svg": self.flush(); self.svg+=1; self.out.append("[SVG %s]"%(a.get("aria-label") or a.get("class") or ""))
        if self.svg and t in("text","title","desc"): self.flush()
        if t in BLOCK: self.flush()
        if t in("h1","h2","h3","h4"): self.buf+="#"*int(t[1])+" "
        if t=="li": self.buf+="- "
        if t in("td","th"): self.buf+=" | "
        if t=="img": self.flush(); self.out.append("[IMG alt=%s src=%s]"%(a.get("alt"),(a.get("src") or "")[:60]))
        if t=="a": self.buf+="" 
        if t=="sup": self.buf+="^"
        if t=="section" or (t in("h1","h2","h3") and a.get("id")): self.out.append("[id=%s]"%a.get("id"))
    def handle_endtag(self,t):
        if t in("script","style"): self.skip-=1; return
        if t in BLOCK: self.flush()
        if self.svg and t in("text","title","desc"):
            self.flush("  svg: ")
        if t=="svg": self.svg-=1; self.out.append("[/SVG]")
    def handle_data(self,d):
        if self.skip: return
        self.buf+=d

SRC=open(os.path.join(ROOT,"work","lead","public_copy.py"),encoding="utf-8").read()      # the lead's own word list
WORD=re.compile(re.search(r'WORD = re\.compile\(r"([^"]+)"',SRC)[1],re.I)

def run(name):
    src=os.path.join(ROOT,"work","lead","report",name+".html")
    p=P(); p.feed(open(src,encoding="utf-8").read()); p.flush()
    dst=os.path.join(ROOT,"work","auditor","read9_%s.txt"%name)
    out=[]; inside=False                       # this folder goes into the public copy: no path of this computer, no military-freight text
    for l in p.out:
        l=re.sub(r"file:/+[^\s\]]*","(a full path on the owner's computer)",l)
        if re.match(r"(#+ |\[id=)",l): inside=bool(WORD.search(l))
        hide=inside or WORD.search(l) or re.search(r"49 CFR (218\.123|173\.7)|^\| Clear land by|^\| Boxes a day \| few",l)
        out.append("[left out by the auditor: military freight, finding 1 in read9_report.md]" if hide else l)
    p.out=out
    open(dst,"w",encoding="utf-8",newline="\n").write("\n".join(p.out)+"\n")
    print(name, len(p.out),"lines", sum(len(x) for x in p.out),"chars")
for n in ("report","pitch"): run(n)
