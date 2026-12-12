"""nexus/video/actors.py — aktörler: top, araba, tren, uçak, roket, tekne/gemi, balık, kuş,
kelebek, ağaç, çiçek, ev, kalp, yıldız, gezegen/dünya, çöp adam, saat, robot, kedi, köpek,
balon, güneş, ay ve geometrik şekiller.

Her aktör yerel birim koordinatlarında çizilir (y aşağı, zemin y=0); konum, ölçek, açı ve
yansıma `Xf` ile uygulanır. Hareket kipleri (dönen, zıplayan, büyüyen ...) tüm aktörlere ortaktır.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from .canvas import Canvas, hsv, mix, shade
from .font import draw_text
from .spec import ActorSpec
from .world import (TAU, Ctx, Element, Xf, draw_moon, draw_sun, ease, ease_back, ease_out, frac, hash01,
                    x_circle, x_ellipse, x_line, x_poly, x_rect, x_rrect)

_sin = math.sin
_cos = math.cos

DEFAULT_COLOR = {
    "ball": (225, 50, 60), "car": (220, 50, 55), "train": (200, 40, 45), "plane": (240, 242, 248),
    "rocket": (236, 238, 244), "boat": (150, 90, 50), "fish": (250, 140, 40), "bird": (40, 40, 52),
    "butterfly": (250, 150, 40), "tree": (70, 150, 70), "flower": (240, 90, 140), "house": (238, 222, 196),
    "heart": (232, 40, 75), "star": (255, 208, 60), "planet": (210, 160, 110), "stickman": (30, 30, 36),
    "clock": (248, 246, 238), "robot": (150, 166, 192), "cat": (238, 150, 62), "dog": (176, 116, 64),
    "balloon": (230, 60, 80), "shape": (90, 150, 255), "sun": (255, 222, 100), "moon": (236, 236, 222),
}

# tür -> (kip, birim boyutu (s'nin kesri), varsayılan yükseklik)
KIND = {
    "ball": ("stand", 0.075), "car": ("cross_ground", 0.095), "train": ("cross_ground", 0.075),
    "plane": ("cross_air", 0.085), "rocket": ("launch", 0.11), "boat": ("cross_water", 0.1),
    "fish": ("swim", 0.05), "bird": ("cross_air", 0.045), "butterfly": ("flutter", 0.05),
    "tree": ("stand", 0.24), "flower": ("stand", 0.11), "house": ("stand", 0.2), "heart": ("float", 0.2),
    "star": ("float", 0.17), "planet": ("float", 0.26), "stickman": ("cross_ground", 0.16),
    "clock": ("float", 0.3), "robot": ("stand", 0.15), "cat": ("stand", 0.15), "dog": ("stand", 0.14),
    "balloon": ("rise", 0.07), "shape": ("float", 0.2), "sun": ("sky", 0.09), "moon": ("sky", 0.07),
}

MOVERS = {"car", "train", "plane", "stickman", "bird", "fish", "boat", "butterfly"}
WALKERS = {"stickman", "robot", "cat", "dog"}


class ActorGroup(Element):
    """Aynı türden bir ya da daha çok aktör + ortak hareket kipleri."""

    z = 6.0

    def __init__(self, c: Ctx, spec: ActorSpec, motions: Sequence[str], dur: float, slots: List[float],
                 index: int = 0, colorful_default: bool = False) -> None:
        self.kind = spec.kind
        self.spec = spec
        self.variant = spec.variant
        mode, unit = KIND.get(spec.kind, ("float", 0.2))
        self.mode = mode
        self.unit = unit * spec.size
        self.n = max(1, spec.count)
        self.motions = set(motions) | set(spec.motions)
        self.dir = -1 if "rtl" in self.motions else 1
        self.spd = 1.0
        if "fast" in self.motions:
            self.spd = 1.8
        if "slow" in self.motions:
            self.spd = 0.55
        self.dur = max(0.3, dur)
        rng = random.Random(c.seed * 131 + index * 977 + 13)
        self.rng_seed = c.seed + index * 31
        base = spec.color or DEFAULT_COLOR.get(spec.kind, (200, 200, 200))
        colorful = spec.variant == "colorful" or (spec.color is None and self.n > 1 and spec.kind in
                                                   ("balloon", "flower", "house", "car", "fish", "shape",
                                                    "butterfly", "ball"))
        if spec.kind == "fish" and spec.color is None and self.n > 1:
            colorful = spec.variant != "flock"
        self.colors = [hsv(rng.random(), 0.7, 0.95) for _ in range(self.n)] if colorful else [base] * self.n
        if spec.kind == "fish" and spec.variant == "whale":
            self.colors = [spec.color or (70, 100, 150)] * self.n
            self.unit *= 2.6
        if spec.kind == "bird" and spec.color is None:
            self.colors = [None] * self.n          # gökyüzüne göre siluet
        self.inst = []
        for k in range(self.n):
            self.inst.append({
                "x": slots[k] if k < len(slots) else rng.random(),
                "ph": rng.random() * TAU,
                "dy": rng.uniform(-1, 1),
                "sc": rng.uniform(0.85, 1.15) if self.n > 1 else 1.0,
                "r": rng.random(),
            })
        if mode in ("cross_ground", "cross_air", "swim", "flutter") and self.n > 1:
            self.inst.sort(key=lambda d: d["sc"])
        # kişisel düzenlemeler
        if self.kind == "planet" and self.variant == "earth":
            self.earth = _make_earth(random.Random(c.seed * 7 + 99))
        if self.kind in ("star", "heart", "shape", "planet", "clock") and self.n > 1:
            for k, d in enumerate(self.inst):
                d["sc"] *= 0.62
        self.fly_alt = 0.25 + 0.1 * rng.random()

    # ------------------------------------------------------------ poz
    def pose(self, c: Ctx, k: int):
        d = self.inst[k]
        t = c.t * c.speed
        u = c.u
        mode = self.mode
        mo = self.motions
        sc = d["sc"]
        ang = 0.0
        alpha = 1.0
        flip = self.dir
        if any(m in mo for m in ("walk",)) and mode in ("stand", "float") and self.kind in WALKERS:
            mode = "cross_ground"
        if "fly" in mo and mode in ("stand", "float") and self.kind in ("heart", "star", "balloon", "shape"):
            mode = "rise"
        if mode == "stand":
            x = d["x"]
            y = c.stage + (0.03 * d["dy"] if self.n > 2 else 0.0)
            if self.kind == "ball":
                x = 0.22 + 0.56 * ((t * 0.12 * self.spd + d["x"]) % 1.0) if self.n == 1 else d["x"]
                if self.dir < 0:
                    x = 1.0 - x
        elif mode == "float":
            if self.n == 1:
                x, y = 0.5, 0.5 if c.horizon >= 0.99 or c.sky == "studio" else min(0.5, c.stage - 0.3)
                if c.sky == "studio":
                    y = 0.46
            else:
                cols = min(self.n, 5)
                row = k // cols
                rows = (self.n + cols - 1) // cols
                x = (k % cols + 0.5) / cols
                y = 0.5 + (row - (rows - 1) / 2.0) * 0.32
            y += 0.02 * _sin(t * 1.6 + d["ph"])
        elif mode == "sky":
            if self.kind == "sun":
                x, y = (0.78, 0.2) if self.n == 1 else (d["x"], 0.2)
            else:
                x, y = (0.8, 0.2) if self.n == 1 else (d["x"], 0.18)
            if c.sky == "space" or c.horizon >= 0.99:
                x, y = 0.5, 0.45
        elif mode == "rise":
            sp = (0.08 + 0.05 * d["r"]) * self.spd
            yy = frac(d["r"] + t * sp)
            x = d["x"] + 0.03 * _sin(t * 1.2 + d["ph"])
            y = 1.15 - yy * 1.45
        elif mode == "launch":
            x = d["x"] if self.n > 1 else 0.5
            y = c.stage
        elif mode == "cross_water":
            span = 0.5 if self.n == 1 else 0.3
            p = (t * 0.06 * self.spd + d["x"]) % 1.0 if self.n > 1 else u
            x = 0.25 + span * p if self.n == 1 else 0.1 + 0.8 * p
            if self.dir < 0:
                x = 1.0 - x
            y = c.water_y(x)
            y2 = c.water_y(x + 0.03 * self.dir)
            ang = math.atan2((y2 - y) * c.h, 0.03 * c.w) * 0.9 * self.dir
        else:
            # ekrandan geçenler
            travel = 1.5
            vel = max(0.18, 1.25 / self.dur) * self.spd
            if mode == "cross_ground" and self.kind == "train":
                vel *= 1.3
            if self.n > 1:
                gap = {"bird": 0.07, "fish": 0.09, "butterfly": 0.25, "car": 0.45, "stickman": 0.3}.get(self.kind, 0.35)
                off = k * gap
                if self.kind in ("bird", "fish") and self.variant == "flock":
                    off = d["r"] * 0.35
            else:
                off = 0.0
            p = -0.12 + vel * t - off
            if self.kind in ("bird", "fish", "butterfly", "plane") and self.n > 1:
                p = (p + 0.25) % travel - 0.25
            x = p if self.dir > 0 else 1.0 - p
            if mode == "cross_ground":
                y = c.stage + (0.02 * d["dy"] if self.n > 2 and self.kind != "car" else 0.0)
                if self.kind == "car" and self.n > 1:
                    y = c.stage + (0.035 if k % 2 else -0.0)
            elif mode == "cross_air":
                base_alt = self.fly_alt
                if self.kind == "bird":
                    if self.variant == "flock" or self.n > 4:
                        base_alt += d["dy"] * 0.12
                    else:
                        base_alt += (k % 3 - 1) * 0.06
                y = base_alt + 0.02 * _sin(t * 2 + d["ph"])
                if c.horizon < 1.0:
                    y = min(y, c.horizon - 0.12)
            elif mode == "swim":
                ymid = 0.5 if c.sky == "underwater" else max(c.horizon + 0.15, 0.55)
                y = ymid + d["dy"] * (0.25 if self.n > 1 else 0.0) + 0.03 * _sin(t * 1.5 + d["ph"])
                ang = 0.12 * _cos(t * 1.5 + d["ph"])
            else:  # flutter
                y = 0.4 + d["dy"] * 0.15 + 0.06 * _sin(t * 2.3 + d["ph"]) + 0.03 * _sin(t * 5.1 + d["ph"])
        # ortak kipler
        if "orbit" in mo:
            w = TAU * 0.25 * self.spd
            a = t * w + k * TAU / self.n
            x = 0.5 + 0.3 * _cos(a)
            y = 0.48 + 0.14 * _sin(a)
            sc *= 0.8 + 0.25 * _sin(a)
        if "up" in mo and mode not in ("rise", "launch"):
            y -= 0.55 * ease(u)
        if "down" in mo and mode not in ("rise",):
            y = -0.15 + (y + 0.15) * ease_out(u * 1.2)
        if "bounce" in mo and self.kind != "ball":
            y -= abs(_sin(t * 3.6 * self.spd + d["ph"] * 0.2)) * 0.12
        if "dance" in mo:
            y -= abs(_sin(t * 5 + d["ph"])) * 0.05
            ang += 0.22 * _sin(t * 5 + d["ph"])
        if "wave" in mo:
            y += 0.03 * _sin(t * 3 + x * 8)
            ang += 0.15 * _sin(t * 3 + x * 8)
        if "jitter" in mo:
            x += (hash01(c.frame, k, 1) - 0.5) * 0.012
            y += (hash01(c.frame, k, 2) - 0.5) * 0.012
        if "rotate" in mo:
            ang += t * TAU * 0.42 * self.spd * (1 if k % 2 == 0 else -1)
        if "grow" in mo:
            sc *= 0.12 + 0.88 * ease_out(min(1.0, u * 1.3))
        if "shrink" in mo:
            sc *= 1.0 - 0.85 * ease(u)
        if "blink" in mo:
            alpha *= 0.15 + 0.85 * (0.5 + 0.5 * _cos(t * TAU * 1.3 + k))
        return x, y, sc, ang, alpha, flip

    # ------------------------------------------------------------ çizim
    def pre(self, cv: Canvas, c: Ctx) -> None:
        if self.kind == "train":
            ry = c.Y(c.stage)
            cv.rect(0, ry - c.S(0.004), c.w, ry + c.S(0.012), c.lit((96, 80, 64)))
            step = c.S(0.05)
            x = -((c.t * 0) % step)
            while x < c.w:
                cv.rect(x, ry, x + c.S(0.018), ry + c.S(0.02), c.lit((90, 64, 44)))
                x += step
            cv.rect(0, ry - c.S(0.008), c.w, ry - c.S(0.002), c.lit((170, 170, 180)))
        elif self.kind == "car" and c.terrain not in ("city",):
            ry = c.Y(c.stage - 0.05)
            cv.rect(0, ry, c.w, c.Y(c.stage + 0.07), c.lit((70, 72, 78)))
            ly = c.Y(c.stage + 0.01)
            dash = c.S(0.07)
            x = 0.0
            while x < c.w:
                cv.rect(x, ly, x + dash, ly + max(1.0, c.S(0.006)), c.lit((235, 225, 170)), 0.9)
                x += dash * 2
        elif self.kind == "rocket" and c.sky != "space":
            for d in self.inst:
                x = d["x"] if self.n > 1 else 0.5
                px, py = c.X(x), c.Y(c.stage)
                S = c.S(self.unit)
                tc = c.lit((120, 124, 136))
                cv.rect(px - S * 2.1, py - S * 4.2, px - S * 1.75, py, tc)
                for j in range(8):
                    yy = py - S * 0.5 * (j + 1)
                    cv.line(px - S * 2.1, yy, px - S * 1.75, yy - S * 0.5, max(0.8, S * 0.05), tc)
                cv.rect(px - S * 1.8, py - S * 2.8, px - S * 0.6, py - S * 2.65, tc)
                cv.rect(px - S * 1.6, py - S * 0.12, px + S * 1.6, py + S * 0.15, c.lit((90, 92, 100)))

    def draw(self, cv: Canvas, c: Ctx) -> None:
        self.pre(cv, c)
        order = range(self.n)
        for k in order:
            x, y, sc, ang, alpha, flip = self.pose(c, k)
            if alpha <= 0.02 or sc <= 0.01:
                continue
            px, py = c.X(x), c.Y(y)
            S = c.S(self.unit * sc)
            if px < -S * 6 or px > c.w + S * 6:
                continue
            col = self.colors[k]
            if c.neon:
                gc = col or (120, 200, 255)
                cv.glow(px, py - S * 0.8, S * 2.2, gc, 0.35 * alpha, steps=4)
            X = Xf(px, py, S, ang, flip)
            fn = getattr(self, "d_" + self.kind, None)
            if fn is not None:
                fn(cv, c, X, k, col, alpha)

    # ------------------------------------------------------------ türler
    def d_ball(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t * c.speed * self.spd
        P = 0.85
        ph = frac(t / P + d["r"])
        hgt = 4.0 * ph * (1 - ph) * 2.6 * (1.0 if "slow" not in self.motions else 0.7)
        sq = 1.0
        if ph < 0.08 or ph > 0.92:
            q = min(ph, 1 - ph) / 0.08
            sq = 0.72 + 0.28 * q
        elif hgt > 0.3:
            sq = 1.0 + 0.12 * min(1.0, abs(1 - 2 * ph) * 1.3)
        rx, ry = 1.0 / math.sqrt(sq), sq
        # gölge
        gx, gy = X.p(0, 0)
        sh = max(0.25, 1.0 - hgt * 0.22)
        cv.ellipse(gx, gy + X.k * 0.05, X.k * 1.1 * sh, X.k * 0.22 * sh, (0, 0, 0), 0.28 * a * sh)
        cy = -ry - hgt
        x_ellipse(cv, X, 0, cy, rx, ry, col, a)
        x_ellipse(cv, X, 0.18, cy + 0.2 * ry, rx * 0.82, ry * 0.8, shade(col, 0.72), 0.55 * a)
        x_ellipse(cv, X, 0, cy, rx * 0.86, ry * 0.86, col, 0.5 * a)
        ang = t * 4.0 * self.dir
        p0 = X.p(_cos(ang) * rx * 0.95, cy + _sin(ang) * ry * 0.95)
        p1 = X.p(-_cos(ang) * rx * 0.95, cy - _sin(ang) * ry * 0.95)
        cv.line(p0[0], p0[1], p1[0], p1[1], max(1.0, X.k * 0.14), mix(col, (255, 255, 255), 0.55), 0.7 * a)
        x_ellipse(cv, X, -0.35 * rx, cy - 0.4 * ry, 0.28 * rx, 0.2 * ry, (255, 255, 255), 0.55 * a)

    def d_car(self, cv, c, X, k, col, a):
        t = c.t * c.speed
        bob = 0.025 * _sin(t * 14 + k)
        if self.variant == "bus":
            x_rrect(cv, X, -3.0, -2.2 + bob, 3.0, -0.4 + bob, 0.35, col, a)
            for i in range(6):
                x_rrect(cv, X, -2.6 + i * 0.85, -1.95 + bob, -2.0 + i * 0.85, -1.35 + bob, 0.08, (170, 210, 240), a)
            x_rect(cv, X, -3.0, -1.0 + bob, 3.0, -0.85 + bob, shade(col, 0.7), a)
            wheels = (-1.9, 1.9)
        else:
            x_poly(cv, X, [(-1.25, -1.32 + bob), (-0.72, -2.0 + bob), (0.78, -2.0 + bob), (1.4, -1.32 + bob)], shade(col, 0.92), a)
            x_poly(cv, X, [(-1.05, -1.38 + bob), (-0.62, -1.86 + bob), (-0.06, -1.86 + bob), (-0.06, -1.38 + bob)],
                   (176, 214, 240), a)
            x_poly(cv, X, [(0.06, -1.38 + bob), (0.06, -1.86 + bob), (0.7, -1.86 + bob), (1.16, -1.38 + bob)],
                   (160, 200, 232), a)
            x_poly(cv, X, [(-0.9, -1.45 + bob), (-0.62, -1.8 + bob), (-0.45, -1.8 + bob), (-0.75, -1.45 + bob)],
                   (235, 245, 255), 0.6 * a)
            x_rrect(cv, X, -2.15, -1.38 + bob, 2.2, -0.42 + bob, 0.32, col, a)
            x_rect(cv, X, -2.1, -0.85 + bob, 2.15, -0.72 + bob, shade(col, 0.72), 0.8 * a)
            x_line(cv, X, 0.0, -1.3 + bob, 0.0, -0.55 + bob, 0.03, shade(col, 0.6), a, False)
            x_rect(cv, X, 0.15, -1.15 + bob, 0.45, -1.07 + bob, shade(col, 0.55), a)
            x_ellipse(cv, X, 2.08, -1.05 + bob, 0.1, 0.13, (255, 236, 150), a)
            x_rect(cv, X, -2.17, -1.2 + bob, -2.05, -0.95 + bob, (230, 40, 40), a)
            wheels = (-1.35, 1.35)
            if c.night or c.light < 0.5:
                p = X.p(2.1, -1.05 + bob)
                q1 = X.p(5.5, -1.7)
                q2 = X.p(5.5, -0.1)
                cv.poly([p, q1, q2], (255, 240, 180), 0.16 * a)
                cv.glow(p[0], p[1], X.k * 0.4, (255, 240, 180), 0.5 * a, steps=3)
        rot = (c.t * c.speed * max(0.18, 1.25 / self.dur) * self.spd * c.w / max(1.0, X.k * 0.42)) * self.dir
        for wx in wheels:
            x_ellipse(cv, X, wx, -0.45, 0.56, 0.5, shade(col, 0.45), a)
            x_circle(cv, X, wx, -0.42, 0.42, (34, 34, 38), a)
            x_circle(cv, X, wx, -0.42, 0.25, (190, 192, 200), a)
            for j in range(5):
                an = rot + j * TAU / 5
                p0 = X.p(wx, -0.42)
                p1 = X.p(wx + _cos(an) * 0.23 * X.fx, -0.42 + _sin(an) * 0.23)
                cv.line(p0[0], p0[1], p1[0], p1[1], max(0.8, X.k * 0.05), (120, 122, 130), a)
            x_circle(cv, X, wx, -0.42, 0.07, (90, 90, 96), a)

    def d_train(self, cv, c, X, k, col, a):
        t = c.t * c.speed
        rot = t * 9.0 * self.spd
        wag = [(70, 130, 200), (60, 160, 90), (230, 170, 40)]
        # vagonlar
        for i in range(3):
            x1 = -0.25 - 4.0 * i
            x0 = x1 - 3.6
            wc = c.lit(wag[i % 3])
            x_rrect(cv, X, x0, -2.0, x1, -0.55, 0.15, wc, a)
            x_rect(cv, X, x0 - 0.05, -2.15, x1 + 0.05, -1.95, shade(wc, 0.7), a)
            for j in range(3):
                wx = x0 + 0.35 + j * 1.1
                x_rrect(cv, X, wx, -1.75, wx + 0.75, -1.2, 0.08, (220, 236, 250) if not c.night else (255, 220, 140), a)
            for wx in (x0 + 0.8, x1 - 0.8):
                self._wheel(cv, X, wx, -0.35, 0.32, rot, a)
            x_rect(cv, X, x1, -0.95, x1 + 0.25, -0.8, (50, 50, 56), a)
        # lokomotif
        lc = c.lit(col)
        x_rect(cv, X, 0.0, -2.4, 1.15, -0.55, lc, a)
        x_rect(cv, X, -0.1, -2.6, 1.3, -2.38, shade(lc, 0.6), a)
        x_rrect(cv, X, 0.2, -2.1, 0.95, -1.5, 0.08, (220, 236, 250) if not c.night else (255, 220, 140), a)
        x_rrect(cv, X, 1.05, -1.75, 2.95, -0.6, 0.4, (40, 40, 46), a)
        x_rect(cv, X, 1.4, -1.78, 1.55, -0.6, (200, 170, 60), a)
        x_rect(cv, X, 2.2, -1.78, 2.35, -0.6, (200, 170, 60), a)
        x_poly(cv, X, [(2.2, -1.7), (2.55, -1.7), (2.62, -2.35), (2.12, -2.35)], (40, 40, 46), a)
        x_rect(cv, X, 2.08, -2.45, 2.66, -2.3, (60, 60, 66), a)
        x_poly(cv, X, [(2.9, -0.8), (3.35, -0.2), (2.9, -0.2)], (70, 70, 76), a)
        x_circle(cv, X, 2.95, -1.2, 0.13, (255, 236, 160), a)
        for wx, r in ((0.55, 0.45), (1.55, 0.35), (2.45, 0.35)):
            self._wheel(cv, X, wx, -0.35 - (r - 0.35), r, rot, a)
        rod = 0.18
        p0 = X.p(0.55 + _cos(rot) * rod * X.fx, -0.45 + _sin(rot) * rod)
        p1 = X.p(2.45 + _cos(rot) * rod * X.fx, -0.35 + _sin(rot) * rod)
        cv.line(p0[0], p0[1], p1[0], p1[1], max(1.0, X.k * 0.08), (180, 180, 190), a)
        # duman
        for j in range(7):
            age = frac(j / 7.0 + t * 0.9)
            sx = 2.4 - age * 3.6
            sy = -2.6 - age * 1.6
            col2 = c.lit((235, 235, 240) if not c.night else (150, 150, 160))
            x_circle(cv, X, sx, sy, 0.22 + 0.55 * age, col2, 0.55 * (1 - age) * a)

    def _wheel(self, cv, X, wx, wy, r, rot, a):
        x_circle(cv, X, wx, wy, r, (40, 40, 44), a)
        x_circle(cv, X, wx, wy, r * 0.7, (150, 40, 40), a)
        for j in range(4):
            an = rot + j * math.pi / 2
            p0 = X.p(wx, wy)
            p1 = X.p(wx + _cos(an) * r * 0.65 * X.fx, wy + _sin(an) * r * 0.65)
            cv.line(p0[0], p0[1], p1[0], p1[1], max(0.8, X.k * 0.05), (230, 210, 120), a)

    def d_plane(self, cv, c, X, k, col, a):
        col = c.lit(col, 1.05)
        p_tail = X.p(-2.2, -0.05)
        tail_end = (p_tail[0] - X.fx * c.w * 0.5, p_tail[1])
        for j in range(6):
            f0, f1 = j / 6.0, (j + 1) / 6.0
            cv.line(p_tail[0] + (tail_end[0] - p_tail[0]) * f0, p_tail[1], p_tail[0] + (tail_end[0] - p_tail[0]) * f1,
                    p_tail[1], max(1.0, X.k * (0.22 + 0.25 * f0)), (255, 255, 255), 0.35 * (1 - f0) * a)
        x_poly(cv, X, [(-0.3, 0.05), (0.35, 0.05), (-0.55, 0.95), (-1.0, 0.95)], shade(col, 0.78), a)
        body = []
        for i in range(25):
            f = i / 24.0
            xx = -2.25 + 4.5 * f
            hh = 0.28 * (math.sqrt(max(0.0, 1 - ((f - 0.55) / 0.55) ** 2)) if f > 0.55 else 1.0)
            if f < 0.18:
                hh = 0.28 * (0.35 + 0.65 * f / 0.18)
            body.append((xx, -hh + (0.12 if f < 0.18 else 0) * (1 - f / 0.18)))
        lower = [(x, 0.26 * (math.sqrt(max(0.0, 1 - ((x + 2.25) / 4.5 - 0.55) ** 2 / 0.3)) if x > 0 else 1.0))
                 for x, _y in body[::-1]]
        x_poly(cv, X, body + lower, col, a)
        x_poly(cv, X, [(-2.25, -0.05), (-1.7, -0.2), (-2.05, -1.05), (-2.4, -1.05)], col, a)
        x_poly(cv, X, [(-2.05, -0.6), (-1.9, -0.72), (-2.2, -1.0), (-2.38, -1.0)], (220, 60, 60), a)
        x_poly(cv, X, [(-2.1, -0.05), (-1.6, -0.05), (-2.0, 0.3), (-2.3, 0.3)], shade(col, 0.85), a)
        x_rect(cv, X, -1.6, -0.02, 1.9, 0.06, (60, 110, 200), 0.9 * a)
        for i in range(9):
            x_circle(cv, X, -1.2 + i * 0.3, -0.12, 0.055, (60, 80, 110), a)
        x_poly(cv, X, [(1.7, -0.22), (2.05, -0.2), (1.95, -0.08), (1.68, -0.08)], (60, 80, 110), a)
        x_rrect(cv, X, -0.45, 0.25, 0.1, 0.48, 0.1, shade(col, 0.7), a)
        if c.night:
            blink = 1.0 if frac(c.t * 1.2) < 0.15 else 0.0
            px, py = X.p(-0.8, 0.95)
            cv.glow(px, py, X.k * 0.4, (255, 60, 60), 0.6 * blink, steps=3)

    def d_rocket(self, cv, c, X, k, col, a):
        t = c.t
        d = self.inst[k]
        ign = 0.7
        dur = self.dur
        lift = 0.0
        if c.sky == "space":
            lift = 0.0
        elif t > ign:
            acc = 1.8 / max(0.5, (dur - ign)) ** 2 * self.spd
            lift = acc * (t - ign) ** 2
        lift_px = lift * c.h
        ox, oy = X.cx, X.cy - lift_px
        X2 = Xf(ox, oy, X.k, math.atan2(X.sa, X.ca), 1)
        if c.sky == "space":
            X2 = Xf(c.X(0.2 + 0.6 * ease(c.u)), c.Y(0.75 - 0.5 * ease(c.u)), X.k, 0.7, 1)
        # egzoz dumanı (yerde)
        if c.sky != "space":
            sm = min(1.0, t / ign) if t < ign else 1.0
            for j in range(10):
                side = -1 if j % 2 else 1
                age = frac(j / 10.0 + t * 0.35)
                sx = X.cx + side * (0.4 + age * 2.6) * X.k
                sy = X.cy - (0.2 + age * 0.8) * X.k
                cv.circle(sx, sy, X.k * (0.4 + age * 0.9), c.lit((228, 228, 232)), 0.55 * sm * (1 - age * 0.7) * a)
        on = t > ign * 0.3 or c.sky == "space"
        if on:
            fl = 0.85 + 0.15 * _sin(t * 40)
            L = (1.4 + (1.2 if t > ign else 0.4)) * fl
            for colf, w, ll, al in (((255, 120, 30), 0.5, 1.0, 0.9), ((255, 210, 80), 0.32, 0.75, 0.95),
                                    ((255, 255, 230), 0.16, 0.45, 1.0)):
                pts = [(-w, 0.05)]
                for i in range(1, 9):
                    s = i / 8.0
                    pts.append((-w * (1 - s) ** 0.7 + 0.04 * _sin(t * 50 + i), 0.05 + L * ll * s))
                for i in range(8, 0, -1):
                    s = i / 8.0
                    pts.append((w * (1 - s) ** 0.7 + 0.04 * _sin(t * 47 + i), 0.05 + L * ll * s))
                pts.append((w, 0.05))
                x_poly(cv, X2, pts, colf, al * a)
            gx, gy = X2.p(0, 0.6)
            cv.glow(gx, gy, X2.k * 1.6, (255, 150, 60), 0.45 * a, steps=4)
        prof = []
        for i in range(13):
            yy = -3.6 * i / 12.0
            f = i / 12.0
            w = 0.55 if f < 0.55 else 0.55 * math.sqrt(max(0.0, 1 - ((f - 0.55) / 0.45) ** 2))
            prof.append((w, yy))
        body = [(w, y) for w, y in prof] + [(-w, y) for w, y in prof[::-1]]
        x_poly(cv, X2, [(-0.55, -0.1), (-1.05, 0.3), (-1.05, -0.45), (-0.55, -1.15)], (210, 50, 50), a)
        x_poly(cv, X2, [(0.55, -0.1), (1.05, 0.3), (1.05, -0.45), (0.55, -1.15)], (210, 50, 50), a)
        x_poly(cv, X2, body, c.lit(col, 1.05), a)
        x_poly(cv, X2, [(w * 0.45, y) for w, y in prof] + [(w * 0.95, y) for w, y in prof[::-1]],
               shade(c.lit(col), 0.85), 0.55 * a)
        nose = [(w, y) for w, y in prof if y <= -2.55]
        x_poly(cv, X2, nose + [(-w, y) for w, y in nose[::-1]], (215, 50, 55), a)
        x_rect(cv, X2, -0.09, -0.4, 0.09, 0.3, (170, 40, 40), a)
        x_circle(cv, X2, 0, -1.95, 0.3, (200, 205, 215), a)
        x_circle(cv, X2, 0, -1.95, 0.22, (60, 130, 210), a)
        x_circle(cv, X2, -0.07, -2.02, 0.07, (220, 240, 255), 0.8 * a)
        if c.sky != "space" and 0 < t - ign < 0.8:
            c.cam.shake = (int(2 * _sin(t * 60)), int(2 * _cos(t * 53)))

    def d_boat(self, cv, c, X, k, col, a):
        t = c.t * c.speed
        wl = X.p(-3.0, 0.25)
        water_col = cv.get(int(min(c.w - 1, max(0, wl[0]))), int(min(c.h - 1, max(0, wl[1]))))
        if self.variant == "ship":
            hc = c.lit((40, 46, 64))
            x_poly(cv, X, [(-2.6, -0.7), (2.9, -0.7), (2.3, 0.35), (-2.3, 0.35)], hc, a)
            x_rect(cv, X, -2.45, 0.0, 2.45, 0.35, (170, 50, 45), a)
            x_rect(cv, X, -1.6, -1.6, 1.2, -0.7, c.lit((236, 236, 240)), a)
            x_rect(cv, X, -1.1, -2.3, 0.6, -1.6, c.lit((226, 226, 232)), a)
            for i in range(6):
                x_circle(cv, X, -1.35 + i * 0.45, -1.15, 0.11, (70, 110, 160) if not c.night else (255, 214, 130), a)
            x_rect(cv, X, -0.5, -3.0, -0.05, -2.3, (200, 60, 50), a)
            x_rect(cv, X, -0.5, -3.0, -0.05, -2.85, (40, 40, 46), a)
            for j in range(6):
                age = frac(j / 6.0 + t * 0.5)
                x_circle(cv, X, -0.3 - age * 2.6, -3.2 - age * 1.2, 0.2 + age * 0.5, c.lit((200, 200, 206)),
                         0.5 * (1 - age) * a)
        else:
            hc = c.lit(col)
            x_line(cv, X, 0.1, -0.55, 0.1, -3.3, 0.09, c.lit((90, 64, 40)), a)
            fl = 0.25 * _sin(t * 6)
            x_poly(cv, X, [(0.1, -3.3), (0.6, -3.18 + fl * 0.4), (0.1, -3.05)], (230, 60, 60), a)
            x_poly(cv, X, [(0.22, -3.15), (0.22, -0.75), (1.55, -0.75)], c.lit((250, 250, 245)), a)
            x_poly(cv, X, [(0.22, -3.15), (0.22, -0.75), (0.6, -0.75)], c.lit((225, 228, 236)), a)
            x_poly(cv, X, [(0.0, -2.95), (0.0, -0.8), (-1.25, -0.8)], c.lit((244, 240, 230)), a)
            x_poly(cv, X, [(-1.7, -0.6), (1.8, -0.6), (1.25, 0.25), (-1.35, 0.25)], hc, a)
            x_rect(cv, X, -1.6, -0.6, 1.72, -0.45, shade(hc, 1.3), a)
            x_rect(cv, X, -1.45, -0.2, 1.45, -0.1, shade(hc, 0.7), 0.7 * a)
        # suyun altında kalan gövdeyi örten dalga şeridi
        pts = [(-3.2, 0.08 + 0.04 * _sin(t * 4)), (3.4, 0.08 + 0.04 * _sin(t * 4 + 1)), (3.4, 0.6), (-3.2, 0.6)]
        x_poly(cv, X, pts, water_col, 0.92 * a)
        for side in (-1, 1):
            p = X.p(side * 2.0, 0.1)
            cv.ellipse(p[0], p[1], X.k * 0.6, X.k * 0.07, (240, 248, 255), 0.45 * a)

    def d_fish(self, cv, c, X, k, col, a):
        t = c.t * c.speed * self.spd
        d = self.inst[k]
        flap = _sin(t * 9 + d["ph"]) * 0.35
        body = c.lit(col, 1.1) if c.sky != "underwater" else col
        belly = mix(body, (255, 250, 235), 0.45)
        tail = [(-0.85, 0.0), (-1.55, -0.55 + flap * 0.6), (-1.4, 0.0 + flap * 0.4), (-1.55, 0.55 + flap * 0.6)]
        x_poly(cv, X, tail, shade(body, 0.85), a)
        x_poly(cv, X, [(-0.2, -0.38), (0.25, -0.75), (0.45, -0.35)], shade(body, 0.85), a)
        x_ellipse(cv, X, 0, 0, 1.0, 0.46, body, a)
        x_ellipse(cv, X, 0.05, 0.16, 0.75, 0.24, belly, 0.6 * a)
        if self.variant != "whale" and col[0] > 200 and col[1] < 170:
            for sx in (0.35, -0.35):
                x_ellipse(cv, X, sx, 0, 0.09, 0.42, (255, 255, 255), 0.95 * a)
        x_poly(cv, X, [(0.1, 0.25), (-0.25, 0.55 + flap * 0.2), (-0.35, 0.25)], shade(body, 0.8), a)
        x_circle(cv, X, 0.58, -0.1, 0.13, (255, 255, 255), a)
        x_circle(cv, X, 0.61, -0.1, 0.07, (20, 20, 30), a)
        if self.variant == "whale":
            for j in range(4):
                age = frac(j / 4.0 + t * 0.5)
                x_circle(cv, X, 0.3 + 0.1 * j, -0.6 - age * 1.2, 0.05 + 0.08 * age, (220, 240, 255), (1 - age) * 0.8 * a)

    def d_bird(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t * c.speed * self.spd
        if col is None:
            col = (30, 30, 40) if c.light < 0.8 or c.sky in ("sunset", "sunrise") else (50, 54, 66)
        f = _sin(t * 9 + d["ph"])
        tip = -0.55 * f
        mid = -0.3 * f - 0.08
        for side in (-1, 1):
            pts = [(0.0, 0.0), (side * 0.45, mid), (side * 1.0, tip + 0.1)]
            sm = []
            for i in range(7):
                s = i / 6.0
                q0 = (pts[0][0] * (1 - s) ** 2 + 2 * pts[1][0] * s * (1 - s) + pts[2][0] * s * s)
                q1 = (pts[0][1] * (1 - s) ** 2 + 2 * pts[1][1] * s * (1 - s) + pts[2][1] * s * s)
                sm.append(X.p(q0, q1))
            wid = [X.k * w for w in (0.22, 0.2, 0.17, 0.13, 0.09, 0.05, 0.02)]
            cv.thick_curve(sm, wid, col, a)
        x_ellipse(cv, X, 0.05, 0.05, 0.32, 0.1, col, a)
        x_circle(cv, X, 0.35, 0.0, 0.1, col, a)
        x_poly(cv, X, [(0.42, -0.02), (0.6, 0.03), (0.42, 0.06)], (230, 160, 50) if c.light > 0.7 else col, a)

    def d_butterfly(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t * c.speed
        fl = abs(_cos(t * 13 + d["ph"])) * 0.85 + 0.15
        edge = shade(col, 0.35)
        for side in (-1, 1):
            for (wx, wy, rx, ry, an) in ((0.55, -0.32, 0.6, 0.45, 0.45), (0.42, 0.28, 0.42, 0.32, -0.35)):
                x_ellipse(cv, X, side * wx * fl, wy, rx * fl, ry, edge, a, ang=side * an)
                x_ellipse(cv, X, side * wx * fl * 0.95, wy, rx * fl * 0.78, ry * 0.78, col, a, ang=side * an)
                x_circle(cv, X, side * wx * fl * 1.2, wy - 0.05, 0.08, (255, 255, 255), 0.85 * a)
        x_ellipse(cv, X, 0, 0, 0.08, 0.45, (40, 30, 30), a)
        x_line(cv, X, 0, -0.4, -0.25, -0.8, 0.03, (40, 30, 30), a)
        x_line(cv, X, 0, -0.4, 0.25, -0.8, 0.03, (40, 30, 30), a)

    def d_tree(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t
        sway = _sin(t * 1.4 + d["ph"]) * (0.04 + c.wind * 0.16)
        green = c.lit(col)
        trunk = c.lit((110, 74, 46))
        if self.variant == "pine":
            x_rect(cv, X, -0.1, -0.5, 0.1, 0.0, trunk, a)
            for i in range(4):
                yb = -0.35 - i * 0.48
                w = 0.85 - i * 0.17
                tipx = sway * (i + 1) * 0.6
                x_poly(cv, X, [(-w, yb), (w, yb), (tipx, yb - 0.85)], shade(green, 0.8 + 0.08 * i), a)
                x_poly(cv, X, [(-w * 0.2, yb), (w, yb), (tipx, yb - 0.85)], shade(green, 0.65 + 0.08 * i), 0.5 * a)
            return
        x_poly(cv, X, [(-0.13, 0.0), (0.13, 0.0), (0.08 + sway * 0.3, -1.15), (-0.08 + sway * 0.3, -1.15)], trunk, a)
        x_line(cv, X, 0.02 + sway * 0.2, -0.85, 0.35 + sway * 0.4, -1.25, 0.08, trunk, a)
        x_line(cv, X, -0.02 + sway * 0.2, -0.75, -0.32 + sway * 0.4, -1.15, 0.07, trunk, a)
        s = sway
        dark = shade(green, 0.72)
        light = shade(green, 1.18)
        blobs = [(0.0, -1.6, 0.58), (-0.48, -1.28, 0.44), (0.48, -1.28, 0.44), (-0.26, -1.98, 0.42),
                 (0.3, -1.92, 0.4), (0.0, -1.2, 0.4)]
        for bx, by, br in blobs:
            x_circle(cv, X, bx + s * (-by) * 0.5 + 0.06, by + 0.07, br, dark, a)
        for bx, by, br in blobs:
            x_circle(cv, X, bx + s * (-by) * 0.5, by, br * 0.92, green, a)
        for bx, by, br in blobs[:5]:
            x_circle(cv, X, bx + s * (-by) * 0.5 - br * 0.25, by - br * 0.28, br * 0.45, light, 0.55 * a)

    def d_flower(self, cv, c, X, k, col, a):
        d = self.inst[k]
        u = c.u - 0.07 * k
        grow = ease(u / 0.45)
        bloom = ease_back((u - 0.35) / 0.35) if u > 0.35 else 0.0
        if self.dur > 6:
            grow = ease(c.t / 2.5 - 0.1 * k)
            bloom = ease_back((c.t - 1.6 - 0.1 * k) / 1.4) if c.t > 1.6 + 0.1 * k else 0.0
        H = 2.0 * max(0.05, grow)
        sway = _sin(c.t * 1.6 + d["ph"]) * (0.06 + c.wind * 0.2)
        stem = c.lit((60, 150, 70))
        pts = []
        wid = []
        for i in range(8):
            s = i / 7.0
            pts.append(X.p(sway * s * s, -H * s))
            wid.append(X.k * 0.11)
        cv.thick_curve(pts, wid, stem, a)
        if grow > 0.4:
            lg = min(1.0, (grow - 0.4) / 0.4)
            x_ellipse(cv, X, -0.28 * lg, -H * 0.38, 0.3 * lg, 0.11 * lg, stem, a, ang=0.5)
            x_ellipse(cv, X, 0.28 * lg, -H * 0.55, 0.28 * lg, 0.1 * lg, stem, a, ang=-0.5)
        hx, hy = sway, -H
        if bloom > 0:
            n = 7
            pc = c.lit(col, 1.05)
            for i in range(n):
                an = i * TAU / n + c.t * 0.2
                px = hx + _cos(an) * 0.42 * bloom
                py = hy + _sin(an) * 0.42 * bloom
                x_ellipse(cv, X, px, py, 0.36 * bloom, 0.2 * bloom, shade(pc, 0.85), a, ang=an)
                x_ellipse(cv, X, px * 0.98 + hx * 0.02, py, 0.3 * bloom, 0.15 * bloom, pc, a, ang=an)
            x_circle(cv, X, hx, hy, 0.2 * bloom, (250, 200, 60), a)
            x_circle(cv, X, hx - 0.05, hy - 0.05, 0.1 * bloom, (255, 235, 140), a)
        else:
            x_ellipse(cv, X, hx, hy, 0.12, 0.2, c.lit((80, 160, 80)), a)

    def d_house(self, cv, c, X, k, col, a):
        t = c.t
        wall = c.lit(col)
        roofs = [(176, 62, 52), (90, 90, 110), (150, 90, 50), (60, 110, 160)]
        roof = c.lit(roofs[k % len(roofs)] if self.spec.color is None or k else (176, 62, 52))
        x_rect(cv, X, 0.48, -2.05, 0.74, -1.4, c.lit((140, 70, 60)), a)
        x_rect(cv, X, -1.0, -1.35, 1.0, 0.0, wall, a)
        x_rect(cv, X, 0.35, -1.35, 1.0, 0.0, shade(wall, 0.86), a)
        x_poly(cv, X, [(-1.25, -1.28), (1.25, -1.28), (0.0, -2.25)], roof, a)
        x_poly(cv, X, [(0.0, -2.25), (1.25, -1.28), (0.55, -1.28)], shade(roof, 0.8), a)
        x_line(cv, X, -1.25, -1.28, 1.25, -1.28, 0.06, shade(roof, 0.6), a)
        x_rect(cv, X, -0.22, -0.75, 0.22, 0.0, c.lit((120, 76, 46)), a)
        x_circle(cv, X, 0.12, -0.36, 0.035, (230, 200, 90), a)
        night = c.night or c.light < 0.55
        wcol = (255, 214, 120) if night else c.lit((168, 212, 240))
        for wx in (-0.62, 0.62):
            x_rect(cv, X, wx - 0.22, -1.05, wx + 0.22, -0.62, (250, 250, 250), a)
            x_rect(cv, X, wx - 0.18, -1.01, wx + 0.18, -0.66, wcol, a)
            x_line(cv, X, wx, -1.01, wx, -0.66, 0.03, (250, 250, 250), a, False)
            x_line(cv, X, wx - 0.18, -0.835, wx + 0.18, -0.835, 0.03, (250, 250, 250), a, False)
            if night:
                px, py = X.p(wx, -0.83)
                cv.glow(px, py, X.k * 0.6, (255, 200, 110), 0.35 * a, steps=3)
        for j in range(6):
            age = frac(j / 6.0 + t * 0.25 + k * 0.3)
            x_circle(cv, X, 0.61 + age * 0.7 + 0.1 * _sin(age * 6 + k), -2.15 - age * 1.6, 0.12 + 0.3 * age,
                     c.lit((205, 205, 210)), 0.45 * (1 - age) * a)

    def d_heart(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t * self.spd
        p = frac(t * 1.1 + d["r"] * (1 if self.n > 1 else 0))
        beat = math.exp(-((p - 0.1) / 0.06) ** 2) + 0.6 * math.exp(-((p - 0.32) / 0.06) ** 2)
        s = 1.0 + 0.13 * beat
        pts = []
        for i in range(40):
            tt = TAU * i / 40
            hx = 16 * _sin(tt) ** 3
            hy = -(13 * _cos(tt) - 5 * _cos(2 * tt) - 2 * _cos(3 * tt) - _cos(4 * tt))
            pts.append((hx / 17.0 * s, hy / 17.0 * s - 0.05))
        cx, cy = X.p(0, 0)
        cv.glow(cx, cy, X.k * 1.9 * s, mix(col, (255, 120, 170), 0.4), 0.3 * a * (0.7 + 0.3 * beat), steps=5)
        x_poly(cv, X, pts, col, a)
        x_poly(cv, X, [(x * 0.8 + 0.05, y * 0.8 + 0.1) for x, y in pts], shade(col, 0.82), 0.45 * a)
        x_ellipse(cv, X, -0.42 * s, -0.42 * s, 0.2 * s, 0.13 * s, (255, 255, 255), 0.45 * a, ang=-0.6)

    def d_star(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t
        tw = 1.0 + 0.08 * _sin(t * 4 + d["ph"])
        pts = []
        for i in range(10):
            r = (1.0 if i % 2 == 0 else 0.45) * tw
            an = -math.pi / 2 + i * math.pi / 5
            pts.append((_cos(an) * r, _sin(an) * r))
        cx, cy = X.p(0, 0)
        cv.glow(cx, cy, X.k * 2.0, mix(col, (255, 255, 220), 0.3), 0.32 * a, steps=5)
        x_poly(cv, X, pts, col, a)
        x_poly(cv, X, [(x * 0.55, y * 0.55 - 0.04) for x, y in pts], shade(col, 1.25), 0.6 * a)
        for j in range(4):
            gp = frac(t * 0.8 + j * 0.25 + d["r"])
            if gp < 0.5:
                an = j * 1.7 + d["ph"]
                gx, gy = X.p(_cos(an) * 1.45, _sin(an) * 1.45)
                r = X.k * 0.18 * _sin(gp / 0.5 * math.pi)
                cv.line(gx - r, gy, gx + r, gy, max(0.8, r * 0.25), (255, 255, 240), a)
                cv.line(gx, gy - r, gx, gy + r, max(0.8, r * 0.25), (255, 255, 240), a)

    def d_planet(self, cv, c, X, k, col, a):
        rot = c.t * 0.35 * self.spd
        cx, cy = X.cx, X.cy
        R = X.k
        if self.variant == "earth":
            draw_earth(cv, cx, cy, R, rot, self.earth, a)
            return
        base = self.spec.color or ((200, 100, 60) if self.variant == "mars" else (214, 170, 120))
        ring = self.variant == "saturn" or (self.variant == "" and self.spec.color is None and k % 2 == 0)
        draw_planet(cv, cx, cy, R, rot, base, ring, a, mars=self.variant == "mars")

    def d_stickman(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t * c.speed * self.spd
        walking = self.mode == "cross_ground" or "walk" in self.motions
        if col == DEFAULT_COLOR["stickman"] and (c.night or c.light < 0.5 or c.sky in ("studio", "space")):
            col = (240, 240, 244)
        ph = t * TAU * 1.5 + d["ph"]
        lw = 0.13
        bob = -0.05 * abs(_sin(ph)) if walking else 0.0
        hip = (0.0, -1.0 + bob)
        sh = (0.0, -1.62 + bob)
        if walking:
            for s in (1, -1):
                th = 0.5 * _sin(ph) * s
                knee = (hip[0] + 0.5 * _sin(th), hip[1] + 0.5 * _cos(th))
                th2 = th - 0.6 * max(0.0, _sin(ph * 1.0 * s + 1.2))
                foot = (knee[0] + 0.5 * _sin(th2), knee[1] + 0.5 * _cos(th2))
                x_line(cv, X, hip[0], hip[1], knee[0], knee[1], lw, col, a)
                x_line(cv, X, knee[0], knee[1], foot[0], foot[1], lw, col, a)
                al = -0.6 * _sin(ph) * s
                el = (sh[0] + 0.4 * _sin(al), sh[1] + 0.4 * _cos(al))
                hand = (el[0] + 0.36 * _sin(al + 0.5), el[1] + 0.36 * _cos(al + 0.5))
                x_line(cv, X, sh[0], sh[1], el[0], el[1], lw, col, a)
                x_line(cv, X, el[0], el[1], hand[0], hand[1], lw, col, a)
        else:
            dance = "dance" in self.motions
            for s in (1, -1):
                x_line(cv, X, hip[0], hip[1], 0.28 * s, -0.5, lw, col, a)
                x_line(cv, X, 0.28 * s, -0.5, 0.32 * s, 0.0, lw, col, a)
            wave = _sin(t * 7) * 0.5
            x_line(cv, X, sh[0], sh[1], -0.45, -1.15 if not dance else -2.0 - wave * 0.2, lw, col, a)
            x_line(cv, X, sh[0], sh[1], 0.45, -2.05 + wave * 0.15, lw, col, a)
            x_line(cv, X, 0.45, -2.05 + wave * 0.15, 0.62 + wave * 0.3, -2.45, lw, col, a)
        x_line(cv, X, hip[0], hip[1], sh[0], sh[1] - 0.05, lw * 1.1, col, a)
        x_circle(cv, X, 0.0, sh[1] - 0.38, 0.26, col, a)
        gx, gy = X.p(0, 0.02)
        cv.ellipse(gx, gy, X.k * 0.45, X.k * 0.08, (0, 0, 0), 0.22 * a)

    def d_clock(self, cv, c, X, k, col, a):
        t = c.t
        cx, cy = X.cx, X.cy
        R = X.k
        cv.circle(cx + R * 0.06, cy + R * 0.09, R * 1.02, (0, 0, 0), 0.3 * a)
        cv.circle(cx, cy, R, (70, 74, 92), a)
        cv.circle(cx, cy, R * 0.9, col, a)
        cv.circle(cx - R * 0.05, cy - R * 0.06, R * 0.82, shade(col, 1.04), 0.5 * a)
        for i in range(60):
            an = i * TAU / 60
            r0 = 0.8 if i % 5 == 0 else 0.84
            p0 = (cx + _cos(an) * R * r0, cy + _sin(an) * R * r0)
            p1 = (cx + _cos(an) * R * 0.87, cy + _sin(an) * R * 0.87)
            cv.line(p0[0], p0[1], p1[0], p1[1], max(0.8, R * (0.045 if i % 5 == 0 else 0.015)), (40, 42, 52), a)
        if R > 30:
            for i, txt in ((0, "12"), (3, "3"), (6, "6"), (9, "9")):
                an = -math.pi / 2 + i * TAU / 12
                draw_text(cv, txt, cx + _cos(an) * R * 0.64, cy + _sin(an) * R * 0.64, R * 0.16, (40, 42, 52), a)
        minutes = 10 + t * 60.0 * self.spd / max(1.0, self.dur) * (self.dur / 4.0) * 3.75
        hours = 10 + minutes / 60.0
        sec = math.floor(t * 2) * 6 + 6 * ease_back(min(1.0, frac(t * 2) * 5)) - 6
        for val, per, ln, w, cc in ((hours, 12, 0.5, 0.075, (35, 37, 46)), (minutes, 60, 0.74, 0.05, (35, 37, 46))):
            an = -math.pi / 2 + (val % per) / per * TAU
            dx, dy = _cos(an), _sin(an)
            nx, ny = -dy, dx
            pts = [(cx - dx * R * 0.1 + nx * R * w, cy - dy * R * 0.1 + ny * R * w),
                   (cx + dx * R * ln, cy + dy * R * ln),
                   (cx - dx * R * 0.1 - nx * R * w, cy - dy * R * 0.1 - ny * R * w)]
            cv.poly(pts, cc, a)
        an = -math.pi / 2 + math.radians(sec)
        cv.line(cx - _cos(an) * R * 0.18, cy - _sin(an) * R * 0.18, cx + _cos(an) * R * 0.82,
                cy + _sin(an) * R * 0.82, max(0.8, R * 0.022), (220, 40, 40), a)
        cv.circle(cx, cy, R * 0.06, (220, 40, 40), a)
        cv.circle(cx, cy, R * 0.025, (250, 250, 250), a)

    def d_robot(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t * c.speed * self.spd
        walking = self.mode == "cross_ground" or "walk" in self.motions
        body = c.lit(col, 1.05)
        dark = shade(body, 0.62)
        ph = t * TAU * 1.4 + d["ph"]
        lift = (0.12 * max(0.0, _sin(ph)), 0.12 * max(0.0, -_sin(ph))) if walking else (0.0, 0.0)
        bob = -0.04 * abs(_sin(ph)) if walking else 0.03 * _sin(t * 2)
        for s, lf in ((-1, lift[0]), (1, lift[1])):
            x_rect(cv, X, s * 0.36 - 0.12, -0.85 + bob, s * 0.36 + 0.12, -0.12 - lf, dark, a)
            x_rrect(cv, X, s * 0.36 - 0.2, -0.16 - lf, s * 0.36 + 0.22, 0.0 - lf, 0.06, shade(body, 0.5), a)
        x_rrect(cv, X, -0.62, -1.95 + bob, 0.62, -0.8 + bob, 0.12, body, a)
        x_rrect(cv, X, -0.4, -1.72 + bob, 0.4, -1.05 + bob, 0.06, shade(body, 0.75), a)
        for i, lc in enumerate(((255, 80, 80), (255, 210, 60), (80, 230, 120))):
            on = int(t * 3 + i) % 3 == 0
            x_circle(cv, X, -0.22 + i * 0.22, -1.52 + bob, 0.07, lc if on else shade(lc, 0.35), a)
        x_rect(cv, X, -0.28, -1.3 + bob, 0.28, -1.22 + bob, (40, 44, 56), a)
        # kollar
        for s in (-1, 1):
            if walking:
                an = 0.5 * _sin(ph) * s
            elif s == 1 and "dance" not in self.motions:
                an = -2.4 + 0.45 * _sin(t * 6)
            elif "dance" in self.motions:
                an = -2.6 * (0.5 + 0.5 * _sin(t * 5 + s))
            else:
                an = 0.12 * _sin(t * 2)
            shx, shy = s * 0.72, -1.82 + bob
            ex = shx + _sin(an) * 0.55 * s
            ey = shy + _cos(an) * 0.55
            x_line(cv, X, shx, shy, ex, ey, 0.17, dark, a)
            x_circle(cv, X, ex, ey, 0.15, shade(body, 0.85), a)
        x_rect(cv, X, -0.12, -2.08 + bob, 0.12, -1.93 + bob, dark, a)
        x_rrect(cv, X, -0.45, -2.62 + bob, 0.45, -2.05 + bob, 0.1, body, a)
        blink = 0.15 if frac(t * 0.45 + d["r"]) < 0.06 else 1.0
        for s in (-1, 1):
            ex, ey = X.p(s * 0.19, -2.36 + bob)
            cv.glow(ex, ey, X.k * 0.22, (80, 230, 255), 0.5 * a * blink, steps=3)
            x_ellipse(cv, X, s * 0.19, -2.36 + bob, 0.09, 0.09 * blink, (170, 250, 255), a)
        for i in range(3):
            x_line(cv, X, -0.18 + i * 0.18, -2.17 + bob, -0.18 + i * 0.18, -2.11 + bob, 0.035, dark, a, False)
        x_line(cv, X, 0, -2.62 + bob, 0, -2.92 + bob, 0.04, dark, a)
        tip = 1.0 if frac(t * 1.1) < 0.5 else 0.3
        px, py = X.p(0, -2.97 + bob)
        cv.glow(px, py, X.k * 0.2, (255, 60, 60), 0.6 * tip * a, steps=3)
        x_circle(cv, X, 0, -2.97 + bob, 0.07, (255, 90, 90), a)
        gx, gy = X.p(0, 0.02)
        cv.ellipse(gx, gy, X.k * 0.7, X.k * 0.08, (0, 0, 0), 0.25 * a)

    def d_cat(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t
        body = col
        dark = shade(body, 0.7)
        light = mix(body, (255, 245, 230), 0.5)
        sway = _sin(t * 2.2 + d["ph"])
        pts = []
        wid = []
        for i in range(12):
            s = i / 11.0
            pts.append(X.p(0.45 + 0.5 * s + 0.25 * sway * s * s, -0.12 - 1.1 * s * s + 0.15 * sway * s))
            wid.append(X.k * (0.2 - 0.1 * s))
        cv.thick_curve(pts, wid, body, a)
        gx, gy = X.p(0, 0.02)
        cv.ellipse(gx, gy, X.k * 0.7, X.k * 0.09, (0, 0, 0), 0.22 * a)
        x_ellipse(cv, X, 0, -0.6, 0.56, 0.62, body, a)
        x_ellipse(cv, X, 0, -0.5, 0.3, 0.42, light, a)
        for s in (-1, 1):
            x_ellipse(cv, X, s * 0.22, -0.06, 0.16, 0.09, light, a)
        tilt = 0.06 * _sin(t * 0.9 + d["ph"])
        H = Xf(*X.p(0, -1.42), X.k, tilt + (math.atan2(X.sa, X.ca) if X.rot else 0.0), X.fx)
        twitch = 0.08 * max(0.0, _sin(t * 3.0 + d["ph"])) ** 8
        for s in (-1, 1):
            x_poly(cv, H, [(s * 0.42, -0.18), (s * 0.1, -0.4), (s * (0.4 + twitch), -0.72)], body, a)
            x_poly(cv, H, [(s * 0.36, -0.24), (s * 0.17, -0.38), (s * (0.36 + twitch), -0.58)], (245, 160, 170), a)
        x_ellipse(cv, H, 0, 0, 0.48, 0.42, body, a)
        if col[0] > 180 and col[1] > 100 and col[2] < 120:
            for s in (-1, 0, 1):
                x_line(cv, H, s * 0.12, -0.38, s * 0.1, -0.22, 0.05, dark, 0.8 * a)
        blink = 0.12 if frac(t * 0.35 + d["r"]) < 0.05 else 1.0
        for s in (-1, 1):
            x_ellipse(cv, H, s * 0.18, -0.04, 0.1, 0.12 * blink, (120, 200, 90), a)
            x_ellipse(cv, H, s * 0.18, -0.04, 0.035, 0.1 * blink, (20, 20, 20), a)
        x_poly(cv, H, [(-0.06, 0.1), (0.06, 0.1), (0.0, 0.17)], (240, 130, 150), a)
        x_line(cv, H, 0, 0.17, -0.07, 0.24, 0.025, dark, a, False)
        x_line(cv, H, 0, 0.17, 0.07, 0.24, 0.025, dark, a, False)
        for s in (-1, 1):
            for j in (-1, 0, 1):
                x_line(cv, H, s * 0.15, 0.15 + j * 0.03, s * 0.55, 0.1 + j * 0.09, 0.015, (250, 250, 250), 0.8 * a, False)

    def d_dog(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t
        body = col
        light = mix(body, (255, 245, 230), 0.5)
        wag = _sin(t * 12 + d["ph"])
        x_line(cv, X, 0.45, -0.3, 0.8 + 0.2 * wag, -0.85, 0.14, body, a)
        gx, gy = X.p(0, 0.02)
        cv.ellipse(gx, gy, X.k * 0.7, X.k * 0.09, (0, 0, 0), 0.22 * a)
        x_ellipse(cv, X, 0, -0.6, 0.58, 0.62, body, a)
        x_ellipse(cv, X, 0, -0.5, 0.3, 0.42, light, a)
        for s in (-1, 1):
            x_ellipse(cv, X, s * 0.24, -0.06, 0.17, 0.1, light, a)
        H = Xf(*X.p(0, -1.45), X.k, 0.08 * _sin(t * 1.3), X.fx)
        for s in (-1, 1):
            x_ellipse(cv, H, s * 0.45, 0.05, 0.16, 0.36, shade(body, 0.65), a, ang=s * 0.3)
        x_ellipse(cv, H, 0, 0, 0.45, 0.42, body, a)
        x_ellipse(cv, H, 0, 0.2, 0.25, 0.18, light, a)
        x_ellipse(cv, H, 0, 0.12, 0.09, 0.06, (30, 26, 26), a)
        tongue = 0.06 + 0.03 * _sin(t * 10)
        x_ellipse(cv, H, 0.0, 0.34, 0.07, tongue, (235, 110, 120), a)
        blink = 0.12 if frac(t * 0.3 + d["r"]) < 0.05 else 1.0
        for s in (-1, 1):
            x_ellipse(cv, H, s * 0.17, -0.08, 0.07, 0.08 * blink, (30, 26, 26), a)
            x_circle(cv, H, s * 0.15, -0.1, 0.025, (255, 255, 255), a)

    def d_balloon(self, cv, c, X, k, col, a):
        d = self.inst[k]
        t = c.t
        sway = _sin(t * 1.8 + d["ph"])
        pts = []
        for i in range(10):
            s = i / 9.0
            pts.append(X.p(0.12 * _sin(s * 6 + t * 3 + d["ph"]) * s + sway * 0.1 * s, 0.15 + 1.6 * s))
        cv.polyline(pts, max(0.8, X.k * 0.03), (230, 230, 230), 0.9 * a, joints=False)
        x_poly(cv, X, [(-0.1, 0.16), (0.1, 0.16), (0.0, 0.0)], shade(col, 0.8), a)
        x_ellipse(cv, X, 0, -1.0, 0.8, 1.0, col, a)
        x_ellipse(cv, X, 0.12, -0.9, 0.62, 0.86, shade(col, 0.85), 0.5 * a)
        x_ellipse(cv, X, -0.32, -1.45, 0.16, 0.26, (255, 255, 255), 0.55 * a, ang=0.4)

    def d_shape(self, cv, c, X, k, col, a):
        v = self.variant
        if v == "circle" or v == "":
            pts = [(_cos(i * TAU / 40), _sin(i * TAU / 40)) for i in range(40)]
        elif v == "triangle":
            pts = [(_cos(-math.pi / 2 + i * TAU / 3) * 1.1, _sin(-math.pi / 2 + i * TAU / 3) * 1.1 + 0.15) for i in range(3)]
        elif v == "hexagon":
            pts = [(_cos(i * TAU / 6), _sin(i * TAU / 6)) for i in range(6)]
        else:
            pts = [(-0.85, -0.85), (0.85, -0.85), (0.85, 0.85), (-0.85, 0.85)]
        cx, cy = X.p(0, 0)
        cv.glow(cx, cy, X.k * 1.8, col, 0.25 * a, steps=4)
        x_poly(cv, X, [(x * 1.06, y * 1.06) for x, y in pts], shade(col, 1.35), a)
        x_poly(cv, X, pts, col, a)
        x_poly(cv, X, [(x * 0.62 - 0.08, y * 0.62 - 0.08) for x, y in pts], shade(col, 1.15), 0.6 * a)

    def d_sun(self, cv, c, X, k, col, a):
        t = c.t
        cx, cy, R = X.cx, X.cy, X.k
        for i in range(12):
            an = i * TAU / 12 + t * 0.4
            p0 = (cx + _cos(an - 0.12) * R * 1.25, cy + _sin(an - 0.12) * R * 1.25)
            p1 = (cx + _cos(an) * R * (1.75 + 0.1 * _sin(t * 3 + i)), cy + _sin(an) * R * (1.75 + 0.1 * _sin(t * 3 + i)))
            p2 = (cx + _cos(an + 0.12) * R * 1.25, cy + _sin(an + 0.12) * R * 1.25)
            cv.poly([p0, p1, p2], col, 0.8 * a)
        draw_sun(cv, c, cx, cy, R, warm=c.sky in ("sunset", "sunrise"))
        c.sun = (cx / c.w, cy / c.h, R / c.s)

    def d_moon(self, cv, c, X, k, col, a):
        draw_moon(cv, c, X.cx, X.cy, X.k)
        c.sun = (X.cx / c.w, X.cy / c.h, X.k / c.s)


# ---------------------------------------------------------------- gezegenler
def _make_earth(rng: random.Random):
    blobs = []
    for _ in range(8):
        lon = rng.random() * TAU
        lat = rng.uniform(-1.0, 1.0)
        rad = rng.uniform(0.25, 0.55)
        pts = []
        n = 16
        for i in range(n):
            th = TAU * i / n
            rr = rad * rng.uniform(0.6, 1.25)
            pts.append((lon + rr * _cos(th) / max(0.3, _cos(lat)), max(-1.45, min(1.45, lat + rr * _sin(th) * 0.8))))
        blobs.append((pts, rng.choice([(78, 160, 76), (96, 168, 80), (150, 150, 90)])))
    clouds = []
    for _ in range(7):
        lon = rng.random() * TAU
        lat = rng.uniform(-1.1, 1.1)
        clouds.append((lon, lat, rng.uniform(0.12, 0.3)))
    return blobs, clouds


def _proj(lon: float, lat: float, rot: float):
    lam = lon + rot
    cl = _cos(lat)
    x = cl * _sin(lam)
    z = cl * _cos(lam)
    y = -_sin(lat)
    if z < 0:
        n = math.sqrt(x * x + y * y) or 1.0
        x, y = x / n, y / n
    return x, y, z


def _shade_sphere(cv: Canvas, cx: float, cy: float, R: float, a: float, k: float = 0.25) -> None:
    """Sağ tarafa gece gölgesi (terminatör) ve sol üst parlaklık."""
    y0 = max(0, int(cy - R))
    y1 = min(cv.h, int(cy + R) + 1)
    for y in range(y0, y1):
        dy = y + 0.5 - cy
        q = R * R - dy * dy
        if q <= 0:
            continue
        hw = math.sqrt(q)
        cv.aspan(cx + k * hw, cx + hw, y, (6, 8, 22), 0.55 * a)
        cv.aspan(cx + (k - 0.25) * hw, cx + k * hw, y, (6, 8, 22), 0.25 * a)
        cv.aspan(cx - hw, cx - 0.55 * hw, y, (255, 255, 255), 0.06 * a)


def draw_earth(cv: Canvas, cx: float, cy: float, R: float, rot: float, data, a: float = 1.0) -> None:
    blobs, clouds = data
    cv.glow(cx, cy, R * 1.35, (90, 160, 255), 0.35 * a, steps=5)
    cv.circle(cx, cy, R, (28, 86, 178), a)
    cv.circle(cx - R * 0.2, cy - R * 0.2, R * 0.75, (44, 112, 204), 0.5 * a)
    for pts, col in blobs:
        pr = [_proj(lo, la, rot) for lo, la in pts]
        if all(p[2] < 0 for p in pr):
            continue
        cv.poly([(cx + x * R * 0.995, cy + y * R * 0.995) for x, y, _z in pr], col, a)
    # kutup başlıkları
    for y in range(max(0, int(cy - R)), min(cv.h, int(cy + R) + 1)):
        dy = (y + 0.5 - cy) / R
        if abs(dy) > 0.9:
            hw = R * math.sqrt(max(0.0, 1 - dy * dy))
            cv.aspan(cx - hw, cx + hw, y, (240, 246, 255), 0.9 * a)
    for lon, lat, r in clouds:
        x, y, z = _proj(lon, lat, rot * 1.3)
        if z > 0.1:
            cv.ellipse(cx + x * R, cy + y * R, R * r * (0.4 + 0.6 * z), R * r * 0.45, (255, 255, 255), 0.55 * a)
    _shade_sphere(cv, cx, cy, R, a)
    cv.ring(cx, cy, R * 1.02, R * 0.97, (150, 200, 255), 0.5 * a)


def draw_planet(cv: Canvas, cx: float, cy: float, R: float, rot: float, base, ring: bool, a: float = 1.0,
                mars: bool = False) -> None:
    tilt = 0.32
    if ring:
        cv.ring(cx, cy, R * 2.05, R * 1.45, shade(base, 1.15), 0.75 * a, ymax=cy, sy=tilt)
    cv.glow(cx, cy, R * 1.3, shade(base, 1.2), 0.2 * a, steps=4)
    y0 = max(0, int(cy - R))
    y1 = min(cv.h, int(cy + R) + 1)
    for y in range(y0, y1):
        dy = (y + 0.5 - cy) / R
        q = 1 - dy * dy
        if q <= 0:
            continue
        hw = R * math.sqrt(q)
        band = _sin(dy * (9 if not mars else 4) + 0.6 * _sin(dy * 23)) * 0.5 + 0.5
        col = mix(shade(base, 0.82), shade(base, 1.12), band)
        cv.aspan(cx - hw, cx + hw, y, col, a)
    sx = _sin(rot * 1.0)
    if _cos(rot) > 0:
        cv.ellipse(cx + sx * R * 0.6, cy + R * 0.25, R * 0.16 * _cos(rot), R * 0.09, shade(base, 0.7), 0.8 * a)
    if mars:
        for y in range(y0, y1):
            dy = (y + 0.5 - cy) / R
            if dy < -0.88:
                hw = R * math.sqrt(max(0.0, 1 - dy * dy))
                cv.aspan(cx - hw, cx + hw, y, (245, 240, 235), 0.9 * a)
    _shade_sphere(cv, cx, cy, R, a, 0.3)
    if ring:
        cv.ring(cx, cy, R * 2.05, R * 1.45, shade(base, 1.15), 0.8 * a, ymin=cy, sy=tilt)
        cv.ring(cx, cy, R * 1.78, R * 1.7, shade(base, 0.7), 0.6 * a, ymin=cy, sy=tilt)
