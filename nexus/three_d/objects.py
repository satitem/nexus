"""nexus/three_d/objects.py — şekil kataloğu: temel şekiller, torna (döndürme) nesneleri ve bileşik nesneler.

Her üretici `Ctx` alır ve `PS` (parça tanımı) listesi döndürür. Nesnelerin önü +Z'ye
bakar (araba +X'e). Konumlandırma ve zemine oturtma sahne kurucusunun işidir.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from . import prims as P
from .font import layout as font_layout
from .mesh import RGB, Mesh, Vec, v_add, v_mul, v_norm, v_sub

# ------------------------------------------------------------ renkler
WOOD = (166, 114, 72)
WOOD_DARK = (105, 70, 45)
LEAF = (78, 162, 72)
LEAF_DARK = (52, 130, 62)
PINE = (38, 118, 64)
TRUNK = (112, 80, 54)
STONE = (172, 168, 160)
STONE_DARK = (128, 124, 120)
ROOF = (183, 72, 56)
WALL = (240, 226, 198)
GLASS = (140, 196, 232)
GLASS_DARK = (62, 92, 126)
METAL = (186, 191, 199)
DARK = (42, 42, 48)
WHITE = (242, 242, 240)
RED = (214, 52, 48)
GOLD = (232, 182, 52)
ORANGE = (246, 132, 34)
YELLOW = (250, 206, 46)


class PS:
    """Parça tanımı: ad, ağ, renk, malzeme, birincil mi (kullanıcı rengi buna uygulanır)."""

    __slots__ = ("name", "mesh", "color", "material", "primary")

    def __init__(self, name: str, mesh: Mesh, color: RGB, material: str = "mat", primary: bool = False) -> None:
        self.name = name
        self.mesh = mesh
        self.color = color
        self.material = material
        self.primary = primary


class Ctx:
    """Üretici bağlamı: parametreler, ayrıntı düzeyi, tohumlu rastgelelik."""

    def __init__(self, params: Optional[Dict[str, Any]] = None, detail: float = 1.0, seed: int = 0) -> None:
        self.p: Dict[str, Any] = dict(params or {})
        self.detail = detail
        self.seed = seed
        self.rng = random.Random(seed)
        self.used: set = set()

    def num(self, key: str, default: float, lo: float, hi: float) -> float:
        v = self.p.get(key)
        if v is None:
            return default
        self.used.add(key)
        try:
            v = float(v)
        except (TypeError, ValueError):
            return default
        return max(lo, min(hi, v))

    def inum(self, key: str, default: int, lo: int, hi: int) -> int:
        return int(round(self.num(key, default, lo, hi)))

    def seg(self, n: float, lo: int = 6) -> int:
        return P.segs(n, self.detail, lo)

    def has(self, key: str) -> bool:
        return self.p.get(key) is not None


def M(*meshes: Mesh) -> Mesh:
    out = Mesh()
    for m in meshes:
        out.merge(m)
    return out


def single(name: str, mesh: Mesh, color: RGB, material: str = "mat") -> List[PS]:
    return [PS(name, mesh, color, material, True)]


def sphere_mesh(ctx: Ctx, r: float, quality: float = 1.0) -> Mesh:
    n = ctx.seg(32 * quality, 8)
    return P.uv_sphere(r, n, max(4, n // 2))


# ------------------------------------------------------------ temel şekiller
def b_cube(ctx: Ctx) -> List[PS]:
    return _box_like(ctx, 2.0, 2.0, 2.0, "küp")


def b_box(ctx: Ctx) -> List[PS]:
    return _box_like(ctx, 3.0, 1.6, 2.0, "kutu")


def _box_like(ctx: Ctx, w: float, h: float, d: float, name: str) -> List[PS]:
    dims = ctx.p.get("dims")
    if dims:
        ctx.used.add("dims")
        if len(dims) >= 3:
            w, d, h = dims[0], dims[1], dims[2]
        elif len(dims) == 2:
            w, d = dims[0], dims[1]
            h = min(w, d)
    if ctx.has("edge"):
        w = h = d = ctx.num("edge", 2.0, 0.05, 50)
    w = ctx.num("w", w, 0.05, 50)
    h = ctx.num("h", h, 0.05, 50)
    d = ctx.num("d", d, 0.05, 50)
    w, h, d = (max(0.05, min(50.0, float(v))) for v in (w, h, d))
    return [PS(name, P.box(w, h, d), (66, 133, 244), "mat", True)]


def b_sphere(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.2, 0.05, 25)
    return single("küre", sphere_mesh(ctx, r), (234, 84, 72), "parlak")


def b_icosphere(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.2, 0.05, 25)
    sub = 1 if ctx.detail < 0.45 else 2
    return single("ikosfer", P.icosphere(r, sub), (126, 87, 194))


def b_cylinder(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.0, 0.05, 25)
    h = ctx.num("h", 2.4, 0.05, 50)
    return single("silindir", P.cylinder(r, h, ctx.seg(36, 8)), (38, 166, 154))


def b_cone(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.1, 0.05, 25)
    h = ctx.num("h", 2.4, 0.05, 50)
    return single("koni", P.cone(r, h, ctx.seg(36, 8)), (255, 167, 38))


def b_torus(ctx: Ctx) -> List[PS]:
    R = ctx.num("r", 1.2, 0.1, 25)
    t = ctx.num("thick", R / 3.0, 0.02, R * 0.9)
    return single("simit", P.torus(R, t, ctx.seg(40, 10), ctx.seg(18, 6)), (208, 146, 76), "parlak")


def b_pyramid(ctx: Ctx) -> List[PS]:
    sides = ctx.inum("sides", 4, 3, 24)
    r = ctx.num("r", 1.5, 0.05, 25)
    h = ctx.num("h", 2.0, 0.05, 50)
    return single("piramit", P.pyramid(r, h, sides), (226, 190, 112))


def b_prism(ctx: Ctx) -> List[PS]:
    sides = ctx.inum("sides", 6, 3, 24)
    r = ctx.num("r", 1.0, 0.05, 25)
    h = ctx.num("h", 2.4, 0.05, 50)
    return single("prizma", P.prism(sides, r, h), (126, 87, 194))


def b_plane(ctx: Ctx) -> List[PS]:
    w, d = 5.0, 5.0
    dims = ctx.p.get("dims")
    if dims and len(dims) >= 2:
        ctx.used.add("dims")
        w, d = dims[0], dims[1]
    if ctx.has("edge"):
        w = d = ctx.num("edge", 5.0, 0.1, 50)
    w = ctx.num("w", w, 0.1, 50)
    d = ctx.num("d", d, 0.1, 50)
    return single("düzlem", P.box(min(50.0, w), 0.1, min(50.0, d)), (150, 162, 172))


def b_capsule(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 0.6, 0.05, 25)
    h = ctx.num("h", 2.8, 0.1, 50)
    return single("kapsül", P.capsule(r, max(0.0, h - 2 * r), ctx.seg(32, 8), ctx.seg(8, 3)), (236, 72, 128), "parlak")


def b_tube(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.0, 0.05, 25)
    h = ctx.num("h", 2.6, 0.05, 50)
    t = ctx.num("thick", r * 0.22, 0.01, r * 0.9)
    return single("boru", P.tube(r, r - t, h, ctx.seg(40, 8)), (160, 166, 176), "metal")


def b_disk(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.4, 0.05, 25)
    h = ctx.num("h", 0.22, 0.01, 10)
    return single("disk", P.cylinder(r, h, ctx.seg(40, 8)), (96, 176, 222))


def b_hemisphere(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.3, 0.05, 25)
    n = ctx.seg(36, 8)
    return single("yarım küre", P.hemisphere(r, n, max(3, n // 4)), (102, 174, 122))


def b_wedge(ctx: Ctx) -> List[PS]:
    w = ctx.num("w", 2.0, 0.05, 50)
    h = ctx.num("h", 1.2, 0.05, 50)
    d = ctx.num("d", 2.6, 0.05, 50)
    return single("rampa", P.wedge(w, h, d), (240, 150, 62))


def b_ring(ctx: Ctx) -> List[PS]:
    R = ctx.num("r", 1.2, 0.1, 25)
    return single("halka", P.ring(R, R * 0.28, R * 0.18, ctx.seg(48, 12), 3), (232, 182, 52), "metal")


def b_star(ctx: Ctx) -> List[PS]:
    pts = ctx.inum("sides", 5, 3, 16)
    r = ctx.num("r", 1.4, 0.1, 25)
    m = P.extrude_rounded(P.star_outline(pts, r, r * 0.45), r * 0.4, r * 0.12, 2)
    return single("yıldız", m, (250, 204, 42), "parlak")


def b_heart(ctx: Ctx) -> List[PS]:
    s = ctx.num("r", 1.4, 0.1, 25)
    out = [(x * s, y * s) for (x, y) in P.heart_outline(ctx.seg(72, 24))]
    m = P.extrude_rounded(out, s * 0.55, s * 0.2, 3, (0.0, -0.15 * s))
    return single("kalp", m, (228, 42, 82), "parlak")


def b_arrow(ctx: Ctx) -> List[PS]:
    L = ctx.num("w", 3.0, 0.2, 50)
    m = P.extrude(P.arrow_outline(L, L * 0.13, L * 0.36, L * 0.3), L * 0.12)
    return single("ok", m, (60, 140, 232))


def b_stairs(ctx: Ctx) -> List[PS]:
    n = ctx.inum("steps", 8, 2, 40)
    width = ctx.num("w", 2.0, 0.2, 50)
    rise = 0.3
    if ctx.has("h"):
        rise = ctx.num("h", n * 0.3, 0.2, 50) / n
    m = P.stairs(n, 0.45, rise, width)
    out = single("merdiven", m, (178, 176, 172), "taş")
    # yan korkuluk
    if n >= 3:
        posts = []
        for k in range(n):
            z = n * 0.45 / 2 - (k + 0.5) * 0.45
            y0 = -n * rise / 2 + (k + 1) * rise
            posts.append(P.box_at(width / 2 - 0.1, y0, z - 0.03, width / 2 - 0.04, y0 + 0.9, z + 0.03))
        z0 = n * 0.45 / 2 - 0.5 * 0.45
        z1 = n * 0.45 / 2 - (n - 0.5) * 0.45
        y0 = -n * rise / 2 + rise + 0.9
        y1 = -n * rise / 2 + n * rise + 0.9
        rail = P.cylinder_between((width / 2 - 0.07, y0, z0), (width / 2 - 0.07, y1, z1), 0.05, 8)
        out.append(PS("korkuluk", M(*posts).merge(rail), (90, 92, 98), "metal"))
    return out


def b_spring(ctx: Ctx) -> List[PS]:
    turns = ctx.num("turns", 5, 1, 30)
    R = ctx.num("r", 0.9, 0.1, 25)
    m = P.helix_tube(R, R * 0.13, turns, R * 0.55, ctx.seg(32, 10), ctx.seg(10, 5))
    return single("yay", m, (182, 188, 198), "metal")


def b_gear(ctx: Ctx) -> List[PS]:
    teeth = ctx.inum("teeth", 16, 6, 80)
    r = ctx.num("r", 1.6, 0.2, 25)
    m = P.gear(teeth, r, r * 0.14, r * 0.22, r * 0.25)
    hub = P.tube(r * 0.4, r * 0.25, r * 0.36, ctx.seg(28, 8)).rotate_x(90)
    return [PS("dişli çark", m, (150, 160, 176), "metal", True), PS("göbek", hub, (110, 118, 130), "metal")]


def b_mobius(ctx: Ctx) -> List[PS]:
    R = ctx.num("r", 1.5, 0.2, 25)
    return single("Möbius şeridi", P.mobius(R, R * 0.55, R * 0.07, ctx.seg(120, 36)), (122, 92, 204), "parlak")


def b_tetra(ctx: Ctx) -> List[PS]:
    return single("dörtyüzlü", P.tetrahedron(ctx.num("r", 1.5, 0.1, 25)), (239, 108, 0))


def b_octa(ctx: Ctx) -> List[PS]:
    return single("sekizyüzlü", P.octahedron(ctx.num("r", 1.3, 0.1, 25)), (0, 150, 136))


def b_dodeca(ctx: Ctx) -> List[PS]:
    return single("onikiyüzlü", P.dodecahedron(ctx.num("r", 1.3, 0.1, 25)), (92, 107, 192))


def b_icosa(ctx: Ctx) -> List[PS]:
    return single("yirmiyüzlü", P.icosahedron(ctx.num("r", 1.3, 0.1, 25)), (216, 67, 21))


def b_gem(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.1, 0.1, 25)
    return single("elmas", P.gem(r, r * 1.25, 8), (120, 204, 244), "cam")


def b_egg(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 0.9, 0.05, 25)
    n = ctx.seg(36, 8)
    prof = []
    rings = max(6, n // 2)
    for i in range(rings + 1):
        phi = -math.pi / 2 + math.pi * i / rings
        k = 1.0 - 0.12 * math.sin(phi)
        prof.append((0.0 if i in (0, rings) else r * math.cos(phi) * k, r * 1.3 * math.sin(phi)))
    return single("yumurta", P.lathe(prof, n), (246, 236, 214))


# ------------------------------------------------------------ torna nesneleri
def b_mug(ctx: Ctx) -> List[PS]:
    n = ctx.seg(44, 10)
    body = P.lathe([(0, 0), (0.85, 0), (0.9, 0.06), (0.9, 2.0), (0.8, 2.0), (0.8, 0.16), (0, 0.16)], n)
    handle = P.arc_tube(0.52, 0.085, -95, 95, ctx.seg(16, 6), ctx.seg(10, 5)).translate(0.92, 1.05, 0)
    return [PS("kupa", body, (236, 96, 72), "parlak", True), PS("kulp", handle, (236, 96, 72), "parlak", True)]


def b_teacup(ctx: Ctx) -> List[PS]:
    n = ctx.seg(44, 10)
    cup = P.lathe([(0, 0.12), (0.4, 0.12), (0.45, 0.18), (0.62, 0.42), (0.72, 0.98), (0.66, 0.98),
                   (0.57, 0.46), (0.42, 0.24), (0, 0.24)], n)
    saucer = P.lathe([(0, 0), (0.9, 0), (1.18, 0.12), (1.12, 0.15), (0.75, 0.08), (0, 0.08)], n)
    handle = P.arc_tube(0.22, 0.05, -90, 90, ctx.seg(12, 5), ctx.seg(8, 5)).translate(0.66, 0.62, 0)
    c = (246, 244, 238)
    return [PS("fincan", M(cup, handle), c, "parlak", True), PS("tabak", saucer, (226, 236, 246), "parlak")]


def _smooth_profile(ctrl: Sequence[Tuple[float, float]], steps: int) -> List[Tuple[float, float]]:
    """Kontrol noktalarından (r, y) Catmull-Rom eğrisi."""
    out: List[Tuple[float, float]] = []
    pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(steps):
            t = s / float(steps)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in range(2)))
    out.append(ctrl[-1])
    return out


def _vessel(ctrl: Sequence[Tuple[float, float]], wall: float, bottom: float, n: int, steps: int) -> Mesh:
    outer = _smooth_profile(ctrl, steps)
    inner = [(max(0.02, r - wall), y) for (r, y) in reversed(outer) if y >= bottom + wall * 0.5]
    prof = [(0.0, 0.0)] + outer + inner + [(0.0, bottom)]
    return P.lathe(prof, n)


def b_vase(ctx: Ctx) -> List[PS]:
    ctrl = [(0.55, 0.0), (0.82, 0.35), (1.0, 1.0), (0.82, 1.8), (0.42, 2.45), (0.46, 2.8), (0.62, 3.05)]
    return single("vazo", _vessel(ctrl, 0.07, 0.15, ctx.seg(44, 10), ctx.seg(6, 2)), (38, 150, 162), "parlak")


def b_bottle(ctx: Ctx) -> List[PS]:
    n = ctx.seg(40, 10)
    ctrl = [(0.7, 0.0), (0.72, 0.1), (0.72, 2.1), (0.6, 2.6), (0.3, 3.0), (0.26, 3.2), (0.26, 3.65)]
    outer = _smooth_profile(ctrl, ctx.seg(5, 2))
    body = P.lathe([(0.0, 0.0)] + outer + [(0.0, 3.65)], n)
    cap = P.cylinder(0.3, 0.3, n).translate(0, 3.75, 0)
    return [PS("şişe", body, (62, 158, 96), "cam", True), PS("kapak", cap, RED, "parlak")]


def b_bowl(ctx: Ctx) -> List[PS]:
    n = ctx.seg(44, 10)
    outer = [(0.6, 0.0), (0.66, 0.1)]
    for k in range(1, 9):
        a = math.pi / 2 * k / 8
        outer.append((0.66 + (1.6 - 0.66) * math.sin(a), 0.1 + 1.0 * (1 - math.cos(a))))
    inner = []
    for k in range(8, 0, -1):
        a = math.pi / 2 * k / 8
        inner.append((0.55 + (1.5 - 0.55) * math.sin(a), 0.22 + 0.88 * (1 - math.cos(a))))
    prof = [(0.0, 0.0)] + outer + inner + [(0.55, 0.22), (0.0, 0.22)]
    return single("kase", P.lathe(prof, n), (92, 150, 212), "parlak")


def b_glass(ctx: Ctx) -> List[PS]:
    n = ctx.seg(40, 10)
    m = P.lathe([(0, 0), (0.6, 0), (0.76, 2.2), (0.7, 2.2), (0.55, 0.22), (0, 0.22)], n)
    return single("bardak", m, (170, 212, 236), "cam")


def b_candle(ctx: Ctx) -> List[PS]:
    n = ctx.seg(32, 8)
    h = ctx.num("h", 2.0, 0.2, 20)
    body = P.cylinder(0.45, h, n).translate(0, h / 2, 0)
    wick = P.cylinder(0.03, 0.25, 6).translate(0, h + 0.1, 0)
    flame = P.lathe([(0, 0), (0.14, 0.12), (0.12, 0.32), (0.05, 0.5), (0, 0.62)], ctx.seg(16, 6)).translate(0, h + 0.18, 0)
    return [PS("mum", body, (250, 240, 214), "mat", True), PS("fitil", wick, DARK),
            PS("alev", flame, (255, 168, 40), "ışık")]


# ------------------------------------------------------------ bileşik nesneler
def b_house(ctx: Ctx) -> List[PS]:
    floors = ctx.inum("floors", 1, 1, 5)
    W, D, fh = 4.0, 3.0, 2.4
    H = fh * floors
    walls = P.box(W, H, D).translate(0, H / 2, 0)
    roof = P.extrude([(-W / 2 - 0.3, 0.0), (W / 2 + 0.3, 0.0), (0.0, 1.7)], D + 0.5, convex=True).translate(0, H, 0)
    chimney = P.box(0.45, 1.4, 0.45).translate(W * 0.25, H + 1.0, -D * 0.15)
    door = P.box(0.8, 1.5, 0.08).translate(0, 0.75, D / 2 + 0.02)
    wins = []
    for f in range(floors):
        y = f * fh + 1.35
        xs = (-1.3, 1.3) if f == 0 else (-1.3, 0.0, 1.3)
        for x in xs:
            wins.append(P.box(0.72, 0.72, 0.08).translate(x, y, D / 2 + 0.02))
        for sx in (-1, 1):
            wins.append(P.box(0.08, 0.72, 0.72).translate(sx * (W / 2 + 0.02), y, 0))
    return [PS("duvarlar", walls, WALL, "mat", True), PS("çatı", roof, ROOF),
            PS("baca", chimney, (150, 82, 66)), PS("kapı", door, WOOD_DARK, "ahşap"),
            PS("pencereler", M(*wins), GLASS, "cam")]


def b_tree(ctx: Ctx) -> List[PS]:
    sub = 2 if ctx.detail >= 0.6 else 1
    trunk = P.cylinder(0.22, 1.9, ctx.seg(14, 6)).translate(0, 0.95, 0)
    leaves = M(P.icosphere(1.1, sub).translate(0, 2.55, 0),
               P.icosphere(0.8, sub).translate(0.6, 2.05, 0.25),
               P.icosphere(0.75, sub).translate(-0.55, 2.15, -0.2))
    return [PS("gövde", trunk, TRUNK, "ahşap"), PS("yapraklar", leaves, LEAF, "mat", True)]


def b_pine(ctx: Ctx) -> List[PS]:
    n = ctx.seg(20, 7)
    trunk = P.cylinder(0.2, 0.9, 10).translate(0, 0.45, 0)
    cones = M(P.cone(1.35, 1.7, n).translate(0, 0.5 + 0.85, 0),
              P.cone(1.05, 1.5, n).translate(0, 1.35 + 0.75, 0),
              P.cone(0.72, 1.3, n).translate(0, 2.15 + 0.65, 0))
    out = [PS("gövde", trunk, TRUNK, "ahşap"), PS("dallar", cones, PINE, "mat", True)]
    if ctx.p.get("variant") == "xmas":
        ctx.used.add("variant")
        star = P.extrude(P.star_outline(5, 0.32, 0.14), 0.1).translate(0, 3.55, 0)
        balls = []
        for k, (yy, rr) in enumerate(((0.75, 1.1), (1.55, 0.85), (2.35, 0.55))):
            for j in range(5):
                a = j * 2 * math.pi / 5 + k * 0.6
                balls.append(P.icosphere(0.11, 1).translate(rr * math.cos(a), 0.5 + yy, rr * math.sin(a)))
        out.append(PS("yıldız", star, YELLOW, "ışık"))
        out.append(PS("süsler", M(*balls), RED, "parlak"))
    return out


def b_table(ctx: Ctx) -> List[PS]:
    L = ctx.num("w", 3.0, 0.8, 20)
    Wd = ctx.num("d", 1.8, 0.6, 20)
    H = ctx.num("h", 1.5, 0.5, 6)
    top = P.rounded_box(L, 0.14, Wd, 0.04).translate(0, H - 0.07, 0)
    legs = [P.box(0.14, H - 0.14, 0.14).translate(sx * (L / 2 - 0.2), (H - 0.14) / 2, sz * (Wd / 2 - 0.2))
            for sx in (-1, 1) for sz in (-1, 1)]
    return [PS("tabla", top, WOOD, "ahşap", True), PS("ayaklar", M(*legs), WOOD, "ahşap", True)]


def b_chair(ctx: Ctx) -> List[PS]:
    seat = P.rounded_box(0.9, 0.1, 0.9, 0.03).translate(0, 0.85, 0)
    legs = [P.box(0.08, 0.8, 0.08).translate(sx * 0.37, 0.4, sz * 0.37) for sx in (-1, 1) for sz in (-1, 1)]
    posts = [P.box(0.08, 1.0, 0.08).translate(sx * 0.37, 1.4, -0.37) for sx in (-1, 1)]
    back = P.rounded_box(0.82, 0.42, 0.07, 0.02).translate(0, 1.62, -0.37)
    return [PS("oturak", seat, WOOD, "ahşap", True), PS("iskelet", M(*(legs + posts)), WOOD_DARK, "ahşap"),
            PS("sırtlık", back, WOOD, "ahşap", True)]


def b_car(ctx: Ctx) -> List[PS]:
    n = ctx.seg(24, 8)
    body = P.rounded_box(4.0, 0.75, 1.8, 0.18).translate(0, 0.8, 0)
    cabin = P.extrude([(-1.25, 0.0), (1.05, 0.0), (0.55, 0.68), (-0.95, 0.68)], 1.56, convex=True).translate(-0.15, 1.12, 0)
    roof = P.rounded_box(1.6, 0.08, 1.64, 0.03).translate(-0.35, 1.84, 0)
    tires, hubs = [], []
    for sx in (-1, 1):
        for sz in (-1, 1):
            tires.append(P.cylinder(0.42, 0.34, n).rotate_x(90).translate(sx * 1.3, 0.42, sz * 0.84))
            hubs.append(P.cylinder(0.2, 0.36, max(8, n // 2)).rotate_x(90).translate(sx * 1.3, 0.42, sz * 0.84))
    head = [P.box(0.06, 0.16, 0.36).translate(2.0, 0.92, sz * 0.55) for sz in (-1, 1)]
    tail = [P.box(0.06, 0.14, 0.36).translate(-2.0, 0.95, sz * 0.6) for sz in (-1, 1)]
    return [PS("gövde", body, RED, "parlak", True), PS("tavan", roof, RED, "parlak", True),
            PS("camlar", cabin, (60, 80, 100), "cam"), PS("lastikler", M(*tires), (34, 34, 36)),
            PS("jantlar", M(*hubs), METAL, "metal"), PS("farlar", M(*head), (255, 244, 200), "ışık"),
            PS("stop lambaları", M(*tail), (230, 30, 30), "ışık")]


def b_rocket(ctx: Ctx) -> List[PS]:
    n = ctx.seg(32, 8)
    body = P.lathe([(0, 0.6), (0.48, 0.6), (0.55, 0.9), (0.55, 3.4), (0, 3.4)], n)
    nose_prof = [(0, 3.4), (0.55, 3.4)]
    for k in range(1, 9):
        t = k / 9.0
        nose_prof.append((0.55 * math.cos(t * math.pi / 2) ** 0.75, 3.4 + 1.7 * t))
    nose_prof.append((0, 5.1))
    nose = P.lathe(nose_prof, n)
    nozzle = P.frustum(0.42, 0.3, 0.5, n).translate(0, 0.45, 0)
    fin = P.extrude([(0.4, 0.15), (1.25, 0.0), (1.25, 0.45), (0.4, 1.9)], 0.1, convex=True)
    fins = [fin.copy().rotate_y(a) for a in (0, 90, 180, 270)]
    window = P.cylinder(0.2, 0.12, 16).rotate_x(90).translate(0, 2.7, 0.52)
    return [PS("gövde", body, WHITE, "parlak", True), PS("burun", nose, RED, "parlak"),
            PS("kanatlar", M(*fins), RED, "parlak"), PS("motor", nozzle, (90, 92, 98), "metal"),
            PS("pencere", window, (70, 150, 220), "cam")]


def _merlon_ring(R: float, y: float, count: int, w: float = 0.35, h: float = 0.45, t: float = 0.3) -> Mesh:
    out = Mesh()
    for k in range(count):
        a = 360.0 * k / count
        out.merge(P.box(w, h, t).translate(0, y + h / 2, R).rotate_y(a))
    return out


def b_tower(ctx: Ctx) -> List[PS]:
    floors = ctx.inum("floors", 5, 1, 30)
    n = ctx.seg(32, 8)
    r = 1.1
    H = 1.3 * floors
    body = P.cylinder(r, H, n).translate(0, H / 2, 0)
    walk = P.cylinder(r + 0.2, 0.3, n).translate(0, H + 0.15, 0)
    merlons = _merlon_ring(r + 0.05, H + 0.3, 10)
    roof = P.cone(r * 0.95, 1.9, n).translate(0, H + 0.3 + 0.95, 0)
    wins = []
    for k in range(floors):
        a = (k * 70.0) % 360
        wins.append(P.box(0.26, 0.5, 0.14).translate(0, 1.0 + 1.3 * k, r).rotate_y(a))
    door = P.box(0.6, 1.0, 0.16).translate(0, 0.5, r)
    return [PS("gövde", body, STONE, "taş", True), PS("mazgal", M(walk, merlons), STONE_DARK, "taş"),
            PS("çatı", roof, ROOF), PS("pencereler", M(*wins).merge(door), (50, 44, 40))]


def b_building(ctx: Ctx) -> List[PS]:
    floors = ctx.inum("floors", 8, 1, 60)
    W = D = 2.2
    fh = 0.75
    H = fh * floors
    core = P.box(W, H, D).translate(0, H / 2, 0)
    bands = [P.box(W + 0.04, fh * 0.45, D + 0.04).translate(0, k * fh + fh * 0.55, 0) for k in range(floors)]
    top = P.box(W * 0.4, 0.45, D * 0.4).translate(0, H + 0.225, 0)
    antenna = P.cylinder(0.04, 0.9, 6).translate(0.2, H + 0.9, 0.1)
    door = P.box(0.7, 0.55, 0.06).translate(0, 0.275, D / 2 + 0.03)
    return [PS("bina", core, (214, 210, 202), "mat", True), PS("camlar", M(*bands).merge(door), GLASS_DARK, "cam"),
            PS("çatı katı", M(top, antenna), (150, 150, 155), "metal")]


def b_castle(ctx: Ctx) -> List[PS]:
    n = ctx.seg(24, 8)
    S = 7.0
    towers, roofs, walls, merl = [], [], [], []
    for sx in (-1, 1):
        for sz in (-1, 1):
            towers.append(P.cylinder(0.9, 4.2, n).translate(sx * S / 2, 2.1, sz * S / 2))
            roofs.append(P.cone(1.12, 1.7, n).translate(sx * S / 2, 4.2 + 0.85, sz * S / 2))
    WH = 2.8
    walls.append(P.box(S, WH, 0.5).translate(0, WH / 2, S / 2))
    walls.append(P.box(S, WH, 0.5).translate(0, WH / 2, -S / 2))
    walls.append(P.box(0.5, WH, S).translate(S / 2, WH / 2, 0))
    walls.append(P.box(0.5, WH, S).translate(-S / 2, WH / 2, 0))
    k = -S / 2 + 1.25
    while k <= S / 2 - 1.2:
        merl.append(P.box(0.32, 0.36, 0.56).translate(k, WH + 0.18, S / 2))
        merl.append(P.box(0.32, 0.36, 0.56).translate(k, WH + 0.18, -S / 2))
        merl.append(P.box(0.56, 0.36, 0.32).translate(S / 2, WH + 0.18, k))
        merl.append(P.box(0.56, 0.36, 0.32).translate(-S / 2, WH + 0.18, k))
        k += 0.62
    keep = P.box(2.6, 4.8, 2.6).translate(0, 2.4, 0)
    for j in range(4):
        x = -1.3 + 0.2 + j * 0.733
        merl.append(P.box(0.3, 0.35, 0.3).translate(x, 4.8 + 0.175, 1.15))
        merl.append(P.box(0.3, 0.35, 0.3).translate(x, 4.8 + 0.175, -1.15))
    for j in range(1, 3):
        z = -1.3 + 0.2 + j * 0.733
        merl.append(P.box(0.3, 0.35, 0.3).translate(1.15, 4.8 + 0.175, z))
        merl.append(P.box(0.3, 0.35, 0.3).translate(-1.15, 4.8 + 0.175, z))
    gate = P.box(1.4, 1.9, 0.62).translate(0, 0.95, S / 2)
    pole = P.cylinder(0.04, 1.6, 6).translate(0, 4.8 + 0.8, 0)
    flag = P.box(0.8, 0.5, 0.04).translate(0.42, 4.8 + 1.33, 0)
    return [PS("surlar", M(*(walls + [keep])), STONE, "taş", True), PS("kuleler", M(*towers), STONE, "taş", True),
            PS("mazgallar", M(*merl), STONE_DARK, "taş"), PS("kule çatıları", M(*roofs), ROOF),
            PS("kapı", gate, (82, 52, 34), "ahşap"), PS("direk", pole, METAL, "metal"), PS("bayrak", flag, RED)]


def b_snowman(ctx: Ctx) -> List[PS]:
    body = M(sphere_mesh(ctx, 1.0).translate(0, 1.0, 0), sphere_mesh(ctx, 0.72).translate(0, 2.45, 0),
             sphere_mesh(ctx, 0.5, 0.8).translate(0, 3.42, 0))
    eyes = M(*[P.icosphere(0.07, 1).translate(sx * 0.17, 3.55, 0.44) for sx in (-1, 1)])
    buttons = M(*[P.icosphere(0.08, 1).translate(0, y, math.sqrt(max(0.0, 0.72 ** 2 - (y - 2.45) ** 2)) - 0.01)
                  for y in (2.2, 2.45, 2.7)])
    nose = P.cone(0.09, 0.55, 12).rotate_x(90).translate(0, 3.42, 0.72)
    hat = M(P.cylinder(0.55, 0.06, 24).translate(0, 3.86, 0), P.cylinder(0.36, 0.6, 24).translate(0, 4.17, 0))
    scarf = P.torus(0.5, 0.11, 24, 10).translate(0, 2.98, 0)
    arms = M(*[P.cylinder_between((sx * 0.62, 2.6, 0), (sx * 1.55, 3.25, 0), 0.05, 8) for sx in (-1, 1)])
    return [PS("gövde", body, (246, 249, 255), "mat", True), PS("gözler ve düğmeler", M(eyes, buttons), DARK),
            PS("burun", nose, ORANGE), PS("şapka", hat, (30, 30, 34)), PS("atkı", scarf, RED),
            PS("kollar", arms, TRUNK, "ahşap")]


def b_robot(ctx: Ctx) -> List[PS]:
    legs = M(*[P.box(0.45, 1.2, 0.45).translate(sx * 0.36, 0.6 + 0.12, 0) for sx in (-1, 1)])
    feet = M(*[P.box(0.56, 0.18, 0.78).translate(sx * 0.36, 0.09, 0.1) for sx in (-1, 1)])
    body = P.rounded_box(1.6, 1.5, 1.0, 0.1).translate(0, 2.05, 0)
    panel = P.box(0.8, 0.5, 0.06).translate(0, 2.2, 0.51)
    lights = M(*[P.icosphere(0.06, 1).translate(x, 2.2, 0.55) for x in (-0.25, 0.0, 0.25)])
    arms = M(*[P.box(0.32, 1.2, 0.32).translate(sx * 1.0, 2.1, 0) for sx in (-1, 1)])
    hands = M(*[P.icosphere(0.22, 2).translate(sx * 1.0, 1.38, 0) for sx in (-1, 1)])
    neck = P.cylinder(0.18, 0.3, 12).translate(0, 2.9, 0)
    head = P.rounded_box(1.1, 0.8, 0.86, 0.08).translate(0, 3.42, 0)
    eyes = M(*[P.cylinder(0.14, 0.1, 16).rotate_x(90).translate(sx * 0.25, 3.5, 0.43) for sx in (-1, 1)])
    mouth = P.box(0.5, 0.08, 0.05).translate(0, 3.22, 0.44)
    antenna = P.cylinder(0.04, 0.42, 6).translate(0, 4.02, 0)
    ball = P.icosphere(0.11, 1).translate(0, 4.27, 0)
    return [PS("gövde", M(body, head), (118, 140, 172), "metal", True),
            PS("uzuvlar", M(legs, arms, neck, antenna), (92, 102, 118), "metal"),
            PS("ayaklar ve eller", M(feet, hands), (70, 76, 88), "metal"),
            PS("panel", M(panel, mouth), DARK), PS("ışıklar", lights, (250, 200, 40), "ışık"),
            PS("gözler", eyes, (80, 224, 255), "ışık"), PS("anten ucu", ball, RED, "ışık")]


def _shade(c: RGB, f: float) -> RGB:
    if f >= 1.0:
        return tuple(int(min(255, x + (255 - x) * (f - 1.0))) for x in c)  # type: ignore[return-value]
    return tuple(int(x * f) for x in c)  # type: ignore[return-value]


def _banded_sphere(ctx: Ctx, r: float, colors: Sequence[RGB], bands: int, name: str) -> List[PS]:
    n = ctx.seg(48, 12)
    rings = max(bands * 2, (n // 2) // bands * bands)
    m = P.uv_sphere(r, n, rings)
    vs = m.vertices

    def cls(fi: int, f: Tuple[int, ...]) -> int:
        y = sum(vs[i][1] for i in f) / len(f)
        b = int((y / r + 1.0) / 2.0 * bands)
        return min(bands - 1, max(0, b)) % len(colors)

    parts = P.split_mesh(m, cls)
    return [PS("%s %d" % (name, k + 1), parts[k], colors[k], "mat", k == 0) for k in sorted(parts)]


def b_planet(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.7, 0.1, 25)
    cols = [(226, 186, 128), (196, 128, 82), (240, 214, 170), (172, 112, 76)]
    return _banded_sphere(ctx, r, cols, 9, "kuşak")


def b_saturn(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.5, 0.1, 25)
    cols = [(230, 206, 150), (206, 170, 112), (240, 222, 178)]
    out = _banded_sphere(ctx, r, cols, 7, "kuşak")
    n = ctx.seg(72, 24)
    rings = [P.lathe([(1.4 * r, -0.02 * r), (1.86 * r, -0.02 * r), (1.86 * r, 0.02 * r), (1.4 * r, 0.02 * r)], n, loop=True),
             P.lathe([(1.93 * r, -0.015 * r), (2.3 * r, -0.015 * r), (2.3 * r, 0.015 * r), (1.93 * r, 0.015 * r)], n, loop=True)]
    for m in rings:
        m.rotate_x(-18).rotate_z(12)
    for p in out:
        p.mesh.rotate_x(-18).rotate_z(12)
    out.append(PS("iç halka", rings[0], (216, 196, 150)))
    out.append(PS("dış halka", rings[1], (190, 170, 130)))
    return out


def b_earth(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.7, 0.1, 25)
    n = ctx.seg(56, 14)
    m = P.uv_sphere(r, n, n // 2)
    vs = m.vertices

    def cls(fi: int, f: Tuple[int, ...]) -> int:
        cx = sum(vs[i][0] for i in f) / len(f) / r
        cy = sum(vs[i][1] for i in f) / len(f) / r
        cz = sum(vs[i][2] for i in f) / len(f) / r
        if abs(cy) > 0.88:
            return 2
        nval = P.fbm3(cx * 1.7 + 5.3, cy * 1.7 + 1.1, cz * 1.7 + 7.7, 11, 4)
        return 1 if nval > 0.54 else 0

    parts = P.split_mesh(m, cls)
    names = {0: ("okyanus", (38, 104, 200), "parlak"), 1: ("kara", (72, 160, 82), "mat"), 2: ("buzullar", (240, 246, 252), "mat")}
    return [PS(names[k][0], parts[k], names[k][1], names[k][2], k == 0) for k in sorted(parts)]


def b_sun(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 1.8, 0.1, 25)
    return single("güneş", sphere_mesh(ctx, r), (252, 196, 46), "ışık")


def b_moon(ctx: Ctx) -> List[PS]:
    r = ctx.num("r", 0.9, 0.05, 25)
    m = P.icosphere(r, 2 if ctx.detail >= 0.5 else 1)
    vs = m.vertices
    parts = P.split_mesh(m, lambda fi, f: 1 if P.fbm3(*(v_mul(vs[f[0]], 2.4 / r)), seed=5, octaves=2) > 0.6 else 0)
    return [PS("ay yüzeyi", parts.get(0, Mesh()), (188, 188, 192), "mat", True)] + \
        ([PS("kraterler", parts[1], (140, 140, 146))] if 1 in parts else [])


def b_bridge(ctx: Ctx) -> List[PS]:
    L = ctx.num("w", 10.0, 4.0, 40)
    n = ctx.seg(28, 10)
    deck_y = 2.4
    deck = P.box(L, 0.3, 2.2).translate(0, deck_y, 0)
    R = L * 0.42
    cy = deck_y - 0.15 - R - 0.22
    a0 = math.degrees(math.asin(max(-0.99, min(0.99, -cy / R))))
    sec = [(-0.22, -1.0), (0.22, -1.0), (0.22, 1.0), (-0.22, 1.0)]
    arch = P.arc_tube(R, 0.22, a0, 180 - a0, n, section=sec).translate(0, cy, 0)
    piers = [P.box(L * 0.1, deck_y - 0.15, 2.2).translate(sx * (L / 2 - L * 0.05), (deck_y - 0.15) / 2, 0) for sx in (-1, 1)]
    cols = []
    for x in (-0.6, -0.3, 0.3, 0.6):
        xx = x * R
        y0 = cy + math.sqrt(max(0.0, R * R - xx * xx))
        h = deck_y - 0.15 - y0
        if h > 0.1:
            cols.append(P.box(0.24, h + 0.1, 1.7).translate(xx, y0 + h / 2, 0))
    rails = []
    for sz in (-1, 1):
        k = -L / 2 + 0.2
        while k <= L / 2 - 0.15:
            rails.append(P.box(0.1, 0.6, 0.1).translate(k, deck_y + 0.15 + 0.3, sz * 1.0))
            k += 1.0
        rails.append(P.box(L, 0.08, 0.1).translate(0, deck_y + 0.15 + 0.62, sz * 1.0))
    return [PS("köprü", M(deck, arch, *(piers + cols)), (196, 176, 146), "taş", True),
            PS("korkuluk", M(*rails), (70, 72, 78), "metal")]


def b_lamp(ctx: Ctx) -> List[PS]:
    n = ctx.seg(32, 8)
    base = P.cylinder(0.55, 0.12, n).translate(0, 0.06, 0)
    pole = P.cylinder(0.05, 2.0, 8).translate(0, 1.1, 0)
    shade = P.lathe([(0.95, 0.0), (1.0, 0.0), (0.52, 0.9), (0.47, 0.9)], n, loop=True).translate(0, 1.55, 0)
    bulb = P.icosphere(0.22, 2).translate(0, 1.85, 0)
    return [PS("abajur", shade, (240, 222, 172), "mat", True), PS("ayak", M(base, pole), (64, 64, 70), "metal"),
            PS("ampul", bulb, (255, 240, 170), "ışık")]


def b_sword(ctx: Ctx) -> List[PS]:
    blade = P.lathe([(0, 0), (0.2, 0), (0.2, 3.4), (0, 4.0)], 4).scale(1.0, 1.0, 0.28).translate(0, 1.25, 0)
    guard = P.rounded_box(1.3, 0.16, 0.3, 0.05).translate(0, 1.17, 0)
    grip = P.cylinder(0.085, 0.85, 12).translate(0, 0.7, 0)
    pommel = P.icosphere(0.15, 2).translate(0, 0.2, 0)
    return [PS("bıçak", blade, (214, 220, 230), "metal", True), PS("siper", M(guard, pommel), GOLD, "metal"),
            PS("kabza", grip, (96, 54, 34), "ahşap")]


_PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)],
         4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
         6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


def b_dice(ctx: Ctx) -> List[PS]:
    s = ctx.num("edge", 2.0, 0.2, 20)
    h = s / 2
    body = P.rounded_box(s, s, s, s * 0.11).translate(0, h, 0)
    faces = [(1, (0, 1, 0), (1, 0, 0), (0, 0, 1)), (6, (0, -1, 0), (1, 0, 0), (0, 0, 1)),
             (2, (0, 0, 1), (1, 0, 0), (0, 1, 0)), (5, (0, 0, -1), (1, 0, 0), (0, 1, 0)),
             (3, (1, 0, 0), (0, 0, 1), (0, 1, 0)), (4, (-1, 0, 0), (0, 0, 1), (0, 1, 0))]
    pips = Mesh()
    for (k, nrm, u, v) in faces:
        for (a, b) in _PIPS[k]:
            c = v_add(v_add(v_mul(nrm, h), v_mul(u, a * s * 0.25)), v_mul(v, b * s * 0.25))
            c = (c[0], c[1] + h, c[2])
            pips.merge(P.cylinder_between(v_sub(c, v_mul(nrm, s * 0.02)), v_add(c, v_mul(nrm, s * 0.025)), s * 0.085, 12))
    return [PS("zar", body, WHITE, "parlak", True), PS("noktalar", pips, (30, 30, 34))]


def b_chessboard(ctx: Ctx) -> List[PS]:
    n = ctx.inum("n", 8, 2, 24)
    dark, light = Mesh(), Mesh()
    for i in range(n):
        for j in range(n):
            t = P.box(1.0, 0.1, 1.0).translate(i - n / 2 + 0.5, 0.25, j - n / 2 + 0.5)
            (dark if (i + j) % 2 == 0 else light).merge(t)
    base = P.rounded_box(n + 1.0, 0.24, n + 1.0, 0.06).translate(0, 0.1, 0)
    return [PS("koyu kareler", dark, (92, 60, 40), "ahşap"), PS("açık kareler", light, (238, 218, 182), "ahşap", True),
            PS("çerçeve", base, (70, 44, 28), "ahşap")]


def _maze(n: int, rng: random.Random) -> Tuple[List[List[bool]], List[List[bool]]]:
    """DFS labirent: right[r][c] (c ile c+1 arası duvar), down[r][c] (r ile r+1 arası duvar)."""
    right = [[True] * n for _ in range(n)]
    down = [[True] * n for _ in range(n)]
    seen = [[False] * n for _ in range(n)]
    stack = [(0, 0)]
    seen[0][0] = True
    while stack:
        r, c = stack[-1]
        nb = [(dr, dc) for (dr, dc) in ((0, 1), (1, 0), (0, -1), (-1, 0))
              if 0 <= r + dr < n and 0 <= c + dc < n and not seen[r + dr][c + dc]]
        if not nb:
            stack.pop()
            continue
        dr, dc = rng.choice(nb)
        nr, nc = r + dr, c + dc
        if dr == 1:
            down[r][c] = False
        elif dr == -1:
            down[nr][nc] = False
        elif dc == 1:
            right[r][c] = False
        else:
            right[nr][nc] = False
        seen[nr][nc] = True
        stack.append((nr, nc))
    return right, down


def b_maze(ctx: Ctx) -> List[PS]:
    n = ctx.inum("n", 8, 3, 25)
    right, down = _maze(n, ctx.rng)
    t, hgt = 0.16, 0.7
    o = -n / 2.0
    walls: List[Mesh] = []

    def hwall(z: float, c0: int, c1: int) -> None:
        walls.append(P.box_at(o + c0 - t / 2, 0, z - t / 2, o + c1 + t / 2, hgt, z + t / 2))

    def vwall(x: float, r0: int, r1: int) -> None:
        walls.append(P.box_at(x - t / 2, 0, o + r0 - t / 2, x + t / 2, hgt, o + r1 + t / 2))

    # yatay çizgiler (z = o + r)
    for r in range(n + 1):
        present = []
        for c in range(n):
            if r == 0:
                present.append(c != 0)               # giriş: sol üst
            elif r == n:
                present.append(c != n - 1)           # çıkış: sağ alt
            else:
                present.append(down[r - 1][c])
        c = 0
        while c < n:
            if present[c]:
                c1 = c
                while c1 < n and present[c1]:
                    c1 += 1
                hwall(o + r, c, c1)
                c = c1
            else:
                c += 1
    # dikey çizgiler (x = o + c)
    for c in range(n + 1):
        present = []
        for r in range(n):
            present.append(True if c in (0, n) else right[r][c - 1])
        r = 0
        while r < n:
            if present[r]:
                r1 = r
                while r1 < n and present[r1]:
                    r1 += 1
                vwall(o + c, r, r1)
                r = r1
            else:
                r += 1
    base = P.box(n + 0.7, 0.2, n + 0.7).translate(0, -0.1, 0)
    start = P.icosphere(0.24, 2).translate(o + 0.5, 0.24, o + 0.5)
    end = P.icosphere(0.24, 2).translate(o + n - 0.5, 0.24, o + n - 0.5)
    return [PS("duvarlar", M(*walls), (58, 138, 74), "mat", True), PS("taban", base, (214, 198, 160)),
            PS("başlangıç", start, (70, 200, 90), "ışık"), PS("bitiş", end, (230, 60, 60), "ışık")]


_CITY_COLORS = [(222, 216, 206), (182, 194, 210), (208, 190, 168), (160, 176, 194), (236, 226, 210), (192, 204, 196),
                (214, 182, 160)]


def b_city(ctx: Ctx) -> List[PS]:
    n = ctx.inum("n", 5, 2, 12)
    rng = ctx.rng
    cell = 2.3
    size = n * cell
    ground = P.box(size + 0.8, 0.1, size + 0.8).translate(0, -0.05, 0)
    walks = Mesh()
    parks = Mesh()
    trees_l, trees_t = Mesh(), Mesh()
    bands = Mesh()
    roofs = Mesh()
    by_color: Dict[int, Mesh] = {}
    c0 = -size / 2 + cell / 2
    seg = ctx.seg(16, 8)
    for i in range(n):
        for j in range(n):
            x, z = c0 + i * cell, c0 + j * cell
            walks.merge(P.box(cell - 0.45, 0.06, cell - 0.45).translate(x, 0.03, z))
            dist = math.hypot(i - (n - 1) / 2.0, j - (n - 1) / 2.0) / max(1.0, n / 2.0)
            if rng.random() < 0.14 and n > 2:
                parks.merge(P.box(cell - 0.7, 0.05, cell - 0.7).translate(x, 0.085, z))
                for k in range(rng.randint(1, 3)):
                    tx = x + rng.uniform(-0.5, 0.5)
                    tz = z + rng.uniform(-0.5, 0.5)
                    trees_t.merge(P.cylinder(0.06, 0.4, 6).translate(tx, 0.3, tz))
                    trees_l.merge(P.icosphere(0.32, 1).translate(tx, 0.68, tz))
                continue
            h = 1.0 + 6.5 * math.exp(-dist * dist * 2.2) * rng.uniform(0.55, 1.0) + rng.uniform(0.0, 1.2)
            w = rng.uniform(1.0, cell - 0.65)
            d = rng.uniform(1.0, cell - 0.65)
            ci = rng.randrange(len(_CITY_COLORS))
            mm = by_color.setdefault(ci, Mesh())
            if rng.random() < 0.12:
                r = min(w, d) / 2
                mm.merge(P.cylinder(r, h, seg).translate(x, 0.06 + h / 2, z))
                roofs.merge(P.cylinder(r * 0.6, 0.25, seg).translate(x, 0.06 + h + 0.125, z))
                yb = 0.5
                while yb < h - 0.3:
                    bands.merge(P.cylinder(r + 0.02, 0.2, seg).translate(x, 0.06 + yb, z))
                    yb += 0.55
            else:
                mm.merge(P.box(w, h, d).translate(x, 0.06 + h / 2, z))
                roofs.merge(P.box(w * 0.45, 0.3, d * 0.45).translate(x, 0.06 + h + 0.15, z))
                yb = 0.5
                while yb < h - 0.3:
                    bands.merge(P.box(w + 0.03, 0.2, d + 0.03).translate(x, 0.06 + yb, z))
                    yb += 0.55
    out = [PS("yollar", ground, (70, 72, 78)), PS("kaldırımlar", walks, (176, 176, 172), "taş")]
    for ci in sorted(by_color):
        out.append(PS("binalar %d" % (ci + 1), by_color[ci], _CITY_COLORS[ci], "mat", True))
    if bands.faces:
        out.append(PS("camlar", bands, GLASS_DARK, "cam"))
    if roofs.faces:
        out.append(PS("çatılar", roofs, (130, 132, 138), "metal"))
    if parks.faces:
        out.append(PS("parklar", parks, (96, 172, 84)))
        out.append(PS("ağaçlar", trees_l, LEAF))
        out.append(PS("ağaç gövdeleri", trees_t, TRUNK, "ahşap"))
    return out


def b_terrain(ctx: Ctx) -> List[PS]:
    return _terrain(ctx, mountain=False)


def b_mountain(ctx: Ctx) -> List[PS]:
    return _terrain(ctx, mountain=True)


def _terrain(ctx: Ctx, mountain: bool) -> List[PS]:
    res = ctx.seg(44, 12)
    S = ctx.num("w", 12.0, 2.0, 50)
    seed = ctx.seed & 0xFFFF
    H = ctx.num("h", 4.6 if mountain else 3.0, 0.5, 30)
    wl = 0.55 if mountain else 0.85
    hs: List[List[float]] = []
    for i in range(res + 1):
        row = []
        for j in range(res + 1):
            u, v = i / res - 0.5, j / res - 0.5
            nval = P.fbm3(u * 4.0 + 10, v * 4.0 + 20, 0.5, seed, 4)
            if mountain:
                d2 = u * u + v * v
                h = 0.3 + H * (math.exp(-d2 / 0.06) * 0.85 + (nval - 0.35) * 0.55)
            else:
                h = 0.3 + H * max(0.0, (nval - 0.28) * 1.5)
            edge = min(i, j, res - i, res - j) / (res * 0.12)
            if edge < 1.0:
                h = 0.3 + (h - 0.3) * edge
            row.append(max(wl, h))
        hs.append(row)
    hmax = max(max(r) for r in hs)
    verts: List[Vec] = []
    idx = {}
    for i in range(res + 1):
        for j in range(res + 1):
            idx[(i, j)] = len(verts)
            verts.append((-S / 2 + S * i / res, hs[i][j], -S / 2 + S * j / res))
    faces: List[Tuple[int, ...]] = []
    for i in range(res):
        for j in range(res):
            a, b, c, d = idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]
            faces.append((a, d, c))
            faces.append((a, c, b))
    top_count = len(faces)
    # kenarlar ve taban
    border = [(i, 0) for i in range(res)] + [(res, j) for j in range(res)] + \
             [(i, res) for i in range(res, 0, -1)] + [(0, j) for j in range(res, 0, -1)]
    bot = {}
    for key in border:
        x, _, z = verts[idx[key]]
        bot[key] = len(verts)
        verts.append((x, 0.0, z))
    center = len(verts)
    verts.append((0.0, 0.0, 0.0))
    nb = len(border)
    for k in range(nb):
        k1 = (k + 1) % nb
        a, b = border[k], border[k1]
        faces.append((idx[a], idx[b], bot[b], bot[a]))
        faces.append((center, bot[a], bot[b]))
    m = Mesh(verts, faces).ensure_outward()
    snow = hmax * (0.78 if mountain else 0.86)
    rock = hmax * (0.5 if mountain else 0.66)

    def cls(fi: int, f: Tuple[int, ...]) -> int:
        if fi >= top_count:
            return 5
        ys = [verts[i][1] for i in f]
        if max(ys) <= wl + 1e-9:
            return 0
        avg = sum(ys) / 3.0
        if avg < wl + 0.22:
            return 1
        if avg < rock:
            return 2
        if avg < snow:
            return 3
        return 4

    parts = P.split_mesh(m, cls)
    info = {0: ("su", (52, 128, 208), "parlak"), 1: ("kum", (226, 206, 150), "mat"), 2: ("çimen", (92, 164, 72), "mat"),
            3: ("kaya", (136, 126, 116), "taş"), 4: ("kar", (244, 246, 250), "mat"), 5: ("toprak", (122, 92, 64), "mat")}
    return [PS(info[k][0], parts[k], info[k][1], info[k][2], k == 2) for k in sorted(parts)]


_ATOM = {"O": ((232, 52, 48), 0.62, "oksijen"), "H": ((244, 244, 244), 0.4, "hidrojen"),
         "C": ((64, 64, 70), 0.56, "karbon"), "N": ((60, 96, 226), 0.6, "azot")}


def _molecule_spec(kind: str) -> Tuple[List[Tuple[str, Vec]], List[Tuple[int, int, int]]]:
    if kind == "methane":
        atoms: List[Tuple[str, Vec]] = [("C", (0.0, 0.0, 0.0)), ("H", (0.0, 1.4, 0.0))]
        for k in range(3):
            a = 2 * math.pi * k / 3
            atoms.append(("H", (1.32 * math.cos(a), -0.467, 1.32 * math.sin(a))))
        return atoms, [(0, i, 1) for i in range(1, 5)]
    if kind == "co2":
        return [("C", (0.0, 0.0, 0.0)), ("O", (1.5, 0.0, 0.0)), ("O", (-1.5, 0.0, 0.0))], [(0, 1, 2), (0, 2, 2)]
    if kind == "ammonia":
        atoms = [("N", (0.0, 0.3, 0.0))]
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 2
            atoms.append(("H", (1.12 * math.cos(a), -0.15, 1.12 * math.sin(a))))
        return atoms, [(0, i, 1) for i in range(1, 4)]
    a = math.radians(104.5 / 2)
    return [("O", (0.0, 0.0, 0.0)), ("H", (1.25 * math.sin(a), -1.25 * math.cos(a), 0.0)),
            ("H", (-1.25 * math.sin(a), -1.25 * math.cos(a), 0.0))], [(0, 1, 1), (0, 2, 1)]


def b_molecule(ctx: Ctx) -> List[PS]:
    kind = str(ctx.p.get("variant") or "water")
    ctx.used.add("variant")
    atoms, bonds = _molecule_spec(kind)
    sub = 2 if ctx.detail >= 0.5 else 1
    by_el: Dict[str, Mesh] = {}
    for el, pos in atoms:
        by_el.setdefault(el, Mesh()).merge(P.icosphere(_ATOM[el][1], sub).translate(*pos))
    sticks = Mesh()
    for (a, b, order) in bonds:
        pa, pb = atoms[a][1], atoms[b][1]
        if order == 1:
            sticks.merge(P.cylinder_between(pa, pb, 0.12, 12))
        else:
            for off in (-0.13, 0.13):
                o = (0.0, off, 0.0) if abs(pb[1] - pa[1]) < 0.5 else (off, 0.0, 0.0)
                sticks.merge(P.cylinder_between(v_add(pa, o), v_add(pb, o), 0.075, 10))
    center_el = atoms[0][0]
    out = [PS(_ATOM[el][2], m, _ATOM[el][0], "parlak", el == center_el) for el, m in by_el.items()]
    out.append(PS("bağlar", sticks, (196, 198, 204), "mat"))
    return out


_BASES = [((236, 92, 80), (88, 140, 236)), ((88, 140, 236), (236, 92, 80)),
          ((100, 196, 100), (246, 200, 70)), ((246, 200, 70), (100, 196, 100))]


def b_dna(ctx: Ctx) -> List[PS]:
    turns = ctx.num("turns", 2.0, 0.5, 8)
    R, pitch = 1.0, 3.6
    per = ctx.seg(36, 12)
    sides = ctx.seg(10, 5)
    ph2 = math.radians(150)
    s1 = P.helix_tube(R, 0.13, turns, pitch, per, sides, 0.0)
    s2 = P.helix_tube(R, 0.13, turns, pitch, per, sides, ph2)
    rungs: Dict[RGB, Mesh] = {}
    count = int(turns * 10)
    for k in range(count + 1):
        t = 2 * math.pi * k / 10.0
        y = pitch * t / (2 * math.pi)
        if y > pitch * turns - 0.05:
            break
        p1 = (R * math.cos(t), y, R * math.sin(t))
        p2 = (R * math.cos(t + ph2), y, R * math.sin(t + ph2))
        mid = v_mul(v_add(p1, p2), 0.5)
        ca, cb = _BASES[ctx.rng.randrange(4)]
        rungs.setdefault(ca, Mesh()).merge(P.cylinder_between(p1, mid, 0.085, 8))
        rungs.setdefault(cb, Mesh()).merge(P.cylinder_between(mid, p2, 0.085, 8))
    names = {(236, 92, 80): "adenin", (88, 140, 236): "timin", (100, 196, 100): "guanin", (246, 200, 70): "sitozin"}
    out = [PS("omurga", M(s1, s2), (70, 116, 206), "parlak", True)]
    for c in sorted(rungs):
        out.append(PS(names.get(c, "baz"), rungs[c], c, "parlak"))
    return out


def b_text(ctx: Ctx) -> List[PS]:
    text = str(ctx.p.get("text") or "NEXUS")[:40]
    ctx.used.add("text")
    if len(text) > 14 and " " in text and "\n" not in text:
        words = text.split()
        best = 1
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            if max(len(a), len(b)) < max(len(" ".join(words[:best])), len(" ".join(words[best:]))):
                best = i
        text = " ".join(words[:best]) + "\n" + " ".join(words[best:])
    px, _ = font_layout(text)
    if not px:
        px, _ = font_layout("?")
    ps = 0.4
    depth = ctx.num("d", 0.7, 0.05, 10)
    rows: Dict[int, List[int]] = {}
    for (x, y) in px:
        rows.setdefault(y, []).append(x)
    mesh = Mesh()
    for y, xs in rows.items():
        xs = sorted(set(xs))
        k = 0
        while k < len(xs):
            k1 = k
            while k1 + 1 < len(xs) and xs[k1 + 1] == xs[k1] + 1:
                k1 += 1
            mesh.merge(P.box_at(xs[k] * ps, -(y + 1) * ps, -depth / 2, (xs[k1] + 1) * ps, -y * ps, depth / 2))
            k = k1 + 1
    return single("3B yazı", mesh, (245, 128, 36), "parlak")


# ------------------------------------------------------------ katalog
@dataclass
class ShapeDef:
    key: str
    name: str                       # Türkçe görünen ad (tekil)
    desc: str                       # kısa Türkçe açıklama
    words: Tuple[str, ...]          # tanınan sözcükler / öbekler
    builder: Callable[[Ctx], List[PS]]
    group: str = "temel"            # temel | torna | nesne
    facing: bool = False            # önü olan nesne (çember dizilişinde merkeze döner)


def _sd(key: str, name: str, desc: str, words: str, builder: Callable[[Ctx], List[PS]], group: str = "temel",
        facing: bool = False) -> ShapeDef:
    return ShapeDef(key, name, desc, tuple(w.strip() for w in words.split("|") if w.strip()), builder, group, facing)


SHAPES: Dict[str, ShapeDef] = {}
for _d in [
    _sd("cube", "küp", "eşit kenarlı kutu", "küp|cube|kübik", b_cube),
    _sd("box", "kutu", "dikdörtgen kutu (en×boy×yükseklik)", "kutu|blok|box|block|dikdörtgen prizma", b_box),
    _sd("sphere", "küre", "UV küre", "küre|top|sphere|ball|bilye|misket", b_sphere),
    _sd("icosphere", "ikosfer", "üçgenlerden küre (jeodezik)", "ikosfer|icosphere|jeodezik küre|geodezik küre|jeodezik", b_icosphere),
    _sd("cylinder", "silindir", "silindir", "silindir|cylinder|kolon|sütun", b_cylinder),
    _sd("cone", "koni", "koni", "koni|cone|külah|trafik konisi", b_cone),
    _sd("torus", "simit", "simit (torus)", "simit|torus|donut|halka simit|çörek", b_torus),
    _sd("pyramid", "piramit", "piramit (n kenarlı taban)", "piramit|pyramid|ehram", b_pyramid),
    _sd("prism", "prizma", "n-gen prizma", "prizma|prism", b_prism),
    _sd("plane", "düzlem", "ince düzlem / levha", "düzlem|levha|plaka|plane|plate|zemin", b_plane),
    _sd("capsule", "kapsül", "kapsül", "kapsül|capsule|hap", b_capsule),
    _sd("tube", "boru", "içi boş boru", "boru|tüp|pipe|tube", b_tube),
    _sd("disk", "disk", "disk", "disk|disc|daire|madeni para|jeton|coin", b_disk),
    _sd("hemisphere", "yarım küre", "yarım küre / kubbe", "yarım küre|yarımküre|kubbe|hemisphere|dome", b_hemisphere),
    _sd("wedge", "rampa", "rampa / kama", "rampa|kama|wedge|ramp|eğik düzlem", b_wedge),
    _sd("ring", "halka", "yassı halka", "halka|yüzük|ring", b_ring),
    _sd("star", "yıldız", "kalın yıldız", "yıldız|star", b_star),
    _sd("heart", "kalp", "kalın kalp", "kalp|heart", b_heart),
    _sd("arrow", "ok", "ok işareti", "ok|arrow|ok işareti", b_arrow),
    _sd("stairs", "merdiven", "n basamaklı merdiven", "merdiven|basamak|stairs|staircase|stair|ladder", b_stairs),
    _sd("spring", "yay", "sarmal yay", "yay|sarmal|helezon|spring|helix|spiral|zemberek", b_spring),
    _sd("gear", "dişli çark", "n dişli çark", "dişli çark|çark|dişli|gear|cog|cogwheel", b_gear),
    _sd("mobius", "Möbius şeridi", "Möbius şeridi (kalın)", "möbius şeridi|möbius halkası|möbius|mobius|moebius", b_mobius),
    _sd("tetrahedron", "dörtyüzlü", "düzgün dörtyüzlü", "dörtyüzlü|dört yüzlü|tetrahedron|tetrahedral|d4", b_tetra),
    _sd("octahedron", "sekizyüzlü", "düzgün sekizyüzlü", "sekizyüzlü|sekiz yüzlü|oktahedron|octahedron|d8", b_octa),
    _sd("dodecahedron", "onikiyüzlü", "düzgün onikiyüzlü", "onikiyüzlü|on iki yüzlü|dodekahedron|dodecahedron|d12", b_dodeca),
    _sd("icosahedron", "yirmiyüzlü", "düzgün yirmiyüzlü", "yirmiyüzlü|yirmi yüzlü|ikosahedron|icosahedron|d20", b_icosa),
    _sd("gem", "elmas", "kesme taş", "elmas|pırlanta|mücevher|kristal|diamond|gem|crystal|yakut taşı", b_gem),
    _sd("egg", "yumurta", "yumurta", "yumurta|egg", b_egg),
    _sd("mug", "kupa", "kulplu kupa", "kupa|kahve kupası|mug|kupa bardak", b_mug, "torna"),
    _sd("teacup", "fincan", "tabaklı fincan", "fincan|kahve fincanı|çay fincanı|cup|teacup", b_teacup, "torna"),
    _sd("vase", "vazo", "vazo", "vazo|vase|testi|çömlek", b_vase, "torna"),
    _sd("bottle", "şişe", "kapaklı şişe", "şişe|bottle", b_bottle, "torna"),
    _sd("bowl", "kase", "kase", "kase|kâse|çanak|bowl", b_bowl, "torna"),
    _sd("glass", "bardak", "bardak", "bardak|glass|tumbler", b_glass, "torna"),
    _sd("candle", "mum", "yanan mum", "mum|candle", b_candle, "torna"),
    _sd("house", "ev", "çatılı ev", "ev|kulübe|kulube|house|home|hut|cottage", b_house, "nesne", True),
    _sd("tree", "ağaç", "yuvarlak tepeli ağaç", "ağaç|tree|fidan", b_tree, "nesne"),
    _sd("pine", "çam ağacı", "çam ağacı", "çam ağacı|köknar|yılbaşı ağacı|noel ağacı|pine|fir|christmas tree", b_pine, "nesne"),
    _sd("table", "masa", "dört ayaklı masa", "masa|sehpa|table|desk", b_table, "nesne", True),
    _sd("chair", "sandalye", "sandalye", "sandalye|tabure|chair|stool", b_chair, "nesne", True),
    _sd("car", "araba", "otomobil", "araba|otomobil|araç|taksi|car|auto|automobile", b_car, "nesne", True),
    _sd("rocket", "roket", "uzay roketi", "roket|füze|uzay roketi|rocket|missile", b_rocket, "nesne"),
    _sd("tower", "kule", "taş kule (n katlı)", "kule|burç|tower", b_tower, "nesne", True),
    _sd("building", "bina", "çok katlı bina", "bina|apartman|gökdelen|plaza|building|skyscraper", b_building, "nesne", True),
    _sd("castle", "kale", "surlu kale", "kale|şato|hisar|castle|fortress", b_castle, "nesne", True),
    _sd("snowman", "kardan adam", "kardan adam", "kardan adam|kardanadam|snowman", b_snowman, "nesne", True),
    _sd("robot", "robot", "robot", "robot|android", b_robot, "nesne", True),
    _sd("planet", "gezegen", "kuşaklı gezegen", "gezegen|planet|jüpiter|jupiter", b_planet, "nesne"),
    _sd("saturn", "Satürn", "halkalı gezegen", "satürn|saturn|halkalı gezegen", b_saturn, "nesne"),
    _sd("earth", "Dünya", "kıtalı dünya küresi", "dünya|yerküre|earth|globe|dünya küresi", b_earth, "nesne"),
    _sd("sun", "güneş", "güneş", "güneş|sun", b_sun, "nesne"),
    _sd("moon", "ay", "kraterli ay / uydu", "uydu|moon|dolunay", b_moon, "nesne"),
    _sd("bridge", "köprü", "kemerli köprü", "köprü|bridge", b_bridge, "nesne"),
    _sd("lamp", "lamba", "abajurlu lamba", "lamba|abajur|lamp", b_lamp, "nesne"),
    _sd("sword", "kılıç", "kılıç", "kılıç|sword|kılınç", b_sword, "nesne"),
    _sd("dice", "zar", "noktalı zar", "zar|dice|die", b_dice, "nesne"),
    _sd("chessboard", "satranç tahtası", "satranç tahtası", "satranç tahtası|dama tahtası|satranç|chessboard|checkerboard", b_chessboard, "nesne"),
    _sd("maze", "labirent", "n×n labirent", "labirent|maze|labyrinth", b_maze, "nesne"),
    _sd("city", "şehir", "binalı şehir ızgarası", "şehir|kent|city|town|metropol", b_city, "nesne"),
    _sd("terrain", "arazi", "tepeli arazi (yükseklik haritası)", "arazi|tepe|tepeler|manzara|vadi|terrain|landscape|hill", b_terrain, "nesne"),
    _sd("mountain", "dağ", "karlı dağ", "dağ|dağlar|sıradağ|mountain|mountains|zirve", b_mountain, "nesne"),
    _sd("molecule", "molekül", "top-çubuk molekül (H2O, CH4, CO2, NH3)", "molekül|su molekülü|h2o|metan|ch4|karbondioksit|co2|amonyak|nh3|molecule|methane|ammonia", b_molecule, "nesne"),
    _sd("dna", "DNA sarmalı", "çift sarmal DNA", "dna sarmalı|dna|çift sarmal|double helix", b_dna, "nesne"),
    _sd("text", "3B yazı", "kabartma 3B yazı", "3d yazı|3b yazı|yazı|metin|text|harfler|logo", b_text, "nesne"),
]:
    SHAPES[_d.key] = _d


def build_parts(key: str, params: Optional[Dict[str, Any]] = None, detail: float = 1.0, seed: int = 0) -> Tuple[List[PS], set]:
    """Şekli üretir; (parçalar, kullanılan parametreler) döndürür."""
    d = SHAPES[key]
    ctx = Ctx(params, detail, seed)
    parts = d.builder(ctx)
    return [p for p in parts if p.mesh.faces], ctx.used


def shape_list() -> List[Tuple[str, str]]:
    return [(k, "%s — %s" % (d.name, d.desc)) for k, d in SHAPES.items()]
