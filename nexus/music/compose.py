"""nexus/music/compose.py — kural tabanlı şarkı bestecisi (sinir ağı yokken ya da başarısız olursa).

Şarkı formu: SAZ (giriş) · ZEMİN · NAKARAT · MEYAN · NAKARAT · SAZ (son). Her güfte dizesi
`bars_per_line` ölçüdür; dizelerin yarısı güçlüde, yarısı kararda biter. Ritim usulün vuruş
gruplarından, perdeler makam dizisinde adım ağırlıklı rastgele yürüyüşle seçilir.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional, Sequence, Tuple

from .lyrics import syllables
from .score import Note, Score
from .theory import MAKAMS, USULS, Makam, Usul

# grup uzunluğu (birim) -> olası bölünmeler (birim cinsinden; 0.5 = yarım birim)
_SPLITS = {
    1: ((1,), (0.5, 0.5)),
    2: ((2,), (1, 1), (1, 1), (0.5, 0.5, 1), (1.5, 0.5)),
    3: ((3,), (2, 1), (1, 2), (1, 1, 1), (1, 0.5, 0.5, 1)),
    4: ((4,), (2, 2), (1, 1, 2), (3, 1), (1, 1, 1, 1)),
}


def _split(g: int, rng: random.Random, dense: float) -> Tuple[float, ...]:
    opts = _SPLITS.get(g)
    if opts is None:                                   # büyük grup: 2'li parçalara böl
        parts: List[float] = []
        left = g
        while left > 0:
            k = 2 if left >= 2 else 1
            parts += list(_split(k, rng, dense))
            left -= k
        return tuple(parts)
    # dense: 0 = uzun notalar, 1 = sık notalar
    weights = [1.0 + dense * (len(o) - 1) * 1.5 if len(o) > 1 else 2.2 - dense * 1.6 for o in opts]
    return rng.choices(opts, weights=weights)[0]


def _rhythm(usul: Usul, bars: int, rng: random.Random, dense: float, end_long: bool = True) -> List[Fraction]:
    unit = usul.unit
    groups = usul.groups()
    durs: List[Fraction] = []
    for b in range(bars):
        last_bar = b == bars - 1
        for gi, g in enumerate(groups):
            if last_bar and end_long and gi >= len(groups) - 2:
                # dize sonu: son iki grup tek uzun nota
                rest = sum(groups[gi:])
                durs.append(unit * rest)
                break
            for part in _split(g, rng, dense):
                durs.append(unit * Fraction(part).limit_denominator(4))
    return durs


def _walk(scale: Sequence[int], start: int, target: int, n: int, lo: int, hi: int,
          rng: random.Random, up_bias: float = 0.0) -> List[int]:
    """Dizi dereceleri üzerinde hedefte biten adımsal yürüyüş; derece indeksleri döner."""
    lo, hi = max(0, lo), min(len(scale) - 1, hi)
    cur = max(lo, min(hi, start))
    out = []
    steps = (-3, -2, -1, 0, 1, 2, 3)
    base = (0.04, 0.12, 0.30, 0.10, 0.30, 0.10, 0.04)
    for i in range(n):
        remaining = n - 1 - i
        if remaining == 0:
            cur = target
        elif abs(target - cur) >= remaining:
            cur += 1 if target > cur else -1 if target < cur else 0
        else:
            w = [b * (1.0 + up_bias * s * 0.5) if s else b for s, b in zip(steps, base)]
            w = [max(0.01, x) for x in w]
            s = rng.choices(steps, weights=w)[0]
            if out and abs(s) >= 2 and len(out) >= 2 and abs(out[-1] - out[-2]) >= 2:
                s = -1 if s > 0 else 1                 # sıçramadan sonra ters yönde adım
            if s == 0 and len(out) >= 2 and out[-1] == out[-2]:
                s = rng.choice((-1, 1))                # aynı perde üçüncü kez çalınmasın
            nxt = cur + s
            if nxt > hi or nxt < lo:                   # sınırdan geri dön
                nxt = cur - s
            cur = max(lo, min(hi, nxt))
        out.append(cur)
    return out


def _phrase(makam: Makam, usul: Usul, scale: List[int], k0: int, bars: int, start: int, target: int,
            lo: int, hi: int, rng: random.Random, dense: float, up_bias: float) -> List[Note]:
    durs = _rhythm(usul, bars, rng, dense)
    idx = _walk(scale, start, target, len(durs), lo, hi, rng, up_bias)
    notes = [Note(scale[i], d) for i, d in zip(idx, durs)]
    # dize sonundaki uzun notadan nefes payı (dizeleri de ayırır)
    last = notes[-1]
    breath = usul.unit if last.dur >= usul.unit * 3 else usul.unit / 2
    if last.dur > breath:
        last.dur -= breath
        notes.append(Note(None, breath))
    return notes


def fit_lyrics(notes: List[Note], syls: Sequence[str]) -> None:
    """Heceleri dizenin notalarına yayar; hece fazlaysa uzun notaları ikiye böler."""
    syls = list(syls)
    if not syls:
        return
    sounding = [i for i, n in enumerate(notes) if not n.rest]
    guard = 0
    while len(sounding) < len(syls) and guard < 64:
        guard += 1
        j = max(sounding, key=lambda i: notes[i].dur)
        if notes[j].dur < Fraction(1, 16):
            break
        half = notes[j].dur / 2
        notes[j].dur = half
        notes.insert(j + 1, Note(notes[j].pitch, half))
        sounding = [i for i, n in enumerate(notes) if not n.rest]
    if len(sounding) < len(syls):                      # bölünemedi: artan heceler son notaya
        tail = "".join(s.rstrip("-") for s in syls[len(sounding) - 1:])
        syls = syls[:len(sounding) - 1] + [tail]
    S, N = len(syls), len(sounding)
    for k, s in enumerate(syls):
        pos = round(k * (N - 1) / (S - 1)) if S > 1 else 0
        notes[sounding[pos]].syl = s


def compose(makam_key: str, usul_key: str, *, tempo: int = 90, seed: int = 0,
            lyric_lines: Optional[Sequence[str]] = None, bars_per_line: int = 2) -> Score:
    makam = MAKAMS[makam_key]
    usul = USULS[usul_key]
    rng = random.Random(seed)
    below = 4
    scale = makam.scale(below=below, above=12)
    K = below                                          # karar
    G = below + makam.guclu                            # güçlü
    T = below + 7                                      # tiz karar
    bpl = max(1, min(4, int(bars_per_line)))
    lines = list(lyric_lines or [])
    up = 0.35 if makam.seyir == "cikici" else -0.35 if makam.seyir == "inici" else 0.0
    sc = Score(makam=makam.key, usul=usul.key, form="sarki", tempo=int(tempo))

    def section(label: str, plan: Sequence[Tuple[int, int, int, int, float]], dense: float,
                lyr: Sequence[str]) -> List[Note]:
        out: List[Note] = []
        for li, (start, target, lo, hi, bias) in enumerate(plan):
            ph = _phrase(makam, usul, scale, K, bpl, start, target, lo, hi, rng, dense, bias)
            if li < len(lyr) and lyr[li]:
                fit_lyrics(ph, syllables(lyr[li]))
            out += ph
        if out:
            out[0].label = label
        return out

    start_zemin = K if makam.seyir != "inici" else G
    zemin_plan = [(start_zemin, G, K - 2, G + 2, up), (G, K, K - 2, G + 2, -0.2)]
    nakarat_plan = [(K + 1, G + 1, K - 1, G + 3, 0.3), (G + 1, K, K - 1, G + 3, -0.3)]
    meyan_plan = [(G, T, G - 1, T + 2, 0.5), (T, G, G - 2, T + 2, -0.4)]
    giris = section("SAZ", [(K, G, K - 1, G + 3, 0.2)], 0.7, [])
    sc.notes += giris
    if lines and len(lines) < 6:                       # kısa güfte: dizeler sırayla tekrar edilir
        lines = (lines * 6)[:6]
    lines = lines[:12]
    verses = [lines[i:i + 2] for i in range(0, len(lines), 2)]

    def ly(i: int) -> List[str]:
        return verses[i] if 0 <= i < len(verses) else []

    sc.notes += section("ZEMİN", zemin_plan, 0.45, ly(0))
    nak = section("NAKARAT", nakarat_plan, 0.5, ly(1))
    sc.notes += nak
    for i in range(2, len(verses) - 1):                # uzun güfte: ek zemin kıtaları
        sc.notes += section("ZEMİN", zemin_plan, 0.45, ly(i))
    sc.notes += section("MEYAN", meyan_plan, 0.5, ly(max(2, len(verses) - 1)))
    rep = [Note(n.pitch, n.dur, n.syl, n.label) for n in nak]   # nakarat aynen tekrar
    sc.notes += rep
    son = _phrase(makam, usul, scale, K, 1, G, K, K - 1, G + 1, rng, 0.3, -0.3)
    son[0].label = "SAZ"
    sc.notes += son
    return sc
