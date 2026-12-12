"""nexus/webgen — Türkçe istemden tek dosyalık, kendi kendine yeten web sayfası üretici.

Üretilen sayfalar satır içi CSS + JS içerir; CDN, web yazı tipi, uzak görsel ya da analiz
betiği yoktur — internetsiz açılır. Herkese açık API:

    kinds()            -> [(anahtar, Türkçe açıklama)]
    parse(text)        -> PageSpec | None   (sayfa isteği değilse None)
    build(spec)        -> str               (tam HTML belgesi)
    generate(x)        -> (yol, spec, html) | None
    open_in_browser(p) -> bool
    handle(text, state)-> Reply | None      (source="webgen")
"""

from __future__ import annotations

import copy
import re
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from ..artifacts import Artifact, Reply
from ..paths import slugify, unique_path
from . import theme
from .kinds import BUILDERS
from .prompt import detect_kind, is_page_request, parse, parse_countdown, parse_when
from .spec import KIND_BY_KEY, KINDS, KindInfo, PageSpec

__all__ = ["PageSpec", "KindInfo", "kinds", "parse", "build", "generate", "open_in_browser", "handle",
           "parse_countdown", "parse_when", "detect_kind", "is_page_request", "MAX_BYTES"]

MAX_BYTES = 80 * 1024   # sayfa boyutu üst sınırı (kalite hedefi)


def kinds() -> List[Tuple[str, str]]:
    """Desteklenen sayfa türleri: (anahtar, Türkçe açıklama)."""
    return [(k.key, k.desc) for k in KINDS]


def _normalized(spec: PageSpec) -> PageSpec:
    if not isinstance(spec, PageSpec):
        raise TypeError("PageSpec bekleniyordu")
    info = KIND_BY_KEY.get(spec.kind)
    if info is None:
        raise ValueError("bilinmeyen sayfa türü: %r" % (spec.kind,))
    s = copy.deepcopy(spec)
    s.title = re.sub(r"\s+", " ", str(s.title or "")).strip()[:80] or info.title
    s.subtitle = re.sub(r"\s+", " ", str(s.subtitle or "")).strip()[:160] or info.subtitle
    acc = str(s.accent or "").strip().lower()
    if acc and not acc.startswith("#"):
        acc = "#" + acc
    if re.fullmatch(r"#[0-9a-f]{3}", acc):
        acc = "#" + "".join(c * 2 for c in acc[1:])
    s.accent = acc if re.fullmatch(r"#[0-9a-f]{6}", acc) else info.accent
    s.theme = s.theme if s.theme in ("dark", "light", "auto") else info.theme
    s.sections = [str(x)[:40] for x in (s.sections or []) if str(x).strip()][:10]
    s.items = [str(x)[:60] for x in (s.items or []) if str(x).strip()][:20]
    s.extra = dict(s.extra or {})
    s.understood = list(s.understood or [])
    return s


def _build(spec: PageSpec) -> Tuple[str, PageSpec]:
    s = _normalized(spec)
    info = KIND_BY_KEY[s.kind]
    page = BUILDERS[s.kind](s)
    page_id = "%s-%s" % (s.kind, slugify(s.title, max_len=30))
    return theme.render(s, info.desc, page, page_id), s


def build(spec: PageSpec) -> str:
    """PageSpec'ten eksiksiz, tek dosyalık HTML belgesi üretir."""
    return _build(spec)[0]


def generate(text_or_spec: Union[str, PageSpec], out_path: Optional[Union[str, Path]] = None,
             force: bool = False) -> Optional[Tuple[Path, PageSpec, str]]:
    """İstemden (ya da PageSpec'ten) sayfayı üretip diske yazar: (yol, spec, html).

    `out_path` verilmezse `paths.out_dir("web")` altına benzersiz bir ad seçilir; klasör verilirse
    içine yazılır. Metin bir sayfa isteği değilse (ve force=False ise) None döner."""
    if isinstance(text_or_spec, PageSpec):
        spec: Optional[PageSpec] = text_or_spec
    else:
        spec = parse(str(text_or_spec or ""), force=force)
    if spec is None:
        return None
    html, s = _build(spec)
    stem = slugify(s.title, default=s.kind)
    if out_path is None:
        path = unique_path("web", stem, "html")
    else:
        path = Path(out_path).expanduser()
        if path.is_dir() or str(out_path).endswith(("/", "\\")):
            path = path / (stem + ".html")
        path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    return path, s, html


def open_in_browser(path: Union[str, Path]) -> bool:
    """Dosyayı varsayılan tarayıcıda açar; başarısızlıkta False."""
    try:
        p = Path(path).expanduser().resolve()
        if not p.is_file():
            return False
        return bool(webbrowser.open(p.as_uri()))
    except Exception:
        return False


def _md_safe(s: str) -> str:
    return re.sub(r"[`*_\[\]<>|]", "", s or "").strip() or "sayfa"


def handle(text: str, state: Optional[Dict[str, Any]] = None) -> Optional[Reply]:
    """Sohbet motoru giriş noktası: web sayfası isteğiyse sayfayı üretir, değilse None.

    Tarayıcıyı kendisi açmaz; yanıtta `/ac` komutunu önerir. `state["webgen.force"] = True`
    ise her mesaj bir sayfa istemi sayılır (ör. /web komutu)."""
    if not isinstance(text, str) or not text.strip():
        return None
    force = bool(state.get("webgen.force")) if isinstance(state, dict) else False
    try:
        spec = parse(text, force=force)
    except Exception:
        return None
    if spec is None:
        return None
    try:
        result = generate(spec)
    except Exception as exc:   # disk dolu, izin yok ...
        return Reply(text="**Web sayfası oluşturulamadı.** Dosya yazılırken bir sorun çıktı: `%s`"
                          % _md_safe(str(exc))[:200], source="webgen")
    assert result is not None
    path, s, html = result
    info = KIND_BY_KEY[s.kind]
    lines = ["**Web sayfası hazır: %s**" % _md_safe(s.title), "",
             "%s · tek dosya, internet bağlantısı gerektirmez." % info.desc, ""]
    lines += ["- %s" % f for f in info.features[:6]]
    shown = [u for u in s.understood if not u.startswith("tür:")]
    if shown:
        lines += ["", "Anladıklarım: %s" % "; ".join(_md_safe(u) for u in shown)]
    for note in (s.extra.get("notes") or []):
        lines += ["", "_Not: %s_" % note]
    lines += ["", "**Dosya:** `%s`" % path, "", "Tarayıcıda açmak için: `/ac`"]
    if isinstance(state, dict):
        state["webgen.last"] = str(path)
        state["webgen.kind"] = s.kind
    art = Artifact(kind="web", title=s.title, path=str(path), files={"html": str(path)}, lang="html", code=html)
    return Reply(text="\n".join(lines), artifacts=[art], source="webgen")
