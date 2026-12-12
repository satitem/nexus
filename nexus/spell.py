"""nexus/spell.py — yazım hatası düzeltici (tüm modeller).

Kullanıcı "pyhton'da fibonaci yaz", "kotiln de for dongusu", "merhabaaa", "faktoryel" gibi yazınca
nexus'un yine anlaması için mesajı yönlendirmeden önce düzeltir. Tutucudur: emin olmadığı
kelimeye dokunmaz; tırnak içine, koda, sayılara, adreslere ve cümle ortasındaki özel adlara
hiç dokunmaz.

Adımlar (her bilinmeyen kelime için):
  1. tekrarlanan harfleri sıkıştır ("merhabaaa" → "merhaba"),
  2. kelime sözlükte ya da kök + ek olarak çözümlenebiliyorsa dokunma,
  3. tek harf hatası (silme, ekleme, değiştirme, yer değiştirme) — Türkçe harf eksikliğine
     duyarsız (ASCII'ye katlanmış uzayda),
  4. bulunamazsa ve derinlik 2 ise alan sözlüğünde iki harfe kadar hata,
  5. ek ayırma: "pyhtonda" → "python" + "da".
Alan sözlüğü (dil adları, görev ve komut kelimeleri, şekiller, kart konuları ...) genel
sözlükten önce gelir.
"""

from __future__ import annotations

import re
import threading
from typing import Dict, Iterable, List, Optional, Set, Tuple

from .textutil import fold_word, tr_lower

_ASCII = "abcdefghijklmnopqrstuvwxyz"
_LOCK = threading.Lock()
_DOMAIN: Optional[Dict[str, str]] = None        # katlanmış biçim -> düzgün yazım
_DOMAIN_BY_LEN: Optional[Dict[int, List[str]]] = None
_GENERAL: Optional[Dict[str, Tuple[int, str]]] = None   # katlanmış -> (sıra, düzgün yazım)

# Yönlendirmede kritik kelimeler (komutlar, soru kelimeleri, beceri adları)
_CORE_WORDS = """
yaz yazar yazsana yap yapar yapsana oluştur üret çiz modelle hesapla göster anlat açıkla çevir
karşılaştır listele bul ara oku özetle çalıştır derle nedir kimdir nerede nasıl neden niçin hangi
hangisi kaç ne zaman farkı arasındaki program programı kod kodu kodla fonksiyon fonksiyonu döngü
döngüsü dizi dizisi liste listesi sözlük sınıf nesne hata hatası örnek örneği örnekleri dosya
video videosu animasyon animasyonu gif klip sayfa sayfası site sitesi web internet internette
vikipedi oyun oyunu hesap makinesi model modeli küp küre silindir koni simit piramit merdiven
merhaba selam teşekkürler teşekkür lütfen evet hayır tamam günaydın kelime kelimesi sözcük
yardım komut komutlar dil dili diller dilleri programlama algoritma algoritması sayı sayılar
sayıları asal faktöriyel fibonacci palindrom sıralama sıralı ters kelime sayımı ikili arama
""".split()

# Ek ayırmada denenecek ekler (uzundan kısaya)
_SUFFIXES = sorted(set("""
da de ta te dan den tan ten la le yla yle ya ye yı yi yu yü nın nin nun nün ın in un ün
ı i u ü a e lar ler ları leri ları lardan lerden larda lerde ile ki daki deki
""".split()), key=len, reverse=True)

_PROTECT_RE = re.compile(r"`[^`]*`|\"[^\"]*\"|“[^”]*”|'[^'\s][^']*'(?=\s|$)|https?://\S+|www\.\S+|\S+@\S+")
_TOKEN_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.UNICODE)


# ---------------------------------------------------------------------- sözlükler
def _add(dom: Dict[str, str], word: str) -> None:
    w = tr_lower((word or "").strip())
    if not w or not w.isalpha() or len(w) < 2:
        return
    f = fold_word(w)
    old = dom.get(f)
    # Türkçe harfli yazım (faktöriyel) katlanmış olandan (faktoriyel) önce gelir
    if old is None or (old == f and w != f):
        dom[f] = w


def _build_domain() -> Dict[str, str]:
    dom: Dict[str, str] = {}
    for w in _CORE_WORDS:
        _add(dom, w)
    try:
        from . import langs
        for alias in langs.alias_table():
            for part in alias.split():
                if part.isalpha() and len(part) >= 3:
                    _add(dom, part)
        for pack in langs.all_packs():
            for part in re.split(r"[^\w]+", pack.name):
                if part.isalpha() and len(part) >= 3:
                    _add(dom, part)
        for task in langs.TASKS:
            for part in re.split(r"[^\w]+", task.title):
                if len(part) >= 4:
                    _add(dom, part)
            for trig in task.triggers:
                for part in trig.split():
                    if len(part) >= 4:
                        _add(dom, part)
    except Exception:
        pass
    try:
        from .answer import KB, _ensure_kb
        _ensure_kb()
        for e in KB:
            for k in e.keys:
                for part in k.split():
                    if len(part) >= 4 and part.isalpha():
                        _add(dom, part)
            for part in re.split(r"[^\w]+", e.title or ""):
                if len(part) >= 4 and part.isalpha():
                    _add(dom, part)
    except Exception:
        pass
    try:
        from .three_d import shapes
        for _key, desc in shapes():
            for part in re.split(r"[^\w]+", desc):
                if len(part) >= 3 and part.isalpha():
                    _add(dom, part)
    except Exception:
        pass
    try:
        from .video import prompt as VP
        for row in VP._VOCAB:
            for part in re.split(r"[^\w]+", row[2]):
                if len(part) >= 3 and part.isalpha():
                    _add(dom, part)
    except Exception:
        pass
    try:
        from .webgen import kinds
        for _key, desc in kinds():
            for part in re.split(r"[^\w]+", desc):
                if len(part) >= 4 and part.isalpha():
                    _add(dom, part)
    except Exception:
        pass
    return dom


def _build_general() -> Dict[str, Tuple[int, str]]:
    """60.000 kelimelik sözlük: katlanmış biçim -> (sıra, düzgün yazım); en sık olan kazanır."""
    out: Dict[str, Tuple[int, str]] = {}
    try:
        from . import vocab60k
        st = vocab60k._get()
        for i, w in enumerate(st.words):
            lw = tr_lower(w) if w == w.lower() else w.lower()
            if not lw.isalpha():
                continue
            f = fold_word(lw)
            r = st.rank(i)
            old = out.get(f)
            if old is None or r < old[0]:
                out[f] = (r, lw)
    except Exception:
        pass
    return out


def _tables() -> Tuple[Dict[str, str], Dict[str, Tuple[int, str]], Dict[int, List[str]]]:
    global _DOMAIN, _GENERAL, _DOMAIN_BY_LEN
    if _DOMAIN is None or _GENERAL is None or _DOMAIN_BY_LEN is None:
        with _LOCK:
            if _DOMAIN is None:
                _DOMAIN = _build_domain()
                by_len: Dict[int, List[str]] = {}
                for f in _DOMAIN:
                    by_len.setdefault(len(f), []).append(f)
                _DOMAIN_BY_LEN = by_len
            if _GENERAL is None:
                _GENERAL = _build_general()
    return _DOMAIN, _GENERAL, _DOMAIN_BY_LEN  # type: ignore[return-value]


def reset() -> None:
    """Önbellekleri bırakır (testler ve bellek için)."""
    global _DOMAIN, _GENERAL, _DOMAIN_BY_LEN
    with _LOCK:
        _DOMAIN = _GENERAL = _DOMAIN_BY_LEN = None


# ---------------------------------------------------------------------- yardımcılar
def _known(word: str) -> bool:
    """Sözlükte (60k ya da büyük sözlük) var mı, ya da kök + ek olarak çözümlenebiliyor mu."""
    dom, gen, _ = _tables()
    f = fold_word(word)
    if f in dom or f in gen:
        return True
    try:
        from . import vocab60k
        if vocab60k.contains(word):
            return True
        if _biglex_contains(word):
            return True
        if _analyzable_strict(word):
            return True
        from . import turkform                        # 5.000.000 kurallı çekim (geldiğimde ...)
        return turkform.is_form(word)
    except Exception:
        return False


_SOFT = {"b": "p", "c": "ç", "d": "t", "ğ": "k", "g": "k"}


def _chain_strict(rest: str, depth: int = 0) -> bool:
    """Ek zinciri: her parça en az 2 harf; yalnız en sondaki parça tek ünlü olabilir."""
    from .vocab60k import _TR_SUFFIXES
    if not rest:
        return True
    if depth >= 5:
        return False
    for k in range(min(len(rest), 7), 0, -1):
        piece = rest[:k]
        if piece not in _TR_SUFFIXES:
            continue
        if k == 1 and not (piece in "aeıiuü" and k == len(rest)):
            continue
        if _chain_strict(rest[k:], depth + 1):
            return True
    return False


def _analyzable_strict(word: str) -> bool:
    """Bilinen bir kök (en az 4 harf) + katı ek zinciri olarak çözümlenebiliyor mu."""
    try:
        from . import vocab60k
        st = vocab60k._get()
    except Exception:
        return False
    w = tr_lower(word)
    for k in range(len(w) - 2, 3, -1):
        stem, rest = w[:k], w[k:]
        for s in (stem, stem[:-1] + _SOFT[stem[-1]]) if stem[-1] in _SOFT else (stem,):
            i = st.index.get(s)
            if i is not None and st.natural(i) and _chain_strict(rest):
                return True
    return False


def _biglex_contains(word: str) -> bool:
    """Ek sözlükte mi? Vikipedi kaynaklı kelimeler için en az 10 geçiş: nadir biçimler arasında
    yazım hataları da olabileceği için onlara "doğru" denmez."""
    try:
        from . import biglex
        return biglex.contains(word, min_count=10)
    except Exception:
        return False


def _edits1(f: str) -> Set[str]:
    splits = [(f[:i], f[i:]) for i in range(len(f) + 1)]
    out = set()
    for a, b in splits:
        if b:
            out.add(a + b[1:])
            for c in _ASCII:
                if c != b[0]:
                    out.add(a + c + b[1:])
        if len(b) > 1:
            out.add(a + b[1] + b[0] + b[2:])
        for c in _ASCII:
            out.add(a + c + b)
    out.discard(f)
    return out


def _osa(a: str, b: str, limit: int) -> int:
    """Optimal string alignment (yer değiştirmeli Levenshtein), `limit` üstünde erken çıkar."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev2: List[int] = []
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        best = cur[0]
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            v = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                v = min(v, prev2[j - 2] + 1)
            cur[j] = v
            best = min(best, v)
        if best > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[-1]


def _best_fix(f: str, depth: int) -> Optional[str]:
    """Katlanmış kelime için en iyi düzeltmeyi (düzgün yazımla) bulur; emin değilse None."""
    dom, gen, by_len = _tables()
    e1 = _edits1(f)
    dom1 = sorted({dom[c] for c in e1 if c in dom})
    if len(dom1) == 1:
        return dom1[0]
    if len(dom1) > 1:
        # birden çok alan adayı: genel sözlükte açık ara en sık olanı seç
        ranked = sorted(dom1, key=lambda w: gen.get(fold_word(w), (10 ** 9, w))[0])
        r1 = gen.get(fold_word(ranked[0]), (10 ** 9,))[0]
        r2 = gen.get(fold_word(ranked[1]), (10 ** 9,))[0]
        return ranked[0] if r1 < 10 ** 9 and r2 >= 3 * r1 else None
    gen1 = sorted((gen[c] for c in e1 if c in gen), key=lambda t: t[0])
    if gen1:
        r1 = gen1[0][0]
        if len(gen1) == 1 and r1 <= 60000:
            return gen1[0][1]
        if len(gen1) > 1 and r1 <= 40000 and gen1[1][0] >= 3 * r1:
            return gen1[0][1]
        return None
    if depth >= 2 and len(f) >= 5:
        cands = []
        for n in range(len(f) - 2, len(f) + 3):
            for g in by_len.get(n, ()):
                if g[0] != f[0] and g[:2] != f[1::-1]:
                    continue
                d = _osa(f, g, 2)
                if d <= 2:
                    cands.append((d, g))
        cands.sort()
        if cands and (len(cands) == 1 or cands[1][0] > cands[0][0]):
            return dom[cands[0][1]]
    return None


def _fix_word(word: str, depth: int) -> Optional[str]:
    """Tek kelimeyi düzeltir; düzeltme yoksa None."""
    w = tr_lower(word)
    f = fold_word(w)
    if len(f) < 3:
        return None
    if re.search(r"(.)\1\1", w):                       # merhabaaa / yappp
        for sq in (re.sub(r"(.)\1{2,}", r"\1", w), re.sub(r"(.)\1{2,}", r"\1\1", w)):
            if sq != w and _known(sq):
                return sq
    dom, _gen0, _ = _tables()
    if f not in dom and f not in _gen0:
        # Çift basılmış harf silinince bir komut / alan kelimesi çıkıyorsa ("yapp" → yap, "küpp" → küp),
        # büyük sözlükteki nadir yabancı kelimeden ("yapp" bir İngilizce özel ad) önce gelir.
        for i in range(len(w) - 1):
            if w[i] == w[i + 1]:
                fc = fold_word(w[:i] + w[i + 1:])
                if fc in dom and len(fc) >= 3:
                    return dom[fc]
    if _known(w):
        return None
    if len(f) < 4:
        return None
    for i in range(len(w) - 1):                        # çift basılmış harf: küpp / yapp / asall
        if w[i] == w[i + 1]:
            cand = w[:i] + w[i + 1:]
            fc = fold_word(cand)
            if fc in dom:
                return dom[fc]
            if _known(cand) and len(fc) >= 3:
                return cand
    fix = _best_fix(f, depth)
    if fix and fold_word(fix) != f:
        return fix
    for suf in _SUFFIXES:                              # pyhtonda -> python + da
        if not f.endswith(fold_word(suf)) or len(f) - len(suf) < 4:
            continue
        stem_f = f[:-len(suf)]
        if stem_f in dom:
            break                                      # kök doğru, ek hatası düzeltilmez
        stem_fix = _best_fix(stem_f, depth)
        if stem_fix and fold_word(stem_fix) in dom:
            return stem_fix + w[len(w) - len(suf):]
    return None


def correct(text: str, depth: int = 1, protected: Iterable[str] = ()) -> Tuple[str, List[Tuple[str, str]]]:
    """Metindeki yazım hatalarını düzeltir. Dönüş: (yeni metin, [(eski, yeni), ...])."""
    src = text or ""
    if not src.strip() or len(src) > 2000:
        return src, []
    prot = {fold_word(tr_lower(p)) for p in protected if p}
    spans = [(m.start(), m.end()) for m in _PROTECT_RE.finditer(src)]
    out: List[str] = []
    fixes: List[Tuple[str, str]] = []
    last = 0
    sentence_start = True
    for m in _TOKEN_RE.finditer(src):
        tok = m.group()
        a, b = m.start(), m.end()
        is_start = sentence_start or not src[:a].strip()
        prefix = src[last:a]
        sentence_start = False
        if re.search(r"[.!?]\s*$", src[:a]):
            is_start = True
        if any(s < b and a < e for s, e in spans):
            continue
        base, sep, tail = re.match(r"^([^'’]+)(['’]?)(.*)$", tok).groups()  # type: ignore[union-attr]
        before = src[a - 1] if a > 0 else " "
        after = src[b] if b < len(src) else " "
        if before in "_./\\@#=:+-" or after in "_./\\@#=(+-" or any(ch.isdigit() for ch in src[max(0, a - 1):b + 1]):
            continue
        if base.isupper() and len(base) > 1:
            continue
        if base[0].isupper() and not is_start:
            continue                                     # cümle ortasındaki özel ad
        if re.match(r"^[a-z]+[A-Z]", base):
            continue                                     # camelCase
        if fold_word(tr_lower(base)) in prot:
            continue
        new = _fix_word(base, depth)
        if not new or new == tr_lower(base):
            continue
        if base[0].isupper():
            new = ("İ" + new[1:]) if new[0] == "i" else new[0].upper() + new[1:]
        out.append(src[last:a])
        out.append(new + sep + tail)
        last = b
        fixes.append((base, new))
        _ = prefix
    out.append(src[last:])
    return "".join(out), fixes


def note(fixes: List[Tuple[str, str]], fixed_text: str) -> str:
    """Yanıtın başına eklenecek kısa not."""
    return "_Yazım düzeltildi: **%s**_\n\n" % fixed_text.strip()
