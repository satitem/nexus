"""nexus/video/threed.py — 3B çekimler: nexus-3d ile sahne kurulur ve her kare için
`three_d.render_rgb` çağrılır. nexus-3d yoksa ya da hata verirse küçük, kendi yazılımsal
3B çizicimize (küp, küre, silindir, koni, simit, piramit, prizma, ev) geri düşülür.
"""

from __future__ import annotations

import math
import re
from typing import Dict, List, Optional, Sequence, Tuple

from .canvas import Canvas, mix, shade
from .world import TAU, Ctx, Element, ease

_sin = math.sin
_cos = math.cos

Vec = Tuple[float, float, float]
Mesh = Tuple[List[Vec], List[Tuple[int, ...]]]


# ---------------------------------------------------------------- yedek ağlar
def _cube() -> Mesh:
    v = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    return [(x * 0.8, y * 0.8, z * 0.8) for x, y, z in v], f


def _lathe(profile: Sequence[Tuple[float, float]], n: int = 20) -> Mesh:
    """profile: (yarıçap, y) aşağıdan yukarı; kapaklar dahil."""
    verts: List[Vec] = []
    for r, y in profile:
        for i in range(n):
            a = TAU * i / n
            verts.append((r * _cos(a), y, r * _sin(a)))
    faces: List[Tuple[int, ...]] = []
    m = len(profile)
    for j in range(m - 1):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            c = (j + 1) * n + (i + 1) % n
            d = (j + 1) * n + i
            if profile[j][0] < 1e-6 and profile[j + 1][0] < 1e-6:
                continue
            faces.append((a, d, c, b))
    if profile[0][0] > 1e-6:
        faces.append(tuple(range(0, n)))
    if profile[-1][0] > 1e-6:
        faces.append(tuple(range((m - 1) * n + n - 1, (m - 1) * n - 1, -1)))
    return verts, faces


def _sphere(n: int = 18, rings: int = 10) -> Mesh:
    prof = [(math.sin(math.pi * j / rings) * 1.0, -math.cos(math.pi * j / rings) * 1.0) for j in range(rings + 1)]
    return _lathe(prof, n)


def _torus(R: float = 0.85, r: float = 0.35, n: int = 24, m: int = 12) -> Mesh:
    verts = []
    for i in range(n):
        a = TAU * i / n
        for j in range(m):
            b = TAU * j / m
            rr = R + r * _cos(b)
            verts.append((rr * _cos(a), r * _sin(b), rr * _sin(a)))
    faces = []
    for i in range(n):
        for j in range(m):
            a = i * m + j
            b = ((i + 1) % n) * m + j
            c = ((i + 1) % n) * m + (j + 1) % m
            d = i * m + (j + 1) % m
            faces.append((a, d, c, b))
    return verts, faces


def _pyramid(sides: int = 4) -> Mesh:
    verts = [(0.0, 1.0, 0.0)]
    for i in range(sides):
        a = TAU * i / sides + math.pi / sides
        verts.append((_cos(a) * 1.1, -0.8, _sin(a) * 1.1))
    faces = []
    for i in range(sides):
        faces.append((0, 1 + (i + 1) % sides, 1 + i))
    faces.append(tuple(range(1, sides + 1)))
    return verts, faces


def _house() -> Mesh:
    v, f = _cube()
    v = [(x * 1.1, y * 0.8 - 0.25, z * 0.9) for x, y, z in v]
    base = len(v)
    roof = [(-1.05, 0.39, -0.85), (1.05, 0.39, -0.85), (1.05, 0.39, 0.85), (-1.05, 0.39, 0.85),
            (-1.05, 1.15, 0.0), (1.05, 1.15, 0.0)]
    v += roof
    f += [(base + 0, base + 4, base + 5, base + 1), (base + 3, base + 2, base + 5, base + 4),
          (base + 0, base + 3, base + 4), (base + 1, base + 5, base + 2), (base + 0, base + 1, base + 2, base + 3)]
    return v, f


FALLBACK = {
    "cube": ("küp", _cube), "sphere": ("küre", lambda: _sphere()), "cylinder": ("silindir",
                                                                          lambda: _lathe([(0.8, -1.0), (0.8, 1.0)], 22)),
    "cone": ("koni", lambda: _lathe([(0.95, -1.0), (0.0, 1.1)], 22)), "torus": ("simit", lambda: _torus()),
    "pyramid": ("piramit", lambda: _pyramid(4)), "prism": ("prizma", lambda: _lathe([(0.9, -1.0), (0.9, 1.0)], 6)),
    "capsule": ("kapsül", lambda: _lathe([(0.0, -1.3)] + [(0.6 * math.sin(math.pi / 2 * j / 4),
                                                              -0.7 - 0.6 * math.cos(math.pi / 2 * j / 4)) for j in range(1, 5)]
                                            + [(0.6 * math.cos(math.pi / 2 * j / 4), 0.7 + 0.6 * math.sin(math.pi / 2 * j / 4))
                                               for j in range(0, 5)], 18)),
    "tube": ("boru", lambda: _lathe([(0.8, -1.0), (0.8, 1.0)], 22)),
    "house": ("ev", _house),
    "cup": ("kupa", lambda: _lathe([(0.0, -0.9), (0.6, -0.9), (0.75, 0.9), (0.62, 0.9)], 20)),
    "vase": ("vazo", lambda: _lathe([(0.0, -1.1), (0.45, -1.1), (0.8, -0.3), (0.35, 0.6), (0.5, 1.1)], 20)),
    "bottle": ("şişe", lambda: _lathe([(0.0, -1.2), (0.55, -1.2), (0.55, 0.3), (0.2, 0.8), (0.2, 1.3)], 18)),
    "candle": ("mum", lambda: _lathe([(0.35, -1.1), (0.35, 0.9)], 16)),
    "glass": ("bardak", lambda: _lathe([(0.0, -1.0), (0.5, -1.0), (0.65, 1.0)], 18)),
    "bowl": ("kâse", lambda: _lathe([(0.0, -0.6), (0.6, -0.6), (1.0, 0.4)], 20)),
    "disk": ("disk", lambda: _lathe([(1.0, -0.15), (1.0, 0.15)], 26)),
    "tower": ("kule", lambda: _lathe([(0.6, -1.3), (0.5, 0.9), (0.7, 0.9), (0.0, 1.6)], 12)),
}

_KEYWORDS = [("cube", r"\b(?:kup|kutu|cube|box)"), ("sphere", r"\b(?:kure|ikosfer|sphere|top\b)"),
             ("cylinder", r"\bsilindir|\bcylinder"), ("cone", r"\bkoni|\bcone"),
             ("torus", r"\b(?:simit|torus|donut|halka)"), ("pyramid", r"\bpiramit|\bpyramid"),
             ("prism", r"\bprizma|\bprism"), ("capsule", r"\bkapsul"), ("tube", r"\bboru"),
             ("house", r"\bev\b|\bevi\b|\bhouse"), ("cup", r"\bkupa|\bfincan"), ("vase", r"\bvazo"),
             ("bottle", r"\bsise"), ("candle", r"\bmum\b"), ("glass", r"\bbardak"), ("bowl", r"\bkase"),
             ("disk", r"\bdisk"), ("tower", r"\bkule")]


def fallback_key(text_folded: str) -> Optional[str]:
    for key, rx in _KEYWORDS:
        if re.search(rx, text_folded):
            return key
    return None


def _render_mesh(cv: Canvas, mesh: Mesh, color, cx: float, cy: float, scale: float, yaw: float, pitch: float,
                 alpha: float = 1.0) -> None:
    verts, faces = mesh
    cyw, syw = _cos(yaw), _sin(yaw)
    cp, sp = _cos(pitch), _sin(pitch)
    D = 4.2
    f = scale * D
    proj = []
    cam = []
    for x, y, z in verts:
        x1 = x * cyw + z * syw
        z1 = -x * syw + z * cyw
        y2 = y * cp - z1 * sp
        z2 = y * sp + z1 * cp
        zz = D + z2
        cam.append((x1, y2, z2))
        proj.append((cx + f * x1 / zz, cy - f * y2 / zz))
    light = (-0.45, 0.7, -0.55)
    ln = math.sqrt(sum(l * l for l in light))
    light = (light[0] / ln, light[1] / ln, light[2] / ln)
    items = []
    for face in faces:
        if len(face) < 3:
            continue
        pts = [proj[i] for i in face]
        area = 0.0
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            area += x0 * y1 - x1 * y0
        if area >= 0:
            continue
        a, b, c = cam[face[0]], cam[face[1]], cam[face[2]]
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        lam = max(0.0, -(nx * light[0] + ny * light[1] + nz * light[2]))
        rim = max(0.0, 1.0 - abs(nz)) ** 3 * 0.25
        k = 0.38 + 0.72 * lam + rim
        zc = sum(cam[i][2] for i in face) / len(face)
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        grown = [(px + (px - mx) * 0.02 + (0.3 if px > mx else -0.3), py + (py - my) * 0.02 + (0.3 if py > my else -0.3))
                 for px, py in pts]
        items.append((zc, grown, shade(color, k)))
    items.sort(key=lambda it: -it[0])
    for _z, pts, col in items:
        cv.poly(pts, col, alpha)


class Model3D(Element):
    z = 6.0

    def __init__(self, c: Ctx, prompt: str, folded: str, color, label: str, motions: Sequence[str],
                 camera: Sequence[str], dur: float, explicit: bool) -> None:
        self.prompt = prompt
        self.color = color
        self.label = label
        self.motions = set(motions)
        self.camera = set(camera)
        self.dur = dur
        self.notes: List[str] = []
        self.td = None
        self.scene = None
        self.keyable: Optional[bool] = None
        self.mesh: Optional[Mesh] = None
        self.ok = False
        try:
            from .. import three_d  # type: ignore
            sc = three_d.build_scene(prompt)
            if sc is not None:
                if color is not None:
                    for p in getattr(sc, "parts", []) or []:
                        try:
                            p.color = tuple(color)
                        except Exception:
                            pass
                self.td = three_d
                self.scene = sc
                self.ok = True
        except Exception as e:  # nexus-3d yok ya da hata verdi
            self.notes.append("nexus-3d kullanılamadı (%s); basit 3B çizim kullanıldı." % type(e).__name__)
        if not self.ok:
            key = fallback_key(folded)
            if key is not None:
                self.mesh = FALLBACK[key][1]()
                self.label = FALLBACK[key][0]
                self.ok = True
                if not self.notes:
                    self.notes.append("nexus-3d bu sahneyi kuramadı; basit 3B '%s' çizildi." % self.label)
        self.fallback_color = color or (90, 150, 240)

    def angles(self, c: Ctx) -> Tuple[float, float]:
        t = c.t * c.speed
        sp = 1.0
        if "fast" in self.motions:
            sp = 1.8
        if "slow" in self.motions:
            sp = 0.5
        rot = 360.0 * 0.22 * sp * t
        if "orbit" in self.camera:
            rot = 360.0 * c.u * 0.85 * sp
        yaw = 35.0 + rot
        pitch = 22.0 + 6.0 * _sin(t * 0.9)
        if "orbit" in self.camera:
            pitch = 18.0 + 14.0 * _sin(c.u * math.pi)
        return yaw, pitch

    def draw(self, cv: Canvas, c: Ctx) -> None:
        if not self.ok:
            return
        yaw, pitch = self.angles(c)
        size = c.s * 0.9 * c.cam.z
        bob = 0.0
        if "bounce" in self.motions:
            bob = -abs(_sin(c.t * 3.5)) * c.s * 0.12
        if "grow" in self.motions:
            size *= 0.2 + 0.8 * ease(c.u * 1.3)
        cx, cy = c.w / 2.0, c.h * 0.5 + bob
        cv.ellipse(cx, c.h * 0.5 + size * 0.36, size * 0.33, size * 0.07, (0, 0, 0), 0.3)
        if self.td is not None and self.scene is not None:
            try:
                self._draw_td(cv, c, cx, cy, size, yaw, pitch)
                return
            except Exception as e:
                self.notes.append("nexus-3d çizimi başarısız (%s); basit 3B çizime geçildi." % type(e).__name__)
                self.td = None
                key = fallback_key(re.sub(r"[^a-z ]", " ", self.prompt.lower()))
                self.mesh = FALLBACK[key or "cube"][1]()
        if self.mesh is not None:
            _render_mesh(cv, self.mesh, self.fallback_color, cx, cy, size * 0.28, math.radians(yaw),
                         math.radians(pitch))

    def _draw_td(self, cv: Canvas, c: Ctx, cx: float, cy: float, size: float, yaw: float, pitch: float) -> None:
        n = int(min(size, c.w, c.h))
        n -= n % 2
        if n < 16:
            return
        x0 = int(cx - n / 2)
        y0 = int(cy - n / 2)
        key = cv.get(min(c.w - 1, max(0, int(cx))), min(c.h - 1, max(0, y0 + 2)))
        if key == (0, 0, 0):
            key = (1, 1, 1)
        rgb = self.td.render_rgb(self.scene, n, n, yaw_deg=yaw, pitch_deg=pitch, background=key)
        if len(rgb) != n * n * 3:
            raise ValueError("render_rgb boyutu beklenmedik")
        kb = bytes(key)
        if self.keyable is None:
            self.keyable = rgb[0:3] == kb and rgb[-3:] == kb
        if not self.keyable:
            sub = Canvas(n, n, buf=rgb)
            cv.blit(sub, x0, y0)
            return
        rx = re.compile(b"(?:" + re.escape(kb) + b")+")
        n3 = n * 3
        buf = cv.buf
        W = c.w
        for yy in range(n):
            ty = y0 + yy
            if ty < 0 or ty >= c.h:
                continue
            row = rgb[yy * n3:(yy + 1) * n3]
            pos = 0
            segs = []
            for m in rx.finditer(row):
                s, e = m.span()
                s2 = s + (-s) % 3
                e2 = e - (e - s2) % 3
                if e2 <= s2:
                    continue
                if s2 > pos:
                    segs.append((pos, s2))
                pos = e2
            if pos < n3:
                segs.append((pos, n3))
            for s, e in segs:
                px0 = x0 + s // 3
                px1 = x0 + e // 3
                a = max(0, px0)
                b = min(W, px1)
                if b <= a:
                    continue
                so = s + (a - px0) * 3
                d = (ty * W + a) * 3
                buf[d:d + (b - a) * 3] = row[so:so + (b - a) * 3]
