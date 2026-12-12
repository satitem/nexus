"""nexus/music/lyrics.py — Türkçe heceleme ve nexus'un kendi kısa güfte dizeleri."""

from __future__ import annotations

import random
import re
from typing import List, Sequence

from ..textutil import fold

VOWELS = set("aeıioöuüâîûAEIİOÖUÜÂÎÛ")


def syllabify_word(word: str) -> List[str]:
    """Türkçe kelimeyi hecelere böler: "gönlümüze" -> ["gön", "lü", "mü", "ze"].

    Kural: iki ünlü arasında tek ünsüz varsa sonraki heceye geçer; birden çoksa yalnızca
    sonuncusu geçer; ünlü yan yana ise aralarından bölünür.
    """
    vpos = [i for i, c in enumerate(word) if c in VOWELS]
    if len(vpos) <= 1:
        return [word] if word else []
    cuts = []
    for a, b in zip(vpos, vpos[1:]):
        cons = b - a - 1
        cuts.append(b if cons == 0 else b - 1)
    out, prev = [], 0
    for c in cuts:
        out.append(word[prev:c])
        prev = c
    out.append(word[prev:])
    return [s for s in out if s]


def syllables(line: str) -> List[str]:
    """Dizeyi nota hecelerine çevirir; kelime sürüyorsa hecenin sonunda "-" olur."""
    out: List[str] = []
    for word in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", line or ""):
        parts = syllabify_word(word)
        out += [p + "-" for p in parts[:-1]] + parts[-1:]
    return out


def split_lines(text: str) -> List[str]:
    """Kullanıcının güftesini dizelere ayırır (satır, "/" ya da noktalama ile)."""
    text = (text or "").strip()
    if not text:
        return []
    parts = re.split(r"\s*(?:\n|/|\||;)\s*", text)
    if len(parts) == 1:
        parts = re.split(r"(?<=[,.!?])\s+", text)
    lines = [p.strip(" ,.;") for p in parts if p.strip(" ,.;")]
    out: List[str] = []
    for ln in lines:                        # çok uzun dizeyi ikiye böl
        words = ln.split()
        if len(syllables(ln)) > 16 and len(words) > 3:
            h = len(words) // 2
            out += [" ".join(words[:h]), " ".join(words[h:])]
        else:
            out.append(ln)
    return out


# nexus'un kendi yazdığı sekizli hece ölçüsünde kısa dizeler (konuya göre)
BANK = {
    "ask": ("Gönlüm sana düştü yine", "Gözlerinde kayboldum ben", "Bir tebessüm yeter bana",
            "Sevdan ile yanar canım", "Yollarına gül döşedim", "Ay doğunca sen gelirsin"),
    "hasret": ("Uzaklarda kaldı yârim", "Hasretinle geçti yıllar", "Bir mektup yaz bana bari",
               "Rüzgâr eser adın söyler", "Gurbet eli soğuk ıssız", "Dönüp gelsen bir gün yine"),
    "deniz": ("Martılar uçar sahilde", "Dalgalar vurur kıyıya", "Gece indi sessiz şehre",
              "Yıldızlar yanar denizde", "Mehtap düşer ince ince", "Sabaha dek uyumadım"),
    "nese": ("Bahar geldi dallar çiçek", "Güneş doğdu gönlümüze", "Çalın sazı gelsin dostlar",
             "Bugün bayram bugün düğün", "Kuşlar öter bağ içinde", "Neşe dolsun her bir yana"),
}
THEME_WORDS = (
    (("ayrilik", "hasret", "ozlem", "gurbet", "huzun", "yas", "agit", "dert"), "hasret"),
    (("deniz", "gece", "ay", "mehtap", "sahil", "yildiz", "dalga", "istanbul", "bogaz"), "deniz"),
    (("nese", "mutlu", "bahar", "bayram", "dugun", "eglence", "oyun", "dans", "sevinc"), "nese"),
    (("ask", "sevda", "sevgili", "yar", "gonul", "kalp"), "ask"),
)


def theme_for(text: str) -> str:
    words = fold(text or "").split()
    for keys, theme in THEME_WORDS:
        if any(w.startswith(k) for w in words for k in keys):
            return theme
    return ""


def bank_lines(theme: str, n: int, seed: int) -> List[str]:
    rng = random.Random(seed)
    themes: Sequence[str] = [theme] if theme in BANK else sorted(BANK)
    pool = list(BANK[themes[rng.randrange(len(themes))]])
    rng.shuffle(pool)
    out = []
    while len(out) < n:
        out += pool
    return out[:n]
