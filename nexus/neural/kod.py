"""nexus/neural/kod.py — nexus-code ağının kendisi kod yazar (hazır örnek değil).

Akış:
  1. Türkçe istek -> ağın eğitimde gördüğü görev başlığı. Eğitim verisi (tools/kod_veri.py) Rosetta
     Code görev adlarını ("Bubble sort", "Fibonacci sequence" ...) ve CodeSearchNet açıklamalarını
     İngilizce başlık olarak kullanır; nexus dil paketlerinin Türkçe başlıkları da veride vardır.
     Küçük bir Türkçe->İngilizce programlama sözlüğü isteği o başlığa çevirir; çeviremezse Türkçe
     başlık kalır.
  2. İstem: "<yorum> <başlık> (<Dil>)\\n" — ağ aynı istemden birkaç adayı farklı sıcaklıklarla birlikte
     yazar (Net.generate_many).
  3. Adaylar istenen dilde mi diye bakılır ve log-olasılığa göre sıralanır; sırayla derleyici ya da
     ayrıştırıcıyla denetlenir (runner.check_syntax — kod asla çalıştırılmaz). İlk geçen gösterilir.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

from ..textutil import fold

# codegen görev anahtarı -> Rosetta Code görev adı
TASK_EN = {
    "hello": "Hello world", "fibonacci": "Fibonacci sequence", "factorial": "Factorial",
    "primes": "Sieve of Eratosthenes", "fizzbuzz": "FizzBuzz", "reverse": "Reverse a string",
    "sort": "Sort an integer array", "wordcount": "Word frequency", "class": "Classes",
    "file": "File input/output", "error": "Exceptions", "gcd": "Greatest common divisor",
    "binsearch": "Binary search", "palindrome": "Palindrome detection",
}

# Çok kelimeli kalıplar (katlanmış Türkçe, kelime başları) -> İngilizce. Büyük harfle başlayanlar
# Rosetta Code görev adıdır; onlar bulunursa başlık yalnızca onlardan oluşur.
PHRASES: Tuple[Tuple[str, str], ...] = (
    ("merhaba dunya", "Hello world"), ("kabarcik sirala", "Bubble sort"),
    ("hizli sirala", "Quicksort"), ("birlestirme sirala", "Merge sort"),
    ("birlestirmeli sirala", "Merge sort"), ("secmeli sirala", "Selection sort"),
    ("secim sirala", "Selection sort"), ("eklemeli sirala", "Insertion sort"),
    ("araya ekleme sirala", "Insertion sort"), ("yigin sirala", "Heapsort"),
    ("ikili arama agac", "Binary search tree"), ("ikili arama", "Binary search"),
    ("dogrusal arama", "Linear search"), ("eratosten", "Sieve of Eratosthenes"),
    ("en buyuk ortak bolen", "Greatest common divisor"), ("en kucuk ortak kat", "Least common multiple"),
    ("hanoi kule", "Towers of Hanoi"), ("sayi tahmin", "Guess the number"),
    ("tahmin oyun", "Guess the number"), ("tas kagit makas", "Rock-paper-scissors"),
    ("tic tac toe", "Tic-tac-toe"), ("hesap makine", "Calculator"), ("bagli liste", "Linked list"),
    ("ikili agac", "Binary tree"), ("matris carp", "Matrix multiplication"), ("artik yil", "Leap year"),
    ("sezar sifre", "Caesar cipher"), ("roma rakam", "Roman numerals"),
    ("carpim tablo", "Multiplication tables"), ("sicaklik donus", "Temperature conversion"),
    ("asal sayi", "Prime numbers"), ("kelime frekans", "Word frequency"), ("kelime say", "Word count"),
    ("harf say", "Letter frequency"), ("karakter say", "Count characters"),
    ("en kisa yol", "Dijkstra's algorithm"), ("geri sayim", "Countdown"), ("yilan oyun", "Snake"),
    ("hata yakala", "Exceptions"), ("dosya oku", "read|file"), ("dosyaya yaz", "write|file"),
    ("http istek", "HTTP request"), ("web sunucu", "Web server"), ("is parcacig", "Threads"),
    ("metni ters", "Reverse a string"), ("metin ters", "Reverse a string"),
    ("sesli harf", "vowels"), ("cift sayi", "even numbers"), ("tek sayi", "odd numbers"),
    ("rastgele sayi", "Random numbers"), ("en buyuk", "maximum"), ("en kucuk", "minimum"),
    ("ters cevir", "reverse"),
)

WORDS = {
    "ebob": "Greatest common divisor", "ekok": "Least common multiple", "fibonacci": "Fibonacci sequence",
    "faktoriyel": "Factorial", "fizzbuzz": "FizzBuzz", "palindrom": "Palindrome detection",
    "anagram": "Anagrams", "ackermann": "Ackermann function", "yigin": "Stack", "kuyruk": "Queue",
    "asal": "Prime numbers", "quicksort": "Quicksort", "dijkstra": "Dijkstra's algorithm",
    "sirala": "sort", "liste": "list", "dizi": "array", "matris": "matrix", "toplam": "sum",
    "topla": "sum", "ortalama": "average", "carp": "multiply", "bol": "divide", "kare": "square",
    "karekok": "square root", "sayi": "numbers", "kelime": "words", "metin": "string", "harf": "letters",
    "karakter": "characters", "dosya": "file", "oku": "read", "yazdir": "print", "goster": "print",
    "say": "count", "bul": "find", "hesapla": "compute", "cevir": "convert", "donustur": "convert",
    "kontrol": "check", "denetle": "check", "ters": "reverse", "oyun": "game", "zar": "dice",
    "sinif": "class", "nesne": "object", "kalitim": "inheritance", "arayuz": "interface",
    "ozyineleme": "recursion", "ozyinelemeli": "recursive", "tarih": "date", "saat": "time",
    "json": "JSON", "xml": "XML", "csv": "CSV", "base64": "Base64", "md5": "MD5", "sha256": "SHA-256",
    "sozluk": "dictionary", "kume": "set", "agac": "tree", "graf": "graph", "satranc": "chess",
    "tahta": "board", "ciz": "draw", "sekil": "shape", "daire": "circle", "ucgen": "triangle",
    "dikdortgen": "rectangle", "alan": "area", "cevre": "perimeter", "sifre": "password",
    "uret": "generate", "olustur": "create", "sil": "delete", "ekle": "add", "guncelle": "update",
    "banka": "bank", "hesap": "account", "hesab": "account", "kitab": "book", "envanter": "inventory", "ogrenci": "student",
    "kitap": "book", "kutuphane": "library", "kullanici": "user", "mesaj": "message", "sohbet": "chat",
    "sunucu": "server", "istemci": "client", "soket": "socket", "veritabani": "database",
    "tablo": "table", "sorgu": "query", "zamanlayici": "timer", "sayac": "counter",
    "kup": "cube", "pi": "pi", "ikilik": "binary", "onaltilik": "hexadecimal", "bit": "bits",
    "mantik": "logic", "dongu": "loop", "fonksiyon": "function", "parametre": "parameters",
    "girdi": "input", "cikti": "output", "kullanicidan": "user input", "al": "get",
}

# İngilizcede başa gelen fiiller ("dizideki en büyük sayıyı bul" -> "find array maximum numbers")
_VERBS = frozenset(("read", "print", "count", "find", "compute", "convert", "check", "reverse", "draw",
                    "generate", "create", "delete", "add", "update", "sort", "sum", "multiply", "divide",
                    "get", "write"))

_FILLER = frozenset((
    "yaz", "yazar", "yazin", "yazsana", "kod", "kodu", "kodla", "kodunu", "program", "programi",
    "programini", "bir", "ile", "icin", "olan", "eden", "yapan", "bulan", "hesaplayan", "yazan", "lutfen",
    "bana", "misin", "musun", "mi", "mu", "dilinde", "dili", "dilde", "kullanarak", "basit", "ornek",
    "ornegi", "yap", "yapar", "olarak", "seklinde", "bi", "da", "de", "ve", "veya", "nasil",
))


def _match_word(word: str, key: str) -> bool:
    if word == key:
        return True
    if len(key) < 3 or not word.startswith(key):
        return False
    return len(key) >= 4 or len(word) - len(key) <= 3


def english_title(title: str) -> Optional[str]:
    """Türkçe görev başlığı -> ağın eğitimdeki İngilizce başlığı; çeviremezse None."""
    words = [w for w in fold(title).replace("-", " ").replace("/", " ").split() if w]
    words = [w.strip(".,;:!?'\"()") for w in words]
    words = [w for w in words if w]
    tasks: List[str] = []
    parts: List[str] = []
    unknown = 0
    i = 0
    phrases = sorted(PHRASES, key=lambda p: -len(p[0].split()))
    while i < len(words):
        hit = None
        for tr, en in phrases:
            pw = tr.split()
            if i + len(pw) <= len(words) and all(_match_word(words[i + j], pw[j]) for j in range(len(pw))):
                hit = (len(pw), en)
                break
        if hit is None:
            best = ""
            for key in WORDS:
                if len(key) > len(best) and _match_word(words[i], key):
                    best = key
            if best:
                hit = (1, WORDS[best])
        if hit is None:
            if words[i] not in _FILLER:
                unknown += 1
            i += 1
            continue
        n, en = hit
        for e in en.split("|"):
            (tasks if e[:1].isupper() and e not in ("JSON", "XML", "CSV", "MD5", "SHA-256", "Base64")
             else parts).append(e)
        i += n
    if tasks:
        return " and ".join(dict.fromkeys(tasks))
    if not parts or unknown > len(parts):
        return None
    verbs = [p for p in parts if p in _VERBS]
    rest = [p for p in parts if p not in _VERBS]
    text = " ".join(dict.fromkeys(verbs + rest))
    return text[:1].upper() + text[1:]


def task_title(request_title: str, task_key: Optional[str] = None) -> str:
    if task_key and task_key in TASK_EN:
        return TASK_EN[task_key]
    return english_title(request_title) or request_title.strip()


def prompt_for(title: str, pack) -> str:
    c = (getattr(pack, "comment", "") or "#").strip()
    return f"{c} {title} ({pack.name})\n"


@dataclass
class Written:
    code: str
    checked: Optional[bool]          # True geçti · False hiçbiri geçmedi · None denetleyici yok
    tool: str = ""
    message: str = ""                # son derleyici hatası (geçmediyse)
    title: str = ""                  # ağa verilen başlık
    tried: int = 0                   # denetlenen aday
    candidates: int = 0
    notes: List[str] = field(default_factory=list)


def ready(model_key: str = "nexus-code") -> bool:
    """nexus-code için kelime parçalı (2. nesil) ağ yüklü mü?"""
    if model_key != "nexus-code":
        return False
    from . import get
    net = get(model_key)
    return net is not None and getattr(net, "bpe", None) is not None


def _seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)


def _clean(text: str) -> str:
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    return "\n".join(lines)


_JAVA_TYPE = re.compile(r"^\s*(?:(?:public|private|protected|abstract|final|static|sealed)\s+)*"
                        r"(?:class|interface|enum|record)\s+\w+", re.M)


def _complete(code: str, pack) -> str:
    """Java'da ağ çoğu zaman tek başına bir metot yazar (CodeSearchNet işlev düzeyindedir):
    derlenebilsin diye `Main` sınıfına sarılır, `import java.util.*;` eklenir."""
    if pack.key != "java" or _JAVA_TYPE.search(code):
        return code
    lines = code.split("\n")
    imports = []
    while lines and re.match(r"\s*(?:import|package)\s", lines[0]):
        ln = lines.pop(0).strip()
        if ln.startswith("import") and ln not in imports:
            imports.append(ln)
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return code
    if "import java.util.*;" not in imports:
        imports.insert(0, "import java.util.*;")
    body = "\n".join(("    " + ln) if ln.strip() else "" for ln in lines)
    return "\n".join(imports) + "\n\npublic class Main {\n" + body + "\n}"


def _lang_rank(code: str, pack) -> int:
    """0: dil tahmininde ilk sırada · 1: ilk 3'te · 2: değil."""
    try:
        from .. import codegen
        guesses = [k for k, _ in codegen.guess_language(code)[:3]]
    except Exception:
        return 1
    if not guesses:
        return 1
    if guesses[0] == pack.key:
        return 0
    return 1 if pack.key in guesses else 2


def write_code(request_title: str, pack, task_key: Optional[str] = None, n: int = 4,
               max_new: int = 420, check: bool = True, model_key: str = "nexus-code",
               temps: Sequence[float] = (0.2, 0.45, 0.7, 0.9)) -> Optional[Written]:
    """Ağdan `n` aday yazdırır; derleyiciden ilk geçeni döndürür (yoksa en olası adayı, checked=False/None)."""
    if not ready(model_key):
        return None
    from . import get
    net = get(model_key)
    title = task_title(request_title, task_key)
    prompt = prompt_for(title, pack)
    ts = list(temps)[:max(1, n)]
    try:
        raw = net.generate_many(prompt, ts, max_new=max_new, top_k=40, seed=_seed(pack.key + title))
    except Exception:
        return None
    seen = set()
    cands: List[Tuple[int, float, str]] = []
    for text, lp in raw:
        code = _complete(_clean(text), pack)
        if len(code) < 15 or code in seen:
            continue
        seen.add(code)
        cands.append((_lang_rank(code, pack), -lp, code))
    if not cands:
        return None
    cands.sort(key=lambda c: (c[0], c[1]))
    good = [c for c in cands if c[0] < 2]          # başka dile kaymış adaylar elenir
    out = Written(code=(good or cands)[0][2], checked=None, title=title, candidates=len(cands))
    if not good:
        out.checked, out.tool, out.tried = False, "dil tahmini", len(cands)
        out.message = f"adaylar {pack.name} gibi görünmüyor"
        return out
    from .. import runner
    if not check or not runner.has_syntax_checker(pack.key):
        return out
    last_msg, tool = "", ""
    for _, _, code in good:
        res = runner.check_syntax(pack.key, code)
        if res.ok is None:
            return out
        out.tried += 1
        tool = res.tool
        if res.ok:
            out.code, out.checked, out.tool = code, True, res.tool
            return out
        last_msg = res.message
    out.checked, out.tool, out.message = False, tool, last_msg
    return out
