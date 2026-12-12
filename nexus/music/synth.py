"""nexus/music/synth.py — saf Python ses sentezi (hazır örnek/ses bankası yok).

  * ney, keman : dalga tablosu (harmonikler) + vibrato + nefes gürültüsü
  * ud, kanun  : Karplus-Strong telli çalgı (kesirli gecikmeyle 53 koma hassasiyeti)
  * def        : usul vuruşları — düm (alçak), tek (tiz), ke (hafif tiz)

Çıktı 16 bit mono WAV. Varsayılan örnekleme 22050 Hz (bir dakikalık şarkı birkaç saniyede üretilir).
"""

from __future__ import annotations

import math
import random
import wave
from array import array
from fractions import Fraction
from typing import Callable, List, Optional, Sequence, Tuple

from .score import Note, Score, koma_to_hz
from .theory import Usul

SR = 22050
TABLE = 2048
INSTRUMENTS = ("ney", "ud", "kanun", "keman")
_noise_rng = random.Random(1234)
NOISE = [_noise_rng.uniform(-1.0, 1.0) for _ in range(8192)]


def _table(harmonics: Sequence[float]) -> List[float]:
    t = [0.0] * TABLE
    for h, a in enumerate(harmonics, start=1):
        if a:
            for i in range(TABLE):
                t[i] += a * math.sin(2 * math.pi * h * i / TABLE)
    peak = max(abs(x) for x in t) or 1.0
    return [x / peak for x in t]


_TABLES = {
    "ney": _table((1.0, 0.28, 0.12, 0.05, 0.02)),
    "keman": _table((1.0, 0.6, 0.45, 0.35, 0.25, 0.18, 0.12, 0.08, 0.05)),
}


def note_times(notes: Sequence[Note], tempo: int) -> List[Tuple[float, float]]:
    """Her nota için (başlangıç, süre) saniye."""
    q = 60.0 / max(20, tempo)
    t = 0.0
    out = []
    for n in notes:
        d = float(n.dur) * 4 * q
        out.append((t, d))
        t += d
    return out


def _wavetable_voice(buf: array, notes: Sequence[Note], times, kind: str, gain: float,
                     octave: int = 0, sr: int = SR, la4: float = 440.0) -> None:
    tab = _TABLES[kind]
    mask = TABLE - 1
    breath = 0.10 if kind == "ney" else 0.02
    att = int(sr * (0.07 if kind == "ney" else 0.04))
    rel = int(sr * 0.06)
    phase = 0.0
    lp = 0.0
    nidx = 0
    N = len(buf)
    for n, (t0, d) in zip(notes, times):
        if n.rest:
            continue
        f = koma_to_hz(n.pitch, la4) * (2.0 ** octave)
        start = int(t0 * sr)
        length = min(int(d * sr), N - start)
        if length <= 0:
            continue
        inc = f * TABLE / sr
        a_ = max(1, min(att, length // 3))
        r_ = max(1, min(rel, length // 3))
        vib_on = int(sr * 0.25)
        for i in range(length):
            if i > vib_on and (i & 31) == 0:
                vib = 1.0 + 0.0045 * math.sin(2 * math.pi * 5.2 * i / sr)
            elif i <= vib_on:
                vib = 1.0
            phase += inc * vib
            env = (i / a_ if i < a_ else 1.0) * ((length - i) / r_ if length - i < r_ else 1.0)
            nidx = (nidx + 1) & 8191
            lp += 0.08 * (NOISE[nidx] - lp)
            buf[start + i] += gain * env * (tab[int(phase) & mask] + breath * lp * 6.0)


def _pluck_voice(buf: array, notes: Sequence[Note], times, kind: str, gain: float,
                 octave: int = 0, sr: int = SR, la4: float = 440.0) -> None:
    decay = 0.9965 if kind == "ud" else 0.9985
    bright = 0.5 if kind == "ud" else 0.62           # alçak geçiren karışımı (kanun daha parlak)
    N = len(buf)
    seed = 0
    for n, (t0, d) in zip(notes, times):
        if n.rest:
            continue
        f = koma_to_hz(n.pitch, la4) * (2.0 ** octave)
        start = int(t0 * sr)
        ring = d + (0.25 if kind == "kanun" else 0.12)
        length = min(int(ring * sr), N - start)
        if length <= 0 or f <= 20:
            continue
        period = sr / f
        # döngü gecikmesi = L (hat) - (1 - bright) (iki dokunuşlu süzgeç) + frac (tüm geçiren) = period
        lag = 1.0 - bright
        L = max(2, int(period + lag - 0.1))
        frac = period + lag - L                        # 0.1 .. 1.1: birinci derece tüm geçiren ile kesirli gecikme
        C = (1.0 - frac) / (1.0 + frac)
        seed = (seed + 977) & 8191
        line = [NOISE[(seed + k) & 8191] for k in range(L)]
        idx = 0
        ap_x = ap_y = 0.0
        damp_start = int(d * sr)
        for i in range(length):
            x = line[idx]
            nxt = line[idx + 1 if idx + 1 < L else 0]
            v = decay * (bright * x + (1.0 - bright) * nxt)
            y = C * v + ap_x - C * ap_y               # kesirli gecikme
            ap_x, ap_y = v, y
            line[idx] = y
            idx = idx + 1 if idx + 1 < L else 0
            env = 1.0 if i < damp_start else max(0.0, 1.0 - (i - damp_start) / (0.12 * sr))
            buf[start + i] += gain * env * x


def _drum(kind: str, sr: int = SR) -> List[float]:
    if kind == "D":                                   # düm: inen alçak ton + tık
        n = int(sr * 0.35)
        out, ph = [], 0.0
        for i in range(n):
            t = i / sr
            f = 55 + 70 * math.exp(-t * 18)
            ph += 2 * math.pi * f / sr
            out.append(math.sin(ph) * math.exp(-t * 9) + 0.25 * NOISE[i & 8191] * math.exp(-t * 120))
        return out
    n = int(sr * (0.14 if kind == "T" else 0.09))     # tek / ke: tiz şaplak
    out, ph, lp1, lp2 = [], 0.0, 0.0, 0.0
    amp = 0.8 if kind == "T" else 0.45
    for i in range(n):
        t = i / sr
        x = NOISE[(i * 7) & 8191]
        lp1 += 0.45 * (x - lp1)
        lp2 += 0.08 * (x - lp2)
        ph += 2 * math.pi * 420 / sr
        out.append(amp * ((lp1 - lp2) * 1.6 + 0.35 * math.sin(ph)) * math.exp(-t * 32))
    return out


def _percussion(buf: array, usul: Usul, tempo: int, seconds: float, gain: float, sr: int = SR) -> None:
    hits = {k: _drum(k, sr) for k in ("D", "T", "K")}
    q = 60.0 / max(20, tempo)
    unit_s = float(usul.unit) * 4 * q
    bar_s = float(usul.bar) * 4 * q
    N = len(buf)
    t_bar = 0.0
    while t_bar < seconds - 0.05:
        for pos, k in usul.strokes:
            s = int((t_bar + pos * unit_s) * sr)
            h = hits[k]
            for i in range(min(len(h), N - s)):
                buf[s + i] += gain * h[i]
        t_bar += bar_s


def _reverb(buf: array, sr: int = SR) -> None:
    for delay, fb in ((int(sr * 0.071), 0.28), (int(sr * 0.0859), 0.22)):
        for i in range(delay, len(buf)):
            buf[i] += fb * buf[i - delay]


def render(score: Score, *, instrument: str = "ney", usul: Optional[Usul] = None, accompany: bool = True,
           sr: int = SR, la4: float = 440.0, progress: Optional[Callable[[int, int], None]] = None) -> array:
    """Notaları sese çevirir: 16 bit örnek dizisi (array('h'))."""
    notes = score.notes
    times = note_times(notes, score.tempo)
    seconds = (times[-1][0] + times[-1][1]) if times else 0.0
    N = int((seconds + 0.6) * sr)
    buf = array("f", bytes(4 * N))                    # 32 bit kayan nokta: bellek yarıya iner
    steps = 4
    instrument = instrument if instrument in INSTRUMENTS else "ney"
    lead = _wavetable_voice if instrument in _TABLES else _pluck_voice
    lead(buf, notes, times, instrument, 0.55, 0, sr, la4)
    if progress:
        progress(1, steps)
    if accompany:                                     # heterofoni: ud bir oktav pestten eşlik eder
        acc = "ud" if instrument != "ud" else "kanun"
        _pluck_voice(buf, notes, times, acc, 0.32 if acc == "ud" else 0.22, -1 if acc == "ud" else 0, sr, la4)
    if progress:
        progress(2, steps)
    if usul is not None:
        _percussion(buf, usul, score.tempo, seconds, 0.38, sr)
    _reverb(buf, sr)
    if progress:
        progress(3, steps)
    peak = max(1e-9, max(buf), -min(buf))
    k = 0.89 * 32767 / peak
    out = array("h", (int(x * k) for x in buf))
    if progress:
        progress(4, steps)
    return out


def write_wav(path: str, samples: array, sr: int = SR) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        data = samples
        if data.itemsize != 2:
            data = array("h", data)
        import sys
        if sys.byteorder == "big":
            data = array("h", data)
            data.byteswap()
        w.writeframes(data.tobytes())


def bar_count(score: Score, usul: Usul) -> float:
    total = sum((n.dur for n in score.notes), Fraction(0))
    return float(total / usul.bar) if usul.bar else 0.0
