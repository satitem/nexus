"""nexus/three_d/render.py — saf Python yazılım rasterleştirici + PNG yazıcı.

Z-tamponu, arka yüz ayıklama, köşe başına (Gouraud) Lambert + ortam + kenar ışığı,
parlak/metal yüzeylerde beyaza kayan vurgu, yumuşak zemin gölgesi (yukarıdan kaplama
haritası), yumuşak arka plan geçişi. Hazırlık verisi sahne nesnesinde saklanır; aynı sahne
için art arda kare çizimi (nexus-video) hızlıdır.
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .mesh import Scene

LEVELS = 64              # renk başına parlaklık basamağı
SHADOW_LEVELS = 16
CREASE_COS = math.cos(math.radians(38.0))
VFOV = math.radians(34.0)
MASK = 72                # gölge haritası çözünürlüğü (hesap)
MASK_UP = 3              # çizimde kullanılan çift doğrusal büyütme katsayısı
FIT_MARGIN = 0.82        # kadrajda bırakılan pay (1 = kenara dayalı)
FIT_YAWS = 16            # kadraj hesabında denenen bakış açısı sayısı
FIT_POINTS = 900         # kadraj hesabında kullanılan en fazla nokta


class _Prep:
    __slots__ = ("key", "px", "py", "pz", "nx", "ny", "nz", "tris", "colors", "center", "radius",
                 "mask", "mask_box", "mask_n", "ground_cols", "ymin", "fitpts", "fits")


def corner_normals(m: Any, crease_cos: float = CREASE_COS) -> List[List[Tuple[float, float, float]]]:
    """Yüz köşesi başına normal: kırışık açısından (38°) küçük komşu yüzler yumuşatılır."""
    fns = m.face_normals()
    inc: Dict[int, List[int]] = {}
    for fi, f in enumerate(m.faces):
        for v in f:
            lst = inc.get(v)
            if lst is None:
                inc[v] = [fi]
            else:
                lst.append(fi)
    out: List[List[Tuple[float, float, float]]] = []
    for fi, f in enumerate(m.faces):
        fnx, fny, fnz = fns[fi]
        cs = []
        for v in f:
            sx = sy = sz = 0.0
            for g in inc[v]:
                gx, gy, gz = fns[g]
                if fnx * gx + fny * gy + fnz * gz >= crease_cos:
                    sx += gx
                    sy += gy
                    sz += gz
            ln = math.sqrt(sx * sx + sy * sy + sz * sz)
            if ln < 1e-12:
                cs.append((fnx, fny, fnz))
            else:
                cs.append((sx / ln, sy / ln, sz / ln))
        out.append(cs)
    return out


def _scene_key(scene: Scene) -> Tuple:
    """Önbellek anahtarı: ağ kimliği + boyutlar + ilk/son köşe (yerinde taşıma/döndürme yakalanır)."""
    out = []
    for p in scene.parts:
        vs = p.mesh.vertices
        out.append((id(p.mesh), id(vs), len(vs), len(p.mesh.faces), tuple(vs[0]) if vs else None,
                    tuple(vs[-1]) if vs else None, tuple(p.color), p.material, p.name == "zemin"))
    return tuple(out)


def _prepare(scene: Scene) -> _Prep:
    key = _scene_key(scene)
    old = getattr(scene, "_nx_render_prep", None)
    if old is not None and old.key == key:
        return old
    px: List[float] = []
    py: List[float] = []
    pz: List[float] = []
    nx: List[float] = []
    ny: List[float] = []
    nz: List[float] = []
    tris: List[Tuple[int, int, int, int]] = []
    colors: List[Tuple[Tuple[int, int, int], str]] = []
    cidx: Dict[Tuple[Tuple[int, int, int], str], int] = {}
    ground_cols = set()
    for part in scene.parts:
        ck = (tuple(int(c) for c in part.color), part.material)
        ci = cidx.get(ck)  # type: ignore[arg-type]
        if ci is None:
            ci = len(colors)
            cidx[ck] = ci  # type: ignore[index]
            colors.append(ck)  # type: ignore[arg-type]
        if part.name == "zemin":
            ground_cols.add(ci)
        m = part.mesh
        vs = m.vertices
        cn = corner_normals(m)
        rv: Dict[Tuple[int, int, int, int], int] = {}
        for fi, f in enumerate(m.faces):
            corner = []
            for v, (sx, sy, sz) in zip(f, cn[fi]):
                k = (v, int(sx * 512), int(sy * 512), int(sz * 512))
                ri = rv.get(k)
                if ri is None:
                    ri = len(px)
                    rv[k] = ri
                    x, y, z = vs[v]
                    px.append(x)
                    py.append(y)
                    pz.append(z)
                    nx.append(sx)
                    ny.append(sy)
                    nz.append(sz)
                corner.append(ri)
            a = corner[0]
            for k2 in range(1, len(corner) - 1):
                tris.append((a, corner[k2], corner[k2 + 1], ci))
    pr = _Prep()
    pr.key = key
    pr.px, pr.py, pr.pz, pr.nx, pr.ny, pr.nz = px, py, pz, nx, ny, nz
    pr.tris = tris
    pr.colors = colors
    pr.ground_cols = ground_cols
    if px:
        lo = (min(px), min(py), min(pz))
        hi = (max(px), max(py), max(pz))
        c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)
        r = 0.0
        for i in range(len(px)):
            dx, dy, dz = px[i] - c[0], py[i] - c[1], pz[i] - c[2]
            d = dx * dx + dy * dy + dz * dz
            if d > r:
                r = d
        pr.center = c
        pr.radius = max(0.05, math.sqrt(r))
        pr.ymin = lo[1]
        pr.fitpts = _fit_points(px, py, pz, c)
    else:
        pr.center = (0.0, 0.0, 0.0)
        pr.radius = 1.0
        pr.ymin = 0.0
        pr.fitpts = []
    pr.fits = {}
    pr.mask, pr.mask_box = _shadow_mask(pr)
    pr.mask_n = MASK
    if pr.mask is not None:
        pr.mask = _upsample(pr.mask, MASK, MASK_UP)
        pr.mask_n = MASK * MASK_UP
        x0, z0, span, cell = pr.mask_box
        pr.mask_box = (x0, z0, span, cell / MASK_UP)
    try:
        setattr(scene, "_nx_render_prep", pr)
    except Exception:
        pass
    return pr


def _fit_points(px: List[float], py: List[float], pz: List[float],
                c: Tuple[float, float, float]) -> List[Tuple[float, float, float]]:
    """Kadraj için seyreltilmiş nokta kümesi (merkeze göre); uç noktalar her zaman dahil."""
    n = len(px)
    step = max(1, n // FIT_POINTS)
    idx = set(range(0, n, step))
    for key in (lambda i: px[i], lambda i: py[i], lambda i: pz[i], lambda i: px[i] + py[i] + pz[i],
                lambda i: px[i] - py[i] + pz[i], lambda i: px[i] + py[i] - pz[i], lambda i: -px[i] + py[i] + pz[i]):
        idx.add(min(range(n), key=key))
        idx.add(max(range(n), key=key))
    cx, cy, cz = c
    return [(px[i] - cx, py[i] - cy, pz[i] - cz) for i in sorted(idx)]


def _fit_distance(pr: _Prep, pitch: float, aspect: float) -> float:
    """Verilen eğim ve en-boy oranında sahneyi her yaw açısında kadraja sığdıran uzaklık.

    Yaw'dan bağımsızdır: dönen kamerada (nexus-video) nesne büyüyüp küçülmez."""
    key = (round(pitch, 3), round(aspect, 3))
    d = pr.fits.get(key)
    if d is not None:
        return d
    tv = math.tan(VFOV / 2) * FIT_MARGIN
    th = tv * aspect
    cp, sp = math.cos(pitch), math.sin(pitch)
    best = 0.0
    rmax = 0.0
    pts = pr.fitpts
    for (ox, oy, oz) in pts:
        rr = ox * ox + oy * oy + oz * oz
        if rr > rmax:
            rmax = rr
    for k in range(FIT_YAWS):
        a = 2.0 * math.pi * k / FIT_YAWS
        dx, dy, dz = cp * math.sin(a), sp, cp * math.cos(a)
        fx, fy, fz = -dx, -dy, -dz
        rl = math.sqrt(fx * fx + fz * fz) or 1.0
        rx, rz = -fz / rl, fx / rl
        ux, uy, uz = -rz * fy, rz * fx - rx * fz, rx * fy
        ith, itv = 1.0 / th, 1.0 / tv
        for (ox, oy, oz) in pts:
            of = ox * fx + oy * fy + oz * fz
            xr = ox * rx + oz * rz
            yu = ox * ux + oy * uy + oz * uz
            need = (xr if xr > 0 else -xr) * ith
            nv = (yu if yu > 0 else -yu) * itv
            if nv > need:
                need = nv
            need -= of
            if need > best:
                best = need
    d = max(best, math.sqrt(rmax) * 1.08, 0.05)
    if len(pr.fits) > 64:
        pr.fits.clear()
    pr.fits[key] = d
    return d


def _upsample(g: List[float], n: int, k: int) -> List[float]:
    """n×n ızgarayı çift doğrusal olarak k kat büyütür (yumuşak gölge kenarı)."""
    m = n * k
    out = [0.0] * (m * m)
    for j in range(m):
        fy = (j + 0.5) / k - 0.5
        j0 = int(math.floor(fy))
        ty = fy - j0
        j1 = min(n - 1, j0 + 1)
        j0 = max(0, j0)
        r0 = j0 * n
        r1 = j1 * n
        row = j * m
        for i in range(m):
            fx = (i + 0.5) / k - 0.5
            i0 = int(math.floor(fx))
            tx = fx - i0
            i1 = min(n - 1, i0 + 1)
            i0 = max(0, i0)
            a = g[r0 + i0] + (g[r0 + i1] - g[r0 + i0]) * tx
            b = g[r1 + i0] + (g[r1 + i1] - g[r1 + i0]) * tx
            out[row + i] = a + (b - a) * ty
    return out


def _shadow_mask(pr: _Prep) -> Tuple[Optional[List[float]], Tuple[float, float, float, float]]:
    """Yukarıdan bakışla bulanık kaplama haritası (temas gölgesi)."""
    if not pr.px:
        return None, (0.0, 0.0, 1.0, 1.0)
    px, py, pz = pr.px, pr.py, pr.pz
    ymin = pr.ymin
    idx = [t for t in pr.tris if t[3] not in pr.ground_cols]
    if not idx:
        return None, (0.0, 0.0, 1.0, 1.0)
    xs = [px[i] for t in idx for i in t[:3]]
    zs = [pz[i] for t in idx for i in t[:3]]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    span = max(x1 - x0, z1 - z0, 0.1)
    pad = span * 0.18
    x0 -= pad
    z0 -= pad
    span += 2 * pad
    cell = span / MASK
    grid = [0.0] * (MASK * MASK)
    height = max(0.1, max(py) - ymin)
    for (a, b, c, _) in idx:
        # yere yakın üçgenler daha koyu gölge
        lowest = min(py[a], py[b], py[c]) - ymin
        if lowest > height * 0.6:
            continue
        w = 1.0 - 0.6 * lowest / height
        ax, az = (px[a] - x0) / cell, (pz[a] - z0) / cell
        bx, bz = (px[b] - x0) / cell, (pz[b] - z0) / cell
        cx, cz = (px[c] - x0) / cell, (pz[c] - z0) / cell
        area = (bx - ax) * (cz - az) - (cx - ax) * (bz - az)
        if abs(area) < 1e-9:
            continue
        i0 = max(0, int(min(ax, bx, cx)))
        i1 = min(MASK - 1, int(max(ax, bx, cx)))
        j0 = max(0, int(min(az, bz, cz)))
        j1 = min(MASK - 1, int(max(az, bz, cz)))
        inv = 1.0 / area
        for j in range(j0, j1 + 1):
            zc = j + 0.5
            row = j * MASK
            for i in range(i0, i1 + 1):
                xc = i + 0.5
                w0 = ((bx - xc) * (cz - zc) - (cx - xc) * (bz - zc)) * inv
                w1 = ((cx - xc) * (az - zc) - (ax - xc) * (cz - zc)) * inv
                if w0 >= -0.02 and w1 >= -0.02 and w0 + w1 <= 1.02:
                    if grid[row + i] < w:
                        grid[row + i] = w
    rad = 3
    for _ in range(2):
        grid = _blur(grid, rad)
    return grid, (x0, z0, span, cell)


def _blur(g: List[float], r: int) -> List[float]:
    n = MASK
    out = [0.0] * (n * n)
    k = 1.0 / (2 * r + 1)
    for j in range(n):
        row = j * n
        acc = 0.0
        for i in range(-r, r + 1):
            if 0 <= i < n:
                acc += g[row + i]
        for i in range(n):
            out[row + i] = acc * k
            a = i + r + 1
            b = i - r
            if a < n:
                acc += g[row + a]
            if b >= 0:
                acc -= g[row + b]
    res = [0.0] * (n * n)
    for i in range(n):
        acc = 0.0
        for j in range(-r, r + 1):
            if 0 <= j < n:
                acc += out[j * n + i]
        for j in range(n):
            res[j * n + i] = acc * k
            a = j + r + 1
            b = j - r
            if a < n:
                acc += out[a * n + i]
            if b >= 0:
                acc -= out[b * n + i]
    return res


def _palette(colors: List[Tuple[Tuple[int, int, int], str]]) -> List[bytes]:
    pal: List[bytes] = []
    for (rgb, mat) in colors:
        r0, g0, b0 = rgb
        for l in range(LEVELS):
            t = l / 40.0                       # 0 .. ~1.58
            if t <= 1.0:
                r, g, b = r0 * t, g0 * t, b0 * t
            else:
                k = (t - 1.0) / 0.575 * (0.75 if mat in ("parlak", "metal", "cam") else 0.35)
                r, g, b = r0 + (255 - r0) * k, g0 + (255 - g0) * k, b0 + (255 - b0) * k
            pal.append(bytes((min(255, int(r)), min(255, int(g)), min(255, int(b)))))
    return pal


def _bg_rows(h: int, background: Optional[Tuple[int, int, int]]) -> List[Tuple[int, int, int]]:
    """Arka plan satır renkleri: renk verilirse düz (renk anahtarlama için), yoksa yumuşak geçiş."""
    if background is not None:
        flat = tuple(max(0, min(255, int(c))) for c in background)
        return [flat] * h  # type: ignore[list-item]
    rows = []
    top = (246, 248, 252)
    bot = (200, 208, 222)
    for y in range(h):
        t = y / max(1, h - 1)
        t = t * t * (3 - 2 * t)
        rows.append(tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))  # type: ignore[misc]
    return rows  # type: ignore[return-value]


def _render(scene: Scene, width: int, height: int, yaw_deg: float, pitch_deg: float,
            distance: Optional[float], background: Optional[Tuple[int, int, int]], ss: int = 1) -> bytes:
    width = max(1, int(width))
    height = max(1, int(height))
    W, H = width * ss, height * ss
    pr = _prepare(scene)
    # kamera
    cx, cy, cz = pr.center
    aspect = W / float(H)
    yaw, pitch = math.radians(yaw_deg), math.radians(max(-89.0, min(89.0, pitch_deg)))
    dist = float(distance) if distance else _fit_distance(pr, pitch, aspect)
    ex = cx + dist * math.cos(pitch) * math.sin(yaw)
    ey = cy + dist * math.sin(pitch)
    ez = cz + dist * math.cos(pitch) * math.cos(yaw)
    fx, fy, fz = cx - ex, cy - ey, cz - ez
    fl = math.sqrt(fx * fx + fy * fy + fz * fz) or 1.0
    fx, fy, fz = fx / fl, fy / fl, fz / fl
    rx, ry, rz = -fz, 0.0, fx            # f × (0,1,0)
    rl = math.sqrt(rx * rx + rz * rz) or 1.0
    rx, rz = rx / rl, rz / rl
    ux, uy, uz = ry * fz - rz * fy, rz * fx - rx * fz, rx * fy - ry * fx
    focal = (H / 2.0) / math.tan(VFOV / 2)
    hw, hh = W / 2.0, H / 2.0
    # ışıklar (kameraya göre)
    def lv(a: float, b: float, c: float) -> Tuple[float, float, float]:
        x = a * rx + b * ux - c * fx
        y = a * ry + b * uy - c * fy
        z = a * rz + b * uz - c * fz
        n = math.sqrt(x * x + y * y + z * z)
        return x / n, y / n, z / n
    k1 = lv(-0.55, 0.85, 0.6)
    k2 = lv(0.8, 0.15, 0.25)
    vx, vy, vz = -fx, -fy, -fz
    hxv, hyv, hzv = k1[0] + vx, k1[1] + vy, k1[2] + vz
    hl = math.sqrt(hxv * hxv + hyv * hyv + hzv * hzv) or 1.0
    hxv, hyv, hzv = hxv / hl, hyv / hl, hzv / hl
    # köşe dönüşümü
    PX, PY, PZ, NX, NY, NZ = pr.px, pr.py, pr.pz, pr.nx, pr.ny, pr.nz
    nv = len(PX)
    sx = [0.0] * nv
    sy = [0.0] * nv
    sq = [0.0] * nv
    near = dist * 0.02
    for i in range(nv):
        dx, dy, dz = PX[i] - ex, PY[i] - ey, PZ[i] - ez
        zc = dx * fx + dy * fy + dz * fz
        if zc < near:
            sq[i] = -1.0
            continue
        inv = 1.0 / zc
        sx[i] = hw + focal * (dx * rx + dz * rz) * inv
        sy[i] = hh - focal * (dx * ux + dy * uy + dz * uz) * inv
        sq[i] = inv
    # köşe başına ışık (renk/malzeme türüne göre ayrı hesap gerekmez: düzeyler)
    lit = [0.0] * nv
    spec = [0.0] * nv
    for i in range(nv):
        a, b, c = NX[i], NY[i], NZ[i]
        d1 = a * k1[0] + b * k1[1] + c * k1[2]
        d2 = a * k2[0] + b * k2[1] + c * k2[2]
        dv = a * vx + b * vy + c * vz
        rim = 1.0 - abs(dv)
        lit[i] = 0.30 + 0.10 * b + 0.66 * (d1 if d1 > 0 else 0.0) + 0.16 * (d2 if d2 > 0 else 0.0) + 0.18 * rim * rim * rim
        dh = a * hxv + b * hyv + c * hzv
        spec[i] = dh ** 24 if dh > 0 else 0.0
    mats = [m for (_, m) in pr.colors]
    ncol = len(pr.colors)
    pal = _palette(pr.colors)
    bg_base = ncol * LEVELS
    rows = _bg_rows(H, background)
    for y in range(H):
        r0, g0, b0 = rows[y]
        for s in range(SHADOW_LEVELS):
            k = 1.0 - 0.38 * s / (SHADOW_LEVELS - 1)
            pal.append(bytes((int(r0 * k), int(g0 * k), int(b0 * k))))
    N = W * H
    zb = [0.0] * N
    cb: List[int] = []
    for y in range(H):
        cb.extend([bg_base + y * SHADOW_LEVELS] * W)
    top_level = LEVELS - 1.001
    # üçgenler
    for (a, b, c, ci) in pr.tris:
        qa, qb, qc = sq[a], sq[b], sq[c]
        if qa <= 0.0 or qb <= 0.0 or qc <= 0.0:
            continue
        xa, ya, xb, yb, xc, yc = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
        area = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya)
        if area >= 0.0:
            continue
        mat = mats[ci]
        if mat == "ışık":
            la = lb = lc = 40.0
        else:
            if mat == "metal":
                la, lb, lc = (0.15 + 1.15 * (lit[a] - 0.3)) * 40 + spec[a] * 30, \
                             (0.15 + 1.15 * (lit[b] - 0.3)) * 40 + spec[b] * 30, \
                             (0.15 + 1.15 * (lit[c] - 0.3)) * 40 + spec[c] * 30
            elif mat in ("parlak", "cam"):
                la, lb, lc = lit[a] * 40 + spec[a] * 22, lit[b] * 40 + spec[b] * 22, lit[c] * 40 + spec[c] * 22
            else:
                la, lb, lc = lit[a] * 40, lit[b] * 40, lit[c] * 40
            la = 0.0 if la < 0.0 else (top_level if la > top_level else la)
            lb = 0.0 if lb < 0.0 else (top_level if lb > top_level else lb)
            lc = 0.0 if lc < 0.0 else (top_level if lc > top_level else lc)
        base = ci * LEVELS
        # y'ye göre sırala
        if ya > yb:
            xa, ya, qa, la, xb, yb, qb, lb = xb, yb, qb, lb, xa, ya, qa, la
        if yb > yc:
            xb, yb, qb, lb, xc, yc, qc, lc = xc, yc, qc, lc, xb, yb, qb, lb
            if ya > yb:
                xa, ya, qa, la, xb, yb, qb, lb = xb, yb, qb, lb, xa, ya, qa, la
        y0 = int(math.ceil(ya - 0.5))
        y2 = int(math.ceil(yc - 0.5))
        if y0 < 0:
            y0 = 0
        if y2 > H:
            y2 = H
        if y0 >= y2:
            continue
        dyl = yc - ya
        if dyl <= 0.0:
            continue
        idl = 1.0 / dyl
        dxl, dql, dll = (xc - xa) * idl, (qc - qa) * idl, (lc - la) * idl
        y1 = int(math.ceil(yb - 0.5))
        if y1 < y0:
            y1 = y0
        if y1 > y2:
            y1 = y2
        for half in (0, 1):
            if half == 0:
                ys, ye = y0, y1
                dys = yb - ya
                if ys >= ye or dys <= 0.0:
                    continue
                ids = 1.0 / dys
                sxs, sqs, sls = xa, qa, la
                dxs, dqs, dls = (xb - xa) * ids, (qb - qa) * ids, (lb - la) * ids
                oy = ya
            else:
                ys, ye = y1, y2
                dys = yc - yb
                if ys >= ye or dys <= 0.0:
                    continue
                ids = 1.0 / dys
                sxs, sqs, sls = xb, qb, lb
                dxs, dqs, dls = (xc - xb) * ids, (qc - qb) * ids, (lc - lb) * ids
                oy = yb
            for y in range(ys, ye):
                yy = y + 0.5
                tl = yy - ya
                ts = yy - oy
                x1 = xa + dxl * tl
                x2 = sxs + dxs * ts
                q1 = qa + dql * tl
                q2 = sqs + dqs * ts
                l1 = la + dll * tl
                l2 = sls + dls * ts
                if x1 > x2:
                    x1, x2, q1, q2, l1, l2 = x2, x1, q2, q1, l2, l1
                ix0 = int(math.ceil(x1 - 0.5))
                ix1 = int(math.ceil(x2 - 0.5))
                if ix0 < 0:
                    ix0 = 0
                if ix1 > W:
                    ix1 = W
                if ix0 >= ix1:
                    continue
                span = x2 - x1
                if span > 1e-9:
                    dq = (q2 - q1) / span
                    dl = (l2 - l1) / span
                else:
                    dq = dl = 0.0
                off = ix0 + 0.5 - x1
                q = q1 + dq * off
                lvl = l1 + dl * off
                row = y * W
                for p in range(row + ix0, row + ix1):
                    if q > zb[p]:
                        zb[p] = q
                        cb[p] = base + int(lvl)
                    q += dq
                    lvl += dl
    # zemin gölgesi
    if pr.mask is not None:
        _apply_shadow(pr, cb, W, H, bg_base, (ex, ey, ez), (fx, fy, fz), (rx, ry, rz), (ux, uy, uz), focal)
    return b"".join(map(pal.__getitem__, cb))


def _apply_shadow(pr: _Prep, cb: List[int], W: int, H: int, bg_base: int, eye: Tuple[float, float, float],
                  f: Tuple[float, float, float], r: Tuple[float, float, float], u: Tuple[float, float, float],
                  focal: float) -> None:
    mask = pr.mask
    assert mask is not None
    x0, z0, span, cell = pr.mask_box
    gy = pr.ymin
    ex, ey, ez = eye
    if ey <= gy + 1e-6:
        return
    # maske dikdörtgeninin ekran sınırları
    pts = []
    for (wx, wz) in ((x0, z0), (x0 + span, z0), (x0, z0 + span), (x0 + span, z0 + span)):
        dx, dy, dz = wx - ex, gy - ey, wz - ez
        zc = dx * f[0] + dy * f[1] + dz * f[2]
        if zc <= 1e-6:
            pts = []
            break
        pts.append((W / 2.0 + focal * (dx * r[0] + dz * r[2]) / zc, H / 2.0 - focal * (dx * u[0] + dy * u[1] + dz * u[2]) / zc))
    if pts:
        sx0 = max(0, int(min(p[0] for p in pts)) - 1)
        sx1 = min(W, int(max(p[0] for p in pts)) + 2)
        sy0 = max(0, int(min(p[1] for p in pts)) - 1)
        sy1 = min(H, int(max(p[1] for p in pts)) + 2)
    else:
        sx0, sx1, sy0, sy1 = 0, W, 0, H
    ground_lo = [c * LEVELS for c in pr.ground_cols]
    gset = set(pr.ground_cols)
    inv_cell = 1.0 / cell
    n = pr.mask_n
    hw, hh = W / 2.0, H / 2.0
    for y in range(sy0, sy1):
        vy = -(y + 0.5 - hh) / focal
        bx = f[0] + vy * u[0]
        by = f[1] + vy * u[1]
        bz = f[2] + vy * u[2]
        row = y * W
        rowbg = bg_base + y * SHADOW_LEVELS
        for x in range(sx0, sx1):
            p = row + x
            v = cb[p]
            isbg = v >= bg_base
            if not isbg and not gset:
                continue
            if not isbg and (v // LEVELS) not in gset:
                continue
            vx = (x + 0.5 - hw) / focal
            dy = by + vx * r[1]
            if dy >= -1e-9:
                continue
            t = (gy - ey) / dy
            wx = ex + t * (bx + vx * r[0])
            wz = ez + t * (bz + vx * r[2])
            i = int((wx - x0) * inv_cell)
            j = int((wz - z0) * inv_cell)
            if i < 0 or j < 0 or i >= n or j >= n:
                continue
            s = mask[j * n + i]
            if s < 0.02:
                continue
            if isbg:
                cb[p] = rowbg + min(SHADOW_LEVELS - 1, int(s * SHADOW_LEVELS))
            else:
                base = (v // LEVELS) * LEVELS
                nvl = v - int(s * 14.0)
                cb[p] = base if nvl < base else nvl
    del ground_lo


def render_rgb(scene: Scene, width: int, height: int, yaw_deg: float = 35.0, pitch_deg: float = 25.0,
               distance: Optional[float] = None, background: Optional[Tuple[int, int, int]] = None) -> bytes:
    """Ham RGB satırları (yukarıdan aşağı), width*height*3 bayt."""
    return _render(scene, width, height, yaw_deg, pitch_deg, distance, background, 1)


def downsample2(rgb: bytes, w: int, h: int) -> bytes:
    """2x2 kutu süzgeciyle yarıya küçültür (w, h: hedef boyut)."""
    W = w * 2
    stride = W * 3
    out = bytearray(w * h * 3)
    for y in range(h):
        r0 = rgb[(2 * y) * stride:(2 * y + 1) * stride]
        r1 = rgb[(2 * y + 1) * stride:(2 * y + 2) * stride]
        o = y * w * 3
        for c in range(3):
            a = r0[c::6]
            b = r0[3 + c::6]
            d = r1[c::6]
            e = r1[3 + c::6]
            out[o + c:o + w * 3:3] = bytes([(p + q + s + t + 2) >> 2 for p, q, s, t in zip(a, b, d, e)])
    return bytes(out)


def png_bytes(width: int, height: int, rgb: bytes, level: int = 6) -> bytes:
    """RGB baytlarından PNG dosyası (filtre 0, zlib)."""
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), level)) + \
        chunk(b"IEND", b"")


def render_png(scene: Scene, path: Any, width: int = 480, height: int = 360, **kw: Any) -> Path:
    """Sahneyi PNG olarak yazar (varsayılan 2x süper örnekleme)."""
    ss = max(1, min(3, int(kw.pop("ss", 2))))
    view = getattr(scene, "view", None) or (35.0, 25.0)
    yaw = float(kw.pop("yaw_deg", view[0]))
    pitch = float(kw.pop("pitch_deg", view[1]))
    distance = kw.pop("distance", None)
    background = kw.pop("background", None)
    if kw:
        raise TypeError("render_png: bilinmeyen argüman(lar): %s" % ", ".join(sorted(kw)))
    rgb = _render(scene, width, height, yaw, pitch, distance, background, ss)
    if ss == 2:
        rgb = downsample2(rgb, width, height)
    elif ss == 3:
        rgb = _downsample_n(rgb, width, height, 3)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(png_bytes(width, height, rgb))
    return p


def _downsample_n(rgb: bytes, w: int, h: int, n: int) -> bytes:
    W = w * n
    out = bytearray(w * h * 3)
    nn = n * n
    for y in range(h):
        for x in range(w):
            acc = [0, 0, 0]
            for dy in range(n):
                base = ((y * n + dy) * W + x * n) * 3
                for dx in range(n):
                    o = base + dx * 3
                    acc[0] += rgb[o]
                    acc[1] += rgb[o + 1]
                    acc[2] += rgb[o + 2]
            o = (y * w + x) * 3
            out[o] = acc[0] // nn
            out[o + 1] = acc[1] // nn
            out[o + 2] = acc[2] // nn
    return bytes(out)
