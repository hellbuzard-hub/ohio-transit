"""Reads the words of a PDF whose fonts use their own letter codes (ToUnicode tables). Standard library only. Usage: python3 -I pdf_words.py file.pdf"""
import re, sys, zlib
D = open(sys.argv[1], "rb").read(); S = []
for m in re.finditer(rb"stream\r?\n", D):
    e = D.find(b"endstream", m.end()); raw = D[m.end():e]
    try: S.append(zlib.decompressobj().decompress(raw))
    except zlib.error: S.append(raw)
maps = []
for s in S:
    if b"begincmap" not in s: continue
    t = {}
    for blk in re.findall(rb"beginbfchar(.*?)endbfchar", s, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk): t[int(a, 16)] = bytes.fromhex(b.decode()).decode("utf-16-be", "ignore")
    for blk in re.findall(rb"beginbfrange(.*?)endbfrange", s, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            for i in range(int(b, 16) - int(a, 16) + 1): t[int(a, 16) + i] = chr(int(c, 16) + i)
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*\[(.*?)\]", blk, re.S):
            for i, x in enumerate(re.findall(rb"<([0-9A-Fa-f]+)>", c)): t[int(a, 16) + i] = bytes.fromhex(x.decode()).decode("utf-16-be", "ignore")
    maps.append(t)
def raw(tok):
    if tok[:1] == b"<": h = re.sub(rb"\s", b"", tok[1:-1]); return bytes.fromhex((h + b"0" * (len(h) % 2)).decode())
    out = bytearray(); i = 1; esc = {110: 10, 114: 13, 116: 9, 98: 8, 102: 12}
    while i < len(tok) - 1:
        c = tok[i]
        if c == 92:
            i += 1; c = tok[i]; o = re.match(rb"[0-7]{1,3}", tok[i:i + 3])
            if o: out.append(int(o[0], 8) & 255); i += len(o[0]); continue
            out.append(esc.get(c, c))
        else: out.append(c)
        i += 1
    return bytes(out)
def best(b):
    r = []
    for t in maps:
        for step in (2, 1):
            codes = [int.from_bytes(b[i:i + step], "big") for i in range(0, len(b) - step + 1, step)]
            if codes: s = "".join(t.get(c, "\0") for c in codes); r.append((s.count("\0") / len(codes), step != 2, s.replace("\0", "")))
    return min(r)[2] if r else b.decode("latin1")
for s in S:
    if b"BT" not in s or b"Tf" not in s: continue
    line = ""
    for m in re.finditer(rb"(\[(?:[^\[\]\\]|\\.|\((?:[^()\\]|\\.)*\))*\]\s*TJ)|((?:\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]*>)\s*Tj)|(T\*|Td|TD|Tm|ET)", s, re.S):
        if m[3]: line += " "; continue
        line += best(b"".join(raw(t) for t in re.findall(rb"\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]*>", m[0], re.S)))
    print(re.sub(r"\s+", " ", line).strip())
