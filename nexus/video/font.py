"""nexus/video/font.py — Türkçe harfli (ç ğ ı İ ö ş ü Ç Ğ Ö Ş Ü) bitmap yazı tipi.

Her glif 12 satırlık hücrede: 0-1 büyük harf işaretleri, 3-9 büyük harf gövdesi,
5-9 küçük harf gövdesi, 10-11 kuyruklar. Büyük boyutlarda EPX (Scale2x) ile
yumuşatılır. Veriler ilk kullanımda çözülür.
"""

from __future__ import annotations

import unicodedata
from functools import lru_cache
from typing import Callable, Dict, List, Optional, Sequence, Tuple

CELL_H = 12
CAP_TOP = 3
CAP_ROWS = 7

# (üst satır, satırlar '|' ile ayrılmış) — '#' dolu, '.' boş
_RAW = {
    "A": (3, ".###.|#...#|#...#|#####|#...#|#...#|#...#"),
    "B": (3, "####.|#...#|#...#|####.|#...#|#...#|####."),
    "C": (3, ".###.|#...#|#....|#....|#....|#...#|.###."),
    "D": (3, "####.|#...#|#...#|#...#|#...#|#...#|####."),
    "E": (3, "#####|#....|#....|####.|#....|#....|#####"),
    "F": (3, "#####|#....|#....|####.|#....|#....|#...."),
    "G": (3, ".###.|#...#|#....|#.###|#...#|#...#|.####"),
    "H": (3, "#...#|#...#|#...#|#####|#...#|#...#|#...#"),
    "I": (3, "###|.#.|.#.|.#.|.#.|.#.|###"),
    "J": (3, "..###|...#.|...#.|...#.|#..#.|#..#.|.##.."),
    "K": (3, "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#"),
    "L": (3, "#....|#....|#....|#....|#....|#....|#####"),
    "M": (3, "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#"),
    "N": (3, "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#"),
    "O": (3, ".###.|#...#|#...#|#...#|#...#|#...#|.###."),
    "P": (3, "####.|#...#|#...#|####.|#....|#....|#...."),
    "Q": (3, ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#"),
    "R": (3, "####.|#...#|#...#|####.|#.#..|#..#.|#...#"),
    "S": (3, ".###.|#...#|#....|.###.|....#|#...#|.###."),
    "T": (3, "#####|..#..|..#..|..#..|..#..|..#..|..#.."),
    "U": (3, "#...#|#...#|#...#|#...#|#...#|#...#|.###."),
    "V": (3, "#...#|#...#|#...#|#...#|#...#|.#.#.|..#.."),
    "W": (3, "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#."),
    "X": (3, "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#"),
    "Y": (3, "#...#|#...#|.#.#.|..#..|..#..|..#..|..#.."),
    "Z": (3, "#####|....#|...#.|..#..|.#...|#....|#####"),
    "a": (5, ".###.|....#|.####|#...#|.####"),
    "b": (3, "#....|#....|####.|#...#|#...#|#...#|####."),
    "c": (5, ".####|#....|#....|#....|.####"),
    "d": (3, "....#|....#|.####|#...#|#...#|#...#|.####"),
    "e": (5, ".###.|#...#|#####|#....|.###."),
    "f": (3, "..##|.#..|.#..|###.|.#..|.#..|.#.."),
    "g": (5, ".####|#...#|#...#|#...#|.####|....#|.###."),
    "h": (3, "#....|#....|#.##.|##..#|#...#|#...#|#...#"),
    "ı": (5, "##.|.#.|.#.|.#.|###"),
    "j": (3, "..#|...|.##|..#|..#|..#|..#|#.#|.#."),
    "k": (3, "#...|#...|#..#|#.#.|##..|#.#.|#..#"),
    "l": (3, "##.|.#.|.#.|.#.|.#.|.#.|###"),
    "m": (5, "####.|#.#.#|#.#.#|#.#.#|#.#.#"),
    "n": (5, "#.##.|##..#|#...#|#...#|#...#"),
    "o": (5, ".###.|#...#|#...#|#...#|.###."),
    "p": (5, "####.|#...#|#...#|#...#|####.|#....|#...."),
    "q": (5, ".####|#...#|#...#|#...#|.####|....#|....#"),
    "r": (5, "#.##.|##..#|#....|#....|#...."),
    "s": (5, ".####|#....|.###.|....#|####."),
    "t": (3, ".#..|.#..|###.|.#..|.#..|.#.#|..#."),
    "u": (5, "#...#|#...#|#...#|#..##|.##.#"),
    "v": (5, "#...#|#...#|#...#|.#.#.|..#.."),
    "w": (5, "#...#|#...#|#.#.#|#.#.#|.#.#."),
    "x": (5, "#...#|.#.#.|..#..|.#.#.|#...#"),
    "y": (5, "#...#|#...#|#...#|#...#|.####|....#|.###."),
    "z": (5, "#####|...#.|..#..|.#...|#####"),
    "0": (3, ".###.|#...#|#..##|#.#.#|##..#|#...#|.###."),
    "1": (3, ".#.|##.|.#.|.#.|.#.|.#.|###"),
    "2": (3, ".###.|#...#|....#|...#.|..#..|.#...|#####"),
    "3": (3, "#####|...#.|..#..|...#.|....#|#...#|.###."),
    "4": (3, "...#.|..##.|.#.#.|#..#.|#####|...#.|...#."),
    "5": (3, "#####|#....|####.|....#|....#|#...#|.###."),
    "6": (3, "..##.|.#...|#....|####.|#...#|#...#|.###."),
    "7": (3, "#####|....#|...#.|..#..|.#...|.#...|.#..."),
    "8": (3, ".###.|#...#|#...#|.###.|#...#|#...#|.###."),
    "9": (3, ".###.|#...#|#...#|.####|....#|...#.|.##.."),
    ".": (9, "#"),
    ",": (9, ".#|#."),
    "!": (3, "#|#|#|#|#|.|#"),
    "?": (3, ".###.|#...#|....#|...#.|..#..|.....|..#.."),
    ":": (5, ".|#|.|.|#"),
    ";": (5, "..|.#|..|..|.#|#."),
    "-": (7, "####"),
    "+": (5, "..#..|..#..|#####|..#..|..#.."),
    "=": (6, "####|....|####"),
    "/": (3, "....#|...#.|...#.|..#..|.#...|.#...|#...."),
    "'": (3, "#|#"),
    "\"": (3, "#.#|#.#"),
    "(": (3, "..#|.#.|#..|#..|#..|.#.|..#"),
    ")": (3, "#..|.#.|..#|..#|..#|.#.|#.."),
    "[": (3, "##|#.|#.|#.|#.|#.|##"),
    "]": (3, "##|.#|.#|.#|.#|.#|##"),
    "%": (3, "##..#|##.#.|...#.|..#..|.#...|.#.##|#..##"),
    "*": (4, "..#..|#.#.#|.###.|#.#.#|..#.."),
    "_": (9, "#####"),
    "<": (3, "...#|..#.|.#..|#...|.#..|..#.|...#"),
    ">": (3, "#...|.#..|..#.|...#|..#.|.#..|#..."),
    "#": (3, ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#."),
    "&": (3, ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#"),
    "@": (3, ".###.|#...#|#.###|#.#.#|#.###|#....|.###."),
    "°": (3, ".#.|#.#|.#."),
    "…": (9, "#.#.#"),
    "♥": (4, ".#.#.|#####|#####|.###.|..#.."),
    "★": (3, "..#..|..#..|#####|.###.|.#.#.|#...#"),
}

_MARKS = {
    "dots_hi": (1, ".#.#."),
    "dots_lo": (3, ".#.#."),
    "dot_hi": (1, ".#."),
    "dot_lo": (3, ".#."),
    "breve_hi": (0, "#...#|.###."),
    "breve_lo": (2, "#...#|.###."),
    "circ_hi": (0, "..#..|.#.#."),
    "circ_lo": (3, "..#..|.#.#."),
    "circ3_lo": (3, ".#.|#.#"),
    "ced": (10, "..#..|.#..."),
    "acute_lo": (3, "...#.|..#.."),
}

_COMPOSE = {
    "Ç": ("C", "ced"), "ç": ("c", "ced"),
    "Ş": ("S", "ced"), "ş": ("s", "ced"),
    "Ğ": ("G", "breve_hi"), "ğ": ("g", "breve_lo"),
    "Ö": ("O", "dots_hi"), "ö": ("o", "dots_lo"),
    "Ü": ("U", "dots_hi"), "ü": ("u", "dots_lo"),
    "İ": ("I", "dot_hi"), "i": ("ı", "dot_lo"),
    "Â": ("A", "circ_hi"), "â": ("a", "circ_lo"),
    "Î": ("I", "circ_hi"), "î": ("ı", "circ3_lo"),
    "Û": ("U", "circ_hi"), "û": ("u", "circ_lo"),
    "é": ("e", "acute_lo"), "ä": ("a", "dots_lo"), "Ä": ("A", "dots_hi"),
}

_ALIAS = {"’": "'", "‘": "'", "“": "\"", "”": "\"", "«": "\"", "»": "\"", "–": "-", "—": "-",
          "×": "x", "·": ".", "´": "'", "`": "'"}

Glyph = Tuple[int, Tuple[Tuple[int, ...], ...]]   # (genişlik, 12 satırlık bit maskeleri)


def _rows(top: int, spec: str) -> Dict[int, str]:
    return {top + k: row for k, row in enumerate(spec.split("|"))}


@lru_cache(maxsize=1)
def _glyphs() -> Dict[str, Glyph]:
    """Glif tablosunu ilk kullanımda çözer."""
    out: Dict[str, Glyph] = {}

    def build(layers: Sequence[Tuple[int, str]]) -> Glyph:
        width = max(len(r) for top, spec in layers for r in spec.split("|"))
        grid = [[0] * width for _ in range(CELL_H)]
        for top, spec in layers:
            for y, row in _rows(top, spec).items():
                off = (width - len(row)) // 2
                for x, ch in enumerate(row):
                    if ch == "#" and 0 <= y < CELL_H:
                        grid[y][x + off] = 1
        cols = [x for x in range(width) if any(grid[y][x] for y in range(CELL_H))]
        if cols:
            a, b = min(cols), max(cols) + 1
            grid = [row[a:b] for row in grid]
            width = b - a
        return width, tuple(tuple(r) for r in grid)

    for ch, spec in _RAW.items():
        out[ch] = build([spec])
    for ch, (base, mark) in _COMPOSE.items():
        out[ch] = build([_RAW[base], _MARKS[mark]])
    out[" "] = (3, tuple(tuple([0, 0, 0]) for _ in range(CELL_H)))
    return out


def glyph(ch: str) -> Glyph:
    g = _glyphs()
    if ch in g:
        return g[ch]
    ch = _ALIAS.get(ch, ch)
    if ch in g:
        return g[ch]
    base = unicodedata.normalize("NFD", ch)[:1]
    if base in g:
        return g[base]
    if base.upper() in g:
        return g[base.upper()]
    if ch.isspace():
        return g[" "]
    return g["?"]


def has_glyph(ch: str) -> bool:
    return ch in _glyphs()


def tr_upper(s: str) -> str:
    """Türkçe büyük harfe çevirme: i -> İ, ı -> I."""
    return s.replace("i", "İ").replace("ı", "I").upper()


@lru_cache(maxsize=64)
def layout(text: str) -> Tuple[int, Tuple[Tuple[int, int], ...]]:
    """Metnin sütun genişliği ve her karakterin (x, genişlik) konumu (glif birimi)."""
    x = 0
    pos = []
    for ch in text:
        w, _g = glyph(ch)
        pos.append((x, w))
        x += w + 1
    return max(0, x - 1), tuple(pos)


def _bitmap(text: str) -> List[List[int]]:
    total, pos = layout(text)
    bm = [[0] * max(1, total) for _ in range(CELL_H)]
    for ch, (x0, w) in zip(text, pos):
        _w, grid = glyph(ch)
        for y in range(CELL_H):
            row = grid[y]
            dst = bm[y]
            for x in range(w):
                if row[x]:
                    dst[x0 + x] = 1
    return bm


def _epx(bm: List[List[int]]) -> List[List[int]]:
    h = len(bm)
    w = len(bm[0]) if h else 0
    out = [[0] * (2 * w) for _ in range(2 * h)]
    zero = [0] * w
    for y in range(h):
        row = bm[y]
        up = bm[y - 1] if y > 0 else zero
        dn = bm[y + 1] if y < h - 1 else zero
        o1 = out[2 * y]
        o2 = out[2 * y + 1]
        for x in range(w):
            P = row[x]
            A = up[x]
            D = dn[x]
            C = row[x - 1] if x > 0 else 0
            B = row[x + 1] if x < w - 1 else 0
            a = b = c = d = P
            if C == A and C != D and A != B:
                a = A
            if A == B and A != C and B != D:
                b = B
            if D == C and D != B and C != A:
                c = C
            if B == D and B != A and D != C:
                d = D
            o1[2 * x] = a
            o1[2 * x + 1] = b
            o2[2 * x] = c
            o2[2 * x + 1] = d
    return out


@lru_cache(maxsize=128)
def text_spans(text: str, px: float) -> Tuple[int, int, Tuple[Tuple[int, int, int], ...]]:
    """Metni piksel birimi `px` (glif pikseli başına ekran pikseli) ile ölçekler.

    Döner: (genişlik, yükseklik, ((y, x0, x1), ...)) — hücrenin sol üstüne göre."""
    bm = _bitmap(text)
    level = 0
    if px >= 2.6:
        bm = _epx(bm)
        level = 1
        if px >= 7.0:
            bm = _epx(bm)
            level = 2
    unit = px / (1 << level)
    spans = []
    for r, row in enumerate(bm):
        runs = []
        x = 0
        n = len(row)
        while x < n:
            if row[x]:
                s = x
                while x < n and row[x]:
                    x += 1
                runs.append((s, x))
            else:
                x += 1
        if not runs:
            continue
        ya = int(round(r * unit))
        yb = int(round((r + 1) * unit))
        if yb <= ya:
            yb = ya + 1
        for s, e in runs:
            xa = int(round(s * unit))
            xb = int(round(e * unit))
            if xb <= xa:
                xb = xa + 1
            for yy in range(ya, yb):
                spans.append((yy, xa, xb))
    total, _pos = layout(text)
    return int(round(total * px)), int(round(CELL_H * px)), tuple(spans)


def measure(text: str, size: float) -> int:
    """`size` = büyük harf yüksekliği (piksel)."""
    total, _pos = layout(text)
    return int(round(total * size / CAP_ROWS))


def draw_text(cv, text: str, x: float, y: float, size: float, color, alpha: float = 1.0,
              align: str = "center", shadow: Optional[Tuple[int, int, int]] = None,
              glow: Optional[Tuple[int, int, int]] = None, glow_alpha: float = 0.35,
              per_char: Optional[Callable[[int], Tuple[float, float, float]]] = None,
              chars: Optional[int] = None, spans_hook=None) -> Tuple[float, float, float, float]:
    """Metni çizer. y = büyük harf gövdesinin dikey ortası. align: left|center|right.

    per_char(i) -> (dx, dy, alpha_çarpanı) harf başına hareket; chars = ilk n harf (daktilo).
    Döner: kaplanan kutu (x0, y0, x1, y1)."""
    if not text or size <= 0.5 or alpha <= 0.004:
        return (x, y, x, y)
    px = size / CAP_ROWS
    total, pos = layout(text)
    width = total * px
    if align == "center":
        left = x - width / 2.0
    elif align == "right":
        left = x - width
    else:
        left = x
    top = y - (CAP_TOP + CAP_ROWS / 2.0) * px
    n = len(text) if chars is None else max(0, min(len(text), chars))
    if n <= 0:
        return (left, top, left, top)
    if per_char is None and n == len(text):
        pieces = [(text, left, top, 1.0)]
    else:
        pieces = []
        for i in range(n):
            ch = text[i]
            if ch == " ":
                continue
            dx = dy = 0.0
            ka = 1.0
            if per_char is not None:
                dx, dy, ka = per_char(i)
            pieces.append((ch, left + pos[i][0] * px + dx, top + dy, ka))
    layers = []
    if glow is not None:
        g = max(1.0, px * 0.9)
        for ox, oy in ((-g, 0), (g, 0), (0, -g), (0, g), (-g * 0.7, -g * 0.7), (g * 0.7, g * 0.7),
                       (g * 0.7, -g * 0.7), (-g * 0.7, g * 0.7)):
            layers.append((ox, oy, glow, glow_alpha * 0.45))
        g2 = g * 2.2
        for ox, oy in ((-g2, 0), (g2, 0), (0, -g2), (0, g2)):
            layers.append((ox, oy, glow, glow_alpha * 0.25))
    if shadow is not None:
        o = max(1.0, px * 0.6)
        layers.append((o, o, shadow, 0.55))
    layers.append((0.0, 0.0, color, 1.0))
    for ox, oy, col, la in layers:
        for s, px0, py0, ka in pieces:
            a = alpha * la * ka
            if a <= 0.004:
                continue
            _w, _h, spans = text_spans(s, px)
            bx = px0 + ox
            by = py0 + oy
            ix = int(round(bx))
            iy = int(round(by))
            a8 = int(a * 255 + 0.5)
            for yy, xa, xb in spans:
                cv.span(ix + xa, ix + xb, iy + yy, col, a8)
            if spans_hook is not None and la == 1.0 and col is color:
                spans_hook(ix, iy, spans)
    return (left, top + CAP_TOP * px, left + width, top + (CAP_TOP + CAP_ROWS) * px)


def wrap(text: str, size: float, max_width: float) -> List[str]:
    """Kelimeleri genişliğe göre satırlara böler."""
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if cur and measure(cand, size) > max_width:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines or [""]


def fit_size(lines: Sequence[str], max_w: float, max_h: float, pref: float) -> float:
    """Satırların sığacağı en büyük büyük-harf yüksekliği (pref'i aşmaz)."""
    size = pref
    longest = max(lines, key=lambda s: layout(s)[0]) if lines else ""
    cols = max(1, layout(longest)[0])
    size = min(size, max_w / cols * CAP_ROWS)
    line_h = 1.75
    size = min(size, max_h / max(1.0, len(lines) * line_h))
    return max(4.0, size)
