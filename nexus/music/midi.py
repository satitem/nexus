"""nexus/music/midi.py — Standart MIDI dosyası (tür 1) yazıcı; komalı perdeler perde bükme ile."""

from __future__ import annotations

import math
import struct
from typing import List, Optional, Sequence, Tuple

from .score import Note, Score, koma_to_hz
from .theory import Usul

PPQ = 480
PROGRAMS = {"ney": 77, "keman": 40, "ud": 24, "kanun": 107}   # GM: Shakuhachi, Violin, Nylon Gtr, Koto
DRUMS = {"D": 64, "T": 63, "K": 62}                           # Low Conga, Open Hi Conga, Mute Hi Conga


def _vlq(n: int) -> bytes:
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append(0x80 | (n & 0x7F))
        n >>= 7
    return bytes(reversed(out))


def _track(events: List[Tuple[int, int, bytes]]) -> bytes:
    """events: (mutlak tık, sıra, veri) -> MTrk."""
    events.sort(key=lambda e: (e[0], e[1]))
    body = bytearray()
    now = 0
    for t, _, data in events:
        body += _vlq(max(0, t - now)) + data
        now = t
    body += _vlq(0) + b"\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)


def midi_pitch(k: int) -> Tuple[int, int]:
    """53 koma perdesi -> (MIDI notası, perde bükme 0..16383; ±2 yarım ses aralığı)."""
    f = koma_to_hz(k)
    m = 69 + 12 * math.log2(f / 440.0)
    n = int(round(m))
    bend = 8192 + int(round((m - n) * 4096))
    return max(0, min(127, n)), max(0, min(16383, bend))


def _melody(notes: Sequence[Note], ch: int, program: int, octave: int, vel: int,
            lyrics: bool) -> List[Tuple[int, int, bytes]]:
    ev: List[Tuple[int, int, bytes]] = [(0, 0, bytes([0xC0 | ch, program]))]
    # perde bükme aralığını ±2 yarım ses yap (RPN 0)
    for cc, v in ((101, 0), (100, 0), (6, 2), (38, 0)):
        ev.append((0, 1, bytes([0xB0 | ch, cc, v])))
    t = 0
    for n in notes:
        ticks = int(round(float(n.dur) * 4 * PPQ))
        if not n.rest and ticks > 0:
            m, bend = midi_pitch(n.pitch)
            m = max(0, min(127, m + 12 * octave))
            ev.append((t, 2, bytes([0xE0 | ch, bend & 0x7F, bend >> 7])))
            if lyrics and n.syl:
                txt = n.syl.encode("utf-8")
                ev.append((t, 3, b"\xff\x05" + _vlq(len(txt)) + txt))
            ev.append((t, 4, bytes([0x90 | ch, m, vel])))
            ev.append((t + max(1, ticks - 8), 0, bytes([0x80 | ch, m, 0])))
        t += ticks
    return ev


def write_midi(path: str, score: Score, *, instrument: str = "ney", usul: Optional[Usul] = None,
               accompany: bool = True, title: str = "") -> None:
    tempo_us = int(60_000_000 / max(20, score.tempo))
    meta: List[Tuple[int, int, bytes]] = [(0, 0, b"\xff\x51\x03" + tempo_us.to_bytes(3, "big"))]
    if usul is not None:
        dd = {1: 0, 2: 1, 4: 2, 8: 3, 16: 4}.get(usul.den, 3)
        meta.append((0, 0, b"\xff\x58\x04" + bytes([usul.num, dd, 24, 8])))
    if title:
        tt = title.encode("utf-8")[:120]
        meta.append((0, 0, b"\xff\x03" + _vlq(len(tt)) + tt))
    tracks = [_track(meta + _melody(score.notes, 0, PROGRAMS.get(instrument, 77), 0, 96, True))]
    if accompany:
        acc = "ud" if instrument != "ud" else "kanun"
        tracks.append(_track(_melody(score.notes, 1, PROGRAMS[acc], -1 if acc == "ud" else 0, 70, False)))
    if usul is not None:
        ev: List[Tuple[int, int, bytes]] = []
        total = int(round(float(sum((n.dur for n in score.notes), 0)) * 4 * PPQ))
        bar = int(round(float(usul.bar) * 4 * PPQ))
        unit = int(round(float(usul.unit) * 4 * PPQ))
        t = 0
        while bar > 0 and t < total:
            for pos, k in usul.strokes:
                s = t + pos * unit
                ev.append((s, 1, bytes([0x99, DRUMS[k], 100 if k == "D" else 80])))
                ev.append((s + unit // 2, 0, bytes([0x89, DRUMS[k], 0])))
            t += bar
        tracks.append(_track(ev))
    head = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ)
    with open(path, "wb") as f:
        f.write(head + b"".join(tracks))
