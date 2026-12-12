"""nexus/music/theory.py — makamlar ve usuller (Arel-Ezgi-Uzdilek 53 koma sistemi, el ile yazıldı).

Perdeler SymbTr'nin "Koma53" ölçeğindedir: Do4 = 265, Re4 = 274, Mi4 = 283, Fa4 = 287, Sol4 = 296,
La4 = 305, Si4 = 314, Do5 = 318 ... (bir oktav 53 koma; tam ses 9, bakiye 4, küçük mücenneb 5,
büyük mücenneb 8, artık ikili 12 koma).

Dizi tanımları makamın temel dizisini (karar perdesinden bir oktav) verir; seyir, güçlü ve karar
kural tabanlı besteci (compose.py) için yeterli bir sadeleştirmedir.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import re
from typing import Dict, List, Optional, Sequence, Tuple

from ..textutil import fold

# perde adları (Batı yazımı) -> 53 koma
SOL4, LA4, SI4_SEGAH, DO5, RE5 = 296, 305, 313, 318, 327


@dataclass(frozen=True)
class Makam:
    key: str                    # SymbTr dosya adındaki biçim (ascii)
    name: str                   # Türkçe ad
    karar: int                  # durak perdesi
    steps: Tuple[int, ...]      # karardan başlayıp oktavı tamamlayan aralıklar (koma; toplamı 53)
    guclu: int                  # güçlünün dizideki derecesi (0 = karar)
    seyir: str                  # "cikici" | "inici" | "inici-cikici"
    mood: str                   # kısa tanım
    aliases: Tuple[str, ...] = ()

    def scale(self, below: int = 4, above: int = 11) -> List[int]:
        """Kararın `below` derece altından `above` derece üstüne perde listesi."""
        n = len(self.steps)
        out = [self.karar]
        p = self.karar
        for i in range(above):
            p += self.steps[i % n]
            out.append(p)
        p = self.karar
        low = []
        for i in range(below):
            p -= self.steps[(n - 1 - i) % n]
            low.append(p)
        return list(reversed(low)) + out


MAKAMS: Dict[str, Makam] = {m.key: m for m in (
    Makam("rast", "Rast", SOL4, (9, 8, 5, 9, 9, 8, 5), 4, "cikici", "ağırbaşlı, ferah",
          ("rast",)),
    Makam("ussak", "Uşşak", LA4, (8, 5, 9, 9, 4, 9, 9), 3, "cikici", "içli, sevgi dolu",
          ("ussak", "usak")),
    Makam("huseyni", "Hüseyni", LA4, (8, 5, 9, 9, 8, 5, 9), 4, "inici-cikici", "coşkulu, bozkır havası",
          ("huseyni", "muhayyer")),
    Makam("hicaz", "Hicaz", LA4, (5, 12, 5, 9, 8, 5, 9), 3, "cikici", "hasretli, dokunaklı",
          ("hicaz",)),
    Makam("nihavent", "Nihavend", SOL4, (9, 4, 9, 9, 4, 9, 9), 4, "inici-cikici", "hüzünlü, romantik",
          ("nihavent", "nihavend", "nihavent")),
    Makam("kurdilihicazkar", "Kürdilihicazkâr", SOL4, (4, 9, 9, 9, 4, 9, 9), 3, "inici", "yumuşak, hüzünlü",
          ("kurdilihicazkar", "kurdi", "kurdili hicazkar")),
    Makam("saba", "Saba", LA4, (8, 5, 5, 12, 5, 9, 9), 2, "cikici", "derin hüzünlü",
          ("saba",)),
    Makam("huzzam", "Hüzzam", SI4_SEGAH, (5, 9, 5, 12, 5, 9, 8), 2, "inici-cikici", "yaslı, ağır",
          ("huzzam",)),
    Makam("segah", "Segâh", SI4_SEGAH, (5, 9, 8, 5, 9, 9, 8), 2, "cikici", "mistik, sakin",
          ("segah",)),
    Makam("hicazkar", "Hicazkâr", SOL4, (5, 12, 5, 9, 5, 12, 5), 3, "inici", "görkemli, hicazlı",
          ("hicazkar",)),
    Makam("mahur", "Mahur", SOL4, (9, 9, 4, 9, 9, 9, 4), 4, "inici", "neşeli, parlak",
          ("mahur",)),
    Makam("buselik", "Bûselik", LA4, (9, 4, 9, 9, 4, 9, 9), 4, "cikici", "sade, olgun",
          ("buselik",)),
    Makam("karcigar", "Karcığar", LA4, (8, 5, 9, 5, 12, 5, 9), 3, "inici-cikici", "türkü tadında, oyunlu",
          ("karcigar",)),
)}

# ruh hâli kelimesi -> makam
MOOD_MAKAM: Sequence[Tuple[Tuple[str, ...], str]] = (
    (("huzun", "huzunlu", "aglat", "yas", "agit", "dertli"), "huzzam"),
    (("ayrilik", "hasret", "ozlem", "gurbet", "ozledim"), "hicaz"),
    (("ask", "sevda", "sevgili", "yar", "gonul"), "ussak"),
    (("nese", "neseli", "mutlu", "sevinc", "bayram", "dugun", "eglence"), "mahur"),
    (("romantik", "gece", "yagmur", "sonbahar"), "nihavent"),
    (("huzur", "sakin", "dua", "tasavvuf", "manevi"), "segah"),
    (("oyun", "kocek", "oynak", "dans", "halay"), "karcigar"),
    (("gurur", "gorkem", "marsi", "mars"), "rast"),
)

DEFAULT_MAKAMS = ("hicaz", "ussak", "nihavent", "rast", "kurdilihicazkar", "huzzam")


@dataclass(frozen=True)
class Usul:
    key: str
    name: str
    num: int                    # ölçü: num / den
    den: int
    strokes: Tuple[Tuple[int, str], ...]   # (birim konumu, "D" düm | "T" tek | "K" ke)
    aliases: Tuple[str, ...] = ()

    @property
    def bar(self) -> Fraction:
        return Fraction(self.num, self.den)

    @property
    def unit(self) -> Fraction:
        return Fraction(1, self.den)

    def groups(self) -> List[int]:
        """Vuruşlar arası birim grupları (ör. aksak 9/8 -> [2, 2, 2, 3])."""
        pos = [p for p, _ in self.strokes] + [self.num]
        g = [b - a for a, b in zip(pos, pos[1:]) if b > a]
        return g or [self.num]


USULS: Dict[str, Usul] = {u.key: u for u in (
    Usul("nimsofyan", "Nim Sofyan", 2, 4, ((0, "D"), (1, "T")), ("nim sofyan", "nimsofyan")),
    Usul("sofyan", "Sofyan", 4, 4, ((0, "D"), (2, "T"), (3, "K")), ("sofyan",)),
    Usul("semai", "Semâi", 3, 4, ((0, "D"), (1, "T"), (2, "T")), ("semai",)),
    Usul("yuruksemai", "Yürük Semâi", 6, 8, ((0, "D"), (2, "T"), (3, "D"), (4, "T"), (5, "T")),
         ("yuruk semai", "yuruksemai")),
    Usul("turkaksagi", "Türk Aksağı", 5, 8, ((0, "D"), (2, "T"), (3, "K")), ("turk aksagi", "turkaksagi")),
    Usul("aksak", "Aksak", 9, 8, ((0, "D"), (2, "T"), (4, "D"), (6, "T"), (7, "K")), ("aksak",)),
    Usul("agiraksak", "Ağır Aksak", 9, 4, ((0, "D"), (2, "T"), (4, "D"), (6, "T"), (7, "K")),
         ("agir aksak", "agiraksak")),
    Usul("devrihindi", "Devr-i Hindî", 7, 8, ((0, "D"), (3, "T"), (5, "T")), ("devri hindi", "devrihindi")),
    Usul("curcuna", "Curcuna", 10, 8, ((0, "D"), (3, "T"), (5, "D"), (7, "T"), (8, "K")), ("curcuna",)),
    Usul("duyek", "Düyek", 8, 8, ((0, "D"), (2, "T"), (3, "K"), (4, "D"), (6, "T")), ("duyek",)),
    Usul("musemmen", "Müsemmen", 8, 8, ((0, "D"), (3, "T"), (6, "D")), ("musemmen",)),
    Usul("aksaksemai", "Aksak Semâi", 10, 8, ((0, "D"), (3, "T"), (5, "D"), (6, "D"), (7, "T")),
         ("aksak semai", "aksaksemai")),
)}

DEFAULT_USULS = ("aksak", "sofyan", "duyek", "curcuna", "semai", "devrihindi")


_SUFFIX = r"(?:da|de|ta|te|dan|den|tan|ten|nda|nde|ndan|nden|in|un|i|u|ca|ce|dir)?"


def _find(table: Dict, text: str) -> Optional[str]:
    """Metinde geçen en uzun makam/usul adı ("hicazda", "aksak usulünde", "kürdilihicazkâr")."""
    f = fold(text)
    best, best_len = None, 0
    for key, item in table.items():
        for al in {key, *item.aliases}:
            for cand in {al, al.replace(" ", "")}:
                if len(cand) > best_len and re.search(r"\b" + re.escape(cand) + _SUFFIX + r"\b", f):
                    best, best_len = key, len(cand)
    return best


def find_makam(text: str) -> Optional[str]:
    return _find(MAKAMS, text)


def find_usul(text: str) -> Optional[str]:
    return _find(USULS, text)


def makam_for_mood(text: str) -> Optional[str]:
    words = set(fold(text).split())
    for keys, mk in MOOD_MAKAM:
        if any(w.startswith(k) for w in words for k in keys):
            return mk
    return None


def makam_by_key(key: str) -> Optional[Makam]:
    """SymbTr anahtarı ya da takma addan makam (bilinmeyen makam için None)."""
    k = fold(key or "").replace(" ", "")
    if k in MAKAMS:
        return MAKAMS[k]
    for m in MAKAMS.values():
        if k in (a.replace(" ", "") for a in m.aliases):
            return m
    return None


def usul_by_key(key: str) -> Optional[Usul]:
    k = fold(key or "").replace(" ", "")
    if k in USULS:
        return USULS[k]
    for u in USULS.values():
        if k in (a.replace(" ", "") for a in u.aliases):
            return u
    return None
