"""nexus/three_d/build.py — sahne planından (parse.Plan) 3B sahne kurar.

Adımlar: her nesne için bir kez prototip üret (renk, ölçü, boyut uygulanır, zemine
oturtulur) → üçgen bütçesine (120 bin) sığdır → ilişkiler (üstünde, etrafında, bahçesinde…)
ve yerleşim (yan yana, üst üste, çember, ızgara, dağınık) → parçaları birleştir.
"""

from __future__ import annotations

import math
import random
import zlib
from typing import Dict, List, Optional, Sequence, Tuple

from ..textutil import norm, tr_lower
from .font import tr_upper
from .mesh import Mesh, Part, RGB, Scene, Vec
from . import prims as P
from .objects import PS, SHAPES, build_parts
from .parse import Item, Plan, _shape_display, parse

MAX_TRIS = 120000
TALL = {"cylinder", "tower", "building", "rocket", "candle", "bottle", "vase", "capsule", "tube", "pine", "tree",
        "lamp", "sword", "spring", "dna", "cone", "glass", "mug", "snowman", "robot"}
GROUND_COLORS = {"zemin": (204, 198, 186), "çimen": (112, 172, 82), "kum": (230, 210, 158), "kar": (240, 244, 250)}


def scene_seed(text: str) -> int:
    """Tohum: normalleştirilmiş istemin CRC32'si (Python'un tuzlu hash()'i değil)."""
    return zlib.crc32(norm(text or "").encode("utf-8")) & 0xFFFFFFFF


def _bounds(parts: Sequence[PS]) -> Tuple[Vec, Vec]:
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    for p in parts:
        for v in p.mesh.vertices:
            for k in range(3):
                if v[k] < lo[k]:
                    lo[k] = v[k]
                if v[k] > hi[k]:
                    hi[k] = v[k]
    if lo[0] == math.inf:
        return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    return (lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2])


class Proto:
    """Bir nesnenin hazırlanmış (zemine oturtulmuş, ortalanmış) parça grubu."""

    def __init__(self, item: Item, parts: List[PS]) -> None:
        self.item = item
        self.parts = parts
        self.lo, self.hi = _bounds(parts)
        self.tris = sum(p.mesh.tri_count() for p in parts)

    @property
    def size(self) -> Vec:
        return (self.hi[0] - self.lo[0], self.hi[1] - self.lo[1], self.hi[2] - self.lo[2])


def _prepare(item: Item, detail: float, seed: int, extra: Optional[Dict] = None) -> Proto:
    params = dict(item.params)
    if extra:
        for k, v in extra.items():
            params.setdefault(k, v)
    if "len" in params:
        params.setdefault("h" if item.key in TALL else "w", params.pop("len"))
    parts, used = build_parts(item.key, params, detail, seed)
    lo, hi = _bounds(parts)
    sx, sy, sz = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
    s = 1.0
    if "size" in params and "size" not in used:
        s = params["size"] / max(1e-6, sx, sy, sz)
    elif "edge" in params and "edge" not in used:
        s = params["edge"] / max(1e-6, sx, sy, sz)
    elif "h" in params and "h" not in used:
        s = params["h"] / max(1e-6, sy)
    elif "w" in params and "w" not in used:
        s = params["w"] / max(1e-6, sx)
    elif "r" in params and "r" not in used:
        s = params["r"] / max(1e-6, max(sx, sz) / 2.0)
    elif "d" in params and "d" not in used:
        s = params["d"] / max(1e-6, sz)
    nx = ny = nz = 1.0
    dims = params.get("dims")
    if dims and "dims" not in used and item.key not in ("maze", "chessboard", "city"):
        nx = dims[0] / max(1e-6, sx)
        nz = (dims[1] if len(dims) > 1 else dims[0]) / max(1e-6, sz)
        ny = dims[2] / max(1e-6, sy) if len(dims) > 2 else (nx + nz) / 2.0
    s *= item.size
    fx, fy, fz = s * nx * item.stretch[0], s * ny * item.stretch[1], s * nz * item.stretch[2]
    # aşırı büyümeyi sınırla
    big = max(sx * fx, sy * fy, sz * fz)
    if big > 60.0:
        k = 60.0 / big
        fx, fy, fz = fx * k, fy * k, fz * k
    primaries = [p for p in parts if p.primary] or parts
    for p in parts:
        if (fx, fy, fz) != (1.0, 1.0, 1.0):
            p.mesh.scale(fx, fy, fz)
    if item.color is not None:
        for p in primaries:
            p.color = item.color
        if item.key == "dice":
            lum = 0.3 * item.color[0] + 0.59 * item.color[1] + 0.11 * item.color[2]
            for p in parts:
                if not p.primary:
                    p.color = (245, 245, 245) if lum < 110 else (30, 30, 34)
    if item.material is not None:
        for p in primaries:
            p.material = item.material
    lo, hi = _bounds(parts)
    cx, cz = (lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0
    for p in parts:
        p.mesh.translate(-cx, -lo[1], -cz)
    return Proto(item, parts)


def _rot_pt(x: float, z: float, deg: float) -> Tuple[float, float]:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c + z * s, -x * s + z * c


def _face_angle(dx: float, dz: float) -> float:
    """Yerel +Z'yi (dx, dz) yönüne çeviren Y açısı (derece)."""
    return math.degrees(math.atan2(dx, dz))


class Member:
    __slots__ = ("item", "proto", "scale", "rot", "pos")

    def __init__(self, item: int, proto: Proto, pos: Vec = (0.0, 0.0, 0.0), rot: float = 0.0, scale: float = 1.0):
        self.item = item
        self.proto = proto
        self.pos = pos
        self.rot = rot
        self.scale = scale

    def bounds(self) -> Tuple[Vec, Vec]:
        lo, hi = self.proto.lo, self.proto.hi
        xs, zs = [], []
        for x in (lo[0], hi[0]):
            for z in (lo[2], hi[2]):
                rx, rz = _rot_pt(x * self.scale, z * self.scale, self.rot)
                xs.append(rx + self.pos[0])
                zs.append(rz + self.pos[2])
        return ((min(xs), lo[1] * self.scale + self.pos[1], min(zs)),
                (max(xs), hi[1] * self.scale + self.pos[1], max(zs)))


class Unit:
    def __init__(self, members: List[Member]) -> None:
        self.members = members
        self.pos: Vec = (0.0, 0.0, 0.0)
        self.rot = 0.0

    def bounds(self) -> Tuple[Vec, Vec]:
        lo = [math.inf] * 3
        hi = [-math.inf] * 3
        for m in self.members:
            a, b = m.bounds()
            for k in range(3):
                lo[k] = min(lo[k], a[k])
                hi[k] = max(hi[k], b[k])
        return (lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2])

    def facing(self) -> bool:
        return SHAPES[self.members[0].proto.item.key].facing


def _half(p: Proto, scale: float = 1.0) -> Tuple[float, float]:
    return (p.hi[0] - p.lo[0]) / 2.0 * scale, (p.hi[2] - p.lo[2]) / 2.0 * scale


def _table_chairs(anchor: Proto, deps: List[Member]) -> None:
    hx, hz = _half(anchor)
    c = len(deps)
    ends = 2 if c >= 6 else (1 if c % 2 == 1 and c >= 3 else 0)
    sides = c - ends
    plus = (sides + 1) // 2
    minus = sides // 2
    k = 0
    for side, cnt in ((1, plus), (-1, minus)):
        for i in range(cnt):
            x = -hx + 2 * hx * (i + 0.5) / cnt
            z = side * (hz + 0.2)
            deps[k].pos = (x, 0.0, z)
            deps[k].rot = _face_angle(0.0, -z)
            k += 1
    for e in range(ends):
        x = (hx + 0.2) * (1 if e == 0 else -1)
        deps[k].pos = (x, 0.0, 0.0)
        deps[k].rot = _face_angle(-x, 0.0)
        k += 1


def _place_group(anchor: Proto, rel: str, deps: List[Member], seed: int) -> None:
    alo, ahi = anchor.lo, anchor.hi
    ahx, ahz = (ahi[0] - alo[0]) / 2.0, (ahi[2] - alo[2]) / 2.0
    gap = 0.35
    if rel == "around" and anchor.item.key == "table" and all(d.proto.item.key == "chair" for d in deps):
        _table_chairs(anchor, deps)
        return
    if rel == "on":
        widths = [(d.proto.hi[0] - d.proto.lo[0]) * d.scale for d in deps]
        total = sum(widths) + gap * 0.5 * (len(deps) - 1)
        x = -total / 2.0
        for d, w in zip(deps, widths):
            d.pos = (x + w / 2.0, ahi[1], 0.0)
            x += w + gap * 0.5
        return
    if rel in ("beside",):
        x = ahi[0] + gap
        for d in deps:
            hx, _ = _half(d.proto, d.scale)
            d.pos = (x + hx, 0.0, 0.0)
            x += 2 * hx + gap
        return
    if rel in ("front", "behind"):
        widths = [(d.proto.hi[0] - d.proto.lo[0]) * d.scale for d in deps]
        total = sum(widths) + gap * (len(deps) - 1)
        x = -total / 2.0
        for d, w in zip(deps, widths):
            _, hz = _half(d.proto, d.scale)
            z = ahi[2] + gap + hz if rel == "front" else alo[2] - gap - hz
            d.pos = (x + w / 2.0, 0.0, z)
            x += w + gap
        return
    if rel in ("under", "inside"):
        for k, d in enumerate(deps):
            sx, sy, sz = d.proto.size
            lim = 0.6 if rel == "inside" else 0.8
            f = min(1.0, lim * 2 * ahx / max(1e-6, sx), lim * 2 * ahz / max(1e-6, sz))
            if rel == "under":
                f = min(f, 0.8 * (ahi[1] - alo[1]) / max(1e-6, sy))
            d.scale = f
            y = 0.0 if rel == "under" else alo[1] + 0.12 * (ahi[1] - alo[1])
            off = (k - (len(deps) - 1) / 2.0) * sx * f * 1.1
            d.pos = (off, y, 0.0)
        return
    if rel == "garden":
        angs = [-62, 62, -125, 125, -95, 95, -30, 30, 180, 160, -160]
        R0 = max(ahx, ahz)
        for k, d in enumerate(deps):
            hx, hz = _half(d.proto, d.scale)
            r = R0 + max(hx, hz) + 0.9 + (k // len(angs)) * (2 * max(hx, hz) + 0.6)
            a = math.radians(angs[k % len(angs)] + (k // len(angs)) * 15)
            d.pos = (r * math.sin(a), 0.0, r * math.cos(a))
        return
    # around (varsayılan çember)
    n = len(deps)
    dm = max(max(_half(d.proto, d.scale)) for d in deps)
    R = max(ahx, ahz) + dm + gap
    if n > 1:
        R = max(R, (dm * 2 + gap) / (2 * math.sin(math.pi / n)))
    for k, d in enumerate(deps):
        a = 2 * math.pi * k / n
        x, z = R * math.sin(a), R * math.cos(a)
        d.pos = (x, 0.0, z)
        if SHAPES[d.proto.item.key].facing:
            d.rot = _face_angle(-x, -z)


def _layout_units(units: List[Unit], layout: str, seed: int) -> None:
    n = len(units)
    if n == 0:
        return
    bnds = [u.bounds() for u in units]
    sizes = [(b[1][0] - b[0][0], b[1][1] - b[0][1], b[1][2] - b[0][2]) for b in bnds]
    avgw = sum(s[0] for s in sizes) / n
    gap = max(0.5, 0.15 * avgw)
    if n == 1:
        lo, hi = bnds[0]
        units[0].pos = (-(lo[0] + hi[0]) / 2.0, 0.0, -(lo[2] + hi[2]) / 2.0)
        return
    if layout == "stack":
        y = 0.0
        for u, (lo, hi), s in zip(units, bnds, sizes):
            u.pos = (-(lo[0] + hi[0]) / 2.0, y - lo[1], -(lo[2] + hi[2]) / 2.0)
            y += s[1]
        return
    if layout == "ring":
        dm = max(math.hypot(s[0], s[2]) / 2.0 for s in sizes)
        R = max(dm * 1.6, (dm * 2 + gap) / (2 * math.sin(math.pi / n)))
        for k, (u, (lo, hi)) in enumerate(zip(units, bnds)):
            a = 2 * math.pi * k / n
            u.rot = _face_angle(-math.sin(a), -math.cos(a)) if u.facing() else 0.0
            cx, cz = _rot_pt((lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0, u.rot)
            u.pos = (R * math.sin(a) - cx, 0.0, R * math.cos(a) - cz)
        return
    if layout in ("grid", "scatter"):
        cell = max(max(s[0], s[2]) for s in sizes) + gap
        if layout == "grid":
            cols = int(math.ceil(math.sqrt(n)))
            rows = int(math.ceil(n / float(cols)))
            for k, (u, (lo, hi)) in enumerate(zip(units, bnds)):
                r, c = divmod(k, cols)
                x = (c - (cols - 1) / 2.0) * cell
                z = (r - (rows - 1) / 2.0) * cell
                u.pos = (x - (lo[0] + hi[0]) / 2.0, 0.0, z - (lo[2] + hi[2]) / 2.0)
            return
        rng = random.Random(seed ^ 0x5EED)
        side = math.sqrt(n) * cell * 1.5
        placed: List[Tuple[float, float, float]] = []
        for u, (lo, hi), s in zip(units, bnds, sizes):
            rad = math.hypot(s[0], s[2]) / 2.0
            best = None
            for _ in range(60):
                x = rng.uniform(-side / 2, side / 2)
                z = rng.uniform(-side / 2, side / 2)
                if all(math.hypot(x - px, z - pz) > rad + pr + 0.2 for (px, pz, pr) in placed):
                    best = (x, z)
                    break
                best = best or (x, z)
            assert best is not None
            if not u.facing():
                u.rot = rng.uniform(0, 360)
            cx, cz = _rot_pt((lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0, u.rot)
            u.pos = (best[0] - cx, 0.0, best[1] - cz)
            placed.append((best[0], best[1], rad))
        return
    # row (varsayılan)
    x = 0.0
    total = sum(s[0] for s in sizes) + gap * (n - 1)
    x = -total / 2.0
    for u, (lo, hi), s in zip(units, bnds, sizes):
        u.pos = (x - lo[0], 0.0, -(lo[2] + hi[2]) / 2.0)
        x += s[0] + gap


def _implicit_relations(items: List[Item]) -> Optional[str]:
    """Özel düzenler: masa + sandalye, ev + ağaç (bahçe), gezegen + uydu."""
    note = None
    tables = [i for i, it in enumerate(items) if it.key == "table" and it.relation is None]
    houses = [i for i, it in enumerate(items) if it.key in ("house", "castle") and it.relation is None]
    planets = [i for i, it in enumerate(items) if it.key in ("planet", "earth", "saturn") and it.relation is None]
    for i, it in enumerate(items):
        if it.relation is not None:
            continue
        if it.key == "chair" and tables:
            it.relation, it.anchor = "around", tables[0]
            note = "sandalyeler masanın etrafında, masaya dönük"
        elif it.key in ("tree", "pine") and houses:
            it.relation, it.anchor = "garden", houses[0]
            note = "ağaçlar bahçede"
        elif it.key == "moon" and planets:
            it.relation, it.anchor = "around", planets[0]
    return note


def _title(items: List[Item]) -> str:
    names = []
    for it in items:
        if it.key == "text":
            names.append("3B yazı “%s”" % tr_upper(str(it.params.get("text") or "NEXUS")))
            continue
        nm = _shape_display(it)
        if it.color_name and not it.color_name.startswith("#"):
            nm = it.color_name + " " + nm
        if it.count > 1:
            nm = "%d %s" % (it.count, nm)
        names.append(nm)
    if not names:
        return "3B sahne"
    t = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " ve " + names[-1]
    if len(t) > 80:
        t = t[:77].rstrip() + "…"
    return _cap(t)


def _cap(s: str) -> str:
    if not s:
        return s
    ch = s[0]
    up = "İ" if ch == "i" else ("I" if ch == "ı" else ch.upper())
    return up + s[1:]


def build_from_plan(plan: Plan, text: str = "", seed: Optional[int] = None) -> Optional[Scene]:
    if not plan.items:
        return None
    items = plan.items
    seed = scene_seed(text) if seed is None else int(seed) & 0xFFFFFFFF
    notes = list(plan.notes)
    comp_note = _implicit_relations(items)
    # zincirleri çöz: çapası bağımlı olan nesneyi kök çapaya bağla
    for it in items:
        guard = 0
        while it.anchor is not None and items[it.anchor].anchor is not None and guard < 10:
            it.anchor = items[it.anchor].anchor
            guard += 1
    # masa uzunluğu sandalye sayısına göre
    extra: Dict[int, Dict] = {}
    for ai, an in enumerate(items):
        if an.key != "table":
            continue
        chairs = sum(it.count for it in items if it.key == "chair" and it.anchor == ai and it.relation == "around")
        if chairs:
            per_table = int(math.ceil(chairs / float(an.count)))
            ends = 2 if per_table >= 6 else (1 if per_table % 2 == 1 and per_table >= 3 else 0)
            per_side = int(math.ceil((per_table - ends) / 2.0))
            extra[ai] = {"w": max(3.0, per_side * 1.1 + 0.6)}
    # prototipler + üçgen bütçesi
    detail = 1.0
    protos: List[Proto] = []
    for attempt in range(7):
        protos = [_prepare(it, detail, (seed + 7919 * k) & 0xFFFFFFFF, extra.get(k)) for k, it in enumerate(items)]
        total = sum(p.tris * it.count for p, it in zip(protos, items))
        if total <= MAX_TRIS or detail <= 0.13:
            break
        detail = max(0.12, detail * math.sqrt(MAX_TRIS / float(total)) * 0.9)
    if detail < 1.0:
        notes.append("Üçgen sınırı (120.000) için ayrıntı düzeyi %%%d'e indirildi." % int(round(detail * 100)))
    total = sum(p.tris * it.count for p, it in zip(protos, items))
    while total > MAX_TRIS:
        k = max(range(len(items)), key=lambda j: protos[j].tris * items[j].count if items[j].count > 1 else -1)
        if items[k].count <= 1:
            break
        items[k].count -= 1
        total -= protos[k].tris
        if not any("adet azaltıldı" in x for x in notes):
            notes.append("Üçgen sınırı için bazı nesnelerin adedi azaltıldı.")
    # birimler: kök nesne örnekleri + bağımlıları
    roots = [i for i, it in enumerate(items) if it.relation is None or it.anchor is None]
    units: List[Unit] = []
    unit_of: Dict[Tuple[int, int], Unit] = {}
    for i in roots:
        for k in range(items[i].count):
            u = Unit([Member(i, protos[i])])
            unit_of[(i, k)] = u
            units.append(u)
    groups: Dict[Tuple[int, int, str], List[Member]] = {}
    for j, it in enumerate(items):
        if it.relation is None or it.anchor is None:
            continue
        a = it.anchor
        for k in range(it.count):
            inst = k % max(1, items[a].count)
            m = Member(j, protos[j])
            unit_of[(a, inst)].members.append(m)
            groups.setdefault((a, inst, it.relation), []).append(m)
    for (a, inst, rel), deps in groups.items():
        _place_group(protos[a], rel, deps, seed)
    layout = plan.layout or ("grid" if len(units) > 6 else "row")
    _layout_units(units, layout, seed)
    # birleştir: (nesne, parça) başına tek Part
    merged: Dict[Tuple[int, int], Mesh] = {}
    order: List[Tuple[int, int]] = []
    for u in units:
        for m in u.members:
            for pi, ps in enumerate(m.proto.parts):
                mm = ps.mesh.copy()
                if m.scale != 1.0:
                    mm.scale(m.scale)
                rot = m.rot + u.rot
                if rot:
                    mm.rotate_y(rot)
                px, pz = _rot_pt(m.pos[0], m.pos[2], u.rot)
                mm.translate(px + u.pos[0], m.pos[1] + u.pos[1], pz + u.pos[2])
                key = (m.item, pi)
                if key not in merged:
                    merged[key] = Mesh()
                    order.append(key)
                merged[key].merge(mm)
    parts: List[Part] = []
    for (ii, pi) in order:
        it = items[ii]
        ps = protos[ii].parts[pi]
        base = _shape_display(it) if it.key != "text" else "3B yazı"
        name = base if len(protos[ii].parts) == 1 else "%s · %s" % (base, ps.name)
        if it.count > 1:
            name += " (×%d)" % it.count
        parts.append(Part(name, merged[(ii, pi)], ps.color, ps.material))
    # yeniden ortala, zemine oturt
    sc = Scene(title=_title(items), parts=parts)
    lo, hi = sc.bounds()
    dx, dz = -(lo[0] + hi[0]) / 2.0, -(lo[2] + hi[2]) / 2.0
    for p in parts:
        p.mesh.translate(dx, -lo[1], dz)
    ground = plan.ground
    if ground is None and any(it.relation == "garden" for it in items):
        ground = "çimen"
    if ground:
        lo, hi = sc.bounds()
        w, d = hi[0] - lo[0], hi[2] - lo[2]
        margin = max(1.0, 0.15 * max(w, d))
        g = P.box_at(lo[0] - margin, -0.12, lo[2] - margin, hi[0] + margin, 0.0, hi[2] + margin)
        parts.append(Part("zemin", g, GROUND_COLORS.get(ground, GROUND_COLORS["zemin"]), "mat"))
    sc.understood = list(plan.understood)
    if comp_note and not any("—" in u for u in sc.understood):
        sc.understood.append("düzen: " + comp_note)
    sc.unknown = list(plan.unknown)
    sc.notes = notes
    sc.prompt = text
    sc.seed = seed
    sc.description = ("„%s” isteğinden kural tabanlı (prosedürel) olarak üretilmiş 3B sahne: %d parça, %d üçgen."
                      % ((text or sc.title).strip()[:120], len(parts), sc.tri_count()))
    return sc


def build_scene(text: str, seed: Optional[int] = None) -> Optional[Scene]:
    """Metinden sahne; tanınan şekil yoksa None."""
    plan = parse(text or "")
    return build_from_plan(plan, text or "", seed)
