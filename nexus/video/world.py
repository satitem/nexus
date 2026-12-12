"""nexus/video/world.py — çekim bağlamı, kamera, gökyüzü paletleri ve arka planlar (arazi).

Koordinatlar: dünya x 0..1 (genişlik), y 0..1 (yükseklik, aşağı doğru artar), boyutlar
min(genişlik, yükseklik) birimiyle. Tüm hareketler zamanın saf fonksiyonudur (kareler
birbirinden bağımsız ve belirlenimci üretilir).
"""

from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .canvas import Canvas, gradient, mix, shade, hsv

Color = Tuple[int, int, int]
TAU = math.pi * 2.0
_sin = math.sin
_cos = math.cos


def ease(u: float) -> float:
    u = 0.0 if u < 0 else (1.0 if u > 1 else u)
    return u * u * (3 - 2 * u)


def ease_out(u: float) -> float:
    u = 0.0 if u < 0 else (1.0 if u > 1 else u)
    return 1 - (1 - u) ** 3


def ease_back(u: float) -> float:
    u = 0.0 if u < 0 else (1.0 if u > 1 else u)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def frac(v: float) -> float:
    return v - math.floor(v)


def hash01(*vals) -> float:
    """Belirlenimci 0..1 sayı (Python'un tuzlu hash'i kullanılmaz)."""
    h = 2166136261
    for v in vals:
        h = ((h ^ (int(v) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 1274126177) & 0xFFFFFFFF
    return (h & 0xFFFFFF) / float(0x1000000)


def noise1(x: float, seed: int = 0) -> float:
    """Yumuşak 1B değer gürültüsü, -1..1."""
    i = math.floor(x)
    f = x - i
    a = hash01(i, seed) * 2 - 1
    b = hash01(i + 1, seed) * 2 - 1
    f = f * f * (3 - 2 * f)
    return a + (b - a) * f


# ---------------------------------------------------------------- kamera ve dönüşüm
class Cam:
    __slots__ = ("z", "pan", "cy", "shake")

    def __init__(self) -> None:
        self.z = 1.0
        self.pan = 0.0
        self.cy = 0.55
        self.shake = (0, 0)


class Xf:
    """Yerel (aktör) koordinatlarından piksele: konum, ölçek (piksel/birim), açı, yansıma."""

    __slots__ = ("cx", "cy", "k", "ca", "sa", "fx", "rot")

    def __init__(self, cx: float, cy: float, k: float, ang: float = 0.0, flip: int = 1) -> None:
        self.cx = cx
        self.cy = cy
        self.k = k
        self.ca = _cos(ang)
        self.sa = _sin(ang)
        self.fx = flip
        self.rot = abs(ang) > 0.02

    def p(self, x: float, y: float) -> Tuple[float, float]:
        x *= self.fx
        return (self.cx + (x * self.ca - y * self.sa) * self.k, self.cy + (x * self.sa + y * self.ca) * self.k)

    def pts(self, seq) -> List[Tuple[float, float]]:
        return [self.p(x, y) for x, y in seq]

    def r(self, v: float) -> float:
        return v * self.k


def x_circle(cv: Canvas, X: Xf, x: float, y: float, r: float, col, a: float = 1.0) -> None:
    px, py = X.p(x, y)
    cv.circle(px, py, r * X.k, col, a)


def x_ellipse(cv: Canvas, X: Xf, x: float, y: float, rx: float, ry: float, col, a: float = 1.0,
              ang: float = 0.0) -> None:
    if not X.rot and abs(ang) < 0.02:
        px, py = X.p(x, y)
        cv.ellipse(px, py, rx * X.k, ry * X.k, col, a)
        return
    n = 22
    ca, sa = _cos(ang), _sin(ang)
    pts = []
    for i in range(n):
        t = TAU * i / n
        ex, ey = rx * _cos(t), ry * _sin(t)
        pts.append(X.p(x + ex * ca - ey * sa, y + ex * sa + ey * ca))
    cv.poly(pts, col, a)


def x_poly(cv: Canvas, X: Xf, pts, col, a: float = 1.0) -> None:
    cv.poly(X.pts(pts), col, a)


def x_line(cv: Canvas, X: Xf, x0, y0, x1, y1, w, col, a: float = 1.0, cap: bool = True) -> None:
    p0 = X.p(x0, y0)
    p1 = X.p(x1, y1)
    cv.line(p0[0], p0[1], p1[0], p1[1], max(0.8, w * X.k), col, a, cap)


def x_rect(cv: Canvas, X: Xf, x0, y0, x1, y1, col, a: float = 1.0) -> None:
    if not X.rot:
        p0 = X.p(x0, y0)
        p1 = X.p(x1, y1)
        cv.rect(min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1]), col, a)
    else:
        cv.poly(X.pts([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), col, a)


def x_rrect(cv: Canvas, X: Xf, x0, y0, x1, y1, rad, col, a: float = 1.0) -> None:
    if not X.rot:
        p0 = X.p(x0, y0)
        p1 = X.p(x1, y1)
        cv.rrect(min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1]), rad * X.k, col, a)
    else:
        pts = []
        for cx, cy, a0 in ((x1 - rad, y0 + rad, -90), (x1 - rad, y1 - rad, 0), (x0 + rad, y1 - rad, 90),
                           (x0 + rad, y0 + rad, 180)):
            for k in range(5):
                t = math.radians(a0 + k * 22.5)
                pts.append((cx + rad * _cos(t), cy + rad * _sin(t)))
        cv.poly(X.pts(pts), col, a)


# ---------------------------------------------------------------- gökyüzü paletleri
SKY_STOPS = {
    "day": [(0.0, (48, 116, 208)), (0.55, (108, 168, 234)), (1.0, (198, 224, 246))],
    "sunrise_a": [(0.0, (22, 26, 66)), (0.45, (84, 62, 124)), (0.8, (222, 124, 112)), (1.0, (255, 178, 112))],
    "sunrise_b": [(0.0, (62, 112, 192)), (0.45, (150, 162, 212)), (0.8, (250, 192, 152)), (1.0, (255, 218, 164))],
    "sunset_a": [(0.0, (42, 42, 112)), (0.42, (150, 72, 132)), (0.78, (250, 122, 80)), (1.0, (255, 198, 102))],
    "sunset_b": [(0.0, (18, 16, 52)), (0.42, (84, 36, 94)), (0.78, (204, 72, 72)), (1.0, (242, 134, 72))],
    "night": [(0.0, (4, 7, 22)), (0.6, (12, 22, 56)), (1.0, (32, 46, 92))],
    "space": [(0.0, (4, 3, 14)), (0.6, (10, 6, 26)), (1.0, (18, 9, 36))],
    "underwater": [(0.0, (58, 178, 210)), (0.35, (22, 112, 166)), (1.0, (6, 34, 74))],
    "synthwave": [(0.0, (14, 4, 40)), (0.5, (64, 16, 98)), (0.86, (214, 56, 140)), (1.0, (255, 122, 150))],
    "studio": [(0.0, (58, 64, 90)), (1.0, (16, 18, 28))],
}

AMBIENT = {
    "day": ((255, 255, 255), 0.0, 1.0),
    "sunrise": ((255, 172, 132), 0.30, 0.78),
    "sunset": ((255, 140, 92), 0.34, 0.66),
    "night": ((60, 82, 150), 0.48, 0.34),
    "space": ((90, 80, 150), 0.3, 0.6),
    "underwater": ((40, 140, 180), 0.45, 0.75),
    "synthwave": ((200, 60, 160), 0.45, 0.5),
    "studio": ((255, 255, 255), 0.0, 0.95),
}

HORIZON = {"sea": 0.6, "desert": 0.6, "snow": 0.6, "city": 0.62, "forest": 0.6, "mountains": 0.62,
           "meadow": 0.62, "volcano": 0.66}
STAGE = {"sea": 0.82, "desert": 0.86, "snow": 0.86, "city": 0.88, "forest": 0.88, "mountains": 0.9,
         "meadow": 0.86, None: 0.86, "volcano": 0.9}


class Ctx:
    """Bir çekimin o anki çizim bağlamı."""

    def __init__(self, w: int, h: int, seed: int, sky: str, terrain: Optional[str], style: str = "") -> None:
        self.w = w
        self.h = h
        self.s = float(min(w, h))
        self.seed = seed
        self.sky = sky
        self.terrain = terrain
        self.style = style
        self.neon = style == "neon"
        self.t = 0.0
        self.u = 0.0
        self.dur = 4.0
        self.speed = 1.0
        self.frame = 0
        self.cam = Cam()
        self.wind = 0.0
        self.overcast = 0.0
        self.horizon = HORIZON.get(terrain or "", 1.0)
        if sky in ("space", "underwater", "synthwave", "studio"):
            self.horizon = {"synthwave": 0.6, "studio": 0.78}.get(sky, 1.0)
        self.stage = STAGE.get(terrain, 0.86)
        if sky == "studio":
            self.stage = 0.8
        elif sky == "underwater":
            self.stage = 0.9
        self.sun = None                 # (x, y, r) dünya koordinatı, varsa
        self.flash = 0.0
        self.has_moon_actor = False
        self.has_sun_actor = False
        self.night = sky in ("night", "space", "synthwave")
        self.water_fn: Optional[Callable[[float, float], float]] = None
        self.stops: list = []
        self.ambient = (255, 255, 255)
        self.amb_amt = 0.0
        self.light = 1.0
        self.update(0.0, 4.0)

    # zaman
    def update(self, t: float, dur: float) -> None:
        self.t = t
        self.dur = max(0.05, dur)
        self.u = max(0.0, min(1.0, t / self.dur))
        sky = self.sky
        u = self.u
        if sky == "sunrise":
            k = 0.15 + 0.7 * ease(u)
            self.stops = [(a[0], mix(a[1], b[1], k)) for a, b in zip(SKY_STOPS["sunrise_a"], SKY_STOPS["sunrise_b"])]
            amb, amt, lt = AMBIENT["sunrise"]
            self.ambient, self.amb_amt, self.light = amb, amt * (1 - 0.5 * k), lt + 0.2 * k
        elif sky == "sunset":
            k = 0.1 + 0.75 * ease(u)
            self.stops = [(a[0], mix(a[1], b[1], k)) for a, b in zip(SKY_STOPS["sunset_a"], SKY_STOPS["sunset_b"])]
            amb, amt, lt = AMBIENT["sunset"]
            self.ambient, self.amb_amt, self.light = amb, amt, lt - 0.18 * k
        else:
            key = sky if sky in SKY_STOPS else "day"
            self.stops = SKY_STOPS[key]
            amb, amt, lt = AMBIENT.get(key, AMBIENT["day"])
            self.ambient, self.amb_amt, self.light = amb, amt, lt
        if self.overcast > 0:
            g = self.overcast
            self.stops = [(p, mix(c, shade((150, 156, 166), self.light + 0.15), g * 0.75)) for p, c in self.stops]
            self.light *= 1 - 0.3 * g

    # dünya -> piksel
    def X(self, x: float, d: float = 1.0) -> float:
        return (0.5 + (x - 0.5 - self.cam.pan * d) * self.cam.z) * self.w

    def Y(self, y: float) -> float:
        return (self.cam.cy + (y - self.cam.cy) * self.cam.z) * self.h

    def S(self, v: float) -> float:
        return v * self.s * self.cam.z

    def lit(self, c: Sequence[int], extra: float = 1.0) -> Color:
        """Arazi rengini gökyüzü ışığına göre tonlar."""
        c2 = mix(c, self.ambient, self.amb_amt) if self.amb_amt > 0 else (c[0], c[1], c[2])
        return shade(c2, min(1.25, self.light * extra))

    def sky_color(self, y_world: float) -> Color:
        hz = self.horizon if self.horizon < 1.0 else 1.0
        return gradient(self.stops, max(0.0, min(1.0, y_world / max(0.05, hz))))

    def water_y(self, x: float) -> float:
        if self.water_fn is not None:
            return self.water_fn(x, self.t)
        return self.stage


class Element:
    """Çizilebilir katman. z sırası: 0 gök, 1 gök efekti, 2 uzak, 3 orta, 4 su/yer, 6 aktör,
    7 yakın efekt, 8 yazı, 9 kaplama."""

    z = 5.0
    static = False

    def draw(self, cv: Canvas, c: Ctx) -> None:  # pragma: no cover - soyut
        raise NotImplementedError


# ---------------------------------------------------------------- gökyüzü
class Sky(Element):
    z = 0.0

    def __init__(self, c: Ctx, sun: bool = True, moon: bool = True, stars: bool = True) -> None:
        rng = random.Random(c.seed * 7 + 1)
        self.want_sun = sun
        self.want_moon = moon
        n = int(c.w * c.h / 520) + 30
        self.stars = [(rng.random(), rng.random() ** 1.3, rng.random(), rng.random() * TAU, 0.5 + rng.random() * 3.0)
                      for _ in range(n)]
        self.want_stars = stars

    def draw(self, cv: Canvas, c: Ctx) -> None:
        sky = c.sky
        if sky == "space":
            cv.vgradient(c.stops)
            return
        if sky in ("underwater", "studio"):
            cv.vgradient(c.stops)
            if sky == "studio":
                cv.glow(c.w * 0.5, c.h * 0.42, c.s * 0.75, (120, 130, 170), 0.25, steps=7)
            return
        hz = c.Y(c.horizon) if c.horizon < 1.0 else c.h
        cv.vgradient(c.stops, 0, max(4.0, hz))
        if hz < c.h:
            cv.vgradient([(0, c.stops[-1][1]), (1, c.stops[-1][1])], hz, c.h)
        night_k = 0.0
        if sky == "night":
            night_k = 1.0
        elif sky == "sunset":
            night_k = max(0.0, (c.u - 0.45) / 0.55) * 0.8
        elif sky == "sunrise":
            night_k = max(0.0, 0.7 - c.u * 1.4)
        elif sky == "synthwave":
            night_k = 0.7
        night_k *= 1 - c.overcast
        if self.want_stars and night_k > 0.02:
            t = c.t
            for x, y, b, ph, f in self.stars:
                yy = y * c.horizon * 0.95
                tw = 0.55 + 0.45 * _sin(t * f + ph)
                a = night_k * (0.25 + 0.75 * b) * tw
                px, py = c.X(x, 0.05), c.Y(yy)
                if b > 0.93:
                    col = (255, 248, 230)
                    cv.circle(px, py, 1.2, col, a)
                    cv.glow(px, py, 4.0, col, a * 0.35, steps=2)
                else:
                    cv.pixel(int(px), int(py), (225, 232, 255), a)
        # güneş / ay
        if sky in ("sunrise", "sunset") and self.want_sun and not c.has_sun_actor:
            if sky == "sunrise":
                sy = c.horizon + 0.06 - 0.36 * ease_out(c.u * 0.95 + 0.05)
            else:
                sy = c.horizon - 0.30 + 0.33 * ease(c.u)
            sx = 0.5 + (0.05 if sky == "sunrise" else -0.04)
            r = 0.085
            c.sun = (sx, sy, r)
            draw_sun(cv, c, c.X(sx, 0.1), c.Y(sy), c.S(r), warm=True)
        elif sky == "day" and self.want_sun and not c.has_sun_actor and c.overcast < 0.4:
            c.sun = (0.82, 0.16, 0.06)
            draw_sun(cv, c, c.X(0.82, 0.1), c.Y(0.16), c.S(0.06), warm=False)
        elif sky == "night" and self.want_moon and not c.has_moon_actor and c.overcast < 0.6:
            draw_moon(cv, c, c.X(0.8, 0.1), c.Y(0.2), c.S(0.065))
            c.sun = (0.8, 0.2, 0.05)


def draw_sun(cv: Canvas, c: Ctx, x: float, y: float, r: float, warm: bool = True) -> None:
    if warm:
        core, halo = (255, 236, 170), (255, 150, 70)
    else:
        core, halo = (255, 250, 220), (255, 230, 150)
    cv.glow(x, y, r * 4.2, halo, 0.42, steps=7)
    cv.glow(x, y, r * 1.9, core, 0.5, steps=4)
    cv.circle(x, y, r, core)
    cv.circle(x - r * 0.15, y - r * 0.15, r * 0.7, shade(core, 1.12), 0.5)


def draw_moon(cv: Canvas, c: Ctx, x: float, y: float, r: float, phase: float = 0.42) -> None:
    cv.glow(x, y, r * 3.6, (150, 170, 230), 0.22, steps=6)
    cv.circle(x, y, r, (236, 236, 222))
    for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.3, 0.16), (0.05, -0.45, 0.1), (-0.1, 0.35, 0.12)):
        cv.circle(x + dx * r, y + dy * r, rr * r, (205, 205, 192), 0.8)
    if phase > 0:
        bg = c.sky_color((y / c.h))
        cv.circle(x + r * (1.25 - phase * 1.2), y - r * 0.2, r * 0.96, bg, 0.96)


# ---------------------------------------------------------------- yardımcı profiller
def ridge(rng: random.Random, n: int, base: float, amp: float, rough: float = 0.55) -> List[Tuple[float, float]]:
    """Orta nokta yer değiştirmeli dağ sırtı (dünya koordinatı)."""
    size = 1
    while size < n:
        size *= 2
    hs = [0.0] * (size + 1)
    hs[0] = rng.uniform(-1, 1) * 0.4
    hs[size] = rng.uniform(-1, 1) * 0.4
    step = size
    a = 1.0
    while step > 1:
        half = step // 2
        for i in range(half, size, step):
            hs[i] = (hs[i - half] + hs[i + half]) / 2 + rng.uniform(-a, a)
        a *= rough
        step = half
    lo, hi = min(hs), max(hs)
    span = (hi - lo) or 1.0
    pts = []
    for i in range(size + 1):
        x = -0.25 + 1.5 * i / size
        v = (hs[i] - lo) / span
        pts.append((x, base - amp * v))
    return pts


def hills(rng: random.Random, n: int, base: float, amp: float, waves: int = 3) -> List[Tuple[float, float]]:
    """Yumuşak tepeler: rastgele fazlı sinüslerin toplamı."""
    comps = [(rng.uniform(0.7, 1.6) * (k + 1), rng.random() * TAU, 1.0 / (k + 1)) for k in range(waves)]
    tot = sum(c[2] for c in comps)
    pts = []
    for i in range(n + 1):
        x = -0.25 + 1.5 * i / n
        v = sum(a * _sin(x * f * 3.0 + p) for f, p, a in comps) / tot
        pts.append((x, base - amp * (0.5 + 0.5 * v)))
    return pts


def layer_poly(c: Ctx, pts, depth: float, bottom: Optional[float] = None) -> List[Tuple[float, float]]:
    out = [(c.X(x, depth), c.Y(y)) for x, y in pts]
    b = c.h + 2 if bottom is None else bottom
    out.append((out[-1][0], b))
    out.append((out[0][0], b))
    return out


def y_on(pts, x: float) -> float:
    """Profil üzerinde x'teki y (doğrusal ara değer)."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * ((x - x0) / (x1 - x0) if x1 > x0 else 0)
    return pts[-1][1] if x > pts[-1][0] else pts[0][1]


# ---------------------------------------------------------------- araziler
class Ground(Element):
    """Sahne zemini (aktörlerin bastığı bant) — stüdyo ve sade sahneler için."""

    z = 4.0
    static = True

    def __init__(self, c: Ctx, color=(40, 44, 62)) -> None:
        self.color = color

    def draw(self, cv: Canvas, c: Ctx) -> None:
        y = c.Y(c.horizon)
        col = self.color
        cv.vgradient([(0, shade(col, 1.25)), (1, shade(col, 0.55))], y, c.h)
        cv.rect(0, y - 0.5, c.w, y + 1.0, shade(col, 1.6), 0.5)


class Mountains(Element):
    z = 2.0

    def __init__(self, c: Ctx, snow: bool = True, layers: int = 3) -> None:
        rng = random.Random(c.seed * 13 + 5)
        hz = c.horizon
        self.layers = []
        for k in range(layers):
            depth = 0.25 + 0.3 * k
            base = hz + 0.02 + 0.07 * k
            amp = 0.34 - 0.07 * k
            pts = ridge(rng, 48, base, amp, rough=0.58)
            self.layers.append((depth, pts, k))
        self.snow = snow

    def draw(self, cv: Canvas, c: Ctx) -> None:
        far = c.sky_color(c.horizon * 0.98)
        n = len(self.layers)
        for depth, pts, k in self.layers:
            base = [(96, 112, 140), (70, 86, 104), (52, 66, 70)][min(k, 2)]
            col = c.lit(base)
            col = mix(col, far, 0.55 - 0.18 * k)
            cv.poly(layer_poly(c, pts, depth), col)
            if self.snow and k < n - 1:
                top = min(p[1] for p in pts)
                line = top + 0.06 + 0.02 * k
                snow = []
                for x, y in pts:
                    snow.append((x, min(y, line)))
                back = []
                for i in range(len(pts) - 1, -1, -1):
                    x, y = pts[i]
                    if y >= line:
                        # kar çizgisinin altında: şerit kalınlığı sıfır (vadide beyaz çizgi oluşmasın)
                        back.append((x, line))
                        continue
                    jag = 0.012 * _sin(x * 90 + k)
                    back.append((x, max(y, min(y + 0.03, line + jag))))
                poly = [(c.X(x, depth), c.Y(y)) for x, y in snow + back]
                cv.poly(poly, mix(c.lit((236, 240, 248), 1.1), far, 0.3 - 0.1 * k), 0.95)
            # sis bandı
            yb = c.Y(min(p[1] for p in pts) + 0.12)
            cv.hband(yb, yb + c.h * 0.05, far, 0.12, soft=c.h * 0.04)
        # ön plan vadi
        gy = c.Y(c.stage - 0.04)
        cv.vgradient([(0, c.lit((70, 104, 60))), (1, c.lit((38, 62, 36)))], gy, c.h)


class Meadow(Element):
    z = 3.0

    def __init__(self, c: Ctx, flowers: bool = True, autumn: bool = False) -> None:
        rng = random.Random(c.seed * 17 + 3)
        hz = c.horizon
        self.far = hills(rng, 40, hz + 0.03, 0.09)
        self.mid = hills(rng, 40, hz + 0.1, 0.08)
        self.near = hills(rng, 40, c.stage + 0.02, 0.05)
        self.flowers = []
        if flowers:
            for _ in range(int(c.w * 0.25)):
                x = rng.random() * 1.2 - 0.1
                self.flowers.append((x, rng.random(), rng.choice([(250, 90, 110), (255, 220, 80), (250, 250, 250),
                                                                   (190, 120, 240), (255, 150, 60)])))
        self.blades = [(rng.random() * 1.1 - 0.05, rng.uniform(0.03, 0.07), rng.random() * TAU,
                        rng.uniform(0.75, 1.15)) for _ in range(int(c.w * 0.3))]
        self.autumn = autumn

    def draw(self, cv: Canvas, c: Ctx) -> None:
        far = c.sky_color(c.horizon * 0.98)
        g1, g2, g3 = (118, 170, 96), (84, 150, 70), (62, 128, 52)
        if self.autumn:
            g1, g2, g3 = (190, 150, 80), (170, 120, 60), (140, 100, 50)
        cv.poly(layer_poly(c, self.far, 0.3), mix(c.lit(g1), far, 0.45))
        cv.poly(layer_poly(c, self.mid, 0.55), mix(c.lit(g2), far, 0.18))
        cv.poly(layer_poly(c, self.near, 0.85), c.lit(g3))
        gy = c.Y(c.stage + 0.02)
        cv.vgradient([(0, c.lit(g3)), (1, c.lit(shade(g3, 0.7)))], gy, c.h)
        for x, v, col in self.flowers:
            y = y_on(self.mid, x) + v * (c.stage - y_on(self.mid, x) + 0.1)
            px, py = c.X(x, 0.7), c.Y(y)
            cv.circle(px, py, max(0.8, c.S(0.006)), c.lit(col), 0.9)
        sway = 0.25 + c.wind * 1.2
        col = c.lit(shade(g3, 1.15))
        for x, hgt, ph, k in self.blades:
            bx = c.X(x, 1.0)
            by = c.h + 1
            hh = c.S(hgt * k)
            tip = bx + _sin(c.t * 2.2 + ph + x * 6) * hh * 0.35 * sway + hh * 0.15 * c.wind
            w = max(1.2, c.S(0.006))
            cv.poly([(bx - w, by), (bx + w, by), (tip, by - hh)], col, 0.9)


class Forest(Element):
    z = 3.0

    def __init__(self, c: Ctx, snow: bool = False) -> None:
        rng = random.Random(c.seed * 19 + 11)
        self.rows = []
        for k in range(4):
            depth = 0.25 + 0.25 * k
            base = c.horizon + 0.02 + 0.075 * k
            trees = []
            n = 14 - 2 * k
            for i in range(n):
                x = -0.15 + 1.3 * (i + rng.random() * 0.8) / n
                hgt = (0.16 + 0.07 * k) * rng.uniform(0.75, 1.25)
                trees.append((x, base + rng.uniform(-0.015, 0.015), hgt, rng.random() < 0.7, rng.random() * TAU))
            self.rows.append((depth, base, trees, k))
        self.snow = snow
        self.rays = [(rng.uniform(0.1, 0.9), rng.uniform(0.03, 0.07)) for _ in range(4)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        far = c.sky_color(c.horizon * 0.95)
        greens = [(70, 110, 96), (52, 92, 70), (36, 74, 50), (24, 56, 36)]
        for depth, base, trees, k in self.rows:
            col = mix(c.lit(greens[k]), far, 0.55 - 0.17 * k)
            gy = c.Y(base + 0.01)
            cv.rect(0, gy, c.w, c.h, col)
            sway = (0.004 + c.wind * 0.02) * (k + 1) / 4.0
            for x, y, hgt, pine, ph in trees:
                dx = _sin(c.t * 1.3 + ph) * sway
                if pine:
                    draw_pine(cv, c, x, y, hgt, col, depth, dx, snow=self.snow)
                else:
                    draw_round_tree(cv, c, x, y, hgt, col, depth, dx)
        if c.light > 0.5 and c.sky != "night":
            for x, w in self.rays:
                x0 = c.X(x - 0.12, 0.6)
                pts = [(x0, -2), (x0 + c.w * w, -2), (x0 + c.w * (w + 0.18), c.h), (x0 + c.w * 0.16, c.h)]
                cv.poly(pts, (255, 248, 210), 0.07)
        gy = c.Y(c.stage)
        cv.vgradient([(0, c.lit((40, 70, 38))), (1, c.lit((26, 46, 26)))], gy, c.h)


def draw_pine(cv: Canvas, c: Ctx, x: float, y: float, hgt: float, col, depth: float, dx: float = 0.0,
              snow: bool = False) -> None:
    px = c.X(x, depth)
    py = c.Y(y)
    H = c.S(hgt)
    W = H * 0.42
    tc = shade(col, 0.7)
    cv.rect(px - W * 0.07, py - H * 0.18, px + W * 0.07, py + 1, tc)
    for i in range(3):
        f0 = 0.12 + 0.28 * i
        yb = py - H * f0
        yt = yb - H * 0.5
        ww = W * (1.0 - 0.25 * i)
        tip = px + dx * c.w * (0.5 + i * 0.5)
        cv.poly([(px - ww / 2, yb), (px + ww / 2, yb), (tip, yt)], shade(col, 1.0 + 0.06 * i))
        if snow:
            cv.poly([(tip - ww * 0.16, yt + H * 0.15), (tip + ww * 0.16, yt + H * 0.15), (tip, yt)],
                    c.lit((240, 244, 250)), 0.95)


def draw_round_tree(cv: Canvas, c: Ctx, x: float, y: float, hgt: float, col, depth: float, dx: float = 0.0) -> None:
    px = c.X(x, depth)
    py = c.Y(y)
    H = c.S(hgt)
    cv.rect(px - H * 0.04, py - H * 0.45, px + H * 0.04, py + 1, shade(col, 0.6))
    ox = dx * c.w
    for fx, fy, fr, f in ((0, -0.62, 0.26, 1.0), (-0.17, -0.5, 0.2, 0.92), (0.17, -0.5, 0.2, 0.95),
                          (0.0, -0.8, 0.18, 1.08)):
        cv.circle(px + fx * H + ox * (1 - fy), py + fy * H, fr * H, shade(col, f))


class SnowLand(Element):
    z = 3.0

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 23 + 2)
        self.ridge = ridge(rng, 32, c.horizon + 0.02, 0.2, 0.5)
        self.h1 = hills(rng, 36, c.horizon + 0.08, 0.07)
        self.h2 = hills(rng, 36, c.stage + 0.0, 0.06)
        self.pines = [(rng.uniform(-0.05, 1.05), rng.uniform(0.0, 1.0), rng.uniform(0.12, 0.2)) for _ in range(9)]
        self.pines.sort(key=lambda p: p[1])

    def draw(self, cv: Canvas, c: Ctx) -> None:
        far = c.sky_color(c.horizon * 0.95)
        cv.poly(layer_poly(c, self.ridge, 0.3), mix(c.lit((200, 212, 232)), far, 0.35))
        cv.poly(layer_poly(c, self.h1, 0.55), c.lit((226, 234, 246)))
        for x, v, hgt in self.pines:
            y = y_on(self.h1, x) + 0.01 + v * 0.06
            draw_pine(cv, c, x, y, hgt * 0.8, c.lit((40, 80, 64)), 0.7, _sin(c.t + x * 9) * 0.002, snow=True)
        cv.poly(layer_poly(c, self.h2, 0.9), c.lit((240, 245, 252)))
        # mavi gölgeler
        sh = [(x, y + 0.03) for x, y in self.h2]
        cv.poly(layer_poly(c, sh, 0.9), c.lit((200, 214, 238)), 0.5)


class Desert(Element):
    z = 3.0

    def __init__(self, c: Ctx, camels: bool = False) -> None:
        rng = random.Random(c.seed * 29 + 7)
        self.d1 = hills(rng, 40, c.horizon + 0.04, 0.08, 2)
        self.d2 = hills(rng, 40, c.horizon + 0.14, 0.1, 2)
        self.d3 = hills(rng, 40, c.stage + 0.02, 0.08, 2)
        self.cacti = [(rng.uniform(0.05, 0.95), rng.uniform(0.07, 0.12)) for _ in range(3)]
        self.camels = camels
        self.ph = rng.random() * TAU

    def draw(self, cv: Canvas, c: Ctx) -> None:
        far = c.sky_color(c.horizon * 0.98)
        # sıcak hava titreşimi: ufuk bandını satır satır kaydır
        hz = int(c.Y(c.horizon))
        if c.sky in ("day", "sunrise", "sunset", None):
            for y in range(max(0, hz - int(c.h * 0.08)), min(c.h, hz + 2)):
                cv.shift_row(y, int(round(_sin(y * 0.9 + c.t * 9.0) * 1.2)))
        cv.poly(layer_poly(c, self.d1, 0.3), mix(c.lit((226, 180, 120)), far, 0.4))
        cv.poly(layer_poly(c, self.d2, 0.55), c.lit((214, 160, 98)))
        sh = [(x - 0.03, y + 0.02) for x, y in self.d2]
        cv.poly(layer_poly(c, sh, 0.55), c.lit((186, 128, 78)), 0.45)
        if self.camels:
            for i in range(3):
                x = frac(0.15 * i + c.t * 0.025 * c.speed) * 1.4 - 0.2
                draw_camel(cv, c, x, y_on(self.d2, x) + 0.005, 0.07, shade(c.lit((90, 60, 40)), 0.6))
        cv.poly(layer_poly(c, self.d3, 0.9), c.lit((236, 186, 120)))
        sh = [(x + 0.04, y + 0.03) for x, y in self.d3]
        cv.poly(layer_poly(c, sh, 0.9), c.lit((204, 150, 96)), 0.4)
        for x, hgt in self.cacti:
            y = y_on(self.d3, x) + 0.02
            draw_cactus(cv, c, x, y, hgt, c.lit((62, 124, 70)))


def draw_cactus(cv: Canvas, c: Ctx, x: float, y: float, hgt: float, col) -> None:
    px, py, H = c.X(x, 0.9), c.Y(y), c.S(hgt)
    w = H * 0.14
    cv.rrect(px - w, py - H, px + w, py + 2, w, col)
    cv.rrect(px - w * 3.2, py - H * 0.7, px - w * 1.6, py - H * 0.3, w * 0.8, col)
    cv.rect(px - w * 3.0, py - H * 0.42, px - w * 0.5, py - H * 0.3, col)
    cv.rrect(px + w * 1.6, py - H * 0.85, px + w * 3.0, py - H * 0.45, w * 0.7, col)
    cv.rect(px + w * 0.5, py - H * 0.56, px + w * 2.8, py - H * 0.45, col)


def draw_camel(cv: Canvas, c: Ctx, x: float, y: float, size: float, col) -> None:
    X = Xf(c.X(x, 0.55), c.Y(y), c.S(size))
    x_ellipse(cv, X, 0, -0.62, 0.5, 0.2, col)
    x_circle(cv, X, -0.08, -0.78, 0.17, col)
    x_poly(cv, X, [(0.38, -0.62), (0.5, -0.66), (0.62, -1.05), (0.5, -1.08)], col)
    x_ellipse(cv, X, 0.62, -1.06, 0.13, 0.07, col)
    for lx in (-0.35, -0.22, 0.2, 0.32):
        x_line(cv, X, lx, -0.55, lx + 0.02 * _sin(c.t * 5 + lx * 8), 0.0, 0.06, col)


class Sea(Element):
    z = 4.0

    def __init__(self, c: Ctx, stormy: bool = False) -> None:
        rng = random.Random(c.seed * 31 + 9)
        self.layers = []
        nl = 6
        for k in range(nl):
            f = k / float(nl - 1)
            y = c.horizon + (0.0 + 0.42 * f ** 1.4)
            amp = (0.004 + 0.022 * f) * (2.2 if stormy else 1.0)
            self.layers.append((y, amp, rng.uniform(9, 14) / (1 + f * 1.2), rng.random() * TAU,
                                rng.uniform(0.6, 1.1) * (1 + f), f))
        self.glints = [(rng.random(), rng.random(), rng.random() * TAU) for _ in range(int(c.w * 0.18))]
        self.stormy = stormy
        hz = c.horizon
        layers = self.layers

        def water(x: float, t: float, _l=layers) -> float:
            y, amp, fr, ph, sp, f = _l[-3]
            return y + amp * _sin(x * fr * 1.0 + t * sp * 1.6 + ph) + amp * 0.5 * _sin(x * fr * 2.3 - t * sp + ph)
        self.water = water
        c.water_fn = water
        self.hz = hz

    def wave_y(self, layer, x: float, t: float) -> float:
        y, amp, fr, ph, sp, f = layer
        return y + amp * _sin(x * fr + t * sp * 1.6 + ph) + amp * 0.5 * _sin(x * fr * 2.3 - t * sp + ph)

    def draw(self, cv: Canvas, c: Ctx) -> None:
        c.water_fn = self.water
        sky_h = c.sky_color(c.horizon * 0.99)
        deep = (16, 52, 96) if not self.stormy else (40, 56, 70)
        top = mix(sky_h, (60, 120, 170), 0.45)
        hy = c.Y(c.horizon)
        cv.vgradient([(0, c.lit(top, 0.95)), (1, c.lit(deep))], hy, c.h)
        t = c.t * c.speed
        n = len(self.layers)
        for i, layer in enumerate(self.layers):
            f = layer[5]
            col = c.lit(mix(top, deep, 0.15 + 0.7 * f))
            pts = []
            steps = 28 + int(f * 12)
            for k in range(steps + 1):
                x = -0.1 + 1.2 * k / steps
                pts.append((c.X(x, 0.3 + 0.7 * f), c.Y(self.wave_y(layer, x, t))))
            pts.append((pts[-1][0], c.h + 2))
            pts.append((pts[0][0], c.h + 2))
            cv.poly(pts, col)
            # dalga tepesi parıltısı
            if f > 0.2:
                crest = mix(col, (235, 245, 255), 0.35 if not c.night else 0.15)
                for k in range(0, steps, 2):
                    x0, y0 = pts[k]
                    x1, y1 = pts[k + 1]
                    if y1 < y0 - 0.2:
                        cv.line(x0, y0 + 0.6, x1, y1 + 0.6, max(1.0, c.S(0.004)), crest, 0.45)
        # güneş/ay yansıması
        if c.sun is not None:
            sx, sy, sr = c.sun
            if sy < c.horizon + 0.03:
                warm = c.sky in ("sunset", "sunrise")
                col = (255, 214, 140) if warm else (235, 240, 255)
                base = c.X(sx, 0.1)
                y0 = c.Y(c.horizon)
                rows = int((c.h - y0) / max(1.0, c.S(0.012)))
                for k in range(rows):
                    yy = y0 + (k + 0.5) * (c.h - y0) / max(1, rows)
                    spread = c.S(sr) * (0.8 + 2.2 * (yy - y0) / max(1.0, c.h - y0))
                    w = spread * (0.35 + 0.65 * abs(_sin(k * 1.7 + c.t * 3.1)))
                    off = _sin(k * 2.3 + c.t * 2.0) * spread * 0.3
                    a = (0.55 if warm else 0.35) * (1 - 0.6 * (yy - y0) / max(1.0, c.h - y0))
                    cv.rect(base - w / 2 + off, yy, base + w / 2 + off, yy + max(1.0, c.S(0.006)), col, a)
        # parıltılar
        gl = (255, 255, 255) if not c.night else (200, 210, 255)
        for x, v, ph in self.glints:
            a = max(0.0, _sin(c.t * 3.0 + ph)) ** 6
            if a > 0.05:
                yy = c.horizon + 0.03 + v * (1.0 - c.horizon)
                cv.pixel(int(c.X(x)), int(c.Y(yy)), gl, a * 0.8)


class City(Element):
    z = 2.5

    def __init__(self, c: Ctx, night: bool, road: bool = True) -> None:
        rng = random.Random(c.seed * 37 + 4)
        self.layers = []
        for k in range(3):
            depth = 0.3 + 0.3 * k
            base = c.horizon + 0.1 + 0.06 * k
            x = -0.3
            blds = []
            while x < 1.3:
                bw = rng.uniform(0.05, 0.1) * (1 + 0.15 * k)
                bh = rng.uniform(0.12, 0.3) + 0.06 * (2 - k) + (0.12 if rng.random() < 0.15 else 0)
                roof = rng.choice(["flat", "flat", "flat", "spire", "step", "dome"])
                wins = []
                cols = max(2, int(bw * 70))
                rows = max(3, int(bh * 55))
                for i in range(cols):
                    for j in range(rows):
                        if rng.random() < (0.45 if night else 0.9):
                            wins.append((i, j, rng.random()))
                blds.append((x, bw, bh, roof, cols, rows, wins, rng.random()))
                x += bw + rng.uniform(0.0, 0.015)
            self.layers.append((depth, base, blds, k))
        self.night = night
        self.road = road

    def draw(self, cv: Canvas, c: Ctx) -> None:
        far = c.sky_color(c.horizon * 0.95)
        night = c.night or self.night
        if night:
            tones = [(46, 50, 86), (30, 32, 60), (18, 20, 40)]
        else:
            tones = [(150, 164, 192), (112, 126, 156), (76, 86, 110)]
        for depth, base, blds, k in self.layers:
            col = mix(tones[k], far, 0.4 - 0.15 * k) if not night else tones[k]
            if not night:
                col = c.lit(col)
            for x, bw, bh, roof, cols, rows, wins, r in blds:
                x0 = c.X(x, depth)
                x1 = c.X(x + bw, depth)
                yt = c.Y(base - bh)
                yb = c.Y(base) + 1
                if x1 < 0 or x0 > c.w:
                    continue
                cv.rect(x0, yt, x1, c.h, col)
                if roof == "spire":
                    cv.poly([(x0 + (x1 - x0) * 0.35, yt), (x1 - (x1 - x0) * 0.35, yt),
                             ((x0 + x1) / 2, yt - c.S(0.09))], col)
                elif roof == "step":
                    cv.rect(x0 + (x1 - x0) * 0.2, yt - c.S(0.03), x1 - (x1 - x0) * 0.2, yt + 1, col)
                elif roof == "dome":
                    cv.ellipse((x0 + x1) / 2, yt, (x1 - x0) * 0.32, c.S(0.03), col)
                if k == 0:
                    continue
                ww = (x1 - x0) / (cols * 1.9 + 0.6)
                wh = (yb - yt) / (rows * 1.8 + 0.6)
                if ww < 0.6 or wh < 0.6:
                    continue
                if night:
                    lit_c = (255, 214, 130)
                else:
                    lit_c = mix(col, (190, 214, 238), 0.55)
                iw = max(1, int(ww))
                ih = max(1, int(wh))
                for i, j, rr in wins:
                    if night and rr < 0.06:
                        on = _sin(c.t * 1.5 + rr * 300) > 0
                        if not on:
                            continue
                    wx = int(x0 + ww * (0.6 + i * 1.9))
                    wy = int(yt + wh * (0.8 + j * 1.8))
                    if wy > yb - 2:
                        continue
                    wc = lit_c if not night else mix(lit_c, (255, 245, 220), rr * 0.4)
                    for yy in range(wy, wy + ih):
                        cv.span(wx, wx + iw, yy, wc)
        if self.road:
            ry = c.Y(c.stage - 0.06)
            cv.rect(0, ry, c.w, c.h, c.lit((52, 54, 60)) if not night else (26, 27, 34))
            cv.rect(0, ry, c.w, ry + max(1.0, c.S(0.01)), c.lit((130, 132, 140)) if not night else (70, 70, 84))
            # şerit çizgileri
            ly = c.Y(c.stage + 0.03)
            dash = c.S(0.08)
            off = (c.t * c.speed * c.S(0.25)) % (dash * 2) * 0
            x = -off
            while x < c.w:
                cv.rect(x, ly, x + dash, ly + max(1.0, c.S(0.008)), (230, 220, 160) if not night else (160, 150, 110),
                        0.85)
                x += dash * 2
            if night:
                for k in range(5):
                    lx = c.X(0.1 + 0.2 * k)
                    cv.rect(lx - 0.6, ry - c.S(0.16), lx + 0.6, ry, (60, 60, 70))
                    cv.glow(lx, ry - c.S(0.16), c.S(0.06), (255, 200, 120), 0.5, steps=4)
                    cv.circle(lx, ry - c.S(0.16), max(1.0, c.S(0.01)), (255, 236, 190))
            # trafik ışığı
            tx = c.X(0.9)
            cv.rect(tx - 1, ry - c.S(0.2), tx + 1, ry, (40, 40, 46))
            cv.rrect(tx - c.S(0.022), ry - c.S(0.3), tx + c.S(0.022), ry - c.S(0.18), c.S(0.008), (30, 30, 34))
            phase = int((c.t * 0.9) % 3)
            for k, lc in enumerate(((240, 60, 60), (250, 200, 40), (60, 220, 90))):
                on = (k == (0, 1, 2)[phase])
                ly2 = ry - c.S(0.28) + k * c.S(0.04)
                cv.circle(tx, ly2, c.S(0.013), lc if on else shade(lc, 0.25))
                if on:
                    cv.glow(tx, ly2, c.S(0.05), lc, 0.4, steps=3)


class Underwater(Element):
    z = 2.0

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 41 + 6)
        self.rays = [(rng.uniform(-0.1, 1.0), rng.uniform(0.04, 0.1), rng.random() * TAU) for _ in range(6)]
        self.floor = hills(rng, 40, 0.93, 0.05, 2)
        self.weeds = [(rng.uniform(0.0, 1.0), rng.uniform(0.18, 0.34), rng.random() * TAU,
                       rng.choice([(46, 140, 80), (30, 120, 90), (70, 160, 70)])) for _ in range(9)]
        self.rocks = [(rng.uniform(0.0, 1.0), rng.uniform(0.04, 0.08)) for _ in range(5)]
        self.corals = [(rng.uniform(0.05, 0.95), rng.choice([(240, 110, 120), (250, 160, 90), (200, 110, 220)]),
                        rng.uniform(0.06, 0.1)) for _ in range(4)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        for x, w, ph in self.rays:
            sway = _sin(t * 0.7 + ph) * 0.05
            x0 = c.X(x + sway, 0.3)
            pts = [(x0, -2), (x0 + c.w * w, -2), (x0 + c.w * (w * 2.4 + 0.08), c.h * 0.95),
                   (x0 + c.w * 0.05, c.h * 0.95)]
            cv.poly(pts, (200, 240, 255), 0.06 + 0.03 * _sin(t * 1.3 + ph))
        # yüzey dalgacıkları
        for k in range(14):
            xx = c.X(((k * 0.077 + t * 0.02) % 1.1) - 0.05, 0.2)
            cv.ellipse(xx, c.h * 0.03, c.S(0.06), c.S(0.008), (210, 245, 255), 0.25)
        for x, rw in self.rocks:
            cv.ellipse(c.X(x, 0.8), c.Y(0.93), c.S(rw), c.S(rw * 0.6), (40, 60, 80))
        cv.poly(layer_poly(c, self.floor, 0.9), (190, 170, 120))
        cv.poly(layer_poly(c, [(x, y + 0.02) for x, y in self.floor], 0.9), (160, 140, 100), 0.6)
        for x, col, hgt in self.corals:
            px, py, H = c.X(x, 0.9), c.Y(y_on(self.floor, x) + 0.01), c.S(hgt)
            for k in range(5):
                a = -1.2 + 0.6 * k
                cv.line(px, py, px + _sin(a) * H * 0.6, py - _cos(a) * H, max(1.2, H * 0.12), col, 1.0, True)
                cv.circle(px + _sin(a) * H * 0.6, py - _cos(a) * H, max(1.0, H * 0.1), shade(col, 1.15))
        sway = 1.0 + c.wind
        for x, hgt, ph, col in self.weeds:
            pts = []
            wids = []
            n = 9
            for k in range(n + 1):
                f = k / float(n)
                dx = _sin(t * 1.6 + ph + f * 2.6) * 0.025 * f * sway
                pts.append((c.X(x + dx, 0.95), c.Y(y_on(self.floor, x) + 0.01 - hgt * f)))
                wids.append(max(0.8, c.S(0.018) * (1 - f * 0.8)))
            cv.thick_curve(pts, wids, col)


class Space(Element):
    z = 1.0

    def __init__(self, c: Ctx, planets: bool = True) -> None:
        rng = random.Random(c.seed * 43 + 8)
        n = int(c.w * c.h / 260) + 40
        self.stars = [(rng.random(), rng.random(), rng.choice([0.2, 0.5, 1.0]), rng.random(), rng.random() * TAU)
                      for _ in range(n)]
        self.neb = [(rng.uniform(0.1, 0.9), rng.uniform(0.15, 0.85), rng.uniform(0.18, 0.35),
                     rng.choice([(120, 50, 170), (40, 80, 180), (190, 60, 130), (60, 140, 170)]))
                    for _ in range(5)]
        self.planet = planets
        self.pc = rng.choice([(200, 120, 80), (110, 150, 210), (180, 160, 120)])

    def draw(self, cv: Canvas, c: Ctx) -> None:
        for x, y, r, col in self.neb:
            cv.glow(c.X(x, 0.05), c.Y(y), c.S(r), col, 0.28, steps=6)
        t = c.t * c.speed
        for x, y, d, b, ph in self.stars:
            xx = frac(x - t * 0.012 * d) * 1.1 - 0.05
            px, py = c.X(xx, 0.1 * d), c.Y(y)
            a = (0.35 + 0.65 * b) * (0.7 + 0.3 * _sin(c.t * 2 + ph))
            if d >= 1.0 and b > 0.75:
                cv.circle(px, py, 1.1, (255, 255, 255), a)
                cv.glow(px, py, 3.5, (200, 210, 255), a * 0.3, steps=2)
            else:
                cv.pixel(int(px), int(py), (230, 235, 255), a)
        if self.planet:
            px, py, r = c.X(0.16, 0.15), c.Y(0.78), c.S(0.16)
            cv.glow(px, py, r * 1.5, shade(self.pc, 1.2), 0.25, steps=4)
            cv.circle(px, py, r, self.pc)
            cv.circle(px + r * 0.35, py + r * 0.15, r * 0.95, (12, 8, 26), 0.7)


class Synthwave(Element):
    z = 2.0

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 47 + 1)
        self.m1 = ridge(rng, 24, c.horizon + 0.01, 0.16, 0.6)
        self.m2 = ridge(rng, 24, c.horizon + 0.01, 0.1, 0.6)

    def draw(self, cv: Canvas, c: Ctx) -> None:
        hz = c.Y(c.horizon)
        # retro güneş: dikey gradyan ve alt yarıda kayan boşluklar
        cx, cy, r = c.X(0.5, 0.05), c.Y(c.horizon - 0.2), c.S(0.24)
        cv.glow(cx, cy, r * 1.9, (255, 80, 160), 0.35, steps=6)
        y0 = max(0, int(cy - r))
        y1 = min(int(hz), int(cy + r) + 1)
        for y in range(y0, y1):
            dy = y + 0.5 - cy
            q = r * r - dy * dy
            if q <= 0:
                continue
            f = (y - (cy - r)) / (2 * r)
            if f > 0.5:
                band = (f - 0.5) * 9.0 + c.t * 1.2
                gap = 0.18 + (f - 0.5) * 1.2
                if frac(band) < gap:
                    continue
            hw = math.sqrt(q)
            cv.aspan(cx - hw, cx + hw, y, gradient([(0, (255, 236, 110)), (0.55, (255, 120, 90)),
                                                    (1, (230, 40, 150))], f))
        cv.poly(layer_poly(c, self.m1, 0.2, hz + 1), (40, 12, 70))
        for i in range(len(self.m1) - 1):
            x0, y0_ = self.m1[i]
            x1, y1_ = self.m1[i + 1]
            cv.line(c.X(x0, 0.2), c.Y(y0_), c.X(x1, 0.2), c.Y(y1_), 1.2, (255, 70, 200), 0.8)
        cv.poly(layer_poly(c, self.m2, 0.3, hz + 1), (24, 8, 48))
        # zemin ve ızgara
        cv.vgradient([(0, (40, 6, 60)), (1, (10, 2, 22))], hz, c.h)
        gc = (255, 60, 200)
        vx = c.w / 2.0
        for k in range(-14, 15):
            xb = vx + k * c.w * 0.12
            cv.line(vx + k * c.w * 0.012, hz, xb, c.h + 2, 1.0, gc, 0.55)
        sp = c.t * c.speed * 0.9
        for k in range(14):
            z = frac(k / 14.0 - sp * 0.25) + 0.02
            y = hz + (c.h - hz) * (z ** 2.2)
            a = 0.25 + 0.6 * z
            cv.rect(0, y - 0.5, c.w, y + 0.7 + z * 1.2, gc, a)
        cv.hband(hz - 1, hz + 1, (255, 150, 230), 0.8, soft=c.h * 0.02)


class Studio(Element):
    z = 3.0
    static = True

    def __init__(self, c: Ctx, tint=None) -> None:
        self.tint = tint

    def draw(self, cv: Canvas, c: Ctx) -> None:
        hz = c.Y(c.horizon)
        base = self.tint or (36, 40, 58)
        cv.vgradient([(0, shade(base, 1.15)), (1, shade(base, 0.45))], hz, c.h)
        cv.hband(hz - 0.5, hz + 0.8, shade(base, 1.9), 0.35)
        cv.ellipse(c.w * 0.5, hz + (c.h - hz) * 0.25, c.w * 0.42, (c.h - hz) * 0.3, shade(base, 1.6), 0.18)


class Volcano(Element):
    z = 3.0

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 53 + 3)
        self.rng_seed = c.seed
        self.blobs = [(rng.uniform(-0.5, 0.5), rng.uniform(0.6, 1.0), rng.uniform(0, 1.6), rng.uniform(0.004, 0.01))
                      for _ in range(26)]
        self.smoke = [(rng.random(), rng.uniform(-0.3, 0.3)) for _ in range(12)]
        self.streams = []
        for k in range(3):
            pts = []
            x = rng.uniform(-0.02, 0.02)
            side = rng.choice([-1, 1])
            for i in range(8):
                f = i / 7.0
                pts.append((x + side * f * rng.uniform(0.12, 0.2) + rng.uniform(-0.01, 0.01), f))
            self.streams.append(pts)

    def draw(self, cv: Canvas, c: Ctx) -> None:
        cx = 0.5
        top = c.horizon - 0.3
        base = c.stage + 0.04
        cw = 0.055
        far = c.sky_color(c.horizon)
        t = c.t * c.speed
        # duman bulutu (arkada)
        for i, (r0, dx) in enumerate(self.smoke):
            age = frac(r0 + t * 0.12)
            sx = cx + dx * 0.2 * age + 0.18 * age
            sy = top - 0.05 - age * 0.45
            cv.circle(c.X(sx, 0.8), c.Y(sy), c.S(0.06 + 0.16 * age), shade((70, 60, 60), 1.0 + 0.4 * (1 - age)),
                      0.5 * (1 - age))
        body = [(cx - 0.62, base), (cx - cw, top), (cx + cw, top), (cx + 0.62, base)]
        cv.poly([(c.X(x, 0.8), c.Y(y)) for x, y in body] + [(c.X(cx + 0.62, 0.8), c.h + 2), (c.X(cx - 0.62, 0.8), c.h + 2)],
                c.lit((70, 52, 50)))
        cv.poly([(c.X(x, 0.8), c.Y(y)) for x, y in ((cx - 0.62, base), (cx - cw, top), (cx - 0.01, top),
                                                     (cx - 0.25, base))], shade(c.lit((70, 52, 50)), 0.75), 0.7)
        # lav akıntıları
        for pts in self.streams:
            sc = []
            for x, f in pts:
                y = top + f * (base - top) * 0.75
                xx = cx + x * (0.25 + f * 1.4)
                sc.append((c.X(xx, 0.8), c.Y(y)))
            glow = 0.6 + 0.3 * _sin(c.t * 4 + pts[0][0] * 40)
            cv.polyline(sc, c.S(0.012), (255, 120, 30), glow)
            cv.polyline(sc, c.S(0.005), (255, 220, 120), glow)
        kx, ky = c.X(cx, 0.8), c.Y(top)
        cv.glow(kx, ky, c.S(0.22), (255, 110, 40), 0.55, steps=6)
        cv.ellipse(kx, ky, c.S(cw), c.S(0.012), (255, 200, 90))
        # fışkıran lav
        for dx, v, ph, rr in self.blobs:
            age = frac(t * 0.6 + ph)
            vx = dx * 0.5
            vy = -v * 1.1
            x = cx + vx * age
            y = top + vy * age + 1.4 * age * age
            if y > top + 0.02:
                continue
            col = mix((255, 240, 150), (200, 40, 20), age)
            px, py = c.X(x, 0.8), c.Y(y)
            cv.glow(px, py, c.S(rr * 3), (255, 120, 40), 0.25 * (1 - age), steps=2)
            cv.circle(px, py, max(0.8, c.S(rr)), col)
        gy = c.Y(c.stage + 0.04)
        cv.vgradient([(0, c.lit((50, 40, 40))), (1, c.lit((26, 20, 22)))], gy, c.h)
