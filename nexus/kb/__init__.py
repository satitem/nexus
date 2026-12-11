"""nexus/kb — ek bilgi kartları (programlama kavramları, web, sistem, oyun/3B/yapay zekâ, hata sözlüğü).

Her alt modül tek bir liste tanımlar:

    CARDS: List[Card]      # Card = (konu_kimliği, başlık, anahtarlar, gövde)

* konu_kimliği : benzersiz, küçük harf ASCII ("bagli liste")
* başlık       : Türkçe görünen başlık ("Bağlı liste")
* anahtarlar   : textutil.fold() biçiminde arama ifadeleri ("bagli liste", "linked list")
* gövde        : Türkçe Markdown açıklama

Saf veri: hiçbir nexus modülünü import etmez. `answer.py` bu kartları kendi KB listesine ekler.
"""

from __future__ import annotations

import importlib
from typing import Dict, List, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]

MODULES: Tuple[str, ...] = ("algo", "engineering", "web", "data_systems", "game_ai", "errors")

_KEY_OK = set("abcdefghijklmnopqrstuvwxyz0123456789+# ")
_cards: List[Card] = []
_problems: List[str] = []
_loaded = False


def validate_card(card: object, origin: str = "") -> List[str]:
    """Kart biçimi ihlallerini döndürür (boş = sorun yok)."""
    p: List[str] = []
    if not (isinstance(card, tuple) and len(card) == 4):
        return [f"{origin}: kart 4'lü tuple olmalı: (konu, başlık, anahtarlar, gövde)"]
    topic, title, keys, body = card
    tag = f"{origin}:{topic}"
    if not isinstance(topic, str) or not topic or any(ch not in _KEY_OK for ch in topic):
        p.append(f"{tag}: konu kimliği küçük harf ASCII olmalı")
    if not isinstance(title, str) or not title.strip():
        p.append(f"{tag}: başlık boş")
    if not isinstance(keys, tuple) or len(keys) < 2:
        p.append(f"{tag}: en az 2 anahtar gerekli")
    else:
        for k in keys:
            if not isinstance(k, str) or not k or k != k.strip() or "  " in k \
                    or any(ch not in _KEY_OK for ch in k):
                p.append(f"{tag}: anahtar '{k}' fold() biçiminde olmalı (a-z 0-9 + # ve tek boşluk)")
    if not isinstance(body, str) or not (200 <= len(body) <= 1400):
        size = len(body) if isinstance(body, str) else 0
        p.append(f"{tag}: gövde 200-1400 karakter olmalı (şu an {size})")
    return p


def _load() -> None:
    global _loaded
    if _loaded:
        return
    _loaded = True
    seen: Dict[str, str] = {}
    for name in MODULES:
        try:
            mod = importlib.import_module(f"{__name__}.{name}")
            cards = list(getattr(mod, "CARDS"))
        except ModuleNotFoundError as exc:
            if exc.name == f"{__name__}.{name}":
                _problems.append(f"{name}: modül dosyası yok")
            else:
                _problems.append(f"{name}: içe aktarma hatası: {exc}")
            continue
        except Exception as exc:
            _problems.append(f"{name}: yüklenemedi: {type(exc).__name__}: {exc}")
            continue
        for card in cards:
            errs = validate_card(card, name)
            if errs:
                _problems.extend(errs)
                continue
            topic = card[0]
            if topic in seen:
                _problems.append(f"{name}:{topic}: konu kimliği {seen[topic]} modülünde de var")
                continue
            seen[topic] = name
            _cards.append(card)


def all_cards() -> List[Card]:
    """Geçerli tüm kartlar (modül sırasıyla)."""
    _load()
    return list(_cards)


def problems() -> List[str]:
    """Eksik/bozuk modüller ve biçim ihlalleri (boş liste = her şey yolunda)."""
    _load()
    return list(_problems)
