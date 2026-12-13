"""nexus/codegen.py — nexus-code'un kod beyni.

135 dil paketinden (`nexus/langs`) kural tabanlı yanıt üretir: dil ve görev algılama,
sabit görev kodları, parametrik döngüler, söz dizimi yardımı, ek örnekler, dil kartı,
karşılaştırma, dil listesi, takip/çeviri, kod dili tahmini ve yerel çalıştırma.
Harici model yok. Giriş noktası: `handle(text, state)`; istek kod değilse None döner.

Paketler başka ajanlar tarafından yazılırken de çalışır: yüklü olmayan dil atlanır.
"""

from __future__ import annotations

import difflib
import math
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

from . import langs
from .artifacts import Artifact, Reply
from .langs import EXTRA_KEYS, SYNTAX_KEYS, TASK_BY_KEY, TASKS, LangPack
from .textutil import fold, tr_lower

__all__ = [
    "LoopSpec", "detect_languages", "detect_language", "detect_task", "parse_loop",
    "guess_language", "handle", "run_code_reply", "run_last", "language_table",
]

SOURCE = "codegen"
LAST_KEY = "codegen.last"        # son üretilen kod: lang, kind, key, code, loop, expected, title
INTENT_KEY = "codegen.intent"    # son yanıtın türü: kind, langs, key
MAX_ABS = 1_000_000              # parametrik döngü sınırı
MAX_TOKENS = 200

_TR_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_APOS = "'’‘`´"
_FENCE_RE = re.compile(r"```.*?(?:```|$)", re.S)
_EXTRA_PUNCT_RE = re.compile(r"[/\\&|=*<>%@$^~_]")


# ===========================================================================
# Türkçe ekler
# ===========================================================================

def _gen_suffixes() -> frozenset:
    """Tetikleyici kelimelerin sonuna gelebilecek kapalı ek kümesi (ASCII'ye indirgenmiş)."""
    out: Set[str] = set()
    cases = ("", "a", "e", "ya", "ye", "na", "ne", "i", "u", "yi", "yu", "ni", "nu", "da", "de",
             "ta", "te", "nda", "nde", "dan", "den", "tan", "ten", "ndan", "nden", "in", "un", "nin",
             "nun", "la", "le", "yla", "yle", "ki", "daki", "deki", "taki", "teki", "ndaki", "ndeki",
             "dir", "dur", "tir", "tur")
    poss = ("", "i", "u", "si", "su", "in", "un", "im", "um", "imiz", "umuz", "iniz", "unuz")
    for plural in ("", "lar", "ler"):
        for po in poss:
            for case in cases:
                s = plural + po + case
                if len(s) <= 9:
                    out.add(s)
    caus = ("", "dir", "dur", "tir", "tur", "t", "il", "ul", "n")
    verb = ("", "ma", "me", "mak", "mek", "an", "en", "yan", "yen", "ar", "er", "ir", "ur", "ip", "up",
            "yip", "yup", "masi", "mesi", "mayi", "meyi", "masini", "mesini", "acak", "ecek", "yacak",
            "yecek", "in", "un", "yin", "yun", "sin", "sun", "sana", "sene", "abilir", "ebilir",
            "yabilir", "yebilir", "iyor", "uyor", "yor", "di", "du", "ti", "tu", "mis", "mus", "ilir",
            "ulur", "ani", "eni", "yani", "yeni", "malari", "meleri", "may", "mey", "mali", "meli")
    for c1 in caus:
        for v in verb:
            s = c1 + v
            if len(s) <= 9:
                out.add(s)
    for bad in ("", "n", "t"):
        out.discard(bad)
    return frozenset(out)


_SUFFIXES = _gen_suffixes()

# Dil adına bitişik gelen ekler: "pythonda", "rustta", "javayla", "kotlinle"
_LANG_SUFFIXES = frozenset((
    "da", "de", "ta", "te", "dan", "den", "tan", "ten", "la", "le", "yla", "yle", "a", "e", "ya",
    "ye", "i", "yi", "u", "yu", "in", "nin", "un", "nun", "daki", "deki", "taki", "teki", "ca",
    "ce", "ci", "cu", "dir", "tir", "dur", "tur", "na", "ne", "nda", "nde", "ndan", "nden",
))
# Zayıf adlara bitişik ekler daha dar tutulur ("goyla", "goda"; "goa" değil)
_WEAK_GLUE = frozenset(("da", "de", "dan", "den", "yla", "yle", "ya", "ye", "daki", "deki",
                        "nun", "nin", "yu", "yi"))


def _tok_ok(tok: str, trig: str, min_len: int = 4) -> bool:
    """Metin parçası tetikleyici parçayla eşleşir mi (kısa olanlar tam, uzunlar ekli de olur)."""
    if tok == trig:
        return True
    if len(trig) < min_len or not tok.startswith(trig):
        return False
    return tok[len(trig):] in _SUFFIXES


def _strip_code(text: str) -> str:
    """Çitli kod bloklarını çıkarır (yapıştırılan kod analizi bozmasın)."""
    return _FENCE_RE.sub(" ", text or "")


def _toks(text: str) -> List[str]:
    return fold(_EXTRA_PUNCT_RE.sub(" ", text or "")).split()[:MAX_TOKENS]


def _has_phrase(toks: Sequence[str], phrase: Sequence[str], loose: bool = True) -> bool:
    m = len(phrase)
    for i in range(len(toks) - m + 1):
        if all((_tok_ok(toks[i + j], phrase[j]) if loose else toks[i + j] == phrase[j])
               for j in range(m)):
            return True
    return False


def _any_prefix(toks: Sequence[str], prefixes: Sequence[str]) -> bool:
    return any(t.startswith(p) for t in toks for p in prefixes)


# ===========================================================================
# Dil adları için Türkçe ekler ve yakın diller
# ===========================================================================

# (bulunma eki, yönelme eki): Python'da / Python'a
_SUFFIX: Dict[str, Tuple[str, str]] = {
    "python": ("da", "a"), "javascript": ("te", "e"), "typescript": ("te", "e"), "java": ("da", "ya"),
    "c": ("de", "ye"), "cpp": ("ta", "a"), "csharp": ("ta", "a"), "go": ("da", "ya"),
    "rust": ("ta", "a"), "kotlin": ("de", "e"), "swift": ("te", "e"), "php": ("de", "ye"),
    "ruby": ("de", "ye"), "dart": ("ta", "a"), "lua": ("da", "ya"), "luau": ("da", "ya"),
    "gdscript": ("te", "e"), "r": ("da", "a"), "julia": ("da", "ya"), "perl": ("de", "e"),
    "scala": ("da", "ya"), "haskell": ("da", "a"), "elixir": ("de", "e"), "clojure": ("da", "a"),
    "fsharp": ("ta", "a"), "zig": ("de", "e"), "nim": ("de", "e"), "vbnet": ("te", "e"),
    "fortran": ("da", "a"), "pascal": ("da", "a"), "assembly": ("de", "ye"), "sql": ("de", "e"),
    "bash": ("te", "e"), "powershell": ("de", "e"), "batch": ("te", "e"),
}

_CLOSE: Dict[str, Tuple[str, ...]] = {
    "python": ("javascript", "ruby", "go"), "javascript": ("typescript", "python", "dart"),
    "typescript": ("javascript", "csharp", "dart"), "java": ("kotlin", "csharp", "scala"),
    "c": ("cpp", "zig", "rust"), "cpp": ("c", "rust", "csharp"), "csharp": ("java", "fsharp", "vbnet"),
    "go": ("rust", "c", "python"), "rust": ("go", "cpp", "zig"), "kotlin": ("java", "scala", "swift"),
    "swift": ("kotlin", "dart", "rust"), "php": ("javascript", "python", "ruby"),
    "ruby": ("python", "elixir", "perl"), "dart": ("kotlin", "typescript", "swift"),
    "lua": ("luau", "python", "javascript"), "luau": ("lua", "typescript", "python"),
    "gdscript": ("python", "luau", "csharp"), "r": ("julia", "python", "sql"),
    "julia": ("python", "r", "fortran"), "perl": ("ruby", "python", "bash"),
    "scala": ("kotlin", "java", "haskell"), "haskell": ("fsharp", "scala", "elixir"),
    "elixir": ("ruby", "clojure", "haskell"), "clojure": ("elixir", "scala", "haskell"),
    "fsharp": ("haskell", "csharp", "scala"), "zig": ("c", "rust", "nim"),
    "nim": ("python", "zig", "rust"), "vbnet": ("csharp", "fsharp", "pascal"),
    "fortran": ("julia", "c", "pascal"), "pascal": ("c", "fortran", "vbnet"),
    "assembly": ("c", "zig", "rust"), "sql": ("python", "r", "bash"),
    "bash": ("powershell", "batch", "python"), "powershell": ("bash", "batch", "csharp"),
    "batch": ("powershell", "bash", "python"),
}

_BACK_VOWELS = "aıou"
_FRONT_VOWELS = "eiöü"
_HARD = "pçtkfhsş"


def _suffixes_for(pack: LangPack) -> Tuple[str, str]:
    if pack.key in _SUFFIX:
        return _SUFFIX[pack.key]
    name = tr_lower(pack.name)
    vowel = next((ch for ch in reversed(name) if ch in _BACK_VOWELS + _FRONT_VOWELS), "a")
    back = vowel in _BACK_VOWELS
    last = name[-1:] if name else "a"
    if last in _BACK_VOWELS + _FRONT_VOWELS:
        return ("da" if back else "de", "ya" if back else "ye")
    loc = ("ta" if back else "te") if last in _HARD else ("da" if back else "de")
    return loc, ("a" if back else "e")


def _loc(pack: LangPack) -> str:
    """'Rust'ta', 'Go'da'"""
    return f"{pack.name}'{_suffixes_for(pack)[0]}"


def _dat(pack: LangPack) -> str:
    """'Rust'a', 'Go'ya'"""
    return f"{pack.name}'{_suffixes_for(pack)[1]}"


def _close_pack(pack: Optional[LangPack], pred: Callable[[LangPack], bool]) -> Optional[LangPack]:
    """`pred`'i sağlayan yakın bir dil (önce akraba diller, sonra yaygınlar)."""
    order: List[str] = list(_CLOSE.get(pack.key, ())) if pack else []
    order += ["python", "javascript", "java", "c", "cpp"]
    seen = {pack.key} if pack else set()
    for key in order:
        if key in seen:
            continue
        seen.add(key)
        p = langs.get(key)
        if p is not None and pred(p):
            return p
    for p in langs.all_packs():
        if p.key not in seen and pred(p):
            return p
    return None


def _suggest_other(pack: LangPack) -> Optional[LangPack]:
    return _close_pack(pack, lambda p: True)


# ===========================================================================
# Dil algılama dizini
# ===========================================================================

# Paketlerde olmayabilecek ama güvenli ek adlar (yalnızca o paket yüklüyse ve ad boştaysa)
_AUG_ALIASES: Dict[str, Tuple[str, ...]] = {
    "javascript": ("java script", "js", "node js", "nodejs", "ecmascript", "vanilla js"),
    "typescript": ("type script",),
    "cpp": ("c++", "cpp", "c plus plus", "cplusplus", "visual c++"),
    "csharp": ("c#", "c sharp", "csharp", "c diyez"),
    "fsharp": ("f#", "f sharp", "fsharp", "f diyez"),
    "vbnet": ("vb net", "vbnet", "visual basic net", "visual basic"),
    "go": ("golang", "go lang"),
    "rust": ("rust lang", "rustlang"),
    "assembly": ("asm", "assembler", "nasm"),
    "powershell": ("pwsh", "power shell"),
    "bash": ("shell script",),
    "sql": ("sql server", "ms sql", "t sql", "pl sql"),
    "gdscript": ("gd script",),
}
# Belirsiz (zayıf) ek adlar: yalnızca kod bağlamında eşleşir
_AUG_WEAK: Dict[str, Tuple[str, ...]] = {
    "python": ("py",), "javascript": ("node",), "typescript": ("ts",), "c": ("c",), "go": ("go",),
    "r": ("r",), "julia": ("julia",), "nim": ("nim",), "vbnet": ("vb", "basic"), "bash": ("sh",),
    "powershell": ("ps",), "batch": ("bat",),
}
# Dil değil, ama içindeki parçalar dil sanılmasın diye "tüketilen" ifadeler
_PROTECTED = ("objective c++", "type c", "usb c", "plan c", "vitamin c", "c vitamini",
              "let s go", "lets go", "go go", "r kare", "c kategori", "c sinifi", "c blok")
_WEAK_NAMES = frozenset(("c", "go", "r", "d", "b"))
# Oyun motoru adları -> betik dili ("godot'ta oyun döngüsü"); "godot nedir" KB'ye kalır
_ENGINE_ALIASES: Dict[str, str] = {"godot": "gdscript", "godot engine": "gdscript", "roblox": "luau",
                                   "roblox studio": "luau"}


@dataclass
class _Mention:
    key: str
    weak: bool
    start: int
    end: int
    alias: str
    glued: str = ""
    engine: bool = False


class _Index:
    """Yüklü paketlerden türetilen ad tablosu ve tahmin ağırlıkları."""

    def __init__(self, packs: List[LangPack], table: Dict[str, Tuple[str, bool]]) -> None:
        self.keys = tuple(p.key for p in packs)
        aliases: Dict[Tuple[str, ...], Tuple[str, bool]] = {}
        for al, (key, weak) in table.items():
            t = tuple(al.split())
            if t:
                aliases.setdefault(t, (key, weak))
        loaded = set(self.keys)
        for key, extra in _AUG_WEAK.items():
            if key in loaded:
                for al in extra:
                    aliases.setdefault(tuple(al.split()), (key, True))
        for p in packs:
            for name in (fold(p.name), p.key):
                t = tuple(name.split())
                if t and t not in aliases:
                    aliases[t] = (p.key, name in _WEAK_NAMES or len(name) < 2)
        for key, extra in _AUG_ALIASES.items():
            if key in loaded:
                for al in extra:
                    aliases.setdefault(tuple(al.split()), (key, False))
        for al in _PROTECTED:
            aliases.setdefault(tuple(al.split()), ("", False))
        self.engine: Set[Tuple[str, ...]] = set()
        for al, key in _ENGINE_ALIASES.items():
            t = tuple(al.split())
            if key in loaded and t not in aliases:
                aliases[t] = (key, True)
            if t in aliases and aliases[t][1]:
                self.engine.add(t)      # paket zayıf ad olarak tanımlasa da motor adı sayılır
        self.aliases = aliases
        self.max_n = max((len(k) for k in aliases), default=1)
        # dil tahmini için ağırlıklar (IDF)
        n = max(1, len(packs))
        kw_df: Dict[str, int] = {}
        bi_df: Dict[str, int] = {}
        self.kw: Dict[str, frozenset] = {}
        self.bi: Dict[str, frozenset] = {}
        for p in packs:
            # tek harfli adlar (sed'in s/p/d komutları gibi) her kodda değişken olarak geçer: tahminde sayılmaz
            kws = frozenset(k for k in p.keywords if len(k) > 1)
            bis = frozenset(b for b in p.builtins if len(b) > 1) - kws
            self.kw[p.key] = kws
            self.bi[p.key] = bis
            for k in kws:
                kw_df[k] = kw_df.get(k, 0) + 1
            for b in bis:
                bi_df[b] = bi_df.get(b, 0) + 1
        self.kw_idf = {k: math.log((n + 1.0) / (d + 0.5)) for k, d in kw_df.items()}
        self.bi_idf = {k: math.log((n + 1.0) / (d + 0.5)) for k, d in bi_df.items()}
        # İmza ağırlığı ayırt ediciliğe göre: başka hiçbir dilin örneklerinde geçmeyen imza 8 puan,
        # bir dilde daha geçen 5, çok dilde geçen ~2 puan alır (135 dilde sabit 2 puan yetmiyordu).
        corpus = {p.key: "\n".join(p.snippets.values()) for p in packs}
        self.sig_w: Dict[Tuple[str, str], float] = {}
        for p in packs:
            for s in p.signatures:
                if s:
                    df = sum(1 for k, text in corpus.items() if k != p.key and s in text)
                    self.sig_w[(p.key, s)] = 2.0 + 6.0 / (1.0 + df)


_IDX_CACHE: Dict[Tuple[Any, ...], _Index] = {}


def _index() -> _Index:
    packs = langs.all_packs()
    table = langs.alias_table()
    sig = (tuple(p.key for p in packs), len(table))
    idx = _IDX_CACHE.get(sig)
    if idx is None:
        if len(_IDX_CACHE) >= 4:
            _IDX_CACHE.clear()
        idx = _IDX_CACHE[sig] = _Index(packs, table)
    return idx


def _scan(toks: Sequence[str], idx: _Index) -> List[_Mention]:
    """Metindeki aday dil adları (en uzun eşleşme kazanır; kelime içinden eşleşmez)."""
    out: List[_Mention] = []
    i, n = 0, len(toks)
    while i < n:
        found: Optional[_Mention] = None
        for size in range(min(idx.max_n, n - i), 0, -1):
            seg = tuple(toks[i:i + size])
            hit = idx.aliases.get(seg)
            if hit is not None:
                found = _Mention(hit[0], hit[1], i, i + size, " ".join(seg))
                break
            last = seg[-1]
            if last in _GLUED_WORDS:
                continue
            for cut in range(len(last) - 1, 0, -1):
                head, suf = last[:cut], last[cut:]
                hit = idx.aliases.get(seg[:-1] + (head,))
                if hit is None:
                    continue
                if hit[1]:
                    ok = len(head) >= 2 and suf in _WEAK_GLUE
                else:
                    ok = suf in _LANG_SUFFIXES
                if ok:
                    found = _Mention(hit[0], hit[1], i, i + size, " ".join(seg[:-1] + (head,)), suf)
                    break
            if found is not None:
                break
        if found is not None:
            if found.key:
                found.engine = tuple(found.alias.split()) in idx.engine
                out.append(found)
            i = found.end
        else:
            i += 1
    return out


# Kod dışı anlamları ele veren kelimeler
_NEXT_BLOCK_ALL = frozenset((
    "adasi", "adasinda", "adasina", "adasindan", "adalari", "yilani", "yilaninin", "yilanlari",
    "tasi", "taslari", "kahvesi", "oyunu", "oyununu", "oyununda", "oyuncusu", "filmi", "sarkisi",
    "sarkilari", "harfi", "vitamini",
))
_NEXT_BLOCK_WEAK = frozenset((
    "vitamin", "harfiyle", "harfli", "harfinin", "harfine", "sinifi", "kategorisi", "grubu",
    "blogu", "plani", "ehliyet", "ehliyeti", "seviyesi", "notu", "tipi", "kablo", "kablosu",
    "girisi", "on", "kare", "karesi", "kart", "karti", "pro", "away", "home", "back", "to", "out",
    "ahead", "go", "major", "minor", "akor", "akoru", "nota", "notasi", "tribunu", "kapisi",
    "salonu", "bolumu", "binasi", "blok", "segment", "segmenti", "sinif", "noktasi",
))
_PREV_BLOCK_WEAK = frozenset((
    "vitamin", "plan", "type", "usb", "tip", "harf", "kategori", "sinif", "grup", "blok", "kapi",
    "ehliyet", "seviye", "bolum", "not", "model", "seri", "mercedes", "a", "b", "d", "e", "x", "y",
    "z", "let", "lets", "s", "pokemon", "ready", "i", "we", "you", "go", "segment",
))
_ANY_BLOCK: Dict[str, frozenset] = {      # mesajın herhangi bir yerinde: kod dışı anlam
    "python": frozenset(("yilani", "yilanlari", "yilaninin", "zehir", "zehirli", "monty")),
    "java": frozenset(("adasi", "adasinda", "adasina", "adasindan", "endonezya", "kahvesi", "cava")),
    "kotlin": frozenset(("adasi", "adasinda", "adasina", "adasindan")),
    "ruby": frozenset(("tasi", "taslar", "yakut", "kolye", "yuzuk", "mucevher")),
    "swift": frozenset(("para", "parayi", "banka", "bankasi", "bankanin", "iban", "havale", "eft", "bic",
                        "taylor", "suzuki")),
    "pascal": frozenset(("basinc", "basinci", "kpa", "hpa", "mpa", "blaise", "yasasi", "ucgeni")),
    "dart": frozenset(("tahtasi", "dartlar", "atisi")),
    "scala": frozenset(("opera", "operasi", "milano")),
    "elixir": frozenset(("iksir",)),
    "julia": frozenset(("roberts",)),
    "csharp": frozenset(("akor", "akoru", "nota", "notasi", "major", "minor", "gam", "gami")),
    "fsharp": frozenset(("akor", "akoru", "nota", "notasi", "major", "minor", "gam", "gami")),
    "rust": frozenset(("paslanma", "paslanmaz")),
}
# Dil adı + ek gibi görünen sıradan kelimeler: "elma" Elm'e, "sedye" sed'e yönlenmez.
_GLUED_WORDS = frozenset(("elma", "adayi", "sedye", "nude", "purse", "simulate"))
_LANG_NEXT_BLOCK: Dict[str, frozenset] = {   # yalnızca addan hemen sonra gelirse
    "batch": frozenset(("size", "boyutu", "normalization", "normalizasyon")),
    "pascal": frozenset(("kac", "bar", "birimi")),
    "dart": frozenset(("oku", "oklari", "tahtasi", "atisi")),
    "rust": frozenset(("pas",)),
    "assembly": frozenset(("genel",)),
}
# 1.8.0 dilleri: Türkçede başka anlamı olan tek kelimelik adlar ("ada nedir" bir adayı sorar; dil için
# "ada dili nedir" ya da "ada'da ..."); yalnızca çıplak tek kelime eşleşmesinde uygulanır.
_WORD_NEXT_BLOCK: Dict[str, frozenset] = {
    "ada": frozenset(("nedir", "ne", "nerede", "kimdir", "tatili", "tatil", "gezisi", "vapuru", "feribotu")),
    "logo": frozenset(("nedir", "yap", "tasarla", "ciz", "olustur", "tasarimi", "tasarim", "uret", "yapimi")),
    "ring": frozenset(("nedir", "servisi", "saatleri", "seferi", "seferleri", "otobusu", "minibusu")),
}
# "swift kodu" çoğunlukla banka kodudur: başka kod niyeti yoksa dil sayılmaz.
_SOFT_NEXT_BLOCK: Dict[str, frozenset] = {
    "swift": frozenset(("kodu", "kod", "kodlari", "kodunu", "numarasi")),
}
_WEAK_CTX_NEXT = frozenset((
    "dili", "dilinde", "dilini", "dilinin", "dilinden", "diline", "dilde", "dilleri", "ile",
    "kodu", "kod", "kodunu", "kodlari", "koduyla", "kodlariyla", "programi", "programlama",
    "programini", "ornegi", "ornek", "ornekleri", "nedir", "lang", "language", "versiyonu",
    "versiyon", "surumu", "derleyici", "derleyicisi", "compiler", "script", "scripti", "betik",
    "betigi", "dosyasi", "dosya", "fonksiyon", "fonksiyonu", "syntax", "sozdizimi", "projesi",
    "proje", "kutuphanesi", "programcisi", "gelistirici", "developer", "code", "programming",
    "hakkinda", "net",
))
_CONNECT = frozenset(("ve", "ile", "veya", "ya", "mi", "mu", "vs", "versus", "or", "and",
                      "yoksa", "da", "de", "yerine"))


def _apostrophe(raw: str, alias: str) -> bool:
    """Ad, kesme işaretiyle ek almış mı ("go'da", "c'de")?"""
    pat = r"(?<![a-z0-9+#])" + re.escape(alias) + r"\s*[" + _APOS + r"]"
    return re.search(pat, raw) is not None


# ===========================================================================
# Tetikleyici tabloları
# ===========================================================================

_TASK_MORE: Dict[str, Tuple[str, ...]] = {
    "hello": ("hello", "merhaba yaz", "merhaba yazdir", "selam yaz", "ilk programim", "printf", "println",
              "print", "cout", "console log", "ekrana yaz", "ekrana yazdir", "ekrana yazi"),
    "fibonacci": ("fibonnaci", "fibonaci", "fibonacci sayilari"),
    "factorial": ("faktoriyel hesapla",),
    "primes": ("asal bulan", "eratosten", "sieve"),
    "fizzbuzz": (),
    "reverse": ("ters cevirme", "stringi ters", "kelimeyi ters", "string reverse"),
    "sort": ("sorting", "kucukten buyuge sirala"),
    "wordcount": ("kelime frekansi", "kelimeleri say", "word counter"),
    "class": ("oop", "nesne yonelimli"),
    "file": ("dosya", "dosyadan oku", "txt dosyasi", "dosyaya kaydet", "read a file", "write a file",
             "write to a file", "file io"),
    "error": ("hata yakalama", "hata kontrolu"),
    "gcd": ("en buyuk ortak bolen",),
    "binsearch": (),
    "palindrome": (),
}
_SYNTAX_MORE: Dict[str, Tuple[str, ...]] = {
    "dongu_for": ("for loop", "foreach", "for each"),
    "dongu_while": ("do while", "while loop"),
    "fonksiyon": ("fonksiyon tanimla", "func", "def", "fn"),
    "kosul": ("switch", "else if", "elif"),
    "liste": ("arraylist", "vector", "slice"),
    "sozluk": ("hashmap", "hash map"),
    "metin": ("string birlestir", "metin birlestir", "substring"),
    "sinif": ("class tanimla", "sinif tanimla", "interface"),
    "hata": ("try catch",),
    "import": ("require", "kutuphane ekle", "modul ekle"),
    "giris": ("scanf", "readline", "klavye"),
    "lambda": ("ok fonksiyonu", "arrow function", "anonim fonksiyon"),
    "degisken": ("let",),
    "yorum": ("yorum satiri",),
    "sabit": ("final", "readonly"),
}
_EXTRA_MORE: Dict[str, Tuple[str, ...]] = {
    "http_get": ("http istegi", "get request", "api istegi", "web istegi", "fetch", "url oku"),
    "json": (),
    "async": ("promise", "async await"),
    "web_server": ("sunucu", "server", "api sunucusu"),
    "db": ("veri tabani", "sql sorgusu"),
    "cli_args": ("argumanlar", "args"),
    "regex": ("regexp",),
    "datetime": ("tarih saat", "date"),
    "random": ("rastgele sayi",),
    "unit_test": ("unittest", "pytest", "junit", "test"),
    "input": ("isim al", "ad sor", "kullanici girdisi"),
    "thread": ("threading", "multithreading", "concurrency", "eszamanlilik"),
    "gui": ("tkinter", "swing", "winforms", "masaustu uygulama"),
    "game_loop": ("game",),
    "3d": ("3 boyutlu", "uc boyutlu", "part olustur", "instance new"),
}
_SKIP_TRIGGERS = frozenset(("tekrar",))

# Genel (zayıf) tetikleyiciler: daha özgül bir eşleşme varsa geri çekilir
_GENERIC_TASK = frozenset(("dosya", "sinif", "class", "nesne", "struct", "sort", "sirala",
                           "siralama", "istisna", "exception", "frekans", "asal", "oop", "print", "printf",
                           "println", "cout", "console log", "ekrana yaz", "ekrana yazdir", "ekrana yazi",
                           "hello"))
_GENERIC_EXTRA = frozenset(("oyun", "form", "saat", "tarih", "zar", "sahne", "paralel", "request",
                            "http", "pencere", "buton", "arayuz", "test yaz", "test",
                            "parametre al", "komut satiri", "random", "rastgele", "sunucu",
                            "server", "date", "game"))
_SORT_EXCLUDE = ("bubble", "kabarcik", "quick", "hizli", "merge", "birlestirme", "heap", "insertion",
                 "eklemeli", "selection", "secmeli", "counting", "radix", "topoloji", "topological",
                 "algoritmalar")
# Görevden çok dile ima eden tetikleyiciler
_IMPLIED_LANG = {"goroutine": "go"}

_TABLES: Dict[str, List[Tuple[Tuple[str, ...], str]]] = {}


def _tables() -> Dict[str, List[Tuple[Tuple[str, ...], str]]]:
    if _TABLES:
        return _TABLES
    task: List[Tuple[Tuple[str, ...], str]] = []
    for t in TASKS:
        for trig in tuple(t.triggers) + _TASK_MORE.get(t.key, ()):
            task.append((tuple(trig.split()), t.key))
    syn: List[Tuple[Tuple[str, ...], str]] = []
    for key, _title, trigs in SYNTAX_KEYS:
        for trig in tuple(trigs) + _SYNTAX_MORE.get(key, ()):
            if trig not in _SKIP_TRIGGERS:
                syn.append((tuple(trig.split()), key))
    ext: List[Tuple[Tuple[str, ...], str]] = []
    for key, _title, trigs in EXTRA_KEYS:
        for trig in tuple(trigs) + _EXTRA_MORE.get(key, ()):
            if trig not in _SKIP_TRIGGERS:
                ext.append((tuple(trig.split()), key))
    _TABLES.update({"task": task, "syntax": syn, "extra": ext})
    return _TABLES


@dataclass
class _Hit:
    kind: str
    key: str
    trigger: str
    start: int
    end: int

    @property
    def size(self) -> int:
        return len(self.trigger)

    @property
    def multi(self) -> bool:
        return " " in self.trigger

    @property
    def generic(self) -> bool:
        return self.trigger in (_GENERIC_TASK if self.kind == "task" else _GENERIC_EXTRA)


def _match_all(toks: Sequence[str], kind: str) -> List[_Hit]:
    hits: List[_Hit] = []
    n = len(toks)
    for trig, key in _tables()[kind]:
        m = len(trig)
        min_len = 3 if m > 1 else 4
        for i in range(n - m + 1):
            if all(_tok_ok(toks[i + j], trig[j], min_len) for j in range(m)):
                hits.append(_Hit(kind, key, " ".join(trig), i, i + m))
    return hits


def _best(hits: List[_Hit]) -> Optional[_Hit]:
    if not hits:
        return None
    return max(hits, key=lambda h: (h.size, -h.start))


def _task_hits(toks: Sequence[str]) -> List[_Hit]:
    hits = _match_all(toks, "task")
    if any(h.key == "sort" for h in hits) and _any_prefix(toks, _SORT_EXCLUDE):
        hits = [h for h in hits if h.key != "sort"]
    return hits


def detect_task(text: str) -> Optional[str]:
    """Metindeki sabit görevin anahtarı (langs.TASK_KEYS'ten) ya da None."""
    hit = _best(_task_hits(_toks(_strip_code(text))))
    return hit.key if hit else None


# ===========================================================================
# İşaretçi kelimeler
# ===========================================================================

_YAZ_FORMS = frozenset((
    "yaz", "yazar", "yazarmisin", "yazsana", "yazin", "yaziniz", "yazabilir", "yazabilirmisin",
    "yazmak", "yazmani", "yazdir", "yazdiran", "yazdirir", "yazdirma", "yazdirsana", "yazan",
    "yazalim", "yazilir", "yazdirilir", "yazilmis", "kodla", "kodlar", "kodlanir", "kodlasana",
    "kodlayan", "kodlayabilir",
))
_CODE_PREFIX = ("kod", "program", "fonksiyon", "algoritma", "script", "betik", "snippet",
                "implement", "metod", "metot", "ornek")
_CODE_EXACT = frozenset(("code", "function", "write", "func", "def"))
_CODE_EXCLUDE = frozenset(("programlama", "programlamak", "programci", "programcisi",
                           "programcilar", "programlari"))
_CREATE_PREFIX = ("olustur", "gelistir", "hazirla", "kodla", "uret", "ornek", "ornegi", "goster", "hesapla",
                  "topla", "listele", "yazdir", "kontrol")
_CREATE_EXACT = frozenset(("yap", "yapar", "yapsana", "yapin", "yapabilir", "yapabilirmisin",
                           "write", "create", "make", "build", "implement", "program", "programi",
                           "programini", "kod", "kodu", "kodunu", "script", "fonksiyon",
                           "fonksiyonu", "bul", "bulan", "bulma", "bulur", "bulsun"))
_CARD_PHRASES = (("nedir",), ("ne", "demek"), ("hakkinda",), ("nasil", "bir", "dil"),
                 ("ne", "ise", "yarar"), ("ne", "icin", "kullanilir"), ("nerede", "kullanilir"),
                 ("neden", "kullanilir"), ("what", "is"), ("tell", "me", "about"), ("kim", "yapti"),
                 ("kim", "gelistirdi"), ("kim", "tarafindan"), ("ne", "zaman", "cikti"),
                 ("hangi", "yil"), ("biliyor", "musun"), ("bilir", "misin"), ("biliyormusun",),
                 ("bilgi",), ("ozet",))
_CARD_PREFIX = ("anlat", "tanit", "ozellik", "ogren", "avantaj", "dezavantaj")
_ABOUT_PREFIX = ("hakkinda", "anlat", "tanit", "bilgi")
_PIT_PREFIX = ("tuzak", "dikkat", "pitfall", "gotcha")
_CMP_PREFIX = ("fark", "karsilastir", "kiyasla", "benzer", "compare", "differen")
_CMP_EXACT = frozenset(("vs", "versus", "hangisi", "mi", "mu", "or", "yoksa", "arasindaki", "daha"))
_FOLLOW_PREFIX = ("cevir", "donustur", "translate", "convert", "versiyon", "surum", "aynisi",
                  "karsilig")
_FOLLOW_EXACT = frozenset(("bunu", "bunun", "sunu", "ayni", "port", "hali", "halini", "halinde",
                           "haliyle"))
_FOLLOW_WEAK = frozenset(("peki", "ya", "simdi", "olarak", "ayrica", "what", "about", "how"))
_RUN_PREFIX = ("calistir", "derle", "kurulum", "kurulu", "kurul", "yukle", "indir", "install",
               "compile", "setup", "toolchain", "yorumlayici", "interpreter", "compiler")
_RUN_EXACT = frozenset(("kur", "kurmak", "kurarim", "kurayim", "kurabilirim", "run", "running"))
_SYNTAX_MARK_PREFIX = ("syntax", "sozdizim", "yazimi", "yazilis", "kullanim", "tanimla")
_ALL_HEAD = frozenset(("tum", "butun", "her", "all", "every", "35", "bildigin", "desteklenen"))
_DIL_TOKENS = frozenset(("dil", "diller", "dilleri", "dillerde", "dillerini", "dilleriniz", "dilde",
                         "dillerle", "language", "languages", "dilin", "dillerin"))
_LIST_PREFIX = ("biliyor", "bilir", "bildig", "destek", "yazabil", "listele", "liste", "tablo",
                "support", "know", "hakim")
_LIST_BLOCK_PREFIX = ("konus", "turkce", "ingilizce", "yabanci", "ceviri", "tercume", "anadil",
                      "dogal", "almanca", "fransizca")
_GUESS_RE = re.compile(
    r"(hangi (?:programlama )?dil(?:de|den|dir|di|dedir|inde|i)?\b(?! ?(?:bilir|biliyor|destek))"
    r"|what (?:programming )?language|which (?:programming )?language|\bdili ne\b|\bne dili\b"
    r"|dilini tahmin|dil tahmini)")
_WEB_EXPLICIT = ("html", "css", "site", "sitesi", "sayfa", "sayfasi", "tarayici", "tarayicida",
                 "browser", "landing", "frontend", "onyuz", "web sitesi", "web sayfasi")
_WEB_APPS = ("hesap makinesi", "yilan oyunu", "xox", "tic tac toe", "tictactoe", "tugla kirma",
             "hafiza oyunu", "sayi tahmin", "cizim tahtasi", "piyano", "todo", "yapilacaklar",
             "not defteri", "geri sayim", "kronometre", "pomodoro", "quiz", "bilgi yarismasi",
             "renk paleti", "galeri", "dashboard", "portfolyo", "ozgecmis", "blog")
_FILLER = frozenset(("da", "de", "ta", "te", "ile", "mi", "mu", "peki", "ya", "ve", "dili", "dil",
                     "dilinde", "dilde", "programlama", "bir", "ne", "olarak", "icin", "simdi",
                     "yaz", "goster", "ver", "bunu", "ayni", "aynisini", "nasil", "lutfen", "the",
                     "in", "dilini", "dilinin", "a", "e", "ye", "ya"))
_LOOP_PRINT_PREFIX = ("yazdir", "listele", "goster", "print", "ekrana", "sirala")
_LOOP_PRINT_EXACT = frozenset(("say", "sayan", "sayar", "saysin", "sayalim", "yaz", "dok", "dokum", "list"))
_LOOP_SUM_PREFIX = ("topla", "toplam")


def _phrase_any(toks: Sequence[str], phrases: Sequence[Sequence[str]]) -> bool:
    return any(_has_phrase(toks, p, loose=False) for p in phrases)


def _code_intent(toks: Sequence[str]) -> bool:
    for t in toks:
        if t in _CODE_EXCLUDE:
            continue
        if t in _YAZ_FORMS or t in _CODE_EXACT or t.startswith(_CODE_PREFIX):
            return True
    return False


def _create_verb(toks: Sequence[str]) -> bool:
    return any(t in _YAZ_FORMS or t in _CREATE_EXACT or t.startswith(_CREATE_PREFIX) for t in toks)


def _pitfall_q(toks: Sequence[str]) -> bool:
    if _any_prefix(toks, _PIT_PREFIX):
        return True
    for i, t in enumerate(toks):
        if t.startswith("hata") and i > 0:
            prev = toks[max(0, i - 2):i]
            if any(p in ("yaygin", "sik", "yapilan", "karsilasilan", "common") for p in prev):
                return True
        if t.startswith("mistake") and i > 0 and toks[i - 1] == "common":
            return True
    return False


def _all_q(toks: Sequence[str]) -> bool:
    for i, t in enumerate(toks):
        if t in _ALL_HEAD:
            for u in toks[i + 1:i + 4]:
                if u.startswith("dil") or u.startswith("language"):
                    return True
    return False


def _list_q(toks: Sequence[str]) -> bool:
    if _any_prefix(toks, _LIST_BLOCK_PREFIX):
        return False
    if not any(t in _DIL_TOKENS or t.startswith("dilleri") for t in toks):
        return False
    if _any_prefix(toks, _LIST_PREFIX):
        return True
    if "kac" in toks:
        return True
    if any(t.startswith("programlama") for t in toks) and (
            any(t.startswith(("neler", "hangiler", "listesi")) for t in toks)):
        return True
    return any(t in ("which", "what") for t in toks) and any(t.startswith("know") or t.startswith("support")
                                                              for t in toks)


def _contains_any(text: str, phrases: Sequence[str]) -> bool:
    padded = " " + text + " "
    return any(" " + p + " " in padded for p in phrases)


# ===========================================================================
# Parametrik döngü çözümleme
# ===========================================================================

@dataclass
class LoopSpec:
    """Parametrik döngü isteği: a..b (dahil), koşul (şemadaki biçim), kip ("print" | "sum")."""

    a: int
    b: int
    cond: object = None
    mode: str = "print"

    @property
    def template(self) -> str:
        if self.cond is None:
            return "range_sum" if self.mode == "sum" else "range_print"
        return "loop_sum" if self.mode == "sum" else "loop_print"


_N = r"(?<![a-z0-9])(-?\d+)"
_RANGE_RES = (
    re.compile(_N + r" (?:den|dan|ten|tan) " + _N + r" (?:e|a|ye|ya|ne|na) ?(?:kadar|dek|degin)\b"),
    re.compile(_N + r" (?:den|dan|ten|tan) " + _N + r" (?:kadar|dek|degin)\b"),
    re.compile(_N + r" (?:den|dan|ten|tan) " + _N + r" (?:e|a|ye|ya)\b"),
    re.compile(_N + r" (?:ile|ve) " + _N + r" (?:aras|aralig|aralik)\w*"),
    re.compile(_N + r" ?- ?" + _N + r" (?:aras|aralig|aralik)\w*"),
    re.compile(r"\bfrom " + _N + r" to " + _N),
    re.compile(r"\bbetween " + _N + r" and " + _N),
    re.compile(_N + r" ila " + _N + r"\b"),
)
_UPTO_RES = (
    re.compile(r"(?<![a-z0-9-])(\d+) (?:e|a|ye|ya|ne|na) ?(?:kadar|dek|degin)\b"),
    re.compile(r"\bup to (\d+)"),
)
_SUFX = r"(?: (?:e|a|ye|ya|u|i|un|in|nin|nun|yu|yi|ne|na))?"
_F_OR = re.compile(r"(\d+)" + _SUFX + r" (?:veya|yada|ya da|or) (\d+)" + _SUFX + r" (?:tam )?(?:bolun|kat)")
_F_AND = re.compile(r"(?:hem )?(\d+)" + _SUFX + r" (?:ve|ile|hem) (?:hem )?(\d+)" + _SUFX
                    + r" (?:tam )?(bolun\w*|kat\w*)( olmayan\w*)?")
_F_ONE = re.compile(r"(\d+)" + _SUFX + r" (?:tam )?(bolun\w*|kat\w*)( olmayan\w*)?")
_F_EN_DIV = re.compile(r"(not )?divisible by (\d+)")
_F_EN_MUL = re.compile(r"multiples? of (\d+)")
_F_EVEN = re.compile(r"\b(?:cift|ciftler\w*|ciftleri|even)\b")
_F_ODD = re.compile(r"\b(?:tek(?= (?:sayi|olan|ve\b|numara))|tekler\w*|odd)\b|\bve tek\b")
_LOOP_UNSUPPORTED = ("asal", "prime", "kare", "kup", "mukemmel", "palindrom", "fibonacci", "fibo",
                     "faktoriyel", "rastgele", "random", "zar", "gun", "tarih", "saat", "dakika",
                     "saniye", "derece", "kac", "ortalama", "carp", "rakam", "basamak", "tane",
                     "adet", "ebob", "ekok", "harf", "karakter", "yuzde", "percent", "average",
                     "product")
_LOOP_UNSUP_EXACT = frozenset(("ay", "yil", "km", "kg", "mil", "count", "how", "tut", "tahmin"))


def _loop_norm(text: str) -> str:
    s = tr_lower(text or "").translate(_TR_FOLD)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"(\d)\.(\d{3})(?!\d)", r"\1\2", s)
    s = re.sub(r"(-?\d+)\s*\.\.\.?\s*(-?\d+)", r"\1 ila \2", s)
    s = s.replace("–", "-").replace("—", "-")
    for ch in _APOS:
        s = s.replace(ch, " ")
    s = re.sub(r"[^a-z0-9\-+# ]", " ", s)
    s = re.sub(r"(\d)([a-z])", r"\1 \2", s)
    return re.sub(r"\s+", " ", s).strip()


def _and_all(conds: List[object]) -> object:
    if not conds:
        return None
    out = conds[0]
    for c in conds[1:]:
        out = ("and", out, c)
    return out


def _neg(word: str, tail: Optional[str]) -> bool:
    return bool(tail) or any(x in word for x in ("mey", "emey", "mez", "maz", "may"))


def _parse_loop_ex(text: str) -> Tuple[Optional[LoopSpec], str]:
    """(spec, hata). Aralık bulunamazsa (None, ""); aralık geçersizse (None, Türkçe hata)."""
    s = _loop_norm(_strip_code(text))
    if not s or re.search(r"\d+-\d+-\d+", s):
        return None, ""
    words = s.split()
    if any(w.startswith(_LOOP_UNSUPPORTED) for w in words) or any(w in _LOOP_UNSUP_EXACT for w in words):
        return None, ""
    a = b = None
    span = (0, 0)
    for rx in _RANGE_RES:
        m = rx.search(s)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            span = m.span()
            break
    if a is None:
        for rx in _UPTO_RES:
            m = rx.search(s)
            if m:
                a, b = 1, int(m.group(1))
                span = m.span()
                break
    if a is None or b is None:
        return None, ""
    rest = s[:span[0]] + " " + s[span[1]:]
    if _F_OR.search(rest):
        return None, "“veya” koşulu desteklenmiyor; yalnızca “ve” ile birleşen koşulları yazabiliyorum."
    conds: List[object] = []
    divs: List[Tuple[int, bool]] = []
    for m in list(_F_AND.finditer(rest)):
        neg = _neg(m.group(3), m.group(4))
        divs.append((int(m.group(1)), neg))
        divs.append((int(m.group(2)), neg))
    rest2 = _F_AND.sub(" ", rest)
    for m in _F_ONE.finditer(rest2):
        divs.append((int(m.group(1)), _neg(m.group(2), m.group(3))))
    for m in _F_EN_DIV.finditer(rest2):
        divs.append((int(m.group(2)), bool(m.group(1))))
    for m in _F_EN_MUL.finditer(rest2):
        divs.append((int(m.group(1)), False))
    even = bool(_F_EVEN.search(rest))
    odd = bool(_F_ODD.search(rest))
    if even and odd:
        return None, "Hem tek hem çift olan sayı yoktur; koşullardan birini seç."
    if even:
        conds.append(("mod", 2))
    if odd:
        conds.append(("notmod", 2))
    seen: Set[Tuple[int, bool]] = set()
    for k, neg in divs:
        if (k, neg) in seen:
            continue
        seen.add((k, neg))
        if k <= 0 or k > MAX_ABS:
            return None, "Bölen 1 ile 1.000.000 arasında bir tam sayı olmalı."
        conds.append(("notmod", k) if neg else ("mod", k))
    mode = "sum" if any(w.startswith(_LOOP_SUM_PREFIX) or w in ("sum", "total") for w in words) else "print"
    if a > b:
        return None, (f"Aralık küçükten büyüğe olmalı ({a} > {b}). "
                      f"Örnek: “{b}'den {a}'e kadar” yerine “{b} ile {a} arası”.")
    if abs(a) > MAX_ABS or abs(b) > MAX_ABS:
        return None, "Sayılar en fazla 1.000.000 (mutlak değer) olabilir."
    return LoopSpec(a, b, _and_all(conds), mode), ""


def parse_loop(text: str) -> Optional[LoopSpec]:
    """"1'den 100'e kadar çift sayıları topla" -> LoopSpec(1, 100, ("mod", 2), "sum")."""
    spec, _err = _parse_loop_ex(text)
    return spec


def _loop_wordy(text: str) -> bool:
    """Döngü isteğine benzeyen bir kip/süzgeç sözcüğü var mı?"""
    words = _loop_norm(text).split()
    if any(w.startswith(_LOOP_SUM_PREFIX + _LOOP_PRINT_PREFIX) or w in ("sum", "total")
           or w in _LOOP_PRINT_EXACT for w in words):
        return True
    s = " ".join(words)
    return bool(_F_EVEN.search(s) or _F_ODD.search(s) or "bolun" in s or " kat" in " " + s
                or "divisible" in s or "multiple" in s)


def _cond_eval(cond: object, i: int) -> bool:
    if cond is None:
        return True
    kind = cond[0]  # type: ignore[index]
    if kind == "mod":
        return i % cond[1] == 0  # type: ignore[index]
    if kind == "notmod":
        return i % cond[1] != 0  # type: ignore[index]
    if kind == "and":
        return _cond_eval(cond[1], i) and _cond_eval(cond[2], i)  # type: ignore[index]
    return False


def _cond_text(cond: object) -> str:
    if cond is None:
        return ""
    kind = cond[0]  # type: ignore[index]
    if kind == "mod":
        return "çift" if cond[1] == 2 else f"{cond[1]} ile tam bölünebilen"  # type: ignore[index]
    if kind == "notmod":
        return "tek" if cond[1] == 2 else f"{cond[1]} ile tam bölünemeyen"  # type: ignore[index]
    if kind == "and":
        return f"{_cond_text(cond[1])} ve {_cond_text(cond[2])}"  # type: ignore[index]
    return ""


def _loop_title(spec: LoopSpec) -> str:
    ct = _cond_text(spec.cond)
    noun = "sayıların toplamı" if spec.mode == "sum" else "sayılar"
    return f"{spec.a} ile {spec.b} arasındaki {ct + ' ' if ct else ''}{noun}"


def _loop_expected(spec: LoopSpec, max_lines: int = 10) -> Tuple[str, int]:
    """(gösterilecek beklenen çıktı, toplam satır sayısı)."""
    if spec.mode == "sum":
        if spec.cond is None:
            total = (spec.a + spec.b) * (spec.b - spec.a + 1) // 2
        else:
            total = sum(i for i in range(spec.a, spec.b + 1) if _cond_eval(spec.cond, i))
        return str(total), 1
    shown: List[str] = []
    count = 0
    for i in range(spec.a, spec.b + 1):
        if _cond_eval(spec.cond, i):
            count += 1
            if len(shown) < max_lines:
                shown.append(str(i))
    return "\n".join(shown), count


def _spec_from(value: Any) -> Optional[LoopSpec]:
    """state içinde saklanan döngü kaydını (liste/demet) LoopSpec'e çevirir."""
    if isinstance(value, LoopSpec):
        return value
    try:
        a, b, cond, mode = value
        return LoopSpec(int(a), int(b), _tuplify(cond), str(mode))
    except Exception:
        return None


def _tuplify(cond: Any) -> object:
    if isinstance(cond, (list, tuple)):
        return tuple(_tuplify(x) for x in cond)
    return cond


# ===========================================================================
# Mesaj çözümleme
# ===========================================================================

class _Ctx:
    """Bir mesajın çözümlenmiş hâli."""

    def __init__(self, text: str, state: Optional[dict]) -> None:
        self.text = text
        self.clean = _strip_code(text)
        self.toks = _toks(self.clean)
        self.fold = " ".join(self.toks)
        self.raw = tr_lower(self.clean).translate(_TR_FOLD)
        toks = self.toks
        self.has_last = bool(isinstance(state, dict) and isinstance(state.get(LAST_KEY), dict)
                             and state[LAST_KEY].get("code"))
        self.has_intent = bool(isinstance(state, dict) and isinstance(state.get(INTENT_KEY), dict))
        self.task_hits = _task_hits(toks)
        self.syntax_hits = _match_all(toks, "syntax")
        self.extra_hits = _match_all(toks, "extra")
        self.loop, self.loop_err = _parse_loop_ex(text)
        self.loop_wordy = _loop_wordy(self.clean) if (self.loop or self.loop_err) else False
        self.num_word = any(t.startswith(("sayi", "number", "rakam")) for t in toks)
        self.code_intent = _code_intent(toks)
        self.create_verb = _create_verb(toks)
        self.card_q = _phrase_any(toks, _CARD_PHRASES) or _any_prefix(toks, _CARD_PREFIX)
        self.about_q = _any_prefix(toks, _ABOUT_PREFIX)
        self.nedir = "nedir" in toks or _has_phrase(toks, ("ne", "demek"), loose=False)
        self.pit_q = _pitfall_q(toks)
        self.run_q = _any_prefix(toks, _RUN_PREFIX) or any(t in _RUN_EXACT for t in toks)
        self.cmp_q = _any_prefix(toks, _CMP_PREFIX) or any(t in _CMP_EXACT for t in toks)
        self.all_q = _all_q(toks)
        self.list_q = _list_q(toks)
        self.syntax_mark = ("nasil" in toks or _any_prefix(toks, _SYNTAX_MARK_PREFIX)
                            or _has_phrase(toks, ("soz", "dizimi"), loose=False))
        self.follow_strong = (any(t in _FOLLOW_EXACT for t in toks)
                              or any(t.startswith(_FOLLOW_PREFIX) for t in toks
                                     if not (t.startswith("cevir") and "ters" in toks)))
        self.follow_weak = any(t in _FOLLOW_WEAK for t in toks)
        self.web_explicit = _contains_any(self.fold, _WEB_EXPLICIT)
        self.web_app = _contains_any(self.fold, _WEB_APPS)
        self.multi_trigger = any(h.multi for h in self.syntax_hits + self.extra_hits)
        self.code_request = bool(self.task_hits or (self.loop and self.loop_wordy) or self.code_intent
                                 or self.multi_trigger)
        self.followup_ok = (self.has_last or self.has_intent) and len(toks) <= 5
        self.mentions = self._resolve(state)
        # dile ait ifadenin içindeki tetikleyicileri at ("sql server" -> server değil)
        spans = [(m.start, m.end) for m in self.mentions if m.end - m.start > 1]
        if spans:
            def inside(h: _Hit) -> bool:
                return any(s <= h.start and h.end <= e for s, e in spans)
            self.task_hits = [h for h in self.task_hits if not inside(h)]
            self.syntax_hits = [h for h in self.syntax_hits if not inside(h)]
            self.extra_hits = [h for h in self.extra_hits if not inside(h)]
        # "python dosyası", "bat dosyası": dosya burada dosya görevi değil
        starts = {m.end for m in self.mentions}
        self.task_hits = [h for h in self.task_hits
                          if not (h.trigger == "dosya" and h.start in starts)]
        self.task = _best(self.task_hits)
        self.syntax = _best(self.syntax_hits)
        self.extra = _best(self.extra_hits)
        if not self.mentions:
            for t in toks:
                implied = _IMPLIED_LANG.get(t)
                if implied and langs.get(implied) is not None:
                    self.mentions = [_Mention(implied, False, 0, 0, implied)]
                    break
        seen: List[str] = []
        for m in self.mentions:
            if m.key not in seen:
                seen.append(m.key)
        self.lang_keys = seen
        self.packs = [p for p in (langs.get(k) for k in seen) if p is not None]

    # ------------------------------------------------------------------
    def _resolve(self, state: Optional[dict]) -> List[_Mention]:
        toks = self.toks
        cands = _scan(toks, _index())
        if not cands:
            return []
        alive: List[_Mention] = []
        for m in cands:
            if not self._blocked(m):
                alive.append(m)
        strong = [m for m in alive if not m.weak]
        out: List[_Mention] = []
        for m in alive:
            if not m.weak:
                out.append(m)
                continue
            prev = toks[m.start - 1] if m.start > 0 else ""
            nxt = toks[m.end] if m.end < len(toks) else ""
            if m.engine:
                if m.glued or _apostrophe(self.raw, m.alias) or (not strong and self.code_request):
                    out.append(m)
                continue
            ok = bool(m.glued) or _apostrophe(self.raw, m.alias) or nxt in _WEAK_CTX_NEXT
            if not ok and len(alive) >= 2:
                for o in alive:
                    if o is m:
                        continue
                    if o.end == m.start or o.start == m.end:
                        ok = True
                    elif nxt in _CONNECT and o.start == m.end + 1:
                        ok = True
                    elif prev in _CONNECT and o.end == m.start - 1:
                        ok = True
                    if ok:
                        break
            if not ok and not strong and (self.code_request or self.followup_ok):
                ok = True
            if ok:
                out.append(m)
        # tetikleyiciyle çakışan tek kelimelik ad, başka dil varsa düşer ("python ile sqlite")
        if len({m.key for m in out}) >= 2:
            trig_spans = [(h.start, h.end) for h in self.task_hits + self.syntax_hits + self.extra_hits]
            kept = [m for m in out
                    if not any(s <= m.start and m.end <= e and (e - s) >= (m.end - m.start)
                               for s, e in trig_spans)]
            if kept:
                out = kept
        return out

    def _blocked(self, m: _Mention) -> bool:
        toks = self.toks
        prev = toks[m.start - 1] if m.start > 0 else ""
        nxt = toks[m.end] if m.end < len(toks) else ""
        nxt2 = toks[m.end + 1] if m.end + 1 < len(toks) else ""
        if nxt in _NEXT_BLOCK_ALL:
            return True
        if m.weak and (nxt in _NEXT_BLOCK_WEAK or prev in _PREV_BLOCK_WEAK):
            return True
        if nxt == "ile" and nxt2.startswith(("basla", "bit")):
            return True
        anyb = _ANY_BLOCK.get(m.key)
        if anyb and any(t in anyb for t in toks):
            return True
        if nxt in _LANG_NEXT_BLOCK.get(m.key, ()):
            return True
        if m.end - m.start == 1 and not m.glued and nxt in _WORD_NEXT_BLOCK.get(m.key, ()):
            return True
        soft = _SOFT_NEXT_BLOCK.get(m.key)
        if soft and nxt in soft and not (self.task_hits or self.loop or self.syntax_hits
                                         or self.extra_hits or _create_verb(
                                             [t for t in toks if t not in soft])):
            return True
        return False

    # ------------------------------------------------------------------
    def code_choice(self) -> Optional[_Hit]:
        """Görev / ek örnek / söz dizimi arasından en uygun olanı."""
        task, extra, syn = self.task, self.extra, self.syntax
        if task is not None:
            if extra is not None and not extra.generic and task.generic:
                return extra
            if extra is not None and task.key == "file" and extra.key in ("json", "db"):
                return extra
            if self.syntax_mark and syn is not None and (
                    (task.key == "class" and syn.key == "sinif") or (task.key == "error" and syn.key == "hata")):
                return syn
            return task
        if extra is not None:
            if syn is not None and extra.generic and syn.size > extra.size:
                return syn
            return extra
        return syn

    def bare(self) -> bool:
        """Mesaj yalnızca dil adı(ları) ve dolgu kelimelerinden mi oluşuyor?"""
        used: Set[int] = set()
        for m in self.mentions:
            used.update(range(m.start, m.end))
        rest = [t for i, t in enumerate(self.toks) if i not in used and t not in _FILLER]
        return not rest


# ===========================================================================
# Biçimlendirme yardımcıları
# ===========================================================================

def _fence_tag(pack: LangPack) -> str:
    return pack.fence or pack.key


def _code_block(code: str, tag: str) -> str:
    fence = "````" if "```" in code else "```"
    return f"{fence}{tag}\n{code}\n{fence}"


def _md_cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _first_sentence(text: str, limit: int = 220) -> str:
    text = (text or "").strip()
    m = re.search(r"(.+?[.!?])(\s|$)", text)
    s = m.group(1) if m else text
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


def _short(text: str) -> str:
    """Künye değerinin ilk parçası: 'derlenir: rustc ...' -> 'derlenir'."""
    s = (text or "").strip()
    head = s.split(":", 1)[0].strip()
    if head and head != s and len(head) <= 40:
        return head
    s = re.split(r"\s*[;(]\s*|,\s", s, maxsplit=1)[0].strip()
    if len(s) > 60:
        s = s[:57].rsplit(" ", 1)[0] + "…"
    return s or "-"


def _cap(text: str, limit: int = 200) -> str:
    text = str(text)
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + " …"


def _run_line(pack: LangPack) -> str:
    parts = []
    if pack.run_cmd:
        parts.append(f"**Çalıştırma:** `{pack.run_cmd}`")
    if pack.filename:
        parts.append(f"**Dosya:** `{pack.filename}`")
    return " · ".join(parts)


def _footer(pack: LangPack, runnable: bool = True) -> str:
    other = _suggest_other(pack)
    parts = []
    if other is not None:
        parts.append(f"Başka dil için: \"bunu {_dat(other)} çevir\"")
    if runnable:
        parts.append("Bu bilgisayarda çalıştırmak için: `/calistir`")
    return "_" + " · ".join(parts) + "_" if parts else ""


def _text_block(text: str, max_lines: int = 60, max_chars: int = 4000) -> str:
    lines = text.split("\n")
    cut = False
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        cut = True
    out = "\n".join(lines)
    if len(out) > max_chars:
        out = out[:max_chars]
        cut = True
    block = _code_block(out, "text")
    if cut:
        block += "\n_(çıktı kısaltıldı)_"
    return block


def _tail(text: str, lines: int = 30) -> str:
    parts = (text or "").strip("\n").split("\n")
    return "\n".join(parts[-lines:])


def _sec(value: float) -> str:
    return f"{value:.2f}".replace(".", ",") + " sn"


def _artifact(pack: LangPack, title: str, code: str) -> Artifact:
    return Artifact(kind="code", title=title, lang=pack.key, code=code)


def _record(pack: LangPack, kind: str, key: str, code: str, title: str,
            loop: Optional[LoopSpec] = None, expected: Optional[str] = None) -> Dict[str, Any]:
    return {"lang": pack.key, "kind": kind, "key": key, "code": code, "title": title,
            "loop": [loop.a, loop.b, loop.cond, loop.mode] if loop else None, "expected": expected}


_Section = Tuple[str, List[Artifact], Optional[Dict[str, Any]]]


# ===========================================================================
# Kod bölümleri (görev, döngü, söz dizimi, ek örnek)
# ===========================================================================

def _task_section(pack: LangPack, key: str, allow_alt: bool = True) -> _Section:
    task = TASK_BY_KEY[key]
    code = pack.snippets.get(key, "")
    if not code:
        reason = pack.omits.get(key) or "Bu paket için henüz yazılmadı."
        lines = [f"**{pack.name} — {task.title}**", "",
                 f"{pack.name} için bu görevin hazır örneği yok: {reason}"]
        alt = _close_pack(pack, lambda p: p.has(key)) if allow_alt else None
        if alt is None:
            return "\n".join(lines), [], None
        text, arts, rec = _task_section(alt, key, allow_alt=False)
        lines += ["", f"Yakın bir dilde, **{alt.name}** ile aynı görev:", "", text]
        return "\n".join(lines), arts, rec
    expected = langs.expected_for(pack, task)
    title = f"{pack.name} — {task.title}"
    lines = [f"**{title}**", "", f"_{task.description}_", "", _code_block(code, _fence_tag(pack)), "",
             _run_line(pack), "", "**Beklenen çıktı:**", _code_block(expected, "text")]
    note = pack.notes.get(key)
    if note:
        lines += ["", f"**Not:** {note}"]
    return "\n".join(lines), [_artifact(pack, title, code)], _record(pack, "task", key, code, title,
                                                                    expected=expected)


def _loop_section(pack: LangPack, spec: LoopSpec, allow_alt: bool = True) -> _Section:
    tkey = spec.template
    code = langs.render_param(pack, tkey, spec.a, spec.b, spec.cond)
    title = f"{pack.name} — {_loop_title(spec)}"
    if not code:
        lines = [f"**{title}**", "",
                 f"{pack.name} paketinde bu döngü şablonu (ya da koşulu) yok, bu yüzden kod uydurmuyorum."]
        alt = _close_pack(pack, lambda p: bool(langs.render_param(p, tkey, spec.a, spec.b, spec.cond))) \
            if allow_alt else None
        if alt is None:
            return "\n".join(lines), [], None
        text, arts, rec = _loop_section(alt, spec, allow_alt=False)
        lines += ["", f"Yakın bir dilde, **{alt.name}** ile:", "", text]
        return "\n".join(lines), arts, rec
    shown, count = _loop_expected(spec)
    mode_txt = "toplamı yazar" if spec.mode == "sum" else "satır satır yazar"
    lines = [f"**{title}**", "",
             f"_Aralık: {spec.a}–{spec.b} (dahil) · Koşul: {_cond_text(spec.cond) or 'yok'} · "
             f"İşlem: {mode_txt}_", "", _code_block(code, _fence_tag(pack)), "", _run_line(pack), "",
             "**Beklenen çıktı:**"]
    if spec.mode == "print" and count == 0:
        lines.append("_(Koşulu sağlayan sayı yok; program bir şey yazmaz.)_")
        expected: Optional[str] = ""
    elif spec.mode == "print" and count > len(shown.split("\n")):
        lines.append(_code_block(shown + "\n…", "text"))
        lines.append(f"_(toplam {count} satır)_")
        expected = None
    else:
        lines.append(_code_block(shown, "text"))
        expected = shown
    return "\n".join(lines), [_artifact(pack, title, code)], _record(
        pack, "loop", tkey, code, title, loop=spec, expected=expected)


def _syntax_title(key: str) -> str:
    return next((t for k, t, _ in SYNTAX_KEYS if k == key), key)


def _extra_title(key: str) -> str:
    return next((t for k, t, _ in EXTRA_KEYS if k == key), key)


_SYNTAX_TASK = {"sinif": "class", "hata": "error", "dongu_for": "fizzbuzz", "fonksiyon": "factorial",
                "sozluk": "wordcount", "liste": "sort", "metin": "reverse", "kosul": "fizzbuzz",
                "dongu_while": "gcd"}


def _syntax_section(pack: LangPack, key: str, allow_alt: bool = True) -> _Section:
    title_txt = _syntax_title(key)
    code = pack.syntax.get(key, "")
    title = f"{pack.name} — {title_txt}"
    if not code:
        have = [_syntax_title(k) for k, _, _ in SYNTAX_KEYS if pack.syntax.get(k)]
        lines = [f"**{title}**", "", f"{pack.name} paketinde bu konu için hazır bir söz dizimi parçası yok."]
        if have:
            lines.append(f"{pack.name} için olanlar: {', '.join(have)}.")
        alt = _close_pack(pack, lambda p: bool(p.syntax.get(key))) if allow_alt else None
        if alt is None:
            return "\n".join(lines), [], None
        text, arts, rec = _syntax_section(alt, key, allow_alt=False)
        lines += ["", f"Yakın bir dilde, **{alt.name}** ile:", "", text]
        return "\n".join(lines), arts, rec
    lines = [f"**{title}**", "", _code_block(code, _fence_tag(pack))]
    task_key = _SYNTAX_TASK.get(key)
    if task_key and pack.has(task_key):
        lines += ["", f"_Tam, çalışan bir örnek için: \"{_loc(pack).lower()} "
                      f"{tr_lower(TASK_BY_KEY[task_key].title)} yaz\"_"]
    return "\n".join(lines), [_artifact(pack, title, code)], _record(pack, "syntax", key, code, title)


def _extra_section(pack: LangPack, key: str, allow_alt: bool = True) -> _Section:
    title_txt = _extra_title(key)
    code = pack.extras.get(key, "")
    title = f"{pack.name} — {title_txt}"
    if not code:
        have = [_extra_title(k) for k, _, _ in EXTRA_KEYS if pack.extras.get(k)]
        lines = [f"**{title}**", "", f"{pack.name} paketinde bu konu için hazır bir örnek yok."]
        if have:
            lines.append(f"{pack.name} için olan ek örnekler: {', '.join(have)}.")
        alt = _close_pack(pack, lambda p: bool(p.extras.get(key))) if allow_alt else None
        if alt is None:
            return "\n".join(lines), [], None
        text, arts, rec = _extra_section(alt, key, allow_alt=False)
        lines += ["", f"Yakın bir dilde, **{alt.name}** ile:", "", text]
        return "\n".join(lines), arts, rec
    lines = [f"**{title}**", "", _code_block(code, _fence_tag(pack)), "", _run_line(pack), "",
             "_Ek örnek: otomatik testte çalıştırılıp doğrulanmadı._"]
    return "\n".join(lines), [_artifact(pack, title, code)], _record(pack, "extra", key, code, title)


def _section(pack: LangPack, kind: str, key: str, loop: Optional[LoopSpec]) -> _Section:
    if kind == "task":
        return _task_section(pack, key)
    if kind == "loop" and loop is not None:
        return _loop_section(pack, loop)
    if kind == "syntax":
        return _syntax_section(pack, key)
    return _extra_section(pack, key)


def _code_reply(packs: List[LangPack], kind: str, key: str, loop: Optional[LoopSpec],
                state: Optional[dict], prefix: str = "") -> Optional[Reply]:
    texts: List[str] = []
    arts: List[Artifact] = []
    last: Optional[Dict[str, Any]] = None
    last_pack: Optional[LangPack] = None
    for pack in packs[:4]:
        text, a, rec = _section(pack, kind, key, loop)
        texts.append(text)
        arts.extend(a)
        if rec is not None:
            last = rec
            last_pack = langs.get(rec["lang"]) or pack
    if not texts:
        return None
    body = "\n\n---\n\n".join(texts)
    if prefix:
        body = prefix + "\n\n" + body
    if len(packs) > 4:
        body += f"\n\n_En fazla 4 dil gösteriyorum; kalanlar için ayrıca sor._"
    if last_pack is not None:
        body += "\n\n" + _footer(last_pack, runnable=(kind != "syntax"))
    _remember(state, kind, [p.key for p in packs], key, last)
    return Reply(body, artifacts=arts, source=SOURCE)


def _remember(state: Optional[dict], kind: str, lang_keys: List[str], key: str,
              last: Optional[Dict[str, Any]] = None) -> None:
    if not isinstance(state, dict):
        return
    state[INTENT_KEY] = {"kind": kind, "langs": list(lang_keys), "key": key}
    if last is not None:
        state[LAST_KEY] = last


# ===========================================================================
# Bilgi yanıtları (kart, tuzaklar, karşılaştırma, çalıştırma, liste, tahmin)
# ===========================================================================

def _card_reply(pack: LangPack, state: Optional[dict]) -> Reply:
    head = f"**{pack.name}**"
    sub = " · ".join(str(x) for x in (pack.year or "", pack.creator) if x)
    lines = [head + (f" — {sub}" if sub else ""), "", pack.card.strip() or "_(Bu dil için kart yazılmamış.)_", ""]
    facts = [("Paradigma", pack.paradigm), ("Tip sistemi", pack.typing), ("Bellek yönetimi", pack.memory),
             ("Çalışma biçimi", pack.execution), ("Kullanım alanı", pack.used_for), ("Araçlar", pack.tooling)]
    for label, val in facts:
        if val:
            lines.append(f"- **{label}:** {val}")
    if pack.run_cmd:
        lines.append(f"- **Çalıştırma:** `{pack.run_cmd}`" + (f" (dosya: `{pack.filename}`)" if pack.filename else ""))
    if pack.pitfalls:
        lines += ["", "**Dikkat edilecekler:**"]
        lines += [f"- {p}" for p in pack.pitfalls[:3]]
    other = _suggest_other(pack)
    hint = f"Örnek iste: \"{_loc(pack).lower()} fibonacci yaz\", \"{_loc(pack).lower()} for döngüsü\""
    if other is not None:
        hint += f" · Karşılaştır: \"{pack.name.lower()} ve {other.name.lower()} farkı\""
    lines += ["", f"_{hint}_"]
    _remember(state, "card", [pack.key], pack.key)
    return Reply("\n".join(lines), source=SOURCE)


def _pitfalls_reply(pack: LangPack, state: Optional[dict]) -> Reply:
    lines = [f"**{pack.name} — dikkat edilecekler**", ""]
    if pack.pitfalls:
        lines += [f"{i}. {p}" for i, p in enumerate(pack.pitfalls, 1)]
    else:
        lines.append("_Bu dil için tuzak listesi yazılmamış._")
    lines += ["", f"_Dilin genel tanıtımı için: \"{pack.name.lower()} nedir\"_"]
    _remember(state, "pitfalls", [pack.key], pack.key)
    return Reply("\n".join(lines), source=SOURCE)


def _compare_reply(packs: List[LangPack], state: Optional[dict]) -> Reply:
    shown = packs[:4]
    names = [p.name for p in shown]
    title = (", ".join(names[:-1]) + " ve " + names[-1]) if len(names) > 1 else names[0]
    lines = [f"**{title} karşılaştırması**", ""]
    lines.append("| Özellik | " + " | ".join(_md_cell(n) for n in names) + " |")
    lines.append("|---" * (len(names) + 1) + "|")
    rows: List[List[str]] = []
    metas = [dict(p.meta()) for p in shown]
    for label in [lbl for lbl, _ in shown[0].meta()]:
        rows.append([label] + [m.get(label, "-") for m in metas])
    rows.append(["Dizi indeksi"] + ["1'den başlar" if p.index_base == 1 else "0'dan başlar" for p in shown])
    rows.append(["Çalıştırma"] + [f"`{p.run_cmd}`" if p.run_cmd else "-" for p in shown])
    for row in rows:
        lines.append("| " + " | ".join(_md_cell(_cap(c)) for c in row) + " |")
    lines += ["", "**Kısaca:**"]
    for p in shown:
        lines.append(f"- **{p.name}:** {_first_sentence(p.card) or p.used_for or '-'}")
    if len(packs) > 4:
        lines += ["", "_En fazla 4 dili yan yana karşılaştırıyorum._"]
    lines += ["", f"_Aynı görevi iki dilde görmek için: \"{_loc(shown[0]).lower()} ve "
                  f"{_loc(shown[-1]).lower()} fibonacci\"_"]
    _remember(state, "compare", [p.key for p in shown], "")
    return Reply("\n".join(lines), source=SOURCE)


def _toolchain(key: str) -> Optional[str]:
    try:
        from . import runner
        return runner.toolchain_for(key)
    except Exception:
        return None


def _missing_message(key: str) -> str:
    try:
        from . import runner
        return runner.missing_message(key)
    except Exception:
        return ""


def _run_info_reply(pack: LangPack, state: Optional[dict]) -> Reply:
    lines = [f"**{pack.name} — çalıştırma ve kurulum**", ""]
    if pack.toolchain:
        lines.append(f"- **Gerekli araç:** {pack.toolchain}")
    if pack.filename:
        lines.append(f"- **Dosya adı:** `{pack.filename}`")
    if pack.execution:
        lines.append(f"- **Çalışma biçimi:** {pack.execution}")
    if pack.tooling:
        lines.append(f"- **Araçlar:** {pack.tooling}")
    if pack.run_cmd:
        lines += ["", "**Komut:**", _code_block(pack.run_cmd, "bash")]
    tool = _toolchain(pack.key)
    lines.append("")
    if tool:
        lines.append(f"**Bu bilgisayarda:** kurulu (`{tool}`). Ürettiğim son kodu `/calistir` ile burada çalıştırabilirsin.")
    else:
        msg = _missing_message(pack.key) or f"{pack.name} için kurulu bir araç zinciri bulunamadı."
        lines.append(f"**Bu bilgisayarda:** {msg}")
    lines += ["", f"_Deneme kodu için: \"{_loc(pack).lower()} merhaba dünya yaz\"_"]
    _remember(state, "run", [pack.key], pack.key)
    return Reply("\n".join(lines), source=SOURCE)


def language_table(toolchains: Optional[Dict[str, Optional[str]]] = None) -> str:
    """Yüklü tüm dillerin Markdown tablosu. `toolchains` verilirse 'Bu bilgisayarda' sütunu eklenir
    (araç zinciri yoklaması yavaş olduğu için burada yapılmaz)."""
    packs = langs.all_packs()
    planned = len(langs.LANG_KEYS)
    lines = [f"**nexus-code {len(packs)} programlama dili biliyor**"
             + (f" (planlanan: {planned})" if len(packs) != planned else ""), ""]
    head = "| # | Dil | Yıl | Çalışma biçimi | Dosya | Çalıştırma |"
    sep = "|---|---|---|---|---|---|"
    if toolchains is not None:
        head += " Bu bilgisayarda |"
        sep += "---|"
    lines += [head, sep]
    for i, p in enumerate(packs, 1):
        row = [str(i), p.name, str(p.year or "-"), _short(p.execution), f"`{p.filename}`" if p.filename else "-",
               f"`{p.run_cmd}`" if p.run_cmd else "-"]
        if toolchains is not None:
            tool = toolchains.get(p.key)
            row.append(f"kurulu (`{tool}`)" if tool else "yok")
        lines.append("| " + " | ".join(_md_cell(c) for c in row) + " |")
    missing = [k for k in langs.LANG_KEYS if langs.get(k) is None]
    if missing:
        lines += ["", f"_Henüz yüklenmemiş paketler: {', '.join(missing)}_"]
    n_tasks = len(TASKS)
    lines += ["", f"Her dilde {n_tasks} hazır görev (fibonacci, asal sayılar, sıralama, dosya, sınıf …), "
                  "parametrik döngüler, söz dizimi parçaları ve ek örnekler var.",
              "_Örnek: \"rust'ta fibonacci yaz\" · \"kotlin'de for döngüsü\" · \"python ve go farkı\" · "
              "\"merhaba dünyayı tüm dillerde göster\"_"]
    return "\n".join(lines)


def _list_reply(state: Optional[dict]) -> Reply:
    _remember(state, "list", [], "")
    return Reply(language_table(), source=SOURCE)


def _all_reply(kind: str, key: str, state: Optional[dict]) -> Optional[Reply]:
    packs = langs.all_packs()
    if kind == "task":
        title = TASK_BY_KEY[key].title
        have = [p for p in packs if p.has(key)]
        missing = [p for p in packs if not p.has(key)]
        get_code: Callable[[LangPack], str] = lambda p: p.snippets[key]
        cap = None if key == "hello" else 12
    else:
        title = _syntax_title(key)
        have = [p for p in packs if p.syntax.get(key)]
        missing = [p for p in packs if not p.syntax.get(key)]
        get_code = lambda p: p.syntax[key]
        cap = 12
    if not have:
        return None
    shown = have if cap is None else have[:cap]
    lines = [f"**{title} — {len(shown)} dilde**" + (f" (toplam {len(have)} dilde var)" if len(shown) < len(have) else ""), ""]
    if kind == "task":
        lines += [f"_{TASK_BY_KEY[key].description}_", ""]
    arts: List[Artifact] = []
    for p in shown:
        code = get_code(p)
        lines += [f"**{p.name}**", _code_block(code, _fence_tag(p)), ""]
        arts.append(_artifact(p, f"{p.name} — {title}", code))
    rest = have[len(shown):]
    if rest:
        example = rest[0]
        lines.append(f"_Diğer {len(rest)} dil ({', '.join(p.name for p in rest)}) için tek tek sor: "
                     f"\"{_loc(example).lower()} {tr_lower(title)}\"_")
    if missing:
        lines.append(f"_Bu konunun olmadığı diller: {', '.join(p.name for p in missing)}_")
    first = shown[0]
    rec = None
    if kind == "task":
        rec = _record(first, "task", key, first.snippets[key], f"{first.name} — {title}",
                      expected=langs.expected_for(first, TASK_BY_KEY[key]))
    else:
        rec = _record(first, "syntax", key, first.syntax[key], f"{first.name} — {title}")
    _remember(state, "all", [p.key for p in shown], key, rec)
    return Reply("\n".join(lines).rstrip(), artifacts=arts, source=SOURCE)


# --- bilinmeyen görev ----------------------------------------------------

_NEAREST: Tuple[Tuple[Tuple[str, ...], Tuple[Tuple[str, str], ...]], ...] = (
    (("hesap makinesi", "hesap makinasi", "calculator"),
     (("syntax", "giris"), ("syntax", "kosul"), ("syntax", "fonksiyon"))),
    (("tahmin oyunu", "sayi tahmin"), (("extra", "random"), ("syntax", "giris"), ("syntax", "dongu_while"))),
    (("oyun", "game"), (("extra", "game_loop"), ("extra", "random"))),
    (("sohbet", "chatbot", "bot"), (("syntax", "giris"), ("syntax", "dongu_while"), ("syntax", "sozluk"))),
    (("sifre", "parola", "password"), (("extra", "random"), ("syntax", "metin"))),
    (("site", "web", "api"), (("extra", "web_server"), ("extra", "http_get"), ("extra", "json"))),
    (("dosya", "klasor", "txt", "csv"), (("task", "file"), ("extra", "json"))),
    (("ortalama", "toplam", "liste", "dizi", "en buyuk", "en kucuk", "max", "min"),
     (("syntax", "liste"), ("task", "sort"), ("syntax", "dongu_for"))),
    (("saat", "tarih", "takvim", "kronometre", "zamanlayici", "alarm"), (("extra", "datetime"),)),
    (("mail", "e posta", "indir", "download"), (("extra", "http_get"),)),
    (("veri", "kayit", "tablo"), (("extra", "db"), ("extra", "json"))),
    (("sayac", "carpim tablosu", "tablosu"), (("syntax", "dongu_for"), ("task", "fizzbuzz"))),
    (("kelime", "metin", "harf", "cumle"), (("task", "wordcount"), ("task", "reverse"), ("syntax", "metin"))),
)


def _item_title(kind: str, key: str) -> str:
    if kind == "task":
        return TASK_BY_KEY[key].title
    if kind == "syntax":
        return _syntax_title(key)
    return _extra_title(key)


def _item_ok(pack: LangPack, kind: str, key: str) -> bool:
    if kind == "task":
        return pack.has(key)
    if kind == "syntax":
        return bool(pack.syntax.get(key))
    return bool(pack.extras.get(key))


def _nearest(pack: LangPack, ctx: _Ctx) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for words, items in _NEAREST:
        if _contains_any(ctx.fold, words) or any(t.startswith(w) for t in ctx.toks for w in words if " " not in w and len(w) >= 4):
            for kind, key in items:
                if _item_ok(pack, kind, key) and (kind, key) not in out:
                    out.append((kind, key))
        if len(out) >= 3:
            break
    if not out:
        used: Set[int] = set()
        for m in ctx.mentions:
            used.update(range(m.start, m.end))
        words_left = [t for i, t in enumerate(ctx.toks) if i not in used and t not in _FILLER and len(t) >= 4
                      and t not in _YAZ_FORMS and t not in _CREATE_EXACT]
        query = " ".join(words_left)
        scored: List[Tuple[float, str, str]] = []
        if query:
            for kind in ("task", "syntax", "extra"):
                for trig, key in _tables()[kind]:
                    r = difflib.SequenceMatcher(None, query, " ".join(trig)).ratio()
                    if r >= 0.55:
                        scored.append((r, kind, key))
        scored.sort(reverse=True)
        for _r, kind, key in scored:
            if _item_ok(pack, kind, key) and (kind, key) not in out:
                out.append((kind, key))
            if len(out) >= 3:
                break
    if not out:
        for kind, key in (("syntax", "giris"), ("syntax", "kosul"), ("syntax", "fonksiyon")):
            if _item_ok(pack, kind, key):
                out.append((kind, key))
    return out[:3]


def _unknown_reply(pack: LangPack, ctx: _Ctx, state: Optional[dict]) -> Reply:
    loc = _loc(pack)
    lines = [f"**{pack.name}** — bu istek için hazır bir örneğim yok; kod uydurmak yerine elimde "
             "olanları söyleyeyim.", ""]
    tasks = [TASK_BY_KEY[k].title for k in langs.TASK_KEYS if pack.has(k)]
    syn = [_syntax_title(k) for k, _, _ in SYNTAX_KEYS if pack.syntax.get(k)]
    ext = [_extra_title(k) for k, _, _ in EXTRA_KEYS if pack.extras.get(k)]
    if tasks:
        lines.append(f"- **Hazır programlar:** {', '.join(tasks)}")
    if any(pack.supports_param(k) for k in langs.PARAM_KEYS):
        lines.append("- **Parametrik döngüler:** ör. \"1'den 100'e kadar çift sayıları topla\"")
    if syn:
        lines.append(f"- **Söz dizimi:** {', '.join(syn)}")
    if ext:
        lines.append(f"- **Ek örnekler:** {', '.join(ext)}")
    near = _nearest(pack, ctx)
    if near:
        lines += ["", "**Bu isteğe en yakın olanlar:**"]
        for kind, key in near:
            lines.append(f"- \"{loc.lower()} {tr_lower(_item_title(kind, key))}\"")
    if ctx.web_app:
        lines += ["", "_Tarayıcıda çalışan bir uygulama istiyorsan: \"html ile hesap makinesi\" gibi sor._"]
    _remember(state, "unknown", [pack.key], "")
    return Reply("\n".join(lines), source=SOURCE)


# --- dil tahmini ---------------------------------------------------------

def _m(pattern: str, flags: int = re.M) -> "re.Pattern[str]":
    return re.compile(pattern, flags)


# (desen, ağırlık): ayırt edici yapılar. Negatif ağırlık = bu dil olamaz işareti.
_MARKERS: Dict[str, Tuple[Tuple["re.Pattern[str]", float], ...]] = {
    "python": ((_m(r"^\s*def \w+\(.*\)\s*(->\s*[\w\[\], .]+)?:\s*$"), 4), (_m(r"\[::-1\]"), 5),
               (_m(r"^\s*elif .*:\s*$"), 4), (_m(r"\bprint\(f[\"']"), 5),
               (_m(r"if __name__ == [\"']__main__[\"']"), 6), (_m(r"^\s*import \w+(\.\w+)*\s*$"), 2),
               (_m(r"^\s*from [\w.]+ import "), 4), (_m(r"\bfor \w+ in range\("), 4),
               (_m(r"^\s*(try|except|finally|else)\b.*:\s*$"), 2), (_m(r"\bself\.\w+"), 2),
               (_m(r"\bNone\b"), 1), (_m(r"[\"']\.join\("), 4), (_m(r"^\s*class \w+(\(.*\))?:\s*$"), 4),
               (_m(r"^\s*with open\("), 5), (_m(r"\blen\(\w+\)"), 1),
               (_m(r"\bfunc\b|\bvar \w+\s*[:=]|\bextends\b"), -4), (_m(r"\bproc \w+"), -4),
               (_m(r";\s*$"), -2)),
    "javascript": ((_m(r"\bconsole\.log\("), 4), (_m(r"\bfunction \w*\("), 2), (_m(r"=>"), 1),
                   (_m(r"\b(const|let) \w+ ="), 2), (_m(r"\brequire\([\"']"), 4), (_m(r"===|!=="), 2),
                   (_m(r"\bmodule\.exports\b"), 4), (_m(r"\bprocess\.\w+"), 2),
                   (_m(r":\s*(number|string|boolean|void|any|unknown)\b"), -4),
                   (_m(r"^\s*(interface|type) \w+"), -4), (_m(r"\w+\(\w+: \w+"), -3),
                   (_m(r"\bnew \w+<[\w, \[\]]+>\("), -4), (_m(r"^\s*local \w+|\bthen\s*$|^\s*end\s*$"), -5)),
    "typescript": ((_m(r":\s*(number|string|boolean|void|any|unknown|never)(\[\])?\b"), 4),
                   (_m(r"^\s*(export )?interface \w+"), 5), (_m(r"^\s*(export )?type \w+\s*="), 4),
                   (_m(r"\bconsole\.log\("), 3), (_m(r"\w+\(\w+: \w+"), 3), (_m(r"\bas const\b"), 4),
                   (_m(r"\breadonly \w+"), 3), (_m(r"\bRecord<"), 3), (_m(r":\s*Promise<"), 4),
                   (_m(r"\b(const|let) \w+(: [\w\[\]<>]+)? ="), 1), (_m(r"\bnew \w+<[\w, \[\]]+>\("), 4),
                   (_m(r"^\s*local \w+|\bthen\s*$|^\s*end\s*$"), -6)),
    "java": ((_m(r"\bpublic static void main\(String\[\] \w+\)"), 8), (_m(r"\bSystem\.out\.print"), 6),
             (_m(r"^\s*import java\."), 6), (_m(r"\bpublic class \w+"), 3), (_m(r"\bString\[\]"), 2),
             (_m(r"@Override"), 2), (_m(r"\bnew (ArrayList|HashMap|Scanner)<"), 3),
             (_m(r"\bInteger\.parseInt\("), 3), (_m(r"\bthrows \w+"), 2), (_m(r"\bfun \w+\("), -5),
             (_m(r"\bConsole\.Write"), -6)),
    "c": ((_m(r"#include <(stdio|stdlib|string|math|ctype|stdbool|stdint|limits)\.h>"), 6),
          (_m(r"\bprintf\("), 3), (_m(r"\bint main\((void)?\)"), 2), (_m(r"\bmalloc\(|\bfree\("), 2),
          (_m(r"\bstrtol\(|\bstrlen\(|\bstrcmp\("), 3), (_m(r"\bFILE \*"), 4), (_m(r"\bfopen\("), 3),
          (_m(r"\bstd::|#include <(iostream|vector|string|algorithm|map)>"), -8),
          (_m(r"\bclass \w+|\bnamespace\b|\btemplate\s*<|\bcout\b|\bauto \w+"), -5),
          (_m(r"\bpub fn|\bconst std = @import"), -6)),
    "cpp": ((_m(r"#include <(iostream|vector|string|algorithm|map|unordered_map|fstream|sstream|stdexcept|numeric)>"), 7),
            (_m(r"\bstd::"), 5), (_m(r"\bcout\s*<<"), 5), (_m(r"\busing namespace std"), 6),
            (_m(r"\bauto \w+"), 2), (_m(r"\btemplate\s*<"), 3), (_m(r"\bclass \w+\s*\{"), 1),
            (_m(r"\bpublic:|\bprivate:"), 3)),
    "csharp": ((_m(r"^\s*using System(\.\w+)*;"), 7), (_m(r"\bConsole\.Write(Line)?\("), 5),
               (_m(r"\bstatic void Main\("), 5), (_m(r"^\s*namespace \w+"), 2),
               (_m(r"\bforeach \(var "), 4), (_m(r"\bstring\[\] args"), 3), (_m(r"\bvar \w+ = new "), 2),
               (_m(r"\bpublic (string|int|void) \w+"), 1), (_m(r"\$\""), 2), (_m(r"\bList<\w+>"), 1),
               (_m(r"\bEnd Sub\b|\bDim \w+"), -8), (_m(r"\bSystem\.out\."), -8)),
    "go": ((_m(r"^package main\b"), 8), (_m(r"\bfmt\.Print"), 6), (_m(r"\bfunc main\(\)"), 5),
           (_m(r":="), 2), (_m(r"^import \(|^import \"fmt\""), 6), (_m(r"\bfunc \w+\(.*\) \w+ \{"), 2),
           (_m(r"\berr != nil"), 4)),
    "rust": ((_m(r"\bfn main\(\)"), 6), (_m(r"\bprintln!\("), 7), (_m(r"\blet mut "), 5),
             (_m(r"\bfn \w+\(.*\)( -> [\w<>&\[\]]+)? \{"), 3), (_m(r"&str\b|\bVec<|\bString::"), 4),
             (_m(r"\bimpl \w+"), 3), (_m(r"\bmatch \w+ \{"), 2), (_m(r"\buse std::"), 6),
             (_m(r"\.unwrap\(\)"), 3)),
    "kotlin": ((_m(r"\bfun main\("), 7), (_m(r"\bprintln\("), 2), (_m(r"\bval \w+"), 2),
               (_m(r"\bfun \w+\("), 3), (_m(r"\b(listOf|mutableListOf|mapOf|mutableMapOf|arrayOf)\("), 4),
               (_m(r"\bdata class\b"), 4), (_m(r"\bwhen \(|\bwhen \{"), 3), (_m(r"\$\{|\"\$\w+"), 1),
               (_m(r"\b\.\.\b|\buntil\b|\bdownTo\b"), 2), (_m(r"\bobject Main\b|\bdef main"), -5)),
    "swift": ((_m(r"^\s*import Foundation"), 6), (_m(r"\bfunc \w+\("), 3), (_m(r"\blet \w+"), 1),
              (_m(r"\\\("), 4), (_m(r"^\s*local \w+|\bthen\s*$"), -4), (_m(r"\bvar \w+: \w+"), 2),
              (_m(r"\bguard let\b|\bif let\b"), 4), (_m(r"\.\.\.|\.\.<"), 2), (_m(r"\bstruct \w+ \{"), 1),
              (_m(r"\bfunc \w+\(.*\) -> \w+"), 3), (_m(r"\bextends\b|\bfunc _"), -5)),
    "php": ((_m(r"<\?php"), 10), (_m(r"\$\w+"), 2), (_m(r"\becho "), 2), (_m(r"->"), 1),
            (_m(r"\bfunction \w+\(\$"), 4), (_m(r"\bforeach \(\$"), 4)),
    "ruby": ((_m(r"^\s*puts "), 5), (_m(r"^\s*def \w+(\(.*\))?\s*$"), 3), (_m(r"^\s*end\s*$"), 1),
             (_m(r"\.each(_with_index)? do \|"), 5), (_m(r"#\{"), 4), (_m(r"\bdo \|\w+"), 3),
             (_m(r"\battr_(accessor|reader)\b"), 5), (_m(r"\.times\b"), 3), (_m(r"^\s*require [\"']"), 2),
             (_m(r"\bdefmodule\b|\bIO\.puts\b|\bfunction\b|\bprintln"), -5), (_m(r"^\s*local \w+"), -5),
             (_m(r"\belseif\b|^\s*for \w+ = "), -4)),
    "dart": ((_m(r"\bvoid main\(\)"), 6), (_m(r"^\s*import [\"']dart:"), 8),
             (_m(r"\bfinal \w+"), 2), (_m(r"\b(int|String|double|bool|var) \w+ ="), 2),
             (_m(r"\bList<\w+>"), 2), (_m(r"\$\{|'\$\w+"), 2), (_m(r"\bstdout\.write"), 4)),
    "lua": ((_m(r"^\s*local \w+"), 3), (_m(r"\bfunction \w*\("), 1), (_m(r"^\s*end\s*$"), 1),
            (_m(r"^\s*local function \w+"), 3), (_m(r"\belseif\b"), 2), (_m(r"\btable\.concat\("), 3),
            (_m(r"^\s*for \w+ = -?\w+, "), 4),
            (_m(r"\b\w+:(reverse|upper|lower|sub|gsub|format|len|find|rep)\("), 3), (_m(r"\bnil\b"), 1),
            (_m(r"\bipairs\(|\bpairs\("), 4), (_m(r"\.\."), 2), (_m(r"\bio\.write\("), 5),
            (_m(r"\bthen\b"), 2), (_m(r"\bstring\.format\(|\btable\.insert\("), 3), (_m(r"~="), 3),
            (_m(r"\bio\.open\("), 4), (_m(r":\s*(number|string|boolean)\b|\btype \w+ =|\+=|\bcontinue\b"), -4)),
    "luau": ((_m(r"^\s*local \w+"), 3), (_m(r":\s*(number|string|boolean|\{)"), 5), (_m(r"\bthen\b"), 2),
             (_m(r"\{(number|string|boolean)\}"), 4), (_m(r"^\s*local function \w+"), 2),
             (_m(r"^\t+\S"), 2), (_m(r"\bcontinue\b|//"), 2), (_m(r"\bfunction \w*\(.*\)\s*:\s*[\w{(]"), 4),
             (_m(r"\+=|-="), 3), (_m(r"\bgame:GetService\(|\bInstance\.new\(|\btask\.\w+\("), 6),
             (_m(r"^\s*type \w+ ="), 4), (_m(r"\bipairs\(|\bpairs\("), 2), (_m(r"\.\."), 1),
             (_m(r"\bstring\.format\(|\btable\.insert\("), 2), (_m(r"\bio\.\w+"), -5)),
    "gdscript": ((_m(r"^extends \w+"), 8), (_m(r"\bfunc _\w+\("), 5), (_m(r"^\s*func \w+\(.*\):"), 4),
                 (_m(r"^\s*var \w+"), 2), (_m(r"\bquit\(\)"), 4), (_m(r"\bFileAccess\b"), 5),
                 (_m(r"\bVector[23]\b|\bNode[23]D\b"), 4), (_m(r"\bpass\b"), 1)),
    "r": ((_m(r"<-"), 4), (_m(r"\bcat\("), 4), (_m(r"\bfunction\(\w*"), 3), (_m(r"\bc\(\d"), 3),
          (_m(r"\bpaste0?\("), 4), (_m(r"\bseq_len\(|\bseq\(|\bsapply\(|\blength\("), 3),
          (_m(r"\bTRUE\b|\bFALSE\b"), 2), (_m(r"\bNULL\b"), 1), (_m(r"\blibrary\("), 4)),
    "julia": ((_m(r"\bprintln\("), 2), (_m(r"^\s*function \w+\("), 3), (_m(r"^\s*end\s*$"), 1),
              (_m(r"\bfor \w+ in \d+:\w+"), 5), (_m(r"(?<![.\w])join\(|(?<![.\w])string\("), 2), (_m(r"\$\w+|\$\("), 2),
              (_m(r"::\w+"), 2), (_m(r"\belseif\b"), 2), (_m(r"\bpush!\(|\bsort!\(|(?<![.\w])sort\("), 4),
              (_m(r"\bfun main|\bval \w+|\bdef \w+|\bputs\b|\blocal \w+"), -4), (_m(r"\bthen\b"), -4)),
    "perl": ((_m(r"^\s*use strict;"), 7), (_m(r"\bmy [\$@%]\w+"), 6), (_m(r"^\s*use warnings;"), 5),
             (_m(r"\bprint \""), 2), (_m(r"\bforeach my\b"), 4), (_m(r"^\s*sub \w+"), 3),
             (_m(r"\$_\b|@_\b"), 2), (_m(r"\beq\b|\bne\b"), 1)),
    "scala": ((_m(r"\bobject Main\b"), 6), (_m(r"\bdef main\(args: Array\[String\]\)"), 8),
              (_m(r"\bdef \w+\(.*\)(: \w+)? ="), 3), (_m(r"\bval \w+"), 1), (_m(r"\bprintln\("), 1),
              (_m(r"\bcase class\b"), 4), (_m(r"\bmkString\(|\bforeach\("), 3), (_m(r"\bfun \w+"), -5)),
    "haskell": ((_m(r"^main :: IO \(\)"), 8), (_m(r"^main = "), 4), (_m(r"\bputStrLn\b"), 5),
                (_m(r"^\w+ :: "), 3), (_m(r"\bmapM_\b|\bshow \w+"), 3), (_m(r"^import (qualified )?Data\."), 5),
                (_m(r"\bwhere\s*$"), 2), (_m(r"\blet \w+ = .* in\b"), 1), (_m(r"\bprintfn\b"), -5)),
    "elixir": ((_m(r"\bdefmodule\b"), 8), (_m(r"\bIO\.puts\b"), 6), (_m(r"\|>"), 2), (_m(r"\bEnum\.\w+"), 4),
               (_m(r"\bfn \w+ ->"), 4), (_m(r"\bdef \w+\(.*\) do"), 4), (_m(r"\bdefp?\b"), 1),
               (_m(r"\bFile\.(write|read)!?\("), 3), (_m(r"\bprintfn\b"), -5)),
    "clojure": ((_m(r"\(defn "), 7), (_m(r"\(println "), 5), (_m(r"\(let \["), 5), (_m(r"^\(ns "), 6),
                (_m(r"\(def "), 3), (_m(r"\(str "), 2), (_m(r"\(map |\(reduce |\(filter "), 2)),
    "fsharp": ((_m(r"\bprintfn\b"), 7), (_m(r"^\s*let \w+"), 2), (_m(r"\|>"), 2), (_m(r"\bmatch .* with\b"), 3),
               (_m(r"\[<EntryPoint>\]"), 6), (_m(r"\bList\.\w+|\bSeq\.\w+|\bArray\.\w+"), 3),
               (_m(r"\bopen System\b"), 5), (_m(r"\bmutable\b"), 2), (_m(r"\bdefmodule\b"), -5)),
    "zig": ((_m(r"@import\(\"std\"\)"), 9), (_m(r"\bpub fn main\(\)"), 6), (_m(r"!void"), 4),
            (_m(r"\btry \w+"), 2), (_m(r"\bconst \w+ = "), 1), (_m(r"\bstd\.\w+"), 3), (_m(r"\bvar \w+: \w+"), 2)),
    "nim": ((_m(r"^\s*proc \w+"), 6), (_m(r"^\s*echo "), 5), (_m(r"^\s*import (strutils|sequtils|tables|os|math)"), 6),
            (_m(r"\bfor \w+ in \d+\s*\.\.\s*"), 3), (_m(r"^\s*(let|var|const) \w+"), 1), (_m(r"\bseq\["), 3),
            (_m(r"\bresult\b"), 1), (_m(r"\bdiscard\b"), 3), (_m(r"@\["), 5), (_m(r"\.\.<"), 2)),
    "vbnet": ((_m(r"^\s*Module \w+"), 8), (_m(r"\bSub Main\(\)"), 6), (_m(r"\bEnd (Sub|Module|If|Function|Class)\b"), 6),
              (_m(r"\bDim \w+"), 5), (_m(r"^\s*Imports System"), 5), (_m(r"\bConsole\.Write(Line)?\("), 2),
              (_m(r"\bAs (Integer|String|Boolean|Double|New)\b"), 4), (_m(r"\bNext\b"), 2)),
    "fortran": ((_m(r"^\s*program \w+", re.M | re.I), 6), (_m(r"^\s*end program", re.M | re.I), 6),
                (_m(r"\bimplicit none\b", re.M | re.I), 7), (_m(r"\binteger\s*::", re.M | re.I), 5),
                (_m(r"\bprint ['\"]\(", re.M | re.I), 4), (_m(r"\bwrite\s*\(\s*\*", re.M | re.I), 4),
                (_m(r"^\s*do \w+\s*=", re.M | re.I), 4), (_m(r"\bend do\b", re.M | re.I), 4)),
    "pascal": ((_m(r"^\s*program \w+;", re.M | re.I), 7), (_m(r"\bbegin\b", re.M | re.I), 2),
               (_m(r"^\s*end\.\s*$", re.M | re.I), 6), (_m(r"\bwriteln\(", re.M | re.I), 5),
               (_m(r":="), 1), (_m(r"\{\$mode", re.M | re.I), 7), (_m(r"^\s*var\s*$", re.M | re.I), 3),
               (_m(r"\bprocedure \w+|\bfunction \w+\(.*\): \w+;", re.M | re.I), 3)),
    "assembly": ((_m(r"^\s*section \.(text|data|bss)"), 9), (_m(r"^\s*global _start"), 8),
                 (_m(r"\bsyscall\b"), 6), (_m(r"^\s*mov \w+, "), 4), (_m(r"\b(rax|rdi|rsi|rdx|rcx|rbx)\b"), 2),
                 (_m(r"^\s*(jmp|jne|je|jl|jg|cmp|inc|dec|call|ret)\b"), 2)),
    "sql": ((_m(r"\bSELECT\b", re.M | re.I), 3), (_m(r"\bWITH RECURSIVE\b", re.M | re.I), 7),
            (_m(r"\bFROM \w+", re.M), 2), (_m(r"\bCREATE TABLE\b", re.M | re.I), 6),
            (_m(r"\bINSERT INTO\b", re.M | re.I), 5), (_m(r"\bGROUP BY\b|\bORDER BY\b", re.M | re.I), 3),
            (_m(r"\bUNION ALL\b", re.M | re.I), 4), (_m(r";\s*$"), 1)),
    "bash": ((_m(r"^#!/(usr/)?bin/(env )?(ba)?sh"), 9), (_m(r"^\s*echo "), 2), (_m(r"^\s*(fi|done|esac)\s*$"), 5),
             (_m(r"\$\(\("), 4), (_m(r"\$\{?\w+\}?"), 1), (_m(r"\bthen\s*$"), 2), (_m(r"\[\[ .* \]\]"), 4),
             (_m(r"^\s*local \w+="), 3), (_m(r"\bdeclare -A\b"), 6), (_m(r"\bprintf '"), 3)),
    "powershell": ((_m(r"\bWrite-(Output|Host)\b"), 7), (_m(r"\$\w+\s*=", re.M), 1), (_m(r"-(eq|ne|lt|le|gt|ge)\b"), 3),
                   (_m(r"\bforeach \(\$\w+ in "), 4), (_m(r"\bfunction \w+(-\w+)?\s*\{"), 2), (_m(r"\$_\b"), 2),
                   (_m(r"\b(Get|Set|New)-\w+"), 4), (_m(r"\[int\]|\[string\]"), 3), (_m(r"\bparam\("), 3)),
    "batch": ((_m(r"^@echo off", re.M | re.I), 9), (_m(r"\bset /a\b", re.M | re.I), 6),
              (_m(r"%%\w|%\w+%|!\w+!"), 4), (_m(r"\bsetlocal\b", re.M | re.I), 6), (_m(r"^\s*goto \w+|^:\w+", re.M | re.I), 3),
              (_m(r"^\s*rem\b", re.M | re.I), 3), (_m(r"\bif /i\b|\bexist\b"), 2)),
}

# 1.8.0 ek dilleri: sözdizimi bir çekirdek dile çok benzeyenler için ayırt edici işaretler
# (artı puan) ve o çekirdek dile karşı-işaretler (eksi puan).
_EK_MARKERS: Dict[str, Tuple[Tuple["re.Pattern[str]", float], ...]] = {
    "delphi": ((_m(r"\{\$APPTYPE CONSOLE\}", re.M | re.I), 10), (_m(r"\bSystem\.(SysUtils|Generics)"), 6),
               (_m(r"\bT[A-Z]\w+ = class\b"), 4), (_m(r"\binherited\b"), 3)),
    "mojo": ((_m(r"^\s*fn \w+\(.*\)( raises)?( -> [\w\[\]]+)?:\s*$"), 9), (_m(r"\b(var|alias) \w+(: \w+)? = "), 3),
             (_m(r"^\s*struct \w+.*:\s*$"), 4), (_m(r"\bout self\b|\bmut self\b"), 4)),
    "crystal": ((_m(r"\b\w+ : (Int32|Int64|String|Bool|Float64|Array|Hash)\b"), 7),
                (_m(r"\b(Array|Hash)\((Int32|Int64|String)"), 6), (_m(r"\bof (Int32|String)\b"), 6),
                (_m(r"\b(Int32|Int64|Float64)\b"), 3), (_m(r"\.to_i\?|\bString::Builder\b"), 4)),
    "vba": ((_m(r"\bDebug\.Print\b"), 10), (_m(r"\bMsgBox\b"), 4), (_m(r"\bCollection\b|\bScripting\.Dictionary\b"), 4),
            (_m(r"^\s*Sub \w+\(\)", re.M), 2)),
    "vbscript": ((_m(r"\bWScript\.(Echo|StdOut)"), 10), (_m(r"\bCreateObject\(\""), 5), (_m(r"^\s*Option Explicit"), 2)),
    "freebasic": ((_m(r"\bDim (Shared )?As \w+"), 7), (_m(r"^\s*Print\b", re.M), 3), (_m(r"\bSleep\b|\bScreen \d"), 2),
                  (_m(r"\bOpen \".*\" For (Output|Input) As #"), 4)),
    "qbasic": ((_m(r"^\s*PRINT\b", re.M), 3), (_m(r"\bDIM \w+", re.M), 2)),
    "idris": ((_m(r"^\w+ : .*->|^main : IO \(\)", re.M), 7), (_m(r"\bputStrLn\b"), 1), (_m(r"^module Main", re.M), 3)),
    "vlang": ((_m(r"\bprintln\('"), 6), (_m(r"\bmut \w+ :="), 6), (_m(r"\w+ := "), 2), (_m(r"\$\{|'\$\w+"), 2)),
    "janet": ((_m(r"\((string|array|table|os|file|math|buffer)/[\w-]+"), 7), (_m(r"@\[|@\{"), 5),
              (_m(r"\((var|set|each|loop) "), 3)),
    "hy": ((_m(r"\(setv "), 8), (_m(r"\(import "), 3), (_m(r"\(defclass "), 4)),
    "fennel": ((_m(r"\((local|var|each|icollect|collect|lambda) "), 6), (_m(r"\(fn \w+ \["), 4)),
    "cuda": ((_m(r"\b__global__\b"), 10), (_m(r"<<<.*>>>"), 9), (_m(r"\bcuda(Malloc|Memcpy|DeviceSynchronize|Free)\b"), 6)),
    "objectivec": ((_m(r"#import <Foundation/Foundation\.h>"), 10), (_m(r"@autoreleasepool"), 8),
                   (_m(r"@interface|@implementation|@end\b"), 6), (_m(r"\bNSLog\(|@\""), 4)),
    "octave": ((_m(r"\bend(function|for|if|while)\b"), 7), (_m(r"^\s*function .*= ", re.M), 4), (_m(r"\bdisp\("), 3),
               (_m(r"\bnum2str\(|\bsprintf\(|\bfprintf\("), 2)),
    "matlab": ((_m(r"^\s*function .*= ", re.M), 3), (_m(r"\bdisp\("), 3), (_m(r"\bnum2str\(|\bfprintf\("), 2)),
    "tcl": ((_m(r"\[expr "), 7), (_m(r"^\s*proc \w+ \{", re.M), 7), (_m(r"^\s*set \w+ ", re.M), 4),
            (_m(r"\bforeach \w+ \$"), 4), (_m(r"\blappend\b|\blindex\b|\bstring (length|index|reverse)\b"), 4)),
    "moonscript": ((_m(r"= \(.*\) ->|= ->|=>"), 5), (_m(r"\bprint \""), 2), (_m(r"\bclass \w+\s*$", re.M), 2)),
    "livescript": ((_m(r"\bconsole\.log\b(?!\()"), 4), (_m(r"\b\w+ = \(.*\) ->|->"), 2)),
    "coffeescript": ((_m(r"\bconsole\.log\b(?!\()"), 4), (_m(r"\b\w+ = \(.*\) ->"), 4)),
    "jq": ((_m(r"^\s*def \w+(\([^)]*\))?: ", re.M), 6), (_m(r"\| (tostring|join\(|length|keys)\b"), 4),
           (_m(r"\[range\(|\breduce \w+|\$\w+ \|"), 3)),
    "nushell": ((_m(r"\| each \{|\$in\b|\| str \w+"), 6), (_m(r"^\s*def \w+ \[", re.M), 6)),
    "makefile": ((_m(r"^\.PHONY:", re.M), 8), (_m(r"^\w[\w.-]*:.*\n\t", re.M), 6), (_m(r"\$\(\w+\)"), 2)),
    "tsql": ((_m(r"\bDECLARE @\w+"), 8), (_m(r"^\s*PRINT ", re.M), 4), (_m(r"\bSET @\w+"), 4), (_m(r"\bNVARCHAR\b"), 3)),
    "plpgsql": ((_m(r"\$\$ LANGUAGE plpgsql"), 10), (_m(r"\bRETURN NEXT\b|\bRETURNS SETOF\b"), 5)),
    "plsql": ((_m(r"\bDBMS_OUTPUT\.PUT_LINE\b"), 10), (_m(r"^SET SERVEROUTPUT ON", re.M), 6)),
    "vimscript": ((_m(r"^\s*function! ", re.M), 8), (_m(r"\b[alsg]:\w+"), 5), (_m(r"^\s*(let|echo) ", re.M), 2)),
    "gleam": ((_m(r"^import gleam/", re.M), 10), (_m(r"\bpub fn main\(\)"), 3)),
    "chapel": ((_m(r"^\s*proc \w+\(.*\)( : \w+)? \{", re.M), 7), (_m(r"\bconfig const\b"), 6), (_m(r"\bwriteln\("), 1)),
    "rexx": ((_m(r"^\s*say ", re.M), 7), (_m(r"^\s*do \w+ = \d+ to ", re.M | re.I), 4)),
    "apex": ((_m(r"\bSystem\.debug\("), 10),),
    "sml": ((_m(r"\bInt\.toString\b|\bString\.concatWith\b"), 6), (_m(r"^\s*fun \w+ [^(=]*=", re.M), 4),
            (_m(r"^\s*val \w+ = ", re.M), 3)),
    "logo": ((_m(r"\bprint \["), 6), (_m(r"^to \w+", re.M), 5)),
    "raku": ((_m(r"-> \$\w+ \{"), 6), (_m(r"\.say\b"), 5), (_m(r"^\s*say ", re.M), 3)),
    "groovy": ((_m(r"^\s*println \"", re.M), 6), (_m(r"^\s*def \w+ = ", re.M), 4), (_m(r"\.each \{"), 4)),
    "fish": ((_m(r"\(seq \d+|\bset -[lgx] "), 6), (_m(r"\$argv\b"), 4), (_m(r"^\s*end\s*$", re.M), 1)),
    "applescript": ((_m(r"\bset \w+ to\b"), 6), (_m(r"^\s*end (repeat|if|tell)\b", re.M), 6),
                    (_m(r"\btell application\b"), 6)),
}
# karşı-işaretler: çekirdek dil -> (ek dile özgü desen, eksi puan)
_EK_COUNTER: Dict[str, Tuple[Tuple["re.Pattern[str]", float], ...]] = {
    "pascal": ((_m(r"\{\$APPTYPE CONSOLE\}|\bSystem\.SysUtils\b", re.M | re.I), -8),
               (_m(r"^\s*proc \w+\(.*\)( : \w+)? \{", re.M), -6)),
    "python": ((_m(r"^\s*fn \w+\("), -8), (_m(r"\(setv "), -5)),
    "ruby": ((_m(r"\b\w+ : (Int32|Int64|String|Bool|Float64|Array|Hash)\b|\b(Int32|Int64)\b"), -6),
             (_m(r"\[expr |^\s*proc \w+ \{"), -6)),
    "vbnet": ((_m(r"\bDebug\.Print\b|\bWScript\.|\bDim (Shared )?As \w+"), -8),),
    "haskell": ((_m(r"^\w+ : [^:]", re.M), -5),),
    "rust": ((_m(r"\w+ := |\bprintln\('"), -6),),
    "clojure": ((_m(r"\((string|array|table|os|file)/[\w-]+|@\[|@\{|\(setv "), -6),
                (_m(r"\((local|icollect|collect) "), -5)),
    "c": ((_m(r"\b__global__\b|<<<|@autoreleasepool|#import <Foundation"), -8),
          (_m(r"\bend(function|for|if|while)\b|\bdisp\("), -6)),
    "bash": ((_m(r"^\.PHONY:", re.M), -6),),
    "sql": ((_m(r"\bDECLARE @\w+|\$\$ LANGUAGE plpgsql|\bDBMS_OUTPUT\.", re.M), -8),),
    "nim": ((_m(r"^\s*function! |\bend(function|for|if|while)\b|\(seq \d+", re.M), -6),),
    "kotlin": ((_m(r"^\s*fun \w+ [^(=]*=", re.M), -4),),
    "perl": ((_m(r"-> \$\w+ \{|\.say\b"), -5),),
    "java": ((_m(r"\bSystem\.debug\(|^\s*println \"", re.M), -6),),
    "csharp": ((_m(r"\bSystem\.debug\("), -6),),
    "javascript": ((_m(r"\bconsole\.log\b(?!\()"), -4),),
}
for _k, _extra in _EK_MARKERS.items():
    _MARKERS[_k] = _MARKERS.get(_k, ()) + _extra
for _k, _extra in _EK_COUNTER.items():
    _MARKERS[_k] = _MARKERS.get(_k, ()) + _extra

_IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def guess_language(code: str) -> List[Tuple[str, float]]:
    """Yapıştırılan kodun dili için sıralı tahminler: [(dil anahtarı, pay 0..1), ...]."""
    if not code or not code.strip():
        return []
    code = code[:20000]
    idx = _index()
    packs = langs.all_packs()
    toks = set(_IDENT_RE.findall(code))
    raw: Dict[str, float] = {}
    for p in packs:
        s = 0.0
        for sig in p.signatures:
            if sig and sig in code:
                s += idx.sig_w.get((p.key, sig), 2.0)
        for k in idx.kw.get(p.key, frozenset()) & toks:
            s += 0.6 * idx.kw_idf.get(k, 0.0)
        for b in idx.bi.get(p.key, frozenset()) & toks:
            s += 0.3 * idx.bi_idf.get(b, 0.0)
        for rx, w in _MARKERS.get(p.key, ()):
            if rx.search(code):
                s += w
        raw[p.key] = s
    positive = {k: v for k, v in raw.items() if v > 0}
    total = sum(positive.values())
    if total <= 0:
        return []
    order = {k: i for i, k in enumerate(langs.LANG_KEYS)}
    ranked = sorted(positive.items(), key=lambda kv: (-kv[1], order.get(kv[0], 99)))
    return [(k, round(v / total, 3)) for k, v in ranked]


def _extract_code(text: str) -> str:
    m = re.search(r"```[^\n]*\n(.*?)(?:```|$)", text, re.S)
    if m:
        return m.group(1).strip("\n")
    lines = text.split("\n")
    if len(lines) > 1:
        body = [ln for ln in lines if not (len(ln) < 80 and _GUESS_RE.search(tr_lower(ln).translate(_TR_FOLD)))]
        return "\n".join(body).strip("\n")
    if ":" in text:
        return text.split(":", 1)[1].strip()
    return ""


def _guess_reply(code: str, state: Optional[dict]) -> Reply:
    ranked = guess_language(code)
    if not ranked:
        text = ("Bu kodun dilini tanıyamadım. Biraz daha uzun bir parça yapıştırırsan "
                "(ör. bir fonksiyon ya da birkaç satır) tekrar denerim.")
        _remember(state, "guess", [], "")
        return Reply(text, source=SOURCE)
    top_key, top_share = ranked[0]
    pack = langs.get(top_key)
    name = pack.name if pack else top_key
    lines = [f"**Tahmin: {name}** (güven: %{round(top_share * 100)})", ""]
    if len(ranked) > 1:
        others = []
        for k, v in ranked[1:4]:
            p = langs.get(k)
            others.append(f"{p.name if p else k} %{round(v * 100)}")
        lines.append("Diğer olasılıklar: " + ", ".join(others))
        lines.append("")
    lines.append("_Tahmin; ayırt edici söz dizimi parçalarına ve anahtar kelimelere bakar, "
                 "çok kısa kodlarda yanılabilir._")
    if pack is not None:
        lines.append(f"_Bu dil hakkında: \"{pack.name.lower()} nedir\"_")
    _remember(state, "guess", [top_key], top_key)
    return Reply("\n".join(lines), source=SOURCE)


# ===========================================================================
# Herkese açık algılama işlevleri
# ===========================================================================

def detect_languages(text: str) -> List[LangPack]:
    """Metinde (programlama anlamında) geçen tüm diller, geçiş sırasıyla."""
    if not text or not text.strip():
        return []
    return list(_Ctx(text, None).packs)


def detect_language(text: str) -> Optional[LangPack]:
    """Metinde geçen ilk dil."""
    found = detect_languages(text)
    return found[0] if found else None


# ===========================================================================
# handle
# ===========================================================================

def _default_pack(state: Optional[dict]) -> Optional[LangPack]:
    if isinstance(state, dict):
        last = state.get(LAST_KEY)
        if isinstance(last, dict) and last.get("lang"):
            p = langs.get(str(last["lang"]))
            if p is not None:
                return p
    return langs.get("python") or next(iter(langs.all_packs()), None)


def _followup(ctx: _Ctx, state: Optional[dict]) -> Optional[Reply]:
    """"bunu rust'a çevir", "peki go'da?", "c# versiyonu" -> son öğeyi yeni dilde üretir."""
    if not isinstance(state, dict):
        return None
    intent = state.get(INTENT_KEY) if isinstance(state.get(INTENT_KEY), dict) else {}
    last = state.get(LAST_KEY) if isinstance(state.get(LAST_KEY), dict) else {}
    prev_lang = str(intent.get("langs", [""])[0] if intent.get("langs") else last.get("lang", ""))
    targets = [p for p in ctx.packs if p.key != prev_lang] or ctx.packs
    target = targets[-1:]
    kind = str(intent.get("kind", ""))
    if intent and kind not in ("task", "loop", "syntax", "extra", "all", "card", "pitfalls", "run"):
        return None     # karşılaştırma, liste, tahmin ... sonrası: eski kodu diriltme
    if kind in ("card", "pitfalls", "run"):
        pack = target[0]
        if kind == "card":
            return _card_reply(pack, state)
        if kind == "pitfalls":
            return _pitfalls_reply(pack, state)
        return _run_info_reply(pack, state)
    if not last or not last.get("code"):
        return None
    lkind = str(last.get("kind", ""))
    key = str(last.get("key", ""))
    loop = _spec_from(last.get("loop")) if lkind == "loop" else None
    if lkind == "loop" and loop is None:
        return None
    if lkind not in ("task", "loop", "syntax", "extra"):
        return None
    return _code_reply(target, lkind, key, loop, state)


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Kod isteğini yanıtlar; istek bu modüle ait değilse None döner."""
    if not isinstance(text, str) or not text.strip():
        return None
    text = text[:20000]
    st = state if isinstance(state, dict) else None

    # 1) yapıştırılan kodun dili
    low = tr_lower(text).translate(_TR_FOLD)
    head = low if "```" not in low else low.split("```", 1)[0]
    if _GUESS_RE.search(head) or _GUESS_RE.search(low.split("\n", 1)[0]):
        code = _extract_code(text)
        if code and len(code.strip()) >= 3:
            return _guess_reply(code, st)

    ctx = _Ctx(text, st)
    packs = ctx.packs

    # 2) dil listesi
    if ctx.list_q and not packs and not ctx.task:
        return _list_reply(st)

    choice = ctx.code_choice()
    loop_ok = ctx.loop is not None or bool(ctx.loop_err)

    # web sayfası / tarayıcı uygulaması isteği webgen'e aittir
    if ctx.web_explicit or (ctx.web_app and (not packs or all(p.key in ("javascript", "typescript")
                                                              for p in packs))):
        weak_choice = choice is None or (choice.kind == "extra" and choice.key in ("gui", "game_loop", "random",
                                                                                   "web_server", "3d"))
        if not ctx.task and not loop_ok and weak_choice:
            return None

    # 3) karşılaştırma
    if len(packs) >= 2 and ctx.cmp_q and not ctx.task and not loop_ok:
        return _compare_reply(packs, st)

    # 4) tüm dillerde
    if ctx.all_q and (ctx.task or (choice is not None and choice.kind == "syntax")):
        if ctx.task is not None:
            r = _all_reply("task", ctx.task.key, st)
        else:
            r = _all_reply("syntax", choice.key, st)  # type: ignore[union-attr]
        if r is not None:
            return r

    if packs:
        target = packs
        if ctx.follow_strong and len(packs) >= 2:
            target = packs[-1:]
        # 5a) parametrik döngü
        loopish = ctx.loop_wordy or ctx.num_word
        loop_first = choice is None or choice.kind != "task" or choice.generic
        if ctx.loop is not None and loopish and loop_first:
            return _code_reply(target, "loop", ctx.loop.template, ctx.loop, st)
        if ctx.loop_err and loopish and loop_first:
            _remember(st, "loop_error", [p.key for p in packs], "")
            return Reply(f"**Döngü isteği anlaşılamadı:** {ctx.loop_err}", source=SOURCE)
        # 5b) tuzaklar
        if ctx.pit_q and not ctx.task:
            return _pitfalls_reply(packs[0], st)
        # 5c) görev / ek / söz dizimi
        if choice is not None:
            if not (ctx.about_q and choice.kind == "syntax" and not ctx.syntax_mark and not ctx.create_verb):
                return _code_reply(target, choice.kind, choice.key, None, st)
        # 5d) çalıştırma / kurulum
        if ctx.run_q:
            return _run_info_reply(packs[0], st)
        # 5e) dil kartı (açık soru)
        if ctx.card_q:
            if len(packs) >= 2:
                return _compare_reply(packs, st)
            return _card_reply(packs[0], st)
        # 5f) takip / çeviri
        if (ctx.has_last or ctx.has_intent) and (ctx.follow_strong or ctx.follow_weak or ctx.bare()):
            r = _followup(ctx, st)
            if r is not None:
                return r
        if ctx.follow_strong and any(t.startswith(("cevir", "donustur", "translate", "convert"))
                                     for t in ctx.toks):
            pack = packs[-1]
            _remember(st, "followup_empty", [pack.key], "")
            return Reply(
                f"Çevirmek için önce benden bir kod iste (ör. \"python'da fibonacci yaz\"), sonra "
                f"\"bunu {_dat(pack).lower()} çevir\" de. Yapıştırdığın rastgele bir kodu satır satır "
                f"çeviremem; ama görevin adını söylersen (fibonacci, asal sayılar, sıralama, dosya "
                f"okuma …) {_loc(pack)} hazır örneğini veririm.", source=SOURCE)
        # 5g) yalnızca dil adı
        if ctx.bare() and any(not m.weak or m.glued or _apostrophe(ctx.raw, m.alias)
                              or (m.end < len(ctx.toks) and ctx.toks[m.end] in _WEAK_CTX_NEXT)
                              for m in ctx.mentions):
            return _card_reply(packs[0], st)
        # 5h) bilinmeyen görev: dürüst yanıt
        if ctx.create_verb or ctx.syntax_mark:
            if ctx.web_app and all(p.key in ("javascript", "typescript") for p in packs):
                return None
            return _unknown_reply(packs[0], ctx, st)
        return None

    # 6) dil belirtilmemiş
    if ctx.nedir and not ctx.create_verb:
        return None
    pack = _default_pack(st)
    if pack is None:
        return None
    n = len(langs.all_packs())
    from_state = bool(st and isinstance(st.get(LAST_KEY), dict) and st[LAST_KEY].get("lang") == pack.key)
    why = f"son kullandığın dili ({pack.name}) seçtim" if from_state else f"{pack.name} kullandım"
    other = _suggest_other(pack)
    note = f"_Dil belirtmediğin için {why}; {n} dilde yazabilirim"
    note += (f" — başka dil için \"bunu {_dat(other).lower()} çevir\" de._" if other is not None else "._")
    loop_first = ctx.task is None or ctx.task.generic
    if ctx.loop is not None and ctx.loop_wordy and loop_first:
        return _code_reply([pack], "loop", ctx.loop.template, ctx.loop, st, prefix=note)
    if ctx.loop_err and ctx.loop_wordy and loop_first:
        _remember(st, "loop_error", [], "")
        return Reply(f"**Döngü isteği anlaşılamadı:** {ctx.loop_err}", source=SOURCE)
    if ctx.task is not None and ctx.code_intent and not ctx.web_explicit:
        if not (ctx.extra is not None and not ctx.extra.generic and ctx.task.generic):
            return _code_reply([pack], "task", ctx.task.key, None, st, prefix=note)
    if (ctx.has_last and choice is not None and choice.kind in ("syntax", "extra")
            and (ctx.syntax_mark or ctx.follow_weak or ctx.code_intent) and not ctx.web_explicit):
        return _code_reply([pack], choice.kind, choice.key, None, st)
    return None


# ===========================================================================
# Çalıştırma
# ===========================================================================

def _format_run(name: str, pack: Optional[LangPack], res: Any, expected: Optional[str]) -> str:
    from . import runner
    lines: List[str] = []
    if not res.available:
        lines += [f"**{name} — çalıştırılamadı**", "", res.message or "Kurulu bir araç zinciri bulunamadı."]
        if pack is not None:
            if pack.toolchain and pack.toolchain not in (res.message or ""):
                lines.append(f"- **Gerekli araç:** {pack.toolchain}")
            if pack.run_cmd and pack.run_cmd not in (res.message or ""):
                lines.append(f"- **Elle çalıştırma:** `{pack.run_cmd}`"
                             + (f" (dosya: `{pack.filename}`)" if pack.filename else ""))
        return "\n".join(lines)
    tool = f"`{res.toolchain}`" if res.toolchain else "?"
    if res.ok:
        lines.append(f"**{name} — çalıştırıldı** · araç: {tool} · süre: {_sec(res.elapsed)}")
        lines.append("")
        out = runner.normalize_output(res.stdout)
        if out:
            lines += ["**Çıktı:**", _text_block(out)]
        else:
            lines.append("_(Program çıktı üretmedi.)_")
        if expected is not None:
            if out == runner.normalize_output(expected):
                lines += ["", "Çıktı beklenen çıktıyla **aynı**."]
            else:
                lines += ["", "Çıktı beklenenden **farklı**. Beklenen:", _text_block(expected)]
        if res.stderr.strip():
            lines += ["", "**Uyarılar (stderr):**", _code_block(_tail(res.stderr, 15), "text")]
        return "\n".join(lines)
    if res.timed_out:
        lines += [f"**{name} — süre sınırı aşıldı** · araç: {tool}", "", res.message or "Süre sınırı aşıldı."]
        if res.stdout.strip():
            lines += ["", "**O ana kadarki çıktı:**", _text_block(runner.normalize_output(res.stdout), 30)]
        return "\n".join(lines)
    if res.stage == "compile":
        lines += [f"**{name} — derleme hatası** · araç: {tool}", ""]
        if res.stderr.strip():
            lines.append(_code_block(_tail(res.stderr, 30), "text"))
        else:
            lines.append(res.message or "Derleme başarısız.")
        return "\n".join(lines)
    lines += [f"**{name} — çalışma hatası** · araç: {tool} · süre: {_sec(res.elapsed)}", "",
              res.message or f"Program {res.returncode} çıkış koduyla bitti."]
    if res.stdout.strip():
        lines += ["", "**Çıktı:**", _text_block(runner.normalize_output(res.stdout), 30)]
    if res.stderr.strip():
        lines += ["", "**Hata çıktısı (stderr):**", _code_block(_tail(res.stderr, 30), "text")]
    return "\n".join(lines)


def run_code_reply(lang_key: str, code: str, stdin: str = "", expected: Optional[str] = None) -> Reply:
    """Kodu nexus.runner ile yerel araç zinciriyle çalıştırır ve sonucu Markdown olarak biçimlendirir.

    DİKKAT: kum havuzu yoktur; yalnızca kullanıcının açık isteğiyle çağrılmalıdır (/calistir)."""
    pack = langs.get(lang_key)
    name = pack.name if pack else lang_key
    if not code or not code.strip():
        return Reply("Çalıştırılacak kod boş.", source=SOURCE)
    try:
        from . import runner
        res = runner.run_code(lang_key, code, stdin=stdin)
    except Exception as exc:  # çalıştırıcı hatası sohbeti düşürmesin
        return Reply(f"**{name}** kodu çalıştırılırken beklenmeyen bir hata oluştu: "
                     f"`{type(exc).__name__}: {exc}`", source=SOURCE)
    return Reply(_format_run(name, pack, res, expected), source=SOURCE)


def run_last(state: Optional[dict]) -> Reply:
    """Son üretilen kodu çalıştırır (/calistir)."""
    last = state.get(LAST_KEY) if isinstance(state, dict) else None
    if not isinstance(last, dict) or not last.get("code") or not last.get("lang"):
        return Reply("Henüz çalıştırılacak bir kod yok. Önce bir kod iste — örneğin "
                     "\"python'da fibonacci yaz\" — sonra `/calistir` yaz.", source=SOURCE)
    lang = str(last["lang"])
    pack = langs.get(lang)
    name = pack.name if pack else lang
    kind = last.get("kind")
    key = last.get("key")
    cmd = f"`{pack.run_cmd}`" if pack is not None and pack.run_cmd else "dilin kendi komutu"
    if kind == "syntax":
        return Reply(f"Son yanıt bir söz dizimi parçasıydı ({name}), tam bir program değil; bu yüzden "
                     f"çalıştırmıyorum. Çalışan bir örnek iste (ör. \"{_loc(pack).lower() if pack else lang} "
                     f"fibonacci yaz\") ve sonra `/calistir` de.", source=SOURCE)
    if kind == "extra" and key in ("gui", "web_server"):
        what = "bir pencere açar" if key == "gui" else "kapanmayan bir sunucu başlatır"
        return Reply(f"Bu örnek ({name}) {what}; sohbet içinden çalıştırmak uygun değil. "
                     f"Dosyayı kaydedip kendin çalıştır: {cmd}.", source=SOURCE)
    stdin = "Ada\n" if (kind == "extra" and key == "input") else ""
    expected = last.get("expected")
    return run_code_reply(lang, str(last["code"]), stdin=stdin,
                          expected=expected if isinstance(expected, str) else None)
