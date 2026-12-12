"""nexus/video/gif.py — GIF89a kodlayıcı/çözücü, median-cut palet ve Bayer titreklemeli nicemleyici.

* Palet: örnek karelerden 5-6-5 bitlik renk histogramı -> ağırlıklı median-cut (<= 255 renk,
  1 dizin şeffaflık için ayrılır).
* Nicemleme: kanallar `bytes.translate` ile 16 bitlik anahtara indirgenir (büyük tamsayı
  toplama hilesiyle), anahtar -> palet dizini tablosu yalnızca görülen renkler için doldurulur.
* Kodlama: değişken genişlikli LZW (12 bite kadar, CLEAR/EOI), NETSCAPE2.0 döngü,
  kare farkı (değişen dikdörtgen + şeffaf dizin), gecikmeler 1/100 sn.
"""

from __future__ import annotations

import struct
import sys
from collections import Counter
from operator import add
from typing import BinaryIO, Dict, Iterable, List, Optional, Sequence, Tuple

Color = Tuple[int, int, int]

_LITTLE = sys.byteorder == "little"

# 4x4 Bayer matrisi (0..15)
_BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)


def _tables(offset: int):
    """Bir titreşim ofseti için 4 anahtar tablosu: R->hi, G->hi, G->lo, B->lo."""
    rh = bytearray(256)
    gh = bytearray(256)
    gl = bytearray(256)
    bl = bytearray(256)
    for v in range(256):
        q = v + offset
        q = 0 if q < 0 else (255 if q > 255 else q)
        r5 = q >> 3
        g6 = q >> 2
        rh[v] = r5 << 3
        gh[v] = g6 >> 3
        gl[v] = (g6 & 7) << 5
        bl[v] = r5
    return bytes(rh), bytes(gh), bytes(gl), bytes(bl)


def key_color(key: int) -> Color:
    r5 = key >> 11
    g6 = (key >> 5) & 63
    b5 = key & 31
    return ((r5 << 3) | 4, (g6 << 2) | 2, (b5 << 3) | 4)


class Keyer:
    """RGB kare -> 16 bitlik (5-6-5) anahtar dizisi; isteğe bağlı sıralı titreşim."""

    def __init__(self, w: int, h: int, dither: float = 0.0) -> None:
        self.w = w
        self.h = h
        self.dither = dither
        self.plain = _tables(0)
        self.dtabs = []
        if dither > 0:
            for k in range(16):
                off = int(round((_BAYER[k] / 15.0 - 0.5) * dither))
                self.dtabs.append(_tables(off))

    def keys(self, rgb, dither: Optional[bool] = None) -> memoryview:
        w, h = self.w, self.h
        n = w * h
        R = bytes(rgb[0::3])
        G = bytes(rgb[1::3])
        B = bytes(rgb[2::3])
        use = self.dtabs and (dither is None or dither)
        if not use:
            rh, gh, gl, bl = self.plain
            hi = _addb(R.translate(rh), G.translate(gh))
            lo = _addb(G.translate(gl), B.translate(bl))
        else:
            HR = bytearray(n)
            HG = bytearray(n)
            LG = bytearray(n)
            LB = bytearray(n)
            dt = self.dtabs
            for y in range(h):
                a = y * w
                e = a + w
                base = (y & 3) * 4
                for k in range(4):
                    s = a + k
                    if s >= e:
                        break
                    rh, gh, gl, bl = dt[base + k]
                    HR[s:e:4] = R[s:e:4].translate(rh)
                    gs = G[s:e:4]
                    HG[s:e:4] = gs.translate(gh)
                    LG[s:e:4] = gs.translate(gl)
                    LB[s:e:4] = B[s:e:4].translate(bl)
            hi = _addb(HR, HG)
            lo = _addb(LG, LB)
        kb = bytearray(2 * n)
        if _LITTLE:
            kb[0::2] = lo
            kb[1::2] = hi
        else:
            kb[0::2] = hi
            kb[1::2] = lo
        return memoryview(kb).cast("H")


def _addb(a, b) -> bytes:
    n = len(a)
    return (int.from_bytes(a, "big") + int.from_bytes(b, "big")).to_bytes(n, "big")


# ---------------------------------------------------------------- palet
def median_cut(hist: Dict[int, int], max_colors: int = 255) -> List[Color]:
    """Ağırlıklı median-cut: {anahtar: sayı} -> renk listesi."""
    items = [(key_color(k), c) for k, c in hist.items() if c > 0]
    if not items:
        return [(0, 0, 0)]
    if len(items) <= max_colors:
        return sorted(col for col, _c in items)
    boxes = [items]

    def stats(box):
        rs = [c[0][0] for c in box]
        gs = [c[0][1] for c in box]
        bs = [c[0][2] for c in box]
        rr = (max(rs) - min(rs)) * 1.0
        gr = (max(gs) - min(gs)) * 1.2
        br = (max(bs) - min(bs)) * 0.9
        cnt = sum(c[1] for c in box)
        side = max(rr, gr, br)
        axis = 0 if side == rr else (1 if side == gr else 2)
        return side, cnt, axis

    info = [stats(items)]
    while len(boxes) < max_colors:
        best = -1.0
        bi = -1
        for i, (side, cnt, _ax) in enumerate(info):
            if len(boxes[i]) < 2 or side <= 0:
                continue
            score = side * side * (cnt ** 0.5)
            if score > best:
                best = score
                bi = i
        if bi < 0:
            break
        box = boxes[bi]
        axis = info[bi][2]
        box.sort(key=lambda it: (it[0][axis], it[0]))
        total = info[bi][1]
        acc = 0
        cut = 1
        for j, it in enumerate(box):
            acc += it[1]
            if acc * 2 >= total:
                cut = j + 1
                break
        cut = max(1, min(len(box) - 1, cut))
        a, b = box[:cut], box[cut:]
        boxes[bi] = a
        info[bi] = stats(a)
        boxes.append(b)
        info.append(stats(b))
    pal = []
    for box in boxes:
        cnt = sum(c[1] for c in box) or 1
        r = sum(c[0][0] * c[1] for c in box) / cnt
        g = sum(c[0][1] * c[1] for c in box) / cnt
        b = sum(c[0][2] * c[1] for c in box) / cnt
        pal.append((int(r + 0.5), int(g + 0.5), int(b + 0.5)))
    # yinelenenleri at, sırayı sabitle (determinizm)
    return sorted(set(pal))


class Quantizer:
    """Anahtar -> en yakın palet dizini (yalnızca görülen anahtarlar hesaplanır)."""

    def __init__(self, palette: Sequence[Color]) -> None:
        self.pal = list(palette)
        self.lut = bytearray(65536)
        self.known = set()
        pr = [c[0] for c in self.pal]
        pg = [c[1] for c in self.pal]
        pb = [c[2] for c in self.pal]
        self._dr = {}
        self._dg = {}
        self._db = {}
        self._p = (pr, pg, pb)

    def _dist(self, cache, plane, v, wgt):
        d = cache.get(v)
        if d is None:
            d = [wgt * (v - p) * (v - p) for p in plane]
            cache[v] = d
        return d

    def nearest(self, key: int) -> int:
        r, g, b = key_color(key)
        pr, pg, pb = self._p
        dr = self._dist(self._dr, pr, r, 3)
        dg = self._dist(self._dg, pg, g, 4)
        db = self._dist(self._db, pb, b, 2)
        d = list(map(add, map(add, dr, dg), db))
        return d.index(min(d))

    def indices(self, keys: memoryview) -> bytes:
        new = set(keys)
        new.difference_update(self.known)
        if new:
            lut = self.lut
            for k in new:
                lut[k] = self.nearest(k)
            self.known.update(new)
        return bytes(map(self.lut.__getitem__, keys))


# ---------------------------------------------------------------- LZW
def lzw_encode(data: bytes, min_size: int) -> bytes:
    """GIF LZW: değişken kod genişliği (en çok 12 bit), CLEAR ve EOI kodlarıyla."""
    clear = 1 << min_size
    eoi = clear + 1
    size = min_size + 1
    nxt = eoi + 1
    table: Dict[int, int] = {}
    out = bytearray()
    acc = clear
    bits = size
    if not data:
        acc |= eoi << bits
        bits += size
        while bits > 0:
            out.append(acc & 255)
            acc >>= 8
            bits -= 8
        return bytes(out)
    get = table.get
    prefix = data[0]
    it = iter(data)
    next(it)
    for b in it:
        key = (prefix << 8) | b
        c = get(key)
        if c is not None:
            prefix = c
            continue
        acc |= prefix << bits
        bits += size
        while bits >= 8:
            out.append(acc & 255)
            acc >>= 8
            bits -= 8
        if nxt < 4096:
            table[key] = nxt
            nxt += 1
            if nxt > (1 << size) and size < 12:
                size += 1
        else:
            acc |= clear << bits
            bits += size
            while bits >= 8:
                out.append(acc & 255)
                acc >>= 8
                bits -= 8
            table.clear()
            size = min_size + 1
            nxt = eoi + 1
        prefix = b
    acc |= prefix << bits
    bits += size
    if nxt >= (1 << size) and size < 12:
        size += 1
    acc |= eoi << bits
    bits += size
    while bits > 0:
        out.append(acc & 255)
        acc >>= 8
        bits -= 8
    return bytes(out)


def lzw_decode(data: bytes, min_size: int) -> bytes:
    clear = 1 << min_size
    eoi = clear + 1
    size = min_size + 1
    dict_: List[bytes] = [bytes([i]) for i in range(clear)] + [b"", b""]
    out = bytearray()
    pos = 0
    nbits = len(data) * 8
    prev: Optional[bytes] = None
    acc = int.from_bytes(data, "little")
    while pos + size <= nbits:
        code = (acc >> pos) & ((1 << size) - 1)
        pos += size
        if code == clear:
            size = min_size + 1
            dict_ = dict_[:clear + 2]
            prev = None
            continue
        if code == eoi:
            break
        if code < len(dict_):
            entry = dict_[code]
            if prev is not None and len(dict_) < 4096:
                dict_.append(prev + entry[:1])
        elif code == len(dict_) and prev is not None and len(dict_) < 4096:
            entry = prev + prev[:1]
            dict_.append(entry)
        else:
            raise ValueError("bozuk LZW akışı")
        out += entry
        prev = entry
        if len(dict_) == (1 << size) and size < 12:
            size += 1
    return bytes(out)


def _subblocks(data: bytes) -> bytes:
    out = bytearray()
    for i in range(0, len(data), 255):
        chunk = data[i:i + 255]
        out.append(len(chunk))
        out += chunk
    out.append(0)
    return bytes(out)


# ---------------------------------------------------------------- yazıcı
class GifWriter:
    """Akış hâlinde GIF89a yazar. Kareler palet dizinleri (w*h bayt) olarak verilir."""

    def __init__(self, fp: BinaryIO, w: int, h: int, palette: Sequence[Color],
                 loop: int = 0, diff: bool = True) -> None:
        if len(palette) > 255:
            raise ValueError("palet en çok 255 renk olmalı (1 dizin şeffaflık için)")
        self.fp = fp
        self.w = w
        self.h = h
        self.diff = diff
        n = len(palette) + 1
        bits = 1
        while (1 << bits) < n:
            bits += 1
        self.bits = bits
        self.trans = len(palette)
        self.min_size = max(2, bits)
        self.prev: Optional[bytes] = None
        self.frames = 0
        pal = list(palette) + [(0, 0, 0)] * ((1 << bits) - len(palette))
        fp.write(b"GIF89a")
        fp.write(struct.pack("<HHBBB", w, h, 0x80 | (7 << 4) | (bits - 1), 0, 0))
        fp.write(b"".join(bytes(c) for c in pal))
        fp.write(b"\x21\xff\x0bNETSCAPE2.0\x03\x01" + struct.pack("<H", loop) + b"\x00")

    def add(self, idx: bytes, delay_cs: int) -> None:
        w, h = self.w, self.h
        delay_cs = max(1, min(65535, int(delay_cs)))
        x0, y0, x1, y1 = 0, 0, w, h
        sub = idx
        use_t = False
        prev = self.prev
        if self.diff and prev is not None:
            rect = _changed_rect(prev, idx, w, h)
            if rect is None:
                x0, y0, x1, y1 = 0, 0, 1, 1
                sub = bytes([self.trans])
                use_t = True
            else:
                x0, y0, x1, y1 = rect
                t = self.trans
                rows = []
                for y in range(y0, y1):
                    a = y * w
                    pr = prev[a + x0:a + x1]
                    cr = idx[a + x0:a + x1]
                    if pr == cr:
                        rows.append(bytes([t]) * (x1 - x0))
                    else:
                        rows.append(bytes([t if p == c else c for p, c in zip(pr, cr)]))
                sub = b"".join(rows)
                use_t = True
        fp = self.fp
        packed = (1 << 2) | (1 if use_t else 0)
        fp.write(b"\x21\xf9\x04" + struct.pack("<BHB", packed, delay_cs, self.trans if use_t else 0) + b"\x00")
        fp.write(b"\x2c" + struct.pack("<HHHHB", x0, y0, x1 - x0, y1 - y0, 0))
        fp.write(bytes([self.min_size]))
        fp.write(_subblocks(lzw_encode(sub, self.min_size)))
        self.prev = idx
        self.frames += 1

    def close(self) -> None:
        self.fp.write(b"\x3b")


def _changed_rect(a: bytes, b: bytes, w: int, h: int) -> Optional[Tuple[int, int, int, int]]:
    if a == b:
        return None
    y0 = -1
    y1 = -1
    xmin = w
    xmax = 0
    for y in range(h):
        s = y * w
        ra = a[s:s + w]
        rb = b[s:s + w]
        if ra == rb:
            continue
        if y0 < 0:
            y0 = y
        y1 = y + 1
        d = int.from_bytes(ra, "big") ^ int.from_bytes(rb, "big")
        first = w - 1 - (d.bit_length() - 1) // 8
        last = w - 1 - ((d & -d).bit_length() - 1) // 8
        if first < xmin:
            xmin = first
        if last + 1 > xmax:
            xmax = last + 1
    if y0 < 0:
        return None
    return (xmin, y0, xmax, y1)


def frame_delays(n: int, fps: int) -> List[int]:
    """Birikimli yuvarlama: toplam süre tam kalır (12 fps -> 8/9/8 cs ...)."""
    out = []
    for i in range(n):
        out.append(int(round((i + 1) * 100.0 / fps)) - int(round(i * 100.0 / fps)))
    return out


# ---------------------------------------------------------------- çözücü (testler ve doğrulama)
class DecodedGif:
    def __init__(self) -> None:
        self.width = 0
        self.height = 0
        self.palette: List[Color] = []
        self.loop: Optional[int] = None
        self.frames: List[bytes] = []      # bileşik kareler (dizin)
        self.delays: List[int] = []
        self.rects: List[Tuple[int, int, int, int]] = []
        self.transparent: List[Optional[int]] = []

    def rgb(self, i: int) -> bytes:
        pal = self.palette
        return b"".join(bytes(pal[k]) for k in self.frames[i])


def decode(data: bytes) -> DecodedGif:
    """Asgari GIF çözücü: global palet, GCE, görüntü blokları, döngü uzantısı."""
    if data[:6] not in (b"GIF89a", b"GIF87a"):
        raise ValueError("GIF başlığı yok")
    g = DecodedGif()
    w, h, packed, bg, _asp = struct.unpack("<HHBBB", data[6:13])
    g.width, g.height = w, h
    pos = 13
    if packed & 0x80:
        n = 1 << ((packed & 7) + 1)
        raw = data[pos:pos + 3 * n]
        g.palette = [tuple(raw[i:i + 3]) for i in range(0, 3 * n, 3)]  # type: ignore
        pos += 3 * n
    canvas = bytearray([bg]) * (w * h)
    delay = 0
    trans: Optional[int] = None
    disposal = 0
    while pos < len(data):
        b = data[pos]
        pos += 1
        if b == 0x3B:
            break
        if b == 0x21:
            label = data[pos]
            pos += 1
            blocks = []
            while True:
                n = data[pos]
                pos += 1
                if n == 0:
                    break
                blocks.append(data[pos:pos + n])
                pos += n
            if label == 0xF9 and blocks:
                blk = blocks[0]
                p = blk[0]
                disposal = (p >> 2) & 7
                delay = struct.unpack("<H", blk[1:3])[0]
                trans = blk[3] if p & 1 else None
            elif label == 0xFF and blocks and blocks[0][:11] == b"NETSCAPE2.0" and len(blocks) > 1:
                g.loop = struct.unpack("<H", blocks[1][1:3])[0]
            continue
        if b == 0x2C:
            x0, y0, fw, fh, p = struct.unpack("<HHHHB", data[pos:pos + 9])
            pos += 9
            if p & 0x80:
                pos += 3 * (1 << ((p & 7) + 1))
            min_size = data[pos]
            pos += 1
            chunks = bytearray()
            while True:
                n = data[pos]
                pos += 1
                if n == 0:
                    break
                chunks += data[pos:pos + n]
                pos += n
            pix = lzw_decode(bytes(chunks), min_size)
            if len(pix) < fw * fh:
                raise ValueError("kare verisi eksik")
            before = bytes(canvas)
            for yy in range(fh):
                row = pix[yy * fw:(yy + 1) * fw]
                base = (y0 + yy) * w + x0
                if trans is None:
                    canvas[base:base + fw] = row
                else:
                    for xx in range(fw):
                        v = row[xx]
                        if v != trans:
                            canvas[base + xx] = v
            g.frames.append(bytes(canvas))
            g.delays.append(delay)
            g.rects.append((x0, y0, fw, fh))
            g.transparent.append(trans)
            if disposal == 2:
                for yy in range(fh):
                    base = (y0 + yy) * w + x0
                    canvas[base:base + fw] = bytes([bg]) * fw
            elif disposal == 3:
                canvas[:] = before
            trans = None
            delay = 0
            disposal = 0
            continue
        raise ValueError("tanınmayan GIF bloğu: 0x%02x" % b)
    return g


def histogram(keys: memoryview, hist: Optional[Counter] = None, step: int = 1) -> Counter:
    if hist is None:
        hist = Counter()
    hist.update(keys[::step] if step > 1 else keys)
    return hist
