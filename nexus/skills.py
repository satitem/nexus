"""nexus/skills.py — beceri dağıtıcısı.

Sohbet motoru (answer.py) her mesajı önce buradan geçirir. Beceriler modelin `skills`
sırasıyla denenir; ilk None olmayan yanıt kazanır. Modüller ilk kullanımda yüklenir
(açılış hızlı kalır) ve bir becerinin hatası sohbeti asla çökertmez.

Üretim modelleri (nexus-video, nexus-3d, nexus-musix, nexus-foto) her mesajı tek bir beceriye yollar; "yardım",
"neler yapabilirsin" gibi mesajlara becerinin yetenek listesiyle cevap verilir.
"""

from __future__ import annotations

import importlib
import re
from typing import Dict, List, Optional

from .artifacts import Reply
from .models import NexusModel
from .textutil import fold

SKILL_MODULES: Dict[str, str] = {
    "video": "nexus.video",
    "three_d": "nexus.three_d",
    "music": "nexus.music",
    "photo": "nexus.foto",
    "webgen": "nexus.webgen",
    "codegen": "nexus.codegen",
    "devtools": "nexus.devtools",
    "wiki": "nexus.wiki",
    "webaccess": "nexus.webaccess",
    "vocab": "nexus.vocab60k",
}

# Dosya üreten beceriler ("hepsine sor" kipinde kapatılır)
FILE_SKILLS = frozenset({"video", "three_d", "music", "photo", "webgen"})

_loaded: Dict[str, object] = {}
_failed: Dict[str, str] = {}

_HELP_RX = re.compile(
    r"^(?:yardim|help|\?|neler yapabilirsin|ne yapabilirsin|neler yaparsin|ornek|ornekler|ornek ver|"
    r"nasil kullanilir|nasil kullanirim|merhaba|selam|selamlar|hey|kimsin|sen kimsin|"
    r"ne ise yarar|ne yapiyorsun)\b")


def load(name: str):
    """Beceri modülünü (ilk kullanımda) yükler; yüklenemezse None."""
    if name in _loaded:
        return _loaded[name]
    if name in _failed or name not in SKILL_MODULES:
        return None
    try:
        mod = importlib.import_module(SKILL_MODULES[name])
    except Exception as exc:   # eksik/bozuk modül sohbeti durdurmasın
        _failed[name] = "%s: %s" % (type(exc).__name__, exc)
        return None
    _loaded[name] = mod
    return mod


def available() -> Dict[str, bool]:
    """Hangi beceriler sorunsuz yükleniyor (yükleme yapar)."""
    return {name: load(name) is not None for name in SKILL_MODULES}


def errors() -> Dict[str, str]:
    """Yüklenemeyen beceriler ve nedenleri."""
    return dict(_failed)


def _record(state: dict, name: str, exc: BaseException) -> None:
    lst: List[str] = state.setdefault("skills.errors", [])
    lst.append("%s: %s: %s" % (name, type(exc).__name__, exc))
    del lst[:-20]


def _capabilities_reply(model: NexusModel, skill: str, intro: str = "") -> Reply:
    mod = load(skill)
    caps = ""
    fn = getattr(mod, "capabilities", None) if mod is not None else None
    if callable(fn):
        try:
            caps = fn()
        except Exception:
            caps = ""
    lines = []
    if intro:
        lines += [intro, ""]
    lines.append("**%s** — %s. %s" % (model.name, model.tagline, model.description))
    if caps:
        lines += ["", caps]
    if model.examples:
        lines += ["", "**Deneyebileceğin istemler:** " + " · ".join("\"%s\"" % e for e in model.examples)]
    return Reply("\n".join(lines), source=skill)


def dispatch(text: str, state: dict, model: NexusModel) -> Optional[Reply]:
    """Mesajı modelin becerilerine sırayla sorar; hiçbiri almazsa None."""
    if not isinstance(text, str) or not text.strip():
        return None
    if state is None:
        state = {}
    forced = model.forced_skill
    if forced:
        if _HELP_RX.match(fold(text)):
            return _capabilities_reply(model, forced)
        # Sözlük soruları her modelde açık ("kaç kelime biliyorsun", "X kelimesi var mı" ...)
        vocab = load("vocab")
        if vocab is not None:
            try:
                vr = vocab.handle(text, state)
            except Exception:
                vr = None
            if vr is not None:
                return vr
        # Açık bir bilgi sorusu ("X nedir / kimdir") ve yerel Vikipedi'de tam eşleşen madde varsa
        wk = load("wiki")
        if wk is not None:
            try:
                wr = wk.handle(text, state) or wk.lookup(text, require_exact=True)
            except Exception:
                wr = None
            if wr is not None:
                return wr
        mod = load(forced)
        if mod is None:
            return Reply("%s becerisi yüklenemedi: %s" % (model.name, _failed.get(forced, "bilinmeyen hata")),
                         source=forced)
        note = ""
        try:
            from . import spell
            fixed, fixes = spell.correct(text, depth=max(1, model.spell_depth))
            if fixes:
                note = "_Yazım düzeltildi: **%s**_\n\n" % fixed
                text = fixed
        except Exception:
            pass
        try:
            reply = mod.handle(text, state)
        except Exception as exc:
            _record(state, forced, exc)
            return Reply("%s bu istemi işlerken bir hata oluştu (%s). Başka bir istem dene."
                         % (model.name, type(exc).__name__), source=forced)
        if reply is None:
            return _capabilities_reply(
                model, forced, "Bu istemden bir %s çıkaramadım. Tanıdığım şeylerden birini "
                "kullanmayı dene:" % {"video": "video", "music": "şarkı", "photo": "fotoğraf"}.get(forced, "3B model"))
        if note:
            reply = Reply(note + reply.text, artifacts=reply.artifacts, source=reply.source)
        return reply
    no_files = bool(state.get("artifacts.disabled")) or not model.artifacts
    for name in model.skills:
        if no_files and name in FILE_SKILLS:
            continue
        mod = load(name)
        if mod is None:
            continue
        try:
            reply = mod.handle(text, state)
        except Exception as exc:
            _record(state, name, exc)
            continue
        if reply is not None:
            return reply
    return None
