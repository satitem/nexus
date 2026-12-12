"""nexus/kb/errors.py — hata sözlüğü: geliştiricilerin karşılaştığı hata mesajları için kartlar.

Her kart `(konu_kimliği, başlık, anahtarlar, gövde)` biçimindedir:
* başlık  : hata metni, geliştiricinin ekranda gördüğü haliyle
* gövde   : **Neden** → **Çözüm** (numaralı adımlar) → küçük örnek
* anahtar : yapıştırılan hata metninin fold() halinde geçen, değişken adlarından bağımsız parçalar

Konu kimlikleri "hata " önekiyle başlar; diğer kart modülleriyle (ör. engineering'deki
"deadlock", web'deki "cors") çakışmaz. Saf veri: hiçbir nexus modülünü import etmez.
"""

from __future__ import annotations

from textwrap import dedent
from typing import List, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]


def _card(topic: str, title: str, keys: Tuple[str, ...], body: str) -> Card:
    """Gövdedeki ortak girintiyi ve baş/son boşlukları temizleyip kartı kurar."""
    return (topic, title, keys, dedent(body).strip())


CARDS: List[Card] = [
    # ================================================================ Python
    _card(
        "hata nameerror",
        "NameError: name 'x' is not defined",
        ("nameerror", "nameerror name", "name error", "name is not defined"),
        r"""
        **Neden:** Python bir adı (değişken, fonksiyon, modül) kullanıldığı anda bulamadı. Sık sebepler: yazım ya da büyük/küçük harf farkı (`Toplam` ≠ `toplam`); değişkeni tanımlamadan önce kullanmak; `import` satırını unutmak (`math.sqrt` için `import math`); başka bir fonksiyonun yerel değişkenine dışarıdan erişmek; metni tırnaksız yazmak (`print(merhaba)`).

        **Çözüm:**
        1. Hata satırındaki adı bul; Python 3.10+ çoğu zaman `Did you mean: '...'?` önerisi de verir.
        2. Yazımı tanım satırıyla karakter karakter karşılaştır.
        3. Tanımın kullanımdan **önce** çalıştığından emin ol (yalnızca bir `if` dalında tanımlanan adlara dikkat).
        4. Modül ya da fonksiyon ise ilgili `import` satırını ekle; metin kastedildiyse tırnak içine al.

        **Örnek:**
        ```python
        toplam = 0
        print(Toplam)   # NameError: name 'Toplam' is not defined
        print(toplam)   # doğru
        ```
        """,
    ),
    _card(
        "hata typeerror",
        "TypeError: unsupported operand type(s) / 'NoneType' object is not subscriptable",
        ("typeerror", "unsupported operand type", "can only concatenate str", "is not subscriptable",
         "object is not callable", "required positional argument"),
        r"""
        **Neden:** Bir işlem, onu desteklemeyen türde bir değere uygulandı. Tipik biçimler:
        - `unsupported operand type(s) for +: 'int' and 'str'`, `can only concatenate str (not "int") to str` — sayı ile metni toplamak.
        - `'NoneType' object is not subscriptable` — `None` dönen bir şeye `[...]` uygulamak (`liste.sort()` yerinde sıralar ve `None` döndürür).
        - `'int' object is not callable` — sayıyı fonksiyon gibi çağırmak ya da `sum`, `list`, `str` gibi yerleşik adı değişken yapıp gölgelemek.
        - `missing 1 required positional argument` / `takes 1 positional argument but 2 were given` — eksik/fazla argüman (metotta `self` unutmak).

        **Çözüm:**
        1. Değerlerin türünü yazdır: `print(type(x), repr(x))`.
        2. Dönüştür: `str(n)`, `int(s)` ya da f-string `f"Yaş: {yas}"`.
        3. `None` geliyorsa değeri üreten fonksiyonun gerçekten `return` ettiğini kontrol et.
        4. Yerleşik adları değişken adı olarak kullanma.
        """,
    ),
    _card(
        "hata valueerror",
        "ValueError: invalid literal for int() with base 10: 'abc'",
        ("valueerror", "invalid literal for int", "could not convert string to float",
         "too many values to unpack", "not enough values to unpack"),
        r"""
        **Neden:** Tür doğru ama değer uygun değil. En sık: `int("abc")`, `int("3.5")`, boş girdi `int("")`, `float("3,5")` (Python ondalık ayırıcı olarak nokta bekler). Açma (unpack) sırasında eleman sayısı tutmazsa `too many values to unpack` / `not enough values to unpack` çıkar: `a, b = [1, 2, 3]`.

        **Çözüm:**
        1. Gelen değeri `repr()` ile yazdır; boş metin, virgül/nokta farkı gibi ayrıntıları gör.
        2. Girdiyi uygun biçime getir: `s.replace(",", ".")`, tam sayı yerine `float()` vb.
        3. Kullanıcı girdisini `try/except ValueError` ile sar ve yeniden iste.
        4. Açmada eleman sayısını eşitle ya da `ilk, *kalan = liste` kullan.

        **Örnek:**
        ```python
        try:
            yas = int(input("Yaş: "))
        except ValueError:
            print("Lütfen tam sayı gir.")
        ```
        """,
    ),
    _card(
        "hata keyerror",
        "KeyError: 'anahtar'",
        ("keyerror", "key error", "sozluk anahtar hatasi", "sozlukte olmayan anahtar"),
        r"""
        **Neden:** Sözlükte (`dict`) olmayan bir anahtar `d[anahtar]` ile okundu. Sık sebepler: yazım ya da büyük/küçük harf farkı (`"Ad"` ≠ `"ad"`); tür farkı (`1` ≠ `"1"` — JSON'dan gelen anahtarlar her zaman metindir); baştaki/sondaki boşluk; verinin beklenenden farklı yapıda olması; pandas'ta olmayan sütun adı.

        **Çözüm:**
        1. Mevcut anahtarları gör: `print(list(d.keys()))`.
        2. Varsayılanla oku: `d.get("ad", "")`.
        3. Önce kontrol et: `if "ad" in d:`.
        4. Sayaç/gruplama için `collections.defaultdict(int)` ya da `d.setdefault(k, [])` kullan.

        **Örnek:**
        ```python
        sayac = {}
        for kelime in ["a", "b", "a"]:
            sayac[kelime] = sayac.get(kelime, 0) + 1
        ```
        """,
    ),
    _card(
        "hata indexerror",
        "IndexError: list index out of range",
        ("indexerror", "list index out of range", "string index out of range", "tuple index out of range",
         "pop from empty list", "index out of range", "python index out of range"),
        r"""
        **Neden:** Liste, metin ya da demette sınır dışı bir indeks kullanıldı. n elemanlı dizide geçerli indeksler `0 … n-1` (negatifte `-1 … -n`). Tipik: `liste[len(liste)]`; `range(len(x) + 1)`; boş listede `liste[0]` ya da `pop()`; iki listeyi aynı indeksle gezerken birinin kısa olması; indeksle gezerken listeden eleman silmek.

        **Çözüm:**
        1. Hata anında `len(liste)` ve indeksi yazdır.
        2. Elemanları doğrudan gez: `for x in liste:`; indeks gerekiyorsa `enumerate(liste)`.
        3. İki listeyi birlikte gezmek için `zip(a, b)` kullan.
        4. Boş liste olasılığını kontrol et: `if liste:`.

        **Örnek:** `for i in range(len(a) + 1): print(a[i])` son turda patlar; doğrusu `for x in a: print(x)`.
        """,
    ),
    _card(
        "hata attributeerror",
        "AttributeError: 'NoneType' object has no attribute 'x'",
        ("attributeerror", "has no attribute", "nonetype object has no attribute", "attribute error"),
        r"""
        **Neden:** Nesnede olmayan bir özellik ya da metot kullanıldı.
        - `'NoneType' object has no attribute ...`: değişken beklenmedik biçimde `None` (fonksiyon `return` etmedi, `re.match` eşleşmedi, `liste.sort()` sonucu atandı).
        - `'list' object has no attribute 'push'`: başka dilin metot adı (Python'da `append`).
        - `module 'x' has no attribute 'y'`: kendi dosyana kütüphaneyle aynı adı vermişsin (`random.py`, `json.py`) ya da döngüsel import var.

        **Çözüm:**
        1. Gerçek türü gör: `print(type(nesne))`; `dir(nesne)` mevcut özellikleri listeler.
        2. `None` ise değeri üreten satıra dön: `return` var mı, eşleşme kontrol edildi mi?
        3. Modülü gölgeleyen dosyayı yeniden adlandır ve `__pycache__` klasörünü sil.

        **Örnek:**
        ```python
        import re
        m = re.match(r"\d+", "abc")
        print(m.group())   # AttributeError: 'NoneType' object has no attribute 'group'
        if m:
            print(m.group())
        ```
        """,
    ),
    _card(
        "hata indentationerror",
        "IndentationError: expected an indented block",
        ("indentationerror", "expected an indented block", "unexpected indent", "unindent does not match",
         "taberror", "inconsistent use of tabs and spaces", "girinti hatasi"),
        r"""
        **Neden:** Python'da girinti sözdiziminin parçasıdır. `if`, `for`, `def`, `class` satırı `:` ile bittikten sonra en az bir girintili satır gelmelidir (`expected an indented block`). Gereksiz girinti `unexpected indent`, hiçbir üst seviyeye uymayan geri girinti `unindent does not match any outer indentation level` verir. Sekme ile boşluk karışınca `TabError: inconsistent use of tabs and spaces in indentation` çıkar.

        **Çözüm:**
        1. Her seviye için **4 boşluk** kullan (PEP 8); editörde sekmeyi boşluğa çeviren ayarı aç.
        2. Editörde görünmeyen karakterleri göster, karışık sekmeleri düzelt.
        3. Gövdesi henüz boş olan blok için `pass` yaz.
        4. Hata satırının bir üstündeki `:` satırını da kontrol et.

        **Örnek:**
        ```python
        def selam():
            pass          # boş gövde için pass
        if True:
            print("ok")   # 4 boşluk
        ```
        """,
    ),
    _card(
        "hata modulenotfounderror",
        "ModuleNotFoundError: No module named 'x'",
        ("modulenotfounderror", "no module named", "module not found error", "python module not found"),
        r"""
        **Neden:** `import` edilen paket, **o an çalışan Python yorumlayıcısında** kurulu değil. Sık durumlar: paket hiç kurulmamış; `pip` başka bir Python'a kurmuş (birden çok sürüm, sanal ortam etkin değil, IDE farklı yorumlayıcı seçmiş); kurulum adı ile import adı farklı; kendi modülünü yanlış klasörden çalıştırıyorsun.

        **Çözüm:**
        1. Çalışan yorumlayıcıyı gör: `python -c "import sys; print(sys.executable)"`.
        2. Aynı yorumlayıcıyla kur: `python -m pip install paket` (Windows'ta `py -m pip install paket`).
        3. Sanal ortam kullanıyorsan önce etkinleştir; IDE'de aynı yorumlayıcıyı seç.
        4. Ad farklarına dikkat: `pillow` → `import PIL`, `opencv-python` → `cv2`, `scikit-learn` → `sklearn`, `beautifulsoup4` → `bs4`, `pyyaml` → `yaml`.
        5. Kendi modülün için programı proje kökünden çalıştır (`python -m paket.modul`) ve paket klasöründe `__init__.py` olduğundan emin ol.
        """,
    ),
    _card(
        "hata zerodivisionerror",
        "ZeroDivisionError: division by zero",
        ("zerodivisionerror", "division by zero", "sifira bolme hatasi", "integer division or modulo by zero",
         "float division by zero"),
        r"""
        **Neden:** `/`, `//` ya da `%` işleminde bölen 0 oldu. Çoğu zaman dolaylıdır: boş listenin ortalaması (`sum(x) / len(x)`), hiç artmayan bir sayaç, kullanıcıdan gelen 0. Eski Python sürümleri `//` için `integer division or modulo by zero`, `%` için `integer modulo by zero`, kayan noktada `float division by zero` yazar; Python 3.14'te hepsi `division by zero` oldu. (JavaScript'te hata yerine `Infinity` ya da `NaN` çıkar.)

        **Çözüm:**
        1. Bölmeden önce paydayı kontrol et: `if n == 0: ...`.
        2. Anlamlı bir varsayılan seç (0, `None` ya da kullanıcıya mesaj).
        3. Kullanıcı girdisinde `try/except ZeroDivisionError` kullan.

        **Örnek:**
        ```python
        def ortalama(x):
            return sum(x) / len(x) if x else 0.0
        ```
        """,
    ),
    _card(
        "hata recursionerror",
        "RecursionError: maximum recursion depth exceeded",
        ("recursionerror", "maximum recursion depth exceeded", "recursion depth", "ozyineleme derinligi"),
        r"""
        **Neden:** Bir fonksiyon kendini (doğrudan ya da dolaylı) çok derin çağırdı; CPython'un varsayılan sınırı yaklaşık 1000 çerçevedir (`sys.getrecursionlimit()`). Genelde temel durum (base case) eksiktir ya da hiç ulaşılmaz: `n - 1` yerine `n` ile çağırmak, negatif girdiler, iki fonksiyonun birbirini sonsuza dek çağırması, property ya da `__getattr__` içinde aynı özelliği yeniden okumak.

        **Çözüm:**
        1. Traceback'te tekrar eden satırı bul; argümanın her adımda temel duruma yaklaştığını doğrula.
        2. Temel durumu en başa koy ve tüm girdileri kapsa (`if n <= 1: return ...`).
        3. Gerçekten derin bir yapı varsa algoritmayı döngüye ya da açık bir yığına (liste) çevir.
        4. `sys.setrecursionlimit()` son çaredir; çok yükseltmek yorumlayıcıyı çökertebilir.

        **Örnek:**
        ```python
        def fakt(n):
            if n <= 1:          # temel durum
                return 1
            return n * fakt(n - 1)
        ```
        """,
    ),
    _card(
        "hata unicodedecodeerror",
        "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte",
        ("unicodedecodeerror", "unicodeencodeerror", "codec can t decode byte", "codec can t encode character",
         "invalid start byte", "invalid continuation byte"),
        r"""
        **Neden:** Baytlar, verilen ya da varsayılan kodlamayla çözülemedi. Sık durumlar: dosya UTF-8 değil (Türkçe Windows'ta çoğunlukla `cp1254`, eski dosyalarda `iso-8859-9`) ama UTF-8 okunuyor; `open()` kodlama verilmeden çağrıldığı için Windows'ta sistemin ANSI kod sayfası kullanılıyor (`'charmap' codec can't decode/encode ...`); resim, zip ya da Excel gibi ikili dosya metin olarak açılıyor.

        **Çözüm:**
        1. Kodlamayı **her zaman açıkça** ver: `open(yol, encoding="utf-8")`.
        2. UTF-8 değilse doğru kodlamayı dene: `encoding="cp1254"`; BOM'lu UTF-8 için `encoding="utf-8-sig"`.
        3. Bozuk baytları geçmek gerekiyorsa `errors="replace"` (veri kaybı olur, bilinçli kullan).
        4. İkili dosyaları `"rb"` kipinde aç.
        5. Windows'ta Python'u UTF-8 kipinde çalıştır: `PYTHONUTF8=1` ya da `python -X utf8`.

        **Örnek:** `pandas.read_csv("veri.csv", encoding="cp1254")`
        """,
    ),
    _card(
        "hata filenotfounderror",
        "FileNotFoundError: [Errno 2] No such file or directory: 'veri.txt'",
        ("filenotfounderror", "errno 2 no such file or directory", "file not found error",
         "python dosya bulunamadi"),
        r"""
        **Neden:** Açılmak istenen yol yok. En sık sebep **göreli yol**: `open("veri.txt")` betiğin klasörüne göre değil, **çalışma dizinine** (terminalin ya da IDE'nin bulunduğu yer, `os.getcwd()`) göre çözülür. Diğerleri: yazım hatası; gizli uzantı (`veri.txt.txt`); Windows yolunda kaçış karakteri (`"C:\new\veri.txt"` içindeki `\n` satır sonu olur); yazmak için açılan dosyanın klasörünün olmaması.

        **Çözüm:**
        1. Nereye bakıldığını gör: `print(os.getcwd(), os.path.abspath(yol))`.
        2. Dosyayı betiğe göre bul: `Path(__file__).parent / "veri.txt"` (`from pathlib import Path`).
        3. Windows yollarında ham metin `r"C:\new\veri.txt"` ya da `/` kullan.
        4. Yazmadan önce klasörü oluştur: `Path("cikti").mkdir(parents=True, exist_ok=True)`.
        """,
    ),
    _card(
        "hata syntaxerror python",
        "SyntaxError: invalid syntax",
        ("syntaxerror invalid syntax", "invalid syntax", "was never closed", "missing parentheses in call to print",
         "unterminated string literal", "python syntaxerror"),
        r"""
        **Neden:** Kod Python dilbilgisine uymuyor, bu yüzden hiç çalışmaz. Sık sebepler: `if`/`for`/`def` sonunda `:` unutmak; kapanmamış parantez ya da tırnak (hata çoğu zaman **sonraki** satırda görünür); karşılaştırmada `==` yerine `=`; Python 2 tarzı `print "x"`; anahtar kelimeyi (`class`, `lambda`, `import`) değişken adı yapmak; başka dilden kalma `&&`, `||` ya da blok için `{ }`.

        **Çözüm:**
        1. İşaretlenen satıra **ve bir üstüne** bak; `^` işaretinin hemen öncesini incele.
        2. Python 3.10+ mesajları yol gösterir: `'(' was never closed`, `Maybe you meant '==' or ':=' instead of '='?`, `Missing parentheses in call to 'print'`.
        3. Parantez ve tırnakları eşleştir (editörün eşleştirme vurgusunu kullan).
        4. `&&`/`||` yerine `and`/`or` yaz.

        **Örnek:** `if x = 5:` → `if x == 5:`
        """,
    ),
    _card(
        "hata importerror circular",
        "ImportError: cannot import name 'X' from partially initialized module 'Y'",
        ("importerror", "cannot import name", "partially initialized module", "circular import",
         "dongusel import"),
        r"""
        **Neden:** `from modul import X` çalıştı ama `X` o modülde bulunamadı. Sık sebepler:
        - **Döngüsel import:** `a.py` `b`'yi, `b.py` de `a`'yı import ediyor; biri yarım yüklenmişken diğeri ondan ad istiyor (`most likely due to a circular import`).
        - Kendi dosyan bir kütüphaneyle aynı adda (`random.py`, `requests.py`) ve onu gölgeliyor.
        - Ad yanlış yazılmış ya da kurulu sürümde o ad yok/kaldırılmış.

        **Çözüm:**
        1. Mesajdaki dosya yolunu oku: modül beklediğin yerden mi yükleniyor?
        2. Gölgeleyen dosyayı yeniden adlandır ve `__pycache__` klasörünü sil.
        3. Döngüyü kır: ortak kodu üçüncü bir modüle taşı ya da importu kullanıldığı fonksiyonun içine al; `import modul` + `modul.X` biçimi de çoğu döngüyü çözer.
        4. Kurulu sürümü kontrol et: `python -m pip show paket`.
        """,
    ),
    _card(
        "hata unboundlocalerror",
        "UnboundLocalError: cannot access local variable 'x' where it is not associated with a value",
        ("unboundlocalerror", "referenced before assignment", "cannot access local variable",
         "not associated with a value"),
        r"""
        **Neden:** Fonksiyonun içinde bir ada **atama** yapılınca Python o adı fonksiyonun tamamında yerel sayar. Atamadan önce okunursa (ör. global sayacı `sayac += 1` ile artırmak) bu hata çıkar. Python 3.11 öncesinde mesaj `local variable 'x' referenced before assignment` idi. Yalnızca bir `if` dalında atanan değişkeni sonradan okumak da aynı hatayı verir.

        **Çözüm:**
        1. Değeri parametre olarak al ve `return` ile döndür (en temiz yol).
        2. Modül düzeyindeki değişkeni gerçekten değiştireceksen `global sayac`; iç içe fonksiyonda `nonlocal`.
        3. Koşullu atamalarda değişkene önce varsayılan değer ver.

        **Örnek:**
        ```python
        sayac = 0
        def artir():
            global sayac
            sayac += 1
        ```
        """,
    ),
    _card(
        "hata dict changed size",
        "RuntimeError: dictionary changed size during iteration",
        ("dictionary changed size during iteration", "set changed size during iteration",
         "changed size during iteration"),
        r"""
        **Neden:** Bir sözlük (ya da küme) üzerinde `for` ile dolaşırken eleman eklendi veya silindi; yineleyici boyut değişimini fark edip durur. Listelerde hata çıkmaz ama elemanlar sessizce atlanır — bu daha sinsidir.

        **Çözüm:**
        1. Anahtarların kopyası üzerinde dolaş: `for k in list(d):`.
        2. Ya da yeni bir sözlük kur: `d = {k: v for k, v in d.items() if v is not None}`.
        3. Silinecekleri önce topla, döngü bitince sil.
        4. Listeler için de aynı kural: `liste = [x for x in liste if kosul(x)]`.

        **Örnek:**
        ```python
        for k in list(d):
            if d[k] == 0:
                del d[k]
        ```
        """,
    ),
    _card(
        "hata jsondecodeerror",
        "json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)",
        ("jsondecodeerror", "expecting value line 1 column 1", "expecting value", "json decode error",
         "expecting property name enclosed in double quotes"),
        r"""
        **Neden:** Çözülmeye çalışılan metin geçerli JSON değil. `line 1 column 1 (char 0)` çoğu zaman metnin **boş** olduğunu ya da hiç JSON olmadığını gösterir: API bir HTML hata sayfası döndürmüş (404/500), yanıt boş gelmiş (204), yanlış dosya okunmuş. `Expecting property name enclosed in double quotes` ise tek tırnak ya da sonda kalan virgül demektir: JSON yalnızca çift tırnak kabul eder ve Python sözlüğünün `str()` çıktısı JSON değildir.

        **Çözüm:**
        1. Çözmeden önce ham yanıtı yazdır: `print(r.status_code, r.headers.get("Content-Type"), r.text[:200])`.
        2. Durum kodunu kontrol et: `r.raise_for_status()`.
        3. JSON üretirken elle metin birleştirme, `json.dumps()` kullan.
        4. Dosyada BOM varsa `encoding="utf-8-sig"` ile aç.
        """,
    ),
    # ============================================== JavaScript / TypeScript
    _card(
        "hata js undefined okuma",
        "TypeError: Cannot read properties of undefined (reading 'x')",
        ("cannot read properties of undefined", "cannot read property", "properties of undefined",
         "can t access property", "undefined hatasi"),
        r"""
        **Neden:** `undefined` olan bir değerin özelliğine erişildi (`a.b.c` zincirinde aradaki halka yok). Mesajdaki `(reading 'x')` okunmak istenen özelliği, noktanın **solundaki** ifade ise `undefined` olanı gösterir. Tipik: veri henüz yüklenmeden (fetch/async) kullanılıyor; API yanıtının yapısı farklı; dizinin dışındaki eleman (`arr[10].ad`); fonksiyon `return` etmeyi unuttu; özellik adı yanlış. Eski sürümlerde `Cannot read property 'x' of undefined`, Firefox'ta `can't access property "x", a is undefined` yazar.

        **Çözüm:**
        1. Hata satırında noktanın solundaki ifadeyi `console.log` ile yazdır.
        2. Veriyi kullanmadan önce yüklendiğinden emin ol (`await`; React'te başlangıç durumunu `[]` yap).
        3. İsteğe bağlı zincir ve varsayılan: `kullanici?.adres?.sehir ?? "bilinmiyor"`.
        4. API yanıtının gerçek şeklini tarayıcının Network sekmesinde kontrol et.

        **Örnek:** `const [liste, setListe] = useState([]);` — ilk render'da `undefined.map` yerine boş dizide `map` çalışır.
        """,
    ),
    _card(
        "hata js null dom",
        "TypeError: Cannot read properties of null (reading 'addEventListener')",
        ("cannot read properties of null", "cannot set properties of null", "properties of null",
         "getelementbyid null", "queryselector null"),
        r"""
        **Neden:** Değer `null`; tarayıcıda bu neredeyse her zaman `document.getElementById(...)` ya da `querySelector(...)` öğeyi **bulamadı** demektir. Sebepler: betik HTML öğesi oluşmadan önce çalışıyor (`<head>` içinde `defer`siz `<script>`); id ya da seçici yanlış (`#`/`.` farkı, büyük/küçük harf); öğe sayfaya daha sonra JavaScript ile ekleniyor. Yazarken aynı sorun `Cannot set properties of null (setting 'innerHTML')` olarak görünür.

        **Çözüm:**
        1. `<script src="app.js" defer></script>` kullan ya da betiği `</body>` öncesine taşı.
        2. Ya da kodu `document.addEventListener("DOMContentLoaded", () => { ... })` içine al.
        3. Seçiciyi kontrol et: `getElementById("btn")` (diyez yok), `querySelector("#btn")` (diyez var).
        4. Öğe her sayfada yoksa önce kontrol et: `if (btn) btn.addEventListener(...)`.

        **Örnek:** `document.querySelector("#gonder")?.addEventListener("click", gonder);`
        """,
    ),
    _card(
        "hata js not a function",
        "TypeError: x is not a function",
        ("is not a function", "map is not a function", "foreach is not a function", "is not a constructor"),
        r"""
        **Neden:** Fonksiyon olmayan bir değer `()` ile çağrıldı. Sık sebepler: metot adı yanlış (`getElementByID`); değer beklenen türde değil (`data.map` ama `data` dizi değil, nesne ya da metin); `getElementsByClassName` sonucu (`HTMLCollection`) üzerinde `forEach`; import karışıklığı (varsayılan/adlandırılmış dışa aktarım); aynı adlı değişkenin fonksiyonu gölgelemesi; bağlamını (`this`) kaybetmiş geri çağırma. Sınıf olmayan bir şeyi `new` ile çağırmak da `is not a constructor` verir.

        **Çözüm:**
        1. Değerin ne olduğunu gör: `console.log(typeof x, x)`.
        2. Dizi bekliyorsan doğrula: `Array.isArray(data)`; koleksiyonu çevir: `Array.from(koleksiyon)`.
        3. Import biçimini dışa aktarımla eşleştir: `export default f` → `import f from "..."`, `export function f` → `import { f } from "..."`.
        4. Metot adının yazımını belgeyle karşılaştır.

        **Örnek:** `Array.from(document.getElementsByClassName("kart")).forEach(k => k.remove());`
        """,
    ),
    _card(
        "hata js not defined",
        "ReferenceError: x is not defined",
        ("referenceerror", "uncaught referenceerror", "is not defined", "require is not defined",
         "before initialization"),
        r"""
        **Neden:** Kapsamda bildirilmemiş bir ad kullanıldı. Sık sebepler: yazım hatası; `let`/`const` ile blok içinde tanımlanan değişkene blok dışından erişmek; kütüphanenin `<script>` etiketi kendi kodundan **sonra** yükleniyor (`$ is not defined`); tarayıcıda ya da ES modülünde `require` kullanmak (`require is not defined`). Benzeri `Cannot access 'x' before initialization`: `let`/`const` değişkenini tanımından önce kullanmak (geçici ölü bölge, TDZ).

        **Çözüm:**
        1. Adın yazımını ve tanımlandığı kapsamı kontrol et.
        2. Kütüphane betiklerini kendi betiğinden önce yükle.
        3. Tarayıcıda `require` yerine `import` ve `<script type="module">` kullan.
        4. ES modülünde `__dirname` yoksa: `path.dirname(fileURLToPath(import.meta.url))`.
        5. Değişkeni kullanmadan önce tanımla.

        **Örnek:** `console.log(toplam); let toplam = 0;` → TDZ hatası; tanımı yukarı al.
        """,
    ),
    _card(
        "hata js unexpected token",
        "SyntaxError: Unexpected token '}'",
        ("unexpected token", "unexpected end of input", "unexpected identifier", "missing after argument list"),
        r"""
        **Neden:** JavaScript ayrıştırıcısı beklemediği bir karakterle karşılaştı; kod hiç çalışmaz. Sık sebepler: eksik ya da fazla parantez/süslü parantez; nesne ve dizi öğeleri arasında unutulmuş virgül (`Unexpected identifier`); kapanmamış metin; TypeScript ya da JSX sözdizimini (tipler, `<div>`) derlemeden çalıştırmak; eski ortamda yeni sözdizimi. `Unexpected end of input` bir bloğun dosya sonuna kadar kapanmadığını gösterir.

        **Çözüm:**
        1. Belirtilen satır ve sütuna bak; asıl hata çoğu zaman **hemen öncesindedir**.
        2. Biçimlendiriciyi (Prettier) çalıştır; biçim bozuluyorsa hata oradadır.
        3. `.ts`/`.jsx` dosyalarını tsc, Babel ya da Vite gibi bir araçtan geçir.
        4. Hata `JSON.parse` sırasında çıkıyorsa gelen veri JSON değildir (bkz. "is not valid JSON" kartı).

        **Örnek:** `const o = { a: 1 b: 2 };` → `const o = { a: 1, b: 2 };`
        """,
    ),
    _card(
        "hata js json html",
        "SyntaxError: Unexpected token '<', \"<!DOCTYPE \"... is not valid JSON",
        ("is not valid json", "doctype is not valid json", "in json at position", "json at position 0",
         "unexpected end of json input", "json parse unexpected token"),
        r"""
        **Neden:** `JSON.parse` ya da `response.json()` JSON yerine başka bir şey aldı. Baştaki `<` neredeyse her zaman bir **HTML sayfasıdır**: yanlış URL yüzünden 404 sayfası, sunucunun 500 hata sayfası, oturum düşünce gelen giriş sayfası ya da SPA sunucusunun her yola `index.html` döndürmesi. `Unexpected end of JSON input` yanıtın boş olduğunu gösterir (ör. 204). Eski V8 sürümleri aynı hatayı `Unexpected token < in JSON at position 0` diye yazar.

        **Çözüm:**
        1. Tarayıcının Network sekmesinde isteğin URL'sini, durum kodunu ve ham yanıtını incele.
        2. Ayrıştırmadan önce durumu kontrol et:
        ```js
        const res = await fetch(url);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const veri = await res.json();
        ```
        3. URL'yi düzelt (baştaki `/`, `/api` öneki, geliştirme sunucusunun proxy ayarı).
        4. Sunucunun `Content-Type: application/json` döndürdüğünü doğrula.
        """,
    ),
    _card(
        "hata cors",
        "Access to fetch at '...' from origin '...' has been blocked by CORS policy",
        ("blocked by cors policy", "cors policy", "cors hatasi", "cors error", "access control allow origin"),
        r"""
        **Neden:** Tarayıcı, sayfanın kökeninden (protokol + alan adı + port) farklı bir kökene yapılan isteğin yanıtını, sunucu izin vermediği için koda vermiyor. İstek çoğu zaman sunucuya ulaşır; engelleyen **tarayıcıdır**. Sık durumlar: API `Access-Control-Allow-Origin` başlığı göndermiyor; JSON gövdesi ya da `Authorization` başlığı yüzünden yapılan ön kontrol (`OPTIONS` preflight) isteğine sunucu cevap vermiyor; çerezli istekte (`credentials: "include"`) `*` kullanılıyor. `localhost:3000` ile `localhost:5173` farklı kökendir.

        **Çözüm:**
        1. Düzeltme **sunucuda** yapılır: izin verilen kökeni döndür (`Access-Control-Allow-Origin: http://localhost:5173`); Express'te `cors` ara katmanı, FastAPI'de `CORSMiddleware`.
        2. Preflight için `OPTIONS` isteğine 2xx dön, `Access-Control-Allow-Methods` ve `Access-Control-Allow-Headers` ekle.
        3. Çerez gerekiyorsa `Access-Control-Allow-Credentials: true` ve `*` yerine tam köken.
        4. Geliştirmede alternatif: Vite/webpack geliştirme sunucusunun proxy'si ile aynı kökenden iste.
        5. `mode: "no-cors"` çözüm değildir; yanıtı okunamaz (opaque) yapar.
        """,
    ),
    _card(
        "hata promise rejection",
        "Uncaught (in promise) / UnhandledPromiseRejection",
        ("unhandled promise rejection", "unhandledpromiserejection", "uncaught in promise", "unhandledrejection",
         "promise rejection"),
        r"""
        **Neden:** Reddedilen (hata fırlatan) bir Promise'i yakalayan yok. Tarayıcı konsola `Uncaught (in promise)` yazar; Node.js 15'ten beri işlenmeyen reddetme **süreci sonlandırır**. Sık sebepler: `try/catch` olmadan `await`; `.then()` zincirinde `.catch()` unutmak; `await` edilmeden çağrılan async fonksiyon; Promise'i `return` etmeyi unutmak (hata çağırana ulaşmaz).

        **Çözüm:**
        1. `await` içeren kodu anlamlı bir yerde `try { ... } catch (e) { ... }` ile sar.
        2. Zincir kullanıyorsan sona `.catch(err => ...)` ekle.
        3. Fonksiyondan Promise'i döndür (`return fetch(...)`); "ateşle ve unut" çağrılara bile `.catch` koy.
        4. Son savunma hattı (kayıt için): Node'da `process.on("unhandledRejection", ...)`, tarayıcıda `window.addEventListener("unhandledrejection", ...)`.

        **Örnek:**
        ```js
        async function yukle() {
          try { const r = await fetch("/api"); return await r.json(); }
          catch (e) { console.error("Yükleme başarısız:", e); return null; }
        }
        ```
        """,
    ),
    _card(
        "hata js import module",
        "SyntaxError: Cannot use import statement outside a module",
        ("cannot use import statement outside a module", "import statement outside a module", "outside a module",
         "require of es module"),
        r"""
        **Neden:** `import`/`export` (ES modülü) sözdizimi, modül olarak yüklenmeyen bir dosyada kullanıldı. Node.js `.js` dosyalarını, `package.json` içinde `"type": "module"` yoksa CommonJS sayar; tarayıcı da `type="module"` olmayan `<script>` etiketini klasik betik olarak çalıştırır. Ters yön: eski Node sürümlerinde yalnızca ESM olan bir paketi `require()` ile yüklemek `require() of ES Module ... not supported` (ERR_REQUIRE_ESM) verir.

        **Çözüm:**
        1. Node: `package.json` içine `"type": "module"` ekle ya da dosya uzantısını `.mjs` yap.
        2. CommonJS'te kalacaksan `const x = require("x")` kullan.
        3. Tarayıcı: `<script type="module" src="app.js"></script>`.
        4. ESM paketi CommonJS'ten yüklemek için dinamik import: `const m = await import("paket")`.
        5. Jest, ts-node gibi araçlarda modül/dönüştürme (transform) ayarını kontrol et.
        """,
    ),
    _card(
        "hata node cannot find module",
        "Error: Cannot find module 'x'",
        ("cannot find module", "error can t resolve", "ts2307", "node cannot find module"),
        r"""
        **Neden:** Node.js ya da paketleyici (webpack, Vite) istenen modülü çözemedi. Paket adıysa: `npm install` yapılmamış, `node_modules` silinmiş, paket başka klasöre kurulmuş ya da adı yanlış. Göreli yolsa (`./utils`): yol yanlış, ES modüllerinde uzantı eksik (`./utils.js` yazmak gerekir) ya da büyük/küçük harf farkı (Windows'ta çalışıp Linux'ta patlar). Kendi giriş dosyan bulunamıyorsa `node`'u yanlış klasörde çalıştırıyorsun. Webpack aynı durumu `Module not found: Error: Can't resolve 'x'` diye yazar.

        **Çözüm:**
        1. Proje kökünde (`package.json`'ın olduğu yer) `npm install` çalıştır.
        2. Paket `package.json` bağımlılıklarında yoksa ekle: `npm install paket`.
        3. Göreli yolları, uzantıları ve dosya adlarının harf büyüklüğünü kontrol et.
        4. Kurulum bozulduysa `node_modules` klasörünü silip `npm install` ile yeniden kur.
        5. TypeScript'teki `TS2307` için çoğu zaman tip paketi gerekir: `npm i -D @types/paket`.
        """,
    ),
    _card(
        "hata stack overflow",
        "RangeError: Maximum call stack size exceeded (stack overflow)",
        ("maximum call stack size exceeded", "call stack size", "stack overflow hatasi", "stack overflow error",
         "yigin tasmasi", "too much recursion", "stackoverflowexception"),
        r"""
        **Neden:** Çağrı yığını (call stack) doldu; neredeyse her zaman sonsuz ya da çok derin özyinelemedir. Sık sebepler: temel durumu olmayan özyineleme; birbirini çağıran iki fonksiyon; kendini çağıran getter/setter (`set ad(v) { this.ad = v; }`); karşılıklı referanslı nesnelerde `toString`/`equals`; bir olay işleyicisinin aynı olayı yeniden tetiklemesi. Firefox aynı hatayı `too much recursion` diye yazar; C#'ta `StackOverflowException` yakalanamaz ve süreci kapatır.

        **Çözüm:**
        1. Yığın izinde tekrar eden fonksiyon adlarını bul — döngü oradadır.
        2. Özyinelemeye temel durum ekle ve her çağrının ona yaklaştığını doğrula.
        3. Setter'da ayrı bir alan kullan: `set ad(v) { this._ad = v; }`.
        4. Gerçekten derin veri için özyinelemeyi döngüye ya da açık bir yığına çevir.
        """,
    ),
    _card(
        "hata react too many renders",
        "Too many re-renders. React limits the number of renders to prevent an infinite loop.",
        ("too many re renders", "maximum update depth exceeded", "react limits the number of renders",
         "react sonsuz render"),
        r"""
        **Neden:** Bileşen her render'da state güncelliyor, güncelleme yeni bir render tetikliyor → sonsuz döngü. Tipik: olay işleyicisine fonksiyon yerine çağrının sonucunu vermek (`onClick={setSayac(sayac + 1)}`); render gövdesinde doğrudan `setState`; bağımlılık dizisi olmayan ya da her render'da yeniden oluşan bir nesneye bağlı `useEffect` içinde state güncellemek (`Maximum update depth exceeded`).

        **Çözüm:**
        1. İşleyiciye fonksiyon ver: `onClick={() => setSayac(sayac + 1)}`.
        2. Render sırasında `setState` çağırma; türetilebilen değeri doğrudan hesapla.
        3. `useEffect` bağımlılıklarını doğru yaz; nesne/dizi bağımlılıklarını `useMemo` ile sabitle.
        4. Effect içinde değer zaten aynıysa güncelleme yapma: `if (yeni !== eski) setX(yeni)`.
        """,
    ),
    _card(
        "hata ts2339",
        "TS2339: Property 'x' does not exist on type 'Y'",
        ("ts2339", "error ts2339", "does not exist on type"),
        r"""
        **Neden:** TypeScript, değerin tipinde o özelliği göremiyor (çalışma zamanında var olsa bile). Sık sebepler: tip tanımında alan eksik ya da yanlış yazılmış; değer `object`, `{}` ya da birleşik tip (`A | B`) ve özellik yalnızca birinde var; `document.getElementById` sonucu `HTMLElement` ama `value` gibi `HTMLInputElement` özelliği isteniyor; `JSON.parse` sonucu yanlış tiplenmiş.

        **Çözüm:**
        1. Arayüze alanı ekle: `interface Kullanici { ad: string; yas?: number }`.
        2. Birleşik tiplerde daralt: `if ("yas" in k)` ya da ayırt edici alan (`k.tur === "admin"`).
        3. DOM öğesini doğru tiple: `document.querySelector<HTMLInputElement>("#ad")`.
        4. `as any` ile susturma; hatayı gizler, çözmez.
        """,
    ),
    _card(
        "hata ts2322",
        "TS2322: Type 'X' is not assignable to type 'Y'",
        ("ts2322", "ts2345", "is not assignable to type", "not assignable to parameter of type"),
        r"""
        **Neden:** Bir değer uyumsuz tipte bir değişkene, alana ya da parametreye (TS2345) veriliyor. Sık sebepler: `string | undefined` değeri `string` beklenen yere vermek (strict mod); sayı yerine metin (`input.value` her zaman `string`); nesnede eksik zorunlu alan ya da fazla alan; literal tipin genişlemesi (`let yon = "sol"` → `string`, ama `"sol" | "sag"` bekleniyor).

        **Çözüm:**
        1. Mesajın alt satırlarını oku; TypeScript hangi alanın uyuşmadığını tam olarak söyler.
        2. `undefined` olasılığını ele al: `deger ?? ""` ya da `if (!deger) return;`.
        3. Dönüştür: `Number(input.value)`.
        4. Literal tipi koru: `const yon = "sol"` ya da `as const`.
        5. Tip yanlışsa tipi düzelt; `as` ile zorlamak hatayı çalışma zamanına taşır.
        """,
    ),
    _card(
        "hata kotlin lateinit",
        "UninitializedPropertyAccessException: lateinit property x has not been initialized",
        ("lateinit property", "has not been initialized", "uninitializedpropertyaccessexception", "kotlin lateinit"),
        r"""
        **Neden:** `lateinit var` ile bildirilen özellik, ilk değer atanmadan okundu. Android'de sık görülür: `onCreate`/`onViewCreated` içinde atanacak alanın daha önce (init bloğunda ya da yaşam döngüsü bittikten sonra) kullanılması; bağımlılık enjeksiyonu (Hilt/Dagger) gerçekleşmeden erişim.

        **Çözüm:**
        1. Atamanın ilk okumadan önce çalıştığını yaşam döngüsü sırasına göre doğrula.
        2. Gerekirse kontrol et: `if (::adapter.isInitialized) { ... }`.
        3. Değer gerçekten olmayabiliyorsa `lateinit` yerine nullable tip kullan: `var adapter: Adapter? = null` ve `adapter?.let { ... }`.
        4. Hesaplanabilen değerler için `val x by lazy { ... }` kullan.
        """,
    ),
    # ================================================================ Java
    _card(
        "hata nullpointerexception",
        "java.lang.NullPointerException",
        ("nullpointerexception", "java lang nullpointerexception", "null pointer exception", "cannot invoke",
         "npe hatasi"),
        r"""
        **Neden:** `null` olan bir referans üzerinde metot çağrıldı, alana erişildi ya da `null` bir `Integer` otomatik olarak `int`'e çevrildi (unboxing). Sık sebepler: ilklenmemiş alan; `null` döndüren metot (`Map.get`, `findById`); dizi oluşturulmuş ama elemanları `null`; Spring'de enjekte edilmemiş bean. Java 15+ mesajı sorunlu ifadeyi söyler: `Cannot invoke "String.length()" because "ad" is null` (yerel değişken adlarını görmek için `javac -g` ile derle; yoksa `<local1>` gibi adlar görünür).

        **Çözüm:**
        1. Yığın izinin ilk satırındaki dosya:satıra git; `because "..." is null` kısmı hangi değerin boş olduğunu gösterir.
        2. Değerin nerede atanması gerektiğini bul ve ilkle (`List<String> l = new ArrayList<>();`).
        3. Sınırlarda kontrol et: `Objects.requireNonNull(x, "x boş olamaz")` ya da `if (x != null)`.
        4. Olmayabilecek değerler için `Optional` döndür; sabitle karşılaştırırken `"evet".equals(cevap)` yaz.
        """,
    ),
    _card(
        "hata array index out of bounds",
        "java.lang.ArrayIndexOutOfBoundsException: Index 5 out of bounds for length 5",
        ("arrayindexoutofboundsexception", "java lang arrayindexoutofboundsexception", "indexoutofboundsexception",
         "stringindexoutofboundsexception", "out of bounds for length", "indexoutofrangeexception",
         "index was outside the bounds of the array", "argumentoutofrangeexception"),
        r"""
        **Neden:** Dizinin ya da listenin geçerli aralığı (`0 … length-1`) dışında bir indeks kullanıldı. Tipik: döngüde `i <= dizi.length`; boş listede `get(0)`; `charAt` ile metnin sonunu aşmak (`StringIndexOutOfBoundsException`); iki diziyi aynı indeksle gezerken uzunlukların farklı olması. C#'taki karşılığı `IndexOutOfRangeException: Index was outside the bounds of the array.` (List için `ArgumentOutOfRangeException`).

        **Çözüm:**
        1. Mesajdaki indeks ve uzunluğu oku: `Index 5 out of bounds for length 5` → son geçerli indeks 4.
        2. Döngü koşulunu `i < dizi.length` (C#'ta `i < dizi.Length`) yap.
        3. Mümkünse indekssiz gez: `for (int x : dizi)` / `foreach (var x in dizi)`.
        4. Boş koleksiyonu önce kontrol et: `if (!liste.isEmpty())`.

        **Örnek:** `for (int i = 0; i <= a.length; i++)` → `i < a.length`
        """,
    ),
    _card(
        "hata classnotfoundexception",
        "java.lang.ClassNotFoundException / NoClassDefFoundError",
        ("classnotfoundexception", "java lang classnotfoundexception", "noclassdeffounderror",
         "could not find or load main class", "class not found exception"),
        r"""
        **Neden:** JVM, sınıfı çalışma zamanında classpath'te bulamadı.
        - `ClassNotFoundException`: sınıf adıyla yükleniyor (`Class.forName`, JDBC sürücüsü `com.mysql.cj.jdbc.Driver`, eklenti) ve ilgili JAR classpath'te yok.
        - `NoClassDefFoundError`: derlemede vardı, çalışırken yok (bağımlılık paketlenmemiş, sürüm çakışması) ya da sınıfın statik ilklemesi daha önce hata verdi.
        - `Could not find or load main class Main`: yanlış klasörden çalıştırma, paket adı eksik ya da `-cp` yanlış.

        **Çözüm:**
        1. Tam sınıf adını (paket dahil) kontrol et; `package com.ornek;` varsa paket kökünden `java com.ornek.Main` ile çalıştır.
        2. Bağımlılığı Maven/Gradle'a ekle ve kapsamının çalışma zamanını içerdiğini doğrula (`provided`/`test` değil).
        3. Tek JAR dağıtıyorsan bağımlılıkları içeren bir "fat jar" üret (Maven Shade, Gradle Shadow) ya da `-cp "lib/*"` ver.
        4. `NoClassDefFoundError` için yığın izinde daha önceki `ExceptionInInitializerError`'ı ara.
        """,
    ),
    _card(
        "hata cannot find symbol",
        "error: cannot find symbol",
        ("cannot find symbol", "symbol variable", "symbol method", "symbol class"),
        r"""
        **Neden:** `javac`, kullandığın adı (değişken, metot, sınıf) bulamadı. Altındaki `symbol:` satırı neyin aranıp bulunamadığını, `location:` satırı nerede arandığını söyler. Sık sebepler: yazım ya da büyük/küçük harf (`string` yerine `String`, `system.out`); eksik `import` (`Scanner`, `List`, `ArrayList`); değişken başka bir blokta tanımlı (kapsam dışı); metot yanlış argüman tipleriyle çağrılıyor; bağımlılık classpath'te yok.

        **Çözüm:**
        1. `symbol:` satırındaki adı tanımıyla karakter karakter karşılaştır.
        2. Gerekli importu ekle: `import java.util.Scanner;` ya da `import java.util.*;`.
        3. Değişkeni kullanıldığı kapsamda (ör. döngünün dışında) tanımla.
        4. Metot için parametre sayısını ve tiplerini kontrol et.
        5. Maven/Gradle projesinde bağımlılığı ekleyip projeyi yeniden derle.

        **Örnek:** `Scanner sc = new Scanner(System.in);` → dosyanın başına `import java.util.Scanner;`
        """,
    ),
    _card(
        "hata concurrentmodification",
        "java.util.ConcurrentModificationException",
        ("concurrentmodificationexception", "java util concurrentmodificationexception",
         "concurrent modification exception", "concurrent modification", "foreach icinde remove"),
        r"""
        **Neden:** Bir koleksiyon üzerinde yineleyiciyle (iterator) — örneğin for-each döngüsüyle — dolaşırken koleksiyon doğrudan değiştirildi (`list.remove`, `list.add`, `map.put`). Adına rağmen çoğu zaman **tek iş parçacığında** olur. Bu denetim "en iyi çaba" (best-effort) niteliğindedir; bazı durumlarda istisna atılmaz ve eleman sessizce atlanır.

        **Çözüm:**
        1. Silmek için yineleyicinin kendi metodunu kullan:
        ```java
        Iterator<String> it = liste.iterator();
        while (it.hasNext()) if (it.next().isEmpty()) it.remove();
        ```
        2. Daha kısası: `liste.removeIf(String::isEmpty);`
        3. Ekleme gerekiyorsa yenileri ayrı listede topla, döngüden sonra `addAll` yap.
        4. Gerçekten çok iş parçacıklı erişim varsa `ConcurrentHashMap` / `CopyOnWriteArrayList` ya da kilit kullan.
        """,
    ),
    _card(
        "hata outofmemoryerror",
        "java.lang.OutOfMemoryError: Java heap space",
        ("outofmemoryerror", "java lang outofmemoryerror", "java heap space", "gc overhead limit exceeded",
         "out of memory error", "metaspace"),
        r"""
        **Neden:** JVM'in heap alanı doldu ve çöp toplayıcı yer açamadı. İki ana sebep: (1) gerçekten büyük veri — dosyanın tamamını belleğe okumak, sınırsız sorgu sonucu; (2) **bellek sızıntısı** — sürekli büyüyen statik `List`/`Map`, sınırsız önbellek, kapatılmayan kaynaklar, kaldırılmayan dinleyiciler. `GC overhead limit exceeded` zamanın neredeyse tamamının GC'ye gittiğini, `Metaspace` ise sınıf meta verisinin dolduğunu (çok sayıda dinamik sınıf, sık yeniden yükleme) gösterir.

        **Çözüm:**
        1. Önce sebebi bul; gerekirse sınırı artır: `java -Xmx2g -jar app.jar`.
        2. Döküm al: `-XX:+HeapDumpOnOutOfMemoryError`; `.hprof` dosyasını Eclipse MAT ya da VisualVM ile açıp en çok yer tutan nesneleri bul.
        3. Büyük verileri akış (stream) halinde ya da sayfalı işle.
        4. Önbellekleri sınırla, kaynakları `try-with-resources` ile kapat.
        """,
    ),
    _card(
        "hata stackoverflowerror",
        "java.lang.StackOverflowError",
        ("stackoverflowerror", "java lang stackoverflowerror", "java stack overflow"),
        r"""
        **Neden:** İş parçacığının çağrı yığını doldu; neredeyse her zaman sonsuz ya da çok derin özyinelemedir. Java'ya özgü klasikler: temel durumu eksik özyineleme; birbirini çağıran `toString()`/`equals()`/`hashCode()` (iki yönlü ilişkili JPA varlıkları, Lombok `@Data`); kendini çağıran getter; döngüsel referanslı nesneyi Jackson ile JSON'a çevirmek.

        **Çözüm:**
        1. Yığın izinde tekrar eden satır grubunu bul (aynı birkaç metot binlerce kez görünür).
        2. Özyinelemeye temel durum ekle ya da döngüye çevir.
        3. Döngüsel ilişkilerde karşı tarafı `toString`/`hashCode`'dan çıkar (Lombok `@ToString.Exclude`, `@EqualsAndHashCode.Exclude`); JSON için `@JsonManagedReference`/`@JsonBackReference` ya da `@JsonIgnore`.
        4. Meşru derin özyineleme için yığın boyutu büyütülebilir: `java -Xss4m ...` (geçici çözüm).
        """,
    ),
    _card(
        "hata numberformatexception",
        "java.lang.NumberFormatException: For input string: \"abc\"",
        ("numberformatexception", "java lang numberformatexception", "number format exception", "for input string",
         "parseint hatasi"),
        r"""
        **Neden:** `Integer.parseInt`, `Long.parseLong`, `Double.parseDouble` gibi bir dönüştürücü sayı olmayan metin aldı. Tipik: harf içeren girdi; boş metin (`For input string: ""`); baştaki/sondaki boşluk (`" 42"` — `parseInt` boşluğu kırpmaz); `parseInt("3.5")`; `int` sınırını aşan değer (`"3000000000"`); Türkçe ondalık virgülü (`"3,5"`).

        **Çözüm:**
        1. Mesajdaki tırnak içindeki metne bak; görünmeyen boşlukları `"[" + s + "]"` ile yazdır.
        2. Girdiyi temizle: `s.trim()`, ondalıkta `s.replace(',', '.')`.
        3. Doğru türü seç: büyük sayılar için `Long.parseLong` ya da `BigInteger`.
        4. Kullanıcı girdisini `try { ... } catch (NumberFormatException e) { ... }` ile yakala; `Scanner` ile okurken önce `hasNextInt()` ile sına.
        """,
    ),
    _card(
        "hata classcastexception",
        "java.lang.ClassCastException: class X cannot be cast to class Y",
        ("classcastexception", "java lang classcastexception", "class cast exception", "cannot be cast to"),
        r"""
        **Neden:** Nesne, gerçek türüyle uyumsuz bir türe zorla dönüştürüldü: `(Integer) nesne` ama nesne aslında `String`. Sık sebepler: ham (raw) tipli koleksiyonlar ve `Object` döndüren API'ler; JSON'dan okunan nesnenin beklenen sınıf yerine `LinkedHashMap` olarak gelmesi (Jackson'da generic tip bilgisi kaybolunca); farklı sınıf yükleyicilerden gelen aynı adlı sınıflar.

        **Çözüm:**
        1. Dönüştürmeden önce sına: `if (o instanceof Integer i) { ... }` (Java 16+ desen eşleme).
        2. Generic tipleri kullan (`List<String>`), ham tiplerden kaçın; derleyicinin "unchecked" uyarılarını ciddiye al.
        3. Metinden sayıya geçiş dönüştürme değil ayrıştırmadır: `Integer.parseInt(s)`.
        4. Jackson'da generic listeler için `new TypeReference<List<Kullanici>>() {}` kullan.
        """,
    ),
    _card(
        "hata unsupportedclassversion",
        "UnsupportedClassVersionError: has been compiled by a more recent version of the Java Runtime",
        ("unsupportedclassversionerror", "java lang unsupportedclassversionerror", "more recent version of the java runtime",
         "class file version", "unsupported class file major version"),
        r"""
        **Neden:** Sınıf dosyası, onu çalıştıran JVM'den **daha yeni** bir Java sürümüyle derlenmiş. Mesajdaki sayılar sınıf dosyası sürümleridir: 52 = Java 8, 55 = Java 11, 61 = Java 17, 65 = Java 21. Örnek: `class file version 61.0 ... only recognizes class file versions up to 52.0` → Java 17 ile derlenmiş, Java 8 ile çalıştırılıyor. Sık sebep: PATH'teki `java` ile IDE'nin ya da derleme aracının kullandığı JDK farklı.

        **Çözüm:**
        1. Sürümleri karşılaştır: `java -version` ve `javac -version`.
        2. Çalıştırma ortamını yükselt ya da `JAVA_HOME` ve PATH'i doğru JDK'ya çevir.
        3. Eski JVM'i hedeflemek zorundaysan `javac --release 8` ile derle (Maven: `maven.compiler.release` özelliği).
        4. Gradle/Maven'ın hangi JDK ile çalıştığını kontrol et (IDE ayarı, `org.gradle.java.home`).
        """,
    ),
    # ================================================================ C / C++
    _card(
        "hata segmentation fault",
        "Segmentation fault (core dumped)",
        ("segmentation fault", "segfault", "sigsegv", "core dumped", "access violation reading location",
         "0xc0000005"),
        r"""
        **Neden:** Program, erişim izni olmayan bir bellek adresine okuma/yazma yaptı ve işletim sistemi onu durdurdu (Windows'ta `Access violation`, çıkış kodu `0xC0000005`). Sık sebepler: `NULL` işaretçiyi kullanmak; dizi sınırı dışına yazmak; serbest bırakılmış belleği kullanmak; ilklenmemiş işaretçi; çok derin özyineleme (yığın taşması); metin değişmezini değiştirmek (`char *s = "abc"; s[0] = 'x';`); `scanf("%d", x)` — `&x` unutmak.

        **Çözüm:**
        1. Hata ayıklama bilgisi ve denetleyicilerle derle: `gcc -g -O0 -fsanitize=address,undefined main.c`; AddressSanitizer hatalı satırı söyler.
        2. Ya da `gdb ./a.out` → `run` → çökünce `bt` (backtrace).
        3. Linux'ta `valgrind ./a.out` geçersiz okuma/yazmaları listeler.
        4. İşaretçileri ilkle, kullanmadan önce `NULL` kontrolü yap; değiştirilecek metni dizi olarak tanımla: `char s[] = "abc";`.
        """,
    ),
    _card(
        "hata undefined reference",
        "undefined reference to `foo'",
        ("undefined reference to", "undefined reference", "ld returned 1 exit status", "undefined reference to vtable"),
        r"""
        **Neden:** Derleme geçti ama **bağlama (link)** aşamasında bir fonksiyonun ya da değişkenin tanımı bulunamadı: bildirim (prototip, başlık dosyası) var, gövde bağlanan dosyalarda yok. Sık sebepler: ikinci `.c/.cpp` dosyasını derleme komutuna eklememek; kütüphaneyi bağlamamak (`-lm`, `-lpthread`) ya da `-l` bayrağını kaynak dosyalardan **önce** yazmak; C kodunu C++'tan `extern "C"` olmadan çağırmak; şablon (template) gövdesini `.cpp` dosyasına koymak. `undefined reference to vtable` ise bildirilmiş ama tanımlanmamış bir sanal fonksiyon demektir.

        **Çözüm:**
        1. Tanımın hangi dosyada olduğunu bul ve o dosyayı da derle: `g++ main.cpp util.cpp -o app`.
        2. Kütüphaneleri sona yaz: `gcc main.c -o app -lm`.
        3. C başlığını C++'ta kullanırken `#include` satırını `extern "C" { ... }` bloğuna al.
        4. Şablon gövdelerini başlık dosyasına taşı.
        5. CMake'te kaynağı `add_executable`'a, kütüphaneyi `target_link_libraries`'e ekle.
        """,
    ),
    _card(
        "hata lnk2019",
        "error LNK2019: unresolved external symbol",
        ("lnk2019", "lnk1120", "unresolved external symbol", "unresolved externals"),
        r"""
        **Neden:** MSVC bağlayıcısının (linker) "undefined reference" karşılığı: bir sembol bildirilmiş ve kullanılmış ama tanımı hiçbir `.obj`/`.lib` içinde yok; ardından genelde `LNK1120: 1 unresolved externals` gelir. Sık sebepler: `.cpp` dosyası projeye eklenmemiş; kütüphanenin `.lib` dosyası bağlayıcıya verilmemiş; x86/x64 uyuşmazlığı; C/C++ ad süsleme farkı (`extern "C"`); proje türü yanlış — Windows alt sistemi seçili ama kodda `main` var (`unresolved external symbol WinMain`).

        **Çözüm:**
        1. Mesajdaki sembol adını oku; `?foo@@YAXXZ` gibi süslenmiş adlar C++ sembolüdür.
        2. Tanımı içeren `.cpp` dosyasını projeye ekle.
        3. Kütüphaneyi bağla: *Linker → Input → Additional Dependencies* (`xyz.lib`) ve *Linker → General → Additional Library Directories*; ya da kodda `#pragma comment(lib, "xyz.lib")`.
        4. Platformu (x64/Win32) kütüphaneyle eşleştir.
        5. Konsol programıysa *Linker → System → SubSystem* = `Console (/SUBSYSTEM:CONSOLE)`.
        """,
    ),
    _card(
        "hata buffer overflow",
        "*** stack smashing detected ***: terminated (buffer overflow)",
        ("buffer overflow", "stack smashing detected", "tampon tasmasi", "heap buffer overflow",
         "stack buffer overflow"),
        r"""
        **Neden:** Bir tampona (diziye) kapasitesinden fazla veri yazıldı ve komşu bellek bozuldu; güvenlik açıklarının klasik kaynağıdır. Derleyicinin yığın koruyucusu (stack protector) bunu `*** stack smashing detected ***` ile durdurur; AddressSanitizer `stack-buffer-overflow` / `heap-buffer-overflow` raporlar. Sık sebepler: `gets`, `strcpy`, `strcat`, `sprintf` gibi uzunluk denetimsiz fonksiyonlar; `char ad[10]` içine 10 karakter + `'\0'` yazmak; döngüde `<=`; genişliksiz `scanf("%s", ...)`.

        **Çözüm:**
        1. Uzunluk alan sürümleri kullan: `fgets(buf, sizeof buf, stdin)`, `snprintf(buf, sizeof buf, ...)`, `scanf("%9s", ad)`.
        2. Sonlandırıcı `'\0'` için her zaman bir bayt ayır.
        3. C++'ta `std::string`, `std::vector` ve sınır denetimli `.at()` tercih et.
        4. Testte `-fsanitize=address` ile derle; hatayı yazıldığı anda yakalar.

        **Örnek:** `char ad[8]; gets(ad);` → `fgets(ad, sizeof ad, stdin);` (`gets` C11'de dilden kaldırıldı)
        """,
    ),
    _card(
        "hata expected semicolon",
        "error: expected ';' before ...",
        ("expected before", "expected after expression", "expected after class definition", "expected semicolon",
         "missing semicolon", "noktali virgul hatasi"),
        r"""
        **Neden:** Derleyici bir ifadenin sonunda `;` bekledi. Hata çoğu zaman bildirilen satırda değil, **bir önceki satırdadır**: önceki ifadenin sonunda `;` unutulmuştur. C/C++'ta sınıf/struct tanımından sonra `};` unutmak (`expected ';' after class definition`), başlık dosyasında eksik `;` (hata başka dosyada görünür) ve tanımsız bir tip/makro adı da aynı mesajı üretir. Java'da `';' expected`, C#'ta `CS1002` olarak görünür.

        **Çözüm:**
        1. İşaretlenen satırın **üstündeki** satırın sonuna bak.
        2. `class`/`struct`/`enum` gövdesinin `};` ile bittiğini kontrol et.
        3. Hata bir `#include` satırından hemen sonra çıkıyorsa o başlık dosyasının sonunu incele.
        4. Yalnızca ilk hatayı düzeltip yeniden derle; sonrakiler çoğu zaman onun yan etkisidir.

        **Örnek:**
        ```cpp
        struct Nokta { int x, y; }   // burada ';' eksik
        int main() { return 0; }
        ```
        """,
    ),
    _card(
        "hata double free",
        "free(): double free detected in tcache 2 / heap-use-after-free",
        ("double free", "double free detected", "double free or corruption", "use after free",
         "heap use after free", "free invalid pointer"),
        r"""
        **Neden:** Aynı bellek bloğu iki kez `free`/`delete` edildi (double free) ya da serbest bırakıldıktan sonra kullanıldı (use-after-free). glibc `free(): double free detected in tcache 2` ya da `double free or corruption` ile süreci durdurur; bazen hiçbir şey olmaz ve program çok sonra alakasız bir yerde çöker. Sık sebepler: sahipliği belirsiz işaretçiler; ham işaretçi tutan C++ sınıfını kopyalamak (iki nesnenin yıkıcısı aynı belleği siler); `new[]` ile ayrılanı `delete` ile silmek; yerel değişkenin adresini döndürmek.

        **Çözüm:**
        1. `-fsanitize=address -g` ile derle; ASan hem serbest bırakıldığı hem yeniden kullanıldığı satırı gösterir.
        2. C'de `free(p); p = NULL;` — `free(NULL)` güvenlidir, ikinci serbest bırakma zararsızlaşır.
        3. C++'ta ham `new`/`delete` yerine `std::unique_ptr` ve `std::vector` kullan (RAII).
        4. Ham kaynak tutan sınıfta kopyalamayı yasakla ya da kopya kurucu, atama ve yıkıcıyı birlikte yaz (üç kuralı).
        """,
    ),
    _card(
        "hata cpp uncaught exception",
        "terminate called after throwing an instance of 'std::out_of_range'",
        ("terminate called after throwing an instance of", "terminate called after throwing", "std out of range",
         "c++ yakalanmamis istisna"),
        r"""
        **Neden:** C++'ta bir istisna fırlatıldı ve hiçbir `catch` yakalamadı; çalışma zamanı `std::terminate` çağırıp programı sonlandırdı (genelde ardından `Aborted (core dumped)`). Alttaki `what():` satırı asıl sebebi söyler. Sık türler: `std::out_of_range` — `vector::at()` ya da `string::substr` sınır dışı, veya `std::stoi` sonucu `int`'e sığmıyor; `std::invalid_argument` — `std::stoi("abc")`; `std::bad_alloc` — bellek ayrılamadı (çoğu zaman hatalı, dev bir boyut).

        **Çözüm:**
        1. `what():` satırını oku; `__n (which is 5) >= this->size() (which is 3)` gibi değerler indeksi ve boyutu verir.
        2. İndeksi kullanmadan önce boyutla karşılaştır: `if (i < v.size())`.
        3. Dönüştürmeleri yakala: `try { n = std::stoi(s); } catch (const std::exception& e) { ... }`.
        4. gdb'de `catch throw` ile istisnanın fırlatıldığı anı yakala, `bt` ile çağrı zincirini gör.
        """,
    ),
    _card(
        "hata dll not found",
        "The code execution cannot proceed because MSVCP140.dll was not found",
        ("msvcp140 dll", "vcruntime140 dll", "dll was not found", "the code execution cannot proceed",
         "dll bulunamadi", "0xc000007b"),
        r"""
        **Neden:** Program bir DLL'e ihtiyaç duyuyor ama Windows onu ne program klasöründe ne de sistem yolunda bulabiliyor. `MSVCP140.dll`, `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll` gibi dosyalar **Microsoft Visual C++ Redistributable** paketinin parçasıdır. `0xc000007b` ("uygulama düzgün başlatılamadı") çoğu zaman 32/64-bit karışıklığına işaret eder: 64-bit program 32-bit DLL yüklemeye çalışıyordur ya da tersi.

        **Çözüm:**
        1. Microsoft'un resmî sitesinden güncel Visual C++ Redistributable paketini (2015 ve sonrası için ortak v14 paketi) kur; hem x64 hem x86 sürümünü kurmak zarar vermez.
        2. DLL'leri rastgele "DLL indirme" sitelerinden indirme: güvenlik riski ve yanlış sürüm demektir.
        3. Program senin ise gerekli DLL'leri exe'nin yanına koy ya da statik bağla (MSVC `/MT`; MinGW `-static-libgcc -static-libstdc++`).
        4. Hangi DLL'in eksik olduğunu Dependencies aracıyla (Dependency Walker'ın modern karşılığı) bul.
        """,
    ),
    # ================================================================ C#
    _card(
        "hata nullreferenceexception",
        "System.NullReferenceException: Object reference not set to an instance of an object.",
        ("nullreferenceexception", "object reference not set to an instance of an object", "object reference not set",
         "null reference exception"),
        r"""
        **Neden:** `null` olan bir referansın üyesine erişildi (`x.Ad`, `x.Metot()`, `liste[0]` ama `liste` null). Sık sebepler: oluşturulmamış alan ya da koleksiyon (`private List<int> sayilar;` ama `new` yok — alanların varsayılan değeri `null`'dır); `FirstOrDefault()`, `Find()` ya da `as` dönüşümü sonucunun `null` olması; ASP.NET'te view'a model gönderilmediği için boş `Model`; abonesi olmayan olayı doğrudan çağırmak. (Unity'deysen Unity kartına da bak.)

        **Çözüm:**
        1. Hata ayıklayıcıda istisna fırlatıldığı anda dur (Exception Settings → "Break when thrown"); satırdaki hangi ifadenin `null` olduğunu Locals/Watch'ta gör.
        2. Nesneyi ilkle: `public List<int> Sayilar { get; } = new();`
        3. `null`'u açıkça ele al: `x?.Ad ?? "yok"`, `if (k is null) return;`
        4. Nullable referans tiplerini aç (`<Nullable>enable</Nullable>`); derleyici olası null erişimlerini uyarı olarak gösterir.
        5. Olayları güvenli çağır: `Degisti?.Invoke(this, EventArgs.Empty);`
        """,
    ),
    _card(
        "hata cs0103",
        "error CS0103: The name 'x' does not exist in the current context",
        ("cs0103", "error cs0103", "does not exist in the current context"),
        r"""
        **Neden:** C# derleyicisi kullanılan adı o kapsamda göremiyor. Sık sebepler: yazım ya da büyük/küçük harf (`console` ≠ `Console`); değişken bir blok (`if`, `for`, `try`) içinde tanımlanmış ama dışında kullanılıyor; eksik `using` yönergesi ya da statik üyeyi sınıf adı olmadan çağırmak; Unity/WinForms'ta kontrolün adı değiştirilmiş ama kodda eskisi kullanılıyor.

        **Çözüm:**
        1. Adın tanımını bul (F12 / Go to Definition) ve kapsamını kontrol et.
        2. Değişkeni kullanılacağı en dış blokta bildir: `int sonuc = 0; try { sonuc = Hesapla(); } catch { }`
        3. Eksik `using` satırını ekle; Visual Studio'da Ctrl + . hızlı düzeltmesi önerir.
        4. Bulunamayan şey bir tür adıysa hata farklıdır: `CS0246` (eksik using ya da paket referansı).

        **Örnek:** `if (a) { int x = 5; } Console.WriteLine(x);` → `x` bloğun dışında görünmez.
        """,
    ),
    _card(
        "hata cs1002",
        "error CS1002: ; expected",
        ("cs1002", "error cs1002", "cs1513", "cs1026"),
        r"""
        **Neden:** C# derleyicisi bir ifadenin sonunda `;` bekledi. Genelde işaretlenen konumdan hemen önceki ifadede `;` unutulmuştur; bazen de daha önce kapanmamış bir parantez ya da tırnak yüzünden derleyici yanlış yerde şaşırır. Yakın akrabaları: `CS1513: } expected` (kapanmayan blok) ve `CS1026: ) expected` (kapanmayan parantez).

        **Çözüm:**
        1. Hata listesindeki **ilk** hataya çift tıkla ve o satırın sonuna bak.
        2. Önceki satırlarda parantez, tırnak ve süslü parantez dengesini kontrol et.
        3. Başka dilden kalma sözdizimi olmadığından emin ol (`print x`, `x := 5`).
        4. Düzelttikten sonra yeniden derle; zincirleme hatalar genelde birlikte kaybolur.

        **Örnek:** `int x = 5` → `int x = 5;`
        """,
    ),
    _card(
        "hata cs0246",
        "error CS0246: The type or namespace name 'X' could not be found",
        ("cs0246", "type or namespace name", "are you missing a using directive", "assembly reference"),
        r"""
        **Neden:** Derleyici bir tür adını (sınıf, arayüz, ad alanı) çözemedi; mesajın sonu `are you missing a using directive or an assembly reference?` diye sorar. Sık sebepler: eksik `using` (`List<T>` için `System.Collections.Generic`); NuGet paketi kurulmamış ya da geri yüklenmemiş; başka bir projeye referans eklenmemiş; hedef çatı (target framework) uyumsuz; tür adında yazım hatası; Unity'de betiğin farklı bir assembly definition ya da `Editor` klasöründe olması.

        **Çözüm:**
        1. Visual Studio'da Ctrl + . ile önerilen `using` satırını ekle.
        2. Paketi kur ve geri yükle: `dotnet add package PaketAdi`, ardından `dotnet restore`.
        3. Proje referansı ekle: `dotnet add reference ../Kutuphane/Kutuphane.csproj`.
        4. Paketin ve projenin hedef çatısını (`net8.0` vb.) uyumlu yap.
        """,
    ),
    _card(
        "hata invalidcastexception",
        "System.InvalidCastException: Unable to cast object of type 'X' to type 'Y'.",
        ("invalidcastexception", "invalid cast exception", "unable to cast object of type",
         "specified cast is not valid"),
        r"""
        **Neden:** Bir nesne, gerçek türüyle uyumsuz bir türe `(T)` ile zorla dönüştürüldü. Sık sebepler: `object` içinde `string` varken `(int)o`; **kutulama (boxing) tuzağı** — kutulanmış değer yalnızca kendi tam türüne açılabilir: `object o = 5L; int i = (int)o;` → `Specified cast is not valid.`; veritabanından gelen değerin beklenenden farklı tipte olması (`long`, `decimal`, `DBNull.Value`); arayüzü uygulamayan bir sınıfa dönüştürme.

        **Çözüm:**
        1. Dönüştürmeden önce sına: `if (o is int sayi) { ... }` (desen eşleme).
        2. Başarısızlıkta `null` kabul ediliyorsa `as` kullan: `var k = o as Kullanici;` ve ardından null kontrolü.
        3. Sayısal dönüşümde `Convert.ToInt32(o)`; metinden sayıya `int.TryParse(s, out var n)`.
        4. Veritabanı değerlerinde önce `DBNull.Value` kontrolü yap.
        """,
    ),
    # ================================================================ Rust
    _card(
        "hata rust e0382",
        "error[E0382]: borrow of moved value: `s`",
        ("e0382", "use of moved value", "borrow of moved value", "value moved here", "value borrowed here after move"),
        r"""
        **Neden:** Rust'ta her değerin tek bir sahibi vardır. `String`, `Vec` gibi `Copy` olmayan bir değer başka bir değişkene atandığında, fonksiyona değer olarak verildiğinde ya da `for x in v` ile tüketildiğinde sahiplik **taşınır** (move); eski ad artık kullanılamaz.

        **Çözüm:**
        1. Sahipliği vermek yerine ödünç ver: `fn uzunluk(s: &String) -> usize` ve çağrıda `uzunluk(&s)`.
        2. Gerçekten iki bağımsız kopya gerekiyorsa `s.clone()`.
        3. Döngüde tüketmemek için `for x in &v` (ya da `v.iter()`).
        4. Küçük, sade veri türleri için `#[derive(Clone, Copy)]`.
        5. Ya da değeri fonksiyondan geri döndürerek sahipliği iade et.

        **Örnek:**
        ```rust
        let s = String::from("merhaba");
        let t = s;            // sahiplik t'ye geçti
        println!("{}", s);    // E0382: borrow of moved value: `s`
        ```
        """,
    ),
    _card(
        "hata rust borrow",
        "error[E0499] / error[E0502]: cannot borrow `v` as mutable",
        ("e0499", "e0502", "e0596", "cannot borrow", "more than once at a time", "also borrowed as immutable",
         "also borrowed as mutable", "borrow checker"),
        r"""
        **Neden:** Ödünç alma kuralı çiğnendi: aynı anda **ya tek bir `&mut`** ya da **istediğin kadar `&`** olabilir, ikisi birlikte olamaz. E0499: aynı değere iki değiştirilebilir ödünç. E0502: değiştirilemez ödünç yaşarken değiştirme (ya da tersi) — örneğin bir elemana referans tutarken vektöre `push` yapmak (push belleği yeniden ayırıp referansı geçersiz kılabilir). E0596 ise `mut` olmadan bildirilmiş değişkeni değiştirmeye çalışmaktır (`let mut` unutulmuş).

        **Çözüm:**
        1. Ödüncün ömrünü kısalt: referansın son kullanımı bitince yeni ödünç al (NLL sayesinde son kullanım yeterlidir).
        2. Referans yerine değeri kopyala: `let ilk = v[0];` (Copy türlerde).
        3. Referans yerine indeks sakla.
        4. Dilimi ikiye böl: `let (a, b) = v.split_at_mut(orta);`
        5. Paylaşılan değişebilir durum için `RefCell` (tek iş parçacığı) ya da `Mutex` (çok iş parçacığı).

        **Örnek:** `let ilk = &v[0]; v.push(4); println!("{}", ilk);` → E0502; `push`'u `println!`'den sonraya al.
        """,
    ),
    _card(
        "hata rust e0308",
        "error[E0308]: mismatched types",
        ("e0308", "error e0308", "mismatched types", "rust tip uyusmazligi"),
        r"""
        **Neden:** Derleyici bir yerde belli bir tür beklerken başka bir tür buldu; Rust örtük dönüşüm yapmaz. Sık durumlar: `String` beklenen yere `&str` (`"metin"`) vermek; tam sayı türlerini karıştırmak (`i32` ile `usize`); fonksiyonun son ifadesine `;` koymak — ifade `()` döndürür (`expected i32, found ()`); `Option<T>`/`Result<T, E>` yerine çıplak `T` kullanmak ya da tersi; `if`/`match` kollarının farklı türler döndürmesi.

        **Çözüm:**
        1. Mesajdaki `expected ...` ve `found ...` kısımlarını karşılaştır.
        2. Metin: `"a".to_string()` ya da `String::from("a")`; ters yönde `&s` / `s.as_str()`.
        3. Sayılar: `x as usize` ya da denetimli dönüşüm için `usize::try_from(x)`.
        4. Dönüş değeri olacak son ifadedeki `;`'yi kaldır: `fn f() -> i32 { 5 }`.
        5. `Option`/`Result` içindeki değeri `?`, `match` ya da `unwrap_or` ile çıkar.

        Go'da `invalid operation: ... (mismatched types int and float64)` görürsen kural aynıdır: `float64(x)` ile açıkça dönüştür.
        """,
    ),
    _card(
        "hata rust e0277",
        "error[E0277]: `T` doesn't implement `std::fmt::Display`",
        ("e0277", "the trait bound", "doesn t implement", "cannot be formatted with the default formatter"),
        r"""
        **Neden:** Bir tür, kullanıldığı yerde gereken trait'i uygulamıyor (`the trait bound ... is not satisfied`). Sık durumlar: kendi struct'ını `{}` ile yazdırmak (`Display` yok) ya da `{:?}` ile yazdırmak (`Debug` yok); `HashMap` anahtarında `Hash + Eq` eksik; generic fonksiyonda sınır (bound) yazılmamış (`T` toplanıyor ama `T: Add` yok); `?` operatörünü `Result`/`Option` döndürmeyen bir fonksiyonda (ör. sade `main`) kullanmak.

        **Çözüm:**
        1. Hata ayıklama çıktısı için `#[derive(Debug)]` ekle ve `{:?}` kullan.
        2. Kullanıcıya yönelik çıktı için `impl std::fmt::Display for Tur` yaz.
        3. Anahtar ya da karşılaştırma için `#[derive(PartialEq, Eq, Hash, Clone)]`.
        4. Generic sınır ekle: `fn topla<T: std::ops::Add<Output = T>>(a: T, b: T) -> T`.
        5. `?` için imzayı değiştir: `fn main() -> Result<(), Box<dyn std::error::Error>>`.
        """,
    ),
    _card(
        "hata rust e0106",
        "error[E0106]: missing lifetime specifier",
        ("e0106", "missing lifetime specifier", "expected named lifetime parameter", "lifetime hatasi"),
        r"""
        **Neden:** Fonksiyon bir referans döndürüyor ama derleyici bu referansın hangi girdiden ödünç alındığını çıkaramıyor (ömür çıkarım kuralları yetmiyor) ya da struct içinde ömür parametresi olmayan bir referans alanı var. Örnek: iki `&str` alıp birini döndüren `fn en_uzun(x: &str, y: &str) -> &str`.

        **Çözüm:**
        1. Ömrü açıkça bağla: `fn en_uzun<'a>(x: &'a str, y: &'a str) -> &'a str`.
        2. Struct'ta: `struct Parca<'a> { metin: &'a str }`.
        3. Referans gerekmiyorsa sahipli tür döndür (`String`, `Vec<T>`); çoğu zaman en basit çözüm budur.
        4. Fonksiyon içinde oluşturulan bir değere referans döndürülemez; değerin kendisini döndür.
        5. `'static` eklemek genelde yanlış çözümdür; yalnızca programın sonuna kadar yaşayan veriler (metin değişmezleri gibi) içindir.
        """,
    ),
    _card(
        "hata rust unwrap none",
        "thread 'main' panicked: called `Option::unwrap()` on a `None` value",
        ("called option unwrap on a none value", "called result unwrap on an err value", "unwrap on a none value",
         "thread main panicked", "rust panic unwrap"),
        r"""
        **Neden:** `unwrap()` ya da `expect()`, `None` veya `Err` içeren bir değeri açmaya çalıştı ve program panikledi. Sık kaynaklar: olmayan dosya (`File::open(yol).unwrap()`); ayrıştırılamayan girdi (`"abc".parse::<i32>().unwrap()`); sözlükte olmayan anahtar (`map.get(k).unwrap()`); boş yineleyici (`iter().max().unwrap()`).

        **Çözüm:**
        1. `RUST_BACKTRACE=1 cargo run` ile panik konumunu ve çağrı zincirini gör.
        2. Hatayı yukarı ilet: fonksiyon `Result` döndürsün ve `?` kullan.
        3. Varsayılan değer ver: `unwrap_or(0)`, `unwrap_or_default()`, `unwrap_or_else(|| ...)`.
        4. Durumları açıkça ele al: `match` ya da `if let Some(x) = ...`.
        5. Gerçekten imkânsız olması gerekiyorsa `expect("neden imkânsız olduğu")` ile anlamlı mesaj ver.
        """,
    ),
    # ================================================================ Go
    _card(
        "hata go nil pointer",
        "panic: runtime error: invalid memory address or nil pointer dereference",
        ("nil pointer dereference", "invalid memory address or nil pointer dereference", "invalid memory address",
         "go nil pointer", "signal sigsegv segmentation violation"),
        r"""
        **Neden:** `nil` bir işaretçinin alanına ya da metoduna erişildi (ardından `[signal SIGSEGV: segmentation violation ...]` gelir). Sık sebepler: `err != nil` iken dönen değeri kullanmak (`http.Get` hatasında `resp` nil'dir); `var p *Kisi` bildirilip `&Kisi{}` ile oluşturulmaması; struct içindeki işaretçi alanının ilklenmemesi; `nil` arayüz ya da fonksiyon değişkenini çağırmak.

        **Çözüm:**
        1. Panik çıktısındaki ilk kendi dosya:satırına git.
        2. Her çağrıdan sonra **önce** hatayı kontrol et:
        ```go
        resp, err := http.Get(url)
        if err != nil {
            return err
        }
        defer resp.Body.Close()
        ```
        3. İşaretçileri kurucu fonksiyonla oluştur: `func YeniKisi() *Kisi { return &Kisi{} }`.
        4. `nil` olabilecek değerleri kullanmadan önce sına: `if p == nil { ... }`.
        """,
    ),
    _card(
        "hata go index out of range",
        "panic: runtime error: index out of range [5] with length 5",
        ("runtime error index out of range", "slice bounds out of range", "go index out of range",
         "golang index out of range"),
        r"""
        **Neden:** Dilim (slice), dizi ya da metinde geçerli aralık `0 … len-1` dışında bir indeks kullanıldı; Go sınır denetimi yapar ve panikler. Mesaj indeksi ve uzunluğu verir: `[5] with length 5` → son geçerli indeks 4. `slice bounds out of range [:7] with capacity 5` ise dilimleme ifadesinin sınırı aştığını gösterir. Sık sebepler: `i <= len(s)`; boş dilimde `s[0]`; argüman verilmeden `os.Args[1]`; `strings.Split` sonucunda beklenen sayıda parça olmaması.

        **Çözüm:**
        1. İndekslemeden önce uzunluğu kontrol et: `if len(os.Args) < 2 { ... }`.
        2. Döngüde `i < len(s)` ya da daha iyisi `for i, v := range s`.
        3. Ayrıştırmada parça sayısını doğrula: `parca := strings.Split(x, ":"); if len(parca) != 2 { ... }`.
        """,
    ),
    _card(
        "hata go declared not used",
        "declared and not used: x",
        ("declared and not used", "declared but not used", "imported and not used", "go unused variable"),
        r"""
        **Neden:** Go, kullanılmayan yerel değişkenleri ve import edilip kullanılmayan paketleri uyarı değil **derleme hatası** sayar (`"fmt" imported and not used`). Eski Go sürümlerinde mesaj `x declared but not used` biçimindeydi. Sık sebepler: hata ayıklarken yoruma alınan kod; `:=` ile yanlışlıkla yeni (gölgeleyen) değişken oluşturmak; `range` döngüsünde kullanılmayan değişken.

        **Çözüm:**
        1. Değişkeni gerçekten kullan ya da sil.
        2. Değeri bilerek yok saymak için boş tanımlayıcı: `_, err := f()`; geçici olarak `_ = x`.
        3. Importları otomatik düzenle: `goimports -w .` (çoğu editör kaydederken yapar).
        4. Gölgelemeye dikkat: iç blokta `x, err := ...` yerine önceden bildirilmiş değişkenlere `=` ile ata.
        5. Paketi yalnızca yan etkisi için içe aktaracaksan: `import _ "paket"`.
        """,
    ),
    _card(
        "hata go nil map",
        "panic: assignment to entry in nil map",
        ("assignment to entry in nil map", "entry in nil map", "nil map", "go nil map"),
        r"""
        **Neden:** `var m map[string]int` ile bildirilen map'in sıfır değeri `nil`'dir: okumak sorunsuzdur (sıfır değer döner) ama **yazmak panik** üretir. Struct içindeki map alanları da ilklenmediyse `nil` kalır.

        **Çözüm:**
        1. Map'i kullanmadan önce oluştur: `m := make(map[string]int)` ya da `m := map[string]int{}`.
        2. Struct alanları için kurucu yaz: `func YeniDepo() *Depo { return &Depo{veri: make(map[string]int)} }`.
        3. Tembel ilkleme: `if d.veri == nil { d.veri = make(map[string]int) }`.
        4. Map'ler eşzamanlı yazmaya karşı güvenli değildir; goroutine'ler arasında `sync.Mutex` ya da `sync.Map` kullan (aksi halde `fatal error: concurrent map writes`).

        **Örnek:**
        ```go
        var sayac map[string]int      // nil
        sayac = make(map[string]int)  // artık yazılabilir
        sayac["a"]++
        ```
        """,
    ),
    _card(
        "hata go deadlock",
        "fatal error: all goroutines are asleep - deadlock!",
        ("all goroutines are asleep", "fatal error all goroutines are asleep", "goroutines are asleep deadlock",
         "go deadlock"),
        r"""
        **Neden:** Tüm goroutine'ler bloklandı ve hiçbiri ilerleyemiyor; Go çalışma zamanı bunu fark edip programı durdurur. Sık sebepler: tamponsuz kanala (`make(chan int)`) aynı goroutine içinde gönderip alıcı olmaması; kanal hiç `close` edilmediği için `for v := range ch` döngüsünün bitmemesi; `sync.WaitGroup`'ta bir `Done` çağrısının eksik kalması (`Wait` sonsuza dek bekler); aynı `Mutex`'i iki kez kilitlemek. Başka goroutine'ler hâlâ çalışıyorsa (ör. bir HTTP sunucusu) bu tespit yapılmaz, program sessizce takılır.

        **Çözüm:**
        1. Gönderme ve almayı farklı goroutine'lerde yap ya da tamponlu kanal kullan: `make(chan int, n)`.
        2. Üretici bitince kanalı kapat: `defer close(ch)`; alıcı `range` ile okusun.
        3. `wg.Add(1)`'i goroutine'i başlatmadan **önce** çağır, goroutine içinde `defer wg.Done()`.
        4. Kilidi her yolda aç: `mu.Lock(); defer mu.Unlock()`.

        **Örnek:** `ch := make(chan int); ch <- 1` (alıcı yok) → deadlock.
        """,
    ),
    # ================================================================ PHP
    _card(
        "hata php undefined variable",
        "Warning: Undefined variable $x",
        ("undefined variable", "undefined array key", "undefined index", "php undefined"),
        r"""
        **Neden:** PHP'de tanımlanmamış bir değişken ya da dizide olmayan bir anahtar okundu. PHP 8'de `Warning: Undefined variable $x` ve `Warning: Undefined array key "ad"`; PHP 7'de `Notice: Undefined variable: x` ve `Notice: Undefined index: ad` olarak görünür. Sık sebepler: form gönderilmeden `$_POST['ad']` okumak; yazım hatası; değişkeni yalnızca bir `if` dalında tanımlamak; fonksiyon içinden dışarıdaki değişkene erişmeye çalışmak (PHP fonksiyonları, süper global değişkenler dışında dış kapsamı görmez).

        **Çözüm:**
        1. Varsayılanla oku: `$ad = $_POST['ad'] ?? '';` (null birleştirme, PHP 7+).
        2. Varlığı kontrol et: `isset($dizi['ad'])`, `array_key_exists('ad', $dizi)`.
        3. Değişkeni kullanmadan önce ilkle: `$toplam = 0;`
        4. Değeri fonksiyona parametre olarak geç (`global $x;` mümkün ama parametre daha temizdir).
        5. Form işlemeyi `if ($_SERVER['REQUEST_METHOD'] === 'POST')` içine al.
        """,
    ),
    _card(
        "hata php undefined function",
        "Fatal error: Uncaught Error: Call to undefined function foo()",
        ("call to undefined function", "call to undefined method", "uncaught error call to undefined",
         "php undefined function"),
        r"""
        **Neden:** PHP çağrılan fonksiyonu bulamadı. Sık sebepler: yazım hatası; fonksiyonun bulunduğu dosya `require`/`include` edilmemiş; fonksiyon bir ad alanında (namespace) ama tam adıyla çağrılmamış; fonksiyon kapalı bir eklentiye ait (`mysqli_connect` → `mysqli`, `mb_strlen` → `mbstring`, `curl_init` → `curl`); kaldırılmış eski fonksiyon (`mysql_connect` PHP 7.0'da, `each()` ve `create_function()` PHP 8.0'da kaldırıldı). Metotlarda aynı durum `Call to undefined method Sinif::metot()` olarak görünür.

        **Çözüm:**
        1. Fonksiyon kendi kodundaysa dosyayı yükle: `require_once __DIR__ . '/fonksiyonlar.php';` ya da Composer otomatik yükleyicisini kullan.
        2. Eklenti fonksiyonuysa `php -m` ile yüklü eklentileri listele; `php.ini` içinde ilgili `extension=...` satırını aç ve sunucuyu yeniden başlat.
        3. Ad alanlı fonksiyon için `use function Ad\Alani\foo;` ya da tam adla çağır.
        4. Kaldırılmış fonksiyonları modern karşılıklarıyla değiştir (`mysql_*` → PDO ya da `mysqli`).
        """,
    ),
    _card(
        "hata php headers sent",
        "Warning: Cannot modify header information - headers already sent by (output started at ...)",
        ("headers already sent", "cannot modify header information", "output started at"),
        r"""
        **Neden:** `header()`, `setcookie()`, `session_start()` ya da yönlendirme, tarayıcıya **çıktı gönderildikten sonra** çağrıldı; HTTP başlıkları gövdeden önce gitmek zorundadır. Mesajdaki `output started at dosya.php:SATIR` çıktının nerede başladığını tam olarak söyler. Sık sebepler: `<?php` etiketinden önce boşluk, boş satır ya da HTML; dosyanın **BOM'lu UTF-8** kaydedilmesi; dahil edilen dosyada kapanış `?>` etiketinden sonra kalan satır sonu; başlıktan önce `echo`, `print_r` ya da bir uyarı mesajı.

        **Çözüm:**
        1. `output started at` ile belirtilen dosya ve satıra git, oradaki çıktıyı kaldır.
        2. Saf PHP dosyalarında kapanış `?>` etiketini hiç yazma.
        3. Dosyaları BOM'suz UTF-8 olarak kaydet.
        4. Yönlendirmeyi her türlü çıktıdan önce yap: `header('Location: /panel'); exit;`
        5. `ob_start()` yalnızca geçici bir yamadır; asıl çıktıyı düzelt.
        """,
    ),
    # ================================================================ Swift
    _card(
        "hata swift found nil",
        "Fatal error: Unexpectedly found nil while unwrapping an Optional value",
        ("unexpectedly found nil", "found nil while unwrapping", "found nil while implicitly unwrapping",
         "swift optional nil"),
        r"""
        **Neden:** `nil` olan bir Optional zorla açıldı. Kaynaklar: `!` ile zorla açma (`Int(metin)!`, `URL(string: s)!`); örtük açılan Optional (`var x: Tip!`) — özellikle Storyboard'a **bağlanmamış `@IBOutlet`** ya da görünüm yüklenmeden (`viewDidLoad` öncesi) outlet'e erişmek. Benzer zorlamalar: `as!` başarısız olunca `Could not cast value ...`, `try!` hata fırlatınca da program çöker.

        **Çözüm:**
        1. Güvenli aç: `if let sayi = Int(metin) { ... }` ya da `guard let sayi = Int(metin) else { return }`.
        2. Varsayılan ver: `let ad = kullanici.ad ?? "Misafir"`.
        3. Zincirle: `kullanici?.adres?.sehir`.
        4. Storyboard'da outlet bağlantısını Connections inspector'dan kontrol et; koddaki satırın yanındaki daire dolu olmalı.
        5. `as!` yerine `as?`, `try!` yerine `do/catch` ya da `try?` kullan.
        """,
    ),
    # ================================================================ Lua / Luau
    _card(
        "hata lua index nil",
        "attempt to index a nil value (field 'x')",
        ("attempt to index a nil value", "attempt to index nil", "attempt to index field", "attempt to index local",
         "attempt to index global"),
        r"""
        **Neden:** `nil` olan bir değerin alanına erişildi (`x.y`, `x[y]`, `x:Metot()`). Lua 5.2+ `attempt to index a nil value (field 'x')`, Lua 5.1 `attempt to index field 'x' (a nil value)`, Roblox Luau `attempt to index nil with 'Humanoid'` biçiminde yazar. Sık sebepler: tablo alanının adı yanlış; değişken hiç atanmamış; Roblox'ta nesne henüz yüklenmeden erişmek (özellikle LocalScript'te `workspace.Harita.Kapi`); karakter doğmadan `player.Character.Humanoid`; `FindFirstChild` sonucu `nil` iken kullanmak.

        **Çözüm:**
        1. Zincirde hangi halkanın `nil` olduğunu `print()` ile bul.
        2. Roblox'ta yüklenmesi beklenen nesneler için `WaitForChild("Kapi")` kullan.
        3. Karakteri güvenli al: `local karakter = player.Character or player.CharacterAdded:Wait()`.
        4. Olmayabilecek nesneyi kontrol et: `local p = parca:FindFirstChild("X") if p then ... end`.
        5. Tablo anahtarlarının yazımını ve büyük/küçük harfini kontrol et.
        """,
    ),
    _card(
        "hata lua call nil",
        "attempt to call a nil value",
        ("attempt to call a nil value", "attempt to call nil", "attempt to call field", "attempt to call method",
         "attempt to call global"),
        r"""
        **Neden:** Fonksiyon olarak çağrılan değer `nil`. Sık sebepler: fonksiyon adı yanlış ya da büyük/küçük harf farkı (ör. Roblox'ta `GetChildren` yerine var olmayan `GetChilds`); `local function` tanımından **önce** çağırmak (Lua dosyayı yukarıdan aşağı çalıştırır); `require` edilen modülün döndürdüğü tabloda o fonksiyonun olmaması — `return M` unutulmuş ya da fonksiyon `M.` önekiyle tanımlanmamış; nesnede o metodun olmaması (`attempt to call a nil value (method 'X')`).

        **Çözüm:**
        1. Adın yazımını tanımla ya da API belgesiyle karşılaştır.
        2. Fonksiyon tanımını çağrının üstüne taşı.
        3. Modül dosyasının sonunda `return M` olduğundan ve fonksiyonun `function M.ad()` biçiminde tanımlandığından emin ol.
        4. Emin değilsen çağırmadan önce sına: `if type(f) == "function" then f() end`.

        **Örnek:**
        ```lua
        local M = {}
        function M.selam() print("merhaba") end
        return M
        ```
        """,
    ),
    # ================================================================ Unity / Godot
    _card(
        "hata unity null reference",
        "Unity: NullReferenceException / MissingReferenceException",
        ("unity nullreferenceexception", "unity null reference", "missingreferenceexception",
         "unassignedreferenceexception", "has been destroyed but you are still trying to access it",
         "has not been assigned"),
        r"""
        **Neden:**
        - `NullReferenceException`: Inspector'da atanmamış alan (`[SerializeField]` boş); `GetComponent<T>()` bileşeni bulamadı; `GameObject.Find` etkin olmayan (inactive) nesneyi bulamaz; başka bir betik `Awake`/`Start` sırası yüzünden henüz hazır değil.
        - `UnassignedReferenceException`: Inspector alanı hiç atanmamış (`... has not been assigned`).
        - `MissingReferenceException: The object of type 'GameObject' has been destroyed but you are still trying to access it.` — `Destroy` edilmiş (ya da sahne değişince yok olmuş) nesneye erişmeye devam etmek.

        **Çözüm:**
        1. Konsolda hataya çift tıkla; satırdaki referansları `Debug.Log(x == null)` ile tek tek kontrol et.
        2. Inspector'daki boş alanları doldur ya da `Awake` içinde `GetComponent` ile al; `[RequireComponent]` kullan.
        3. Yok edilen nesneleri listelerden çıkar, olay aboneliklerini `OnDisable`/`OnDestroy` içinde kaldır.
        4. Dikkat: Unity nesnelerinde `?.` ve `??` Unity'nin özel null denetimini **atlar**; `if (hedef != null)` ya da `if (hedef)` kullan.
        """,
    ),
    _card(
        "hata godot invalid get index",
        "Invalid get index 'position' (on base: 'Nil').",
        ("invalid get index", "invalid set index", "on base nil", "invalid access to property or key",
         "base object of type nil"),
        r"""
        **Neden:** GDScript, `null` (Nil) bir değerin özelliğine erişmeye çalıştı ya da nesnede o özellik yok. Godot 4'ün yeni sürümlerinde aynı hata `Invalid access to property or key 'x' on a base object of type 'Nil'` diye yazılır. Sık sebepler: `$Oyuncu` / `get_node()` yolu yanlış (node adı değişmiş ya da ağaçta başka yerde); sınıf gövdesinde `@onready` olmadan `$Node` kullanmak; kod node sahneye eklenmeden çalışıyor; sözlükte olmayan anahtar ya da yanlış yazılmış özellik adı.

        **Çözüm:**
        1. Hata satırındaki nesneyi `print(nesne)` ile yazdır; `<null>` ise yolu düzelt.
        2. Node referanslarını `@onready var oyuncu = $Oyuncu` ile al (Godot 3'te `onready var`).
        3. Sık erişilen node'lara benzersiz ad ver ve `%Oyuncu` ile eriş; ağaçtaki yeri değişse de bulunur.
        4. Olmayabilecek node için `get_node_or_null("Yol")` kullan ve `if node:` ile kontrol et.
        """,
    ),
    _card(
        "hata godot null instance",
        "Attempt to call function 'x' in base 'null instance' on a null instance.",
        ("attempt to call function", "on a null instance", "null instance", "on a null value", "previously freed"),
        r"""
        **Neden:** Metot, `null` olan ya da serbest bırakılmış (`queue_free`) bir node üzerinde çağrıldı. Godot 4'ün yeni sürümlerinde mesaj `Cannot call method 'x' on a null value.` biçimindedir; `previously freed` görürsen nesne silinmiş ama referansı hâlâ tutuluyor demektir. Sık sebepler: yanlış node yolu; `_ready()` öncesinde (ör. `_init()` içinde) node'a erişmek; silinmiş bir düşmana sinyal ya da zamanlayıcıdan erişmek; `instantiate()` edilen sahne ağaca eklenmeden `@onready` değişkenlerini kullanmak (henüz atanmamışlardır).

        **Çözüm:**
        1. Yolu sahne ağacında kontrol et; node'u betik düzenleyicisine sürükleyip bırakırsan doğru yol yazılır.
        2. Erişimi `_ready()` sonrasına taşı ya da `@onready` kullan.
        3. Silinmiş olabilecek nesneyi sına: `if is_instance_valid(dusman): dusman.hasar_al(10)`.
        4. Yeni sahneyi önce ağaca ekle, sonra kullan: `var e = sahne.instantiate()` → `add_child(e)` → `e.baslat()`.
        """,
    ),
    # ================================================================ SQL
    _card(
        "hata sql syntax",
        "ERROR 1064: You have an error in your SQL syntax ... near '...' / syntax error at or near",
        ("error in your sql syntax", "syntax error at or near", "error 1064", "sql syntax error",
         "sql sozdizimi hatasi"),
        r"""
        **Neden:** Veritabanı sorguyu ayrıştıramadı. MySQL `ERROR 1064 ... near '...'`, PostgreSQL `syntax error at or near "..."`, SQLite `near "...": syntax error` yazar; **alıntılanan parça hatanın fark edildiği yerdir, asıl eksik genelde hemen öncesindedir**. Sık sebepler: ayrılmış kelimeyi sütun/tablo adı yapmak (`order`, `group`; MySQL'de `key`, PostgreSQL'de `user`); `FROM` öncesi fazla virgül ya da sütunlar arasında eksik virgül; metin değerini tırnaksız ya da çift tırnakla yazmak (standart SQL'de metin `'...'`, `"..."` ise tanımlayıcıdır); sorguyu metin birleştirerek kurarken tırnakların bozulması.

        **Çözüm:**
        1. Sorgunun değerler yerleştirilmiş **son halini** yazdır ve `near` kısmından geriye doğru oku.
        2. Ayrılmış kelimeleri tırnakla (MySQL'de ters tırnak, PostgreSQL/SQLite'ta `"order"`) ya da sütunu yeniden adlandır.
        3. Değerleri **parametreli sorgu** ile ver (`WHERE ad = ?`, `%s`, `$1`); hem sözdizimi hatasını hem SQL enjeksiyonunu önler.
        4. Sorguyu önce bir SQL istemcisinde tek başına çalıştır.
        """,
    ),
    _card(
        "hata sql foreign key",
        "Cannot add or update a child row: a foreign key constraint fails",
        ("foreign key constraint fails", "foreign key constraint failed", "violates foreign key constraint",
         "cannot add or update a child row", "cannot delete or update a parent row", "error 1452", "error 1451"),
        r"""
        **Neden:** Yabancı anahtar (foreign key) kısıtı, tablolar arasındaki ilişkiyi bozacak bir işlemi reddetti.
        - Ekleme/güncelleme (MySQL `ERROR 1452`, PostgreSQL `violates foreign key constraint`): çocuk satır **olmayan** bir üst kaydı gösteriyor (`siparis.musteri_id = 99` ama 99 numaralı müşteri yok).
        - Silme (MySQL `ERROR 1451 ... Cannot delete or update a parent row`): üst kayda bağlı çocuk satırlar var.
        - SQLite `FOREIGN KEY constraint failed` yazar (yalnızca `PRAGMA foreign_keys = ON;` iken denetler).

        **Çözüm:**
        1. Ekleme sırasını düzelt: önce üst tablo (müşteri), sonra çocuk (sipariş).
        2. Değerin üst tabloda gerçekten var olduğunu ve iki sütunun tiplerinin aynı olduğunu kontrol et.
        3. Silme davranışını tanımla: `ON DELETE CASCADE` (çocukları da sil) ya da `ON DELETE SET NULL`.
        4. Toplu aktarımda kısıtları kapatmak yerine veriyi doğru sırayla yükle.
        """,
    ),
    _card(
        "hata sql deadlock",
        "ERROR 1213: Deadlock found when trying to get lock; try restarting transaction",
        ("deadlock found when trying to get lock", "deadlock found", "deadlock detected", "try restarting transaction",
         "error 1213", "sql deadlock"),
        r"""
        **Neden:** İki (ya da daha fazla) işlem (transaction) birbirinin kilitlediği satırları bekliyor; veritabanı döngüyü fark edip birini kurban seçerek geri alıyor. MySQL InnoDB `ERROR 1213 (40001)`, PostgreSQL `deadlock detected` (SQLSTATE 40P01) verir. Sık sebepler: iki işlemin aynı satırları **farklı sırayla** güncellemesi; uzun süren işlemler; indeks olmadığı için gereğinden çok satırın kilitlenmesi.

        **Çözüm:**
        1. Uygulamada **yeniden deneme** yap: deadlock hatasında tüm işlemi kısa bir beklemeyle baştan çalıştır; bu beklenen, normal bir durumdur.
        2. Satırları her yerde aynı sırayla kilitle ya da güncelle (ör. id'ye göre artan).
        3. İşlemleri kısa tut; işlem açıkken kullanıcı girdisi ya da ağ çağrısı bekleme.
        4. `WHERE` koşullarındaki sütunlara indeks ekle.
        5. MySQL'de son kilitlenmeyi incele: `SHOW ENGINE INNODB STATUS;` → `LATEST DETECTED DEADLOCK` bölümü.
        """,
    ),
    _card(
        "hata sql unique",
        "Duplicate entry / UNIQUE constraint failed / duplicate key value violates unique constraint",
        ("duplicate entry", "duplicate key value", "violates unique constraint", "unique constraint failed",
         "unique constraint", "error 1062"),
        r"""
        **Neden:** `UNIQUE` ya da birincil anahtar (PRIMARY KEY) olan bir sütuna zaten var olan bir değer eklenmeye çalışıldı. Biçimler: MySQL `ERROR 1062: Duplicate entry 'a@b.com' for key 'users.email'`, PostgreSQL `duplicate key value violates unique constraint "users_email_key"`, SQLite `UNIQUE constraint failed: users.email`. Sık sebepler: aynı kaydı iki kez eklemek (çift tıklama, otomatik yeniden deneme); "önce kontrol et, sonra ekle" yaklaşımında iki isteğin yarışması; PostgreSQL'de elle id verildikten sonra sayaç dizisinin (sequence) geride kalması.

        **Çözüm:**
        1. Ekle-ya-da-güncelle (upsert) kullan: PostgreSQL/SQLite `INSERT ... ON CONFLICT (email) DO NOTHING` (ya da `DO UPDATE SET ...`), MySQL `INSERT ... ON DUPLICATE KEY UPDATE ...`.
        2. Kısıtı koru; hatayı yakalayıp kullanıcıya anlaşılır mesaj ver ("Bu e-posta zaten kayıtlı").
        3. PostgreSQL dizisini düzelt: `SELECT setval('users_id_seq', (SELECT MAX(id) FROM users));`
        """,
    ),
    # ================================================================ Git
    _card(
        "hata git merge conflict",
        "CONFLICT (content): Merge conflict in dosya — Automatic merge failed",
        ("merge conflict", "git merge conflict", "automatic merge failed", "fix conflicts and then commit",
         "git cakismasi", "birlestirme cakismasi", "git conflict"),
        r"""
        **Neden:** İki dal aynı dosyanın aynı satırlarını farklı biçimde değiştirmiş; Git hangisinin doğru olduğuna karar veremiyor ve dosyaya işaretler koyuyor:
        ```text
        <<<<<<< HEAD
        senin dalındaki satır
        =======
        birleştirilen daldaki satır
        >>>>>>> ozellik
        ```

        **Çözüm:**
        1. `git status` ile çakışan dosyaları gör.
        2. Her işaretli bölgeyi elle düzenle: doğru hali bırak, `<<<<<<<`, `=======`, `>>>>>>>` satırlarını sil.
        3. `git add dosya` ile çözüldü olarak işaretle, sonra `git commit` (rebase sırasındaysan `git rebase --continue`).
        4. Bir tarafı olduğu gibi seçmek için `git checkout --ours dosya` / `git checkout --theirs dosya` (rebase'de bu iki seçeneğin anlamı yer değiştirir).
        5. Vazgeçmek için `git merge --abort` (ya da `git rebase --abort`).
        """,
    ),
    _card(
        "hata git detached head",
        "You are in 'detached HEAD' state.",
        ("detached head", "detached head state", "head detached at", "git detached"),
        r"""
        **Neden:** HEAD bir dalı değil doğrudan bir commit'i gösteriyor. `git checkout <commit-hash>`, bir etikete geçmek (`git checkout v1.0`), `git checkout origin/main` ya da yarıda kalmış bir rebase bu duruma sokar. Burada yaptığın commit'ler hiçbir dala bağlı değildir; başka dala geçince "kaybolmuş" görünürler.

        **Çözüm:**
        1. Burada yaptığın işi saklamak için yeni dal aç: `git switch -c yeni-dal` (eski Git'te `git checkout -b yeni-dal`).
        2. Sadece bakıyordun ve geri dönmek istiyorsan: `git switch main`.
        3. Commit'leri dal açmadan bırakıp çıktıysan `git reflog` ile hash'lerini bul ve `git branch kurtarilan <hash>` ile geri al.
        4. Rebase yarıdaysa `git status` ne yapman gerektiğini söyler (`git rebase --continue` ya da `--abort`).
        """,
    ),
    _card(
        "hata git not a repository",
        "fatal: not a git repository (or any of the parent directories): .git",
        ("not a git repository", "fatal not a git repository", "or any of the parent directories",
         "git deposu degil"),
        r"""
        **Neden:** Git komutunu, içinde (ya da üst klasörlerinde) `.git` klasörü olmayan bir dizinde çalıştırdın. Sık sebepler: yanlış klasördesin (ör. projenin bir üstü); depo hiç oluşturulmamış ya da klonlanmamış; `.git` klasörü silinmiş veya taşınmış; `git clone` sonrası oluşan klasöre girmeyi unutmak.

        **Çözüm:**
        1. Nerede olduğunu kontrol et: `pwd` (cmd'de `cd`) ve gizli dosyaları listele: `ls -a` (cmd'de `dir /a`); `.git` var mı?
        2. Proje klasörüne gir: `cd proje`.
        3. Yeni depo başlatmak için `git init`; uzak depoyu almak için `git clone <url>` ve ardından `cd <klasör>`.
        4. Bir deponun içindeyken kökünü öğrenmek için: `git rev-parse --show-toplevel`.
        """,
    ),
    _card(
        "hata git push rejected",
        "! [rejected] main -> main (non-fast-forward) — failed to push some refs",
        ("non fast forward", "failed to push some refs", "updates were rejected", "fetch first", "git push rejected"),
        r"""
        **Neden:** Uzak dalda, senin yerelinde olmayan commit'ler var (başkası push etmiş, GitHub arayüzünde dosya düzenlenmiş ya da başka bir bilgisayardan push yapılmış). Git onları ezmemek için push'u reddeder: `Updates were rejected because the tip of your current branch is behind` ya da `(fetch first)`. Geçmişi yeniden yazdıysan (rebase, `commit --amend`) da aynı hata gelir.

        **Çözüm:**
        1. Önce uzak değişiklikleri al ve kendi commit'lerini üstüne koy: `git pull --rebase origin main`.
        2. Çakışma çıkarsa çöz, `git add`, `git rebase --continue`; ardından `git push`.
        3. Birleştirme commit'i tercih edersen: `git pull` (merge) ve sonra `git push`.
        4. Geçmişi bilerek yeniden yazdıysan ve dal yalnızca seninse: `git push --force-with-lease`. Paylaşılan dalda (main) zorla push yapma.
        """,
    ),
    _card(
        "hata git unrelated histories",
        "fatal: refusing to merge unrelated histories",
        ("refusing to merge unrelated histories", "unrelated histories", "allow unrelated histories"),
        r"""
        **Neden:** Birleştirilmeye çalışılan iki dalın ortak bir başlangıç commit'i yok. En sık senaryo: yerelde `git init` ile depo oluşturup commit attın, GitHub'da da depoyu **README ya da lisans dosyasıyla** oluşturdun; şimdi `git pull` iki ayrı geçmişi birleştiremiyor. Git 2.9'dan beri bu birleştirme varsayılan olarak reddedilir.

        **Çözüm:**
        1. Gerçekten aynı projeyse bir kereliğine izin ver: `git pull origin main --allow-unrelated-histories`.
        2. README gibi dosyalarda çakışma çıkarsa çöz, `git add` ve `git commit`.
        3. Sonra normal şekilde `git push -u origin main`.
        4. Uzak depoda önemli bir şey yoksa alternatif: uzak depoyu boş oluştur ya da yerel geçmişi `git push --force` ile yaz (yalnızca depo tamamen senin ve yeniyse).
        """,
    ),
    _card(
        "hata git local changes overwritten",
        "error: Your local changes to the following files would be overwritten by merge",
        ("would be overwritten by merge", "would be overwritten by checkout", "your local changes to the following files",
         "commit your changes or stash them"),
        r"""
        **Neden:** Çalışma dizininde commit edilmemiş değişiklikler var ve `git pull`, `git merge` ya da `git checkout`/`git switch` bu dosyaların üzerine yazacak. Git, işini kaybetmemen için işlemi durdurur: `Please commit your changes or stash them before you merge.`

        **Çözüm:**
        1. Hangi dosyaların etkilendiğini gör: `git status`.
        2. Değişiklikleri tutmak istiyorsan commit et: `git add -A` ve `git commit -m "ara kayıt"`; sonra işlemi tekrarla.
        3. Geçici olarak kenara koy: `git stash`, işlemi yap, ardından `git stash pop` (çakışma çıkarsa çöz).
        4. Değişiklikleri **atmak** istiyorsan (geri alınamaz): `git restore dosya` ya da hepsi için `git restore .`.
        """,
    ),
    _card(
        "hata git publickey",
        "git@github.com: Permission denied (publickey). fatal: Could not read from remote repository.",
        ("permission denied publickey", "publickey", "could not read from remote repository", "ssh publickey hatasi"),
        r"""
        **Neden:** SSH ile bağlanılan sunucu (GitHub, GitLab ya da kendi sunucun) sunduğun anahtarı kabul etmedi. Sık sebepler: hiç SSH anahtarın yok ya da açık anahtar (`.pub`) hesaba eklenmemiş; anahtar `ssh-agent`'a yüklenmemiş ya da farklı adla kaydedilmiş; yanlış kullanıcıyla bağlanılıyor (GitHub'da kullanıcı her zaman `git`); depo adresi yanlış ya da o depoya erişim iznin yok.

        **Çözüm:**
        1. Bağlantıyı sına: `ssh -T git@github.com` (başarılıysa kullanıcı adınla selamlar); ayrıntı için `ssh -vT git@github.com`.
        2. Anahtar yoksa oluştur: `ssh-keygen -t ed25519 -C "eposta@ornek.com"`.
        3. Açık anahtarı (`~/.ssh/id_ed25519.pub`) GitHub → Settings → SSH and GPG keys bölümüne ekle.
        4. Ajana yükle: `ssh-add ~/.ssh/id_ed25519`.
        5. SSH istemiyorsan uzak adresi HTTPS'e çevir: `git remote set-url origin https://github.com/kullanici/depo.git`.
        """,
    ),
    _card(
        "hata git auth failed",
        "remote: Support for password authentication was removed. fatal: Authentication failed",
        ("authentication failed for", "support for password authentication was removed",
         "password authentication was removed", "git authentication failed", "personal access token"),
        r"""
        **Neden:** HTTPS üzerinden push/pull yaparken kimlik doğrulama başarısız oldu. GitHub, Git işlemlerinde hesap parolasıyla doğrulamayı **13 Ağustos 2021**'de kaldırdı; parola yerine kişisel erişim belirteci (personal access token) ya da SSH gerekir. Diğer sebepler: süresi dolmuş ya da yetkisi yetersiz token; işletim sisteminin kimlik yöneticisinde saklanan eski parola.

        **Çözüm:**
        1. GitHub → Settings → Developer settings → Personal access tokens bölümünden token oluştur; parola sorulduğunda **token'ı** gir.
        2. Ya da Git Credential Manager ile tarayıcı üzerinden giriş yap (Git for Windows ile birlikte gelir).
        3. Kayıtlı eski kimliği sil: Windows'ta *Kimlik Bilgileri Yöneticisi → Windows Kimlik Bilgileri* içindeki `git:https://github.com` kaydı.
        4. Alternatif: SSH anahtarına geç ve uzak adresi `git@github.com:kullanici/depo.git` yap.
        """,
    ),
    # ================================================================ Kabuk / işletim sistemi
    _card(
        "hata command not found",
        "command not found / 'x' is not recognized as an internal or external command",
        ("command not found", "is not recognized as an internal or external command",
         "not recognized as an internal or external command", "is not recognized as the name of a cmdlet",
         "operable program or batch file", "komut bulunamadi"),
        r"""
        **Neden:** Kabuk, yazdığın komutu PATH ortam değişkenindeki klasörlerde bulamadı. Biçimler: Bash `x: command not found`; cmd `'x' is not recognized as an internal or external command, operable program or batch file.`; PowerShell `The term 'x' is not recognized as the name of a cmdlet...`. Sık sebepler: program kurulu değil; kuruldu ama PATH'e eklenmedi ya da terminal kurulumdan **önce** açılmıştı; yazım hatası; bulunduğun klasördeki betiği `./` olmadan çalıştırmak.

        **Çözüm:**
        1. Kurulu mu, nerede: `which x` (Linux/macOS), `where x` (cmd), `Get-Command x` (PowerShell).
        2. Kurulumdan sonra terminali ve IDE'yi kapatıp yeniden aç.
        3. Gerekirse programın klasörünü PATH'e ekle (Windows: *Sistem Özellikleri → Ortam Değişkenleri*).
        4. Python araçlarında modül biçimini kullan: `python -m pip`, Windows'ta `py -m pip`.
        5. Geçerli klasördeki betik için: `./calistir.sh` (PowerShell'de `.\calistir.ps1`).
        """,
    ),
    _card(
        "hata permission denied",
        "Permission denied / EACCES / PermissionError: [Errno 13]",
        ("permission denied", "eacces", "errno 13", "permissionerror", "access is denied"),
        r"""
        **Neden:** İşlem için gereken dosya sistemi ya da sistem izni yok. Sık durumlar: betiğin çalıştırma izni yok (`./betik.sh: Permission denied`); başka bir kullanıcının ya da root'un dosyasına yazmak; Linux'ta 1024 altındaki portları root olmadan dinlemek; `npm install -g` ile sistem klasörüne yazmak (`EACCES`); Windows'ta dosyanın başka bir programda açık olması ya da klasörü dosya gibi açmaya çalışmak (`PermissionError: [Errno 13]`, `Access is denied`).

        **Çözüm:**
        1. Sahipliği ve izinleri gör: `ls -l dosya`.
        2. Çalıştırma izni ver: `chmod +x betik.sh`.
        3. Sahipliği düzelt: `sudo chown -R $USER klasor`. Her şeyi `sudo` ile çalıştırmak çözüm değildir, yeni izin sorunları doğurur.
        4. npm global paketlerini kullanıcı klasörüne kur (nvm ya da `npm config set prefix ~/.npm-global`).
        5. Windows'ta dosyayı kullanan programı kapat; gerçekten gerekiyorsa terminali yönetici olarak aç.
        """,
    ),
    _card(
        "hata enoent",
        "Error: ENOENT: no such file or directory, open 'veri.json'",
        ("enoent", "no such file or directory", "cannot find the file specified", "winerror 2"),
        r"""
        **Neden:** Belirtilen yol yok. Node.js'te `ENOENT: no such file or directory, open 'veri.json'`; `spawn git ENOENT` ise çalıştırılmak istenen **programın** bulunamadığını, npm'deki `ENOENT ... package.json` yanlış klasörde olduğunu gösterir. Windows karşılığı `The system cannot find the file specified` (`[WinError 2]`). En sık sebep: göreli yollar dosyanın kendi konumuna göre değil **çalışma dizinine** (`process.cwd()`) göre çözülür. Bash'te `bad interpreter: No such file or directory` genelde betiğin Windows satır sonlarıyla (CRLF) kaydedilmesinden gelir.

        **Çözüm:**
        1. Gerçek yolu yazdır: `console.log(path.resolve("veri.json"))`.
        2. Dosyanın konumuna göre yol kur: `path.join(__dirname, "veri.json")`.
        3. Yazmadan önce klasörü oluştur: `fs.mkdirSync(klasor, { recursive: true })`.
        4. `spawn ... ENOENT` için programın kurulu ve PATH'te olduğunu doğrula; Windows'ta `npm` gibi `.cmd` komutlarını `shell: true` ile çalıştır.
        5. CRLF sorunu için: `dos2unix betik.sh` ya da editörde satır sonunu LF yap.
        """,
    ),
    _card(
        "hata eaddrinuse",
        "Error: listen EADDRINUSE: address already in use :::3000",
        ("eaddrinuse", "address already in use", "port already in use", "errno 98", "winerror 10048",
         "port zaten kullaniliyor"),
        r"""
        **Neden:** Dinlemek istediğin port başka bir süreç tarafından kullanılıyor. Çoğu zaman bu süreç kapanmamış eski bir sunucu örneğidir (arka planda kalan `node`, kapatılmamış terminal, çöken ama sonlanmayan süreç) ya da aynı portu kullanan başka bir uygulamadır. Python'da Linux'ta `OSError: [Errno 98] Address already in use`, Windows'ta `[WinError 10048]` olarak görünür.

        **Çözüm:**
        1. Portu kimin kullandığını bul: Linux/macOS `lsof -i :3000`; Windows `netstat -ano | findstr :3000`.
        2. Süreci sonlandır: `kill <PID>` (gerekirse `kill -9 <PID>`); Windows'ta `taskkill /PID <PID> /F`.
        3. Ya da başka port kullan: `PORT=3001 npm start` (uygulama `process.env.PORT` okuyorsa).
        4. Sunucuyu kapatırken soketi düzgün kapat; Linux/macOS'ta Python soket sunucularında `SO_REUSEADDR` seçeneği, yeniden başlatmadaki `TIME_WAIT` beklemesini önler.
        """,
    ),
    _card(
        "hata econnrefused",
        "connect ECONNREFUSED 127.0.0.1:5432 / Connection refused",
        ("econnrefused", "connection refused", "connectionrefusederror", "errno 111", "winerror 10061",
         "baglanti reddedildi"),
        r"""
        **Neden:** Hedef makineye ulaşıldı ama o portta **dinleyen bir süreç yok** (ya da güvenlik duvarı bağlantıyı açıkça reddetti). Sık sebepler: sunucu veya veritabanı çalışmıyor ya da çöktü; port yanlış; sunucu yalnızca `127.0.0.1`'i dinliyor ama başka makineden bağlanılıyor; Docker'da konteyner içinden `localhost`'a bağlanmak (konteynerin kendisini gösterir); Node 17+ `localhost`'u IPv6 `::1` adresine çözebilir, sunucu yalnızca IPv4 dinliyorsa `connect ECONNREFUSED ::1:3000` görülür.

        **Çözüm:**
        1. Servisin çalıştığını ve portu dinlediğini doğrula: `netstat -ano | findstr :5432` (Windows), `ss -ltnp` (Linux).
        2. Adres ve portu yapılandırmayla karşılaştır.
        3. Docker Compose'da servis adını kullan (`postgres:5432`); konteynerden ana makineye `host.docker.internal` (Linux'ta `--add-host=host.docker.internal:host-gateway` gerekir).
        4. IPv4/IPv6 karışıklığında `localhost` yerine `127.0.0.1` yaz.
        5. Uzaktan erişim için sunucuyu `0.0.0.0` üzerinde dinlet ve güvenlik duvarında portu aç.
        """,
    ),
    _card(
        "hata no space left",
        "No space left on device (ENOSPC)",
        ("no space left on device", "enospc", "errno 28", "system limit for number of file watchers"),
        r"""
        **Neden:** Yazılmak istenen dosya sisteminde yer kalmadı. Bazen boş alan var gibi görünür ama **inode**'lar tükenmiştir (milyonlarca küçük dosya), silinmiş ama hâlâ açık tutulan dosyalar yer kaplamaya devam ediyordur ya da dolan yer `/tmp` veya Docker'ın alanıdır. Node/webpack'teki `ENOSPC: System limit for number of file watchers reached` ise disk değil, Linux'un dosya izleyici (inotify) sınırıdır.

        **Çözüm:**
        1. Alanı gör: `df -h`; inode'lar için `df -i`.
        2. Büyük klasörleri bul: `du -sh * | sort -h` (ya da `ncdu`).
        3. Sık şişenler: günlükler (`journalctl --vacuum-size=200M`), Docker (`docker system prune`, ne sileceğini okuyup onayla), paket önbellekleri, eski `node_modules` klasörleri.
        4. Silinmiş ama açık dosyalar: `lsof | grep deleted` → ilgili süreci yeniden başlat.
        5. İzleyici sınırı: `sudo sysctl fs.inotify.max_user_watches=524288` (kalıcı olması için `/etc/sysctl.conf` dosyasına yaz).
        """,
    ),
    _card(
        "hata killed 137",
        "Killed / exit code 137 (OOMKilled)",
        ("exit code 137", "oomkilled", "oom killer", "out of memory killed process"),
        r"""
        **Neden:** Süreç dışarıdan `SIGKILL` (sinyal 9) ile öldürüldü; çıkış kodu 128 + 9 = **137**. En sık sebep Linux çekirdeğinin **OOM killer**'ıdır: sistemde ya da konteynerin bellek sınırında RAM bitince en çok bellek kullanan süreci sonlandırır. Terminalde yalnızca `Killed` yazar, Docker/Kubernetes'te durum `OOMKilled` görünür. SIGKILL yakalanamadığı için programın kendi hata mesajı yoktur.

        **Çözüm:**
        1. Doğrula: `dmesg -T | grep -i -E "killed process|out of memory"`; Docker'da `docker inspect <konteyner>` çıktısında `"OOMKilled": true`.
        2. Bellek kullanımını azalt: veriyi parça parça işle, büyük dosyayı bir seferde okuma, toplu iş (batch) boyutunu küçült.
        3. Sızıntı varsa bul (bkz. bellek sızıntısı kartı).
        4. Gerekirse sınırı yükselt: Docker `--memory=2g`, Kubernetes `resources.limits.memory`; ya da takas (swap) alanı ekle.
        """,
    ),
    _card(
        "hata docker daemon",
        "Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?",
        ("cannot connect to the docker daemon", "is the docker daemon running", "connect to the docker daemon socket",
         "docker daemon is not running", "error during connect", "dockerdesktoplinuxengine"),
        r"""
        **Neden:** `docker` komutu arka plandaki Docker motoruna (daemon) ulaşamıyor. Sık sebepler: Docker Desktop açık değil ya da hâlâ başlıyor; Linux'ta `docker` servisi çalışmıyor; kullanıcının `/var/run/docker.sock` soketine izni yok (`permission denied while trying to connect to the Docker daemon socket`); Windows'ta `error during connect: ... open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.` → Docker Desktop kapalı ya da WSL 2 altyapısı çalışmıyor.

        **Çözüm:**
        1. Windows/macOS: Docker Desktop'ı başlat ve motorun çalışır duruma gelmesini bekle.
        2. Linux: `sudo systemctl start docker` (açılışta başlaması için `sudo systemctl enable docker`).
        3. İzin sorunu: `sudo usermod -aG docker $USER`, ardından oturumu kapatıp aç (docker grubu root'a denk yetki verir; bilinçli kullan).
        4. Durumu kontrol et: `docker info` ve `docker context ls` (yanlış bağlam seçili olmasın).
        """,
    ),
    # ================================================================ Paket yöneticileri
    _card(
        "hata npm eresolve",
        "npm ERR! code ERESOLVE — unable to resolve dependency tree",
        ("eresolve", "unable to resolve dependency tree", "could not resolve dependency", "conflicting peer dependency",
         "peer dependency", "legacy peer deps"),
        r"""
        **Neden:** npm 7'den beri **peer** bağımlılıklar otomatik kurulur ve çakışmalar hata sayılır. Bir paket, projedekiyle uyumsuz bir sürüm istiyor: ör. bir eklenti `peer react@"^17"` beklerken projede React 18 var. Mesajın `Found:` satırı mevcut sürümü, `Could not resolve dependency:` satırı isteyen paketi gösterir. (Yeni npm sürümlerinde satırlar `npm ERR!` yerine `npm error` ile başlar.)

        **Çözüm:**
        1. Çakışan paketin mevcut sürümünle uyumlu daha yeni bir sürümü var mı bak: `npm view paket peerDependencies`; varsa onu kur.
        2. Sürümleri hizala (ör. `react` ile `react-dom`, ya da tüm `@angular/*` paketleri aynı ana sürümde olsun).
        3. Geçici çözüm: `npm install --legacy-peer-deps` (npm 6 davranışı, peer'ları kurmaz); `--force` son çaredir.
        4. Tek bir alt bağımlılığın sürümünü zorlamak için `package.json` içinde `"overrides"` (npm 8.3+).
        """,
    ),
    _card(
        "hata npm missing script",
        "npm ERR! Missing script: \"start\"",
        ("missing script", "npm missing script", "missing script start", "missing script dev"),
        r"""
        **Neden:** `npm run <ad>` (ya da `npm start`) çalıştırıldı ama bulunduğun klasördeki `package.json` dosyasının `"scripts"` bölümünde o ad yok. Sık sebepler: yanlış klasördesin (bir alt klasörde ya da monorepo kökünde); betiğin adı farklı (`dev`, `serve`, `start:dev`); `package.json` hiç yok ya da başka bir projeye ait.

        **Çözüm:**
        1. Mevcut betikleri listele: `npm run`.
        2. Doğru adı kullan (ör. Vite projelerinde `npm run dev`).
        3. `package.json` dosyasının bulunduğu proje köküne geç.
        4. Gerekirse betiği ekle:
        ```json
        "scripts": { "start": "node index.js" }
        ```
        """,
    ),
    _card(
        "hata pip externally managed",
        "error: externally-managed-environment",
        ("externally managed environment", "externally managed", "break system packages", "pep 668"),
        r"""
        **Neden:** PEP 668: Debian 12, Ubuntu 23.04+ ve Homebrew Python gibi kurulumlarda Python'un paketleri dağıtımın kendi paket yöneticisine (apt, brew) aittir; `pip install` ile doğrudan bu Python'a kurmak, ona bağlı sistem araçlarını bozabileceği için engellenir.

        **Çözüm:**
        1. Proje için sanal ortam kullan (önerilen; Debian/Ubuntu'da önce `python3-venv` paketi gerekebilir):
        ```bash
        python3 -m venv .venv
        . .venv/bin/activate
        pip install paket
        ```
        2. Komut satırı uygulamaları için `pipx install uygulama`.
        3. Paket dağıtımın deposunda varsa sistem paket yöneticisiyle kur: `sudo apt install python3-requests`.
        4. `pip install --break-system-packages` sistemi bozma riski taşır; yalnızca ne yaptığını biliyorsan kullan.
        """,
    ),
    _card(
        "hata pip no matching distribution",
        "ERROR: Could not find a version that satisfies the requirement x (from versions: none)",
        ("no matching distribution found", "could not find a version that satisfies the requirement",
         "from versions none", "pip paket bulunamadi"),
        r"""
        **Neden:** pip, istenen paket için senin Python sürümüne ve platformuna uyan bir dağıtım bulamadı; `(from versions: none)` hiç aday olmadığını gösterir. Ardından `ERROR: No matching distribution found for x` gelir. Sık sebepler: paket adı yanlış (`pip install cv2` değil `opencv-python`; `sklearn` değil `scikit-learn`); paket çok yeni bir Python sürümünü ya da 32-bit Python'u henüz desteklemiyor; istenen sürüm numarası yok (`paket==9.9`); internet, proxy ya da özel paket deposu ayarı; pip'in kendisi çok eski.

        **Çözüm:**
        1. Doğru adı PyPI'de doğrula; kurulum adı ile import adı farklı olabilir.
        2. Python sürümünü ve mimarisini gör: `python -VV`; gerekirse paketin desteklediği sürümle yeni bir sanal ortam kur.
        3. pip'i güncelle: `python -m pip install --upgrade pip`.
        4. Mevcut sürümleri gör: `python -m pip index versions paket`; sürüm sabitlemesini gevşet.
        5. Ağ sorununda `pip config list` ile özel `index-url` ve proxy ayarlarını kontrol et.
        """,
    ),
    # ================================================================ Ağ / HTTP
    _card(
        "hata ssl certificate",
        "SSL: CERTIFICATE_VERIFY_FAILED — unable to get local issuer certificate",
        ("certificate verify failed", "unable to get local issuer certificate", "self signed certificate",
         "certificate has expired", "ssl certificate error", "ssl sertifika hatasi", "sertifika hatasi"),
        r"""
        **Neden:** TLS bağlantısında sunucu sertifikası doğrulanamadı. Biçimler: Python `[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate`, Node `UNABLE_TO_GET_ISSUER_CERT_LOCALLY` / `SELF_SIGNED_CERT_IN_CHAIN`, tarayıcı `NET::ERR_CERT_DATE_INVALID`. Sık sebepler: bilgisayarın **saati yanlış**; sertifikanın süresi dolmuş; kendi imzalı sertifika; şirket proxy'sinin ya da antivirüsün HTTPS trafiğini kendi sertifikasıyla incelemesi; sunucunun ara (intermediate) sertifikayı göndermemesi.

        **Çözüm:**
        1. Sistem saatini ve saat dilimini düzelt.
        2. Zinciri incele: `openssl s_client -connect alanadi.com:443 -showcerts`.
        3. Kurumsal kök sertifikayı tanıt: Python `REQUESTS_CA_BUNDLE` / `SSL_CERT_FILE`, Node `NODE_EXTRA_CA_CERTS`, pip `pip config set global.cert yol.pem`.
        4. Sunucu senin ise tam zinciri sun (Let's Encrypt'te `fullchain.pem`).
        5. `verify=False` ya da `NODE_TLS_REJECT_UNAUTHORIZED=0` doğrulamayı tamamen kapatır; üretimde asla kullanma.
        """,
    ),
    _card(
        "hata timeout",
        "Connection timed out / Read timed out / ETIMEDOUT",
        ("timeout hatasi", "timeout error", "timed out", "etimedout", "read timed out", "connection timed out",
         "baglanti zaman asimi", "istek zaman asimi"),
        r"""
        **Neden:** Belirlenen sürede yanıt gelmedi. İki ayrı durum vardır: **bağlantı zaman aşımı** — karşı taraf hiç cevap vermiyor (yanlış IP/port, güvenlik duvarı paketi sessizce düşürüyor, sunucu kapalı; reddedilseydi `ECONNREFUSED` görürdün); **okuma zaman aşımı** — bağlantı kuruldu ama sunucu yanıtı çok geç üretiyor (ağır sorgu, kilitlenme, aşırı yük). Python `requests` kütüphanesinde varsayılan zaman aşımı **yoktur**; değer verilmezse sonsuza kadar bekleyebilir.

        **Çözüm:**
        1. Erişimi sına: `curl -v https://adres`; Windows PowerShell'de `Test-NetConnection adres -Port 443`.
        2. Güvenlik duvarı, VPN ve proxy ayarlarını ve doğru IP/port'u kontrol et.
        3. Her ağ çağrısına açık zaman aşımı ver: `requests.get(url, timeout=(3, 30))` (bağlanma, okuma).
        4. Geçici hatalarda artan beklemeyle (exponential backoff) sınırlı sayıda yeniden dene.
        5. Sunucu yavaşsa asıl sorunu (yavaş sorgu, eksik indeks) çöz; zaman aşımını büyütmek yalnızca belirtiyi gizler.
        """,
    ),
    _card(
        "hata http 401 403",
        "401 Unauthorized / 403 Forbidden",
        ("401 unauthorized", "403 forbidden", "401 hatasi", "403 hatasi", "csrf verification failed"),
        r"""
        **Neden:** **401** "kim olduğunu bilmiyorum" demektir: istekte geçerli kimlik bilgisi yok — token eksik ya da süresi dolmuş, `Authorization` başlığı yanlış biçimde, oturum çerezi gönderilmiyor (CORS'ta `credentials` ayarı). **403** "kim olduğunu biliyorum ama izin yok" demektir: kullanıcının rolü yetmiyor; Django'da `CSRF verification failed`; web sunucusunun dosya izinleri; Nginx'te index dosyası olmayan klasör; IP engeli, WAF ya da bulut depolama (S3) erişim politikası.

        **Çözüm:**
        1. Tarayıcının Network sekmesinde ya da `curl -v` ile isteğin gerçekten hangi başlıkları gönderdiğine bak.
        2. 401: token'ı yenile, başlığı `Authorization: Bearer <token>` biçiminde gönder; anahtarın doğru ortama (test/canlı) ait olduğunu kontrol et.
        3. 403: kullanıcının yetkilerini kontrol et; formlara CSRF token'ını ekle (Django'da `{% csrf_token %}`).
        4. Statik dosyada 403: dosya/klasör izinlerini (genelde dosya `644`, klasör `755`) ve sunucu yapılandırmasını kontrol et.
        """,
    ),
    _card(
        "hata http 404",
        "404 Not Found",
        ("404 not found", "404 hatasi", "http 404", "sayfa bulunamadi"),
        r"""
        **Neden:** Sunucu, istenen yolla eşleşen bir kaynak bulamadı. Sık sebepler: URL'de yazım hatası ya da eksik önek (`/api/v1`); Linux sunucularda **büyük/küçük harf** duyarlılığı (`Logo.png` ≠ `logo.png`); sondaki `/` farkı; uygulamada rota tanımlı değil; SPA'da (React, Vue) sayfa yenilenince sunucunun o yolu tanımaması; derlenmiş statik dosyaların sunucuya yüklenmemesi; API'nin "kayıt yok" anlamında bilerek 404 döndürmesi.

        **Çözüm:**
        1. Network sekmesinden isteğin **tam URL'sini** kopyala ve doğrudan aç.
        2. Sunucunun rota listesini kontrol et (Express'te tanımlı yollar, Django `urls.py`, Laravel `php artisan route:list`).
        3. SPA için bilinmeyen yolları `index.html`'e yönlendir: Nginx `try_files $uri $uri/ /index.html;`
        4. Dosya adlarının harf büyüklüğünü ve dağıtım klasörünü (`dist/`, `build/`) doğrula.
        """,
    ),
    _card(
        "hata http 500",
        "500 Internal Server Error",
        ("500 internal server error", "internal server error", "500 hatasi", "http 500"),
        r"""
        **Neden:** Sunucu tarafında yakalanmamış bir hata oluştu. 500 kodu yalnızca "bir şey patladı" der; **asıl sebep sunucu günlüğündedir**, tarayıcıda değil. Sık sebepler: koddaki bir istisna (null erişimi, tip hatası); veritabanı bağlantı ya da şifre hatası; eksik ortam değişkeni veya yapılandırma; uygulanmamış veritabanı migration'ı; dosya izinleri; PHP sözdizimi hatası; bozuk `.htaccess`.

        **Çözüm:**
        1. Sunucu günlüğüne bak: uygulama konsolu, `journalctl -u servis`, Nginx/Apache `error.log`, PHP hata günlüğü ya da barındırma panelinin log ekranı.
        2. Geliştirme ortamında ayrıntılı hata sayfasını aç (Django `DEBUG=True`, Laravel `APP_DEBUG=true`); canlı ortamda **açma**.
        3. Hatayı yerelde aynı istekle yeniden üret (`curl` ya da Postman).
        4. Ortam değişkenlerini ve migration'ları canlı ortamla karşılaştır.
        5. Beklenen hataları kodda yakala ve uygun 4xx koduyla döndür (geçersiz girdi = 400, kayıt yok = 404).
        """,
    ),
    _card(
        "hata http 502",
        "502 Bad Gateway / 503 Service Unavailable / 504 Gateway Timeout",
        ("502 bad gateway", "bad gateway", "503 service unavailable", "504 gateway timeout", "gateway timeout",
         "502 hatasi", "while connecting to upstream"),
        r"""
        **Neden:** Bu kodları genelde uygulamanın önündeki **ters vekil** (Nginx, Apache, Cloudflare, yük dengeleyici) üretir. **502**: arkadaki uygulamadan (upstream) geçerli yanıt alınamadı — uygulama çökmüş ya da çalışmıyor, port veya soket yolu yanlış, uygulama başka bir arayüzü dinliyor. **503**: servis geçici olarak hizmet veremiyor — aşırı yük, bakım modu, sağlıklı örnek kalmamış. **504**: upstream yanıtı zaman aşımına kadar gelmedi — yavaş sorgu ya da uzun süren işlem.

        **Çözüm:**
        1. Vekilin hata günlüğüne bak: Nginx `error.log` içindeki `connect() failed (111: Connection refused) while connecting to upstream` uygulamanın ayakta olmadığını gösterir.
        2. Uygulamanın çalıştığını ve `proxy_pass` adresindeki portu dinlediğini doğrula: `curl http://127.0.0.1:3000`.
        3. Uygulama günlüğünde çökme ya da yeniden başlama döngüsü ara (`systemctl status`, `docker logs`).
        4. 504'te önce yavaş işlemi hızlandır ya da arka plan işine taşı; gerekirse Nginx `proxy_read_timeout` (varsayılan 60 sn) değerini artır.
        """,
    ),
    # ================================================================ Genel hatalar
    _card(
        "hata off by one",
        "Off-by-one hatası (bir eksik / bir fazla)",
        ("off by one", "fencepost", "bir eksik bir fazla hatasi", "bir fazla bir eksik hatasi"),
        r"""
        **Neden:** Döngü ya da aralık sınırı bir adım kaymış: ya son eleman atlanıyor ya da bir fazlası işleniyor (dizi dışına çıkma). Klasik örnekler: `<` yerine `<=`; bitiş indeksinin dahil olmadığını unutmak (`range(1, 10)` 10'u içermez, `s[2:5]` 3 eleman verir); 0'dan mı 1'den mi sayıldığını karıştırmak; "çit direği" problemi — 10 metrelik çite her metrede bir direk dikilirse 11 direk gerekir.

        **Çözüm:**
        1. Yarı açık aralık `[başlangıç, bitiş)` kuralını tutarlı kullan; uzunluk = bitiş − başlangıç.
        2. Sınır değerlerini test et: boş girdi, tek eleman, tam sınır (n − 1 ve n).
        3. İndeks yerine elemanların üzerinden gez (`for x in liste`, `for...of`, `foreach`).
        4. Döngü koşulunu yüksek sesle oku: "i, uzunluktan **küçük** olduğu sürece".

        **Örnek:**
        ```python
        for i in range(1, n + 1):   # 1..n dahil
            print(i)
        ```
        """,
    ),
    _card(
        "hata sonsuz dongu",
        "Sonsuz döngü (program donuyor, bitmiyor)",
        ("sonsuz dongu", "infinite loop", "dongu bitmiyor", "dongu durmuyor"),
        r"""
        **Neden:** Döngünün bitiş koşulu hiçbir zaman sağlanmıyor. Sık sebepler: `while` içinde sayacı artırmayı unutmak; koşulda yanlış değişken; ondalık sayıyı tam eşitlikle sınamak (`while x != 1.0: x += 0.1` asla tam 1.0 olmaz); işaretsiz sayıyla geriye saymak (`for (unsigned i = n; i >= 0; i--)` — koşul her zaman doğru); gezilen listeye döngü içinde eleman eklemek; `break` koşulunun hiç oluşmaması (ör. beklenen girdi hiç gelmiyor).

        **Çözüm:**
        1. Programı durdur: terminalde **Ctrl + C**; hata ayıklayıcıda "Pause" ile döngünün tam yerini gör.
        2. Döngü içinde sayacı ve koşul değişkenlerini yazdır.
        3. Koşulu her turda **değişen** bir şeye bağla; ondalıklarda `<` / `>` kullan.
        4. Güvenlik sınırı koy: azami tur sayısı (`for deneme in range(1000):`).
        5. Listeyi değiştirmen gerekiyorsa kopyası üzerinde gez.

        **Örnek:** `i = 0; while i < 10: print(i)` → döngüye `i += 1` eklenmezse bitmez.
        """,
    ),
    _card(
        "hata nan",
        "NaN (Not a Number) sonucu",
        ("nan", "not a number", "nan sonucu", "nan hatasi", "isnan"),
        r"""
        **Neden:** Tanımsız bir sayısal işlem "sayı değil" değeri üretti ve NaN bulaştığı her hesaba yayılır. JavaScript'te sık: `undefined + 1`, `parseInt("abc")`, `Number("12a")`, boş dizinin ortalaması (`0 / 0`), metin içeren alanla matematik. Kayan noktada genel olarak `0/0`, `∞ − ∞`, `0 × ∞` ve negatif sayının karekökü NaN verir (Python'da ise `0/0` ve `math.sqrt(-1)` hata fırlatır; NumPy NaN üretir).

        **Çözüm:**
        1. NaN'ın **ilk** oluştuğu yeri bulmak için ara değerleri yazdır; sonuçta değil kaynakta düzelt.
        2. Girdiyi dönüştürüp doğrula: `const n = Number(girdi); if (Number.isNaN(n)) { ... }`
        3. Karşılaştırmada dikkat: `NaN === NaN` **false** döner; `Number.isNaN(x)` (JS) ya da `math.isnan(x)` (Python) kullan. JS'teki global `isNaN("abc")` önce dönüştürdüğü için `true` verir.
        4. Bölmeden önce paydanın 0 olmadığını kontrol et.
        """,
    ),
    _card(
        "hata float karsilastirma",
        "Ondalık sayıları == ile karşılaştırma hatası (float eşitliği)",
        ("floating point comparison", "float karsilastirma", "kayan nokta karsilastirma", "float esitlik",
         "float esitligi", "ondalik karsilastirma hatasi", "0 30000000000000004"),
        r"""
        **Neden:** Bilgisayarlar ondalık sayıları ikili tabanda (IEEE 754) saklar; `0.1`, `0.2` gibi değerler tam temsil edilemez ve küçük yuvarlama hataları birikir. Bu yüzden `0.1 + 0.2 == 0.3` Python'da `False`, JavaScript'te `false` verir (`0.1 + 0.2` = `0.30000000000000004`). Bu bir dil hatası değil, kayan nokta aritmetiğinin doğasıdır.

        **Çözüm:**
        1. Eşitliği toleransla sına: Python `math.isclose(a, b)`; genel kalıp `abs(a - b) <= tolerans`.
        2. Para gibi kesinlik gereken yerlerde ondalık tür kullan: Python `Decimal("0.1")`, Java `new BigDecimal("0.1")` (metinden oluştur), C# `decimal`; ya da tutarları kuruş cinsinden tam sayı olarak tut.
        3. Döngü koşullarında `==` / `!=` yerine `<` / `>` kullan.
        4. Gösterirken yuvarla (`round(x, 2)`, `x.toFixed(2)`) ama hesaplarda yuvarlanmış metni kullanma.

        **Örnek:** `math.isclose(0.1 + 0.2, 0.3)` → `True`
        """,
    ),
    _card(
        "hata memory leak",
        "FATAL ERROR: JavaScript heap out of memory — bellek sızıntısı (memory leak) belirtileri",
        ("memory leak hatasi", "memory leak bug", "bellek sizintisi hatasi", "bellek sizintisi bulma",
         "javascript heap out of memory", "reached heap limit"),
        r"""
        **Neden:** Artık gerekmeyen bellek serbest bırakılmıyor; kullanım zamanla artar, program yavaşlar ve sonunda çöker (Node'da `FATAL ERROR: ... JavaScript heap out of memory`, Java'da `OutOfMemoryError`, Linux'ta `Killed`). Çöp toplayıcılı dillerde sızıntı, **hâlâ referans tutulan** nesneler demektir: büyüyüp hiç temizlenmeyen global liste, sözlük ya da önbellek; kaldırılmayan olay dinleyicileri; temizlenmeyen `setInterval`; büyük nesneleri tutan kapanışlar (closure). C/C++'ta `malloc`/`new` sonrası `free`/`delete` unutmak.

        **Çözüm:**
        1. Ölç: bellek kullanımını zaman içinde izle (Görev Yöneticisi, `top`, tarayıcının Performance Monitor'ü).
        2. İki **heap snapshot** alıp karşılaştır: Chrome DevTools → Memory; Python `tracemalloc`; Java VisualVM ya da Eclipse MAT.
        3. C/C++: `valgrind --leak-check=full ./app` ya da `-fsanitize=address` (LeakSanitizer).
        4. Önbellekleri sınırla (`functools.lru_cache(maxsize=256)`), dinleyicileri ve zamanlayıcıları kaldır (`removeEventListener`, `clearInterval`, React effect temizleme fonksiyonu).
        5. Node'da `--max-old-space-size` ile sınırı artırmak sorunu yalnızca erteler.
        """,
    ),
    _card(
        "hata race condition",
        "Race condition hatası — bazen doğru, bazen yanlış sonuç",
        ("race condition hatasi", "race condition bug", "data race", "warning data race", "flaky test"),
        r"""
        **Neden:** Sonuç, iş parçacıklarının ya da async işlemlerin hangi sırayla çalıştığına bağlı. Belirtiler: ara sıra yanlış toplam, kaybolan güncellemeler, yalnızca yük altında ya da CI'da patlayan "flaky" testler. Tipik: birden çok iş parçacığının `sayac += 1` yapması (oku-değiştir-yaz atomik değildir; Python'da GIL varken bile); "önce kontrol et, sonra yap" (dosya var mı → oluştur, kayıt var mı → ekle); JS'te iki isteğin yanıtlarının ters sırayla gelip eski verinin yenisinin üstüne yazması.

        **Çözüm:**
        1. Paylaşılan değişebilir durumu azalt; mümkünse mesajlaşma (kuyruk, kanal) kullan.
        2. Kritik bölgeyi kilitle: Python `threading.Lock`, Java `synchronized` / `AtomicInteger`, C++ `std::mutex` / `std::atomic`, Go `sync.Mutex`.
        3. Veritabanında atomik işlem kullan: `UPDATE t SET n = n + 1`, benzersizlik kısıtı, `SELECT ... FOR UPDATE`.
        4. Araçlarla yakala: Go `go test -race`, C/C++ `-fsanitize=thread`.
        5. Eski async yanıtları yok say ya da önceki isteği `AbortController` ile iptal et.
        """,
    ),
    _card(
        "hata mojibake",
        "Bozuk Türkçe karakterler (mojibake): Ã¼, ÅŸ, Ä±, �",
        ("mojibake", "bozuk karakter", "turkce karakter bozuk", "turkce karakterler bozuk", "karakter kodlama hatasi",
         "encoding hatasi"),
        r"""
        **Neden:** Metin bir kodlamayla yazılıp başka bir kodlamayla okunmuş. En yaygını, **UTF-8** baytlarının Windows-1252/Latin-1 sanılmasıdır: `ü` → `Ã¼`, `ç` → `Ã§`, `ş` → `ÅŸ`, `ğ` → `ÄŸ`, `ı` → `Ä±`. Tersi (cp1254 metni UTF-8 diye okumak) `�` (U+FFFD) karakterleri üretir. Sık kaynaklar: dosyanın kaydedildiği kodlama; HTML'de eksik `charset`; veritabanı ya da bağlantı karakter seti (MySQL'in eski `utf8`'i 3 baytlıktır, emoji için `utf8mb4` gerekir); Excel'in BOM'suz UTF-8 CSV'yi ANSI sanması; Windows konsolunun kod sayfası.

        **Çözüm:**
        1. Her katmanda UTF-8: dosyaları UTF-8 kaydet, HTML'de `<meta charset="utf-8">`, HTTP'de `Content-Type: text/html; charset=utf-8`.
        2. MySQL'de tablo ve bağlantı için `utf8mb4` (`SET NAMES utf8mb4`).
        3. Excel'e gidecek CSV'yi BOM'lu yaz: Python `encoding="utf-8-sig"`.
        4. Konsol: `chcp 65001`, Python için `PYTHONUTF8=1`.
        5. Zaten bozulmuş metni kurtar (yalnızca cp1252 karışıklığında): `s.encode("cp1252").decode("utf-8")`.
        """,
    ),
]
