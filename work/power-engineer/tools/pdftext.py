"""Pulls the words out of a PDF, page by page. Written because this laptop has no PDF reader for scripts.

Run: python3 -I work/power-engineer/tools/pdftext.py file.pdf [first_page] [last_page]
It handles the common cases (compressed pages, object streams, fonts with a ToUnicode table). Pictures of text are not read.
Needs nothing but Python 3.
"""
import re
import sys
import zlib


def inflate(b):
    for wbits in (15, -15):
        try:
            return zlib.decompressobj(wbits).decompress(b)
        except zlib.error:
            pass
    return b""


def unpredict(data, dict_txt):
    m = re.search(rb"/Predictor\s+(\d+)", dict_txt)
    if not m or int(m.group(1)) < 10:
        return data
    cols = int((re.search(rb"/Columns\s+(\d+)", dict_txt) or [0, 1])[1])
    out, prev, row = bytearray(), bytearray(cols), cols + 1
    for i in range(0, len(data) - row + 1, row):
        f, cur = data[i], bytearray(data[i + 1:i + row])
        if f == 2:
            for j in range(cols):
                cur[j] = (cur[j] + prev[j]) & 255
        elif f == 1:
            for j in range(1, cols):
                cur[j] = (cur[j] + cur[j - 1]) & 255
        out += cur
        prev = cur
    return bytes(out)


def load(path):
    raw = open(path, "rb").read()
    objs, streams = {}, {}
    for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj\b", raw):
        num, start = int(m.group(1)), m.end()
        end = raw.find(b"endobj", start)
        s = raw.find(b"stream", start)
        if s != -1 and (end == -1 or s < end):
            head = raw[start:s]
            p = s + 6
            if raw[p:p + 2] == b"\r\n":
                p += 2
            elif raw[p:p + 1] in (b"\n", b"\r"):
                p += 1
            ln = re.search(rb"/Length\s+(\d+)(?!\s+\d+\s+R)", head)
            e = p + int(ln.group(1)) if ln else raw.find(b"endstream", p)
            if raw[e:e + 20].lstrip()[:9] != b"endstream":
                e = raw.find(b"endstream", p)
            body = raw[p:e]
            if b"FlateDecode" in head:
                body = unpredict(inflate(body), head)
            objs[num], streams[num] = head, body
        elif end != -1:
            objs[num] = raw[start:end]
    for num in list(objs):
        head = objs[num]
        if b"/ObjStm" in head and num in streams:
            n = int(re.search(rb"/N\s+(\d+)", head).group(1))
            first = int(re.search(rb"/First\s+(\d+)", head).group(1))
            data = streams[num]
            nums = [int(x) for x in data[:first].split()]
            for i in range(n):
                o, off = nums[2 * i], nums[2 * i + 1]
                nxt = nums[2 * i + 3] if i + 1 < n else len(data) - first
                objs.setdefault(o, data[first + off:first + nxt])
    return objs, streams


def ref(txt, key):
    m = re.search(rb"/" + key + rb"\s+(\d+)\s+\d+\s+R", txt)
    return int(m.group(1)) if m else None


def sub_dict(txt, key, objs):
    """The dictionary stored under /key, written in place or as a reference."""
    m = re.search(rb"/" + key + rb"\s*(<<|(\d+)\s+\d+\s+R)", txt)
    if not m:
        return b""
    if m.group(2):
        return objs.get(int(m.group(2)), b"")
    depth, i = 0, m.start(1)
    while i < len(txt):
        if txt[i:i + 2] == b"<<":
            depth += 1
            i += 2
        elif txt[i:i + 2] == b">>":
            depth -= 1
            i += 2
            if depth == 0:
                return txt[m.start(1):i]
        else:
            i += 1
    return txt[m.start(1):]


def cmap(data):
    table, size = {}, 1
    m = re.search(rb"begincodespacerange\s*<([0-9A-Fa-f]+)>", data)
    if m:
        size = len(m.group(1)) // 2
    hx = lambda h: "".join(chr(int(h[i:i + 4], 16)) for i in range(0, len(h) - 3, 4)) if len(h) >= 4 else chr(int(h, 16))
    for blk in re.findall(rb"beginbfchar(.*?)endbfchar", data, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]*)>", blk):
            if b:
                table[int(a, 16)] = hx(b.decode())
    for blk in re.findall(rb"beginbfrange(.*?)endbfrange", data, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]+>|\[[^\]]*\])", blk):
            lo, hi = int(a, 16), int(b, 16)
            if c.startswith(b"["):
                for i, d in enumerate(re.findall(rb"<([0-9A-Fa-f]+)>", c)):
                    table[lo + i] = hx(d.decode())
            else:
                d = c.strip(b"<>").decode()
                base = int(d[-4:], 16)
                for i in range(min(hi - lo + 1, 65536)):
                    table[lo + i] = hx(d[:-4]) + chr(base + i) if len(d) > 4 else chr(base + i)
    return table, size


def fonts_of(page, objs, streams):
    out, node, seen = {}, page, 0
    while node and seen < 8:
        res = sub_dict(node, rb"Resources", objs)
        fd = sub_dict(res, rb"Font", objs) if res else b""
        for name, num in re.findall(rb"/([^\s/<>\[\]]+)\s+(\d+)\s+\d+\s+R", fd):
            if name in out:
                continue
            f = objs.get(int(num), b"")
            tu = ref(f, rb"ToUnicode")
            wide = b"/Type0" in f or b"Identity" in f
            out[name] = cmap(streams[tu]) if tu in streams else ({}, 2 if wide else 1)
        par = ref(node, rb"Parent")
        node, seen = (objs.get(par) if par else None), seen + 1
    return out


TOKEN = re.compile(rb"\((?:\\.|[^\\()]|\((?:\\.|[^\\()])*\))*\)|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/<>\[\]()]*|[-+]?\d*\.?\d+|[A-Za-z'\"*]+", re.S)
ESC = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f", b"(": b"(", b")": b")", b"\\": b"\\"}


def string_bytes(tok):
    if tok.startswith(b"<"):
        h = re.sub(rb"\s", b"", tok[1:-1])
        if len(h) % 2:
            h += b"0"
        return bytes.fromhex(h.decode())
    s, out, i = tok[1:-1], bytearray(), 0
    while i < len(s):
        c = s[i:i + 1]
        if c == b"\\":
            n = s[i + 1:i + 2]
            if n in ESC:
                out += ESC[n]
                i += 2
            elif n.isdigit():
                m = re.match(rb"[0-7]{1,3}", s[i + 1:i + 4])
                out.append(int(m.group(0), 8) & 255)
                i += 1 + len(m.group(0))
            else:
                i += 2 if n in (b"\n", b"\r") else 1
        else:
            out += c
            i += 1
    return bytes(out)


def decode(b, font):
    table, size = font
    if not table:
        return b.decode("latin-1") if size == 1 else "".join(chr(int.from_bytes(b[i:i + 2], "big")) for i in range(0, len(b) - 1, 2))
    return "".join(table.get(int.from_bytes(b[i:i + size], "big"), "") for i in range(0, len(b) - size + 1, size))


def page_text(content, fonts):
    out, font, stack, in_arr, arr = [], ({}, 1), [], False, []
    for m in TOKEN.finditer(content):
        t = m.group(0)
        if t == b"[":
            in_arr, arr = True, []
        elif t == b"]":
            in_arr = False
            stack.append(arr)
        elif t[:1] in (b"(", b"<") and not t.startswith(b"<<"):
            (arr if in_arr else stack).append(string_bytes(t))
        elif re.fullmatch(rb"[-+]?\d*\.?\d+", t):
            (arr if in_arr else stack).append(float(t))
        elif t[:1] == b"/":
            stack.append(t[1:])
        else:
            if t == b"Tf" and len(stack) >= 2 and isinstance(stack[-2], bytes):
                font = fonts.get(stack[-2], ({}, 1))
            elif t in (b"Tj", b"'", b'"') and stack and isinstance(stack[-1], bytes):
                if t != b"Tj":
                    out.append("\n")
                out.append(decode(stack[-1], font))
            elif t == b"TJ" and stack and isinstance(stack[-1], list):
                for a in stack[-1]:
                    if isinstance(a, bytes):
                        out.append(decode(a, font))
                    elif a < -180:
                        out.append(" ")
            elif t in (b"Td", b"TD") and len(stack) >= 2 and isinstance(stack[-1], float):
                out.append("\n" if abs(stack[-1]) > 0.5 else " ")
            elif t in (b"T*", b"Tm", b"ET"):
                out.append("\n")
            stack = []
    txt = "".join(out)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", txt)).strip()


def pages(path):
    objs, streams = load(path)
    order = []

    def walk(num, depth=0):
        o = objs.get(num, b"")
        if re.search(rb"/Type\s*/Pages\b", o) and depth < 40:
            kids = re.search(rb"/Kids\s*\[(.*?)\]", o, re.S)
            for k in re.findall(rb"(\d+)\s+\d+\s+R", kids.group(1) if kids else b""):
                walk(int(k), depth + 1)
        elif re.search(rb"/Type\s*/Page\b", o):
            order.append(num)

    roots = [n for n, o in objs.items() if re.search(rb"/Type\s*/Pages\b", o) and not re.search(rb"/Parent\s", o)]
    for r in roots:
        walk(r)
    if not order:
        order = sorted(n for n, o in objs.items() if re.search(rb"/Type\s*/Page\b(?!s)", o))
    for num in order:
        page = objs[num]
        c = re.search(rb"/Contents\s*(\[(.*?)\]|(\d+)\s+\d+\s+R)", page, re.S)
        ids = [int(x) for x in re.findall(rb"(\d+)\s+\d+\s+R", c.group(0))] if c else []
        if len(ids) == 1 and ids[0] not in streams:              # a reference to a list of content streams
            ids = [int(x) for x in re.findall(rb"(\d+)\s+\d+\s+R", objs.get(ids[0], b""))]
        content = b"\n".join(streams.get(i, b"") for i in ids)
        yield page_text(content, fonts_of(page, objs, streams))


if __name__ == "__main__":
    path = sys.argv[1]
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 6
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for i, t in enumerate(pages(path), 1):
        if lo <= i <= hi:
            print(f"\n===== page {i} =====\n{t}")
