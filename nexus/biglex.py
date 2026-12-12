"""nexus/biglex.py — büyük ek sözlük (500.000 kelime), düşük bellekle.

Dosya: nexus/data/lexicon/lexicon500k.tsv.gz — satır başına `kelime<TAB>kaynak<TAB>sayı`,
kelimeler UTF-8 bayt sırasıyla sıralı. Kaynak: `vt` Vosk Türkçe, `ve` Vosk İngilizce,
`w` Türkçe Vikipedi (sayı = Vikipedi'de geçme sayısı), `wb` 1.4.3 kelime bankası (yalnız arama için;
500.000'e sayılmaz).

Bellek: dosya tek bir `bytes` bloğu olarak açılır (~8 MB) + satır başlangıçları dizisi (~2 MB);
arama ikili aramayla yapılır. İlk kullanımda yüklenir (`import` anında değil).
"""

from __future__ import annotations

import gzip
import json
import threading
from array import array
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

from .textutil import tr_lower

_DIR = Path(__file__).resolve().parent / "data" / "lexicon"
_FILE = _DIR / "lexicon500k.tsv.gz"
_META = _DIR / "metadata.json"
_LOCK = threading.Lock()
_DATA: Optional[bytes] = None
_OFFS: Optional[array] = None


def _load() -> Tuple[bytes, array]:
    global _DATA, _OFFS
    if _DATA is not None and _OFFS is not None:
        return _DATA, _OFFS
    with _LOCK:
        if _DATA is None:
            try:
                data = gzip.decompress(_FILE.read_bytes())
            except OSError:
                data = b""
            offs = array("I", [0])
            pos = data.find(b"\n")
            while pos != -1 and pos + 1 < len(data):
                offs.append(pos + 1)
                pos = data.find(b"\n", pos + 1)
            if not data:
                offs = array("I")
            _DATA, _OFFS = data, offs
    return _DATA, _OFFS  # type: ignore[return-value]


def unload() -> None:
    global _DATA, _OFFS
    with _LOCK:
        _DATA = _OFFS = None


def _line(i: int) -> Tuple[bytes, bytes, int]:
    data, offs = _load()
    a = offs[i]
    b = data.find(b"\n", a)
    if b == -1:
        b = len(data)
    parts = data[a:b].split(b"\t")
    word = parts[0]
    src = parts[1] if len(parts) > 1 else b""
    n = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    return word, src, n


def _word(i: int) -> bytes:
    data, offs = _load()
    a = offs[i]
    return data[a:data.find(b"\t", a)]


def _bisect(key: bytes) -> int:
    _data, offs = _load()
    lo, hi = 0, len(offs)
    while lo < hi:
        mid = (lo + hi) // 2
        if _word(mid) < key:
            lo = mid + 1
        else:
            hi = mid
    return lo


def size() -> int:
    return len(_load()[1])


def _norm(word: str) -> bytes:
    w = (word or "").strip()
    return (tr_lower(w) if not w.isascii() else w.lower()).encode("utf-8")


def lookup(word: str) -> Optional[Tuple[str, str, int]]:
    """(kelime, kaynak, Vikipedi sayısı) ya da None."""
    key = _norm(word)
    if not key:
        return None
    _data, offs = _load()
    i = _bisect(key)
    if i < len(offs):
        w, src, n = _line(i)
        if w == key:
            return w.decode("utf-8"), src.decode("ascii"), n
    return None


def contains(word: str, min_count: int = 0) -> bool:
    """Sözlükte mi? `min_count` > 0 ise Vikipedi kaynaklı kelimelerde en az bu kadar geçme şartı
    (Vosk kelimeleri her zaman geçerli sayılır) — yazım düzeltici nadir kelimelere güvenmez."""
    hit = lookup(word)
    if hit is None:
        return False
    return hit[1] != "w" or hit[2] >= min_count


def complete(prefix: str, limit: int = 10) -> List[str]:
    """Önekle başlayan kelimeler (önce Vikipedi'de sık geçenler)."""
    key = _norm(prefix)
    if not key:
        return []
    _data, offs = _load()
    i = _bisect(key)
    found: List[Tuple[int, str]] = []
    while i < len(offs) and len(found) < 400:
        w, src, n = _line(i)
        if not w.startswith(key):
            break
        found.append((-(n if src == b"w" else 10 ** 6), w.decode("utf-8")))
        i += 1
    found.sort()
    return [w for _n, w in found[:limit]]


def metadata() -> Dict[str, object]:
    try:
        return json.loads(_META.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def stats() -> Dict[str, int]:
    """{"toplam", "vosk_tr", "vosk_en", "vikipedi"} — dosyadan sayılır."""
    meta = metadata()
    if meta.get("sayılar"):
        return dict(meta["sayılar"])  # type: ignore[arg-type]
    c = {"toplam": 0, "vosk_tr": 0, "vosk_en": 0, "vikipedi": 0}
    for i in range(size()):
        _w, src, _n = _line(i)
        c["toplam"] += 1
        c[{b"vt": "vosk_tr", b"ve": "vosk_en"}.get(src, "vikipedi")] += 1
    return c


def iter_words() -> Iterator[str]:
    for i in range(size()):
        yield _word(i).decode("utf-8")
