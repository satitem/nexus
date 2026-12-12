"""tests/test_devtools.py — nexus.devtools birim testleri (çevrimdışı, deterministik, hızlı).

Çalıştırma: PYTHONUTF8=1 python -B -m unittest tests.test_devtools -v
"""

from __future__ import annotations

import ast
import datetime as dt
import functools
import hashlib
import os
import random
import re
import shutil
import tempfile
import time
import unittest
import uuid
import zlib
from pathlib import Path
from unittest import mock

from nexus import devtools as D
from nexus.artifacts import Reply

TODAY = dt.date(2025, 1, 1)                  # Çarşamba
NOW = dt.datetime(2025, 1, 1, 8, 2)          # cron "sonraki çalışmalar" için
_TMP_OUT = None
_OLD_OUT = None


def setUpModule():
    global _TMP_OUT, _OLD_OUT
    _TMP_OUT = tempfile.mkdtemp(prefix="nexus-devtools-test-")
    _OLD_OUT = os.environ.get("NEXUS_OUT")
    os.environ["NEXUS_OUT"] = _TMP_OUT


def tearDownModule():
    if _OLD_OUT is None:
        os.environ.pop("NEXUS_OUT", None)
    else:
        os.environ["NEXUS_OUT"] = _OLD_OUT
    shutil.rmtree(_TMP_OUT, ignore_errors=True)


def ask(text, **extra):
    """detect() sabit tarih/saatle: (araç, yanıt) ya da None. Hatalar yutulmaz (detect yakalamaz)."""
    state = {"devtools.today": TODAY, "devtools.now": NOW}
    state.update(extra)
    return D.detect(text, state)


def tool(text):
    r = ask(text)
    return r[0] if r else None


def body(text, **extra):
    r = ask(text, **extra)
    if r is None:
        raise AssertionError(f"yanıt yok: {text!r}")
    return r[1]


class _Base(unittest.TestCase):
    def assertRoutes(self, table):
        """table: [(mesaj, araç adı, [yanıtta geçmesi gerekenler])]"""
        for msg, name, needles in table:
            with self.subTest(msg=msg):
                r = ask(msg)
                self.assertIsNotNone(r, msg)
                self.assertEqual(r[0], name, msg)
                for n in needles:
                    self.assertIn(n, r[1], msg)

    def assertNone(self, msgs):
        for m in msgs:
            with self.subTest(msg=m):
                self.assertIsNone(ask(m), m)


# ------------------------------------------------------------------ 1. sayı tabanları
class TestBases(_Base):
    def test_functions(self):
        self.assertEqual(D.convert_base(255), {"dec": "255", "bin": "11111111", "oct": "377", "hex": "FF"})
        self.assertEqual(D.parse_int("0xff"), 255)
        self.assertEqual(D.parse_int("0b1010"), 10)
        self.assertEqual(D.parse_int("-0o17"), -15)
        self.assertEqual(D.parse_int("ff", 16), 255)
        self.assertEqual(D.parse_int("1_000"), 1000)
        self.assertEqual(D.to_base(-5, 2), "-101")
        self.assertEqual(D.to_base(35, 36), "Z")
        self.assertEqual(D.convert_base("0", None)["bin"], "0")
        with self.assertRaises(D.DevToolError):
            D.parse_int("12a")
        with self.assertRaises(D.DevToolError):
            D.parse_int("102", 2)

    def test_routing(self):
        self.assertRoutes([
            ("255 ikilik", "bases", ["0b11111111", "`0xFF`", "1111 1111"]),
            ("0xff onluk", "bases", ["**255**"]),
            ("1010 ikilikten onluğa", "bases", ["**10**"]),
            ("255'i hex'e çevir", "bases", ["**0xFF**"]),
            ("42 binary", "bases", ["0b101010"]),
            ("42 octal", "bases", ["0o52"]),
            ("ff onaltılıktan onluğa", "bases", ["**255**"]),
            ("11111111 onluğa", "bases", ["**255**"]),
            ("255'i 2 tabanına çevir", "bases", ["0b11111111"]),
            ("-10 ikilik", "bases", ["-0b1010"]),
        ])

    def test_none(self):
        self.assertNone(["ikilik sistem nedir", "hex nedir", "5 bin lira", "binary nedir", "255"])


# ------------------------------------------------------------------ 2. bit işlemleri
class TestBitwise(_Base):
    def test_functions(self):
        self.assertEqual(D.bitwise(5, "&", 3), 1)
        self.assertEqual(D.bitwise(5, "|", 3), 7)
        self.assertEqual(D.bitwise(6, "xor", 3), 5)
        self.assertEqual(D.bitwise(1, "<<", 4), 16)
        self.assertEqual(D.bitwise(12, ">>", 2), 3)
        self.assertEqual(D.bitwise(5, "~"), -6)
        self.assertEqual(D.bitwise(-5, "&", 3), 3)
        with self.assertRaises(D.DevToolError):
            D.bitwise(1, "<<", -1)
        with self.assertRaises(D.DevToolError):
            D.bitwise(1, "<<", 100000)

    def test_routing(self):
        self.assertRoutes([
            ("5 & 3", "bitwise", ["= **1**", "0101", "0011"]),
            ("1 << 4", "bitwise", ["**16**"]),
            ("6 xor 3", "bitwise", ["**5**"]),
            ("~5", "bitwise", ["**-6**", "ikiye tümleyen"]),
            ("5 | 3", "bitwise", ["**7**"]),
            ("12 >> 2", "bitwise", ["**3**"]),
            ("0xff & 0x0f", "bitwise", ["**15**"]),
            ("bit 6 ^ 3", "bitwise", ["**5**"]),
        ])

    def test_none(self):
        # '2^10' üs alma olabilir; 've' sohbet olabilir; aritmetik başka yerde
        self.assertNone(["2^10", "5 ve 3", "a & b", "12*(3+4)", "10 % 3", "5 + 3"])


# ------------------------------------------------------------------ 3. base64
class TestBase64(_Base):
    def test_functions(self):
        self.assertEqual(D.b64_encode("metin"), "bWV0aW4=")
        self.assertEqual(D.b64_decode("bWV0aW4="), b"metin")
        self.assertEqual(D.b64_decode("bWV0aW4"), b"metin")            # dolgusuz
        self.assertEqual(D.b64_encode("ğ"), "xJ8=")
        self.assertEqual(D.b64_decode(D.b64_encode("şeker ÇİĞ", urlsafe=True)).decode("utf-8"), "şeker ÇİĞ")
        self.assertEqual(D.b64_decode("-_8="), b"\xfb\xff")              # URL-güvenli alfabe
        for bad in ("!!!", "", "a"):
            with self.subTest(bad=bad), self.assertRaises(D.DevToolError):
                D.b64_decode(bad)

    def test_routing(self):
        self.assertRoutes([
            ("base64 kodla: metin", "base64", ["bWV0aW4="]),
            ("base64 çöz: bWV0aW4=", "base64", ["metin"]),
            ("base64'e çevir: Merhaba", "base64", ["TWVyaGFiYQ=="]),
            ("base64 decode aGVsbG8", "base64", ["hello"]),
            ("base64 kodla merhaba dünya", "base64", [D.b64_encode("merhaba dünya")]),
            ("base64 çöz: !!!", "base64", ["Geçersiz"]),
            ("base64 çöz: //8=", "base64", ["ff ff", "UTF-8"]),
            ("base 64 encode: test", "base64", ["dGVzdA=="]),
        ])

    def test_none(self):
        self.assertNone(["base64 nedir", "base64 ne işe yarar", "python'da base64 kodla"])


# ------------------------------------------------------------------ 4. URL kodlama
class TestUrl(_Base):
    def test_functions(self):
        self.assertEqual(D.url_encode("a b&c"), "a%20b%26c")
        self.assertEqual(D.url_encode("a b", plus=True), "a+b")
        self.assertEqual(D.url_encode("ğ"), "%C4%9F")
        self.assertEqual(D.url_decode("a%20b"), "a b")
        self.assertEqual(D.url_decode("a+b"), "a+b")
        self.assertEqual(D.url_decode("a+b", plus=True), "a b")
        self.assertEqual(D.url_decode(D.url_encode("ç?=&/ü")), "ç?=&/ü")

    def test_routing(self):
        self.assertRoutes([
            ("url kodla: a b&c", "url", ["a%20b%26c", "a+b%26c"]),
            ("url çöz: a%20b", "url", ["a b"]),
            ("urlencode a b", "url", ["a%20b"]),
            ("url decode: a+b%20c", "url", ["a+b c", "a b c"]),
            ("url encode: şehir", "url", ["%C5%9Fehir"]),
            ("urldecode %C3%A7", "url", ["ç"]),
        ])

    def test_none(self):
        # 'url: ...' web okuma isteği olabilir → webaccess
        self.assertNone(["url: https://example.com", "url nedir", "https://example.com/makale bunu özetle"])


# ------------------------------------------------------------------ 5. hash
class TestHash(_Base):
    def test_functions(self):
        self.assertEqual(D.hash_text("abc", "md5"), "900150983cd24fb0d6963f7d28e17f72")
        self.assertEqual(D.hash_text("abc", "sha1"), "a9993e364706816aba3e25717850c26c9cd0d89d")
        self.assertEqual(D.hash_text("abc", "sha256"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(D.hash_text("abc", "sha512"), hashlib.sha512(b"abc").hexdigest())
        self.assertEqual(D.hash_text("abc", "sha3-256"), hashlib.sha3_256(b"abc").hexdigest())
        self.assertEqual(D.hash_text("abc", "crc32"), "352441c2")
        self.assertEqual(D.hash_text("ş", "md5"), hashlib.md5("ş".encode("utf-8")).hexdigest())
        with self.assertRaises(D.DevToolError):
            D.hash_text("abc", "md6")

    def test_routing(self):
        self.assertRoutes([
            ("md5: abc", "hash", ["900150983cd24fb0d6963f7d28e17f72", "kırılmıştır"]),
            ("sha256 abc", "hash", ["ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"]),
            ("SHA-1: abc", "hash", ["a9993e364706816aba3e25717850c26c9cd0d89d"]),
            ("sha512: abc", "hash", [hashlib.sha512(b"abc").hexdigest()]),
            ("sha3-256: abc", "hash", [hashlib.sha3_256(b"abc").hexdigest()]),
            ("crc32: abc", "hash", ["352441c2"]),
            ("sha256 hash: merhaba dünya", "hash",
             [hashlib.sha256("merhaba dünya".encode("utf-8")).hexdigest()]),
        ])

    def test_none(self):
        self.assertNone(["md5 nedir", "sha256 ile md5 farkı", "md5 güvenli mi", "md5 hesaplayan fonksiyon yaz"])


# ------------------------------------------------------------------ 6. UUID / şifre / rastgele
_UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


class TestRandomTools(_Base):
    def test_functions(self):
        ids = D.uuid_list(3)
        self.assertEqual(len(ids), 3)
        self.assertTrue(all(uuid.UUID(x).version == 4 for x in ids))
        rng = random.Random(42)
        pw = D.gen_password(16, rng=rng)
        self.assertEqual(len(pw), 16)
        self.assertTrue(any(c.islower() for c in pw) and any(c.isupper() for c in pw))
        self.assertTrue(any(c.isdigit() for c in pw) and any(c in D._SYMBOLS for c in pw))
        self.assertTrue(D.gen_password(8, digits_only=True, rng=rng).isdigit())
        self.assertTrue(D.gen_password(12, symbols=False, rng=rng).isalnum())
        for bad in (3, 257):
            with self.subTest(bad=bad), self.assertRaises(D.DevToolError):
                D.gen_password(bad)
        vals = D.rand_ints(1, 6, 100, rng=rng)
        self.assertTrue(all(1 <= v <= 6 for v in vals))
        self.assertTrue(all(1 <= v <= 10 for v in D.rand_ints(10, 1, 20, rng=rng)))   # ters sınır
        self.assertTrue(all(1 <= v <= 20 for v in D.roll_dice(5, 20, rng=rng)))
        self.assertIn(D.coin_flip(rng=rng), ("Yazı", "Tura"))
        with self.assertRaises(D.DevToolError):
            D.roll_dice(1, 1)

    def test_routing(self):
        b = body("uuid üret")
        self.assertEqual(len(_UUID_RE.findall(b)), 1)
        self.assertEqual(len(_UUID_RE.findall(body("3 uuid üret"))), 3)
        self.assertEqual(len(_UUID_RE.findall(body("5 tane uuid"))), 5)
        self.assertEqual(tool("uuid"), "uuid")
        pw = re.search(r"```text\n(.+)\n```", body("16 karakter şifre üret")).group(1)
        self.assertEqual(len(pw), 16)
        pin = re.search(r"```text\n(.+)\n```", body("6 haneli pin üret")).group(1)
        self.assertTrue(pin.isdigit() and len(pin) == 6)
        self.assertEqual(tool("güçlü bir parola oluştur"), "password")
        n = int(re.search(r"\*\*(-?\d+)\*\*", body("1-100 arası rastgele sayı")).group(1))
        self.assertTrue(1 <= n <= 100)
        n = int(re.search(r"\*\*(-?\d+)\*\*", body("1 ile 6 arasında rastgele sayı")).group(1))
        self.assertTrue(1 <= n <= 6)
        self.assertIn("5 adet", body("rastgele 5 sayı 1-50"))
        self.assertEqual(tool("random number between 1 and 10"), "random")
        d = int(re.search(r"\*\*(\d+)\*\*", body("zar at")).group(1))
        self.assertTrue(1 <= d <= 6)
        self.assertIn("Toplam", body("2 zar at"))
        self.assertIn("d20", body("d20 at"))
        self.assertRegex(body("yazı tura"), r"\*\*(Yazı|Tura)\*\*")
        self.assertEqual(tool("yazı mı tura mı"), "coin")
        self.assertEqual(tool("para at"), "coin")

    def test_none(self):
        self.assertNone(["uuid nedir", "şifremi unuttum", "wifi şifresi ver", "parolamı nasıl değiştiririm",
                         "rastgele bir film öner", "zar oyunu kuralları", "para kazanmak istiyorum",
                         "para çevir", "rastgele"])


# ------------------------------------------------------------------ 7. JSON
class TestJson(_Base):
    def test_functions(self):
        self.assertEqual(D.json_pretty('{"a":1}'), '{\n  "a": 1\n}')
        self.assertEqual(D.json_pretty('{"c":"ç"}'), '{\n  "c": "ç"\n}')
        self.assertEqual(D.json_minify('{ "a" : [ 1 , 2 ] }'), '{"a":[1,2]}')
        with self.assertRaises(D.DevToolError) as cm:
            D.json_pretty('[1, 2')
        self.assertIn("Satır 1", str(cm.exception))
        with self.assertRaises(D.DevToolError):
            D.json_pretty('{"a": NaN}')
        with self.assertRaises(D.DevToolError) as cm:
            D.json_pretty('{\n  "a": 1\n  "b": 2\n}')
        self.assertIn("Satır 3", str(cm.exception))

    def test_routing(self):
        self.assertRoutes([
            ('json biçimlendir: {"a":1,"b":[1,2,{"c":"ç"}]}', "json", ['"c": "ç"', "geçerli"]),
            ('json doğrula: {"a":1,}', "json", ["geçersiz", "virgül", "Satır 1"]),
            ("json doğrula: {'a': 1}", "json", ["çift tırnak"]),
            ('json küçült: { "a" : [ 1 , 2 ] }', "json", ['{"a":[1,2]}']),
            ('bu json geçerli mi: {"a": NaN}', "json", ["NaN"]),
            ('json biçimlendir {"x": true}', "json", ['"x": true']),
            ('json doğrula:\n{\n  "a": 1\n  "b": 2\n}', "json", ["Satır 3", "','"]),
            ('json: {"a": 1, "a": 2}', "json", ["yinelenen anahtar"]),
            ('json biçimlendir:\n```json\n[1,2]\n```', "json", ["[\n  1,\n  2\n]"]),
        ])

    def test_none(self):
        self.assertNone(["json nedir", "json ile api nasıl yazılır", "json parse eden kod yaz"])


# ------------------------------------------------------------------ 8. regex
class TestRegex(_Base):
    def test_functions(self):
        r = D.regex_test(r"^a.*z$", "abcz")
        self.assertTrue(r["fullmatch"])
        self.assertEqual(r["first"]["span"], (0, 4))
        r = D.regex_test(r"(\d+)", "a1b22c333")
        self.assertEqual(r["count"], 3)
        self.assertEqual([t for _, t in r["all"]], ["1", "22", "333"])
        self.assertEqual(r["first"]["groups"], ("1",))
        r = D.regex_test(r"(?P<y>\d{4})", "yıl 2024")
        self.assertEqual(r["first"]["named"], {"y": "2024"})
        self.assertIsNone(D.regex_test("x", "abc")["first"])
        with self.assertRaises(D.DevToolError):
            D.regex_test("(a", "abc")
        with self.assertRaises(D.DevToolError):           # ReDoS koruması
            D.regex_test(r"(a+)+$", "a" * 40 + "b")
        self.assertTrue(D.regex_test("abc", "xABCx", flags=re.I)["first"])

    def test_routing(self):
        self.assertRoutes([
            ("regex: ^a.*z$ metin: abcz", "regex", ["evet", "konum 0–4"]),
            (r"regex: (\d+) metin: a1b22c333", "regex", ["Tüm eşleşmeler (3)", "`333`"]),
            (r"regex: (?P<yil>\d{4})-(?P<ay>\d{2}) metin: 2024-05", "regex", ["`yil` = `2024`"]),
            ("regex: (a metin: abc", "regex", ["Geçersiz desen", "`)`"]),
            ("regex: /ABC/i metin: xxabcxx", "regex", ["IGNORECASE", "konum 2–5"]),
            (r"regex: ^\w+@\w+\.com$", "regex", ["geçerli", "metin:"]),
            ("regex: (a+)+$ metin: " + "a" * 30 + "b", "regex", ["felaket geri izleme"]),
            ("regex: x metin: abc", "regex", ["Eşleşme yok"]),
        ])

    def test_none(self):
        self.assertNone(["regex nedir", "regex ile email doğrulama kodu yaz", "düzenli ifade nedir"])


# ------------------------------------------------------------------ 9. birim çevirme
class TestUnits(_Base):
    def test_functions(self):
        c = D.convert_unit
        self.assertAlmostEqual(c(5, "km", "mi"), 3.10685596, places=6)
        self.assertAlmostEqual(c(100, "F", "C"), 37.7777778, places=6)
        self.assertAlmostEqual(c(-40, "C", "F"), -40.0)
        self.assertAlmostEqual(c(300, "K", "C"), 26.85)
        self.assertAlmostEqual(c(1024, "MB", "GB"), 1.024)
        self.assertAlmostEqual(c(1, "GiB", "MB"), 1073.741824)
        self.assertAlmostEqual(c(90, "min", "h"), 1.5)
        self.assertAlmostEqual(c(60, "mph", "km/h"), 96.56064)
        self.assertAlmostEqual(c(1, "kn", "km/h"), 1.852)
        self.assertAlmostEqual(c(1, "lb", "g"), 453.59237)
        self.assertAlmostEqual(c(1, "inç", "cm"), 2.54)
        self.assertAlmostEqual(c(8, "bit", "B"), 1.0)
        with self.assertRaises(D.DevToolError):
            c(5, "km", "kg")
        with self.assertRaises(D.DevToolError):
            c(-500, "C", "K")

    def test_routing(self):
        self.assertRoutes([
            ("5 km kaç mil", "units", ["3,106856 mil"]),
            ("100 f kaç c", "units", ["37,777778 °C", "Formül"]),
            ("1024 mb kaç gb", "units", ["1,024 GB", "1 GiB"]),
            ("90 dakika kaç saat", "units", ["1,5 saat", "1 saat 30 dakika"]),
            ("5 km'yi mile çevir", "units", ["3,106856 mil"]),
            ("5 kilometreyi metreye çevir", "units", ["5000 m"]),
            ("1,5 ton kaç kg", "units", ["1500 kg"]),
            ("100 km/sa kaç m/s", "units", ["27,777778 m/s"]),
            ("37 derece kaç fahrenheit", "units", ["98,6 °F"]),
            ("mil kaç km", "units", ["1,609344 km"]),
            ("5km kaç mil", "units", ["mil"]),
            ("100°F kaç °C", "units", ["37,777778"]),
            ("1 hafta kaç saniye", "units", ["604.800 sn"]),
            ("5 km kaç kg", "units", ["Farklı türde"]),
        ])

    def test_none(self):
        self.assertNone(["5 km koştum", "saat kaç", "5 km mi", "4 gb ram yeterli mi", "2 saat sonra ara",
                         "100 lira", "10 dakika bekle", "2 kg elma kaç lira"])


# ------------------------------------------------------------------ 10. zaman damgası ve tarihler
class TestDates(_Base):
    def test_functions(self):
        self.assertEqual(D.parse_date("29.10.2025"), dt.date(2025, 10, 29))
        self.assertEqual(D.parse_date("2025-10-29"), dt.date(2025, 10, 29))
        self.assertEqual(D.parse_date("29 Ekim 2025"), dt.date(2025, 10, 29))
        self.assertEqual(D.parse_date("yarın", today=TODAY), dt.date(2025, 1, 2))
        self.assertIsNone(D.parse_date("merhaba"))
        with self.assertRaises(D.DevToolError):
            D.parse_date("2025-02-30")
        self.assertEqual(D.days_between(dt.date(2024, 1, 1), dt.date(2024, 12, 31)), 365)
        self.assertEqual(D.add_months(dt.date(2024, 1, 31), 1), dt.date(2024, 2, 29))
        self.assertEqual(D.add_months(dt.date(2024, 2, 29), 12), dt.date(2025, 2, 28))
        self.assertEqual(D.add_days(dt.date(2025, 1, 1), 100), dt.date(2025, 4, 11))
        self.assertEqual([D.is_leap(y) for y in (1900, 2000, 2023, 2024)], [False, True, False, True])
        self.assertEqual(D.weekday_tr(dt.date(2025, 10, 29)), "Çarşamba")
        self.assertEqual(D.weekday_tr(dt.date(1923, 10, 29)), "Pazartesi")
        info = D.timestamp_info(1700000000)
        self.assertEqual(info["utc"], "2023-11-14 22:13:20 UTC")
        self.assertTrue(info["tr"].startswith("15.11.2023 01:13:20"))
        self.assertEqual(D.date_to_timestamp(dt.datetime(2024, 1, 1, 12, 30)), 1704112200)
        self.assertEqual(D.date_to_timestamp(dt.datetime(2024, 1, 1, 12, 30), 3), 1704101400)

    def test_routing(self):
        self.assertRoutes([
            ("1700000000 timestamp", "dates", ["2023-11-14 22:13:20 UTC", "Salı"]),
            ("timestamp 1700000000000", "dates", ["milisaniye", "2023-11-14 22:13:20 UTC"]),
            ("2024-01-01 ile 2024-12-31 arası kaç gün", "dates", ["**365 gün**", "366 gün"]),
            ("01.01.2024 ile 31.12.2024 arasında kaç gün var", "dates", ["**365 gün**"]),
            ("2025-10-29 hangi gün", "dates", ["**Çarşamba**"]),
            ("29 Ekim 1923 hangi gün", "dates", ["**Pazartesi**"]),
            ("bugünden 100 gün sonra", "dates", ["11 Nisan 2025, Cuma"]),
            ("bugünden 30 gün önce", "dates", ["2 Aralık 2024"]),
            ("100 gün sonra hangi gün", "dates", ["11 Nisan 2025"]),
            ("2024-01-31'den 1 ay sonra", "dates", ["29 Şubat 2024", "kırpıldı"]),
            ("2025-12-31'e kaç gün var", "dates", ["**364 gün**"]),
            ("2024 artık yıl mı", "dates", ["Evet"]),
            ("1900 artık yıl mı", "dates", ["Hayır"]),
            ("2024-01-01 12:30 unix", "dates", ["1704112200", "1704101400"]),
            ("2025-02-30 hangi gün", "dates", ["Geçersiz tarih"]),
            ("1453-05-29 hangi gün", "dates", ["proleptik"]),
            ("yarın hangi gün", "dates", ["2 Ocak 2025, Perşembe"]),
        ])
        self.assertIn("1700000000", body("şimdi timestamp", **{"devtools.now_ts": 1700000000.5}))

    def test_none(self):
        self.assertNone(["3 gün sonra görüşürüz", "bugün hava nasıl", "yarın görüşürüz", "bugün günlerden ne",
                         "dün ne yaptın", "2024"])


# ------------------------------------------------------------------ 11. renkler
class TestColors(_Base):
    def test_functions(self):
        self.assertEqual(D.parse_color("#f80"), (255, 136, 0, None))
        self.assertEqual(D.parse_color("#FF880080")[:3], (255, 136, 0))
        self.assertEqual(D.rgb_to_hex(255, 136, 0), "#FF8800")
        self.assertEqual(D.rgb_to_hsl(255, 136, 0), (32, 100, 50))
        self.assertEqual(D.hsl_to_rgb(0, 100, 50), (255, 0, 0))
        self.assertEqual(D.parse_color("turuncu")[:3], (255, 165, 0))
        self.assertEqual(D.parse_color("kırmızı")[:3], (255, 0, 0))
        self.assertEqual(D.color_info("#ff0000")["css"], "red")
        self.assertGreaterEqual(len(D.CSS_COLORS), 30)
        self.assertGreaterEqual(len(D._TR_COLORS), 10)
        for bad in ("rgb(300,0,0)", "renksiz", "#ggg"):
            with self.subTest(bad=bad), self.assertRaises(D.DevToolError):
                D.parse_color(bad)

    def test_routing(self):
        self.assertRoutes([
            ("#ff8800 rgb", "color", ["**rgb(255, 136, 0)**", "hsl(32, 100%, 50%)"]),
            ("#ff8800", "color", ["#FF8800"]),
            ("#f80 renk", "color", ["#FF8800"]),
            ("rgb(255,136,0) hex", "color", ["**#FF8800**"]),
            ("hsl(32, 100%, 50%)", "color", ["#FF8800"]),
            ("kırmızı hex", "color", ["**#FF0000**", "`red`"]),
            ("mavi renk kodu", "color", ["#0000FF"]),
            ("lacivert hsl", "color", ["hsl(240, 100%, 25%)"]),
            ("tomato renk kodu", "color", ["#FF6347"]),
            ("rgb(300,0,0) hex", "color", ["0 ile 255"]),
        ])

    def test_none(self):
        self.assertNone(["kırmızı elma", "renk öner", "#123", "mavi gökyüzü", "en sevdiğin renk ne",
                         "kırmızı küre modelle"])


# ------------------------------------------------------------------ 12. HTTP durum kodları
_STANDARD_HTTP = [100, 101, 102, 103, 200, 201, 202, 203, 204, 205, 206, 207, 208, 226, 300, 301, 302, 303,
                  304, 305, 306, 307, 308, 400, 401, 402, 403, 404, 405, 406, 407, 408, 409, 410, 411, 412,
                  413, 414, 415, 416, 417, 418, 421, 422, 423, 424, 425, 426, 428, 429, 431, 451, 500, 501,
                  502, 503, 504, 505, 506, 507, 508, 510, 511]


class TestHttp(_Base):
    def test_table(self):
        for c in _STANDARD_HTTP:
            with self.subTest(code=c):
                info = D.http_status(c)
                self.assertIsNotNone(info)
                self.assertTrue(info["tr"] and info["detail"])
        self.assertEqual(D.http_status(404)["name"], "Not Found")
        self.assertIsNone(D.http_status(299))

    def test_routing(self):
        self.assertRoutes([
            ("404 ne demek", "http", ["Not Found", "Bulunamadı"]),
            ("http 502", "http", ["Bad Gateway"]),
            ("status 301", "http", ["Moved Permanently"]),
            ("500 hatası", "http", ["Internal Server Error"]),
            ("418 status code", "http", ["teapot"]),
            ("http 404 nedir", "http", ["Not Found"]),
            ("404 not found", "http", ["Not Found"]),
            ("4xx ne demek", "http", ["İstemci hatası"]),
            ("http 999", "http", ["100–599"]),
            ("429 hatası alıyorum", "http", ["Too Many Requests"]),
        ])

    def test_none(self):
        self.assertNone(["100 nedir", "http nedir", "404 sayfası tasarla", "internette ara: 404 hatası",
                         "https nedir", "404"])


# ------------------------------------------------------------------ 13. portlar
class TestPorts(_Base):
    def test_table(self):
        self.assertGreaterEqual(len({p for p, *_ in D.PORTS}), 40)
        self.assertEqual(D.port_lookup(443)[0][2], "HTTPS")
        self.assertEqual(D.service_ports("mysql")[0][0], 3306)
        self.assertEqual(D.service_ports("PostgreSQL")[0][0], 5432)
        self.assertEqual(D.port_lookup(1), [])

    def test_routing(self):
        self.assertRoutes([
            ("port 443", "port", ["HTTPS"]),
            ("ssh portu", "port", ["**22**"]),
            ("mysql hangi port", "port", ["3306"]),
            ("443 portu", "port", ["HTTPS"]),
            ("postgres portu kaç", "port", ["5432"]),
            ("redis default port", "port", ["6379"]),
            ("port 99999", "port", ["Geçersiz"]),
            ("port 12345", "port", ["kayıtlı portlar"]),
            ("minecraft portu", "port", ["25565"]),
        ])

    def test_none(self):
        self.assertNone(["portakal", "port nedir", "port forwarding nasıl yapılır", "pasaport başvurusu",
                         "dns nedir", "ssh nasıl bağlanırım"])


# ------------------------------------------------------------------ 14. ASCII / Unicode
class TestUnicode(_Base):
    def test_functions(self):
        self.assertEqual(D.char_info("A")["code"], 65)
        self.assertEqual(D.char_info("ş")["hex"], "U+015F")
        self.assertEqual(D.char_info("ş")["utf8"], "C5 9F")
        self.assertEqual(D.char_info("😀")["utf8"], "F0 9F 98 80")
        self.assertEqual(D.char_info("😀")["utf16"], "D83D DE00")
        self.assertEqual(D.char_info("\n")["name"], "LF")
        self.assertIn(" 65 41 A", D.ascii_table())
        with self.assertRaises(D.DevToolError):
            D.char_info("ab")

    def test_routing(self):
        self.assertRoutes([
            ("A ascii kodu", "unicode", ["**65**", "LATIN CAPITAL LETTER A"]),
            ("ascii 65", "unicode", ["`A`"]),
            ("65 ascii", "unicode", ["`A`"]),
            ("ş unicode", "unicode", ["U+015F", "C5 9F"]),
            ("U+1F600", "unicode", ["GRINNING FACE"]),
            ("a harfinin ascii kodu", "unicode", ["**97**"]),
            ("ascii: merhaba", "unicode", ["109"]),
            ("ascii tablosu", "unicode", ["126"]),
            ("U+110000", "unicode", ["Geçersiz"]),
            ("ascii 200", "unicode", ["ASCII 0–127"]),
        ])

    def test_none(self):
        self.assertNone(["ascii nedir", "ascii art yap", "unicode nedir", "ç", "ş harfi"])


# ------------------------------------------------------------------ 15. chmod
class TestChmod(_Base):
    def test_functions(self):
        self.assertEqual(D.chmod_info("755")["symbolic"], "rwxr-xr-x")
        self.assertEqual(D.chmod_info("0644")["symbolic"], "rw-r--r--")
        self.assertEqual(D.chmod_info("rw-r--r--")["octal"], "644")
        self.assertEqual(D.chmod_info("4755")["symbolic"], "rwsr-xr-x")
        self.assertEqual(D.chmod_info("1777")["symbolic"], "rwxrwxrwt")
        self.assertEqual(D.chmod_info("-rwsr-sr-t")["octal"], "7755")
        self.assertEqual(D.chmod_info("rwSr--r--")["octal"], "4644")
        self.assertEqual(D.chmod_info("750")["classes"][2][2], "hiçbir izin yok")
        with self.assertRaises(D.DevToolError):
            D.chmod_info("999")
        self.assertIn("sahip", D.chmod_symbolic_explain("u+x")[0])

    def test_routing(self):
        self.assertRoutes([
            ("chmod 755", "chmod", ["rwxr-xr-x", "Sahip (u)", "okuma, yazma, çalıştırma"]),
            ("chmod 644 ne demek", "chmod", ["rw-r--r--"]),
            ("rwxr-xr-x kaç", "chmod", ["chmod 755"]),
            ("-rw-r--r--", "chmod", ["644"]),
            ("chmod 4755", "chmod", ["setuid"]),
            ("chmod u+x", "chmod", ["sahip", "çalıştırma"]),
            ("755 izinleri", "chmod", ["rwxr-xr-x"]),
        ])

    def test_none(self):
        self.assertNone(["chmod nedir", "chmod 999", "izin istiyorum", "755"])


# ------------------------------------------------------------------ 16. cron
class TestCron(_Base):
    def test_functions(self):
        self.assertEqual(D.cron_parse("*/15 * * * *")["fields"][0], [0, 15, 30, 45])
        self.assertEqual(D.cron_parse("0 9 * * mon-fri")["fields"][4], [1, 2, 3, 4, 5])
        nxt = D.cron_next("0 9 * * 1-5", now=dt.datetime(2025, 1, 3, 10, 0))    # Cuma 10:00
        self.assertEqual(nxt[0], dt.datetime(2025, 1, 6, 9, 0))                  # Pazartesi
        nxt = D.cron_next("*/5 * * * *", now=dt.datetime(2025, 1, 1, 8, 2), count=2)
        self.assertEqual(nxt, [dt.datetime(2025, 1, 1, 8, 5), dt.datetime(2025, 1, 1, 8, 10)])
        self.assertEqual(D.cron_next("0 0 * * 7", now=dt.datetime(2025, 1, 1))[0], dt.datetime(2025, 1, 5))
        # ayın günü + haftanın günü birlikte → VEYA
        self.assertEqual(D.cron_next("0 12 15 * 5", now=dt.datetime(2025, 1, 1), count=3),
                         [dt.datetime(2025, 1, 3, 12), dt.datetime(2025, 1, 10, 12), dt.datetime(2025, 1, 15, 12)])
        self.assertEqual(D.cron_next("0 0 30 2 *", now=dt.datetime(2025, 1, 1)), [])
        self.assertEqual(D.cron_next("@daily", now=dt.datetime(2025, 1, 1, 8))[0], dt.datetime(2025, 1, 2))
        self.assertTrue(D.cron_explain("*/5 * * * *").startswith("Her 5 dakikada bir"))
        for bad in ("61 * * * *", "* * * *", "0 0 L * *", "0 0 * 13 *"):
            with self.subTest(bad=bad), self.assertRaises(D.DevToolError):
                D.cron_parse(bad)

    def test_routing(self):
        self.assertRoutes([
            ("cron: */5 * * * *", "cron", ["Her 5 dakikada bir", "01.01.2025 08:05"]),
            ("cron 0 9 * * 1-5", "cron", ["Pazartesi–Cuma", "saat 09:00"]),
            ("*/5 * * * *", "cron", ["Her 5 dakikada bir"]),
            ("cron @daily", "cron", ["saat 00:00"]),
            ("0 0 1 1 * ne demek", "cron", ["Ocak"]),
            ("cron: 0 12 15 * 5", "cron", ["VEYA"]),
            ("cron: 61 * * * *", "cron", ["Geçersiz"]),
            ("cron @reboot", "cron", ["açıldığında"]),
        ])

    def test_none(self):
        self.assertNone(["cron nedir", "crontab -e", "5 * 3", "1 2 3 4 5"])


# ------------------------------------------------------------------ 17. IP / alt ağ
class TestIp(_Base):
    def test_functions(self):
        i = D.ip_info("192.168.1.10/24")
        self.assertEqual((i["network"], i["broadcast"], i["hosts"]), ("192.168.1.0", "192.168.1.255", 254))
        self.assertEqual((i["first"], i["last"], i["netmask"]), ("192.168.1.1", "192.168.1.254", "255.255.255.0"))
        self.assertIn("özel", i["type"])
        self.assertEqual(D.ip_info("10.0.0.1/31")["hosts"], 2)
        self.assertEqual(D.ip_info("10.0.0.1/32")["hosts"], 1)
        self.assertEqual(D.ip_info("192.168.1.0 255.255.255.0")["prefix"], 24)
        self.assertIn("genel", D.ip_info("8.8.8.8")["type"])
        self.assertIn("CGNAT", D.ip_info("100.64.1.1")["type"])
        self.assertIn("bağlantı-yerel", D.ip_info("169.254.3.4")["type"])
        self.assertIn("belgelendirme", D.ip_info("2001:db8::1/64")["type"])
        self.assertEqual(D.prefix_info(24)["hosts"], 254)
        self.assertEqual(D.prefix_info(64, 6)["total"], 2 ** 64)
        with self.assertRaises(D.DevToolError):
            D.ip_info("192.168.1.300/24")

    def test_routing(self):
        self.assertRoutes([
            ("192.168.1.10/24", "ip", ["**254**", "192.168.1.255"]),
            ("10.0.0.0/8 kaç host", "ip", ["16.777.214"]),
            ("192.168.1.0 255.255.255.0", "ip", ["/24"]),
            ("8.8.8.8 ip", "ip", ["genel"]),
            ("/24 kaç host", "ip", ["254", "255.255.255.0"]),
            ("255.255.255.0 kaç bit", "ip", ["/24"]),
            ("2001:db8::1/64", "ip", ["2^64"]),
            ("fe80::1 ipv6", "ip", ["bağlantı-yerel"]),
        ])

    def test_none(self):
        self.assertNone(["192.168.1.1 nasıl girilir", "ip adresi nedir", "ip adresimi nasıl öğrenirim",
                         "1.2.3.4"])


# ------------------------------------------------------------------ 18. metin araçları
class TestText(_Base):
    def test_functions(self):
        st = D.text_stats("merhaba dünya")
        self.assertEqual((st["chars"], st["words"], st["bytes"]), (13, 2, 14))
        self.assertEqual(D.tr_upper("istanbul ılık"), "İSTANBUL ILIK")
        self.assertEqual(D.tr_lower("İSTANBUL IŞIK"), "istanbul ışık")
        self.assertEqual(D.reverse_text("merhaba"), "abahrem")
        self.assertEqual(D.reverse_text("éa"), "aé")              # birleşik işaret harfte kalır
        self.assertEqual(D.sort_lines(["çilek", "elma", "üzüm", "armut", "ıhlamur", "incir", "Cemal"]),
                         ["armut", "Cemal", "çilek", "elma", "ıhlamur", "incir", "üzüm"])
        self.assertEqual(D.sort_lines(["10", "9", "100"], numeric=True), ["9", "10", "100"])
        self.assertEqual(D.sort_lines(["b", "a", "b"], unique=True), ["a", "b"])
        self.assertEqual(D.slug("Başlık Örneği!"), "baslik-ornegi")
        three = D.lorem_ipsum(3)
        self.assertEqual(three.count("\n\n"), 2)
        self.assertEqual(three, D.lorem_ipsum(3))                             # deterministik
        self.assertTrue(three.startswith("Lorem ipsum dolor sit amet"))
        self.assertEqual(len(D.lorem_ipsum(words=20).split()), 20)

    def test_routing(self):
        self.assertRoutes([
            ("karakter say: merhaba dünya", "text", ["**13**", "**2**"]),
            ("kelime say: bir iki üç", "text", ["Kelime: **3**"]),
            ("büyük harf: istanbul ılık", "text", ["İSTANBUL ILIK"]),
            ("küçük harf: İSTANBUL IŞIK", "text", ["istanbul ışık"]),
            ("metni ters çevir: merhaba", "text", ["abahrem"]),
            ("satırları sırala: çilek\nelma\narmut", "text", ["armut\nçilek\nelma"]),
            ("satırları tersten sırala: b\na\nc", "text", ["c\nb\na"]),
            ("sırala: c, b, a", "text", ["a, b, c"]),
            ("slug: Başlık Örneği", "text", ["baslik-ornegi"]),
            ("tekrarları sil: a\nb\na", "text", ["1 tekrar"]),
            ("lorem ipsum 3 paragraf", "lorem", ["3 paragraf", "Lorem ipsum dolor"]),
            ("lorem ipsum 20 kelime", "lorem", ["20 kelime"]),
        ])

    def test_none(self):
        # 'ters çevir' codegen'e bırakılır (yalnız 'metni ters çevir: …' bizim)
        self.assertNone(["ters çevir: merhaba", "lorem ipsum nedir", "kelime say", "büyük harf",
                         "bu metni sırala"])


# ------------------------------------------------------------------ 19. sayı araçları
class TestNumberTools(_Base):
    def test_prime_factor(self):
        primes = [2, 3, 5, 97, 7919, 1000000007, 2 ** 61 - 1, 2 ** 89 - 1]
        comps = [0, 1, 4, 91, 561, 1000000016000000063, 3317044064679887385961981]
        for n in primes:
            with self.subTest(n=n):
                self.assertTrue(D.is_prime(n))
        for n in comps:
            with self.subTest(n=n):
                self.assertFalse(D.is_prime(n))
        self.assertEqual(D.factorize(360), {2: 3, 3: 2, 5: 1})
        self.assertEqual(D.factorize(1), {})
        self.assertEqual(D.factorize(600851475143), {71: 1, 839: 1, 1471: 1, 6857: 1})
        self.assertEqual(D.factorize(1000000016000000063), {1000000007: 1, 1000000009: 1})
        self.assertEqual(D.divisors(12), [1, 2, 3, 4, 6, 12])
        with self.assertRaises(D.DevToolError):
            D.factorize(0)

    def test_gcd_fib_roman(self):
        self.assertEqual(D.gcd_list([48, 18]), 6)
        self.assertEqual(D.gcd_list([12, 18, 24]), 6)
        self.assertEqual(D.lcm_list([4, 6]), 12)
        self.assertEqual(D.lcm_list([0, 5]), 0)
        self.assertEqual([D.fibonacci(n) for n in (0, 1, 2, 10, 30)], [0, 1, 1, 55, 832040])
        self.assertEqual(D.fibonacci(100), 354224848179261915075)
        with self.assertRaises(D.DevToolError):
            D.fibonacci(-1)
        self.assertEqual(D.to_roman(1987), "MCMLXXXVII")
        self.assertEqual(D.to_roman(3999), "MMMCMXCIX")
        self.assertEqual(D.from_roman("mmxxiv"), 2024)
        for n in range(1, 4000):
            self.assertEqual(D.from_roman(D.to_roman(n)), n)
        for bad in ("IIII", "IC", "VV", ""):
            with self.subTest(bad=bad), self.assertRaises(D.DevToolError):
                D.from_roman(bad)
        with self.assertRaises(D.DevToolError):
            D.to_roman(0)

    def test_words(self):
        tr = {0: "sıfır", 1: "bir", 11: "on bir", 100: "yüz", 101: "yüz bir", 1000: "bin", 1001: "bin bir",
              1100: "bin yüz", 1234: "bin iki yüz otuz dört", 2000: "iki bin", 21000: "yirmi bir bin",
              100000: "yüz bin", 1000000: "bir milyon", 1001001: "bir milyon bin bir",
              1000000000: "bir milyar", 10 ** 15: "bir katrilyon", -45: "eksi kırk beş",
              999999: "dokuz yüz doksan dokuz bin dokuz yüz doksan dokuz"}
        for n, w in tr.items():
            with self.subTest(n=n):
                self.assertEqual(D.number_to_words_tr(n), w)
        self.assertEqual(D.number_to_words_tr("3,14"), "üç virgül bir dört")
        self.assertEqual(D.number_to_words_tr("-0,5"), "eksi sıfır virgül beş")
        with self.assertRaises(D.DevToolError):
            D.number_to_words_tr(10 ** 21)
        en = {0: "zero", 15: "fifteen", 100: "one hundred", 1234: "one thousand two hundred thirty-four",
              1000000: "one million", -7: "minus seven"}
        for n, w in en.items():
            with self.subTest(n=n):
                self.assertEqual(D.number_to_words_en(n), w)
        self.assertEqual(D.number_to_words_en("3.5"), "three point five")

    def test_routing(self):
        self.assertRoutes([
            ("97 asal mı", "prime", ["**Evet**"]),
            ("91 asal mı", "prime", ["**Hayır.**", "7 × 13"]),
            ("1 asal mı", "prime", ["Hayır"]),
            ("360 çarpanları", "factors", ["2³ × 3² × 5", "**24**"]),
            ("360'ın asal çarpanları", "factors", ["2³ × 3² × 5"]),
            ("ebob 48 18", "gcd", ["= 6**", "144"]),
            ("ekok 4 6", "gcd", ["= 12**"]),
            ("48 ve 18'in ebobu", "gcd", ["= 6**"]),
            ("ebob(12, 18, 24)", "gcd", ["= 6**"]),
            ("fibonacci 30", "fibonacci", ["832040"]),
            ("30. fibonacci sayısı", "fibonacci", ["832040"]),
            ("fibonacci'nin 30. terimi", "fibonacci", ["832040"]),
            ("ilk 10 fibonacci sayısı", "fibonacci", ["0 1 1 2 3 5 8 13 21 34"]),
            ("1987 roma rakamı", "roman", ["**MCMLXXXVII**"]),
            ("MCMLXXXVII kaç", "roman", ["**1987**"]),
            ("roma rakamı IIII", "roman", ["kurallı"]),
            ("1234 yazıyla", "words", ["**bin iki yüz otuz dört**"]),
            ("-45 yazıyla", "words", ["**eksi kırk beş**"]),
            ("3,14 yazıyla", "words", ["üç virgül bir dört"]),
            ("1234 in words", "words", ["one thousand two hundred thirty-four"]),
        ])

    def test_none(self):
        self.assertNone(["fibonacci nedir", "asal sayı nedir", "ebob nedir", "roma rakamları nedir",
                         "MMXXIV", "mix kaç", "fibonacci kodu yaz", "python'da fibonacci yaz",
                         "asal sayı bulan program yaz", "97"])


# ------------------------------------------------------------------ 20. karmaşıklık tablosu
class TestComplexity(_Base):
    def test_table(self):
        self.assertGreaterEqual(len(D.COMPLEXITY), 30)
        keys = [e["key"] for e in D.COMPLEXITY]
        self.assertEqual(len(keys), len(set(keys)))
        look = lambda t: [e["key"] for e in D.complexity_lookup(t)]
        self.assertEqual(look("quicksort karmaşıklığı"), ["quick"])
        self.assertEqual(look("hash tablosu big o"), ["hash"])
        self.assertEqual(look("binary search zaman karmaşıklığı"), ["binary"])
        self.assertEqual(look("quicksort ve merge sort karmaşıklığı"), ["quick", "merge"])
        self.assertEqual(look("ikili arama ağacı karmaşıklığı"), ["bst"])
        self.assertEqual(look("dijkstranın karmaşıklığı"), ["dijkstra"])

    def test_routing(self):
        self.assertRoutes([
            ("quicksort karmaşıklığı", "complexity", ["O(n²)", "O(n log n)"]),
            ("hash tablosu big o", "complexity", ["O(1)", "O(n)"]),
            ("binary search zaman karmaşıklığı", "complexity", ["O(log n)"]),
            ("sıralama algoritmaları karmaşıklık", "complexity", ["Kabarcık", "Timsort"]),
            ("dijkstra karmaşıklığı", "complexity", ["O((V + E) log V)"]),
            ("karmaşıklık tablosu", "complexity", ["İkili arama"]),
            ("python list big o", "complexity", ["Sona ekleme"]),
        ])

    def test_none(self):
        self.assertNone(["quicksort nedir", "binary search nedir", "karmaşıklık nedir", "quicksort nasıl çalışır"])


# ------------------------------------------------------------------ 21. sürüm karşılaştırma
class TestSemver(_Base):
    def test_functions(self):
        c = D.compare_versions
        self.assertEqual(c("1.2.10", "1.10.2"), -1)
        self.assertEqual(c("2.0.0", "1.9.9"), 1)
        self.assertEqual(c("1.0.0", "1.0.0+build"), 0)
        self.assertEqual(c("1.2", "1.2.0"), 0)
        self.assertEqual(c("v1.0.0", "1.0.0"), 0)
        order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
                 "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]                        # SemVer 2.0 §11 örneği
        shuffled = list(reversed(order))
        self.assertEqual(sorted(shuffled, key=functools.cmp_to_key(c)), order)
        self.assertEqual(D.semver_range("^1.2.3"), (">=1.2.3", "<2.0.0"))
        self.assertEqual(D.semver_range("^0.2.3"), (">=0.2.3", "<0.3.0"))
        self.assertEqual(D.semver_range("^0.0.3"), (">=0.0.3", "<0.0.4"))
        self.assertEqual(D.semver_range("~1.2.3"), (">=1.2.3", "<1.3.0"))
        self.assertEqual(D.semver_range("~1"), (">=1.0.0", "<2.0.0"))
        with self.assertRaises(D.DevToolError):
            D.compare_versions("abc", "1.0")

    def test_routing(self):
        self.assertRoutes([
            ("1.2.10 ile 1.10.2 hangisi büyük", "semver", ["**1.10.2**"]),
            ("v2.0.0 vs v1.9.9", "semver", ["**v2.0.0**"]),
            ("1.0.0-alpha ile 1.0.0 karşılaştır", "semver", ["**1.0.0**", "Ön sürüm"]),
            ("1.2.3 ile 1.2.3+build5 karşılaştır", "semver", ["eşit"]),
            ("^1.2.3 ne demek", "semver", [">=1.2.3 <2.0.0"]),
            ("~1.2.3", "semver", [">=1.2.3 <1.3.0"]),
        ])
        self.assertEqual(tool("~5"), "bitwise")

    def test_none(self):
        self.assertNone(["1.5 ile 1.10 hangisi büyük", "python 3.12 mi 3.11 mi", "1.2.3"])


# ------------------------------------------------------------------ 22. sayı biçimlendirme + sayı okuma
class TestNumberFormat(_Base):
    def test_functions(self):
        f = D.format_number("1234567.891")
        self.assertEqual((f["tr"], f["en"], f["si"], f["sci"]),
                         ("1.234.567,891", "1,234,567.891", "1 234 567,891", "1,234567891 × 10^6"))
        self.assertEqual(D.format_number("1234567,891")["tr"], "1.234.567,891")
        self.assertEqual(D.format_number("-1000")["tr"], "-1.000")
        self.assertEqual(D.format_number("0.00012")["sci"], "1,2 × 10^-4")
        self.assertEqual(D.parse_number("1,5"), 1.5)
        self.assertEqual(D.parse_number("1.234.567"), 1234567)
        self.assertEqual(D.parse_number("1.234,5"), 1234.5)
        self.assertEqual(D.parse_number("1,234.5"), 1234.5)
        self.assertEqual(D.parse_number("-12"), -12)
        with self.assertRaises(D.DevToolError):
            D.parse_number("1.23.4")
        self.assertEqual(D.fmt_tr(1234.5), "1234,5")
        self.assertEqual(D.fmt_tr(12345.5), "12.345,5")
        self.assertEqual(D.fmt_tr(1e-7), "1 × 10^-7")
        self.assertEqual(D.fmt_tr(0.0001234), "0,0001234")
        self.assertEqual(D.fmt_tr(-3), "-3")

    def test_routing(self):
        self.assertRoutes([
            ("1234567.891 biçimlendir", "numfmt", ["1.234.567,891", "1,234,567.891", "bir milyon"]),
            ("1234567,891 biçimlendir", "numfmt", ["1.234.567,891"]),
            ("1000000 biçimlendir", "numfmt", ["1.000.000", "1,000,000"]),
            ("-1234567,5 biçimlendir", "numfmt", ["-1.234.567,5"]),
        ])

    def test_none(self):
        self.assertNone(["sayıları biçimlendir", "metni biçimlendir", "biçimlendir"])


# ------------------------------------------------------------------ yönlendirme / bütünleşme
_MUST_BE_NONE = [
    # CONTRACT yönlendirme tablosunda başka sahiplere ait olanlar
    "python'da fibonacci yaz", "asal sayı bulan program yaz", "rust'ta for döngüsü", "12*(3+4)",
    "200'ün %15'i", "kürenin hacmi", "küp nedir", "html ile hesap makinesi", "hesap makinesi sitesi yap",
    "javascript ile yılan oyunu", "tarayıcıda çalışan xox oyunu", "python ile hesap makinesi yaz",
    "3d küp yap", "kırmızı küre modelle", "stl olarak dişli çark", "bir masa ve dört sandalye 3d",
    "dönen küp videosu", "3d küp animasyonu", "gün batımı gif'i yap", "3d web sitesi yap",
    "3 boyutlu sahne olan bir sayfa", "internette ara: 404 hatası", "vikipedi istanbul",
    "https://example.com/makale bunu özetle", "web sitesi nasıl yapılır", "react nedir",
    "NullPointerException nedir", "kaç kelime biliyorsun", "merhaba nasıl yazılır", "anagram: kitap",
    "python nedir", "go ve rust farkı", "hangi dilleri biliyorsun", "merhaba", "nasılsın",
    "bugün hava nasıl", "film öner",
    # sohbet / kavram soruları
    "c vitamini nedir", "go on", "java adası nerede", "swift kodu ile para gönder", "ruby taşı",
    "python yılanı zehirli mi", "saat kaç", "tamam", "evet", "teşekkürler", "selam", "bir dakika",
    "yazı yaz", "1-0 maç sonucu", "3.14", "42", "1024", "hex nedir", "binary arama ağacı nedir",
    "python'da 255'i binary'e çeviren kod yaz",
]


class TestRouting(_Base):
    def test_none_list(self):
        self.assertGreaterEqual(len(_MUST_BE_NONE), 40)
        self.assertNone(_MUST_BE_NONE)
        for m in _MUST_BE_NONE[:10]:
            self.assertIsNone(D.handle(m))

    def test_contract_devtools_examples(self):
        for m in ("fibonacci 30", "30. fibonacci sayısı", "97 asal mı", "ebob 48 18", "404 ne demek",
                  "port 443", "base64 kodla: x", "5 km kaç mil"):
            with self.subTest(msg=m):
                r = D.handle(m)
                self.assertIsInstance(r, Reply)
                self.assertEqual(r.source, "devtools")
                self.assertTrue(r.text.startswith("**"))
                self.assertEqual(r.artifacts, [])

    def test_state(self):
        st = {}
        r = D.handle("97 asal mı", st)
        self.assertIsNotNone(r)
        self.assertEqual(st["devtools.last"], "prime")
        self.assertIsNone(D.handle("merhaba", st))
        self.assertEqual(st["devtools.last"], "prime")
        self.assertIsNotNone(D.handle("port 22", None))          # state yok da olur
        self.assertIsNone(D.handle("", {}))
        self.assertIsNone(D.handle(None))                         # type: ignore[arg-type]

    def test_exception_isolation(self):
        def boom(raw, lo):
            raise RuntimeError("bozuk araç")
        with mock.patch.object(D, "_TOOLS", (("boom", boom),)), \
                mock.patch.dict(os.environ, {"NEXUS_DEVTOOLS_STRICT": ""}):
            st = {}
            self.assertIsNone(D.handle("herhangi bir şey", st))
            self.assertIn("bozuk araç", st["devtools.error"])
        with mock.patch.object(D, "_TOOLS", (("boom", boom),)), \
                mock.patch.dict(os.environ, {"NEXUS_DEVTOOLS_STRICT": "1"}):
            with self.assertRaises(RuntimeError):
                D.handle("herhangi bir şey")

    def test_turkish_output(self):
        # Kullanıcıya görünen başlıklar doğru Türkçe karakterlerle
        for m, needle in (("5 km kaç mil", "Birim çevirme"), ("255 ikilik", "Sayı tabanı dönüştürme"),
                          ("2025-10-29 hangi gün", "Hangi gün?"), ("#ff8800", "Renk dönüştürme"),
                          ("97 asal mı", "asal sayıdır"), ("json doğrula: [1", "JSON geçersiz")):
            with self.subTest(msg=m):
                self.assertIn(needle, body(m))

    def test_speed_and_long_input(self):
        t = time.perf_counter()
        for m in _MUST_BE_NONE:
            D.handle(m)
        self.assertLess(time.perf_counter() - t, 2.0)
        big = " ".join(["def foo(): return 404 port 443 5 km : 0xff"] * 3000)     # ~130 KB
        t = time.perf_counter()
        self.assertIsNone(D.handle(big))
        self.assertLess(time.perf_counter() - t, 2.0)
        t = time.perf_counter()
        r = D.handle("json doğrula: [" + ",".join(["1"] * 50000) + "]")
        self.assertIsNotNone(r)
        self.assertLess(time.perf_counter() - t, 2.0)

    def test_no_files_written(self):
        D.handle("16 karakter şifre üret")
        D.handle("uuid üret")
        self.assertEqual(list(Path(_TMP_OUT).iterdir()), [])

    def test_python38_syntax(self):
        here = Path(__file__).resolve()
        for p in (here.parents[1] / "nexus" / "devtools.py", here):
            with self.subTest(path=p.name):
                src = p.read_text(encoding="utf-8")
                ast.parse(src, str(p), feature_version=(3, 8))
                self.assertIn("from __future__ import annotations", src)


if __name__ == "__main__":
    unittest.main()
