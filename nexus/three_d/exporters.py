"""nexus/three_d/export.py — OBJ + MTL, ikili STL, glTF 2.0 (gömülü tampon), sahne JSON'u.

* OBJ: Y yukarı, parça başına `o` + `usemtl`, yumuşatma normalleri (`vn`), 1 tabanlı indeksler.
* STL: tüm parçalar tek gövde, üçgenlenmiş, yüz normalli; 3B yazıcılar için Z yukarıya
  çevrilir (x, -z, y) ve 1 birim = 10 mm (1 cm) ölçeklenir.
* glTF 2.0: parça başına mesh + node, PBR malzeme, POSITION + NORMAL + indeksler,
  base64 veri URI'si, 4 bayt hizalı tampon görünümleri.
"""

from __future__ import annotations

import base64
import json
import math
import re
import struct
from array import array
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..paths import slugify, unique_stem
from .mesh import Mesh, Part, Scene, Vec
from .render import corner_normals, render_png

FORMATS = ("obj", "stl", "gltf", "html", "png")
STL_MM_PER_UNIT = 10.0
_MAT_PBR = {"metal": (0.9, 0.3), "parlak": (0.0, 0.25), "cam": (0.0, 0.08), "ahşap": (0.0, 0.75),
            "taş": (0.0, 0.9), "mat": (0.0, 0.8), "ışık": (0.0, 0.5)}


def _r(v: float, nd: int = 5) -> float:
    x = round(v, nd)
    return 0.0 if x == 0 else x


def _fmt(v: float) -> str:
    s = ("%.5f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _obj_name(name: str) -> str:
    s = re.sub(r"[^\w\-]+", "_", name, flags=re.UNICODE).strip("_")
    return s or "parca"


def scene_json(scene: Scene) -> Dict[str, Any]:
    """Görüntüleyici için sade JSON: parçalar (konumlar + üçgen indeksleri), sınırlar, üçgen sayısı."""
    parts = []
    tri = 0
    for p in scene.parts:
        tris = p.mesh.triangles()
        pos: List[float] = []
        for (x, y, z) in p.mesh.vertices:
            pos.append(_r(x, 4))
            pos.append(_r(y, 4))
            pos.append(_r(z, 4))
        idx = [i for t in tris for i in t]
        parts.append({"name": p.name, "color": [int(c) for c in p.color], "material": p.material,
                      "positions": pos, "indices": idx})
        tri += len(tris)
    lo, hi = scene.bounds()
    return {"title": scene.title, "description": scene.description, "units": "birim",
            "parts": parts, "bounds": {"min": [_r(v, 4) for v in lo], "max": [_r(v, 4) for v in hi]},
            "triangles": tri}


# ------------------------------------------------------------ OBJ / MTL
def obj_text(scene: Scene, mtl_name: str = "sahne.mtl") -> Tuple[str, str]:
    lines = ["# nexus-3d · %s" % scene.title,
             "# %s" % scene.description.replace("\n", " "),
             "# Y yukarı · 1 birim = 1 cm",
             "mtllib %s" % mtl_name]
    mtl = ["# nexus-3d malzemeleri · %s" % scene.title]
    voff = 1
    noff = 1
    for k, p in enumerate(scene.parts):
        m = p.mesh
        mat = "m%d_%s" % (k, _obj_name(p.name))
        r, g, b = (c / 255.0 for c in p.color)
        ks = 0.5 if p.material in ("metal", "parlak", "cam") else 0.08
        ns = 200 if p.material in ("metal", "parlak", "cam") else 20
        mtl.extend(["", "newmtl %s" % mat, "Ka 0 0 0", "Kd %.4f %.4f %.4f" % (r, g, b),
                    "Ks %.2f %.2f %.2f" % (ks, ks, ks), "Ns %d" % ns, "d 1", "illum 2"])
        if p.material == "ışık":
            mtl.append("Ke %.4f %.4f %.4f" % (r, g, b))
        lines.append("o %s" % _obj_name(p.name))
        lines.append("usemtl %s" % mat)
        for (x, y, z) in m.vertices:
            lines.append("v %s %s %s" % (_fmt(x), _fmt(y), _fmt(z)))
        cn = corner_normals(m)
        nidx: Dict[Tuple[float, float, float], int] = {}
        nlist: List[Tuple[float, float, float]] = []
        faces_out = []
        for f, ns_ in zip(m.faces, cn):
            refs = []
            for v, nrm in zip(f, ns_):
                key = (round(nrm[0], 4), round(nrm[1], 4), round(nrm[2], 4))
                j = nidx.get(key)
                if j is None:
                    j = len(nlist)
                    nidx[key] = j
                    nlist.append(key)
                refs.append("%d//%d" % (v + voff, j + noff))
            faces_out.append("f " + " ".join(refs))
        for (x, y, z) in nlist:
            lines.append("vn %s %s %s" % (_fmt(x), _fmt(y), _fmt(z)))
        lines.extend(faces_out)
        voff += len(m.vertices)
        noff += len(nlist)
    return "\n".join(lines) + "\n", "\n".join(mtl) + "\n"


# ------------------------------------------------------------ STL
def stl_bytes(scene: Scene, mm_per_unit: float = STL_MM_PER_UNIT) -> bytes:
    """İkili STL: 80 bayt başlık + uint32 üçgen sayısı + üçgen başına 50 bayt."""
    s = mm_per_unit
    rec = struct.Struct("<12fH")
    chunks: List[bytes] = []
    count = 0
    for p in scene.parts:
        vs = [(x * s, -z * s, y * s) for (x, y, z) in p.mesh.vertices]
        for (a, b, c) in p.mesh.triangles():
            ax, ay, az = vs[a]
            bx, by, bz = vs[b]
            cx, cy, cz = vs[c]
            ux, uy, uz = bx - ax, by - ay, bz - az
            wx, wy, wz = cx - ax, cy - ay, cz - az
            nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln > 0:
                nx, ny, nz = nx / ln, ny / ln, nz / ln
            chunks.append(rec.pack(nx, ny, nz, ax, ay, az, bx, by, bz, cx, cy, cz, 0))
            count += 1
    title = scene.title.encode("ascii", "replace")[:50]
    header = (b"nexus-3d binary STL, mm, Z-up: " + title)[:80].ljust(80, b" ")
    return header + struct.pack("<I", count) + b"".join(chunks)


# ------------------------------------------------------------ glTF
def _lin(c: int) -> float:
    x = c / 255.0
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def _pad4(buf: bytearray) -> None:
    while len(buf) % 4:
        buf.append(0)


def gltf_dict(scene: Scene) -> Dict[str, Any]:
    buf = bytearray()
    views: List[Dict[str, Any]] = []
    accs: List[Dict[str, Any]] = []
    meshes: List[Dict[str, Any]] = []
    nodes: List[Dict[str, Any]] = []
    mats: List[Dict[str, Any]] = []
    for p in scene.parts:
        m = p.mesh
        cn = corner_normals(m)
        vmap: Dict[Tuple[int, float, float, float], int] = {}
        pos: List[float] = []
        nor: List[float] = []
        idx: List[int] = []
        for f, ns_ in zip(m.faces, cn):
            refs = []
            for v, nrm in zip(f, ns_):
                key = (v, round(nrm[0], 4), round(nrm[1], 4), round(nrm[2], 4))
                j = vmap.get(key)
                if j is None:
                    j = len(pos) // 3
                    vmap[key] = j
                    pos.extend(m.vertices[v])
                    nor.extend(key[1:])
                refs.append(j)
            for k in range(1, len(refs) - 1):
                idx.extend((refs[0], refs[k], refs[k + 1]))
        nv = len(pos) // 3
        if nv == 0 or not idx:
            continue
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        # konumlar
        _pad4(buf)
        off = len(buf)
        buf.extend(array("f", pos).tobytes() if _le() else _swap(array("f", pos)))
        views.append({"buffer": 0, "byteOffset": off, "byteLength": nv * 12, "target": 34962})
        accs.append({"bufferView": len(views) - 1, "componentType": 5126, "count": nv, "type": "VEC3",
                     "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
        a_pos = len(accs) - 1
        # normaller
        _pad4(buf)
        off = len(buf)
        buf.extend(array("f", nor).tobytes() if _le() else _swap(array("f", nor)))
        views.append({"buffer": 0, "byteOffset": off, "byteLength": nv * 12, "target": 34962})
        accs.append({"bufferView": len(views) - 1, "componentType": 5126, "count": nv, "type": "VEC3"})
        a_nor = len(accs) - 1
        # indeksler
        _pad4(buf)
        off = len(buf)
        if nv < 65536:
            arr = array("H", idx)
            ctype, size = 5123, 2
        else:
            arr = array("I", idx)
            ctype, size = 5125, 4
        buf.extend(arr.tobytes() if _le() else _swap(arr))
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(idx) * size, "target": 34963})
        accs.append({"bufferView": len(views) - 1, "componentType": ctype, "count": len(idx), "type": "SCALAR"})
        a_idx = len(accs) - 1
        metal, rough = _MAT_PBR.get(p.material, (0.0, 0.8))
        mat: Dict[str, Any] = {"name": p.name, "pbrMetallicRoughness": {
            "baseColorFactor": [round(_lin(p.color[0]), 5), round(_lin(p.color[1]), 5), round(_lin(p.color[2]), 5), 1.0],
            "metallicFactor": metal, "roughnessFactor": rough}}
        if p.material == "ışık":
            mat["emissiveFactor"] = [round(_lin(c), 5) for c in p.color]
        mats.append(mat)
        meshes.append({"name": p.name, "primitives": [{"attributes": {"POSITION": a_pos, "NORMAL": a_nor},
                                                       "indices": a_idx, "material": len(mats) - 1, "mode": 4}]})
        nodes.append({"name": p.name, "mesh": len(meshes) - 1})
    _pad4(buf)
    doc: Dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "nexus-3d (nexus 1.5.0)"},
        "scene": 0,
        "scenes": [{"name": scene.title, "nodes": list(range(len(nodes)))}],
        "nodes": nodes, "meshes": meshes, "materials": mats, "accessors": accs, "bufferViews": views,
        "buffers": [{"byteLength": len(buf),
                     "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf)).decode("ascii")}],
    }
    return doc


def _le() -> bool:
    import sys
    return sys.byteorder == "little"


def _swap(a: "array") -> bytes:
    b = array(a.typecode, a)
    b.byteswap()
    return b.tobytes()


def gltf_text(scene: Scene) -> str:
    return json.dumps(gltf_dict(scene), ensure_ascii=False, separators=(",", ":"))


# ------------------------------------------------------------ toplu dışa aktarım
def export(scene: Scene, out_stem: Optional[Path] = None, formats: Sequence[str] = FORMATS) -> Dict[str, Path]:
    fm: List[str] = []
    for f in formats:
        f = str(f).lower().lstrip(".")
        if f == "glb":
            f = "gltf"
        if f == "mtl":
            f = "obj"
        if f not in FORMATS:
            raise ValueError("Bilinmeyen biçim: %s (desteklenen: %s)" % (f, ", ".join(FORMATS)))
        if f not in fm:
            fm.append(f)
    exts = [("." + f) for f in fm] + ([".mtl"] if "obj" in fm else [])
    if out_stem is None:
        stem = unique_stem("3d", slugify(scene.title, default="nexus-3d"), exts)
    else:
        stem = Path(out_stem)
        if stem.suffix.lower() in (".obj", ".stl", ".gltf", ".html", ".png", ".mtl"):
            stem = stem.with_suffix("")
        stem.parent.mkdir(parents=True, exist_ok=True)
    out: Dict[str, Path] = {}
    base = stem.name
    if "obj" in fm:
        obj, mtl = obj_text(scene, base + ".mtl")
        po = Path(str(stem) + ".obj")
        pm = Path(str(stem) + ".mtl")
        po.write_text(obj, encoding="utf-8", newline="\n")
        pm.write_text(mtl, encoding="utf-8", newline="\n")
        out["obj"] = po
        out["mtl"] = pm
    if "stl" in fm:
        ps = Path(str(stem) + ".stl")
        ps.write_bytes(stl_bytes(scene))
        out["stl"] = ps
    if "gltf" in fm:
        pg = Path(str(stem) + ".gltf")
        pg.write_text(gltf_text(scene), encoding="utf-8", newline="\n")
        out["gltf"] = pg
    if "html" in fm:
        from .viewer import viewer_html
        ph = Path(str(stem) + ".html")
        ph.write_text(viewer_html(scene), encoding="utf-8", newline="\n")
        out["html"] = ph
    if "png" in fm:
        pp = Path(str(stem) + ".png")
        render_png(scene, pp, 480, 360)
        out["png"] = pp
    return out
