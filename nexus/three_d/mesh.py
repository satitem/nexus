"""nexus/three_d/mesh.py — çokgen ağı (Mesh), parça (Part) ve sahne (Scene) veri modeli.

Koordinatlar: Y yukarı, birim = "birim" (STL'de 1 birim = 1 cm). Yüzler dışarıdan
bakıldığında saat yönünün tersine (CCW) sıralıdır; üçgen, dörtgen veya dışbükey n-gen.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

Vec = Tuple[float, float, float]
RGB = Tuple[int, int, int]


def v_sub(a: Vec, b: Vec) -> Vec:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_add(a: Vec, b: Vec) -> Vec:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_mul(a: Vec, s: float) -> Vec:
    return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a: Vec, b: Vec) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_cross(a: Vec, b: Vec) -> Vec:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_len(a: Vec) -> float:
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def v_norm(a: Vec) -> Vec:
    n = v_len(a)
    if n < 1e-12:
        return (0.0, 1.0, 0.0)
    return (a[0] / n, a[1] / n, a[2] / n)


@dataclass
class Mesh:
    """Köşe listesi + yüz listesi. Dönüşüm yöntemleri yerinde çalışır ve `self` döndürür."""

    vertices: List[Vec] = field(default_factory=list)
    faces: List[Tuple[int, ...]] = field(default_factory=list)

    # ------------------------------------------------------------ temel
    def copy(self) -> "Mesh":
        return Mesh(list(self.vertices), list(self.faces))

    def translate(self, dx: float = 0.0, dy: float = 0.0, dz: float = 0.0) -> "Mesh":
        self.vertices = [(x + dx, y + dy, z + dz) for (x, y, z) in self.vertices]
        return self

    def scale(self, sx: float, sy: Optional[float] = None, sz: Optional[float] = None) -> "Mesh":
        """Ölçekler; yalnız `sx` verilirse eşit ölçek. Negatif çarpım yüzleri çevirir."""
        if sy is None:
            sy = sx
        if sz is None:
            sz = sx
        self.vertices = [(x * sx, y * sy, z * sz) for (x, y, z) in self.vertices]
        if sx * sy * sz < 0:
            self.flip()
        return self

    def rotate_x(self, deg: float) -> "Mesh":
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        self.vertices = [(x, y * c - z * s, y * s + z * c) for (x, y, z) in self.vertices]
        return self

    def rotate_y(self, deg: float) -> "Mesh":
        """+z ekseni (sin a, 0, cos a) yönüne döner."""
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        self.vertices = [(x * c + z * s, y, -x * s + z * c) for (x, y, z) in self.vertices]
        return self

    def rotate_z(self, deg: float) -> "Mesh":
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        self.vertices = [(x * c - y * s, x * s + y * c, z) for (x, y, z) in self.vertices]
        return self

    def apply(self, m: Sequence[Sequence[float]], t: Vec = (0.0, 0.0, 0.0)) -> "Mesh":
        """3x3 matris + öteleme uygular (dönüş matrisi beklenir)."""
        (a, b, c), (d, e, f), (g, h, i) = m
        tx, ty, tz = t
        self.vertices = [(a * x + b * y + c * z + tx, d * x + e * y + f * z + ty, g * x + h * y + i * z + tz)
                         for (x, y, z) in self.vertices]
        det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
        if det < 0:
            self.flip()
        return self

    def merge(self, other: "Mesh") -> "Mesh":
        off = len(self.vertices)
        self.vertices.extend(other.vertices)
        self.faces.extend(tuple(i + off for i in f) for f in other.faces)
        return self

    def flip(self) -> "Mesh":
        self.faces = [tuple(reversed(f)) for f in self.faces]
        return self

    # ------------------------------------------------------------ sorgular
    def triangles(self) -> List[Tuple[int, int, int]]:
        out: List[Tuple[int, int, int]] = []
        for f in self.faces:
            a = f[0]
            for k in range(1, len(f) - 1):
                out.append((a, f[k], f[k + 1]))
        return out

    def tri_count(self) -> int:
        return sum(len(f) - 2 for f in self.faces)

    def face_normals(self) -> List[Vec]:
        """Newell yöntemiyle birim yüz normalleri."""
        vs = self.vertices
        out: List[Vec] = []
        for f in self.faces:
            nx = ny = nz = 0.0
            n = len(f)
            for k in range(n):
                x0, y0, z0 = vs[f[k]]
                x1, y1, z1 = vs[f[(k + 1) % n]]
                nx += (y0 - y1) * (z0 + z1)
                ny += (z0 - z1) * (x0 + x1)
                nz += (x0 - x1) * (y0 + y1)
            out.append(v_norm((nx, ny, nz)))
        return out

    def bounds(self) -> Tuple[Vec, Vec]:
        if not self.vertices:
            return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        zs = [v[2] for v in self.vertices]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def signed_volume(self) -> float:
        vs = self.vertices
        vol = 0.0
        for a, b, c in self.triangles():
            vol += v_dot(vs[a], v_cross(vs[b], vs[c]))
        return vol / 6.0

    # ------------------------------------------------------------ yardımcılar
    def ensure_outward(self) -> "Mesh":
        """Kapalı ağda işaretli hacim negatifse yüzleri çevirir."""
        if self.signed_volume() < 0:
            self.flip()
        return self

    def rest_on_ground(self) -> "Mesh":
        (_, y0, _), _ = self.bounds()
        return self.translate(0.0, -y0, 0.0)

    def center_xz(self) -> "Mesh":
        (x0, _, z0), (x1, _, z1) = self.bounds()
        return self.translate(-(x0 + x1) / 2.0, 0.0, -(z0 + z1) / 2.0)


@dataclass
class Part:
    """Sahnedeki tek renkli parça."""

    name: str
    mesh: Mesh
    color: RGB = (200, 200, 200)
    material: str = "mat"          # mat | parlak | metal | ahşap | cam | taş | ışık


@dataclass
class Scene:
    """Üretilmiş 3B sahne."""

    title: str
    parts: List[Part] = field(default_factory=list)
    description: str = ""
    understood: List[str] = field(default_factory=list)
    unknown: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    prompt: str = ""
    seed: int = 0
    view: Optional[Tuple[float, float]] = None   # önerilen (yaw, pitch) derece; PNG önizleme kullanır

    def bounds(self) -> Tuple[Vec, Vec]:
        lo = [math.inf, math.inf, math.inf]
        hi = [-math.inf, -math.inf, -math.inf]
        for p in self.parts:
            if not p.mesh.vertices:
                continue
            a, b = p.mesh.bounds()
            for k in range(3):
                lo[k] = min(lo[k], a[k])
                hi[k] = max(hi[k], b[k])
        if lo[0] == math.inf:
            return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
        return (lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2])

    def tri_count(self) -> int:
        return sum(p.mesh.tri_count() for p in self.parts)

    def size(self) -> Vec:
        a, b = self.bounds()
        return (b[0] - a[0], b[1] - a[1], b[2] - a[2])


def edge_report(mesh: Mesh) -> Dict[str, int]:
    """Kapalılık denetimi: her yönlü kenar tam bir kez, tersi de tam bir kez olmalı."""
    directed: Dict[Tuple[int, int], int] = {}
    for f in mesh.faces:
        n = len(f)
        for k in range(n):
            e = (f[k], f[(k + 1) % n])
            directed[e] = directed.get(e, 0) + 1
    dup = sum(1 for c in directed.values() if c > 1)
    open_edges = sum(1 for (a, b) in directed if (b, a) not in directed)
    return {"edges": len(directed), "duplicate": dup, "open": open_edges}


def is_closed(mesh: Mesh) -> bool:
    r = edge_report(mesh)
    return r["duplicate"] == 0 and r["open"] == 0


def weld(meshes: Iterable[Mesh], ndigits: int = 5) -> Mesh:
    """Aynı konumdaki köşeleri birleştirerek tek ağ üretir (denetim için)."""
    out = Mesh()
    index: Dict[Tuple[float, float, float], int] = {}
    for m in meshes:
        remap = []
        for v in m.vertices:
            key = (round(v[0], ndigits), round(v[1], ndigits), round(v[2], ndigits))
            i = index.get(key)
            if i is None:
                i = len(out.vertices)
                index[key] = i
                out.vertices.append(v)
            remap.append(i)
        for f in m.faces:
            out.faces.append(tuple(remap[i] for i in f))
    return out
