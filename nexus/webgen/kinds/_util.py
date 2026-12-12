"""nexus/webgen/kinds/_util.py — tür modüllerinin ortak küçük yardımcıları."""

from __future__ import annotations

import random
import zlib
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from ...textutil import fold
from ..theme import esc, tr_upper

SectionFn = Callable[[Any], str]


def seed_of(spec: Any) -> int:
    s = spec.extra.get("seed") if isinstance(spec.extra, dict) else None
    if isinstance(s, int):
        return s & 0xFFFFFFFF
    return zlib.crc32(fold("%s|%s" % (spec.kind, spec.title)).encode("utf-8")) & 0xFFFFFFFF


def rng(spec: Any, salt: str = "") -> random.Random:
    return random.Random(seed_of(spec) ^ (zlib.crc32(salt.encode("utf-8")) & 0xFFFFFFFF))


def tl(v: float, decimals: int = 0) -> str:
    """Türk lirası biçimi: 1250 -> '₺1.250'."""
    if decimals:
        s = "{:,.{d}f}".format(v, d=decimals)
        s = s.replace(",", "§").replace(".", ",").replace("§", ".")
    else:
        s = "{:,}".format(int(round(v))).replace(",", ".")
    return "₺" + s


def head(eyebrow: str, title: str, lead: str = "", center: bool = False) -> str:
    style = ' style="margin-inline:auto;text-align:center"' if center else ""
    lead_html = '<p class="lead">%s</p>' % esc(lead) if lead else ""
    return ('<div class="section-head"%s><span class="eyebrow">%s</span><h2>%s</h2>%s</div>'
            % (style, esc(eyebrow), esc(title), lead_html))


def slug_id(name: str, i: int) -> str:
    base = "".join(ch if ch.isalnum() else "-" for ch in fold(name)).strip("-")
    return ("b-%s" % base)[:40] if base else "b-%d" % i


def custom_section(name: str, i: int) -> Tuple[str, str]:
    """İstemde adı geçen ama tanımadığım bölüm: başlıklı, düzenlenmeye hazır yer tutucu."""
    sid = slug_id(name, i)
    body = ('<section id="%s" class="section"><div class="wrap">%s'
            '<div class="grid"><article class="card"><h3>%s</h3><p class="muted">Bu bölümün içeriğini '
            'kendi metninizle değiştirin. Başlık ve düzen hazır.</p></article>'
            '<article class="card"><h3>Öne çıkan bilgi</h3><p class="muted">Kısa, net cümleler '
            'ziyaretçinin işini kolaylaştırır.</p></article></div></div></section>'
            % (esc(sid), head(name, name, ""), esc(name)))
    return sid, body


def assemble(spec: Any, catalog: Dict[str, Tuple[Sequence[str], str, str, SectionFn]],
             default: Sequence[str]) -> Tuple[str, List[Tuple[str, str]]]:
    """İstenen bölümleri (spec.sections) katalogla eşleştirip gövde + menü üretir.

    catalog: anahtar -> (eş anlamlı kökler, id, menü etiketi, üretici)
    """
    wanted: List[Tuple[Optional[str], str]] = []
    if spec.sections:
        for name in spec.sections[:10]:
            f = fold(name)
            hit = None
            for key, (stems, _sid, _lbl, _fn) in catalog.items():
                if any(f.startswith(st) or (" " + st) in (" " + f) for st in stems):
                    hit = key
                    break
            wanted.append((hit, name))
    else:
        wanted = [(k, catalog[k][2]) for k in default]
    body: List[str] = []
    nav: List[Tuple[str, str]] = []
    seen = set()
    for i, (key, name) in enumerate(wanted):
        if key is not None:
            if key in seen:
                continue
            seen.add(key)
            _stems, sid, label, fn = catalog[key]
            body.append(fn(spec))
            nav.append(("#" + sid, label if not spec.sections else _label(name, label)))
        else:
            sid, html_ = custom_section(name, i)
            body.append(html_)
            nav.append(("#" + sid, name[:24]))
    return "\n".join(body), nav[:7]


def _label(name: str, fallback: str) -> str:
    name = (name or "").strip()
    if not name or len(name) > 22:
        return fallback
    return tr_upper(name[:1]) + name[1:]


def items_or(spec: Any, default: Sequence[str], limit: int = 12) -> List[str]:
    its = [i for i in (spec.items or []) if i and i.strip()]
    return its[:limit] if its else list(default)


def count(spec: Any, default: int, lo: int, hi: int) -> int:
    c = spec.extra.get("count") if isinstance(spec.extra, dict) else None
    try:
        c = int(c) if c is not None else default
    except (TypeError, ValueError):
        c = default
    return max(lo, min(hi, c))


def opt(spec: Any, key: str, default: Any = None) -> Any:
    return spec.extra.get(key, default) if isinstance(spec.extra, dict) else default
