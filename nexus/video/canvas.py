"""nexus/video/canvas.py — saf Python RGB tuval (bytearray) ve hızlı çizim işlemleri.

Hız ilkeleri: satır parçaları dilim atamasıyla yazılır; yarı saydam karışım 256'lık
tablolarla `bytes.translate` üzerinden C hızında yapılır; kenar yumuşatma yalnızca
şekil kenarındaki birkaç pikselde Python düzeyinde hesaplanır (satır başına 2 alt örnek).
"""

from __future__ import annotations

import math
from typing import Callable, List, Optional, Sequence, Tuple

Color = Tuple[int, int, int]
Interval = Tuple[float, float]

_sqrt = math.sqrt

# ---------------------------------------------------------------- tablolar (sınırlı önbellek)
_BLEND: dict = {}
_CURVE: dict = {}


def blend_table(c: int, a8: int) -> bytes:
    """v -> v + (c - v) * a tablosu (a = a8 / 255)."""
    key = (c << 8) | a8
    t = _BLEND.get(key)
    if t is None:
        if len(_BLEND) >= 6000:
            _BLEND.clear()
        a = a8 / 255.0
        t = bytes([int(v + (c - v) * a + 0.5) for v in range(256)])
        _BLEND[key] = t
    return t


def curve_table(key, fn: Callable[[int], float]) -> bytes:
    """Genel 256'lık eğri tablosu; `key` tabloyu tekil tanımlamalı."""
    t = _CURVE.get(key)
    if t is None:
        if len(_CURVE) >= 600:
            _CURVE.clear()
        t = bytes([max(0, min(255, int(fn(v) + 0.5))) for v in range(256)])
        _CURVE[key] = t
    return t


def scale_table(f: float) -> bytes:
    """v -> v * f (taban; toplama hilesinde taşma olmaması için aşağı yuvarlar)."""
    f = round(f, 3)
    t = _CURVE.get(("sc", f))
    if t is None:
        if len(_CURVE) >= 600:
            _CURVE.clear()
        t = bytes([max(0, min(255, int(v * f))) for v in range(256)])
        _CURVE[("sc", f)] = t
    return t


def add_planes(*planes) -> bytes:
    """Bayt dizilerini eleman eleman toplar (toplam her baytta <= 255 olmalı).

    Büyük tamsayı toplamasıyla C hızında: hiçbir bayt taşmadığı için elde (carry) oluşmaz."""
    n = len(planes[0])
    acc = 0
    for p in planes:
        acc += int.from_bytes(p, "big")
    return acc.to_bytes(n, "big")


# ---------------------------------------------------------------- renk yardımcıları
def clamp8(v: float) -> int:
    return 0 if v <= 0 else (255 if v >= 255 else int(v + 0.5))


def mix(a: Sequence[float], b: Sequence[float], t: float) -> Color:
    if t <= 0:
        return (clamp8(a[0]), clamp8(a[1]), clamp8(a[2]))
    if t >= 1:
        return (clamp8(b[0]), clamp8(b[1]), clamp8(b[2]))
    return (clamp8(a[0] + (b[0] - a[0]) * t), clamp8(a[1] + (b[1] - a[1]) * t),
            clamp8(a[2] + (b[2] - a[2]) * t))


def shade(c: Sequence[float], f: float) -> Color:
    """f < 1 koyulaştırır, f > 1 beyaza doğru açar."""
    if f <= 1.0:
        return (clamp8(c[0] * f), clamp8(c[1] * f), clamp8(c[2] * f))
    return mix(c, (255, 255, 255), min(1.0, f - 1.0))


def hsv(h: float, s: float, v: float) -> Color:
    h = (h % 1.0) * 6.0
    i = int(h)
    f = h - i
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r, g, b = ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))[i % 6]
    return (clamp8(r * 255), clamp8(g * 255), clamp8(b * 255))


def gradient(stops: Sequence[Tuple[float, Sequence[float]]], t: float) -> Color:
    """stops: [(konum 0..1, renk)] artan sırada."""
    if t <= stops[0][0]:
        return mix(stops[0][1], stops[0][1], 0)
    for k in range(1, len(stops)):
        p1, c1 = stops[k]
        if t <= p1:
            p0, c0 = stops[k - 1]
            return mix(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 1.0)
    return mix(stops[-1][1], stops[-1][1], 0)


def _ov(x: int, l: float, r: float) -> float:
    a = l if l > x else x
    b = r if r < x + 1 else x + 1
    return b - a if b > a else 0.0


# ---------------------------------------------------------------- tuval
class Canvas:
    """RGB24, satır sıralı, üstten alta."""

    __slots__ = ("w", "h", "buf")

    def __init__(self, w: int, h: int, color: Sequence[int] = (0, 0, 0), buf=None) -> None:
        self.w = int(w)
        self.h = int(h)
        if buf is not None:
            self.buf = bytearray(buf)
        else:
            self.buf = bytearray(bytes((int(color[0]), int(color[1]), int(color[2]))) * (self.w * self.h))

    # -- temel
    def copy(self) -> "Canvas":
        return Canvas(self.w, self.h, buf=self.buf)

    def load(self, other: "Canvas") -> None:
        self.buf[:] = other.buf

    def tobytes(self) -> bytes:
        return bytes(self.buf)

    def fill(self, color: Sequence[int]) -> None:
        self.buf[:] = bytes((int(color[0]), int(color[1]), int(color[2]))) * (self.w * self.h)

    def get(self, x: int, y: int) -> Color:
        i = (y * self.w + x) * 3
        b = self.buf
        return (b[i], b[i + 1], b[i + 2])

    def fill_row_colors(self, colors: Sequence[Sequence[int]], y0: int = 0) -> None:
        """Her satırı tek renge boyar (dikey gradyan)."""
        w, h, buf = self.w, self.h, self.buf
        n3 = w * 3
        for k, c in enumerate(colors):
            y = y0 + k
            if 0 <= y < h:
                i = y * n3
                buf[i:i + n3] = bytes((c[0], c[1], c[2])) * w

    def vgradient(self, stops, y0: float = 0.0, y1: Optional[float] = None,
                  ymap: Optional[Callable[[float], float]] = None) -> None:
        """y0..y1 piksel aralığını gradyanla doldurur; ymap(satır) -> 0..1 özel eşleme."""
        if y1 is None:
            y1 = self.h
        a = max(0, int(y0))
        b = min(self.h, int(math.ceil(y1)))
        span = max(1e-6, y1 - y0)
        cols = []
        for y in range(a, b):
            t = ymap(y + 0.5) if ymap else (y + 0.5 - y0) / span
            cols.append(gradient(stops, t))
        self.fill_row_colors(cols, a)

    # -- piksel ve satır parçası
    def pixel(self, x: int, y: int, color: Sequence[int], a: float = 1.0) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and a > 0.004:
            i = (y * self.w + x) * 3
            b = self.buf
            if a >= 0.996:
                b[i] = color[0]
                b[i + 1] = color[1]
                b[i + 2] = color[2]
            else:
                v = b[i]
                b[i] = int(v + (color[0] - v) * a + 0.5)
                v = b[i + 1]
                b[i + 1] = int(v + (color[1] - v) * a + 0.5)
                v = b[i + 2]
                b[i + 2] = int(v + (color[2] - v) * a + 0.5)

    def span(self, x0: int, x1: int, y: int, color: Sequence[int], a8: int = 255) -> None:
        """[x0, x1) tam piksel aralığı; a8 = 0..255 saydamlık."""
        if y < 0 or y >= self.h or a8 <= 0:
            return
        if x0 < 0:
            x0 = 0
        if x1 > self.w:
            x1 = self.w
        n = x1 - x0
        if n <= 0:
            return
        i = (y * self.w + x0) * 3
        b = self.buf
        if a8 >= 255:
            b[i:i + 3 * n] = bytes((color[0], color[1], color[2])) * n
        elif n <= 2:
            a = a8 / 255.0
            for k in range(i, i + 3 * n, 3):
                v = b[k]
                b[k] = int(v + (color[0] - v) * a + 0.5)
                v = b[k + 1]
                b[k + 1] = int(v + (color[1] - v) * a + 0.5)
                v = b[k + 2]
                b[k + 2] = int(v + (color[2] - v) * a + 0.5)
        else:
            j = i + 3 * n
            b[i:j:3] = b[i:j:3].translate(blend_table(color[0], a8))
            b[i + 1:j:3] = b[i + 1:j:3].translate(blend_table(color[1], a8))
            b[i + 2:j:3] = b[i + 2:j:3].translate(blend_table(color[2], a8))

    def map_span(self, x0: int, x1: int, y: int, table: bytes) -> None:
        """Gri tablo (tüm kanallara aynı) ile satır parçasını dönüştürür."""
        if y < 0 or y >= self.h:
            return
        if x0 < 0:
            x0 = 0
        if x1 > self.w:
            x1 = self.w
        if x1 <= x0:
            return
        i = (y * self.w + x0) * 3
        j = (y * self.w + x1) * 3
        self.buf[i:j] = self.buf[i:j].translate(table)

    def aspan(self, xl: float, xr: float, y: int, color: Sequence[int], alpha: float = 1.0) -> None:
        """Ondalıklı [xl, xr) aralığı, uç pikseller kapsama oranıyla yumuşatılır."""
        if xr <= xl or y < 0 or y >= self.h or alpha <= 0.004:
            return
        if xl < 0:
            xl = 0.0
        if xr > self.w:
            xr = float(self.w)
        if xr <= xl:
            return
        il = int(xl)
        ir = int(xr)
        if il == ir:
            self.pixel(il, y, color, alpha * (xr - xl))
            return
        fl = il + 1 - xl
        if fl < 0.999:
            self.pixel(il, y, color, alpha * fl)
            il += 1
        fr = xr - ir
        if fr > 0.001:
            self.pixel(ir, y, color, alpha * fr)
        self.span(il, ir, y, color, int(alpha * 255 + 0.5))

    def _cov_row(self, y: int, A: List[Interval], B: List[Interval], color, alpha: float) -> None:
        """İki alt satırın (y+.25, y+.75) aralıklarından kapsama hesaplayıp boyar."""
        if not A and not B:
            return
        if y < 0 or y >= self.h:
            return
        ev = []
        for l, r in A:
            if r > l:
                ev.append((l, 1))
                ev.append((r, -1))
        for l, r in B:
            if r > l:
                ev.append((l, 1))
                ev.append((r, -1))
        if not ev:
            return
        ev.sort()
        level = 0
        prev = 0.0
        for x, d in ev:
            if level > 0 and x > prev:
                s = int(math.ceil(prev))
                e = int(math.floor(x))
                if e > s:
                    a = alpha * level * 0.5
                    self.span(s, e, y, color, int(a * 255 + 0.5))
            level += d
            prev = x
        seen = None
        for x, _d in ev:
            px = int(math.floor(x))
            if px == x or px == seen:
                continue
            seen = px
            if px < 0 or px >= self.w:
                continue
            cov = 0.0
            for l, r in A:
                cov += _ov(px, l, r)
            for l, r in B:
                cov += _ov(px, l, r)
            if cov > 0:
                self.pixel(px, y, color, alpha * cov * 0.5)

    # -- şekiller
    def circle(self, cx: float, cy: float, r: float, color, alpha: float = 1.0) -> None:
        if r <= 0 or alpha <= 0.004:
            return
        if r < 0.75:
            self.pixel(int(cx), int(cy), color, alpha * min(1.0, 3.2 * r * r))
            return
        if cx + r < 0 or cx - r > self.w or cy + r < 0 or cy - r > self.h:
            return
        y0 = max(0, int(cy - r))
        y1 = min(self.h, int(cy + r) + 1)
        rr = r * r
        for y in range(y0, y1):
            d = y + 0.25 - cy
            q = rr - d * d
            A = [(cx - _sqrt(q), cx + _sqrt(q))] if q > 0 else []
            d = y + 0.75 - cy
            q = rr - d * d
            B = [(cx - _sqrt(q), cx + _sqrt(q))] if q > 0 else []
            self._cov_row(y, A, B, color, alpha)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color, alpha: float = 1.0) -> None:
        if rx <= 0 or ry <= 0 or alpha <= 0.004:
            return
        if rx < 0.6 and ry < 0.6:
            self.pixel(int(cx), int(cy), color, alpha * min(1.0, 3.2 * rx * ry))
            return
        if cx + rx < 0 or cx - rx > self.w or cy + ry < 0 or cy - ry > self.h:
            return
        y0 = max(0, int(cy - ry))
        y1 = min(self.h, int(cy + ry) + 1)
        for y in range(y0, y1):
            d = (y + 0.25 - cy) / ry
            q = 1 - d * d
            A = [(cx - rx * _sqrt(q), cx + rx * _sqrt(q))] if q > 0 else []
            d = (y + 0.75 - cy) / ry
            q = 1 - d * d
            B = [(cx - rx * _sqrt(q), cx + rx * _sqrt(q))] if q > 0 else []
            self._cov_row(y, A, B, color, alpha)

    def ring(self, cx: float, cy: float, ro: float, ri: float, color, alpha: float = 1.0,
             ymin: float = -1e9, ymax: float = 1e9, sy: float = 1.0) -> None:
        """Halka (iki daire arası); sy dikey basıklık (elips halka), ymin/ymax kırpma."""
        if ro <= 0 or alpha <= 0.004 or ro <= ri:
            return
        ry = ro * sy
        y0 = max(0, int(max(cy - ry, ymin)))
        y1 = min(self.h, int(min(cy + ry, ymax)) + 1)
        ro2, ri2 = ro * ro, ri * ri
        for y in range(y0, y1):
            rows = []
            for yy in (y + 0.25, y + 0.75):
                if yy < ymin or yy > ymax:
                    rows.append([])
                    continue
                d = (yy - cy) / sy
                q = ro2 - d * d
                if q <= 0:
                    rows.append([])
                    continue
                ho = _sqrt(q)
                qi = ri2 - d * d
                if qi > 0:
                    hi = _sqrt(qi)
                    rows.append([(cx - ho, cx - hi), (cx + hi, cx + ho)])
                else:
                    rows.append([(cx - ho, cx + ho)])
            self._cov_row(y, rows[0], rows[1], color, alpha)

    def poly(self, pts: Sequence[Tuple[float, float]], color, alpha: float = 1.0) -> None:
        """Çokgen (tek-çift kuralı), kenarları yumuşatılmış."""
        n = len(pts)
        if n < 3 or alpha <= 0.004:
            return
        edges = []
        ymn = 1e18
        ymx = -1e18
        xmn = 1e18
        xmx = -1e18
        for k in range(n):
            x0, y0 = pts[k]
            x1, y1 = pts[k + 1 - n]
            if x0 < xmn:
                xmn = x0
            if x0 > xmx:
                xmx = x0
            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
            if y0 < ymn:
                ymn = y0
            if y1 > ymx:
                ymx = y1
            edges.append((y0, y1, x0, (x1 - x0) / (y1 - y0)))
        if not edges or xmx < 0 or xmn > self.w or ymx < 0 or ymn > self.h:
            return
        edges.sort()
        ys = max(0, int(ymn))
        ye = min(self.h, int(ymx) + 1)
        active: list = []
        k = 0
        ne = len(edges)
        for y in range(ys, ye):
            ya = y + 0.25
            yb = y + 0.75
            while k < ne and edges[k][0] <= yb:
                active.append(edges[k])
                k += 1
            if active:
                active = [e for e in active if e[1] > ya]
            if not active:
                continue
            xa = sorted([e[2] + (ya - e[0]) * e[3] for e in active if e[0] <= ya < e[1]])
            xb = sorted([e[2] + (yb - e[0]) * e[3] for e in active if e[0] <= yb < e[1]])
            A = [(xa[i], xa[i + 1]) for i in range(0, len(xa) - 1, 2)]
            B = [(xb[i], xb[i + 1]) for i in range(0, len(xb) - 1, 2)]
            self._cov_row(y, A, B, color, alpha)

    def rect(self, x0: float, y0: float, x1: float, y1: float, color, alpha: float = 1.0) -> None:
        """Eksene hizalı dikdörtgen, ondalıklı kenarlar yumuşatılır."""
        if x1 <= x0 or y1 <= y0 or alpha <= 0.004:
            return
        a = max(0, int(y0))
        b = min(self.h, int(math.ceil(y1)))
        for y in range(a, b):
            cov = min(y + 1.0, y1) - max(float(y), y0)
            if cov > 0:
                self.aspan(x0, x1, y, color, alpha * min(1.0, cov))

    def rrect(self, x0: float, y0: float, x1: float, y1: float, rad: float, color, alpha: float = 1.0) -> None:
        """Köşeleri yuvarlatılmış dikdörtgen."""
        rad = max(0.0, min(rad, (x1 - x0) / 2, (y1 - y0) / 2))
        if rad < 0.5:
            self.rect(x0, y0, x1, y1, color, alpha)
            return
        a = max(0, int(y0))
        b = min(self.h, int(math.ceil(y1)))
        for y in range(a, b):
            rows = []
            for yy in (y + 0.25, y + 0.75):
                if yy < y0 or yy > y1:
                    rows.append([])
                    continue
                if yy < y0 + rad:
                    d = y0 + rad - yy
                elif yy > y1 - rad:
                    d = yy - (y1 - rad)
                else:
                    d = 0.0
                ins = rad - _sqrt(max(0.0, rad * rad - d * d)) if d > 0 else 0.0
                rows.append([(x0 + ins, x1 - ins)])
            self._cov_row(y, rows[0], rows[1], color, alpha)

    def line(self, x0: float, y0: float, x1: float, y1: float, width: float, color,
             alpha: float = 1.0, cap: bool = False) -> None:
        dx = x1 - x0
        dy = y1 - y0
        ln = _sqrt(dx * dx + dy * dy)
        hw = max(0.35, width * 0.5)
        if ln < 1e-6:
            self.circle(x0, y0, hw, color, alpha)
            return
        nx = -dy / ln * hw
        ny = dx / ln * hw
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)],
                  color, alpha)
        if cap and hw >= 1.0:
            self.circle(x0, y0, hw, color, alpha)
            self.circle(x1, y1, hw, color, alpha)

    def polyline(self, pts: Sequence[Tuple[float, float]], width: float, color, alpha: float = 1.0,
                 joints: bool = True) -> None:
        for k in range(len(pts) - 1):
            self.line(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], width, color, alpha)
        if joints and width >= 2.0:
            for k in range(1, len(pts) - 1):
                self.circle(pts[k][0], pts[k][1], width * 0.5, color, alpha)

    def thick_curve(self, pts: Sequence[Tuple[float, float]], widths: Sequence[float], color,
                    alpha: float = 1.0) -> None:
        """Kalınlığı nokta nokta değişen tek parça şerit (kuyruk, kanat, yosun)."""
        n = len(pts)
        if n < 2:
            return
        left = []
        right = []
        for k in range(n):
            xa, ya = pts[max(0, k - 1)]
            xb, yb = pts[min(n - 1, k + 1)]
            dx, dy = xb - xa, yb - ya
            ln = _sqrt(dx * dx + dy * dy) or 1.0
            hw = widths[k] * 0.5
            nx, ny = -dy / ln * hw, dx / ln * hw
            left.append((pts[k][0] + nx, pts[k][1] + ny))
            right.append((pts[k][0] - nx, pts[k][1] - ny))
        self.poly(left + right[::-1], color, alpha)

    def glow(self, cx: float, cy: float, r: float, color, alpha: float = 0.5, steps: int = 6) -> None:
        """Yumuşak ışıma: iç içe yarı saydam daireler."""
        if r <= 0.5 or alpha <= 0.004:
            return
        steps = max(2, steps)
        a = 1.0 - (1.0 - min(0.95, alpha)) ** (1.0 / steps)
        for k in range(steps):
            f = 1.0 - k / float(steps)
            self.circle(cx, cy, r * (f ** 1.35), color, a)

    def hband(self, y0: float, y1: float, color, alpha: float, soft: float = 0.0) -> None:
        """Tam genişlikte yatay bant; soft > 0 ise üst/alt kenar yumuşar."""
        a = max(0, int(y0 - soft))
        b = min(self.h, int(math.ceil(y1 + soft)))
        for y in range(a, b):
            yc = y + 0.5
            if soft > 0:
                if yc < y0:
                    k = 1.0 - (y0 - yc) / soft
                elif yc > y1:
                    k = 1.0 - (yc - y1) / soft
                else:
                    k = 1.0
                if k <= 0:
                    continue
            else:
                k = 1.0
            self.span(0, self.w, y, color, int(alpha * k * 255 + 0.5))

    # -- bütün kare işlemleri
    def map_all(self, table: bytes) -> None:
        self.buf = self.buf.translate(table)

    def map_rgb(self, tr: bytes, tg: bytes, tb: bytes) -> None:
        b = self.buf
        b[0::3] = b[0::3].translate(tr)
        b[1::3] = b[1::3].translate(tg)
        b[2::3] = b[2::3].translate(tb)

    def luminance(self) -> bytes:
        b = self.buf
        tr = curve_table("lr", lambda v: int(v * 0.299))
        tg = curve_table("lg", lambda v: int(v * 0.587))
        tb = curve_table("lb", lambda v: int(v * 0.114))
        return add_planes(bytes(b[0::3]).translate(tr), bytes(b[1::3]).translate(tg),
                          bytes(b[2::3]).translate(tb))

    def from_gray(self, gray: bytes, tr: bytes, tg: bytes, tb: bytes) -> None:
        b = self.buf
        b[0::3] = gray.translate(tr)
        b[1::3] = gray.translate(tg)
        b[2::3] = gray.translate(tb)

    def desaturate(self, amount: float) -> None:
        """amount 0..1: renkleri griye doğru çeker."""
        if amount <= 0.01:
            return
        y = self.luminance()
        a = round(min(1.0, amount), 2)
        keep = scale_table(1.0 - a)
        gtab = scale_table(a)
        b = self.buf
        yg = y.translate(gtab)
        for ch in range(3):
            b[ch::3] = add_planes(bytes(b[ch::3]).translate(keep), yg)

    def crossfade(self, other: "Canvas", a: float) -> None:
        """Bu kareyi `other` ile karıştırır: a = other ağırlığı."""
        a = max(0.0, min(1.0, a))
        if a <= 0.004:
            return
        if a >= 0.996:
            self.buf[:] = other.buf
            return
        ta = scale_table(1.0 - a)
        tb = scale_table(a)
        self.buf = bytearray(add_planes(self.buf.translate(ta), other.buf.translate(tb)))

    def vignette(self, strength: float = 0.5, levels: int = 6, rx: float = 0.62, ry: float = 0.62) -> None:
        """Köşeleri koyulaştırır: iç içe elipslerin dışını kademeli karartır."""
        w, h = self.w, self.h
        cx, cy = w / 2.0, h / 2.0
        f = (1.0 - strength) ** (1.0 / levels)
        tab = scale_table(f)
        for k in range(levels):
            s = 1.0 + k * 0.16
            ax = w * rx * s
            ay = h * ry * s
            for y in range(h):
                d = (y + 0.5 - cy) / ay
                q = 1 - d * d
                if q <= 0:
                    self.map_span(0, w, y, tab)
                    continue
                hw = ax * _sqrt(q)
                l = int(cx - hw)
                r = int(cx + hw)
                if l > 0:
                    self.map_span(0, l, y, tab)
                if r < w:
                    self.map_span(r, w, y, tab)

    def letterbox(self, frac: float = 0.12, color=(0, 0, 0)) -> None:
        bar = int(self.h * frac + 0.5)
        if bar <= 0:
            return
        n3 = self.w * 3
        row = bytes(color) * self.w
        for y in list(range(bar)) + list(range(self.h - bar, self.h)):
            self.buf[y * n3:(y + 1) * n3] = row

    def shift(self, dx: int, dy: int) -> None:
        """Kareyi kaydırır (kamera sarsıntısı); boşalan kenar en yakın satır/sütunla dolar."""
        if dx == 0 and dy == 0:
            return
        w, h = self.w, self.h
        n3 = w * 3
        src = bytes(self.buf)
        out = bytearray(len(src))
        for y in range(h):
            sy = min(h - 1, max(0, y - dy))
            row = src[sy * n3:(sy + 1) * n3]
            if dx > 0:
                row = row[0:3] * dx + row[:n3 - 3 * dx]
            elif dx < 0:
                row = row[-3 * dx:] + row[n3 - 3:] * (-dx)
            out[y * n3:(y + 1) * n3] = row
        self.buf = out

    def shift_row(self, y: int, dx: int) -> None:
        """Tek satırı yatayda döndürerek kaydırır (sıcak hava titreşimi)."""
        if dx == 0 or y < 0 or y >= self.h:
            return
        n3 = self.w * 3
        i = y * n3
        row = self.buf[i:i + n3]
        k = (dx % self.w) * 3
        self.buf[i:i + n3] = row[-k:] + row[:-k]

    def scaled(self, w2: int, h2: int) -> "Canvas":
        """En yakın komşu ölçekleme (piksel stili)."""
        w, h = self.w, self.h
        src = self.buf
        xm = [min(w - 1, (x * w) // w2) * 3 for x in range(w2)]
        out = bytearray(w2 * h2 * 3)
        n3 = w2 * 3
        last_sy = -1
        row = b""
        for y in range(h2):
            sy = min(h - 1, (y * h) // h2)
            if sy != last_sy:
                base = sy * w * 3
                row = b"".join([bytes(src[base + i:base + i + 3]) for i in xm])
                last_sy = sy
            out[y * n3:(y + 1) * n3] = row
        return Canvas(w2, h2, buf=out)

    def blit(self, other: "Canvas", x: int, y: int) -> None:
        """Başka tuvali (x, y) konumuna kopyalar (kırparak)."""
        for sy in range(other.h):
            ty = y + sy
            if ty < 0 or ty >= self.h:
                continue
            x0 = max(0, x)
            x1 = min(self.w, x + other.w)
            if x1 <= x0:
                return
            si = (sy * other.w + (x0 - x)) * 3
            ti = (ty * self.w + x0) * 3
            n = (x1 - x0) * 3
            self.buf[ti:ti + n] = other.buf[si:si + n]

    def grain(self, rng, count: int, amount: int = 40) -> None:
        """Rastgele açık/koyu benekler (film greni)."""
        w, h, b = self.w, self.h, self.buf
        for _ in range(count):
            x = rng.randrange(w)
            y = rng.randrange(h)
            d = rng.randint(-amount, amount)
            i = (y * w + x) * 3
            for c in (i, i + 1, i + 2):
                v = b[c] + d
                b[c] = 0 if v < 0 else (255 if v > 255 else v)
