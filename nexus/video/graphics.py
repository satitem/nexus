"""nexus/video/graphics.py — yazı ve hareketli grafikler: başlık (soldurma, daktilo, neon, kayan
yazı, jenerik, dalgalanan, zıplayan), geri sayım, yükleniyor çubuğu, büyüyen çubuk grafik, logo.
"""

from __future__ import annotations

import math
import random
from typing import List, Optional

from .canvas import Canvas, hsv, mix, shade
from .font import draw_text, fit_size, measure, tr_upper, wrap
from .spec import GraphicSpec
from .world import TAU, Ctx, Element, ease, ease_back, ease_out, frac, hash01

_sin = math.sin
_cos = math.cos


class Title(Element):
    z = 8.0

    def __init__(self, c: Ctx, g: GraphicSpec, overlay: bool, dur: float) -> None:
        self.text = g.text or ""
        self.mode = g.mode or "fade"
        self.overlay = overlay           # sahnenin üstünde mi (gölge + alt konum)
        self.dur = dur
        self.color = g.color
        if self.mode == "credits":
            parts = [p.strip() for p in self.text.replace("|", "/").split("/") if p.strip()]
            self.lines = parts or []
            self.lines = self.lines + ["", "nexus-video ile yapıldı"]

    def _layout(self, c: Ctx, scale: float = 1.0):
        maxw = c.w * 0.86
        pref = c.s * (0.16 if not self.overlay else 0.12) * scale
        lines = wrap(self.text, pref, maxw)
        size = fit_size(lines, maxw, c.h * (0.5 if not self.overlay else 0.32), pref)
        lines = wrap(self.text, size, maxw)
        return lines, size

    def draw(self, cv: Canvas, c: Ctx) -> None:
        if not self.text and self.mode != "credits":
            return
        mode = self.mode
        t = c.t
        u = c.u
        col = self.color or ((255, 255, 255) if not c.neon else (120, 240, 255))
        shadow = (0, 0, 0) if (self.overlay or c.sky not in ("studio",)) else (0, 0, 0)
        cy0 = c.h * (0.5 if not self.overlay else 0.2)
        if mode == "credits":
            size = c.s * 0.085
            lh = size * 1.9
            total = lh * len(self.lines)
            y = c.h + size - (c.h + total) * (t / max(0.5, self.dur))
            for i, ln in enumerate(self.lines):
                yy = y + i * lh
                if -size < yy < c.h + size and ln:
                    big = i == 0
                    draw_text(cv, ln, c.w / 2, yy, size * (1.35 if big else 1.0), col if big else shade(col, 0.85),
                              shadow=shadow)
            return
        if mode == "marquee":
            size = c.s * 0.16
            w = measure(self.text, size)
            x = c.w - (c.w + w + c.s * 0.2) * frac(t / max(1.0, self.dur * 0.9))
            yb = cy0
            cv.rect(0, yb - size * 0.95, c.w, yb + size * 0.95, (0, 0, 0), 0.35)
            draw_text(cv, self.text, x, yb, size, col, align="left", shadow=shadow)
            return
        lines, size = self._layout(c)
        lh = size * 1.8
        y0 = cy0 - (len(lines) - 1) * lh / 2
        if mode == "typewriter":
            total = sum(len(l) for l in lines)
            n = int(total * min(1.0, u / 0.7) + 0.0001)
            done = 0
            for i, ln in enumerate(lines):
                k = max(0, min(len(ln), n - done))
                done += len(ln)
                if k <= 0 and i > 0:
                    break
                box = draw_text(cv, ln, c.w / 2 - measure(ln, size) / 2, y0 + i * lh, size, col, align="left",
                                shadow=shadow, chars=k)
                if (k < len(ln) or (i == len(lines) - 1)) and (frac(t * 2.2) < 0.55 or k < len(ln)):
                    cx = box[2] + size * 0.12 if k > 0 else c.w / 2 - measure(ln, size) / 2
                    cv.rect(cx, y0 + i * lh - size * 0.62, cx + max(1.5, size * 0.12), y0 + i * lh + size * 0.62, col)
                    break
            return
        if mode == "neon":
            nc = self.color or (255, 70, 200)
            flick = 1.0
            if u < 0.35:
                flick = 1.0 if hash01(int(t * 14), 3) > 0.45 else 0.15
            hum = 0.9 + 0.1 * _sin(t * 30)
            for i, ln in enumerate(lines):
                draw_text(cv, ln, c.w / 2, y0 + i * lh, size, mix(nc, (255, 255, 255), 0.55), alpha=flick * hum,
                          glow=nc, glow_alpha=0.9 * flick)
            return
        if mode in ("wave", "bounce", "glitch"):
            for i, ln in enumerate(lines):
                def pc(j, i=i):
                    if mode == "wave":
                        return 0.0, _sin(t * 4 - j * 0.55) * size * 0.25, 1.0
                    if mode == "bounce":
                        return 0.0, -abs(_sin(t * 5 - j * 0.4)) * size * 0.45, 1.0
                    g = hash01(int(t * 10), j) - 0.5
                    return g * size * 0.3 * (hash01(int(t * 10), 7) > 0.7), 0.0, 1.0
                draw_text(cv, ln, c.w / 2, y0 + i * lh, size, col, shadow=shadow, per_char=pc)
            return
        a = 1.0
        dy = 0.0
        sc = 1.0
        if mode == "blink":
            a = 0.2 + 0.8 * (0.5 + 0.5 * _cos(t * TAU * 1.2))
        elif mode == "grow":
            sc = 0.25 + 0.75 * ease_back(min(1.0, u * 1.6))
        else:
            a = ease(t / 0.6)
            if self.dur > 1.5:
                a *= 1.0 - ease((t - (self.dur - 0.45)) / 0.45)
            dy = (1 - ease_out(t / 0.8)) * size * 0.8
        if sc != 1.0:
            lines, size = self._layout(c, sc)
            lh = size * 1.8
            y0 = cy0 - (len(lines) - 1) * lh / 2
        if self.overlay:
            maxw = max(measure(l, size) for l in lines)
            cv.rrect(c.w / 2 - maxw / 2 - size * 0.5, y0 - size * 0.9 + dy, c.w / 2 + maxw / 2 + size * 0.5,
                     y0 + (len(lines) - 1) * lh + size * 0.9 + dy, size * 0.4, (0, 0, 0), 0.32 * a)
        for i, ln in enumerate(lines):
            draw_text(cv, ln, c.w / 2, y0 + i * lh + dy, size, col, alpha=a, shadow=shadow)


class Countdown(Element):
    z = 8.0

    def __init__(self, c: Ctx, g: GraphicSpec, dur: float) -> None:
        self.n = max(1, g.number or 3)
        self.dur = dur
        self.color = g.color or (255, 196, 60)

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        slot = self.dur / (self.n + 1.0)
        idx = int(t / slot)
        f = frac(t / slot)
        cx, cy = c.w / 2, c.h * 0.5
        R = c.s * 0.34
        acc = self.color
        if idx < self.n:
            num = str(self.n - idx)
            cv.ring(cx, cy, R, R * 0.94, (255, 255, 255), 0.18)
            pts = []
            steps = max(2, int(60 * f))
            for i in range(steps + 1):
                an = -math.pi / 2 + TAU * f * i / steps
                pts.append((cx + _cos(an) * R * 0.97, cy + _sin(an) * R * 0.97))
            if len(pts) > 1:
                cv.polyline(pts, max(2.0, R * 0.07), acc, 0.95)
                cv.circle(pts[-1][0], pts[-1][1], max(2.0, R * 0.06), mix(acc, (255, 255, 255), 0.5))
            sc = 1.0 + 0.35 * (1 - ease_out(f / 0.35))
            a = 1.0 if f < 0.8 else 1.0 - (f - 0.8) / 0.2 * 0.6
            draw_text(cv, num, cx, cy, R * 0.95 * sc, (255, 255, 255), alpha=a, shadow=(0, 0, 0))
            for k in range(4):
                an = k * math.pi / 2
                cv.line(cx + _cos(an) * R * 1.08, cy + _sin(an) * R * 1.08, cx + _cos(an) * R * 1.22,
                        cy + _sin(an) * R * 1.22, max(1.0, R * 0.03), (255, 255, 255), 0.4)
        else:
            sc = 0.6 + 0.4 * ease_back(min(1.0, f * 2.5))
            cv.glow(cx, cy, R * 1.6 * sc, acc, 0.35, steps=5)
            size = min(c.s * 0.26 * sc, c.w * 0.9 / max(1, len("BAŞLA!")) * 1.3)
            draw_text(cv, "BAŞLA!", cx, cy, size, (255, 255, 255), shadow=(0, 0, 0), glow=acc, glow_alpha=0.6)


class Loading(Element):
    z = 8.0

    def __init__(self, c: Ctx, g: GraphicSpec, dur: float) -> None:
        self.dur = dur
        self.label = g.text or "Yükleniyor"
        self.color = g.color or (80, 200, 255)

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        u = min(1.0, t / max(0.5, self.dur * 0.85))
        p = ease(u) * 0.85 + 0.15 * u
        p = min(1.0, p + 0.04 * _sin(u * 9) * (1 - u) * u)
        w = c.w * 0.7
        h = max(8.0, c.s * 0.08)
        x0 = (c.w - w) / 2
        y0 = c.h * 0.56
        cv.rrect(x0 - 3, y0 - 3, x0 + w + 3, y0 + h + 3, h / 2 + 3, (255, 255, 255), 0.25)
        cv.rrect(x0, y0, x0 + w, y0 + h, h / 2, (20, 24, 36), 0.9)
        fw = max(h, w * p)
        cv.rrect(x0, y0, x0 + fw, y0 + h, h / 2, self.color)
        # kayan çizgiler
        stripe = h * 1.1
        off = (t * stripe * 2) % (stripe * 2)
        x = x0 - stripe * 2 + off
        while x < x0 + fw - h * 0.3:
            pts = [(max(x0 + h * 0.3, x), y0 + h), (max(x0 + h * 0.3, x + stripe * 0.6), y0 + h),
                   (min(x0 + fw - h * 0.3, x + stripe * 0.6 + h * 0.6), y0), (min(x0 + fw - h * 0.3, x + h * 0.6), y0)]
            if pts[0][0] < pts[2][0]:
                cv.poly(pts, (255, 255, 255), 0.18)
            x += stripe * 2
        cv.rrect(x0 + h * 0.3, y0 + h * 0.15, x0 + fw - h * 0.3, y0 + h * 0.4, h * 0.12, (255, 255, 255), 0.25)
        size = c.s * 0.075
        if u < 1.0:
            dots = "." * (int(t * 3) % 4)
            draw_text(cv, self.label + dots, x0, y0 - size * 1.4, size, (235, 240, 250), align="left")
        else:
            draw_text(cv, "Tamamlandı!", x0, y0 - size * 1.4, size, (140, 255, 170), align="left")
        draw_text(cv, "%%%d" % int(round(p * 100)), x0 + w, y0 - size * 1.4, size, (255, 255, 255), align="right")


class BarChart(Element):
    z = 8.0

    def __init__(self, c: Ctx, g: GraphicSpec, dur: float) -> None:
        rng = random.Random(c.seed * 151 + 3)
        self.dur = dur
        self.title = g.text or ""
        n = 6
        base = rng.uniform(20, 40)
        self.vals = []
        for i in range(n):
            base += rng.uniform(-5, 18)
            self.vals.append(max(8.0, base))
        self.labels = ["Oca", "Şub", "Mar", "Nis", "May", "Haz"]
        hue = rng.random()
        self.cols = [hsv(hue + i * 0.06, 0.65, 0.95) for i in range(n)]

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        n = len(self.vals)
        mx = max(self.vals) * 1.15
        left = c.w * 0.12
        right = c.w * 0.92
        top = c.h * (0.2 if self.title else 0.12)
        bot = c.h * 0.82
        size = c.s * 0.05
        if self.title:
            draw_text(cv, self.title, c.w / 2, c.h * 0.09, c.s * 0.075, (255, 255, 255))
        for k in range(5):
            y = bot - (bot - top) * k / 4.0
            cv.rect(left, y - 0.5, right, y + 0.5, (255, 255, 255), 0.12 if k else 0.5)
            if c.w >= 200:
                draw_text(cv, str(int(mx * k / 4.0)), left - size * 0.5, y, size * 0.85, (200, 205, 220), align="right")
        bw = (right - left) / n
        for i, v in enumerate(self.vals):
            delay = 0.15 + i * 0.12 * min(1.0, self.dur / 4.0)
            g = ease_back(min(1.0, max(0.0, (t - delay) / 0.9)))
            hgt = (bot - top) * v / mx * g
            x0 = left + bw * (i + 0.18)
            x1 = left + bw * (i + 0.82)
            col = self.cols[i]
            if hgt > 1:
                cv.rect(x0 + 2, bot - hgt + 2, x1 + 2, bot, (0, 0, 0), 0.25)
                cv.rect(x0, bot - hgt, x1, bot, col)
                cv.rect(x0, bot - hgt, x0 + (x1 - x0) * 0.35, bot, shade(col, 1.15), 0.6)
                cv.rect(x0, bot - hgt, x1, bot - hgt + max(1.0, size * 0.15), shade(col, 1.4))
            if g > 0.6:
                draw_text(cv, str(int(v * min(1.0, g))), (x0 + x1) / 2, bot - hgt - size * 1.1, size,
                          (255, 255, 255), alpha=min(1.0, (g - 0.6) / 0.3))
            draw_text(cv, self.labels[i], (x0 + x1) / 2, bot + size * 1.3, size, (210, 215, 230))


class Logo(Element):
    z = 8.0

    def __init__(self, c: Ctx, g: GraphicSpec, dur: float) -> None:
        self.text = (g.text or "NEXUS").strip()
        self.dur = dur
        self.color = g.color or (90, 170, 255)
        self._spans = []

    def draw(self, cv: Canvas, c: Ctx) -> None:
        t = c.t
        k = min(1.0, 4.0 / max(1.0, self.dur))
        tt = t * k
        cx, cy = c.w / 2, c.h * 0.42
        R = c.s * 0.17
        acc = self.color
        s1 = ease_back(min(1.0, tt / 0.8))
        if s1 > 0.01:
            cv.glow(cx, cy, R * 2.2 * s1, acc, 0.3, steps=5)
            cv.circle(cx, cy, R * s1, shade(acc, 0.55))
            cv.ring(cx, cy, R * s1, R * 0.86 * s1, acc)
            ang = tt * 2.5
            pts = []
            for i in range(24):
                an = ang + i * TAU * 0.7 / 23
                pts.append((cx + _cos(an) * R * 1.18 * s1, cy + _sin(an) * R * 1.18 * s1))
            cv.polyline(pts, max(1.5, R * 0.06), mix(acc, (255, 255, 255), 0.4), 0.8)
            initial = tr_upper(self.text[:1]) if self.text else "N"
            draw_text(cv, initial, cx, cy, R * 1.05 * s1, (255, 255, 255))
        wf = max(0.0, min(1.0, (tt - 0.7) / 0.9))
        if wf > 0:
            size = min(c.s * 0.13, c.w * 0.85 / max(1, len(self.text)) * 1.25)
            ty = cy + R * 1.75
            n = max(1, int(len(self.text) * ease_out(wf) + 0.999))
            spans_store = []

            def hook(ix, iy, spans):
                spans_store.append((ix, iy, spans))
            draw_text(cv, self.text, cx, ty, size, (255, 255, 255), shadow=(0, 0, 0), chars=n, spans_hook=hook,
                      per_char=lambda j: (0.0, (1 - ease_out(min(1.0, wf * len(self.text) - j))) * size * 0.6 if
                                          wf * len(self.text) - j < 1 else 0.0, 1.0))
            # parlama süpürmesi
            sw = max(0.0, (tt - 1.7) / 0.8)
            if 0 < sw < 1:
                bx = -c.w * 0.2 + sw * c.w * 1.4
                bw = size * 1.2
                for ix, iy, spans in spans_store:
                    for yy, xa, xb in spans:
                        X0 = ix + xa
                        X1 = ix + xb
                        sl = (yy + iy) * 0.5
                        a0 = max(X0, bx + sl)
                        a1 = min(X1, bx + sl + bw)
                        if a1 > a0:
                            cv.span(int(a0), int(a1), iy + yy, (255, 255, 255), 150)
            sub = max(0.0, min(1.0, (tt - 1.9) / 0.6))
            if sub > 0:
                cv.rect(cx - c.w * 0.25 * sub, ty + size * 1.05, cx + c.w * 0.25 * sub, ty + size * 1.05 + max(1.0, size * 0.08),
                        acc)
