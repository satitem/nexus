"""nexus/music/score.py — nexus-musix nota metni biçimi (eğitim verisi ve ağ çıktısı aynı biçimdir).

Bir eser şöyle yazılır (her satır bir nota; 53 koma perdesi + süre + isteğe bağlı hece):

    ♪ makam:hicaz form:sarki usul:aksak tempo:76
    # ZEMİN
    r 8
    327 8 Bir
    322 16 ha-
    318 16 ber
    ...

  * perde: 53 eşit koma bölümüyle mutlak perde (SymbTr "Koma53"; La4 = 305, Re5 = 327) ya da `r` (sus)
  * süre : tam notanın kesri; pay 1 ise yalnızca payda ("8" = sekizlik, "3/16" = noktalı sekizlik)
  * hece : güfte hecesi; kelime sürüyorsa sonunda "-", "_" ulama (kelimeler birleşerek okunur)
  * `# ETİKET` satırı bölüm adıdır (ZEMİN, NAKARAT, MEYAN, SAZ, ARANAĞME ...)

Bu modül yalnızca standart kitaplık kullanır.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, Iterable, List, Optional

HEAD = "♪"
LA4 = 305                  # 53 koma ölçeğinde La4 (440 Hz kabul edilir)
KOMA = 53                  # oktavdaki koma sayısı
MIN_DUR = Fraction(1, 64)
MAX_DUR = Fraction(4, 1)


@dataclass
class Note:
    pitch: Optional[int]                    # 53 koma perdesi; None = sus
    dur: Fraction                           # tam notanın kesri
    syl: str = ""                           # hece ("ha-", "ber", "ler_")
    label: str = ""                         # bu notayla başlayan bölümün adı

    @property
    def rest(self) -> bool:
        return self.pitch is None


@dataclass
class Score:
    makam: str = ""
    usul: str = ""
    form: str = ""
    tempo: int = 72                         # dörtlük/dk
    notes: List[Note] = field(default_factory=list)
    meta: Dict[str, str] = field(default_factory=dict)

    def seconds(self) -> float:
        return sum(float(n.dur) for n in self.notes) * 4 * 60.0 / max(20, self.tempo)

    def sung(self) -> List[Note]:
        return [n for n in self.notes if n.syl and not n.rest]

    def lyrics_lines(self) -> List[str]:
        """Heceleri satırlara toplar (bölüm etiketlerinde ve suslarda satır kırılır)."""
        lines: List[str] = []
        cur = ""
        for n in self.notes:
            if (n.label or n.rest) and cur.strip():
                lines.append(cur.strip())
                cur = ""
            if n.syl and not n.rest:
                cur += syl_text(n.syl)
        if cur.strip():
            lines.append(cur.strip())
        return lines


def syl_text(syl: str) -> str:
    """Heceyi metne çevirir: "ha-" -> "ha", "ber" -> "ber ", "ler_" -> "ler "."""
    if syl.endswith("-"):
        return syl[:-1]
    if syl.endswith("_"):
        return syl[:-1] + " "
    return syl + " "


def fmt_dur(d: Fraction) -> str:
    return str(d.denominator) if d.numerator == 1 else "%d/%d" % (d.numerator, d.denominator)


def parse_dur(s: str) -> Optional[Fraction]:
    try:
        if "/" in s:
            a, b = s.split("/", 1)
            d = Fraction(int(a), int(b))
        else:
            d = Fraction(1, int(s))
    except (ValueError, ZeroDivisionError):
        return None
    return d if MIN_DUR <= d <= MAX_DUR else None


def header(makam: str, usul: str = "", form: str = "sarki", tempo: Optional[int] = None) -> str:
    parts = [HEAD, "makam:" + makam]
    if form:
        parts.append("form:" + form)
    if usul:
        parts.append("usul:" + usul)
    if tempo:
        parts.append("tempo:%d" % int(tempo))
    return " ".join(parts)


def encode(score: Score) -> str:
    out = [header(score.makam, score.usul, score.form, score.tempo)]
    for n in score.notes:
        if n.label:
            out.append("# " + n.label)
        line = ("r" if n.rest else str(int(n.pitch))) + " " + fmt_dur(n.dur)
        if n.syl and not n.rest:
            line += " " + n.syl
        out.append(line)
    return "\n".join(out) + "\n"


# hece harfle başlamalı: bozuk ağ çıktısındaki "340 8 8" gibi satırlar atlanır
_NOTE_RX = re.compile(r"^(r|\d{3}) (\d{1,2}(?:/\d{1,2})?)(?: ([^\W\d_][^\s]*))?$")


def parse(text: str, limit: int = 4000) -> Score:
    """Nota metnini okur; bozuk satırları atlar (ağ çıktısı da güvenle okunur)."""
    sc = Score()
    label = ""
    seen_head = False
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(HEAD):
            if seen_head and sc.notes:
                break                        # ikinci eser başladı
            seen_head = True
            for tok in line[len(HEAD):].split():
                k, _, v = tok.partition(":")
                if not v:
                    continue
                if k == "tempo":
                    try:
                        sc.tempo = max(20, min(300, int(v)))
                    except ValueError:
                        pass
                elif k in ("makam", "usul", "form"):
                    setattr(sc, k, v)
                else:
                    sc.meta[k] = v
            continue
        if line.startswith("#"):
            label = line.lstrip("#").strip()[:24]
            continue
        m = _NOTE_RX.match(line)
        if not m:
            continue
        d = parse_dur(m.group(2))
        if d is None:
            continue
        pitch = None if m.group(1) == "r" else int(m.group(1))
        if pitch is not None and not (150 <= pitch <= 500):
            continue
        sc.notes.append(Note(pitch, d, m.group(3) or "", label))
        label = ""
        if len(sc.notes) >= limit:
            break
    return sc


def koma_to_hz(k: float, la4_hz: float = 440.0) -> float:
    return la4_hz * 2.0 ** ((k - LA4) / float(KOMA))


def total(notes: Iterable[Note]) -> Fraction:
    s = Fraction(0)
    for n in notes:
        s += n.dur
    return s
