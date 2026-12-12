"""nexus/vocab60k.py — nexus-code'un 60.000 kelimelik sözlüğü.

Tam 60.000 girdi: Türkçe kelimeler (bu makinedeki gerçek Türkçe arayüz metinlerinden),
İngilizce kelimeler (sıklık sırasıyla) ve programlama terimleri (35 dilin anahtar kelimeleri
ve yerleşik adları). Veri `nexus/data/vocab60k.tsv.gz` içindedir; `tools/build_vocab.py`
yerel kaynaklardan yeniden üretir.

İçe aktarmada hiçbir şey yüklenmez. İlk kullanımda dosya tek seferde okunur (< 0,5 sn,
~10 MB). Yazım önerisi, tamamlama, anagram, dil tanıma ve yönlendirme için tutucu yazım
düzeltme (`correct_query`) sunar; `handle()` sözlük sorularını yanıtlar (source="vocab").
"""

from __future__ import annotations

import bisect
import gzip
import os
import re
import threading
from array import array
from collections import Counter
from typing import Dict, Iterable, List, NamedTuple, Optional, Set, Tuple

from .artifacts import Reply
from .textutil import fold_word, tr_lower

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "vocab60k.tsv.gz")

LANG_NAMES = {
    "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "java": "Java",
    "c": "C", "cpp": "C++", "csharp": "C#", "go": "Go", "rust": "Rust", "kotlin": "Kotlin",
    "swift": "Swift", "php": "PHP", "ruby": "Ruby", "dart": "Dart", "lua": "Lua", "luau": "Luau",
    "gdscript": "GDScript", "r": "R", "julia": "Julia", "perl": "Perl", "scala": "Scala",
    "haskell": "Haskell", "elixir": "Elixir", "clojure": "Clojure", "fsharp": "F#", "zig": "Zig",
    "nim": "Nim", "vbnet": "VB.NET", "fortran": "Fortran", "pascal": "Pascal",
    "assembly": "Assembly", "sql": "SQL", "bash": "Bash", "powershell": "PowerShell",
    "batch": "Batch",
}
_LANG_LABEL = {"tr": "Türkçe", "en": "İngilizce", "code": "programlama terimi"}

_TR_ALPHA = "abcçdefgğhıijklmnoöpqrstuüvwxyzâîû"
_ASCII_ALPHA = "abcdefghijklmnopqrstuvwxyz"
_TR_SPECIFIC = set("çğıöşüâîû")
_BIT = {ch: i for i, ch in enumerate(_TR_ALPHA)}


class WordInfo(NamedTuple):
    """Sözlük girdisi: kelime, diller ("tr", "en", "code"), blok içi sıra (1 = en sık), etiketler."""

    word: str
    langs: Tuple[str, ...]
    rank: int
    tags: Tuple[str, ...]

    @property
    def generated(self) -> bool:
        """Kurallı üretilmiş Türkçe çekim mi (gerçek metinde görülmemiş)."""
        return "gen" in self.tags


# ---------------------------------------------------------------------------
# Tembel yüklenen depo
# ---------------------------------------------------------------------------
class _Store:
    """Dosyadaki tüm girdiler; yardımcı dizinler ilk ihtiyaçta kurulur."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.words: List[str] = []
        self.langs: List[str] = []
        self.tags: List[str] = []
        self.index: Dict[str, int] = {}
        self.ci_index: Dict[str, int] = {}      # büyük harfli kod adları: "arraylist" → ArrayList
        self.block_start: Dict[str, int] = {}
        self.counts: Dict[str, int] = {}
        self.error = ""
        self._fold: Optional[Dict[str, Tuple[int, ...]]] = None
        self._prefix: Optional[Tuple[List[str], array]] = None
        self._masks: Optional[Tuple[array, Dict[int, array]]] = None
        self._lock = threading.Lock()
        try:
            with gzip.open(path, "rb") as fh:
                text = fh.read().decode("utf-8")
        except OSError as exc:
            self.error = "%s: %s" % (type(exc).__name__, exc)
            return
        intern: Dict[str, str] = {}
        words, langs, tags, index = self.words, self.langs, self.tags, self.index
        for line in text.split("\n"):
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            w, lg, tg = parts
            if w in index:
                continue
            index[w] = len(words)
            words.append(w)
            langs.append(intern.setdefault(lg, lg))
            tags.append(intern.setdefault(tg, tg))
        c = Counter()
        for i, lg in enumerate(langs):
            prim = lg.split("+", 1)[0]
            if prim not in self.block_start:
                self.block_start[prim] = i
            c[prim] += 1
            for part in lg.split("+"):
                c[part + "_any"] += 1
            if "gen" in tags[i].split(","):
                c["tr_gen"] += 1
            if "+" in lg:
                c["shared"] += 1
        for i, w in enumerate(words):
            if w != w.lower():
                self.ci_index.setdefault(w.lower(), i)
        self.counts = {
            "total": len(words), "tr": c["tr"], "en": c["en"], "code": c["code"],
            "tr_gen": c["tr_gen"], "tr_any": c["tr_any"], "en_any": c["en_any"],
            "code_any": c["code_any"], "shared": c["shared"],
        }

    # -- temel erişim
    def rank(self, i: int) -> int:
        return i - self.block_start[self.langs[i].split("+", 1)[0]] + 1

    def lang_set(self, i: int) -> Tuple[str, ...]:
        return tuple(self.langs[i].split("+"))

    def has_lang(self, i: int, lang: Optional[str]) -> bool:
        return lang is None or lang in self.langs[i].split("+")

    def natural(self, i: int) -> bool:
        """Türkçe ya da İngilizce kelime mi (yalnızca kod olmayan)."""
        lg = self.langs[i]
        return "tr" in lg or "en" in lg

    def key(self, i: int) -> str:
        w = self.words[i]
        return w if w.islower() else w.lower()

    def find_exact(self, w: str) -> Optional[int]:
        i = self.index.get(w)
        if i is None:
            i = self.ci_index.get(w)
        return i

    # -- tembel dizinler
    def fold_map(self) -> Dict[str, Tuple[int, ...]]:
        """ASCII biçim → Türkçe harfli kelimeler ("ogrenci" → öğrenci)."""
        if self._fold is None:
            with self._lock:
                if self._fold is None:
                    tmp: Dict[str, List[int]] = {}
                    for i, w in enumerate(self.words):
                        f = fold_word(w)
                        if f != w:
                            tmp.setdefault(f, []).append(i)
                    self._fold = {k: tuple(v) for k, v in tmp.items()}
        return self._fold

    def prefix_index(self) -> Tuple[List[str], array]:
        if self._prefix is None:
            with self._lock:
                if self._prefix is None:
                    order = sorted(range(len(self.words)), key=self.key)
                    self._prefix = ([self.key(i) for i in order], array("i", order))
        return self._prefix

    def mask_index(self) -> Tuple[array, Dict[int, array]]:
        """Harf kümesi bit maskeleri + uzunluğa göre kovalar (2 düzeltmelik arama için)."""
        if self._masks is None:
            with self._lock:
                if self._masks is None:
                    masks = array("Q")
                    by_len: Dict[int, List[int]] = {}
                    for i in range(len(self.words)):
                        k = self.key(i)
                        masks.append(_mask(k))
                        by_len.setdefault(len(k), []).append(i)
                    self._masks = (masks, {n: array("i", v) for n, v in by_len.items()})
        return self._masks


_STORE: Optional[_Store] = None
_LOAD_LOCK = threading.Lock()


def _get() -> _Store:
    global _STORE
    st = _STORE
    if st is None:
        with _LOAD_LOCK:
            if _STORE is None:
                _STORE = _Store(os.environ.get("NEXUS_VOCAB60K", "") or DATA_PATH)
            st = _STORE
    return st


def is_loaded() -> bool:
    """Sözlük belleğe alındı mı (içe aktarma yüklemez)."""
    return _STORE is not None


def unload() -> None:
    """Belleği boşaltır; sonraki kullanımda yeniden yüklenir."""
    global _STORE
    with _LOAD_LOCK:
        _STORE = None


def _mask(word: str) -> int:
    m = 0
    for ch in word:
        m |= 1 << _BIT.get(ch, 40 + ord(ch) % 20)
    return m


# ---------------------------------------------------------------------------
# Sorgular
# ---------------------------------------------------------------------------
def size() -> int:
    """Girdi sayısı (60.000)."""
    return len(_get().words)


def stats() -> Dict[str, int]:
    """Bileşim: total, tr, en, code (blok büyüklükleri; toplamları = total), tr_gen,
    tr_any / en_any / code_any (o dili içeren girdiler), shared (birden çok dilli girdi)."""
    return dict(_get().counts)


def _find(word: str) -> Optional[int]:
    w = (word or "").strip()
    if not w:
        return None
    st = _get()
    i = st.index.get(w)
    if i is not None:
        return i
    for cand in (tr_lower(w), w.lower()):
        i = st.index.get(cand)
        if i is not None:
            return i
    return st.ci_index.get(w.lower())


def contains(word: str) -> bool:
    """Kelime sözlükte mi? Türkçe/İngilizce için büyük-küçük harf duyarsız (Türkçe I/İ
    kurallarıyla), kod adlarında önce birebir, sonra harf duyarsız eşleşme."""
    return _find(word) is not None


_SRC_LABEL = {"vt": "Türkçe (Vosk sözlüğü)", "ve": "İngilizce (Vosk sözlüğü)",
              "w": "Türkçe Vikipedi", "wb": "Türkçe kelime bankası"}


def big_lookup(word: str):
    """500.000'lik ek sözlükte (ve 150.000'lik kelime bankasında) arama: (kelime, kaynak, sayı) / None."""
    try:
        from . import biglex
        return biglex.lookup(word)
    except Exception:
        return None


def form_lookup(word: str):
    """5.000.000'luk kurallı Türkçe çekimde: (taban, tür, ek) / None — "geldiğimde" → ("gel", "v", "diğimde")."""
    try:
        from . import turkform
        return turkform.analyze(word)
    except Exception:
        return None


def contains_any(word: str) -> bool:
    """Temel sözlük, kelime bankası, 500.000'lik ek sözlük ya da kurallı Türkçe çekimde mi?"""
    return contains(word) or big_lookup(word) is not None or form_lookup(word) is not None


def _form_desc(fa) -> str:
    """("kitap", "n", "larımızdan") → 'kök **kitap** (isim) + **-larımızdan**'."""
    base, btype, suffix = fa
    from .turkform import BASE_KIND
    kind = BASE_KIND.get(btype, "kelime")
    note = {"ns": ", ünlüyle başlayan eklerdeki biçimi", "vv": ", ünlüyle başlayan eklerdeki biçimi",
            "vp": ", şimdiki zaman tabanı", "vf": ", gelecek zaman tabanı", "va": ", geniş zaman tabanı",
            "vb": ", yeterlilik tabanı"}.get(btype, "")
    return "taban **%s** (%s%s) + **-%s**" % (base, kind, note, suffix)


def total_words() -> Dict[str, int]:
    """Tüm sözlüklerin özeti: temel, ek sözlük, kelime bankası ve toplam farklı kelime."""
    out = {"temel": size()}
    try:
        from . import biglex
        meta = biglex.metadata()
        sayi = meta.get("sayılar", {}) if isinstance(meta, dict) else {}
        out["ek"] = int(sayi.get("toplam", 0))
        out["vosk_tr"] = int(sayi.get("vosk_tr", 0))
        out["vosk_en"] = int(sayi.get("vosk_en", 0))
        out["vikipedi"] = int(sayi.get("vikipedi", 0))
        out["toplam_farklı"] = int(meta.get("tüm_sözlük_farklı_kelime", 0) or 0)
    except Exception:
        pass
    try:
        from . import turkform
        fmeta = turkform.metadata()
        fs = fmeta.get("sayılar", {}) if isinstance(fmeta, dict) else {}
        if fs.get("yeni_biçim"):
            out["çekim"] = int(fs["yeni_biçim"])
            out["çekim_fiil"] = int(fs.get("fiil_kökü", 0))
            out["çekim_isim"] = int(fs.get("isim_kökü", 0))
            out["toplam_farklı"] = int(fmeta.get("tüm_sözlük_farklı_kelime", 0) or 0) or \
                out.get("toplam_farklı", 0) + out["çekim"]
    except Exception:
        pass
    try:
        from . import wordbank
        out["banka"] = int(wordbank.stats().get("kelime", 0))
    except Exception:
        pass
    return out


def info(word: str) -> Optional[WordInfo]:
    """Girdi bilgisi; yoksa None."""
    i = _find(word)
    if i is None:
        return None
    st = _get()
    tags = tuple(t for t in st.tags[i].split(",") if t)
    return WordInfo(st.words[i], st.lang_set(i), st.rank(i), tags)


def code_langs(word: str) -> Tuple[str, ...]:
    """Bu tanımlayıcıyı kullanan diller ("println" → java, kotlin, ...); kod değilse ()."""
    wi = info(word)
    if wi is None or "code" not in wi.langs:
        return ()
    return tuple(t for t in wi.tags if t in LANG_NAMES)


# -- düzenleme mesafesi ------------------------------------------------------
def _edits1(w: str, alphabet: str) -> Set[str]:
    splits = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    out = set()
    for a, b in splits:
        if b:
            out.add(a + b[1:])
            if len(b) > 1:
                out.add(a + b[1] + b[0] + b[2:])
            for c in alphabet:
                out.add(a + c + b[1:])
        for c in alphabet:
            out.add(a + c + b)
    out.discard(w)
    return out


def _osa(a: str, b: str, limit: int = 2) -> int:
    """Sınırlı Damerau (OSA) mesafesi; limit aşılınca limit+1 döner."""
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
            if v < best:
                best = v
        if best > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[len(b)]


def _distance2(st: _Store, w: str) -> List[int]:
    masks, by_len = st.mask_index()
    mw = _mask(w)
    n = len(w)
    out = []
    for ln in range(max(1, n - 2), n + 3):
        bucket = by_len.get(ln)
        if bucket is None:
            continue
        for i in bucket:
            if bin(masks[i] ^ mw).count("1") <= 4 and _osa(w, st.key(i)) <= 2:
                out.append(i)
    return out


def suggest(word: str, limit: int = 5, lang: Optional[str] = None) -> List[str]:
    """Yazım önerileri (en olası önce).

    Kelime sözlükteyse kendisi (+ Türkçe harf varyantları: "hala" → hâlâ) döner. Değilse:
    Türkçe harf katlaması ("ogrenci" → öğrenci), 1 düzeltme (silme, yer değiştirme, değiştirme,
    ekleme), hiçbiri yoksa 2 düzeltme; sıklık sırasına göre."""
    raw = (word or "").strip()
    if not raw or limit <= 0:
        return []
    st = _get()
    if not st.words:
        return []
    w = tr_lower(raw)
    prefer_tr = bool(set(w) & _TR_SPECIFIC)
    scored: Dict[int, Tuple[int, int, int]] = {}

    def add(i: Optional[int], cls: int) -> None:
        if i is None or not st.has_lang(i, lang):
            return
        pref = 0
        if prefer_tr and "tr" not in st.langs[i]:
            pref = 1
        key = (cls, pref, st.rank(i))
        old = scored.get(i)
        if old is None or key < old:
            scored[i] = key

    fmap = st.fold_map()
    fw = fold_word(w)
    exact = _find(raw)
    add(exact, 0)
    for i in fmap.get(fw, ()):
        add(i, 1)
    if fw != w:
        add(st.find_exact(fw), 1)
    if exact is None:
        for c in _edits1(w, _TR_ALPHA):
            add(st.find_exact(c), 2)
        for c in _edits1(fw, _ASCII_ALPHA):
            for i in fmap.get(c, ()):
                add(i, 2)
        if not scored and len(w) >= 4:
            for i in _distance2(st, w):
                add(i, 3)
    out: List[str] = []
    for i in sorted(scored, key=lambda k: (scored[k], st.words[k])):
        out.append(st.words[i])
        if len(out) >= limit:
            break
    if len(out) < limit and exact is None and lang in (None, "tr", "en"):
        # 500.000'lik ek sözlük: tek düzeltme uzaklığındaki gerçek kelimeler (Vikipedi'de sık olan önce)
        extra = []
        for c in _edits1(w, _TR_ALPHA):
            hit = big_lookup(c)
            if hit is not None and (hit[1] != "w" or hit[2] >= 5) and hit[0] not in out:
                extra.append((-(hit[2] if hit[1] == "w" else 10 ** 6), hit[0]))
        for _n, word_ in sorted(extra)[: limit - len(out)]:
            out.append(word_)
    return out


# -- önek / sonek / anagram ---------------------------------------------------
def _prefix_range(prefix: str) -> List[int]:
    keys, order = _get().prefix_index()
    out: List[int] = []
    seen: Set[str] = set()
    for p in (tr_lower(prefix), prefix.lower()):
        if not p or p in seen:
            continue
        seen.add(p)
        j = bisect.bisect_left(keys, p)
        while j < len(keys) and keys[j].startswith(p):
            out.append(order[j])
            j += 1
    return out


def _ranked(st: _Store, idxs: Iterable[int], limit: int) -> List[str]:
    uniq = sorted(set(idxs), key=lambda i: (st.rank(i), st.words[i]))
    return [st.words[i] for i in uniq[:max(limit, 0)]]


def complete(prefix: str, limit: int = 10, lang: Optional[str] = None) -> List[str]:
    """Önek tamamlama (kendisi hariç), sıklık sırasıyla; kod adları dahil ("printl" → println)."""
    p = (prefix or "").strip()
    if not p:
        return []
    st = _get()
    pl = {tr_lower(p), p.lower()}
    idxs = [i for i in _prefix_range(p) if st.key(i) not in pl and st.has_lang(i, lang)]
    out = _ranked(st, idxs, limit)
    if len(out) < limit and lang in (None, "tr", "en"):
        try:
            from . import biglex
            for w2 in biglex.complete(p, limit * 2):
                if w2 not in out and w2 not in pl:
                    out.append(w2)
                if len(out) >= limit:
                    break
        except Exception:
            pass
    return out


def starts_with(prefix: str, limit: int = 20, lang: Optional[str] = None) -> List[str]:
    """Bu önekle başlayan kelimeler (kendisi dahil). Varsayılan: Türkçe + İngilizce kelimeler;
    `lang="code"` ile kod adları."""
    p = (prefix or "").strip()
    if not p:
        return []
    st = _get()
    idxs = [i for i in _prefix_range(p)
            if (st.has_lang(i, lang) if lang else st.natural(i))]
    return _ranked(st, idxs, limit)


def ends_with(suffix: str, limit: int = 20, lang: Optional[str] = None) -> List[str]:
    """Bu sonekle biten kelimeler (varsayılan: Türkçe + İngilizce)."""
    s = tr_lower((suffix or "").strip())
    if not s:
        return []
    st = _get()
    idxs = [i for i in range(len(st.words))
            if (st.has_lang(i, lang) if lang else st.natural(i)) and st.key(i).endswith(s)]
    return _ranked(st, idxs, limit)


def _letters(text: str) -> str:
    return "".join(ch for ch in tr_lower(text or "") if ch.isalpha())


def anagrams(letters: str, limit: int = 20) -> List[str]:
    """Harflerin tamamını kullanan kelimeler (kendisi hariç): "kitap" → ..."""
    s = _letters(letters)
    if len(s) < 2:
        return []
    st = _get()
    sig = sorted(s)
    n = len(s)
    idxs = []
    for i, w in enumerate(st.words):
        if len(w) == n and st.natural(i) and w != s and sorted(w) == sig:
            idxs.append(i)
    return _ranked(st, idxs, limit)


def subwords(letters: str, limit: int = 20, min_len: int = 3) -> List[str]:
    """Bu harflerin bir kısmıyla yazılabilen kelimeler (uzundan kısaya, sonra sıklık)."""
    s = _letters(letters)
    if len(s) < min_len:
        return []
    st = _get()
    have = Counter(s)
    alpha = set(s)
    hits = []
    for i, w in enumerate(st.words):
        if min_len <= len(w) < len(s) + 1 and w != s and st.natural(i) and set(w) <= alpha:
            need = Counter(w)
            if all(have[c] >= k for c, k in need.items()):
                hits.append(i)
    hits.sort(key=lambda i: (-len(st.words[i]), st.rank(i), st.words[i]))
    return [st.words[i] for i in hits[:max(limit, 0)]]


# -- dil tanıma -----------------------------------------------------------------
_WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?|[A-Za-z_][A-Za-z0-9_]*")
_CODE_MARKERS = re.compile(r"[{};]|=>|->|==|!=|\+\+|::|\bdef |\bfunc |\bfn |\breturn\b|\(\)|\[\]|</?\w+>")
_CAMEL = re.compile(r"^[a-z]+[A-Z]|^[A-Z][a-z]+[A-Z]")

_TR_SUFFIXES = frozenset("""
lar ler ı i u ü yı yi yu yü nı ni nu nü a e ya ye na ne da de ta te nda nde dan den tan ten
ndan nden ın in un ün nın nin nun nün yla yle la le sı si su sü ları leri ım im um üm ımız
imiz ınız iniz umuz ümüz unuz ünüz dır dir dur dür tır tir tur tür lı li lu lü sız siz suz süz
lık lik luk lük lığ liğ luğ lüğ cı ci cu cü çı çi çu çü daki deki taki teki ki ken yken ma me
mak mek maz mez yor ıyor iyor uyor üyor dı di du dü tı ti tu tü mış miş muş müş acak ecek yacak
yecek acağ eceğ malı meli sa se ar er ır ir ur ür ıl il ul ül ış iş uş üş ıp ip up üp yıp yip
yup yüp arak erek yarak yerek an en yan yen dık dik duk dük tık tik tuk tük dığ diğ duğ düğ tığ
tiğ tuğ tüğ ınca ince unca ünce abil ebil yabil yebil sın sin sun sün m n k z sınız siniz
lım lim yım yim yum yüm yız yiz yuz yüz casına cesine ca ce ça çe cık cik cuk cük ken mı mi mu
mü mısın misin musun müsün dır lan len laş leş t r ıyla iyle uyla üyle
""".split())


def _suffix_chain(rest: str, depth: int = 0) -> bool:
    if not rest:
        return True
    if depth >= 6:
        return False
    for k in range(min(len(rest), 7), 0, -1):
        if rest[:k] in _TR_SUFFIXES and _suffix_chain(rest[k:], depth + 1):
            return True
    return False


def _analyzable(word: str) -> bool:
    """Sözlükte olmasa da (sözlük kökü + Türkçe/İngilizce ekler) olarak çözümlenebiliyor mu."""
    return _analysis_lang(word) is not None


def _analysis_lang(word: str) -> Optional[str]:
    """Kök + ek çözümlemesi hangi dilde tuttu: "tr", "en" ya da None."""
    st = _get()
    w = tr_lower(word)
    for k in range(len(w) - 1, 1, -1):
        stem, rest = w[:k], w[k:]
        cands = [stem]
        if stem[-1] in "bcdğg":
            cands.append(stem[:-1] + {"b": "p", "c": "ç", "d": "t", "ğ": "k", "g": "k"}[stem[-1]])
        for s in cands:
            i = st.index.get(s)
            if i is not None and st.natural(i) and _suffix_chain(rest):
                return "tr"
    if w.isascii():
        for suf, rep in (("ies", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"), ("d", ""),
                         ("ing", ""), ("ing", "e"), ("er", ""), ("ers", ""), ("ly", ""),
                         ("est", ""), ("ness", ""), ("ment", ""), ("ments", "")):
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                i = st.index.get(w[:-len(suf)] + rep)
                if i is not None and st.natural(i):
                    return "en"
    return None


def _token_votes(st: _Store, tok: str) -> Dict[str, float]:
    if "_" in tok or _CAMEL.match(tok):
        return {"code": 1.0}
    i = _find(tok)
    if i is not None:
        ls = st.lang_set(i)
        return {lg: 1.0 / len(ls) for lg in ls}
    low = tr_lower(tok)
    if set(low) & _TR_SPECIFIC:
        return {"tr": 1.0}
    lg = _analysis_lang(tok)
    return {lg: 0.8} if lg else {}


def language_of(text: str) -> str:
    """Metnin dili: "tr" | "en" | "code" | "?" (kelime oylarının çoğunluğu)."""
    t = text or ""
    st = _get()
    votes = Counter()
    for m in _WORD_RE.finditer(t):
        tok = re.split(r"['’]", m.group())[0]
        if len(tok) < 2:
            continue
        for lg, v in _token_votes(st, tok).items():
            votes[lg] += v
    markers = len(_CODE_MARKERS.findall(t))
    if markers:
        votes["code"] += 1.5 * markers
    if not votes:
        return "?"
    ranked = votes.most_common()
    if len(ranked) > 1 and abs(ranked[0][1] - ranked[1][1]) < 1e-9:
        return "?"
    return ranked[0][0]


# -- tutucu yazım düzeltme (yönlendirme için) -------------------------------------
_PROTECT_RE = re.compile(
    r"```.*?```|`[^`\n]*`|\"[^\"\n]*\"|“[^”\n]*”|«[^»\n]*»|(?<![\w'’])'[^'\n]+'(?![\w'’])"
    r"|\b[a-zA-Z][a-zA-Z0-9+.-]*://\S+|\bwww\.\S+|\S+@\S+", re.S)
_CHUNK_RE = re.compile(r"\S+")


def _tr_capitalize(s: str) -> str:
    if not s:
        return s
    head = {"i": "İ", "ı": "I"}.get(s[0], s[0].upper())
    return head + s[1:]


def _fix_candidates(st: _Store, base: str) -> List[int]:
    """Bir düzeltme uzaklığındaki (yer değiştirme dahil) doğal dil / kod girdileri."""
    w = tr_lower(base)
    out = set()
    for c in _edits1(w, _TR_ALPHA):
        i = st.find_exact(c)
        if i is not None:
            out.add(i)
    return sorted(out)


def correct_query(text: str, protected: Iterable[str] = ()) -> Tuple[str, List[Tuple[str, str]]]:
    """Yönlendirme öncesi tutucu yazım düzeltme.

    Yalnızca sözlükte olmayan, sözlük kökü + ek olarak da çözümlenemeyen, ≥ 4 harfli, tek bir
    açık ara en iyi adayı (1 düzeltme ya da komşu harf yer değişimi) olan kelimeleri düzeltir.
    Sayılara, kod parçalarına (`_`, rakam, nokta, camelCase), tırnak/backtick içine, URL'lere,
    BÜYÜK HARF kısaltmalara, cümle ortasındaki özel adlara ve `protected` kelimelere dokunmaz.
    Yalnızca Türkçe harf eksikliği olan yazımlar ("nasil") düzeltilmez (yönlendirme zaten
    ASCII'ye katlayarak eşleştirir). Dönüş: (düzeltilmiş metin, [(eski, yeni), ...]).
    """
    src = text or ""
    st = _get()
    if not st.words or not src.strip():
        return src, []
    prot = {fold_word(p) for p in protected if p}
    spans = [(m.start(), m.end()) for m in _PROTECT_RE.finditer(src)]

    def protected_at(a: int, b: int) -> bool:
        return any(s < b and a < e for s, e in spans)

    fixes: List[Tuple[str, str]] = []
    pieces: List[str] = []
    last = 0
    first_word = True
    for m in _CHUNK_RE.finditer(src):
        chunk = m.group()
        start = m.start()
        lead = len(chunk) - len(chunk.lstrip("([{\"'“‘«"))
        core = chunk.strip("([{\"'“‘«)]}”’»,.;:!?…")
        is_first = first_word
        if core:
            first_word = bool(re.search(r"[.!?…]$", chunk))
        if not core or protected_at(start, m.end()):
            continue
        base = _split_apos(core)[0]
        if not base.isalpha() or len(base) < 4 or any(ch.isdigit() for ch in core):
            continue
        if re.search(r"[_./\\@#=+<>]", core) or _CAMEL.match(base) or "-" in base:
            continue
        if base.isupper() or (base[0].isupper() and not is_first):
            continue
        if fold_word(base) in prot or contains(base) or _analyzable(base):
            continue
        cands = _fix_candidates(st, base)
        if not cands:
            continue
        fb = fold_word(tr_lower(base))
        if any(fold_word(st.key(i)) == fb for i in cands):
            continue                       # yalnızca Türkçe harf eksik: dokunma
        cands.sort(key=lambda i: (st.rank(i), st.words[i]))
        best = cands[0]
        if len(cands) > 1:
            r1, r2 = st.rank(cands[0]), st.rank(cands[1])
            if not (r1 <= 3000 and r2 >= 20 * r1):
                continue                   # açık ara en iyi aday yok
        new = st.words[best]
        if not st.natural(best) and new != new.lower():
            pass                           # kod adının özgün yazımı korunur (ArrayList)
        elif base[0].isupper():
            new = _tr_capitalize(new)
        if new == base:
            continue
        b0 = start + lead + chunk[lead:].find(base)
        pieces.append(src[last:b0])
        pieces.append(new)
        last = b0 + len(base)
        fixes.append((base, new))
    pieces.append(src[last:])
    return "".join(pieces), fixes


def _split_apos(core: str) -> Tuple[str, str, str]:
    m = re.match(r"^([^'’]+)(['’])(.*)$", core)
    if m:
        return m.group(1), m.group(2), m.group(3)
    return core, "", ""


# ---------------------------------------------------------------------------
# Sohbet: sözlük soruları
# ---------------------------------------------------------------------------
def _rx(pattern: str) -> "re.Pattern[str]":
    """Türkçe harfli deseni ASCII yazımı da kabul edecek biçime çevirir (ç → [çc] ...)."""
    table = {"ç": "[çc]", "ğ": "[ğg]", "ı": "[ıi]", "ö": "[öo]", "ş": "[şs]", "ü": "[üu]"}
    return re.compile("".join(table.get(ch, ch) for ch in pattern))


_X = r"(?P<x>\S+)"
_N = r"(?:(?P<n>\d{1,3}) (?:tane )?)?"
_N2 = r"(?:(?P<n2>\d{1,3}) (?:tane )?)?"
_LANGW = r"(?:(?P<lang>türkçe|ingilizce|kod|programlama) )?"
_WORDS = r"(?:kelime|sözcük)(?:ler|leri|yi|ü)?"
_VERB = r"(?: (?:nelerdir|neler|nedir|say|yaz|listele|göster|bul|ver|söyle|sırala))?"

_P_STATS = [
    _rx(r"\bkaç (?:tane )?(?:kelime|sözcük)(?:yi|ü)? (?:biliyor|bilir|tanıyor|öğrendin)"),
    _rx(r"\b(?:sözlüğün|sözlüğünde|sözlüğünüz|sözlüğünüzde|kelime hazinen|kelime haznen|kelime dağarcığın"
        r"|sözcük dağarcığın|kelime bilgin)\b.*\b(?:kaç|ne kadar|büyüklüğü|boyutu|büyük mü)\b"),
    _rx(r"\b(?:kaç|ne kadar)\b.*\b(?:sözlüğün|sözlüğünde|kelime hazinen|kelime dağarcığın|sözcük dağarcığın)\b"),
    re.compile(r"\bhow many words (?:do you know|are in your (?:dictionary|vocabulary))\b"),
    re.compile(r"\b(?:your )?vocabulary size\b"),
    _rx(r"^sözlük (?:istatistikleri|bilgisi|boyutu)$"),
]
_P_LOOKUP = [
    _rx(r"^" + _X + r" (?:kelimesi |sözcüğü )?(?:sözlükte|sözlüğünde|sözlüğünüzde) (?:var|geçiyor) mı$"),
    _rx(r"^" + _X + r" diye bir (?:kelime|sözcük) var mı$"),
    _rx(r"^" + _X + r" (?:kelimesi|sözcüğü) var mı$"),
    _rx(r"^sözlükte " + _X + r" (?:var|geçiyor) mı$"),
    _rx(r"^" + _X + r" (?:kelimesini|sözcüğünü) biliyor musun$"),
    re.compile(r"^is " + _X + r" a (?:real |valid )?(?:english )?word$"),
    re.compile(r"^is " + _X + r" in (?:the|your) (?:dictionary|vocabulary)$"),
]
_P_SPELL = [
    _rx(r"^" + _X + r" (?:kelimesi |sözcüğü )?(?:nasıl yazılır|nasıl yazılıyor)$"),
    _rx(r"^" + _X + r" (?:kelimesinin |sözcüğünün )?(?:doğru yazımı|doğru yazılışı|yazımı nasıl|yazılışı nasıl"
        r"|yazımı nedir|yazılışı nedir)(?: nedir| ne| nasıl)?$"),
    _rx(r"^" + _X + r" doğru (?:mu yazılmış|yazılmış mı|mu yazılır|yazılır mı)$"),
    _rx(r"^" + _X + r" (?:yazımı|yazılışı) doğru mu$"),
    re.compile(r"^how (?:do you|to|do i) spell " + _X + r"$"),
]
_P_CHOICE = [
    _rx(r"^(?:hangisi doğru )?(?P<x>\S+) (?:mı|mi|mu|mü) (?:yoksa )?(?P<y>\S+) (?:mı|mi|mu|mü) "
        r"(?:doğru|doğru yazım|doğru yazılır|yazılır|hangisi doğru|doğru olan)$"),
    _rx(r"^hangisi doğru (?P<x>\S+) (?:mı|mi|mu|mü|veya|ya da) (?:yoksa )?(?P<y>\S+)(?: mı| mi| mu| mü)?$"),
]
_P_CHECK = [_rx(r"^(?:yazım denetimi|yazımı denetle|yazımı kontrol et|imla kontrolü|yazım kontrolü) (?P<t>.+)$")]
_P_STARTS = [
    _rx(r"^" + _X + r" (?:harfi ile|harfiyle|ile|harfleriyle|harfleri ile|hecesiyle) başlayan " + _N + _LANGW
        + _N2 + _WORDS + _VERB + r"$"),
    re.compile(r"^(?:list )?(?:(?P<n>\d{1,3}) )?(?:(?P<lang>english|turkish) )?words (?:starting|beginning) with "
               + _X + r"$"),
]
_P_ENDS = [
    _rx(r"^" + _X + r" (?:harfi ile|harfiyle|ile|harfleriyle|harfleri ile|ekiyle|hecesiyle) (?:biten|sonlanan) "
        + _N + _LANGW + _N2 + _WORDS + _VERB + r"$"),
    re.compile(r"^(?:list )?(?:(?P<n>\d{1,3}) )?(?:(?P<lang>english|turkish) )?words ending (?:with|in) "
               + _X + r"$"),
]
_P_ANAGRAM = [
    _rx(r"^anagram(?:ı|lar|ları)? ?:? " + _X + r"$"),
    _rx(r"^" + _X + r" (?:kelimesinin |sözcüğünün )?anagram(?:ı|ları)" + _VERB + r"$"),
    _rx(r"^" + _X + r" harflerinden (?:hangi )?(?:kelime|sözcük)(?:ler)?(?: türet| üret| bul| çıkar| yap| olur"
        r"| yazılır| türetir misin| bulur musun)?$"),
    _rx(r"^" + _X + r" harfleriyle (?:kelime|sözcük)(?:ler)?(?: türet| üret| bul| yap| yaz)?$"),
    re.compile(r"^anagrams? (?:of|for) " + _X + r"$"),
]
_P_LANG = [
    _rx(r"^" + _X + r" (?:kelimesi |sözcüğü )?hangi dil(?:de|den|in kelimesi|e ait)$"),
    _rx(r"^" + _X + r" (?:kelimesi |sözcüğü )?(?:türkçe|ingilizce) (?:mi|mı)(?: yoksa (?:türkçe|ingilizce) (?:mi|mı))?$"),
    _rx(r"^" + _X + r" hangi (?:programlama )?dil(?:ler)?(?:de|inde|lerde) (?:var|kullanılır|geçer|kullanılıyor)$"),
    _rx(r"^" + _X + r" hangi dillerde$"),
]
_P_COMPLETE = [_rx(r"^(?:kelime tamamla|tamamla|otomatik tamamla|kelimeyi tamamla) ?:? " + _X + r"$")]

# "X nasıl yazılır" bir yazım sorusu değil, içerik/kod sorusu olabilir: bunlarda None.
_NOT_SPELLING = set("""
dilekçe mektup özgeçmiş cv makale şiir hikaye hikâye öykü roman rapor tez deneme kompozisyon
mail eposta posta senaryo şarkı kitap blog özet tutanak sözleşme ilan metin yazı kod program
algoritma fonksiyon döngü sınıf dizi değişken metot metod method liste sözlük class function loop
script betik uygulama site sayfa oyun test readme dokümantasyon belge tarif cümle paragraf
denklem formül çek senet fatura teklif dua not yorum açıklama
python java javascript typescript kotlin swift rust go golang php ruby dart lua luau gdscript
julia perl scala haskell elixir clojure fsharp zig nim vbnet fortran pascal assembly sql bash
powershell batch html css json xml yaml markdown latex regex c cpp csharp
""".split())
_NOT_SPELLING_F = {fold_word(w) for w in _NOT_SPELLING}
_LANG_WORDS = {"python", "java", "javascript", "typescript", "kotlin", "swift", "rust", "go", "golang",
               "php", "ruby", "dart", "lua", "luau", "gdscript", "julia", "perl", "scala", "haskell",
               "elixir", "clojure", "zig", "nim", "fortran", "pascal", "sql", "bash", "powershell",
               "html", "css", "c", "cpp", "csharp", "r"}


def _clean_x(raw: str) -> str:
    """Yakalanan kelimeyi temizler: tırnaklar ve kesme işaretinden sonraki ek atılır."""
    x = raw.strip("\"“”«»`")
    if x[:1] in "'‘":
        x = x[1:]
    x = re.split(r"['’]", x, maxsplit=1)[0]
    x = x.strip("\"“”«»`'‘’.,;:!?")
    if not re.match(r"^[^\W\d][\w-]*$", x) or len(x) > 40:
        return ""
    return x


def _fmt_int(n: int) -> str:
    return "{:,}".format(n).replace(",", ".")


def _describe(wi: WordInfo) -> str:
    parts = []
    for lg in wi.langs:
        if lg == "code":
            names = [LANG_NAMES.get(t, t) for t in wi.tags if t in LANG_NAMES]
            parts.append("programlama terimi" + (" (" + ", ".join(names[:12])
                                                 + (" …" if len(names) > 12 else "") + ")" if names else ""))
        else:
            parts.append(_LANG_LABEL.get(lg, lg))
    s = " + ".join(parts)
    if wi.generated:
        s += ", kurallı üretilmiş çekim"
    return s


def _words_line(ws: List[str]) -> str:
    return ", ".join(ws)


def _reply(text: str, state: Optional[dict], kind: str, word: str = "") -> Reply:
    if isinstance(state, dict):
        state["vocab.last"] = {"kind": kind, "word": word}
    return Reply(text=text, source="vocab")


def _stats_reply(state: Optional[dict]) -> Reply:
    st = _get()
    if not st.words:
        return _reply("Sözlük dosyası yüklenemedi (`nexus/data/vocab60k.tsv.gz`). "
                      "Yeniden üretmek için: `python tools/build_vocab.py`", state, "stats")
    s = st.counts
    gen = s.get("tr_gen", 0)
    tr_line = "- **Türkçe:** %s kelime" % _fmt_int(s["tr"])
    if gen:
        tr_line += " (%s tanesi gerçek metinlerden, %s tanesi kurallı üretilmiş çekim)" % (
            _fmt_int(s["tr"] - gen), _fmt_int(gen))
    else:
        tr_line += " (bu bilgisayardaki gerçek Türkçe arayüz metinlerinden)"
    text = "\n".join([
        _total_line(),
        "",
        "**Temel sözlük: %s kelime**" % _fmt_int(s["total"]),
        "",
        tr_line,
        "- **İngilizce:** %s kelime (sıklık sırasıyla)" % _fmt_int(s["en"]),
        "- **Programlama terimi:** %s ad (35 dilin anahtar kelimeleri ve yerleşik adları; "
        "ayrıca %s İngilizce kelime aynı zamanda kod terimi)" % (
            _fmt_int(s["code"]), _fmt_int(max(s["code_any"] - s["code"], 0))),
        "",
        "_Yazım önerisi, kelime tamamlama, anagram ve dil tanıma için kullanıyorum. "
        "Örnek: \"merhba nasıl yazılır\", \"ka ile başlayan kelimeler\", \"anagram: kitap\"._",
    ])
    wb = _wordbank_line()
    if wb:
        text += "\n\n" + wb
    return _reply(text, state, "stats")


def _total_line() -> str:
    t = total_words()
    if not t.get("ek"):
        return "**Sözlüğümde tam %s kelime var.**" % _fmt_int(t["temel"])
    parts = ["**Toplam %s farklı kelime biliyorum.**" % _fmt_int(t.get("toplam_farklı") or
                                                                (t["temel"] + t["ek"] + t.get("banka", 0)))]
    parts.append("")
    parts.append("- **Temel sözlük:** %s · **Kelime bankası:** %s · **Ek sözlük (1.5.0):** %s yeni kelime" % (
        _fmt_int(t["temel"]), _fmt_int(t.get("banka", 0)), _fmt_int(t["ek"])))
    parts.append("  - ek sözlüğün kaynakları: %s Vosk Türkçe, %s Vosk İngilizce, %s Türkçe Vikipedi kelimesi" % (
        _fmt_int(t.get("vosk_tr", 0)), _fmt_int(t.get("vosk_en", 0)), _fmt_int(t.get("vikipedi", 0))))
    if t.get("çekim"):
        parts.append("- **Kurallı Türkçe çekim (1.5.0):** %s yeni kelime biçimi — %s fiil ve %s isim kökünden "
                     "(gerçek kökler Vikipedi'den; ör. *kitaplarımızdan, geldiğimde, okuyamıyorum, evdeyken*)" % (
                         _fmt_int(t["çekim"]), _fmt_int(t.get("çekim_fiil", 0)), _fmt_int(t.get("çekim_isim", 0))))
    return "\n".join(parts)


def _wordbank_line() -> str:
    """1.4.3'ten gelen sıkıştırılmış Türkçe kelime bankası (nexus/wordbank.py) varsa özeti."""
    try:
        from . import wordbank
        st = wordbank.stats()
    except Exception:
        return ""
    if not st.get("kelime"):
        return ""
    return ("Ayrıca **%s kayıtlı Türkçe kelime bankası** var (Vikisözlük kaynaklı, %s kök, %s parça; "
            "diskte sıkıştırılmış durur, ihtiyaç oldukça okunur)." % (
                _fmt_int(int(st["kelime"])), _fmt_int(int(st.get("kök", 0))), st.get("parça", 0)))


def _lookup_reply(x: str, state: Optional[dict]) -> Reply:
    wi = info(x)
    big = big_lookup(x) if wi is None else None
    if wi is not None:
        text = "**Evet**, “%s” sözlüğümde var — %s, sıklık sırası **#%s**." % (
            wi.word, _describe(wi), _fmt_int(wi.rank))
    elif big is not None:
        extra = " — Vikipedi'de **%s** kez geçiyor" % _fmt_int(big[2]) if big[1] == "w" else ""
        text = "**Evet**, “%s” büyük sözlüğümde var (%s)%s." % (big[0], _SRC_LABEL.get(big[1], big[1]), extra)
    elif form_lookup(x) is not None:
        text = "**Evet**, “%s” kurallı bir Türkçe çekim — %s." % (tr_lower(x), _form_desc(form_lookup(x)))
    else:
        sug = suggest(x, 5)
        text = "**Hayır**, “%s” sözlüğümde yok." % x
        if sug:
            text += "\n\nŞunu mu demek istediniz: " + ", ".join("**%s**" % s for s in sug) + "?"
    return _reply(text, state, "lookup", x)


def _spell_reply(x: str, state: Optional[dict]) -> Reply:
    wi = info(x)
    if wi is None and big_lookup(x) is not None:
        big = big_lookup(x)
        return _reply("“%s” **doğru yazılmış** — büyük sözlüğümde var (%s)." % (
            big[0], _SRC_LABEL.get(big[1], big[1])), state, "spell", x)
    if wi is None and form_lookup(x) is not None:
        return _reply("“%s” **doğru yazılmış** — kurallı Türkçe çekim: %s." % (
            tr_lower(x), _form_desc(form_lookup(x))), state, "spell", x)
    if wi is not None:
        text = "“%s” **doğru yazılmış** — sözlükte var (%s)." % (wi.word, _describe(wi))
        alts = [s for s in suggest(x, 4) if s != wi.word]
        if alts:
            text += "\n\nTürkçe harfli benzer yazım: " + ", ".join("**%s**" % a for a in alts)
        return _reply(text, state, "spell", x)
    sug = suggest(x, 5)
    if not sug:
        text = ("“%s” sözlüğümde yok ve yakın bir yazım da bulamadım. "
                "Özel ad, yeni bir terim ya da çekimli bir biçim olabilir." % x)
    else:
        text = "“%s” sözlüğümde yok. Doğru yazımı büyük olasılıkla: **%s**" % (x, sug[0])
        if len(sug) > 1:
            text += "\n\nDiğer olasılıklar: " + ", ".join(sug[1:])
    return _reply(text, state, "spell", x)


def is_word_question(text: str) -> bool:
    """Mesaj bir yazım/kelime sorusu mu ("X mi Y mi doğru", "X nasıl yazılır", "X kelimesi var mı")?
    Böyle sorularda yazım düzeltici soruyu değiştirmemeli."""
    t = _prep(text)
    return bool(t) and any(rx.match(t) for group in (_P_CHOICE, _P_SPELL, _P_LOOKUP, _P_CHECK) for rx in group)


def _choice_reply(x: str, y: str, state: Optional[dict]) -> Reply:
    ix, iy = info(x), info(y)
    kx, ky = ix is not None or contains_any(x), iy is not None or contains_any(y)
    if kx != ky:
        good, bad = (x, y) if kx else (y, x)
        wi = ix if kx else iy
        fa = form_lookup(good) if wi is None and big_lookup(good) is None else None
        why = " (kurallı çekim: %s)" % _form_desc(fa) if fa else ""
        return _reply("Doğrusu **%s**%s. (“%s” sözlüğümde yok.)" % (wi.word if wi else tr_lower(good), why, bad),
                      state, "choice", x)
    if kx and ky and not (ix and iy):
        return _reply("İkisi de doğru yazılmış Türkçe biçimler: **%s** ve **%s**. Anlama göre ikisi de "
                      "kullanılabilir." % (tr_lower(x), tr_lower(y)), state, "choice", x)
    if ix and not iy:
        text = "Doğrusu **%s**. (“%s” sözlüğümde yok.)" % (ix.word, y)
    elif iy and not ix:
        text = "Doğrusu **%s**. (“%s” sözlüğümde yok.)" % (iy.word, x)
    elif ix and iy:
        text = ("İkisi de sözlüğümde var: **%s** (%s) ve **%s** (%s). Anlama göre ikisi de doğru olabilir."
                % (ix.word, _describe(ix), iy.word, _describe(iy)))
    else:
        sx, sy = suggest(x, 1), suggest(y, 1)
        cands = [s for s in sx + sy if s]
        text = "İkisini de sözlüğümde bulamadım."
        if cands:
            text += " En yakın doğru yazım: " + ", ".join("**%s**" % c for c in dict.fromkeys(cands))
    return _reply(text, state, "choice", x)


def _check_reply(t: str, state: Optional[dict]) -> Optional[Reply]:
    words = [w for w in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", t)]
    if not words:
        return None
    rows = []
    for w in words:
        base = _split_apos(w)[0]
        if len(base) < 2 or contains(base) or _analyzable(base) or form_lookup(base) is not None:
            continue
        sug = suggest(base, 3)
        rows.append("- **%s** → %s" % (base, ", ".join(sug) if sug else "_öneri yok_"))
    if not rows:
        text = "Yazım denetimi: bilinmeyen kelime bulamadım (%d kelime kontrol edildi)." % len(words)
    else:
        text = "**Yazım denetimi** — sözlükte olmayan kelimeler:\n\n" + "\n".join(rows[:30])
    return _reply(text, state, "check")


def _lang_code(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    name = fold_word(name)
    return {"turkce": "tr", "turkish": "tr", "ingilizce": "en", "english": "en",
            "kod": "code", "programlama": "code"}.get(name)


def _list_reply(kind: str, x: str, n: Optional[str], lang_name: Optional[str],
                state: Optional[dict]) -> Optional[Reply]:
    limit = min(int(n), 100) if n else 20
    lang = _lang_code(lang_name)
    if kind == "starts":
        ws = starts_with(x, limit, lang)
        head = "“%s” ile başlayan" % x
    else:
        ws = ends_with(x, limit, lang)
        head = "“%s” ile biten" % x
    label = {"tr": " Türkçe", "en": " İngilizce", "code": " kod"}.get(lang or "", "")
    if not ws:
        return _reply("Sözlüğümde %s%s kelime bulamadım." % (head, label), state, kind, x)
    text = "**%s%s kelimeler** (sıklığa göre, %d tane):\n\n%s" % (head, label, len(ws), _words_line(ws))
    return _reply(text, state, kind, x)


def _anagram_reply(x: str, state: Optional[dict]) -> Reply:
    exact = anagrams(x, 20)
    sub = [w for w in subwords(x, 30) if w not in exact]
    lines = ["**“%s” harflerinden kelimeler**" % x, ""]
    lines.append("- **Tam anagram:** " + (_words_line(exact) if exact else "_yok_"))
    lines.append("- **Daha kısa kelimeler:** " + (_words_line(sub[:30]) if sub else "_yok_"))
    return _reply("\n".join(lines), state, "anagram", x)


def _lang_reply(x: str, state: Optional[dict]) -> Reply:
    wi = info(x)
    if wi is not None:
        if wi.langs == ("code",):
            names = [LANG_NAMES.get(t, t) for t in wi.tags if t in LANG_NAMES]
            text = "“%s” bir **programlama terimi**: %s." % (wi.word, ", ".join(names) or "—")
        elif len(wi.langs) > 1:
            text = "“%s” birden çok dilde geçiyor: **%s**." % (wi.word, _describe(wi))
        else:
            text = "“%s” → **%s** kelime (sıklık sırası #%s)." % (wi.word, _describe(wi), _fmt_int(wi.rank))
        return _reply(text, state, "lang", x)
    guess = language_of(x)
    if guess in _LANG_LABEL:
        text = "“%s” sözlüğümde yok; yapısına bakarak tahminim: **%s**." % (x, _LANG_LABEL[guess])
    else:
        text = "“%s” sözlüğümde yok ve dilini kestiremiyorum." % x
    return _reply(text, state, "lang", x)


def _complete_reply(x: str, state: Optional[dict]) -> Reply:
    ws = complete(x, 15)
    if not ws:
        return _reply("“%s” ile başlayan bir kelime bulamadım." % x, state, "complete", x)
    return _reply("**“%s” için tamamlamalar:** %s" % (x, _words_line(ws)), state, "complete", x)


def _num(m: "re.Match[str]") -> Optional[str]:
    d = m.groupdict()
    return d.get("n") or d.get("n2")


def _prep(text: str) -> str:
    t = (text or "").replace("’", "'").replace("‘", "'").replace("“", "\"").replace("”", "\"")
    t = re.sub(r"\s+", " ", tr_lower(t)).strip()
    return t.rstrip(" ?!.…").strip()


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Sözlük sorularını yanıtlar; başka her şey için None (sözlük yüklenmez)."""
    if not text or len(text) > 300 or "\n" in text.strip():
        return None
    t = _prep(text)
    if not t:
        return None
    for rx in _P_STATS:
        if rx.search(t):
            return _stats_reply(state)
    for rx in _P_CHECK:
        m = rx.match(t)
        if m:
            payload = re.split(r":", text, maxsplit=1)
            return _check_reply(payload[1] if len(payload) > 1 else m.group("t"), state)
    for rx in _P_CHOICE:
        m = rx.match(t)
        if m:
            x, y = _clean_x(m.group("x")), _clean_x(m.group("y"))
            if x and y and x != y:
                return _choice_reply(x, y, state)
    for rx in _P_LOOKUP:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            if x and len(x) >= 2:
                return _lookup_reply(x, state)
            return None
    for rx in _P_SPELL:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            if not x or len(x) < 2 or fold_word(tr_lower(x)) in _NOT_SPELLING_F:
                return None
            if "nasıl yazıl" in t or "nasil yazil" in fold_word(t):
                wi = info(x)
                if wi is not None and "code" in wi.langs:
                    return None            # "for nasıl yazılır": kod sorusu
            return _spell_reply(x, state)
    for rx in _P_STARTS:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            return _list_reply("starts", x, _num(m), m.group("lang"), state) if x else None
    for rx in _P_ENDS:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            return _list_reply("ends", x, _num(m), m.group("lang"), state) if x else None
    for rx in _P_ANAGRAM:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            if x and len(_letters(x)) >= 3 and len(x) <= 16:
                return _anagram_reply(x, state)
            return None
    for rx in _P_LANG:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            if not x or len(x) < 2 or fold_word(x) in _LANG_WORDS or x in ("bu", "şu", "o", "bunu", "kod"):
                return None
            return _lang_reply(x, state)
    for rx in _P_COMPLETE:
        m = rx.match(t)
        if m:
            x = _clean_x(m.group("x"))
            return _complete_reply(x, state) if x else None
    return None
