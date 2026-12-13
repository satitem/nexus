"""tests/test_codegen.py — nexus.codegen: dil/görev algılama, yönlendirme, döngüler, takip, tahmin.

Testler yalnızca yüklü dil paketlerine dayanır: yüklü olmayan bir dile ait satır atlanır
(subTest içinde skip). "Yalnızca python yüklü" durumu da `OnlyPythonTest` ile sınanır.
Ağ yok, dosya bırakılmaz; araç zinciri çalıştıran tek test, python yoksa atlanır.
"""

from __future__ import annotations

import os
import re
import shutil
import tempfile
import time
import unittest
from typing import List, Optional, Tuple
from unittest import mock

from nexus import codegen, langs, runner
from nexus.artifacts import Reply
from nexus.codegen import LoopSpec

_TMP = ""


def setUpModule() -> None:
    global _TMP
    _TMP = tempfile.mkdtemp(prefix="nexus-test-codegen-")
    os.environ["NEXUS_OUT"] = _TMP


def tearDownModule() -> None:
    os.environ.pop("NEXUS_OUT", None)
    shutil.rmtree(_TMP, ignore_errors=True)


def _have(*keys: str) -> bool:
    return all(langs.get(k) is not None for k in keys)


def _route(text: str, state: Optional[dict] = None) -> Tuple[Optional[Reply], dict]:
    st: dict = {} if state is None else state
    return codegen.handle(text, st), st


# --------------------------------------------------------------------------
# Yönlendirme tablosu: mesaj -> (dil(ler), tür, anahtar)
#   dil: tek anahtar, demet (sıralı dil listesi), () (dil yok) ya da "*" (herhangi)
#   tür: task | loop | syntax | extra | card | pitfalls | compare | list | run | guess | all | unknown
# --------------------------------------------------------------------------
ROUTES: List[Tuple[str, Tuple[object, str, str]]] = [
    ("python'da fibonacci yaz", ("python", "task", "fibonacci")),
    ("asal sayı bulan program yaz", ("python", "task", "primes")),
    ("fibonacci kodu yaz", ("python", "task", "fibonacci")),
    ("merhaba dünya programı", ("python", "task", "hello")),
    ("ilk programım", ("python", "task", "hello")),
    ("pythonda faktöriyel", ("python", "task", "factorial")),
    ("python dosya okuma", ("python", "task", "file")),
    ("python print", ("python", "task", "hello")),
    ("rust'ta for döngüsü", ("rust", "syntax", "dongu_for")),
    ("rust ile dosya okuma", ("rust", "task", "file")),
    ("rustta fizzbuzz", ("rust", "task", "fizzbuzz")),
    ("rust'ta fonksiyon tanımlama", ("rust", "syntax", "fonksiyon")),
    ("java sınıf örneği", ("java", "task", "class")),
    ("javayla ikili arama", ("java", "task", "binsearch")),
    ("c# hata yakalama kodu", ("csharp", "task", "error")),
    ("c# oyun döngüsü", ("csharp", "extra", "game_loop")),
    ("go asal sayılar", ("go", "task", "primes")),
    ("goyla ebob", ("go", "task", "gcd")),
    ("go'da 1'den 100'e kadar çift sayıları yazdır", ("go", "loop", "loop_print")),
    ("kotlin ile 1-50 arası 3'e bölünenlerin toplamı", ("kotlin", "loop", "loop_sum")),
    ("kotlinle palindrom", ("kotlin", "task", "palindrome")),
    ("kotlin'de for döngüsü nasıl yazılır", ("kotlin", "syntax", "dongu_for")),
    ("5 ile 20 arasındaki tek sayılar python", ("python", "loop", "loop_print")),
    ("1'den 100'e kadar 3 ve 5'e bölünen sayıları topla", ("python", "loop", "loop_sum")),
    ("1 ile 10 arasındaki sayıların toplamı", ("python", "loop", "range_sum")),
    ("python'da 1'den 10'a kadar ekrana yazdır", ("python", "loop", "range_print")),
    ("from 1 to 10 print even numbers in rust", ("rust", "loop", "loop_print")),
    ("between 1 and 20 odd numbers sum in go", ("go", "loop", "loop_sum")),
    ("swift sözlük", ("swift", "syntax", "sozluk")),
    ("python ile http isteği", ("python", "extra", "http_get")),
    ("python json dosyası okuma", ("python", "extra", "json")),
    ("javascript async örnek", ("javascript", "extra", "async")),
    ("javascript'te for döngüsü", ("javascript", "syntax", "dongu_for")),
    ("node ile web sunucusu", ("javascript", "extra", "web_server")),
    ("typescript ile kelime sayma", ("typescript", "task", "wordcount")),
    ("typescript'te interface nasıl yazılır", ("typescript", "syntax", "sinif")),
    ("c++'ta sıralama", ("cpp", "task", "sort")),
    ("C'de merhaba dünya", ("c", "task", "hello")),
    ("c dilinde ters çevirme", ("c", "task", "reverse")),
    ("php'de json", ("php", "extra", "json")),
    ("ruby ile regex", ("ruby", "extra", "regex")),
    ("dart'ta while döngüsü", ("dart", "syntax", "dongu_while")),
    ("lua'da fonksiyon", ("lua", "syntax", "fonksiyon")),
    ("luau ile oyun döngüsü", ("luau", "extra", "game_loop")),
    ("gdscript 3d", ("gdscript", "extra", "3d")),
    ("godot'ta oyun döngüsü", ("gdscript", "extra", "game_loop")),
    ("r'da fibonacci", ("r", "task", "fibonacci")),
    ("julia'da asal sayılar", ("julia", "task", "primes")),
    ("perl ile kelime sayma", ("perl", "task", "wordcount")),
    ("scala'da sınıf örneği", ("scala", "task", "class")),
    ("elixir ile json", ("elixir", "extra", "json")),
    ("clojure'da faktöriyel", ("clojure", "task", "factorial")),
    ("f# ile hata yakalama", ("fsharp", "task", "error")),
    ("nim dilinde merhaba dünya", ("nim", "task", "hello")),
    ("vb.net ile dosya okuma", ("vbnet", "task", "file")),
    ("fortran'da palindrom", ("fortran", "task", "palindrome")),
    ("pascal'da faktöriyel", ("pascal", "task", "factorial")),
    ("assembly'de merhaba dünya", ("assembly", "task", "hello")),
    ("sql ile fibonacci", ("sql", "task", "fibonacci")),
    ("bash ile fizzbuzz", ("bash", "task", "fizzbuzz")),
    ("powershell'de while döngüsü", ("powershell", "syntax", "dongu_while")),
    ("batch'te merhaba dünya", ("batch", "task", "hello")),
    ("goroutine örneği", ("go", "extra", "async")),
    ("python'da sınıf nasıl yazılır", ("python", "syntax", "sinif")),
    ("python'da liste nedir", ("python", "syntax", "liste")),
    ("python'da yorum satırı", ("python", "syntax", "yorum")),
    ("python ve rust'ta fibonacci", (("python", "rust"), "task", "fibonacci")),
    ("rust nedir", ("rust", "card", "rust")),
    ("kotlin nedir", ("kotlin", "card", "kotlin")),
    ("python nedir", ("python", "card", "python")),
    ("haskell hakkında bilgi ver", ("haskell", "card", "haskell")),
    ("zig dilini anlat", ("zig", "card", "zig")),
    ("rust biliyor musun", ("rust", "card", "rust")),
    ("javascript", ("javascript", "card", "javascript")),
    ("python hakkında yorum", ("python", "card", "python")),
    ("python tuzakları", ("python", "pitfalls", "python")),
    ("python'da dikkat edilecekler", ("python", "pitfalls", "python")),
    ("python ve rust farkı", (("python", "rust"), "compare", "")),
    ("java mı kotlin mi", (("java", "kotlin"), "compare", "")),
    ("go vs rust", (("go", "rust"), "compare", "")),
    ("c ile c++ karşılaştır", (("c", "cpp"), "compare", "")),
    ("python mu java mı öğrenmeliyim", (("python", "java"), "compare", "")),
    ("hangi dilleri biliyorsun", ((), "list", "")),
    ("kaç dil biliyorsun", ((), "list", "")),
    ("desteklenen diller", ((), "list", "")),
    ("hangi programlama dillerini biliyorsun", ((), "list", "")),
    ("merhaba dünyayı tüm dillerde göster", ("*", "all", "hello")),
    ("fibonacci her dilde", ("*", "all", "fibonacci")),
    ("rust nasıl çalıştırılır", ("rust", "run", "rust")),
    ("go kodu nasıl derlenir", ("go", "run", "go")),
    ("python indir", ("python", "run", "python")),
    ("python'da hesap makinesi yaz", ("python", "unknown", "")),
    ("python ile hesap makinesi yaz", ("python", "unknown", "")),
    ("java ile hesap makinesi yaz", ("java", "unknown", "")),
    ("bu kod hangi dilde?\n```\nfn main() {\n    let mut x = 5;\n    println!(\"{}\", x);\n}\n```",
     ("rust", "guess", "rust")),
    ("bu hangi dil: <?php echo 'merhaba'; ?>", ("php", "guess", "php")),
    # kod dışı anlam engelleri gerçek kod isteklerini kesmemeli
    ("python'da yılan oyunu yaz", ("python", "extra", "game_loop")),
    ("ruby'de taş kağıt makas yaz", ("ruby", "unknown", "")),
    ("pascal'da birim testi", ("pascal", "extra", "unit_test")),
    ("dart'ta dosya oku", ("dart", "task", "file")),
    ("swift'te rastgele sayı", ("swift", "extra", "random")),
]

# Bu modüle ait OLMAYAN mesajlar: handle() None dönmeli.
#  - sohbet / kod dışı anlamlar (C vitamini, Java adası, Ruby taşı, SWIFT banka kodu, piton yılanı ...)
#  - devtools'a ait sayı araçları (fibonacci 30, 97 asal mı, ebob 48 18 ...)
#  - aritmetik ve KB soruları, web sayfası (webgen), 3B (three_d), video istekleri
NOT_MINE: List[str] = [
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "teşekkürler", "c vitamini nedir",
    "vitamin c nedir", "go on", "let's go", "r harfi", "r harfi ile başlayan kelimeler",
    "c ile başlayan kelimeler", "java adası nerede", "kotlin adası", "java kahvesi",
    "swift kodu ile para gönder", "swift kodu nedir", "taylor swift şarkıları", "ruby taşı",
    "ruby taşı nedir", "python yılanı zehirli mi", "piton yılanı ne yer", "dart oyunu kuralları",
    "rust oyunu sunucusu", "pascal kaç bar", "batch size nedir", "c# minör akoru", "go kart nerede",
    "plan c nedir", "usb c kablosu", "type c şarj", "elma nedir", "julia roberts filmleri",
    "sedye nedir", "ada nedir", "logo tasarla", "logo nedir", "ring nedir",
    "cs oyunu", "elma armut vb. meyveler", "gemi battı mı", "12*(3+4)", "200'ün %15'i",
    "kürenin hacmi", "küp nedir", "fibonacci 30", "30. fibonacci sayısı", "97 asal mı",
    "ebob 48 18", "ekok 4 6", "fibonacci nedir", "faktöriyel nedir",
    "nesne yönelimli programlama nedir", "sıralama algoritmaları nedir", "html ile hesap makinesi",
    "hesap makinesi sitesi yap", "javascript ile yılan oyunu", "tarayıcıda çalışan xox oyunu",
    "javascript ile hesap makinesi yaz", "python'da web sitesi yap", "3d küp yap",
    "kırmızı küre modelle", "dönen küp videosu", "gün batımı gif'i yap", "internette ara: rust",
    "web sitesi nasıl yapılır", "react nedir", "NullPointerException nedir", "404 ne demek",
    "port 443", "base64 kodla: x", "5 km kaç mil", "kaç kelime biliyorsun",
    "merhaba nasıl yazılır", "anagram: kitap", "hangi dilleri konuşuyorsun",
    "1-100 arası rastgele sayı", "2024-01-01 ile 2024-12-31 arası kaç gün",
    "metni ters çevir: merhaba", "satırları sırala: b a", "kelime say: elma armut", "merhaba dünya",
    "hello", "hello world", "1 ile 10 arasında bir sayı tut", "python 3.12'den 3.8'e kadar ne değişti",
    "bu hangi dil", "uuid üret", "zar at", "yazı tura", "godot nedir", "roblox nedir",
    "roblox oyunları", "godot engine hakkında bilgi", "3d web sitesi yap",
    "3 boyutlu sahne olan bir sayfa", "stl olarak dişli çark", "bir masa ve dört sandalye 3d",
    "3d küp animasyonu", "vikipedi python", "https://www.python.org sayfasını oku",
    "internette ara: rust dili", "python web sitesi",
]


class RoutingTest(unittest.TestCase):
    def test_table_is_big_enough(self) -> None:
        self.assertGreaterEqual(len(ROUTES) + len(NOT_MINE), 80)
        self.assertGreaterEqual(len(NOT_MINE), 40)

    def test_routes(self) -> None:
        with mock.patch.object(runner, "toolchain_for", return_value=None):
            for text, (want_langs, kind, key) in ROUTES:
                with self.subTest(text=text):
                    need = [want_langs] if isinstance(want_langs, str) and want_langs != "*" else (
                        list(want_langs) if isinstance(want_langs, tuple) else [])
                    if need and not _have(*need):
                        self.skipTest(f"paket yüklü değil: {need}")
                    reply, st = _route(text)
                    self.assertIsNotNone(reply, f"None döndü: {text!r}")
                    assert reply is not None
                    self.assertEqual(reply.source, "codegen")
                    self.assertTrue(reply.text.strip())
                    intent = st.get("codegen.intent") or {}
                    self.assertEqual(intent.get("kind"), kind, f"{text!r}: {intent}")
                    if key:
                        self.assertEqual(intent.get("key"), key, f"{text!r}: {intent}")
                    if want_langs != "*":
                        self.assertEqual(list(intent.get("langs", [])), need, f"{text!r}: {intent}")

    def test_not_mine(self) -> None:
        for text in NOT_MINE:
            with self.subTest(text=text):
                self.assertIsNone(codegen.handle(text, {}), text)

    def test_not_mine_with_state(self) -> None:
        # Bir kod yanıtından sonra da sohbet mesajları ele geçirilmemeli.
        st: dict = {}
        codegen.handle("python'da fibonacci yaz", st)
        for text in ("merhaba", "teşekkürler", "go on", "c vitamini nedir", "bugün hava nasıl",
                     "97 asal mı", "12*(3+4)", "ruby taşı"):
            with self.subTest(text=text):
                self.assertIsNone(codegen.handle(text, st), text)

    def test_bad_inputs(self) -> None:
        for bad in ("", "   ", None, 123, "\n\n"):
            with self.subTest(bad=bad):
                self.assertIsNone(codegen.handle(bad, {}))  # type: ignore[arg-type]
        self.assertIsNone(codegen.handle("merhaba", None))
        r = codegen.handle("python'da fibonacci yaz", None)   # state olmadan da çalışır
        self.assertIsNotNone(r)

    def test_speed_and_long_input(self) -> None:
        t0 = time.perf_counter()
        for _ in range(5):
            for text, _exp in ROUTES[:20]:
                codegen.handle(text, {})
        self.assertLess(time.perf_counter() - t0, 10.0)
        long_text = "python'da fibonacci yaz " + ("lorem ipsum " * 5000)
        t0 = time.perf_counter()
        codegen.handle(long_text, {})
        self.assertLess(time.perf_counter() - t0, 5.0)


class DetectTest(unittest.TestCase):
    def keys(self, text: str) -> List[str]:
        return [p.key for p in codegen.detect_languages(text)]

    def test_strong_and_suffixes(self) -> None:
        self.assertEqual(self.keys("python'da fibonacci"), ["python"])
        self.assertEqual(self.keys("pythonda liste"), ["python"])
        if _have("rust"):
            self.assertEqual(self.keys("rustta döngü"), ["rust"])
        if _have("java"):
            self.assertEqual(self.keys("javayla sınıf"), ["java"])
        if _have("kotlin"):
            self.assertEqual(self.keys("kotlinle liste"), ["kotlin"])
        if _have("go"):
            self.assertEqual(self.keys("goyla asal sayılar"), ["go"])

    def test_longest_match_and_no_inner_match(self) -> None:
        if _have("javascript"):
            self.assertEqual(self.keys("javascript ile döngü"), ["javascript"])
            self.assertEqual(self.keys("java script ile döngü"), ["javascript"])
        if _have("cpp", "csharp"):
            self.assertEqual(self.keys("c++ ve c# farkı"), ["cpp", "csharp"])
        if _have("vbnet"):
            self.assertEqual(self.keys("visual basic ile dosya okuma"), ["vbnet"])
        self.assertEqual(self.keys("escalate the issue"), [])
        self.assertEqual(self.keys("objective-c nedir"), ["objectivec"])   # 1.8.0'dan beri dil paketi

    def test_weak_aliases_need_context(self) -> None:
        for text in ("c vitamini", "vitamin c", "go on", "r harfi", "plan c", "usb c kablosu"):
            with self.subTest(text=text):
                self.assertEqual(self.keys(text), [])
        if _have("c"):
            self.assertEqual(self.keys("C'de printf"), ["c"])
            self.assertEqual(self.keys("c dilinde dizi"), ["c"])
            self.assertEqual(self.keys("c fibonacci yaz"), ["c"])
        if _have("go"):
            self.assertEqual(self.keys("go'da döngü"), ["go"])
            self.assertEqual(self.keys("go ile web sunucusu"), ["go"])
        if _have("go", "rust"):
            self.assertEqual(self.keys("go vs rust"), ["go", "rust"])

    def test_detect_language(self) -> None:
        self.assertIsNone(codegen.detect_language("merhaba"))
        p = codegen.detect_language("python ile json")
        self.assertIsNotNone(p)
        self.assertEqual(p.key, "python")  # type: ignore[union-attr]

    def test_detect_task(self) -> None:
        table = {
            "fibonacci": "fibonacci", "asal sayıları bul": "primes", "metni ters çevir": "reverse",
            "palindrom mu": "palindrome", "dosyaya yaz": "file", "hata yakalama": "error",
            "ebob": "gcd", "ikili arama": "binsearch", "faktöriyel hesapla": "factorial",
            "fizz buzz": "fizzbuzz", "kelime sayma": "wordcount", "sınıf örneği": "class",
            "küçükten büyüğe sırala": "sort", "merhaba dünya": "hello",
        }
        for text, want in table.items():
            with self.subTest(text=text):
                self.assertEqual(codegen.detect_task(text), want)
        for text in ("merhaba", "bubble sort", "kabarcık sıralama nedir", "bugün hava nasıl", ""):
            with self.subTest(text=text):
                self.assertIsNone(codegen.detect_task(text))


class LoopTest(unittest.TestCase):
    CASES: List[Tuple[str, Optional[Tuple[int, int, object, str]]]] = [
        ("1'den 100'e kadar çift sayıları topla", (1, 100, ("mod", 2), "sum")),
        ("5 ile 20 arasındaki tek sayılar", (5, 20, ("notmod", 2), "print")),
        ("1-50 arası 3'e bölünenlerin toplamı", (1, 50, ("mod", 3), "sum")),
        ("1'den 100'e kadar 3 ve 5'e bölünen sayıları topla", (1, 100, ("and", ("mod", 3), ("mod", 5)), "sum")),
        ("hem 2'ye hem 5'e bölünen 1-100 arası sayıları topla", (1, 100, ("and", ("mod", 2), ("mod", 5)), "sum")),
        ("1 ile 30 arasındaki çift ve 3'e bölünen sayılar", (1, 30, ("and", ("mod", 2), ("mod", 3)), "print")),
        ("10 ile 30 arası 4'ün katlarını listele", (10, 30, ("mod", 4), "print")),
        ("1'den 50'ye kadar 7'ye bölünmeyen sayılar", (1, 50, ("notmod", 7), "print")),
        ("100'e kadar çift sayıları yazdır", (1, 100, ("mod", 2), "print")),
        ("-5'ten 5'e kadar sayıları yazdır", (-5, 5, None, "print")),
        ("1'den 1.000'e kadar sayıların toplamı", (1, 1000, None, "sum")),
        ("1den 10a kadar yazdır", (1, 10, None, "print")),
        ("1..10 arası sayıları yazdır", (1, 10, None, "print")),
        ("from 1 to 10 print even numbers", (1, 10, ("mod", 2), "print")),
        ("between 1 and 20 odd numbers sum", (1, 20, ("notmod", 2), "sum")),
        ("print multiples of 7 from 1 to 50", (1, 50, ("mod", 7), "print")),
        ("merhaba", None),
        ("1-100 arası rastgele sayı", None),
        ("2024-01-01 ile 2024-12-31 arası kaç gün", None),
        ("1'den 30'a kadar asal sayılar", None),
        ("10'dan 1'e kadar yazdır", None),
        ("1'den 2000000'a kadar topla", None),
        ("1'den 100'e kadar 3 veya 5'e bölünenleri topla", None),
        ("fibonacci 30", None),
        ("1 ile 10 arasında bir sayı tut", None),
        ("1'den 10'a kadar tek ve çift sayılar", None),
    ]

    def test_parse_table(self) -> None:
        for text, want in self.CASES:
            with self.subTest(text=text):
                got = codegen.parse_loop(text)
                if want is None:
                    self.assertIsNone(got)
                else:
                    self.assertIsNotNone(got)
                    assert got is not None
                    self.assertEqual((got.a, got.b, got.cond, got.mode), want)

    def test_template_choice(self) -> None:
        self.assertEqual(LoopSpec(1, 5).template, "range_print")
        self.assertEqual(LoopSpec(1, 5, None, "sum").template, "range_sum")
        self.assertEqual(LoopSpec(1, 5, ("mod", 2)).template, "loop_print")
        self.assertEqual(LoopSpec(1, 5, ("mod", 2), "sum").template, "loop_sum")

    def test_expected_matches_schema_param_tests(self) -> None:
        for tkey, a, b, cond, expected in langs.PARAM_TESTS:
            mode = "sum" if tkey.endswith("_sum") else "print"
            shown, count = codegen._loop_expected(LoopSpec(a, b, cond, mode), max_lines=1000)
            with self.subTest(case=(tkey, a, b, cond)):
                self.assertEqual(shown, expected)

    def test_render_in_every_pack(self) -> None:
        spec = LoopSpec(1, 100, ("and", ("mod", 3), ("mod", 5)), "sum")
        for pack in langs.all_packs():
            with self.subTest(lang=pack.key):
                code = langs.render_param(pack, spec.template, spec.a, spec.b, spec.cond)
                if code is None:
                    continue
                # Yalnızca gerçek yer tutucular aranır (@mod, @import, @Override gibi dil öğeleri serbest).
                self.assertIsNone(re.search(r"@(?:A|B|B1|COND|K|X|Y)@", code), code)
                self.assertTrue("100" in code or "101" in code, code)

    def test_loop_reply(self) -> None:
        r, st = _route("python'da 1'den 100'e kadar 3 ve 5'e bölünen sayıları topla")
        assert r is not None
        self.assertIn("```python", r.text)
        self.assertIn("315", r.text)
        last = st["codegen.last"]
        self.assertEqual(last["kind"], "loop")
        self.assertEqual(last["expected"], "315")
        self.assertNotIn("@", last["code"])
        self.assertEqual(r.artifacts[0].code, last["code"])

    def test_long_print_is_truncated(self) -> None:
        r, st = _route("python'da 1'den 500'e kadar sayıları yazdır")
        assert r is not None
        self.assertIn("toplam 500 satır", r.text)
        self.assertIsNone(st["codegen.last"]["expected"])

    def test_loop_errors(self) -> None:
        r, _ = _route("python'da 10'dan 1'e kadar yazdır")
        assert r is not None
        self.assertIn("küçükten büyüğe", r.text)
        r, _ = _route("python'da 1'den 2000000'a kadar topla")
        assert r is not None
        self.assertIn("1.000.000", r.text)
        r, _ = _route("1'den 100'e kadar 3 veya 5'e bölünenleri topla")
        assert r is not None
        self.assertIn("veya", r.text)


class ReplyFormatTest(unittest.TestCase):
    def test_task_reply_format(self) -> None:
        r, st = _route("python'da fibonacci yaz")
        assert r is not None
        pack = langs.get("python")
        assert pack is not None
        text = r.text
        self.assertIn("**Python — Fibonacci dizisi**", text)
        self.assertIn("```python\n" + pack.snippets["fibonacci"] + "\n```", text)
        self.assertIn("**Çalıştırma:** `python main.py` · **Dosya:** `main.py`", text)
        self.assertIn("**Beklenen çıktı:**\n```text\n0 1 1 2 3 5 8 13 21 34\n```", text)
        self.assertIn("/calistir", text)
        self.assertEqual(r.source, "codegen")
        self.assertEqual(len(r.artifacts), 1)
        art = r.artifacts[0]
        self.assertEqual((art.kind, art.lang, art.code), ("code", "python", pack.snippets["fibonacci"]))
        last = st["codegen.last"]
        self.assertEqual((last["lang"], last["kind"], last["key"]), ("python", "task", "fibonacci"))
        self.assertEqual(last["code"], pack.snippets["fibonacci"])
        self.assertEqual(last["expected"], "0 1 1 2 3 5 8 13 21 34")

    def test_notes_are_shown(self) -> None:
        r, _ = _route("python'da sıralama")
        assert r is not None
        self.assertIn(langs.get("python").notes["sort"], r.text)  # type: ignore[union-attr]

    def test_every_pack_every_task_renders(self) -> None:
        for pack in langs.all_packs():
            for key in langs.TASK_KEYS:
                with self.subTest(lang=pack.key, task=key):
                    text, arts, rec = codegen._task_section(pack, key)
                    self.assertTrue(text.startswith("**"))
                    if pack.has(key):
                        self.assertIn(pack.snippets[key], text)
                        self.assertIn(langs.expected_for(pack, langs.TASK_BY_KEY[key]), text)
                        self.assertEqual(rec["lang"], pack.key)  # type: ignore[index]

    def test_omitted_task_offers_close_language(self) -> None:
        import dataclasses
        base = langs.get("python")
        assert base is not None
        snippets = dict(base.snippets)
        snippets.pop("file")
        fake = dataclasses.replace(base, key="zzz", name="Zzz", snippets=snippets,
                                   omits={"file": "Bu dilde dosya erişimi yoktur."})
        text, arts, rec = codegen._task_section(fake, "file")
        self.assertIn("Bu dilde dosya erişimi yoktur.", text)
        self.assertIn("**Python**", text)
        self.assertEqual(rec["lang"], "python")  # type: ignore[index]
        self.assertEqual(arts[0].lang, "python")

    def test_unknown_task_is_honest(self) -> None:
        r, _ = _route("python'da hesap makinesi yaz")
        assert r is not None
        self.assertIn("hazır bir örneğim yok", r.text)
        self.assertIn("kullanıcıdan girdi alma", r.text)
        self.assertEqual(r.artifacts, [])
        self.assertNotIn("```", r.text)

    def test_card_reply(self) -> None:
        r, _ = _route("python nedir")
        assert r is not None
        pack = langs.get("python")
        assert pack is not None
        self.assertIn(pack.card[:60], r.text)
        self.assertIn("1991", r.text)
        self.assertIn("Guido van Rossum", r.text)
        self.assertIn("`python main.py`", r.text)
        self.assertIn(pack.pitfalls[0], r.text)
        self.assertNotIn(pack.pitfalls[3], r.text)   # kartta en fazla 3 tuzak

    def test_pitfalls_reply(self) -> None:
        r, _ = _route("python tuzakları")
        assert r is not None
        for p in langs.get("python").pitfalls:  # type: ignore[union-attr]
            self.assertIn(p, r.text)

    def test_compare_reply(self) -> None:
        if not _have("python", "rust"):
            self.skipTest("rust paketi yok")
        r, _ = _route("python ve rust farkı")
        assert r is not None
        self.assertIn("| Özellik | Python | Rust |", r.text)
        self.assertIn("Çıkış yılı", r.text)
        self.assertIn("**Kısaca:**", r.text)
        self.assertEqual(r.artifacts, [])

    def test_list_reply_and_table(self) -> None:
        packs = langs.all_packs()
        table = codegen.language_table()
        self.assertIn(f"{len(packs)} programlama dili", table)
        for p in packs:
            self.assertIn(f"| {p.name} |", table.replace("\\|", "|"))
        with_tc = codegen.language_table({"python": "python"})
        self.assertIn("Bu bilgisayarda", with_tc)
        self.assertIn("kurulu (`python`)", with_tc)
        r, _ = _route("hangi dilleri biliyorsun")
        assert r is not None
        self.assertEqual(r.text, table)

    def test_all_languages_reply(self) -> None:
        r, _ = _route("merhaba dünyayı tüm dillerde göster")
        assert r is not None
        have = [p for p in langs.all_packs() if p.has("hello")]
        for p in have:
            self.assertIn(f"**{p.name}**", r.text)
        self.assertEqual(len(r.artifacts), len(have))
        r, _ = _route("fibonacci her dilde")
        assert r is not None
        self.assertLessEqual(len(r.artifacts), 12)

    def test_run_info_reply(self) -> None:
        with mock.patch.object(runner, "toolchain_for", return_value="python"):
            r, _ = _route("python nasıl çalıştırılır")
        assert r is not None
        self.assertIn("kurulu (`python`)", r.text)
        self.assertIn("python main.py", r.text)
        with mock.patch.object(runner, "toolchain_for", return_value=None):
            r, _ = _route("python nasıl çalıştırılır")
        assert r is not None
        self.assertIn("bulunamadı", r.text)

    def test_turkish_characters_in_replies(self) -> None:
        r, _ = _route("python'da hesap makinesi yaz")
        assert r is not None
        self.assertTrue(any(ch in r.text for ch in "çğıöşüİ"))
        # "İ".lower() birleşik nokta (U+0307) üretir; Türkçe küçültme kullanılmalı
        with mock.patch.object(runner, "toolchain_for", return_value=None):
            for text, _exp in ROUTES:
                r, _ = _route(text)
                if r is not None:
                    with self.subTest(text=text):
                        self.assertNotIn("\u0307", r.text)
        r, _ = _route("python'da thread ile hesap makinesi yaz")
        assert r is not None
        self.assertNotIn("\u0307", r.text)
        text, _a, _r = codegen._syntax_section(langs.get("python"), "dongu_while")  # type: ignore[arg-type]
        self.assertIn("en büyük ortak bölen yaz", text)


class FollowUpTest(unittest.TestCase):
    def test_translate_flow(self) -> None:
        st: dict = {}
        codegen.handle("python'da fibonacci yaz", st)
        steps = [("bunu rust'a çevir", "rust"), ("peki javascript'te?", "javascript"),
                 ("c# versiyonu", "csharp"), ("aynısını go ile yaz", "go"), ("kotlin", "kotlin")]
        for text, lang in steps:
            with self.subTest(text=text):
                if not _have(lang):
                    continue
                r = codegen.handle(text, st)
                self.assertIsNotNone(r, text)
                last = st["codegen.last"]
                self.assertEqual((last["lang"], last["kind"], last["key"]), (lang, "task", "fibonacci"))
                self.assertEqual(last["code"], langs.get(lang).snippets.get("fibonacci") or last["code"])  # type: ignore[union-attr]

    def test_loop_follow_up(self) -> None:
        if not _have("go"):
            self.skipTest("go paketi yok")
        st: dict = {}
        codegen.handle("go'da 1'den 10'a kadar çift sayıları topla", st)
        self.assertEqual(st["codegen.last"]["lang"], "go")
        r = codegen.handle("peki python?", st)
        assert r is not None
        last = st["codegen.last"]
        self.assertEqual((last["lang"], last["kind"], last["key"]), ("python", "loop", "loop_sum"))
        self.assertEqual(last["expected"], "30")
        self.assertIn("range(1, 11)", last["code"])

    def test_card_follow_up(self) -> None:
        if not _have("rust", "go"):
            self.skipTest("rust/go paketi yok")
        st: dict = {}
        codegen.handle("rust nedir", st)
        codegen.handle("peki go?", st)
        self.assertEqual(st["codegen.intent"], {"kind": "card", "langs": ["go"], "key": "go"})

    def test_task_without_language_uses_last_language(self) -> None:
        if not _have("rust"):
            self.skipTest("rust paketi yok")
        st: dict = {}
        codegen.handle("rust'ta merhaba dünya yaz", st)
        codegen.handle("fibonacci kodu yaz", st)
        self.assertEqual(st["codegen.last"]["lang"], "rust")

    def test_no_stale_code_after_other_replies(self) -> None:
        if not _have("rust"):
            self.skipTest("rust paketi yok")
        st: dict = {}
        codegen.handle("python'da fibonacci yaz", st)
        codegen.handle("hangi dilleri biliyorsun", st)
        codegen.handle("peki rust?", st)
        self.assertEqual(st["codegen.intent"]["kind"], "card")
        self.assertEqual(st["codegen.last"]["lang"], "python")

    def test_hints_in_replies_route_back(self) -> None:
        # Yanıtlardaki örnek cümleler gerçekten çalışmalı.
        if not _have("go"):
            self.skipTest("go paketi yok")
        r, st = _route("python ve go farkı")
        assert r is not None
        self.assertIn("python'da ve go'da fibonacci", r.text)
        r, st = _route("python'da ve go'da fibonacci")
        self.assertEqual(st["codegen.intent"], {"kind": "task", "langs": ["python", "go"], "key": "fibonacci"})
        r, st = _route("python nedir")
        assert r is not None
        self.assertIn("python'da for döngüsü", r.text)
        r, st = _route("python'da for döngüsü")
        self.assertEqual(st["codegen.intent"]["kind"], "syntax")

    def test_translate_without_state(self) -> None:
        r, st = _route("bunu rust'a çevir" if _have("rust") else "bunu python'a çevir")
        assert r is not None
        self.assertIn("önce benden bir kod iste", r.text.lower())
        self.assertNotIn("codegen.last", st)

    def test_state_is_json_friendly(self) -> None:
        import json
        st: dict = {}
        codegen.handle("python'da 1'den 100'e kadar çift sayıları topla", st)
        restored = json.loads(json.dumps(st))   # web arayüzü durumu JSON'a çevirebilir
        r = codegen.handle("peki python?", restored)
        self.assertIsNotNone(r)
        self.assertEqual(restored["codegen.last"]["kind"], "loop")


class GuessTest(unittest.TestCase):
    def test_own_snippets_top1(self) -> None:
        total = hits = 0
        misses = []
        for pack in langs.all_packs():
            for key, code in pack.snippets.items():
                ranked = codegen.guess_language(code)
                total += 1
                if ranked and ranked[0][0] == pack.key:
                    hits += 1
                else:
                    misses.append((pack.key, key, ranked[:2]))
        self.assertGreater(total, 0)
        rate = hits / total
        self.assertGreaterEqual(rate, 0.85, f"top-1 {hits}/{total}; kaçanlar: {misses[:15]}")

    def test_shape(self) -> None:
        self.assertEqual(codegen.guess_language(""), [])
        self.assertEqual(codegen.guess_language("   "), [])
        ranked = codegen.guess_language("def f(x):\n    return x * 2\n\nprint(f(3))")
        self.assertEqual(ranked[0][0], "python")
        self.assertAlmostEqual(sum(v for _, v in ranked), 1.0, delta=0.02)
        self.assertEqual([v for _, v in ranked], sorted((v for _, v in ranked), reverse=True))

    def test_guess_reply(self) -> None:
        r, _ = _route("bu kod hangi dilde?\n```\nimport os\n\ndef main():\n    print(os.getcwd())\n```")
        assert r is not None
        self.assertIn("**Tahmin: Python**", r.text)
        r, _ = _route("bu kod hangi dilde: ???")
        assert r is not None
        self.assertIn("tanıyamadım", r.text)


class RunTest(unittest.TestCase):
    def _res(self, **kw: object) -> runner.RunResult:
        base = dict(ok=False, available=True, stdout="", stderr="", returncode=0, elapsed=0.25,
                    toolchain="python", command="python main.py", stage="", timed_out=False, message="")
        base.update(kw)
        return runner.RunResult(**base)  # type: ignore[arg-type]

    def test_formats(self) -> None:
        cases = [
            (self._res(ok=True, stdout="0 1 1 2\n"), "0 1 1 2", ["çalıştırıldı", "0,25 sn", "aynı"]),
            (self._res(ok=True, stdout="9\n"), "0 1 1 2", ["farklı", "Beklenen"]),
            (self._res(ok=True, stdout=""), None, ["çıktı üretmedi"]),
            (self._res(available=False, message="Go için kurulu bir araç zinciri bulunamadı."), None,
             ["çalıştırılamadı", "bulunamadı"]),
            (self._res(stage="compile", returncode=1, stderr="main.c:1: error: x", message="Derleme hatası."),
             None, ["derleme hatası", "main.c:1: error: x"]),
            (self._res(timed_out=True, stage="run", message="Süre sınırı aşıldı (10 sn); süreç sonlandırıldı."),
             None, ["süre sınırı aşıldı"]),
            (self._res(stage="run", returncode=3, stderr="Traceback ...", message="Program 3 çıkış koduyla bitti."),
             None, ["çalışma hatası", "3 çıkış kodu", "Traceback"]),
        ]
        for res, expected, needles in cases:
            with self.subTest(needles=needles):
                with mock.patch.object(runner, "run_code", return_value=res) as rc:
                    r = codegen.run_code_reply("python", "print(1)", expected=expected)
                rc.assert_called_once()
                self.assertEqual(r.source, "codegen")
                for n in needles:
                    self.assertIn(n.lower(), r.text.lower())

    def test_empty_code(self) -> None:
        self.assertIn("boş", codegen.run_code_reply("python", "  ").text)

    def test_run_last(self) -> None:
        self.assertIn("Henüz çalıştırılacak", codegen.run_last({}).text)
        self.assertIn("Henüz çalıştırılacak", codegen.run_last(None).text)
        st: dict = {}
        codegen.handle("python'da for döngüsü", st)
        with mock.patch.object(runner, "run_code") as rc:
            self.assertIn("söz dizimi parçası", codegen.run_last(st).text)
            rc.assert_not_called()
        codegen.handle("python ile pencere arayüz", st)
        self.assertEqual(st["codegen.last"]["key"], "gui")
        with mock.patch.object(runner, "run_code") as rc:
            self.assertIn("pencere", codegen.run_last(st).text)
            rc.assert_not_called()
        codegen.handle("python'da fibonacci yaz", st)
        res = self._res(ok=True, stdout="0 1 1 2 3 5 8 13 21 34\n")
        with mock.patch.object(runner, "run_code", return_value=res) as rc:
            text = codegen.run_last(st).text
        self.assertEqual(rc.call_args[0][0], "python")
        self.assertIn("aynı", text)

    def test_real_python_run(self) -> None:
        if runner.toolchain_for("python") is None:
            self.skipTest("python araç zinciri yok")
        st: dict = {}
        codegen.handle("python'da fibonacci yaz", st)
        r = codegen.run_last(st)
        self.assertIn("çalıştırıldı", r.text)
        self.assertIn("0 1 1 2 3 5 8 13 21 34", r.text)
        self.assertIn("aynı", r.text)


class OnlyPythonTest(unittest.TestCase):
    """Yalnızca python paketi yüklüyken de her şey çalışmalı."""

    def setUp(self) -> None:
        py = langs.get("python")
        assert py is not None
        table = {al: v for al, v in langs.alias_table().items() if v[0] == "python"}
        self.patches = [
            mock.patch.object(langs, "all_packs", lambda: [py]),
            mock.patch.object(langs, "keys", lambda: ["python"]),
            mock.patch.object(langs, "get", lambda key: py if key == "python" else None),
            mock.patch.object(langs, "alias_table", lambda: dict(table)),
            mock.patch.object(runner, "toolchain_for", return_value=None),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self) -> None:
        for p in reversed(self.patches):
            p.stop()

    def test_python_routes(self) -> None:
        for text, (want_langs, kind, key) in ROUTES:
            if want_langs not in ("python", ()):
                continue
            with self.subTest(text=text):
                r, st = _route(text)
                self.assertIsNotNone(r, text)
                self.assertEqual(st["codegen.intent"]["kind"], kind)

    def test_not_mine(self) -> None:
        for text in NOT_MINE:
            with self.subTest(text=text):
                self.assertIsNone(codegen.handle(text, {}), text)

    def test_other_languages_absent(self) -> None:
        self.assertEqual(codegen.detect_languages("rust'ta fibonacci"), [])
        self.assertIsNone(codegen.handle("rust nedir", {}))
        self.assertIn("1 programlama dili", codegen.language_table())
        r = codegen.handle("python'da asal sayılar", {})
        assert r is not None
        self.assertNotIn("Başka dil için", r.text)     # önerilecek başka dil yok
        r = codegen.handle("merhaba dünyayı tüm dillerde göster", {})
        assert r is not None
        self.assertEqual(len(r.artifacts), 1)

    def test_guess(self) -> None:
        py = langs.get("python")
        assert py is not None
        for code in py.snippets.values():
            self.assertEqual(codegen.guess_language(code)[0][0], "python")


if __name__ == "__main__":
    unittest.main()
