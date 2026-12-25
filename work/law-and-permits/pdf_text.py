"""Tiny PDF text reader, standard library only (no pdftotext on this laptop).
It inflates each stream and pulls the strings out of the text-showing commands.
Good enough to read plain reports; it will miss text in odd font encodings.
Usage: python3 -I pdf_text.py file.pdf [word to find ...]
"""
import re, sys, zlib

def streams(data):
    for m in re.finditer(rb'stream\r?\n', data):
        s = m.end()
        e = data.find(b'endstream', s)
        if e < 0:
            continue
        raw = data[s:e]
        for cut in (raw, raw.rstrip(b'\r\n')):
            try:
                yield zlib.decompress(cut)
                break
            except Exception:
                try:
                    yield zlib.decompressobj().decompress(cut)
                    break
                except Exception:
                    pass

def unescape(b):
    out = bytearray(); i = 0
    while i < len(b):
        c = b[i]
        if c == 0x5c and i + 1 < len(b):
            n = b[i+1:i+2]
            table = {b'n': 10, b'r': 13, b't': 9, b'b': 8, b'f': 12, b'(': 40, b')': 41, b'\\': 92}
            if n in table:
                out.append(table[n]); i += 2; continue
            m = re.match(rb'[0-7]{1,3}', b[i+1:i+4])
            if m:
                out.append(int(m.group(0), 8) & 255); i += 1 + len(m.group(0)); continue
            i += 1; continue
        out.append(c); i += 1
    return out.decode('latin-1')

def text_of(stream):
    if b'BT' not in stream:
        return ''
    lines = []; cur = []
    tok = re.compile(rb'\((?:\\.|[^\\()])*\)|<[0-9A-Fa-f\s]*>|\[|\]|[-+]?\d*\.?\d+|[A-Za-z\'"*]+')
    stack = []
    for m in tok.finditer(stream):
        t = m.group(0)
        if t.startswith(b'('):
            stack.append(unescape(t[1:-1]))
        elif t.startswith(b'<') and not t.startswith(b'<<'):
            h = re.sub(rb'\s', b'', t[1:-1])
            try:
                stack.append(bytes.fromhex(h.decode()).decode('latin-1'))
            except Exception:
                pass
        elif t in (b'Tj', b"'", b'"'):
            if stack and isinstance(stack[-1], str):
                cur.append(stack[-1])
            stack = []
        elif t == b'TJ':
            parts = []
            for s in stack:
                if isinstance(s, str):
                    parts.append(s)
                elif isinstance(s, float) and s < -180:
                    parts.append(' ')
            cur.append(''.join(parts)); stack = []
        elif t in (b'Td', b'TD', b'T*', b'Tm', b'ET'):
            if cur:
                lines.append(''.join(cur)); cur = []
            stack = []
        elif re.match(rb'[-+]?\d*\.?\d+$', t):
            try:
                stack.append(float(t))
            except Exception:
                pass
        elif t in (b'[', b']'):
            pass
        else:
            stack = []
    if cur:
        lines.append(''.join(cur))
    return '\n'.join(lines)

def read(path):
    data = open(path, 'rb').read()
    return '\n'.join(filter(None, (text_of(s) for s in streams(data))))

if __name__ == '__main__':
    txt = read(sys.argv[1])
    words = sys.argv[2:]
    if not words:
        print(txt)
    else:
        L = txt.split('\n')
        for i, line in enumerate(L):
            if any(w.lower() in line.lower() for w in words):
                print('...', ' / '.join(x.strip() for x in L[max(0, i-2):i+4]))
