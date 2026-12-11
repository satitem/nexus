"""nexus/langs/_schema.py — dil paketlerinin ortak şeması ve görev tanımları.

Saf veri + doğrulama: hiçbir nexus modülünü import etmez (döngüsel bağımlılık yok).

Bir dil paketi (`nexus/langs/<anahtar>.py`) tek bir `PACK = LangPack(...)` nesnesi
tanımlar. Paket şunları içerir:

  * künye        : ad, yıl, yaratıcı, paradigma, tip sistemi, bellek modeli...
  * kart         : dili anlatan Türkçe özet (bilgi kartı)
  * snippets     : sabit görevler için çalışır örnek kodlar (TASKS)
  * parametrik   : "a'dan b'ye kadar ... sayıları yazdır/topla" üreteci şablonları
  * syntax       : "X dilinde Y nasıl yazılır" için kısa söz dizimi parçaları
  * extras       : isteğe bağlı ek örnekler (http, json, async, 3d ...)
  * keywords / builtins / signatures : sözlük ve dil tahmini için

Her sabit görevin beklenen çıktısı (Task.expected) kesindir ve yalnızca ASCII
karakter içerir; `tools/test_langs.py` kurulu araç zincirleriyle bunu doğrular.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# --------------------------------------------------------------------------
# Parametrik şablon yer tutucuları
# (str.format kullanılmaz: süslü parantez çoğu dilde sözdizimidir.)
# --------------------------------------------------------------------------
PH_A = "@A@"        # aralığın başı (dahil)
PH_B = "@B@"        # aralığın sonu (dahil)
PH_B1 = "@B1@"      # aralığın sonu + 1 (üst sınırı hariç tutan diller için)
PH_COND = "@COND@"  # süzgeç koşulu ifadesi
PH_K = "@K@"        # bölen
PH_X = "@X@"        # birleşik koşulun sol tarafı
PH_Y = "@Y@"        # birleşik koşulun sağ tarafı


@dataclass(frozen=True)
class Task:
    """Tüm dillerde aynı çıktıyı üretmesi gereken sabit görev."""

    key: str
    title: str                  # Türkçe başlık
    description: str            # programın ne yaptığı (Türkçe)
    expected: str               # tam stdout (satırlar \n ile; sonda \n yok; yalnızca ASCII)
    triggers: Tuple[str, ...]   # algılama anahtarları (küçük harf, ASCII'ye indirgenmiş)
    expected_base1: str = ""    # dizileri 1'den başlatan dillerde (index_base == 1) beklenen çıktı


TASKS: Tuple[Task, ...] = (
    Task("hello", "Merhaba dünya",
         "Ekrana tek satır selam yazar.",
         "Merhaba, nexus!",
         ("merhaba dunya", "hello world", "selam dunya", "ilk program", "merhaba nexus")),
    Task("fibonacci", "Fibonacci dizisi",
         "İlk 10 Fibonacci sayısını tek satırda, aralarında birer boşlukla yazar.",
         "0 1 1 2 3 5 8 13 21 34",
         ("fibonacci", "fibonaci", "fibonacci dizisi", "fibo")),
    Task("factorial", "Faktöriyel",
         "10 faktöriyeli bir fonksiyonla hesaplar ve yazar.",
         "10! = 3628800",
         ("faktoriyel", "factorial", "faktoryel")),
    Task("primes", "Asal sayılar",
         "2 ile 30 arasındaki asal sayıları tek satırda, aralarında birer boşlukla yazar.",
         "2 3 5 7 11 13 17 19 23 29",
         ("asal sayi", "asal sayilar", "asal", "prime number", "prime numbers", "primes")),
    Task("fizzbuzz", "FizzBuzz",
         "1'den 15'e kadar sayar: 3'ün katında Fizz, 5'in katında Buzz, ikisinin katında FizzBuzz yazar.",
         "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz",
         ("fizzbuzz", "fizz buzz")),
    Task("reverse", "Metni ters çevirme",
         "\"nexus\" metnini ters çevirip yazar.",
         "suxen",
         ("ters cevir", "tersine cevir", "tersten yaz", "metni ters", "string ters",
          "yaziyi ters", "reverse string", "reverse a string")),
    Task("sort", "Sıralama",
         "[5, 3, 8, 1, 9, 2] dizisini küçükten büyüğe sıralar; tek satırda, aralarında birer boşlukla yazar.",
         "1 2 3 5 8 9",
         ("sirala", "siralama", "kucukten buyuge", "dizi sirala", "liste sirala", "sort")),
    Task("wordcount", "Kelime sayma",
         "\"elma armut elma kiraz armut elma\" metnindeki kelimeleri sayar; kelimeleri alfabetik sırayla "
         "\"kelime: adet\" biçiminde, her biri ayrı satırda yazar.",
         "armut: 2\nelma: 3\nkiraz: 1",
         ("kelime say", "kelime frekans", "kelime sayaci", "kelime sayisi", "kac kez gec",
          "frekans", "word count", "word frequency")),
    Task("class", "Sınıf / yapı",
         "name ve score alanları olan bir Player türü tanımlar; describe() metodu "
         "\"Ada: 36 puan\" metnini üretir ve program bunu yazar.",
         "Ada: 36 puan",
         ("sinif", "class", "nesne", "struct", "yapi tanimla", "oop ornegi", "nesne yonelimli ornek")),
    Task("file", "Dosya yazma ve okuma",
         "nexus_demo.txt dosyasına \"nexus\" satırını yazar, dosyayı geri okur ve içeriği ekrana yazar.",
         "nexus",
         ("dosya oku", "dosyaya yaz", "dosya yaz", "dosya islem", "dosya ac", "dosya okuma",
          "dosya yazma", "file read", "file write", "read file", "write file")),
    Task("error", "Hata yakalama",
         "Geçersiz bir işlemi (\"abc\" metnini tam sayıya çevirmek gibi) dener, hatayı yakalar ve "
         "\"Hata bulundu\" yazar.",
         "Hata bulundu",
         ("hata yakala", "hata yonetimi", "hata isleme", "try catch", "try except", "istisna",
          "exception", "error handling")),
    Task("gcd", "En büyük ortak bölen",
         "Öklid algoritmasıyla 48 ve 18'in en büyük ortak bölenini bulur.",
         "gcd(48, 18) = 6",
         ("ebob", "obeb", "gcd", "en buyuk ortak bolen", "oklid")),
    Task("binsearch", "İkili arama",
         "Sıralı [1, 3, 5, 7, 9, 11] dizisinde 7'yi ikili aramayla bulur ve dilin doğal indeksini yazar "
         "(0 tabanlı dillerde 3, dizileri 1'den başlatan dillerde 4).",
         "Bulundu: indeks 3",
         ("ikili arama", "binary search", "binsearch"),
         expected_base1="Bulundu: indeks 4"),
    Task("palindrome", "Palindrom denetimi",
         "\"kayak\" kelimesinin palindrom olup olmadığını denetler ve sonucu yazar.",
         "kayak bir palindrom",
         ("palindrom", "palindrome")),
)

TASK_KEYS: Tuple[str, ...] = tuple(t.key for t in TASKS)
TASK_BY_KEY: Dict[str, Task] = {t.key: t for t in TASKS}

# Parametrik şablon anahtarları
PARAM_KEYS: Tuple[str, ...] = ("range_print", "range_sum", "loop_print", "loop_sum")

# (şablon, a, b, koşul, beklenen çıktı) — tools/test_langs.py bunları da çalıştırır.
# koşul: None | ("mod", k) | ("notmod", k) | ("and", koşul, koşul)
PARAM_TESTS: Tuple[Tuple[str, int, int, object, str], ...] = (
    ("range_print", 1, 5, None, "1\n2\n3\n4\n5"),
    ("range_sum", 1, 100, None, "5050"),
    ("loop_print", 1, 20, ("mod", 3), "3\n6\n9\n12\n15\n18"),
    ("loop_print", 1, 10, ("notmod", 2), "1\n3\n5\n7\n9"),
    ("loop_sum", 1, 100, ("mod", 2), "2550"),
    ("loop_sum", 1, 100, ("and", ("mod", 3), ("mod", 5)), "315"),
)

# "X dilinde Y nasıl yazılır" soruları için söz dizimi başlıkları
# (anahtar, Türkçe başlık, algılama anahtarları)
SYNTAX_KEYS: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    ("yorum", "Yorum satırı", ("yorum", "comment", "aciklama satiri")),
    ("degisken", "Değişken tanımlama", ("degisken", "variable", "degisken tanimla")),
    ("sabit", "Sabit tanımlama", ("sabit", "const", "constant")),
    ("fonksiyon", "Fonksiyon tanımlama", ("fonksiyon", "function", "metot", "method", "yordam")),
    ("kosul", "Koşul (if / else)", ("kosul", "if else", "if", "eger", "sart")),
    ("dongu_for", "for döngüsü", ("for dongusu", "for", "dongu", "loop", "tekrar")),
    ("dongu_while", "while döngüsü", ("while dongusu", "while")),
    ("liste", "Liste / dizi", ("liste", "dizi", "array", "list", "vektor")),
    ("sozluk", "Sözlük / eşleme (map)", ("sozluk", "map", "dict", "dictionary", "hash", "anahtar deger")),
    ("metin", "Metin işlemleri", ("metin", "string", "yazi birlestir", "interpolasyon")),
    ("sinif", "Sınıf / yapı", ("sinif", "class", "struct", "yapi")),
    ("hata", "Hata yönetimi", ("hata", "try", "catch", "exception", "istisna")),
    ("import", "Modül içe aktarma", ("import", "modul", "kutuphane", "paket", "include", "using")),
    ("giris", "Kullanıcıdan girdi alma", ("girdi", "input", "kullanicidan", "klavyeden")),
    ("lambda", "Anonim fonksiyon (lambda)", ("lambda", "anonim", "closure", "ok fonksiyon")),
)
SYNTAX_KEY_NAMES: Tuple[str, ...] = tuple(k for k, _, _ in SYNTAX_KEYS)

# İsteğe bağlı ek örnekler (beklenen çıktı yok; testte çalıştırılmaz)
# (anahtar, Türkçe başlık, algılama anahtarları)
EXTRA_KEYS: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    ("http_get", "HTTP GET isteği", ("http", "istek at", "get istegi", "request", "url cek", "api cagir")),
    ("json", "JSON okuma / yazma", ("json",)),
    ("async", "Eşzamansız (async) örnek", ("async", "await", "eszamansiz", "asenkron", "coroutine", "goroutine")),
    ("web_server", "Basit web sunucusu", ("web sunucu", "http sunucu", "web server", "http server", "sunucu yaz")),
    ("db", "Veritabanı erişimi", ("veritabani", "database", "sqlite", "sorgu calistir")),
    ("cli_args", "Komut satırı argümanları", ("arguman", "argv", "komut satiri", "command line", "parametre al")),
    ("regex", "Düzenli ifade (regex)", ("regex", "duzenli ifade", "regular expression")),
    ("datetime", "Tarih ve saat", ("tarih", "saat", "datetime", "zaman damgasi", "simdiki zaman")),
    ("random", "Rastgele sayı", ("rastgele", "random", "zar")),
    ("unit_test", "Birim testi", ("birim test", "unit test", "test yaz")),
    ("input", "Girdi okuyup selamlama", ("isim sor", "girdi oku", "kullanicidan al", "stdin")),
    ("thread", "İş parçacığı / paralellik", ("thread", "is parcacigi", "paralel", "es zamanli")),
    ("gui", "Pencere / arayüz", ("pencere", "gui", "arayuz", "buton", "form")),
    ("game_loop", "Oyun döngüsü", ("oyun dongusu", "game loop", "oyun", "hareket ettir")),
    ("3d", "3B sahne / nesne", ("3d", "3b", "uc boyut", "kup ciz", "mesh", "sahne")),
)
EXTRA_KEY_NAMES: Tuple[str, ...] = tuple(k for k, _, _ in EXTRA_KEYS)

# Karşılaştırma tablosu için künye alanları (alan adı, Türkçe etiket)
META_FIELDS: Tuple[Tuple[str, str], ...] = (
    ("year", "Çıkış yılı"),
    ("creator", "Yaratıcı"),
    ("paradigm", "Paradigma"),
    ("typing", "Tip sistemi"),
    ("execution", "Çalışma biçimi"),
    ("memory", "Bellek yönetimi"),
    ("used_for", "Kullanım alanı"),
    ("tooling", "Araçlar"),
    ("ext", "Dosya uzantısı"),
    ("version", "Örneklerin sürümü"),
)


@dataclass(frozen=True)
class LangPack:
    """Bir programlama dilinin nexus-code içindeki tüm bilgisi."""

    # --- kimlik
    key: str                      # modül adıyla aynı: "python", "cpp", "csharp" ...
    name: str                     # görünen ad: "Python", "C++", "C#"
    aliases: Tuple[str, ...]      # güçlü adlar (küçük harf, ASCII): ("python", "python3", "piton")
    weak_aliases: Tuple[str, ...] = ()   # belirsiz adlar; yalnızca kod bağlamında eşleşir: ("c",), ("go",)
    fence: str = ""               # Markdown kod bloğu etiketi: "python", "cpp", "csharp"

    # --- künye (Türkçe, kısa)
    year: int = 0
    creator: str = ""
    paradigm: str = ""
    typing: str = ""
    execution: str = ""
    memory: str = ""
    used_for: str = ""
    tooling: str = ""
    ext: str = ""                 # ".py"
    version: str = ""             # örneklerin hedeflediği sürüm: "Python 3.8+"

    # --- bilgi kartı
    card: str = ""                # 4-7 cümlelik Türkçe özet
    pitfalls: Tuple[str, ...] = ()  # tipik tuzaklar (Türkçe)

    # --- çalıştırma
    filename: str = ""            # örneğin kaydedileceği dosya adı: "main.py", "Main.java"
    run_cmd: str = ""             # gösterilecek komut: "python main.py"
    toolchain: str = ""           # gereken araç: "Python 3 (python.org)"
    comment: str = "#"            # satır yorumu öneki
    index_base: int = 0           # dizilerin doğal ilk indeksi (Lua, R, Julia, Fortran ... için 1)

    # --- sabit görevler: görev anahtarı -> kod
    snippets: Dict[str, str] = field(default_factory=dict)
    omits: Dict[str, str] = field(default_factory=dict)   # yazılmayan görev -> Türkçe gerekçe
    notes: Dict[str, str] = field(default_factory=dict)   # görev -> kısa Türkçe not (isteğe bağlı)

    # --- parametrik üreteç (döngü değişkeninin adı her zaman `i`)
    range_print: str = ""         # @A@..@B@ (veya @B1@) arasını satır satır yazar
    range_sum: str = ""           # @A@..@B@ toplamını yazar
    loop_print: str = ""          # @COND@ sağlayanları satır satır yazar
    loop_sum: str = ""            # @COND@ sağlayanların toplamını yazar
    cond_mod: str = ""            # "i % @K@ == 0"
    cond_notmod: str = ""         # "i % @K@ != 0"
    cond_and: str = ""            # "@X@ and @Y@"

    # --- hızlı başvuru ve ekler
    syntax: Dict[str, str] = field(default_factory=dict)   # SYNTAX_KEYS anahtarları
    extras: Dict[str, str] = field(default_factory=dict)   # EXTRA_KEYS anahtarları

    # --- sözlük ve dil tahmini
    keywords: Tuple[str, ...] = ()     # ayrılmış kelimeler
    builtins: Tuple[str, ...] = ()     # sık kullanılan yerleşik fonksiyon / tip / modül adları
    signatures: Tuple[str, ...] = ()   # yapıştırılan kodun dilini tahmin etmek için ayırt edici parçalar

    # ------------------------------------------------------------------
    def has(self, task_key: str) -> bool:
        return bool(self.snippets.get(task_key))

    def supports_param(self, template_key: str) -> bool:
        return bool(getattr(self, template_key, ""))

    def meta(self) -> List[Tuple[str, str]]:
        """Karşılaştırma tablosu satırları: (etiket, değer)."""
        rows = []
        for attr, label in META_FIELDS:
            val = getattr(self, attr)
            rows.append((label, str(val) if val else "-"))
        return rows


def expected_for(pack: LangPack, task: Task) -> str:
    """Bu dil için görevin beklenen çıktısı (indeks tabanına göre)."""
    if pack.index_base == 1 and task.expected_base1:
        return task.expected_base1
    return task.expected


# --------------------------------------------------------------------------
# Parametrik şablon üretimi
# --------------------------------------------------------------------------

def render_cond(pack: LangPack, cond: object) -> Optional[str]:
    """Koşul tanımını dile özgü ifadeye çevirir. Desteklenmiyorsa None."""
    if cond is None:
        return None
    kind = cond[0]  # type: ignore[index]
    if kind == "mod":
        return pack.cond_mod.replace(PH_K, str(cond[1])) if pack.cond_mod else None  # type: ignore[index]
    if kind == "notmod":
        return pack.cond_notmod.replace(PH_K, str(cond[1])) if pack.cond_notmod else None  # type: ignore[index]
    if kind == "and":
        if not pack.cond_and:
            return None
        left = render_cond(pack, cond[1])   # type: ignore[index]
        right = render_cond(pack, cond[2])  # type: ignore[index]
        if left is None or right is None:
            return None
        return pack.cond_and.replace(PH_X, left).replace(PH_Y, right)
    return None


def render_param(pack: LangPack, template_key: str, a: int, b: int,
                 cond: object = None) -> Optional[str]:
    """Parametrik şablonu doldurur. Dil bu şablonu desteklemiyorsa None döner."""
    template = getattr(pack, template_key, "")
    if not template:
        return None
    code = template.replace(PH_A, str(a)).replace(PH_B1, str(b + 1)).replace(PH_B, str(b))
    if PH_COND in code:
        expr = render_cond(pack, cond)
        if expr is None:
            return None
        code = code.replace(PH_COND, expr)
    return code


# --------------------------------------------------------------------------
# Doğrulama
# --------------------------------------------------------------------------
# Takma adlar textutil.fold() çıktısı biçiminde olmalı: nokta ve tire boşluğa döner
# ("vb.net" -> "vb net", "node.js" -> "node js").
_ALIAS_OK = set("abcdefghijklmnopqrstuvwxyz0123456789+# ")


def _non_ascii_outside_comments(code: str, comment: str) -> List[str]:
    """Yorum dışında ASCII olmayan karakter içeren satırları döndürür."""
    bad = []
    for line in code.split("\n"):
        if all(ord(ch) < 128 for ch in line):
            continue
        idx = line.find(comment) if comment else -1
        head = line if idx < 0 else line[:idx]
        if any(ord(ch) >= 128 for ch in head):
            bad.append(line.strip())
    return bad


def validate(pack: LangPack, module_key: str = "") -> List[str]:
    """Paketteki şema ihlallerini Türkçe mesaj listesi olarak döndürür (boş = sorun yok)."""
    p: List[str] = []
    k = pack.key
    if module_key and pack.key != module_key:
        p.append(f"{module_key}: PACK.key '{pack.key}' modül adıyla aynı olmalı")
    if not pack.name:
        p.append(f"{k}: name boş")
    if not pack.aliases:
        p.append(f"{k}: aliases boş")
    for al in pack.aliases + pack.weak_aliases:
        if not al or al != al.strip() or "  " in al or any(ch not in _ALIAS_OK for ch in al):
            p.append(f"{k}: alias '{al}' fold() biçiminde olmalı (yalnızca a-z 0-9 + # ve tek boşluk)")
    if pack.index_base not in (0, 1):
        p.append(f"{k}: index_base 0 ya da 1 olmalı")
    for attr in ("fence", "creator", "paradigm", "typing", "execution", "memory", "used_for",
                 "tooling", "ext", "version", "filename", "run_cmd", "toolchain"):
        if not getattr(pack, attr):
            p.append(f"{k}: {attr} boş")
    if not pack.year:
        p.append(f"{k}: year boş")
    if not (250 <= len(pack.card) <= 1200):
        p.append(f"{k}: card uzunluğu 250-1200 karakter olmalı (şu an {len(pack.card)})")
    if len(pack.pitfalls) < 3:
        p.append(f"{k}: en az 3 pitfalls gerekli")

    for t in TASK_KEYS:
        if pack.has(t) and t in pack.omits:
            p.append(f"{k}: '{t}' hem snippets hem omits içinde")
        if not pack.has(t) and t not in pack.omits:
            p.append(f"{k}: '{t}' görevi yok (snippets'e ekle ya da omits'te gerekçe yaz)")
    for t in list(pack.snippets) + list(pack.omits) + list(pack.notes):
        if t not in TASK_BY_KEY:
            p.append(f"{k}: bilinmeyen görev anahtarı '{t}'")

    all_code = dict(pack.snippets)
    for name in PARAM_KEYS:
        tpl = getattr(pack, name)
        if tpl:
            all_code[name] = tpl
            if PH_A not in tpl or (PH_B not in tpl and PH_B1 not in tpl):
                p.append(f"{k}: {name} şablonunda {PH_A} ve {PH_B}/{PH_B1} olmalı")
            if name.startswith("loop_") and PH_COND not in tpl:
                p.append(f"{k}: {name} şablonunda {PH_COND} olmalı")
            if name.startswith("range_") and PH_COND in tpl:
                p.append(f"{k}: {name} şablonunda {PH_COND} olmamalı")
    if (pack.loop_print or pack.loop_sum) and not pack.cond_mod:
        p.append(f"{k}: loop_* şablonu varken cond_mod boş olamaz")
    if pack.cond_mod and PH_K not in pack.cond_mod:
        p.append(f"{k}: cond_mod içinde {PH_K} olmalı")
    if pack.cond_notmod and PH_K not in pack.cond_notmod:
        p.append(f"{k}: cond_notmod içinde {PH_K} olmalı")
    if pack.cond_and and (PH_X not in pack.cond_and or PH_Y not in pack.cond_and):
        p.append(f"{k}: cond_and içinde {PH_X} ve {PH_Y} olmalı")

    for name, code in all_code.items():
        if code != code.strip("\n"):
            p.append(f"{k}: '{name}' kodunun başında/sonunda boş satır var")
        if any(line != line.rstrip() for line in code.split("\n")):
            p.append(f"{k}: '{name}' kodunda satır sonu boşluğu var")
        if len(code.split("\n")) > 120:
            p.append(f"{k}: '{name}' 120 satırdan uzun")
        bad = _non_ascii_outside_comments(code, pack.comment)
        if bad:
            p.append(f"{k}: '{name}' yorum dışında ASCII olmayan karakter içeriyor: {bad[0]!r}")

    for s in pack.syntax:
        if s not in SYNTAX_KEY_NAMES:
            p.append(f"{k}: bilinmeyen syntax anahtarı '{s}'")
    if len(pack.syntax) < 8:
        p.append(f"{k}: en az 8 syntax girdisi gerekli (şu an {len(pack.syntax)})")
    for e in pack.extras:
        if e not in EXTRA_KEY_NAMES:
            p.append(f"{k}: bilinmeyen extras anahtarı '{e}'")
    if len(pack.keywords) < 8:
        p.append(f"{k}: en az 8 keywords gerekli")
    if len(pack.builtins) < 12:
        p.append(f"{k}: en az 12 builtins gerekli")
    if len(pack.signatures) < 4:
        p.append(f"{k}: en az 4 signatures gerekli")
    return p
