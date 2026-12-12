"""nexus/three_d/prims.py — temel geometri üreticileri.

Hepsi kapalı (su geçirmez) ve dışa dönük yüzlü ağ üretir; ağlar orijin etrafında
ortalanır (yerleştirme sahne kurucusunun işidir).
"""

from __future__ import annotations

import math
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .mesh import Mesh, Vec, v_add, v_cross, v_dot, v_len, v_mul, v_norm, v_sub

P2 = Tuple[float, float]
TAU = math.pi * 2.0


def segs(n: float, detail: float = 1.0, lo: int = 6) -> int:
    """Ayrıntı katsayısına göre parça sayısı."""
    return max(lo, int(round(n * detail)))


# ------------------------------------------------------------ 2B yardımcılar
def poly_area(pts: Sequence[P2]) -> float:
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def _in_tri(p: P2, a: P2, b: P2, c: P2) -> bool:
    eps = -1e-12
    d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
    d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
    return d1 >= eps and d2 >= eps and d3 >= eps


def triangulate(pts: Sequence[P2]) -> List[Tuple[int, int, int]]:
    """Kulak kırpma (ear clipping). Basit çokgen; sonuç CCW üçgenler."""
    n = len(pts)
    if n < 3:
        return []
    idx = list(range(n))
    if poly_area(pts) < 0:
        idx.reverse()
    tris: List[Tuple[int, int, int]] = []
    guard = 0
    while len(idx) > 3 and guard < 20000:
        guard += 1
        m = len(idx)
        found = False
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = pts[i0], pts[i1], pts[i2]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                pj = pts[j]
                if pj == a or pj == b or pj == c:
                    continue
                if _in_tri(pj, a, b, c):
                    ok = False
                    break
            if ok:
                tris.append((i0, i1, i2))
                del idx[k]
                found = True
                break
        if not found:
            # Doğrusal / bozuk köşe: kapalılığı korumak için ince üçgenle çıkar.
            m = len(idx)
            best, bk = None, 0
            for k in range(m):
                a, b, c = pts[idx[k - 1]], pts[idx[k]], pts[idx[(k + 1) % m]]
                cr = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
                if best is None or cr < best:
                    best, bk = cr, k
            tris.append((idx[bk - 1], idx[bk], idx[(bk + 1) % m]))
            del idx[bk]
    if len(idx) == 3:
        tris.append((idx[0], idx[1], idx[2]))
    return tris


def regular_polygon(n: int, r: float, start_deg: float = 90.0) -> List[P2]:
    a0 = math.radians(start_deg)
    return [(r * math.cos(a0 + TAU * i / n), r * math.sin(a0 + TAU * i / n)) for i in range(n)]


def star_outline(points: int = 5, ro: float = 1.0, ri: float = 0.45) -> List[P2]:
    out: List[P2] = []
    for i in range(points * 2):
        r = ro if i % 2 == 0 else ri
        a = math.pi / 2 + math.pi * i / points
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


def heart_outline(n: int = 64) -> List[P2]:
    out: List[P2] = []
    for i in range(n):
        t = TAU * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((x / 16.0, y / 16.0))
    return out


def arrow_outline(length: float = 2.4, shaft: float = 0.36, head: float = 0.95, head_len: float = 0.85) -> List[P2]:
    h = length / 2.0
    s = shaft / 2.0
    w = head / 2.0
    x = h - head_len
    return [(-h, -s), (x, -s), (x, -w), (h, 0.0), (x, w), (x, s), (-h, s)]


# ------------------------------------------------------------ 3B temel şekiller
def box(w: float = 1.0, h: float = 1.0, d: float = 1.0) -> Mesh:
    x, y, z = w / 2.0, h / 2.0, d / 2.0
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
         (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(4, 5, 6, 7), (1, 0, 3, 2), (1, 2, 6, 5), (0, 4, 7, 3), (3, 7, 6, 2), (0, 1, 5, 4)]
    return Mesh(v, f)


def box_at(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> Mesh:
    """Köşe koordinatlarıyla kutu."""
    m = box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    return m.translate((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)


def orient_convex(m: Mesh) -> Mesh:
    """Dışbükey çokyüzlüde her yüzü merkezden dışa bakacak biçimde çevirir."""
    vs = m.vertices
    n = float(len(vs))
    c = (sum(v[0] for v in vs) / n, sum(v[1] for v in vs) / n, sum(v[2] for v in vs) / n)
    normals = m.face_normals()
    faces = []
    for f, nr in zip(m.faces, normals):
        fc = [0.0, 0.0, 0.0]
        for i in f:
            fc[0] += vs[i][0]
            fc[1] += vs[i][1]
            fc[2] += vs[i][2]
        k = float(len(f))
        d = (fc[0] / k - c[0], fc[1] / k - c[1], fc[2] / k - c[2])
        faces.append(tuple(f) if v_dot(nr, d) >= 0 else tuple(reversed(f)))
    m.faces = faces
    return m


def rounded_box(w: float, h: float, d: float, bevel: float = 0.1) -> Mesh:
    """Kenarları pahlı kutu (26 yüz)."""
    b = max(1e-4, min(bevel, w / 2.2, h / 2.2, d / 2.2))
    hx, hy, hz = w / 2.0, h / 2.0, d / 2.0
    verts: List[Vec] = []
    idx: Dict[Tuple[int, int, int, int], int] = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for axis in range(3):
                    p = [sx * (hx - b), sy * (hy - b), sz * (hz - b)]
                    p[axis] = (sx, sy, sz)[axis] * (hx, hy, hz)[axis]
                    idx[(sx, sy, sz, axis)] = len(verts)
                    verts.append((p[0], p[1], p[2]))
    faces: List[Tuple[int, ...]] = []
    # ana yüzler
    for axis in range(3):
        o = [a for a in range(3) if a != axis]
        for s in (-1, 1):
            quad = []
            for (u, w_) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                sg = [0, 0, 0]
                sg[axis] = s
                sg[o[0]] = u
                sg[o[1]] = w_
                quad.append(idx[(sg[0], sg[1], sg[2], axis)])
            faces.append(tuple(quad))
    # kenar pahları
    for i in range(3):
        for j in range(i + 1, 3):
            k = 3 - i - j
            for si in (-1, 1):
                for sj in (-1, 1):
                    def corner(sk: int, ax: int) -> int:
                        sg = [0, 0, 0]
                        sg[i] = si
                        sg[j] = sj
                        sg[k] = sk
                        return idx[(sg[0], sg[1], sg[2], ax)]
                    faces.append((corner(-1, i), corner(1, i), corner(1, j), corner(-1, j)))
    # köşe üçgenleri
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                faces.append((idx[(sx, sy, sz, 0)], idx[(sx, sy, sz, 1)], idx[(sx, sy, sz, 2)]))
    return orient_convex(Mesh(verts, faces))


def lathe(profile: Sequence[P2], n: int = 32, loop: bool = False) -> Mesh:
    """Profili (r, y) Y ekseni etrafında döndürür. r == 0 olan uçlar kutup olur."""
    verts: List[Vec] = []
    rings: List[List[int]] = []
    for (r, y) in profile:
        if r <= 1e-9 and not loop:
            rings.append([len(verts)] * n)
            verts.append((0.0, y, 0.0))
        else:
            ring = []
            for j in range(n):
                t = TAU * j / n
                ring.append(len(verts))
                verts.append((r * math.cos(t), y, r * math.sin(t)))
            rings.append(ring)
    faces: List[Tuple[int, ...]] = []
    count = len(rings) if loop else len(rings) - 1
    for i in range(count):
        a = rings[i]
        b = rings[(i + 1) % len(rings)]
        for j in range(n):
            j1 = (j + 1) % n
            q = [a[j], a[j1], b[j1], b[j]]
            f: List[int] = []
            for v in q:
                if not f or f[-1] != v:
                    f.append(v)
            if len(f) > 1 and f[0] == f[-1]:
                f.pop()
            if len(f) >= 3:
                faces.append(tuple(f))
    return Mesh(verts, faces).ensure_outward()


def uv_sphere(r: float = 1.0, n: int = 32, rings: int = 16) -> Mesh:
    prof: List[P2] = []
    for i in range(rings + 1):
        phi = -math.pi / 2 + math.pi * i / rings
        rr = r * math.cos(phi)
        prof.append((0.0 if i in (0, rings) else rr, r * math.sin(phi)))
    return lathe(prof, n)


def cylinder(r: float = 1.0, h: float = 2.0, n: int = 32) -> Mesh:
    return lathe([(0.0, -h / 2), (r, -h / 2), (r, h / 2), (0.0, h / 2)], n)


def cone(r: float = 1.0, h: float = 2.0, n: int = 32) -> Mesh:
    return lathe([(0.0, -h / 2), (r, -h / 2), (0.0, h / 2)], n)


def frustum(r1: float, r2: float, h: float, n: int = 32) -> Mesh:
    return lathe([(0.0, -h / 2), (r1, -h / 2), (r2, h / 2), (0.0, h / 2)], n)


def torus(R: float = 1.0, r: float = 0.35, n: int = 32, sides: int = 16) -> Mesh:
    prof = [(R + r * math.cos(TAU * i / sides), r * math.sin(TAU * i / sides)) for i in range(sides)]
    return lathe(prof, n, loop=True)


def tube(ro: float = 1.0, ri: float = 0.7, h: float = 2.0, n: int = 32) -> Mesh:
    return lathe([(ri, -h / 2), (ro, -h / 2), (ro, h / 2), (ri, h / 2)], n, loop=True)


def ring(R: float = 1.0, w: float = 0.3, t: float = 0.2, n: int = 40, corner: int = 3) -> Mesh:
    """Yassı, kenarları yuvarlatılmış halka."""
    c = min(w, t) * 0.35
    prof: List[P2] = []
    centers = [(R + w / 2 - c, -t / 2 + c, -90.0), (R + w / 2 - c, t / 2 - c, 0.0),
               (R - w / 2 + c, t / 2 - c, 90.0), (R - w / 2 + c, -t / 2 + c, 180.0)]
    for (cx, cy, a0) in centers:
        for k in range(corner + 1):
            a = math.radians(a0 + 90.0 * k / corner)
            prof.append((cx + c * math.cos(a), cy + c * math.sin(a)))
    return lathe(prof, n, loop=True)


def hemisphere(r: float = 1.0, n: int = 32, rings: int = 8) -> Mesh:
    prof: List[P2] = [(0.0, 0.0)]
    for i in range(rings + 1):
        phi = math.pi / 2 * i / rings
        prof.append((0.0 if i == rings else r * math.cos(phi), r * math.sin(phi)))
    return lathe(prof, n).translate(0, -r / 2.0, 0)


def capsule(r: float = 0.6, h: float = 1.6, n: int = 32, rings: int = 8) -> Mesh:
    prof: List[P2] = []
    for i in range(rings + 1):
        phi = -math.pi / 2 + math.pi / 2 * i / rings
        prof.append((0.0 if i == 0 else r * math.cos(phi), -h / 2 + r * math.sin(phi)))
    for i in range(rings + 1):
        phi = math.pi / 2 * i / rings
        prof.append((0.0 if i == rings else r * math.cos(phi), h / 2 + r * math.sin(phi)))
    return lathe(prof, n)


def pyramid(r: float = 1.0, h: float = 1.6, sides: int = 4) -> Mesh:
    base = regular_polygon(sides, r, 45.0 if sides == 4 else 90.0)
    verts: List[Vec] = [(x, -h / 2, -y) for (x, y) in base] + [(0.0, h / 2, 0.0)]
    apex = len(base)
    faces: List[Tuple[int, ...]] = [tuple(reversed(range(sides)))]
    for i in range(sides):
        faces.append((i, (i + 1) % sides, apex))
    return orient_convex(Mesh(verts, faces))


def extrude(outline: Sequence[P2], depth: float = 1.0, convex: bool = False) -> Mesh:
    """XY düzlemindeki çokgeni Z boyunca kalınlaştırır (merkez z=0)."""
    pts = list(outline)
    if poly_area(pts) < 0:
        pts.reverse()
    n = len(pts)
    d = depth / 2.0
    verts: List[Vec] = [(x, y, -d) for (x, y) in pts] + [(x, y, d) for (x, y) in pts]
    faces: List[Tuple[int, ...]] = []
    if convex:
        faces.append(tuple(range(n, 2 * n)))
        faces.append(tuple(reversed(range(n))))
    else:
        for (a, b, c) in triangulate(pts):
            faces.append((n + a, n + b, n + c))
            faces.append((c, b, a))
    for i in range(n):
        i1 = (i + 1) % n
        faces.append((i, i1, n + i1, n + i))
    return Mesh(verts, faces)


def extrude_rounded(outline: Sequence[P2], depth: float = 0.6, bevel: float = 0.15,
                    steps: int = 3, center: P2 = (0.0, 0.0)) -> Mesh:
    """Kenarları yuvarlatılmış (yastık) kalınlaştırma; içe kayma merkeze ölçekle yapılır."""
    pts = list(outline)
    if poly_area(pts) < 0:
        pts.reverse()
    n = len(pts)
    cx, cy = center
    rad = max(math.hypot(x - cx, y - cy) for (x, y) in pts) or 1.0
    layers: List[Tuple[float, float]] = []   # (z, ölçek)
    for k in range(-steps, steps + 1):
        phi = (math.pi / 2) * k / steps
        z = (depth / 2.0) * math.sin(phi)
        inset = bevel * (1.0 - math.cos(phi))
        layers.append((z, max(0.05, 1.0 - inset / rad)))
    verts: List[Vec] = []
    for (z, s) in layers:
        for (x, y) in pts:
            verts.append((cx + (x - cx) * s, cy + (y - cy) * s, z))
    faces: List[Tuple[int, ...]] = []
    L = len(layers)
    for li in range(L - 1):
        a0, b0 = li * n, (li + 1) * n
        for i in range(n):
            i1 = (i + 1) % n
            faces.append((a0 + i, a0 + i1, b0 + i1, b0 + i))
    tris = triangulate(pts)
    top = (L - 1) * n
    for (a, b, c) in tris:
        faces.append((top + a, top + b, top + c))
        faces.append((c, b, a))
    return Mesh(verts, faces)


def prism(sides: int = 6, r: float = 1.0, h: float = 2.0) -> Mesh:
    m = extrude(regular_polygon(sides, r, 90.0), h, convex=True)
    return m.rotate_x(-90)


def wedge(w: float = 2.0, h: float = 1.0, d: float = 2.0) -> Mesh:
    """Rampa / kama: arka yüksek, ön alçak."""
    m = extrude([(-d / 2, -h / 2), (d / 2, -h / 2), (-d / 2, h / 2)], w, convex=True)
    return m.rotate_y(90)


def stairs(n: int = 6, run: float = 0.5, rise: float = 0.3, width: float = 2.0) -> Mesh:
    pts: List[P2] = [(0.0, 0.0), (n * run, 0.0), (n * run, n * rise)]
    for k in range(n, 0, -1):
        pts.append(((k - 1) * run, k * rise))
        if k > 1:
            pts.append(((k - 1) * run, (k - 1) * rise))
    m = extrude(pts, width)
    m.translate(-n * run / 2.0, -n * rise / 2.0, 0.0)
    return m.rotate_y(90)


def sweep(path: Sequence[Vec], frames: Sequence[Tuple[Vec, Vec]], section: Sequence[P2],
          closed: bool = False, shift: int = 0) -> Mesh:
    """Kesiti (u, v) yol boyunca süpürür. frames[i] = (N, B). Açık yolda uçlar kapatılır."""
    m = len(section)
    verts: List[Vec] = []
    for P, (N, B) in zip(path, frames):
        for (u, v) in section:
            verts.append((P[0] + u * N[0] + v * B[0], P[1] + u * N[1] + v * B[1], P[2] + u * N[2] + v * B[2]))
    rings = len(path)
    faces: List[Tuple[int, ...]] = []
    count = rings if closed else rings - 1
    for i in range(count):
        a = i * m
        last = closed and i == rings - 1
        b = 0 if last else (i + 1) * m
        for k in range(m):
            k1 = (k + 1) % m
            if last:
                faces.append((a + k, a + k1, b + (k1 + shift) % m, b + (k + shift) % m))
            else:
                faces.append((a + k, a + k1, b + k1, b + k))
    if not closed:
        faces.append(tuple(reversed(range(m))))
        e = (rings - 1) * m
        faces.append(tuple(range(e, e + m)))
    return Mesh(verts, faces).ensure_outward()


def circle_section(r: float, sides: int) -> List[P2]:
    return [(r * math.cos(TAU * k / sides), r * math.sin(TAU * k / sides)) for k in range(sides)]


def _frames_along(path: Sequence[Vec], up: Vec = (0.0, 1.0, 0.0)) -> List[Tuple[Vec, Vec]]:
    """Yol boyunca (N, B) çerçeveleri: teğete dik, `up` vektörüne yakın."""
    out: List[Tuple[Vec, Vec]] = []
    n = len(path)
    for i in range(n):
        p0 = path[max(0, i - 1)]
        p1 = path[min(n - 1, i + 1)]
        T = v_norm(v_sub(p1, p0))
        ref = up if abs(v_dot(T, up)) < 0.95 else (1.0, 0.0, 0.0)
        Nv = v_norm(v_cross(ref, T))
        Bv = v_norm(v_cross(T, Nv))
        out.append((Nv, Bv))
    return out


def helix_tube(R: float = 1.0, r: float = 0.12, turns: float = 5.0, pitch: float = 0.45,
               per_turn: int = 32, sides: int = 10, phase: float = 0.0) -> Mesh:
    steps = max(8, int(per_turn * turns))
    path: List[Vec] = []
    frames: List[Tuple[Vec, Vec]] = []
    total = TAU * turns
    for i in range(steps + 1):
        t = total * i / steps + phase
        P = (R * math.cos(t), pitch * (t - phase) / TAU, R * math.sin(t))
        T = v_norm((-R * math.sin(t), pitch / TAU, R * math.cos(t)))
        radial = (math.cos(t), 0.0, math.sin(t))
        Nv = v_norm(v_sub(radial, v_mul(T, v_dot(radial, T))))
        Bv = v_cross(T, Nv)
        path.append(P)
        frames.append((Nv, Bv))
    return sweep(path, frames, circle_section(r, sides))


def arc_tube(R: float, r: float, a0: float, a1: float, steps: int = 16, sides: int = 10,
             section: Optional[Sequence[P2]] = None) -> Mesh:
    """XY düzleminde (merkez orijin) yay boyunca boru; açılar derece."""
    path: List[Vec] = []
    frames: List[Tuple[Vec, Vec]] = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        path.append((R * math.cos(a), R * math.sin(a), 0.0))
        frames.append(((math.cos(a), math.sin(a), 0.0), (0.0, 0.0, 1.0)))
    return sweep(path, frames, section if section is not None else circle_section(r, sides))


def mobius(R: float = 1.4, w: float = 0.8, t: float = 0.12, n: int = 96) -> Mesh:
    sec = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
    path: List[Vec] = []
    frames: List[Tuple[Vec, Vec]] = []
    for i in range(n):
        a = TAU * i / n
        tw = a / 2.0
        radial = (math.cos(a), 0.0, math.sin(a))
        up = (0.0, 1.0, 0.0)
        Nv = v_add(v_mul(radial, math.cos(tw)), v_mul(up, math.sin(tw)))
        Bv = v_add(v_mul(radial, -math.sin(tw)), v_mul(up, math.cos(tw)))
        path.append((R * math.cos(a), 0.0, R * math.sin(a)))
        frames.append((Nv, Bv))
    return sweep(path, frames, sec, closed=True, shift=2)


def gear(teeth: int = 16, r: float = 1.5, depth: float = 0.25, thick: float = 0.4, hole: float = 0.35) -> Mesh:
    """Dişli çark: XY düzleminde, Z kalınlığında, ortası delik."""
    rt = r
    rr = r - depth
    ri = max(0.05, min(hole, rr * 0.8))
    outer: List[P2] = []
    angs: List[float] = []
    p = TAU / teeth
    for k in range(teeth):
        a0 = p * k
        for (fa, rad) in ((0.0, rr), (0.2, rt), (0.48, rt), (0.68, rr)):
            angs.append(a0 + fa * p)
            outer.append((rad * math.cos(a0 + fa * p), rad * math.sin(a0 + fa * p)))
    n = len(outer)
    inner = [(ri * math.cos(a), ri * math.sin(a)) for a in angs]
    h = thick / 2.0
    verts: List[Vec] = []
    for (x, y) in outer:
        verts.append((x, y, -h))
    for (x, y) in outer:
        verts.append((x, y, h))
    for (x, y) in inner:
        verts.append((x, y, -h))
    for (x, y) in inner:
        verts.append((x, y, h))
    Ob, Of, Ib, If = 0, n, 2 * n, 3 * n
    faces: List[Tuple[int, ...]] = []
    for i in range(n):
        i1 = (i + 1) % n
        faces.append((If + i, Of + i, Of + i1))
        faces.append((If + i, Of + i1, If + i1))
        faces.append((Ob + i1, Ob + i, Ib + i))
        faces.append((Ib + i1, Ob + i1, Ib + i))
        faces.append((Ob + i, Ob + i1, Of + i1, Of + i))
        faces.append((Ib + i1, Ib + i, If + i, If + i1))
    return Mesh(verts, faces).ensure_outward()


# ------------------------------------------------------------ çokyüzlüler
def icosahedron(r: float = 1.0) -> Mesh:
    t = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
           (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    vs = [v_mul(v_norm((float(a), float(b), float(c))), r) for (a, b, c) in raw]
    fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
          (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
          (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return orient_convex(Mesh(vs, list(fs)))


def icosphere(r: float = 1.0, subdiv: int = 2) -> Mesh:
    m = icosahedron(1.0)
    verts = list(m.vertices)
    faces = list(m.faces)
    for _ in range(max(0, min(subdiv, 5))):
        cache: Dict[Tuple[int, int], int] = {}

        def mid(a: int, b: int) -> int:
            key = (a, b) if a < b else (b, a)
            i = cache.get(key)
            if i is None:
                i = len(verts)
                verts.append(v_norm(v_mul(v_add(verts[a], verts[b]), 0.5)))
                cache[key] = i
            return i

        nf = []
        for (a, b, c) in faces:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf.extend([(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)])
        faces = nf
    return Mesh([v_mul(v, r) for v in verts], faces)


def tetrahedron(r: float = 1.0) -> Mesh:
    s = r / math.sqrt(3.0)
    vs = [(s, s, s), (s, -s, -s), (-s, s, -s), (-s, -s, s)]
    m = orient_convex(Mesh(vs, [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)]))
    # bir yüz alta gelsin
    return _face_down(m)


def octahedron(r: float = 1.0) -> Mesh:
    vs = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]
    fs = [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)]
    return orient_convex(Mesh([(float(a), float(b), float(c)) for (a, b, c) in vs], fs))


def _order_around(points: List[Vec], idxs: List[int], axis: Vec) -> List[int]:
    c = (sum(points[i][0] for i in idxs) / len(idxs), sum(points[i][1] for i in idxs) / len(idxs),
         sum(points[i][2] for i in idxs) / len(idxs))
    ref = v_norm(v_sub(points[idxs[0]], c))
    other = v_cross(axis, ref)
    return sorted(idxs, key=lambda i: math.atan2(v_dot(v_sub(points[i], c), other), v_dot(v_sub(points[i], c), ref)))


def dodecahedron(r: float = 1.0) -> Mesh:
    ico = icosahedron(1.0)
    cents: List[Vec] = []
    for f in ico.faces:
        a, b, c = (ico.vertices[i] for i in f)
        cents.append(v_mul(v_norm(((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3)), r))
    faces: List[Tuple[int, ...]] = []
    for vi, v in enumerate(ico.vertices):
        adj = [fi for fi, f in enumerate(ico.faces) if vi in f]
        faces.append(tuple(_order_around(cents, adj, v)))
    return _face_down(orient_convex(Mesh(cents, faces)))


def _face_down(m: Mesh) -> Mesh:
    """İlk yüzün normali aşağı (-Y) bakacak şekilde döndürür (masaya oturan çokyüzlü)."""
    n = m.face_normals()[0]
    return m.apply(rotation_between(n, (0.0, -1.0, 0.0)))


def gem(r: float = 1.0, h: float = 1.3, facets: int = 8) -> Mesh:
    return lathe([(0.0, 0.0), (r, 0.62 * h), (0.62 * r, h), (0.0, h)], facets).translate(0, -h / 2, 0)


# ------------------------------------------------------------ yönelim yardımcıları
def rotation_between(a: Vec, b: Vec) -> List[List[float]]:
    """a birim vektörünü b'ye çeviren dönüş matrisi (Rodrigues)."""
    a = v_norm(a)
    b = v_norm(b)
    v = v_cross(a, b)
    c = v_dot(a, b)
    if c < -0.999999:
        axis = v_norm(v_cross(a, (1.0, 0.0, 0.0)))
        if v_len(v_cross(a, (1.0, 0.0, 0.0))) < 1e-6:
            axis = v_norm(v_cross(a, (0.0, 0.0, 1.0)))
        x, y, z = axis
        return [[2 * x * x - 1, 2 * x * y, 2 * x * z], [2 * x * y, 2 * y * y - 1, 2 * y * z],
                [2 * x * z, 2 * y * z, 2 * z * z - 1]]
    k = 1.0 / (1.0 + c)
    vx, vy, vz = v
    return [[1 - k * (vy * vy + vz * vz), k * vx * vy - vz, k * vx * vz + vy],
            [k * vx * vy + vz, 1 - k * (vx * vx + vz * vz), k * vy * vz - vx],
            [k * vx * vz - vy, k * vy * vz + vx, 1 - k * (vx * vx + vy * vy)]]


def cylinder_between(p0: Vec, p1: Vec, r: float, n: int = 12) -> Mesh:
    d = v_sub(p1, p0)
    L = v_len(d)
    m = cylinder(r, max(L, 1e-4), n)
    m.apply(rotation_between((0.0, 1.0, 0.0), d))
    mid = v_mul(v_add(p0, p1), 0.5)
    return m.translate(mid[0], mid[1], mid[2])


def split_mesh(m: Mesh, classify: Callable[[int, Tuple[int, ...]], int]) -> Dict[int, Mesh]:
    """Yüzleri sınıflara ayırıp her sınıf için ayrı ağ döndürür (köşe konumları aynen korunur)."""
    out: Dict[int, Mesh] = {}
    remaps: Dict[int, Dict[int, int]] = {}
    for fi, f in enumerate(m.faces):
        c = classify(fi, f)
        mm = out.get(c)
        if mm is None:
            mm = out[c] = Mesh()
            remaps[c] = {}
        rm = remaps[c]
        nf = []
        for i in f:
            j = rm.get(i)
            if j is None:
                j = rm[i] = len(mm.vertices)
                mm.vertices.append(m.vertices[i])
            nf.append(j)
        mm.faces.append(tuple(nf))
    return out


# ------------------------------------------------------------ gürültü
def _hash3(ix: int, iy: int, iz: int, seed: int) -> float:
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 144665) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFF) / 65535.0


def value_noise3(x: float, y: float, z: float, seed: int = 0) -> float:
    """[0, 1] aralığında yumuşak 3B değer gürültüsü."""
    ix, iy, iz = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
    fx, fy, fz = x - ix, y - iy, z - iz
    ux, uy, uz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)

    def lerp(a: float, b: float, t: float) -> float:
        return a + (b - a) * t

    c = [[[_hash3(ix + dx, iy + dy, iz + dz, seed) for dz in (0, 1)] for dy in (0, 1)] for dx in (0, 1)]
    x00 = lerp(c[0][0][0], c[1][0][0], ux)
    x10 = lerp(c[0][1][0], c[1][1][0], ux)
    x01 = lerp(c[0][0][1], c[1][0][1], ux)
    x11 = lerp(c[0][1][1], c[1][1][1], ux)
    return lerp(lerp(x00, x10, uy), lerp(x01, x11, uy), uz)


def fbm3(x: float, y: float, z: float, seed: int = 0, octaves: int = 4) -> float:
    total, amp, freq, norm_ = 0.0, 1.0, 1.0, 0.0
    for o in range(octaves):
        total += amp * value_noise3(x * freq, y * freq, z * freq, seed + o * 31)
        norm_ += amp
        amp *= 0.5
        freq *= 2.0
    return total / norm_
