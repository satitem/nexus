"""nexus/neural/bpe.py — bayt düzeyinde BPE (kelime parçası) kodlayıcısı; yalnızca standart kütüphane.

nexus-code ağı karakter yerine kelime parçalarıyla çalışır: aynı bağlama ~3-4 kat daha çok kod sığar
ve ağ "def", "return", "\\n    " gibi sık parçaları tek adımda yazar. Birleştirme (merge) listesi
eğitim verisinden çıkarılır (tools/kod_veri.py) ve ağırlık dosyasının yapılandırmasında durur;
eğitim verisini kodlayan da, nexus'ta istemi kodlayan da bu dosyadaki aynı kodlayıcıdır.

Kimlikler: 0 = dolgu, 1 = belge sonu (EOS), 2..257 = baytlar, 258.. = birleştirmeler (sırayla).
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, Iterable, List, Sequence, Tuple

PAD, EOS, BYTE0 = 0, 1, 2
FIRST_MERGE = BYTE0 + 256

# Ön parçalama: tanımlayıcılar (alt çizgi dahil, önünde tek boşlukla), en çok 3 haneli sayılar,
# noktalama dizileri, satır sonu + girinti, boşluk dizileri. Parçalar birleştirmeyi asla aşmaz.
PRETOKEN = re.compile(r"[ ]?[^\W\d]+|[ ]?\d{1,3}|[ ]?[^\s\w]+|\r?\n[ \t]*|[ \t]+(?!\S)|[ \t]+|\s")


def pretokenize(text: str) -> List[str]:
    return PRETOKEN.findall(text)


class BPE:
    """Birleştirme listesinden kodlayıcı/çözücü."""

    def __init__(self, merges: Sequence[Sequence[int]]) -> None:
        self.merges: List[Tuple[int, int]] = [(int(a), int(b)) for a, b in merges]
        self.ranks: Dict[Tuple[int, int], int] = {}
        for i, pair in enumerate(self.merges):
            self.ranks.setdefault(pair, i)
        self.vocab_size = FIRST_MERGE + len(self.merges)
        table: List[bytes] = [b""] * self.vocab_size
        for i in range(256):
            table[BYTE0 + i] = bytes([i])
        for i, (a, b) in enumerate(self.merges):
            table[FIRST_MERGE + i] = table[a] + table[b]
        self.table = table
        self._cache: Dict[str, Tuple[int, ...]] = {}

    def _piece(self, piece: str) -> Tuple[int, ...]:
        hit = self._cache.get(piece)
        if hit is not None:
            return hit
        ids = [BYTE0 + b for b in piece.encode("utf-8")]
        ranks = self.ranks
        while len(ids) > 1:
            best, bi = None, -1
            for i in range(len(ids) - 1):
                r = ranks.get((ids[i], ids[i + 1]))
                if r is not None and (best is None or r < best):
                    best, bi = r, i
            if best is None:
                break
            a, b, new = ids[bi], ids[bi + 1], FIRST_MERGE + best
            out: List[int] = []
            i = 0
            n = len(ids)
            while i < n:
                if i < n - 1 and ids[i] == a and ids[i + 1] == b:
                    out.append(new)
                    i += 2
                else:
                    out.append(ids[i])
                    i += 1
            ids = out
        res = tuple(ids)
        if len(self._cache) < 500_000:
            self._cache[piece] = res
        return res

    def encode(self, text: str) -> List[int]:
        out: List[int] = []
        for piece in PRETOKEN.findall(text):
            out.extend(self._piece(piece))
        return out

    def decode_bytes(self, ids: Iterable[int]) -> bytes:
        t = self.table
        n = len(t)
        return b"".join(t[i] for i in ids if 0 <= i < n)

    def decode(self, ids: Iterable[int]) -> str:
        return self.decode_bytes(ids).decode("utf-8", errors="replace")


# ------------------------------------------------------------------ birleştirme öğrenme
def count_pieces(texts: Iterable[str]) -> Counter:
    c: Counter = Counter()
    for t in texts:
        c.update(PRETOKEN.findall(t))
    return c


def train_merges(counts: Dict[str, int], n_merges: int, min_freq: int = 2) -> List[Tuple[int, int]]:
    """Saf Python BPE eğitimi (küçük veri ve testler için; büyük veride tools/kod_veri.py
    `tokenizers` kütüphanesiyle yalnızca birleştirme sırasını bulur, kodlama yine buradadır)."""
    words = [[BYTE0 + b for b in w.encode("utf-8")] for w in counts]
    freqs = list(counts.values())
    merges: List[Tuple[int, int]] = []
    for m in range(n_merges):
        pairs: Counter = Counter()
        for w, f in zip(words, freqs):
            for i in range(len(w) - 1):
                pairs[(w[i], w[i + 1])] += f
        if not pairs:
            break
        (a, b), c = max(pairs.items(), key=lambda kv: (kv[1], -kv[0][0], -kv[0][1]))
        if c < min_freq:
            break
        new = FIRST_MERGE + m
        merges.append((a, b))
        for j, w in enumerate(words):
            if len(w) < 2:
                continue
            out, i, n = [], 0, len(w)
            changed = False
            while i < n:
                if i < n - 1 and w[i] == a and w[i + 1] == b:
                    out.append(new)
                    i += 2
                    changed = True
                else:
                    out.append(w[i])
                    i += 1
            if changed:
                words[j] = out
    return merges


# Bayt -> boşluk olmayan karakter (tokenizers kütüphanesine sözcük olarak vermek için)
_SHIFT = {i: 0x100 + i for i in range(256)}


def piece_to_chars(piece: str) -> str:
    return piece.encode("utf-8").decode("latin-1").translate(_SHIFT)


def chars_to_bytes(s: str) -> bytes:
    return bytes(ord(ch) - 0x100 for ch in s)


def merges_from_tokenizers(merge_strings: Sequence, ) -> List[Tuple[int, int]]:
    """`tokenizers` BPE modelinin birleştirmelerini ("a b" ya da [a, b], kaydırılmış karakterler)
    bu modülün kimlik çiftlerine çevirir."""
    ids: Dict[bytes, int] = {bytes([i]): BYTE0 + i for i in range(256)}
    out: List[Tuple[int, int]] = []
    for m in merge_strings:
        a, b = (m.split(" ", 1) if isinstance(m, str) else m)
        ba, bb = chars_to_bytes(a), chars_to_bytes(b)
        if ba not in ids or bb not in ids:
            continue
        out.append((ids[ba], ids[bb]))
        ids.setdefault(ba + bb, FIRST_MERGE + len(out) - 1)
    return out
