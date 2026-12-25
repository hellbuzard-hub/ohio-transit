"""Puts pictures next to each other in one file, so one look covers them all. python3 -I work/lead/side_by_side.py out.png a.png b.png ... [--half]"""
import sys, zlib, struct
import numpy as np
def read(p):
    b = open(p, "rb").read(); i = 8; d = b""
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i+8]); c = b[i+8:i+8+n]; i += 12 + n
        if t == b"IHDR": w, h, _, ct = struct.unpack(">IIBB", c[:10])
        elif t == b"IDAT": d += c
    q = {2: 3, 6: 4}[ct]; raw = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w * q + 1); out = np.zeros((h, w, q), np.int32); prev = np.zeros((w, q), np.int32)
    for y in range(h):
        f = raw[y, 0]; a = raw[y, 1:].reshape(w, q).astype(np.int32)
        if f == 1: a = np.cumsum(a, 0) & 255
        elif f == 2: a = (a + prev) & 255
        elif f in (3, 4):
            L = [0] * q; C = [0] * q; rows = a.tolist(); up = prev.tolist()
            for x in range(w):
                r, u = rows[x], up[x]
                for k in range(q):
                    if f == 3: v = (L[k] + u[k]) >> 1
                    else:
                        g = L[k] + u[k] - C[k]; pa, pb, pc = abs(g - L[k]), abs(g - u[k]), abs(g - C[k]); v = L[k] if pa <= pb and pa <= pc else u[k] if pb <= pc else C[k]
                    r[k] = (r[k] + v) & 255
                L, C = r, u
            a = np.array(rows, np.int32)
        out[y] = prev = a
    return out[:, :, :3].astype(np.uint8)
def write(p, a):
    h, w, _ = a.shape; raw = b"".join(b"\0" + a[y].tobytes() for y in range(h)); ch = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c) & 0xffffffff)
    open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 3)) + ch(b"IEND", b""))
if __name__ == "__main__":
    half = "--half" in sys.argv; out, *ps = [a for a in sys.argv[1:] if a != "--half"]; ims = [read(p) for p in ps]
    if half: ims = [((i[:i.shape[0]//2*2, :i.shape[1]//2*2].reshape(i.shape[0]//2, 2, i.shape[1]//2, 2, 3).astype(np.uint16).sum((1, 3)) + 2) // 4).astype(np.uint8) for i in ims]
    H = max(i.shape[0] for i in ims); write(out, np.concatenate([np.pad(i, ((0, H - i.shape[0]), (0, 14), (0, 0)), constant_values=255) for i in ims], 1))
