"""nexus/three_d/font.py — 3B yazı için 5x7 bitmap yazı tipi (Ç Ğ İ Ö Ş Ü ve rakamlar dahil).

Satır 0 = harf gövdesinin üstü, satır 6 = taban çizgisi. Aksanlar gövdenin üstüne
(-2, -3) veya altına (7, 8) eklenir.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

_RAW = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ##### ...#. ..#.. ...#. ....# #...# .###.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. ..#.. .#...
: ..... .##.. .##.. ..... .##.. .##.. .....
- ..... ..... ..... ##### ..... ..... .....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
= ..... ..... ##### ..... ##### ..... .....
' ..#.. ..#.. .#... ..... ..... ..... .....
# .#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
* ..... #.#.# .###. ##### .###. #.#.# .....
/ ....# ....# ...#. ..#.. .#... #.... #....
% ##..# ##..# ...#. ..#.. .#... #..## #..##
< ...#. ..#.. .#... #.... .#... ..#.. ...#.
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
"""

_BASE: Dict[str, List[str]] = {}
for _line in _RAW.strip().splitlines():
    _parts = _line.split()
    _BASE[_parts[0]] = _parts[1:]

# (taban harf, [(satır, desen), ...]) — aksanlı Türkçe harfler
_ACCENTS: Dict[str, Tuple[str, List[Tuple[int, str]]]] = {
    "Ç": ("C", [(7, "..#.."), (8, ".##..")]),
    "Ş": ("S", [(7, "..#.."), (8, ".##..")]),
    "Ğ": ("G", [(-3, "#...#"), (-2, ".###.")]),
    "İ": ("I", [(-2, "..#..")]),
    "Ö": ("O", [(-2, ".#.#.")]),
    "Ü": ("U", [(-2, ".#.#.")]),
    "Â": ("A", [(-2, ".###.")]),
}

_NARROW = set(".,:!'()")
SPACE_W = 3


def tr_upper(text: str) -> str:
    """Türkçe büyük harf: i -> İ, ı -> I."""
    return text.replace("i", "İ").replace("ı", "I").upper()


def glyph(ch: str) -> Optional[Tuple[Set[Tuple[int, int]], int]]:
    """Karakterin (sütun, satır) piksel kümesi ve genişliği; bilinmeyen karakterde None."""
    rows: List[Tuple[int, str]] = []
    if ch in _ACCENTS:
        base, extra = _ACCENTS[ch]
        rows = list(enumerate(_BASE[base])) + extra
    elif ch in _BASE:
        rows = list(enumerate(_BASE[ch]))
    else:
        return None
    px = set()
    for r, pat in rows:
        for c, b in enumerate(pat):
            if b == "#":
                px.add((c, r))
    width = 5
    if ch in _NARROW and px:
        lo = min(c for c, _ in px)
        hi = max(c for c, _ in px)
        px = set((c - lo, r) for (c, r) in px)
        width = hi - lo + 1
    return px, width


def layout(text: str, spacing: int = 1, line_gap: int = 4) -> Tuple[List[Tuple[int, int]], int]:
    """Metni piksel listesine çevirir: [(x, y)] — y aşağı doğru artar. Dönen: (pikseller, satır sayısı)."""
    lines = [ln for ln in tr_upper(text).split("\n")]
    out: List[Tuple[int, int]] = []
    widths: List[int] = []
    rendered: List[List[Tuple[int, int]]] = []
    for ln in lines:
        x = 0
        cur: List[Tuple[int, int]] = []
        for ch in ln:
            if ch == " ":
                x += SPACE_W + spacing
                continue
            g = glyph(ch)
            if g is None:
                continue
            px, w = g
            for (c, r) in px:
                cur.append((x + c, r))
            x += w + spacing
        widths.append(max(0, x - spacing))
        rendered.append(cur)
    maxw = max(widths) if widths else 0
    for li, cur in enumerate(rendered):
        dx = (maxw - widths[li]) // 2
        dy = li * (7 + line_gap + 3)
        for (x, y) in cur:
            out.append((x + dx, y + dy))
    return out, len(lines)


def supported(ch: str) -> bool:
    return ch == " " or ch in _BASE or ch in _ACCENTS
