"""nexus/turkform.py — kurallı Türkçe çekim: gerçek köklerden üretilen kelime biçimlerini tanır.

Gerçek Türkçe isim ve fiil kökleri (Vikipedi'de görülmüş) `nexus/data/forms/stems.tsv.gz` içindedir.
Her köke, Türkçe ses kurallarına (ünlü uyumu, sert ünsüz benzeşmesi, kaynaştırma harfleri) göre
çekim ekleri eklenerek biçimler oluşur: kitap → kitaplarımızdan, kitapta, kitabını ...;
gel → geldik, gelmiyorduk, geliyorsun, gelecekmiş ... Düzensiz ya da yumuşamalı yerlerde
(kitap → kitab-ı, git → gid-iyor, gel → gel-ir / al → al-ır) yalnız Vikipedi'de gerçekten görülmüş
taban biçimi kullanılır.

Biçimler dosyaya yazılmaz: kelime sorulunca kök + ek olarak anında kontrol edilir (bellekte yalnız
kökler ve tabanlar, ~10 MB). Tanınan biçimlerin sayısı `tools/build_forms.py` ile tam sayılır.
Dürüst not: biçimlerin hepsi dilbilgisel olarak doğrudur ama hepsi günlük dilde kullanılmaz.
"""

from __future__ import annotations

import gzip
import json
import threading
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

_DIR = Path(__file__).resolve().parent / "data" / "forms"
_STEMS = _DIR / "stems.tsv.gz"
_META = _DIR / "metadata.json"

VOWELS = set("aeıioöuüâîû")
BACK = set("aıouâû")
ROUND = set("oöuü")
HARD = set("fstkçşhp")

# ---------------------------------------------------------------------- ek kalıpları
# Harfler: A = a/e · I = ı/i/u/ü · U = u/ü · D = d/t · C = c/ç
#          Y = (ünlüden sonra) y · N = (ünlüden sonra) n · S = (ünlüden sonra) s · diğerleri olduğu gibi.
# İsim ek zincirleri sistematik kurulur: (çoğul) + (iyelik) + (hâl) + (ek-fiil).
_POSS_C = ["Im", "In", "I", "ImIz", "InIz"]          # ünsüzden sonra (kitaplar-ım, kitab-ım)
_POSS_V = ["m", "n", "SI", "mIz", "nIz"]             # ünlüden sonra (araba-m, araba-sı)
_CASES = ["", "NA", "NI", "NDA", "NDAn", "NIn", "YlA", "NDAki", "NInki"]
_COPS = ["", "DIr", "YDI", "YmIş", "YsA", "Yken"]
_LOC_PERSON = ["YIm", "sIn", "YIz", "sInIz", "YDIm", "YDIn", "YDIk", "YDInIz", "YmIşIm", "YmIşIz"]


def _chain(prefix: str, possessives: List[str], cops: bool = True) -> List[str]:
    out = []
    for poss in [""] + possessives:
        for case in _CASES:
            for cop in (_COPS if cops else [""]):
                if case == "NI" and cop:
                    continue                     # belirtme hâli ek-fiil almaz (kitabımıdır ✗)
                if not prefix and not poss:
                    continue                     # yalın tekil hâller ayrıca
                out.append(prefix + poss + case + cop)
    return out


# Ek-fiil kişi ekleri (öğretmen-im, doktor-sun, hasta-yız, çocuk-tum ...)
_PERSON = ["sIn", "sInIz", "YDIm", "YDIn", "YDIk", "YDInIz", "YmIşIm", "YmIşsIn", "YmIşIz", "YmIşsInIz",
           "YsAm", "YsAn", "YsAk", "YsAnIz", "DIrlAr", "YDIlAr", "YmIşlAr"]
_PERSON_V = ["YIm", "YIz"]                            # hasta-yım (ünsüzle bitende iyelikle aynı: çocuğum)
_KI_CASES = ["NA", "NI", "NDA", "NDAn", "NIn", "lAr", "lArI", "lArA", "lArDAn"]
_KI = [pre + p + "NInki" + c for pre in ["lAr", ""] for p in _POSS_C for c in _KI_CASES]   # kitabımınkine
_KI_V = [p + "NInki" + c for p in _POSS_V for c in _KI_CASES]                              # arabamınkine
_ADJ = []                                             # evsizler-e, susuzluğ-u, evlilerin ...
for _h in ("sIz", "lI"):
    for _c in ["lArIn", "lArDA", "lArlA", "lArIndAn", "lArInA", "lArInI", "YI", "YA", "DAn", "NIn",
               "sIn", "YIm", "YIz", "sInIz", "YDIm", "YDIk", "YmIş", "YsA", "Yken", "lArDIr"]:
        _ADJ.append(_h + _c)
for _c in ["", "I", "A", "tAn", "lA", "tA", "lAr", "lArI", "Im", "ImIz", "InIn", "InI", "InA",
           "IndA", "IndAn", "IylA", "DIr", "lArDAn"]:
    _ADJ.append("sIzlI" + ("ğ" if _c[:1] in ("I", "A") else "k") + _c)

NOUN_ANY = _chain("lAr", _POSS_C) + ["DA" + p for p in _LOC_PERSON] + _PERSON + \
    ["lAr" + p for p in ["Iz", "DIk", "YmIşIz", "YsAk", "DIm", "sInIz"]] + _ADJ + (
    "DA DAn DAki DAkilAr DAkini DAkinin DAkinA DAkindAn DAydI DAymIş DAysA DAyken DAdIr DAnDIr DAnDI "
    "DAnsA DAnmIş DIr YDI YmIş YsA Yken sIz sIzlAr sIzlArI sIzlIk sIzlIğI sIzDIr sIzDI lI lIlAr "
    "lIlArI lIlArA lIlArDAn lIDIr lIydI"
).split()
NOUN_CONS_ONLY = ["lA", "lAydI", "lAymIş", "lAysA", "lAdIr"]                     # kitapla
NOUN_VOWEL_ONLY = ["YA", "YI", "NIn", "YlA", "YAdIr", "YAydI", "YAysA", "NInki"] + _chain("", _POSS_V) + \
    _PERSON_V + _KI_V + [p + c for p in _POSS_V + ["lArIm", "lArIn", "lArImIz", "lArInIz"] for c in ("sIn", "sInIz")]
NOUN_VSTEM = ["A", "I", "In", "AdIr", "AydI", "AymIş", "AysA", "Inki"] + _chain("", _POSS_C) + _PERSON_V + \
    [k for k in _KI if not k.startswith("lAr")] + [p + c for p in _POSS_C for c in ("sIn", "sInIz")]
# Fiil kökü + ünsüzle başlayan ekler (gel-di, gel-miş, gel-me-si-nden, gel-diğ-im-de ...)
_VERB_CORE = (
    "DI DIm DIn DIk DInIz DIlAr DIysA DIysAm DIysAn DIysAk DIysAnIz DIlArsA mIş mIşIm mIşsIn mIşIz "
    "mIşsInIz mIşlAr mIştI mIştIm mIştIn mIştIk mIştInIz mIşlArDI mIştIr mIşsA mIşsAm mIşken "
    "mAlI mAlIyIm mAlIsIn mAlIyIz mAlIsInIz mAlIlAr mAlIydI mAlIydIm mAlIydIn mAlIydIk mAlIydInIz "
    "mAlIdIr mAlIymIş mIşlArDIr mIşlArsA mIşsAk mIşsAnIz mIşsInIzDIr sA sAm sAn sAk sAnIz sAlAr sAydI sAydIm sAydIn sAydIk sAydInIz sAlArDI sIn "
    "sInlAr mAk mAktA mAktAydI mAktAdIr mAktAn mAktAyIm mAktAsIn mAktAyIz mAktAsInIz mAktAlAr mAklA "
    "mAktIr mAksA mAyA mAyI mAdAn DIkçA DIktAn mIşçAsInA mAktAdIrlAr mAktAydIlAr"
).split()
_VERB_NEG = (
    "mAdI mAdIm mAdIn mAdIk mAdInIz mAdIlAr mAdIysA mAmIş mAmIşlAr mAmIştI mAmIştIm mAmIştIk "
    "mAmIşIm mAyAcAk mAyAcAklAr mAyAcAktI mAyAcAğIm mAyAcAğIz mAyAcAksIn mAyAcAksInIz mIyor "
    "mIyorUm mIyorsUn mIyorUz mIyorsUnUz mIyorlAr mIyordU mIyordUm mIyordUn mIyordUk mIyordUnUz "
    "mIyorsA mIyormUş mIyorken mAz mAzlAr mAzdI mAzsA mAm mAzsIn mAyIz mAzsInIz mAsAydI mAsAm "
    "mAsAn mAsAk mAyIn mAmAlI mAmAlIydI mAyAlIm mAsIn mAsInlAr mAyIp mAyAn mAyAnlAr mAyAnlArI "
    "mAyArAk mAyIncA mAmAsI mAmAsInI mAmAsInA mAmAsIndAn mAmAsIylA mAmAk mAmAktA mAdIkçA mAyAcAğI "
    "mAyAcAğInI mAyAcAğIndAn mAyAcAklArInI mAyAcAkmIş mAyAcAksA mAyAcAklArDI mAzlIk mAzlIktAn "
    "mAksIzIn mAmIşsA mAmIşlArDIr mAmAktAdIr"
).split()
_VNOUN = ["mA" + p for p in ["lAr", "lArI", "lArInI", "lArInA", "lArIndA", "lArIndAn", "lArInIn",
                              "lArIylA", "SI", "SInI", "SInA", "SIndA", "SIndAn", "SInIn", "SIylA",
                              "SIdIr", "SIydI", "m", "mI", "mA", "mDAn", "mIn", "n", "nI", "nA", "nDAn",
                              "nIn", "mIz", "mIzI", "mIzA", "mIzDAn", "mIzIn", "nIz", "nIzI", "nIzA",
                              "nIzDAn", "nIzIn", "DA", "DAn", "YI", "YA", "lI", "DIr", "sIz"]]
_PART = []
for _head in ("DIğ", "mAdIğ"):                  # geldiğim, gelmediğinde ...
    for _p in ["Im", "In", "I", "ImIz", "InIz"]:
        for _c in ["", "NA", "NI", "NDA", "NDAn", "NIn", "YlA", "NDAki"]:
            _PART.append(_head + _p + _c)
for _head in ("DIk", "mAdIk"):                  # geldikleri, yaptıklarımızdan ...
    for _c in ["lArI", "lArInI", "lArInA", "lArIndA", "lArIndAn", "lArInIn", "lArIylA", "çA", "tAn"]:
        _PART.append(_head + _c)
    for _p in ["lArIm", "lArIn", "lArImIz", "lArInIz"]:
        for _c in ["", "NA", "NI", "NDA", "NDAn", "NIn", "YlA", "DIr"]:
            _PART.append(_head + _p + _c)
VERB_STEM = _VERB_CORE + _VERB_NEG + _VNOUN + _PART
VERB_ABIL = [p for p in _VERB_CORE if not p.startswith("mA")] + ["mAk", "mAktA", "mAktAdIr"] + \
    [p for p in _VNOUN if p.startswith("mASI") or p.startswith("mAs")] + \
    [p for p in _PART if p.startswith("DI")]
# Ünlüyle başlayan ekler, ünlü tabanına (gid-ip, ed-en, oku-y-arak, gel-eme-di ...)
_VAN = ["YAn" + c for c in ["", "lAr", "lArI", "lArA", "lArDA", "lArDAn", "lArIn", "lArlA", "lArDIr",
                             "I", "A", "DA", "DAn", "In", "lA", "DIr", "YDI", "lArDI", "lArIndAn",
                             "lArInA", "lArInI", "lArIn"]]
_VCAN = ("YAmA YAmAdI YAmAdIm YAmAdIn YAmAdIk YAmAdInIz YAmAdIlAr YAmAz YAmAm YAmAzsIn YAmAyIz "
         "YAmAzsInIz YAmAzlAr YAmAzdI YAmIyor YAmIyorUm YAmIyorsUn YAmIyorUz YAmIyorlAr YAmIyordU "
         "YAmAyAcAk YAmAyAcAklAr YAmAyAcAktI YAmAmIş YAmAmIştI YAmAsI YAmAsInI YAmAyAn YAmAyAnlAr "
         "YAmAdAn YAmAyIncA YAmAdIğI YAmAdIğInI YAmAdIğIndAn YAmAdIklArI").split()
VERB_VOWEL = ["YIp", "YIncA", "YIncAyA", "YArAk", "YAlI", "YIn", "YInIz", "YAyIm", "YAlIm", "YAsI", "YIş",
              "YIşI", "YIşInI", "YIşIndA", "YIşIndAn"] + _VAN + _VCAN
VERB_PROG = ("um sun uz sunuz lar du dum dun duk dunuz dular sa sam san sak sanız salar muş muşum "
             "muşsun muşuz muşsunuz muşlar ken lardı larsa larmış durlar dur sunuzdur").split()           # geliyor + ...
VERB_FUT = ("lAr sIn sInIz tI tIm tIn tIk tInIz lArDI sA sAm sAn sAk mIş mIşIm ken lArmIş tIr lArI "
            "lArInI lArIndA lArA lArIndAn lArInIn lArIm lArImI lArImIz lArImIzI lArImIzA lArInIz "
            "lArInIzI ~Im ~Iz ~I ~InI ~ImIz ~InIz ~ImI ~ImIzI ~InDAn ~InA ~ImDAn "
            "~ImIzDAn ~IndA ~ImIzA ~InIzI ~ImA ~InIn ~ImIzIn ~InIzA ~InIzDAn ~IylA lArDIr").split()                          # gelecek + ...
VERB_AOR = ("Im sIn Iz sInIz lAr DI DIm DIn DIk DInIz lArDI sA sAm sAn sAk sAnIz mIş mIşIm ken lArsA "
            "DIr lArmIş lArDIr").split()

BASE_PATTERNS = {"n": NOUN_ANY, "nc": NOUN_CONS_ONLY, "nv": NOUN_VOWEL_ONLY, "ns": NOUN_VSTEM,
                 "v": VERB_STEM, "vb": VERB_ABIL, "vv": VERB_VOWEL, "vp": VERB_PROG, "vf": VERB_FUT,
                 "va": VERB_AOR}
BASE_KIND = {"n": "isim", "nc": "isim", "nv": "isim", "ns": "isim", "v": "fiil", "vb": "fiil",
             "vv": "fiil", "vp": "fiil", "vf": "fiil", "va": "fiil"}


def harmony_of(s: str) -> Tuple[bool, bool]:
    """(kalın mı, yuvarlak mı) — son ünlüye göre."""
    for ch in reversed(s):
        if ch in VOWELS:
            return ch in BACK, ch in ROUND
    return False, False


def realize(base: str, pattern: str, back: bool, rnd: bool) -> str:
    """Tabana ek kalıbını Türkçe ses kurallarıyla ekler."""
    out = base
    if pattern.startswith("~"):              # gelecek -> geleceğ-im (k yumuşar)
        out = out[:-1] + {"k": "ğ", "p": "b", "ç": "c", "t": "d"}.get(out[-1], out[-1])
        pattern = pattern[1:]
    for ch in pattern:
        prev = out[-1]
        if ch == "A":
            out += "a" if back else "e"
        elif ch == "I":
            out += ("u" if rnd else "ı") if back else ("ü" if rnd else "i")
        elif ch == "U":
            out += "u" if back else "ü"
        elif ch == "D":
            out += "t" if prev in HARD else "d"
        elif ch == "C":
            out += "ç" if prev in HARD else "c"
        elif ch in "YNS":
            if prev in VOWELS:
                out += {"Y": "y", "N": "n", "S": "s"}[ch]
        else:
            out += ch
        last = out[-1]
        if last in VOWELS:
            back, rnd = last in BACK, last in ROUND
    return out


# ---------------------------------------------------------------------- kök tablosu
Entry = Tuple[str, str, bool, bool, int]       # (taban, tür, kalın, yuvarlak, kalıp sınırı)


class _Table:
    def __init__(self) -> None:
        # önek -> bu önekle başlayan biçimleri üreten tabanlar (yumuşayan gelecek tabanları
        # "gelecek" ayrıca "gelece" önekiyle de dizinlenir: geleceğim)
        self.index: Dict[str, List[Entry]] = {}
        self.count = 0
        self.maxlen = 0
        try:
            raw = gzip.decompress(_STEMS.read_bytes()).decode("utf-8")
        except OSError:
            return
        for line in raw.split("\n"):
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 4:
                continue
            base, btype, harm, limit = parts[0], parts[1], parts[2], int(parts[3] or 0)
            entry = (base, btype, harm[0] == "1", harm[1] == "1", limit)
            self.index.setdefault(base, []).append(entry)
            if btype == "vf":
                self.index.setdefault(base[:-1], []).append(entry)
            self.count += 1
            self.maxlen = max(self.maxlen, len(base))


_LOCK = threading.Lock()
_TABLE: Optional[_Table] = None


def _table() -> _Table:
    global _TABLE
    if _TABLE is None:
        with _LOCK:
            if _TABLE is None:
                _TABLE = _Table()
    return _TABLE


def unload() -> None:
    global _TABLE
    with _LOCK:
        _TABLE = None
    _suffix_sets.cache_clear()


def forms_of(base: str, btype: str, back: bool, rnd: bool, limit: int = 0) -> List[str]:
    """Bir tabandan üretilen biçimler (kalıp sırasıyla)."""
    pats = BASE_PATTERNS[btype]
    if limit:
        pats = pats[:limit]
    return [realize(base, p, back, rnd) for p in pats]


@lru_cache(maxsize=2048)
def _suffix_sets(btype: str, back: bool, rnd: bool, last: str, limit: int) -> Tuple[frozenset, frozenset]:
    """(normal ekler, son harfi yumuşatan ekler) — tabandan bağımsız: yalnız tür, uyum ve son harfe bağlı."""
    pats = BASE_PATTERNS[btype][:limit] if limit else BASE_PATTERNS[btype]
    dummy = "q" + last
    plain, soft = set(), set()
    for p in pats:
        out = realize(dummy, p, back, rnd)
        if p.startswith("~"):
            soft.add(out[len(dummy) - 1:])        # "ğim" (son harf değişmiş haliyle)
        else:
            plain.add(out[len(dummy):])
    return frozenset(plain), frozenset(soft)


def analyze(word: str) -> Optional[Tuple[str, str, str]]:
    """Kelime kurallı bir biçimse (taban, tür, ek) döner: "kitaplarımızdan" → ("kitap", "n", "larımızdan")."""
    from .textutil import tr_lower
    w = tr_lower((word or "").strip())
    if len(w) < 3 or not w.isalpha():
        return None
    idx = _table().index
    if not idx:
        return None
    for k in range(min(len(w) - 1, _table().maxlen), 1, -1):    # en uzun taban önce
        for base, btype, back, rnd, limit in idx.get(w[:k], ()):
            plain, soft = _suffix_sets(btype, back, rnd, base[-1], limit)
            if w.startswith(base) and w[len(base):] in plain:
                return base, btype, w[len(base):]
            if soft and w.startswith(base[:-1]) and w[len(base) - 1:] in soft:
                return base, btype, w[len(base) - 1:]
    return None


def is_form(word: str) -> bool:
    """Kelime, bilinen bir kökten kurallı çekimle üretilebilen bir biçim mi?"""
    return analyze(word) is not None


def metadata() -> Dict[str, object]:
    try:
        return json.loads(_META.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def stats() -> Dict[str, int]:
    meta = metadata()
    return dict(meta.get("sayılar", {})) if isinstance(meta.get("sayılar"), dict) else {}


def iter_bases() -> Iterator[Entry]:
    seen = set()
    for entries in _table().index.values():
        for e in entries:
            if e not in seen:
                seen.add(e)
                yield e
