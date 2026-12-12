"""nexus/video/effects.py — hava ve parçacık efektleri (yağmur, kar, şimşek, sis, gökkuşağı,
bulutlar, havai fişek, ateş, duman, baloncuk, konfeti, yıldız kayması, kuzey ışıkları, yapraklar).

Her parçacığın konumu zamanın kapalı bir fonksiyonudur (benzetim adımı yok): herhangi bir
kare tek başına ve belirlenimci olarak çizilebilir.
"""

from __future__ import annotations

import math
import random
from typing import List, Tuple

from .canvas import Canvas, curve_table, hsv, mix, shade
from .world import TAU, Ctx, Element, ease, frac, hash01

_sin = math.sin
_cos = math.cos


class Rain(Element):
    z = 7.0

    def __init__(self, c: Ctx, heavy: bool = False) -> None:
        rng = random.Random(c.seed * 61 + 1)
        n = int(c.w * c.h / (260 if heavy else 420)) + 20
        self.drops = [(rng.random(), rng.random(), rng.uniform(0.75, 1.3)) for _ in range(n)]
        self.splash = [(rng.random(), rng.random()) for _ in range(max(6, n // 8))]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        slant = 0.18 + c.wind * 0.5
        col = (196, 210, 232) if not c.night else (150, 168, 210)
        L = 0.055
        w, h = c.w, c.h
        lw = max(0.9, c.s / 220.0)
        for x, y0, sp in self.drops:
            y = frac(y0 + t * 1.5 * sp) * 1.15 - 0.08
            xx = frac(x - y * slant * 0.6 + 0.3) * 1.1 - 0.05
            px, py = xx * w, y * h
            ln = L * h * sp
            cv.line(px, py, px + slant * ln * 0.6, py - ln, lw, col, 0.38 + 0.2 * (sp - 0.75))
        gy = c.Y(c.stage + 0.04)
        for x, ph in self.splash:
            a = frac(ph + t * 2.2)
            px = x * w
            py = gy + (ph - 0.5) * c.h * 0.1
            cv.ring(px, py, c.S(0.01 + 0.03 * a), c.S(0.006 + 0.03 * a) * 0.8, col, 0.5 * (1 - a), sy=0.35)


class Snow(Element):
    z = 7.0

    def __init__(self, c: Ctx, heavy: bool = False) -> None:
        rng = random.Random(c.seed * 67 + 3)
        n = int(c.w * c.h / (300 if heavy else 520)) + 24
        self.flakes = [(rng.random(), rng.random(), rng.random() ** 1.5, rng.random() * TAU) for _ in range(n)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t * c.speed
        w, h = c.w, c.h
        k = c.s / 180.0
        for x0, y0, d, ph in self.flakes:
            y = frac(y0 + t * (0.05 + 0.13 * d)) * 1.1 - 0.05
            x = frac(x0 + _sin(t * (0.8 + d) + ph) * 0.015 + c.wind * t * 0.08 * (0.5 + d))
            r = (0.55 + 1.9 * d) * k
            cv.circle(x * w, y * h, r, (255, 255, 255), 0.55 + 0.45 * d)


class StormClouds(Element):
    z = 1.5

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 71 + 5)
        self.puffs = [(rng.uniform(-0.1, 1.1), rng.uniform(-0.05, 0.2), rng.uniform(0.08, 0.18)) for _ in range(22)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        dr = c.t * 0.01
        base = shade((70, 74, 86), 0.5 + 0.6 * c.light)
        for x, y, r in self.puffs:
            px = c.X(frac(x + dr + 0.1) * 1.2 - 0.1, 0.4)
            cv.circle(px, c.Y(y), c.S(r), base, 0.92)
            cv.circle(px, c.Y(y - r * 0.25), c.S(r * 0.8), shade(base, 1.18), 0.6)


class Lightning(Element):
    z = 7.5

    def __init__(self, c: Ctx, dur: float) -> None:
        rng = random.Random(c.seed * 73 + 7)
        n = max(1, int(dur / 1.6 + 0.5))
        self.strikes = []
        for k in range(n):
            t0 = (k + 0.25 + rng.random() * 0.5) * dur / n
            x0 = rng.uniform(0.15, 0.85)
            pts = [(x0, -0.02)]
            x = x0
            y = -0.02
            target = c.stage - 0.1 + rng.uniform(-0.1, 0.1)
            steps = 12
            branches = []
            for i in range(steps):
                y += (target + 0.02) / steps
                x += rng.uniform(-0.035, 0.035)
                pts.append((x, y))
                if rng.random() < 0.25 and i < steps - 3:
                    bx, by = x, y
                    br = [(bx, by)]
                    for _ in range(4):
                        bx += rng.uniform(-0.04, 0.04) + 0.02 * rng.choice([-1, 1])
                        by += 0.04
                        br.append((bx, by))
                    branches.append(br)
            self.strikes.append((t0, pts, branches))

    def draw(self, cv: Canvas, c: Ctx) -> None:
        flash = 0.0
        for t0, pts, branches in self.strikes:
            dt = c.t - t0
            if 0 <= dt < 0.32:
                vis = 1.0 if dt < 0.08 or 0.14 < dt < 0.2 else 0.35
                sc = [(c.X(x, 0.5), c.Y(y)) for x, y in pts]
                cv.polyline(sc, c.S(0.03), (150, 170, 255), 0.25 * vis, joints=False)
                cv.polyline(sc, c.S(0.012), (210, 220, 255), 0.6 * vis, joints=False)
                cv.polyline(sc, max(1.0, c.S(0.004)), (255, 255, 255), vis, joints=False)
                for br in branches:
                    bs = [(c.X(x, 0.5), c.Y(y)) for x, y in br]
                    cv.polyline(bs, max(0.8, c.S(0.003)), (230, 235, 255), 0.7 * vis, joints=False)
                flash = max(flash, (1 - dt / 0.32) * (0.55 if dt < 0.1 else 0.3))
        if flash > 0.02:
            f = round(flash, 2)
            cv.map_all(curve_table(("flash", f), lambda v, f=f: v + (255 - v) * f))


class Fog(Element):
    z = 7.2

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 79 + 2)
        self.blobs = [(rng.random(), rng.uniform(c.horizon - 0.15, 1.0), rng.uniform(0.18, 0.4),
                       rng.uniform(0.03, 0.07), rng.uniform(0.5, 1.5)) for _ in range(14)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        col = mix(c.sky_color(c.horizon), (225, 230, 236), 0.6)
        col = shade(col, 0.6 + 0.5 * c.light)
        cv.hband(c.Y(c.horizon - 0.12), c.h, col, 0.22, soft=c.h * 0.12)
        for x, y, rx, ry, sp in self.blobs:
            xx = frac(x + c.t * 0.015 * sp) * 1.6 - 0.3
            cv.ellipse(c.X(xx, 0.8), c.Y(y), c.S(rx), c.S(ry), col, 0.16)


class Wind(Element):
    z = 7.1

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 83 + 4)
        self.streaks = [(rng.random(), rng.uniform(0.05, 0.85), rng.uniform(0.7, 1.4)) for _ in range(10)]
        self.leaves = [(rng.random(), rng.random(), rng.random() * TAU,
                        rng.choice([(120, 170, 60), (200, 160, 40), (220, 110, 40)])) for _ in range(8)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t * c.speed
        for x, y, sp in self.streaks:
            xx = frac(x + t * 0.5 * sp) * 1.6 - 0.3
            pts = []
            for k in range(8):
                f = k / 7.0
                pts.append((c.X(xx - 0.18 * f), c.Y(y + 0.012 * _sin(f * 6 + t * 3 + y * 10))))
            cv.polyline(pts, 1.0, (255, 255, 255), 0.35, joints=False)
        for x, y, ph, col in self.leaves:
            xx = frac(x + t * 0.35) * 1.3 - 0.15
            yy = y * 0.8 + 0.05 * _sin(t * 2 + ph)
            draw_leaf(cv, c.X(xx), c.Y(yy), c.S(0.018), t * 4 + ph, c.lit(col))


def draw_leaf(cv: Canvas, x: float, y: float, r: float, ang: float, col, a: float = 1.0) -> None:
    ca, sa = _cos(ang), _sin(ang)
    sq = abs(_sin(ang * 0.7)) * 0.7 + 0.3
    pts = []
    for k in range(10):
        t = TAU * k / 10
        ex, ey = r * _cos(t), r * 0.5 * sq * _sin(t) * (1.0 if _cos(t) > 0 else 0.8)
        pts.append((x + ex * ca - ey * sa, y + ex * sa + ey * ca))
    cv.poly(pts, col, a)


class Leaves(Element):
    z = 7.0

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 89 + 6)
        self.items = [(rng.random(), rng.random(), rng.random() * TAU, rng.uniform(0.6, 1.3),
                       rng.choice([(230, 120, 40), (210, 70, 40), (240, 190, 60), (180, 110, 50)]))
                      for _ in range(int(c.w * c.h / 2600) + 10)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t * c.speed
        for x, y0, ph, sp, col in self.items:
            y = frac(y0 + t * 0.1 * sp) * 1.15 - 0.07
            x2 = frac(x + _sin(t * 1.3 + ph) * 0.04 + c.wind * t * 0.1)
            draw_leaf(cv, x2 * c.w, y * c.h, c.S(0.016) * sp, t * 2.5 * sp + ph, c.lit(col))


class Rainbow(Element):
    z = 1.6

    def draw(self, cv: Canvas, c: Ctx) -> None:
        a = ease(c.u * 2.5) * 0.42
        if a < 0.01:
            return
        cx, cy = c.X(0.5, 0.2), c.Y(c.horizon + 0.12)
        R = c.S(0.75)
        band = R * 0.045
        cols = [(255, 60, 60), (255, 150, 40), (255, 230, 60), (70, 210, 90), (60, 150, 255), (90, 70, 210),
                (160, 80, 220)]
        ymax = c.Y(c.horizon) + 1
        for i, col in enumerate(cols):
            ro = R - i * band
            cv.ring(cx, cy, ro, ro - band * 1.05, col, a, ymax=ymax)


class Clouds(Element):
    z = 1.4

    def __init__(self, c: Ctx, count: int = 0) -> None:
        rng = random.Random(c.seed * 97 + 8)
        n = count or max(3, int(4 * c.w / max(1, c.h)))
        self.items = []
        for k in range(n):
            puffs = [(rng.uniform(-0.6, 0.6), rng.uniform(-0.25, 0.1), rng.uniform(0.25, 0.45)) for _ in range(6)]
            self.items.append((rng.random(), rng.uniform(0.06, max(0.1, c.horizon * 0.45)), rng.uniform(0.07, 0.13),
                               rng.uniform(0.5, 1.2), puffs))

    def draw(self, cv: Canvas, c: Ctx) -> None:
        sky = c.sky
        if sky in ("sunset", "sunrise"):
            top, bot = (255, 214, 200), (190, 110, 140)
        elif sky == "night":
            top, bot = (70, 80, 110), (40, 46, 72)
        else:
            top, bot = (255, 255, 255), (206, 214, 232)
        if c.overcast > 0:
            top, bot = mix(top, (150, 156, 168), c.overcast), mix(bot, (100, 106, 118), c.overcast)
        t = c.t * c.speed
        for x, y, size, sp, puffs in self.items:
            xx = frac(x + t * 0.012 * sp) * 1.5 - 0.25
            cx, cy, S = c.X(xx, 0.25), c.Y(y), c.S(size)
            for dx, dy, r in puffs:
                cv.circle(cx + dx * S, cy + (dy + 0.12) * S, r * S, bot, 0.95)
            for dx, dy, r in puffs:
                cv.circle(cx + dx * S - r * S * 0.1, cy + dy * S - r * S * 0.12, r * S * 0.88, top, 0.95)


class Fireworks(Element):
    z = 1.7

    def __init__(self, c: Ctx, dur: float) -> None:
        rng = random.Random(c.seed * 101 + 9)
        n = max(3, int(dur * 1.6))
        self.bursts = []
        for k in range(n):
            t0 = k * dur / n + rng.uniform(-0.15, 0.15) - 0.3
            x = rng.uniform(0.15, 0.85)
            y = rng.uniform(0.12, max(0.2, c.horizon * 0.55))
            hue = rng.random()
            m = rng.randint(28, 44)
            parts = []
            for i in range(m):
                ang = TAU * i / m + rng.uniform(-0.08, 0.08)
                v = rng.uniform(0.75, 1.0)
                parts.append((_cos(ang) * v, _sin(ang) * v, rng.random()))
            self.bursts.append((t0, x, y, hue, parts, rng.uniform(0.16, 0.24), rng.random() < 0.4))

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        for t0, x, y, hue, parts, R, two in self.bursts:
            rise = 0.55
            dt = t - t0
            if dt < 0:
                continue
            if dt < rise:
                f = dt / rise
                yy = c.stage + (y - c.stage) * (1 - (1 - f) ** 2)
                px, py = c.X(x, 0.3), c.Y(yy)
                cv.line(px, py, px, py + c.S(0.06), max(1.0, c.S(0.004)), (255, 210, 150), 0.5)
                cv.circle(px, py, max(1.0, c.S(0.006)), (255, 240, 200))
                continue
            age = dt - rise
            life = 1.5
            if age > life:
                continue
            f = age / life
            col = hsv(hue, 0.65, 1.0)
            col2 = hsv(hue + 0.12, 0.5, 1.0) if two else col
            cx, cy = c.X(x, 0.3), c.Y(y)
            if age < 0.25:
                cv.glow(cx, cy, c.S(R * 1.4), col, 0.35 * (1 - age / 0.25), steps=4)
            r = c.S(R) * (1 - (1 - min(1.0, age / 0.7)) ** 3)
            drop = c.S(0.12) * f * f
            fade = (1 - f) ** 1.3
            for i, (dx, dy, sp) in enumerate(parts):
                px = cx + dx * r
                py = cy + dy * r + drop
                tail = 0.22
                qx = cx + dx * r * (1 - tail)
                qy = cy + dy * r * (1 - tail) + drop * 0.8
                cc = col if i % 2 == 0 else col2
                tw = 1.0 if f < 0.5 else (0.4 + 0.6 * (hash01(i, int(t * 12)) > 0.4))
                cv.line(qx, qy, px, py, max(0.9, c.S(0.004)), cc, 0.55 * fade * tw)
                cv.circle(px, py, max(0.7, c.S(0.0045)), mix(cc, (255, 255, 255), 0.5), fade * tw)


class Fire(Element):
    z = 6.5

    def __init__(self, c: Ctx, x: float = 0.5, size: float = 1.0) -> None:
        rng = random.Random(c.seed * 103 + 4)
        self.x = x
        self.size = size
        self.tongues = [(rng.uniform(-0.35, 0.35), rng.uniform(0.6, 1.0), rng.random() * TAU, rng.uniform(2.5, 4.5))
                        for _ in range(7)]
        self.sparks = [(rng.uniform(-0.3, 0.3), rng.random(), rng.uniform(0.6, 1.4)) for _ in range(18)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        bx, by = c.X(self.x), c.Y(c.stage)
        S = c.S(0.22 * self.size)
        t = c.t
        fl = 0.85 + 0.15 * _sin(t * 13) * _sin(t * 7.3)
        cv.glow(bx, by - S * 0.3, S * 2.4, (255, 120, 40), 0.32 * fl, steps=6)
        cv.ellipse(bx, by + S * 0.05, S * 1.4, S * 0.22, (255, 140, 60), 0.18 * fl)
        # kütükler
        for ang, col in ((0.35, (110, 70, 40)), (-0.35, (90, 56, 32))):
            dx, dy = _cos(ang) * S * 0.6, _sin(ang) * S * 0.6
            cv.line(bx - dx, by - dy * 0.3, bx + dx, by + dy * 0.3, S * 0.16, col, 1.0, True)
        for layer, col, k, a in ((0, (235, 70, 25), 1.0, 0.85), (1, (255, 150, 40), 0.75, 0.9),
                                 (2, (255, 220, 90), 0.5, 0.95), (3, (255, 250, 210), 0.28, 0.9)):
            for dx, hk, ph, f in self.tongues:
                hh = S * 1.5 * hk * k * (0.75 + 0.25 * _sin(t * f + ph) + 0.1 * _sin(t * f * 2.3 + ph * 2))
                ww = S * 0.36 * k
                x0 = bx + dx * S * k
                tipx = x0 + _sin(t * f * 0.8 + ph) * S * 0.18 + c.wind * S * 0.3
                pts = []
                for i in range(9):
                    s = i / 8.0
                    pts.append((x0 - ww * (1 - s) ** 0.9 + (tipx - x0) * s * s, by - hh * s))
                for i in range(8, -1, -1):
                    s = i / 8.0
                    pts.append((x0 + ww * (1 - s) ** 0.9 + (tipx - x0) * s * s, by - hh * s))
                cv.poly(pts, col, a)
        for dx, ph, sp in self.sparks:
            age = frac(ph + t * 0.7 * sp)
            sx = bx + dx * S + _sin(t * 3 + ph * 9) * S * 0.25 * age
            sy = by - S * 0.5 - age * S * 3.2
            cv.circle(sx, sy, max(0.7, S * 0.025), (255, 200, 90), 1 - age)


class Smoke(Element):
    z = 6.6

    def __init__(self, c: Ctx, x: float = 0.5, y: float = -1.0, color=(150, 150, 156), rate: float = 1.0,
                 size: float = 1.0) -> None:
        rng = random.Random(c.seed * 107 + 2)
        self.x = x
        self.y = y
        self.color = color
        self.size = size
        self.puffs = [(k / 14.0 + rng.uniform(-0.02, 0.02), rng.uniform(-1, 1)) for k in range(14)]
        self.rate = rate

    def draw(self, cv: Canvas, c: Ctx) -> None:
        y0 = c.stage - 0.05 if self.y < 0 else self.y
        t = c.t * c.speed
        for ph, dx in self.puffs:
            age = frac(ph + t * 0.18 * self.rate)
            x = self.x + dx * 0.02 + age * (0.1 + c.wind * 0.3) + _sin(age * 5 + ph * 7) * 0.02
            y = y0 - age * 0.55
            r = c.S((0.025 + 0.1 * age) * self.size)
            col = c.lit(self.color)
            cv.circle(c.X(x), c.Y(y), r, col, 0.42 * (1 - age) ** 1.2)


class Bubbles(Element):
    z = 7.0

    def __init__(self, c: Ctx, n: int = 0) -> None:
        rng = random.Random(c.seed * 109 + 3)
        n = n or int(c.w * c.h / 2200) + 12
        self.items = [(rng.random(), rng.random(), rng.uniform(0.008, 0.028), rng.uniform(0.6, 1.3), rng.random() * TAU)
                      for _ in range(n)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t * c.speed
        for x, y0, r, sp, ph in self.items:
            y = 1.08 - frac(y0 + t * 0.12 * sp) * 1.2
            xx = x + _sin(t * 2 * sp + ph) * 0.015
            px, py, R = c.X(xx), c.Y(y), c.S(r)
            cv.circle(px, py, R, (190, 235, 255), 0.12)
            cv.ring(px, py, R, R * 0.8, (220, 245, 255), 0.6)
            cv.circle(px - R * 0.35, py - R * 0.35, max(0.6, R * 0.25), (255, 255, 255), 0.85)


class Confetti(Element):
    z = 7.3

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 113 + 5)
        n = int(c.w * c.h / 900) + 30
        self.items = [(rng.random(), rng.random(), rng.uniform(0.7, 1.3), rng.random() * TAU,
                       hsv(rng.random(), 0.75, 1.0), rng.uniform(0.6, 1.2)) for _ in range(n)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t * c.speed
        k = c.S(0.012)
        for x, y0, sp, ph, col, sz in self.items:
            y = frac(y0 + t * 0.16 * sp) * 1.2 - 0.1
            xx = frac(x + _sin(t * 1.7 * sp + ph) * 0.03)
            px, py = xx * c.w, y * c.h
            ang = t * 5 * sp + ph
            w = k * sz
            hgt = k * 0.55 * sz * (0.25 + 0.75 * abs(_sin(t * 6 * sp + ph)))
            ca, sa = _cos(ang), _sin(ang)
            pts = [(px + dx * ca - dy * sa, py + dx * sa + dy * ca) for dx, dy in
                   ((-w, -hgt), (w, -hgt), (w, hgt), (-w, hgt))]
            cv.poly(pts, col, 0.95)


class ShootingStars(Element):
    z = 1.3

    def __init__(self, c: Ctx, dur: float) -> None:
        rng = random.Random(c.seed * 127 + 1)
        n = max(2, int(dur * 0.9))
        self.items = [((k + rng.uniform(0, 0.6)) * dur / n, rng.uniform(0.1, 0.8), rng.uniform(0.04, 0.3),
                       rng.uniform(0.6, 1.0), rng.choice([-1, 1])) for k in range(n)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        for t0, x, y, sp, d in self.items:
            dt = c.t - t0
            life = 0.9
            if dt < 0 or dt > life:
                continue
            f = dt / life
            hx = x + d * 0.5 * f * sp
            hy = y + 0.22 * f * sp
            a = _sin(math.pi * f)
            px, py = c.X(hx, 0.1), c.Y(hy)
            tx, ty = c.X(hx - d * 0.16, 0.1), c.Y(hy - 0.07)
            n = 10
            for k in range(n):
                f0 = k / n
                f1 = (k + 1) / n
                ax, ay = px + (tx - px) * f0, py + (ty - py) * f0
                bx, by = px + (tx - px) * f1, py + (ty - py) * f1
                cv.line(ax, ay, bx, by, max(0.8, c.S(0.006) * (1 - f0)), (255, 250, 230), a * (1 - f0) * 0.9)
            cv.glow(px, py, c.S(0.025), (220, 230, 255), a * 0.6, steps=3)
            cv.circle(px, py, max(1.0, c.S(0.005)), (255, 255, 255), a)


class Aurora(Element):
    z = 1.2

    def __init__(self, c: Ctx) -> None:
        rng = random.Random(c.seed * 131 + 7)
        self.bands = [(rng.uniform(0.12, 0.3), rng.random() * TAU, rng.uniform(1.5, 3.0),
                       rng.choice([(60, 255, 160), (80, 240, 200), (150, 110, 255)])) for _ in range(4)]
        self.rays = [(rng.random(), rng.random() * TAU) for _ in range(40)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        n = 36
        for yb, ph, fr, col in self.bands:
            top = []
            bot = []
            for k in range(n + 1):
                x = -0.1 + 1.2 * k / n
                yc = yb + 0.06 * _sin(x * fr * 2.2 + t * 0.5 + ph) + 0.03 * _sin(x * 7 - t * 0.8 + ph)
                hgt = 0.12 + 0.07 * _sin(x * 5 + t * 0.7 + ph * 2)
                top.append((c.X(x, 0.1), c.Y(yc - hgt)))
                bot.append((c.X(x, 0.1), c.Y(yc + 0.02)))
            cv.poly(top + bot[::-1], col, 0.13)
            mid = [(x, (y1 + y2 * 2) / 3) for (x, y1), (_x, y2) in zip(top, bot)]
            cv.poly(mid + bot[::-1], mix(col, (220, 255, 230), 0.3), 0.18)
            cv.polyline(bot, max(1.0, c.S(0.006)), mix(col, (255, 255, 255), 0.4), 0.35, joints=False)
        for x, ph in self.rays:
            a = 0.05 + 0.05 * _sin(t * 2 + ph)
            px = c.X(x, 0.1)
            cv.rect(px, c.Y(0.05), px + 1.2, c.Y(0.36), (180, 255, 210), a)


class Bokeh(Element):
    """Başlık kartları için yavaş süzülen yumuşak ışık lekeleri."""

    z = 1.5
    static = False

    def __init__(self, c: Ctx, tint=(110, 140, 255)) -> None:
        rng = random.Random(c.seed * 137 + 11)
        self.items = [(rng.random(), rng.random(), rng.uniform(0.06, 0.18), rng.uniform(0.4, 1.0), rng.random() * TAU,
                       mix(tint, hsv(rng.random(), 0.5, 1.0), 0.45)) for _ in range(9)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        for x, y, r, sp, ph, col in self.items:
            xx = x + 0.05 * _sin(t * 0.4 * sp + ph)
            yy = y + 0.04 * _cos(t * 0.3 * sp + ph)
            cv.glow(xx * c.w, yy * c.h, c.S(r), col, 0.16 + 0.06 * _sin(t * sp + ph), steps=4)
