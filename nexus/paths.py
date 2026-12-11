"""nexus/paths.py — üretilen dosyaların (video, 3B model, web sayfası, kod) yazıldığı yerler.

Varsayılan kök: ~/nexus-ciktilar  ·  NEXUS_OUT ortam değişkeniyle değiştirilir
(USB'den taşınabilir kullanımda `baslat.bat` bunu USB'deki `ciktilar` klasörüne ayarlar).
"""

from __future__ import annotations

import os
import re
import time
from pathlib import Path
from typing import Sequence

_TR_FOLD = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")


def out_root() -> Path:
    """Çıktı kökü (oluşturmaz)."""
    env = os.environ.get("NEXUS_OUT")
    return Path(env).expanduser() if env else Path.home() / "nexus-ciktilar"


def out_dir(kind: str) -> Path:
    """`kind` alt klasörünü oluşturup döndürür: 'video', '3d', 'web', 'kod'."""
    d = out_root() / kind
    d.mkdir(parents=True, exist_ok=True)
    return d


def slugify(text: str, max_len: int = 40, default: str = "nexus") -> str:
    """Dosya adı için güvenli kısaltma: 'Dönen Küp!' -> 'donen-kup'."""
    s = (text or "").translate(_TR_FOLD).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = s[:max_len].strip("-")
    return s or default


def unique_stem(kind: str, stem: str, exts: Sequence[str] = ()) -> Path:
    """Uzantısız benzersiz yol: `exts` uzantılarının hiçbiri mevcut değildir."""
    d = out_dir(kind)
    base = f"{slugify(stem)}-{time.strftime('%Y%m%d-%H%M%S')}"
    exts = [e if e.startswith(".") else "." + e for e in exts] or [""]
    cand, n = d / base, 2
    while any(Path(str(cand) + e).exists() for e in exts):
        cand = d / f"{base}-{n}"
        n += 1
    return cand


def unique_path(kind: str, stem: str, ext: str) -> Path:
    """Benzersiz dosya yolu: <kök>/<kind>/<slug>-<zaman>.<ext>"""
    ext = ext if ext.startswith(".") else "." + ext
    return Path(str(unique_stem(kind, stem, (ext,))) + ext)
