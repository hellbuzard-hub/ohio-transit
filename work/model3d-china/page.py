"""Makes page.html: the real web page with my scenes file dropped in, for testing. Nothing in web/ is touched. Run: python3 work/model3d-china/page.py"""
import pathlib, re
H = pathlib.Path(__file__).parent; s = (H / ".." / ".." / "web" / "index.html").read_text(encoding="utf-8")
s = re.sub(r'(src|href)="(?!https?:|#|data:|mailto:)([^"]+)"', lambda m: f'{m[1]}="' + ("scenes-china.js" if m[2] == "scenes-china.js" else "../../web/" + m[2]) + '"', s)
spy = "<script>window.ERR=[];for(const k of ['error','warn']){const f=console[k];console[k]=(...a)=>{ERR.push(k+': '+a.join(' ').slice(0,300));f.apply(console,a)}}addEventListener('error',e=>ERR.push('thrown: '+(e.message||e.target.src||e.target.href)),true)</script>"
assert s.count("scenes-china.js") == 1, "web/index.html doesn't load scenes-china.js"
s = s.replace('<script src="../../web/labels.js"></script>', '<script src="../../web/labels.js"></script><script>{const f=window.makeLabels;window.makeLabels=h=>window.NAMES=f(h)}</script>')
s = re.sub(r"(<head[^>]*>|<meta charset[^>]*>)", lambda m: m[1] + spy, s, count=1); (H / "page.html").write_text(s, encoding="utf-8", newline="\n"); print("page.html", len(s) // 1000, "kB")
