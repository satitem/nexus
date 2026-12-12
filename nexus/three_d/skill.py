"""nexus/three_d/skill.py — nexus-3d becerisi: `handle(text, state)` ve yetenek listesi.

Yalnızca açık 3B oluşturma isteklerini alır ("3d küp yap", "kırmızı küre modelle",
"stl olarak dişli çark"). Video/animasyon, web sayfası, kod ve bilgi soruları ("küpün hacmi",
"3d yazıcı nasıl çalışır") için None döner. Aktif model nexus-3d ise (`state["3d.force"]`)
bilinen bir şekil içeren her mesajı alır.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from ..artifacts import Artifact, Reply
from .parse import Plan, parse

SOURCE = "3d"


def _num_tr(n: int) -> str:
    return "{:,}".format(int(n)).replace(",", ".")


def _dec(v: float) -> str:
    s = ("%.1f" % v).replace(".", ",")
    return s[:-2] if s.endswith(",0") else s


_LABELS = {
    "html": "HTML görüntüleyici",
    "png": "PNG önizleme",
    "obj": "OBJ (Blender, 3B yazılımlar)",
    "mtl": "MTL (OBJ renkleri)",
    "stl": "STL (3B baskı · 1 birim = 1 cm · Z yukarı)",
    "gltf": "glTF 2.0 (web, oyun motorları)",
}


def capabilities() -> str:
    """Türkçe Markdown: nexus-3d'nin anladığı her şey."""
    from .objects import SHAPES
    groups: Dict[str, List[str]] = {"temel": [], "torna": [], "nesne": []}
    for d in SHAPES.values():
        groups.setdefault(d.group, []).append(d.name)
    lines = [
        "**nexus-3d** — kural tabanlı (prosedürel) metinden 3B model üretimi; isteğe bağlı küçük sinir ağı yalnızca anlaşılmayan kelimeleri sözlüğe eşler.",
        "",
        "- **Temel şekiller:** " + ", ".join(groups["temel"]),
        "- **Döndürme (torna) nesneleri:** " + ", ".join(groups["torna"]),
        "- **Bileşik nesneler:** " + ", ".join(groups["nesne"]),
        "- **Sayılar:** rakam ya da Türkçe sayı sözcüğü (bir…elli): `iki ağaç`, `dört sandalye`, en fazla 50",
        "- **Ölçüler:** `yarıçapı 2 olan küre`, `3x2x1 kutu`, `yüksekliği 5`, `kenarı 3 cm`, "
        "`10 basamaklı merdiven`, `20 dişli çark`, `5 katlı bina`, `8x8 labirent`, `altıgen prizma`",
        "- **Renkler:** 40'tan fazla Türkçe renk adı (kırmızı, lacivert, turkuaz, bordo, açık mavi…) ve `#ff8800`",
        "- **Boyut sözcükleri:** büyük, küçük, dev, minik, ince, kalın, uzun, kısa, geniş",
        "- **Yerleşim:** yan yana, üst üste, daire şeklinde, ızgara, dağınık; `masanın üstünde`, "
        "`evin yanında`, `kulenin etrafında`, `bahçesinde`; `zemin üzerinde`",
        "- **Çıktılar:** OBJ + MTL, STL (ikili), glTF 2.0, PNG önizleme, WebGL görüntüleyici (HTML)",
        "",
        "Örnekler: `3d kırmızı küp yap` · `bir masa ve dört sandalye 3d` · `stl olarak 20 dişli çark` · "
        "`ev ve bahçesinde iki ağaç 3d` · `3d yazı NEXUS` · `su molekülü modelle`",
    ]
    return "\n".join(lines)


def _intent_blockers(plan: Plan) -> bool:
    """Başka becerinin işi ya da soru mu?"""
    return plan.video or plan.web or plan.code or plan.question or plan.math or plan.neg


def _is_3d(plan: Plan) -> bool:
    return plan.marker or (plan.weak_marker and not plan.neg)


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """3B oluşturma isteğini karşılar; değilse None."""
    if not text or not text.strip() or text.strip().startswith("/"):
        return None
    st = state if isinstance(state, dict) else {}
    force = bool(st.get("3d.force"))
    try:
        plan = parse(text)
    except Exception:
        return None
    if _intent_blockers(plan):
        return None
    note = ""
    if plan.unknown and (force or _is_3d(plan)):
        text, plan, note = _neural_retry(text, plan)
    if not plan.items:
        if plan.capability and (_is_3d(plan) or force):
            return Reply(text=capabilities(), source=SOURCE)
        if (_is_3d(plan) and plan.create) or (force and (plan.create or _is_3d(plan))):
            return Reply(text=_with_note(note, _not_understood(plan)), source=SOURCE)
        return None
    if not (_is_3d(plan) or force):
        return None
    reply = _make(text, plan, st)
    if note:
        reply = Reply(text=_with_note(note, reply.text), artifacts=reply.artifacts, source=reply.source)
    return reply


def _with_note(note: str, text: str) -> str:
    return note + "\n\n" + text if note else text


def _neural_retry(text: str, plan: Plan):
    """nexus-3d ağı (varsa) anlaşılmayan kelimeleri sözlüğe eşler; plan iyileşirse onu kullanır."""
    try:
        from .. import neural as NN
        mapping = NN.normalize("nexus-3d", plan.unknown)
        if not mapping:
            return text, plan, ""
        text2 = NN.apply_mapping(text, mapping)
        plan2 = parse(text2)
    except Exception:
        return text, plan, ""
    if _intent_blockers(plan2):
        return text, plan, ""
    if len(plan2.items) > len(plan.items) or len(plan2.unknown) < len(plan.unknown):
        return text2, plan2, NN.mapping_note(mapping)
    return text, plan, ""


def _not_understood(plan: Plan) -> str:
    from .objects import SHAPES
    names = [d.name for d in SHAPES.values()]
    lines = ["**nexus-3d** — bu isteği bilinen bir 3B nesneye çeviremedim."]
    if plan.unknown:
        lines.append("Anlamadıklarım: " + ", ".join(plan.unknown[:12]))
    lines.append("")
    lines.append("Bildiğim nesnelerden bazıları: " + ", ".join(names[:40]) + " …")
    lines.append("")
    lines.append("Örnek: `3d kırmızı küp yap`, `bir masa ve dört sandalye 3d`, `stl olarak 20 dişli çark`. "
                 "Tam liste için: `3d şekiller listesi`.")
    return "\n".join(lines)


def _make(text: str, plan: Plan, st: dict) -> Reply:
    from .build import build_from_plan
    from .exporters import export, scene_json
    try:
        scene = build_from_plan(plan, text)
    except Exception as exc:  # beklenmeyen hata: motoru çökertme
        return Reply(text="**nexus-3d** — model kurulurken bir hata oluştu: `%s`" % exc, source=SOURCE)
    if scene is None:
        return Reply(text=_not_understood(plan), source=SOURCE)
    try:
        files = export(scene)
    except OSError as exc:
        return Reply(text="**nexus-3d · %s**\n\nDosyalar yazılamadı: `%s`" % (scene.title, exc), source=SOURCE)
    sx, sy, sz = scene.size()
    lines = ["**nexus-3d · %s**" % scene.title, ""]
    lines.append("Anladıklarım: " + " · ".join(scene.understood))
    if scene.unknown:
        lines.append("Anlamadıklarım: " + ", ".join(scene.unknown[:15]))
    for n in scene.notes:
        lines.append("Not: " + n)
    lines.append("")
    lines.append("- **Parça:** %s · **Üçgen:** %s · **Boyut:** %s × %s × %s birim (en × yükseklik × derinlik)"
                 % (_num_tr(len(scene.parts)), _num_tr(scene.tri_count()), _dec(sx), _dec(sy), _dec(sz)))
    lines.append("- **Dosyalar:**")
    order = ["html", "png", "obj", "mtl", "stl", "gltf"]
    for f in reversed(plan.formats):
        if f in order:
            order.remove(f)
            order.insert(0, f)
    for k in order:
        if k in files:
            lines.append("  - %s: `%s`" % (_LABELS[k], files[k]))
    lines.append("")
    lines.append("Görüntüleyiciyi açmak için: `/ac`")
    lines.append("")
    lines.append("_Kural tabanlı (prosedürel) üretim: şekiller nexus-3d'nin kendi sözlüğünden kurulur._")
    html_path = files.get("html")
    main = str(html_path) if html_path else str(next(iter(files.values())))
    art = Artifact(kind="3d", title=scene.title, path=main,
                   files={k: str(v) for k, v in files.items()}, data=scene_json(scene))
    st["3d.last"] = main
    st["3d.files"] = {k: str(v) for k, v in files.items()}
    return Reply(text="\n".join(lines), artifacts=[art], source=SOURCE)
