"""Makes page.html: the real web page with my scenes added and, where there is one, my patched copy from fixed/ instead of the file in web/. For testing only, nothing in web/ is touched. Run: python work/model3d-design/page.py"""
import pathlib, re
H = pathlib.Path(__file__).parent; s = (H / ".." / ".." / "web" / "index.html").read_text(encoding="utf-8"); fixed = {f.name for f in (H / "fixed").glob("*.js")}
s = re.sub(r'(src|href)="(?!https?:|#|data:|mailto:)([^"]+)"', lambda m: f'{m[1]}="' + ("" if m[2] == "scenes-design.js" else "fixed/" if m[2] in fixed else "../../web/") + m[2] + '"', s)
spy = "<script>window.ERR=[];for(const k of ['error','warn']){const f=console[k];console[k]=(...a)=>{ERR.push(k+': '+a.join(' ').slice(0,300));f.apply(console,a)}}addEventListener('error',e=>ERR.push('thrown: '+(e.message||e.target.src||e.target.href)),true)</script>"
if "scenes-design.js" not in s: s, n = re.subn(r'(<script src="[^"]*scenes-china\.js"></script>)', r'\1<script src="scenes-design.js"></script>', s); assert n == 1, "web/index.html doesn't load scenes-china.js"
s = re.sub(r"(<head[^>]*>|<meta charset[^>]*>)", lambda m: m[1] + spy, s, count=1); (H / "page.html").write_text(s, encoding="utf-8", newline="\n"); print("page.html", len(s) // 1000, "kB, patched files:", ", ".join(sorted(fixed)) or "none")
