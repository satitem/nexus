"""Yazım düzeltici testleri: düzeltmesi gerekenler ve asla dokunmaması gerekenler."""

from __future__ import annotations

import time
import unittest

from nexus import spell


class SpellTest(unittest.TestCase):
    FIX = [
        ("pyhton nedir", "python nedir"),
        ("bilgisyar nedir", "bilgisayar nedir"),
        ("javscript ile yılan oyunu", "javascript ile yılan oyunu"),
        ("kotiln de for dongusu", "kotlin de for dongusu"),
        ("merhabaaa", "merhaba"),
        ("merhabaa", "merhaba"),
        ("3d kirmizi kup yapp", "3d kirmizi kup yap"),
        ("dönen kırmızı küpp videosu", "dönen kırmızı küp videosu"),
        ("gun batimi videsu yap", "gun batimi videosu yap"),
        ("dennizde tekne videosu", "denizde tekne videosu"),
        ("asall sayilar", "asal sayilar"),
        ("pyhtonda fibonacci", "pythonda fibonacci"),
        ("Pyhton nedir", "Python nedir"),
        ("kubernets nedir", "kubernetes nedir"),
        ("teşekürler", "teşekkürler"),
        ("rsut ta fibonacci yaz", "rust ta fibonacci yaz"),
        ("bilgisayarrr", "bilgisayar"),
    ]
    KEEP = [
        "nasılsın", "evlendirecekler", "kitaplarımızdan", "güzelleştiremediklerimizden", "bilgisayarlarda",
        "yazılımcılar", "dalgalanan denizde", "Ankara nerede", "Ayşe Pyhton biliyor", "def foo(): pass",
        "python'da \"pyhton\" yaz", "`pyhton` nedir", "https://ornek.com/pyhton", "my_var1 nedir", "NASA nedir",
        "12*(3+4)", "200'ün %15'i", "", "go ve rust farkı", "fibonacci 30",
    ]

    def test_fixes(self) -> None:
        for text, want in self.FIX:
            with self.subTest(text=text):
                fixed, fixes = spell.correct(text, depth=2)
                self.assertEqual(fixed, want)
                self.assertTrue(fixes)

    def test_never_touches(self) -> None:
        for text in self.KEEP:
            with self.subTest(text=text):
                fixed, fixes = spell.correct(text, depth=2)
                self.assertEqual(fixed, text)
                self.assertEqual(fixes, [])

    def test_protected_words(self) -> None:
        self.assertEqual(spell.correct("pyhton nedir", protected=["pyhton"]), ("pyhton nedir", []))

    def test_speed(self) -> None:
        spell.correct("ısınma turu")
        t = time.perf_counter()
        for text, _ in self.FIX:
            spell.correct(text, depth=2)
        self.assertLess((time.perf_counter() - t) / len(self.FIX), 0.05)


if __name__ == "__main__":
    unittest.main()
