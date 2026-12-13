"""nexus/langs — nexus-code'un 135 programlama dili paketi.

İlk 35 dil `nexus/langs/<anahtar>.py` içinde tek bir `PACK` nesnesi tanımlar; 1.8.0'da eklenen
100 dil aile gruplarına ayrılmış `ek_*.py` modüllerinde `PACKS` sözlüğünde durur (bkz. `_ek.py`)
(şema: `_schema.LangPack`). Bu modül paketleri tembel (lazy) yükler; bozuk ya da
eksik bir paket diğerlerini etkilemez, `problems()` ile raporlanır.
"""

from __future__ import annotations

import importlib
from typing import Dict, List, Optional, Tuple

from ._ek import EK_KEYS, MODULE_OF
from ._schema import (EXTRA_KEYS, META_FIELDS, PARAM_KEYS, PARAM_TESTS, SYNTAX_KEYS, TASK_BY_KEY,
                      TASK_KEYS, TASKS, LangPack, Task, expected_for, render_cond, render_param,
                      validate)

__all__ = [
    "LANG_KEYS", "CORE_KEYS", "EK_KEYS", "LangPack", "Task", "TASKS", "TASK_KEYS", "TASK_BY_KEY", "PARAM_KEYS",
    "PARAM_TESTS", "SYNTAX_KEYS", "EXTRA_KEYS", "META_FIELDS", "all_packs", "get", "find",
    "keys", "problems", "render_param", "render_cond", "validate", "alias_table", "expected_for",
]

# Gösterim sırası: yaygınlıktan özele; ardından 1.8.0'daki 100 ek dil (aile gruplarıyla).
CORE_KEYS: Tuple[str, ...] = (
    "python", "javascript", "typescript", "java", "c", "cpp", "csharp",
    "go", "rust", "kotlin", "swift", "php", "ruby", "dart",
    "lua", "luau", "gdscript", "r", "julia", "perl", "scala",
    "haskell", "elixir", "clojure", "fsharp", "zig", "nim", "vbnet",
    "fortran", "pascal", "assembly", "sql", "bash", "powershell", "batch",
)
LANG_KEYS: Tuple[str, ...] = CORE_KEYS + EK_KEYS

_PACKS: Dict[str, LangPack] = {}
_PROBLEMS: List[str] = []
_ALIASES: Dict[str, Tuple[str, bool]] = {}   # alias -> (dil anahtarı, zayıf mı)
_loaded = False


def _load() -> None:
    global _loaded
    if _loaded:
        return
    _loaded = True
    for key in LANG_KEYS:
        modname = MODULE_OF.get(key, key)
        try:
            mod = importlib.import_module(f"{__name__}.{modname}")
            pack = getattr(mod, "PACKS", {}).get(key) if key in MODULE_OF else getattr(mod, "PACK")
            if not isinstance(pack, LangPack):
                raise TypeError("PACK bir LangPack olmalı")
        except ModuleNotFoundError as exc:
            if exc.name == f"{__name__}.{modname}":
                _PROBLEMS.append(f"{key}: paket dosyası yok")
            else:
                _PROBLEMS.append(f"{key}: içe aktarma hatası: {exc}")
            continue
        except Exception as exc:  # bozuk paket diğerlerini düşürmesin
            _PROBLEMS.append(f"{key}: yüklenemedi: {type(exc).__name__}: {exc}")
            continue
        _PACKS[key] = pack
        for al in pack.aliases:
            _ALIASES.setdefault(al, (key, False))
        for al in pack.weak_aliases:
            _ALIASES.setdefault(al, (key, True))


def all_packs() -> List[LangPack]:
    """Yüklenebilen tüm paketler, LANG_KEYS sırasıyla."""
    _load()
    return [_PACKS[k] for k in LANG_KEYS if k in _PACKS]


def keys() -> List[str]:
    _load()
    return [k for k in LANG_KEYS if k in _PACKS]


def get(key: str) -> Optional[LangPack]:
    """Dil anahtarıyla paket ('python', 'cpp')."""
    _load()
    return _PACKS.get(key)


def find(name: str) -> Optional[LangPack]:
    """Anahtar ya da herhangi bir takma adla (güçlü/zayıf) paket bulur."""
    _load()
    s = (name or "").strip().lower()
    if s in _PACKS:
        return _PACKS[s]
    hit = _ALIASES.get(s)
    return _PACKS.get(hit[0]) if hit else None


def alias_table() -> Dict[str, Tuple[str, bool]]:
    """alias -> (dil anahtarı, zayıf mı). Dil algılama için."""
    _load()
    return dict(_ALIASES)


def problems() -> List[str]:
    """Eksik/bozuk paketler + şema ihlalleri (boş liste = her şey yolunda)."""
    _load()
    out = list(_PROBLEMS)
    for key in LANG_KEYS:
        pack = _PACKS.get(key)
        if pack is not None:
            out.extend(validate(pack, key))
    return out
