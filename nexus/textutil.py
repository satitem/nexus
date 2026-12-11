"""nexus/textutil.py — metin normalleştirme yardımcıları (tüm alt sistemler ortak kullanır).

Hiçbir nexus modülünü import etmez; döngüsel bağımlılık oluşturmaz.
"""

from __future__ import annotations

import re
from typing import List

_PUNCT = ".,;:!?()[]{}\"'`“”‘’…—–-"
_TR_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def tr_lower(s: str) -> str:
    """Türkçe'ye duyarlı küçültme: I -> ı, İ -> i."""
    return s.replace("I", "ı").replace("İ", "i").lower()


def norm(s: str) -> str:
    """Türkçe harfleri koruyarak küçültür, noktalamayı boşluğa çevirir.

    `+` ve `#` korunur (c++, c#, f#)."""
    s = tr_lower(s or "")
    for ch in _PUNCT:
        s = s.replace(ch, " ")
    return re.sub(r"\s+", " ", s).strip()


def fold(s: str) -> str:
    """Eşleştirme için ASCII'ye indirger: 'Teşekkürler!' -> 'tesekkurler'."""
    return norm(s).translate(_TR_FOLD)


def tokens(s: str) -> List[str]:
    """fold() sonrası boşlukla ayrılmış parçalar."""
    return [t for t in fold(s).split() if t]


def fold_word(s: str) -> str:
    """Tek kelimeyi noktalama temizlemeden ASCII'ye indirger: 'Küp' -> 'kup'."""
    return tr_lower(s or "").translate(_TR_FOLD)
