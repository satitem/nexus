"""60.000 kelimelik sözlük testleri."""

from __future__ import annotations

import gzip
import time
import unittest
from pathlib import Path

from nexus import vocab60k as V

DATA = Path(V.__file__).resolve().parent / "data" / "vocab60k.tsv.gz"


class VocabTest(unittest.TestCase):
    def test_exact_size_and_unique(self) -> None:
        self.assertEqual(V.size(), 60000)
        st = V.stats()
        self.assertEqual(st["total"], 60000)
        self.assertEqual(st["tr"] + st["en"] + st["code"], 60000)
        raw = gzip.decompress(DATA.read_bytes()).decode("utf-8").splitlines()
        words = [line.split("\t")[0] for line in raw if line.strip()]
        self.assertEqual(len(words), 60000)
        self.assertEqual(len(set(words)), 60000)

    def test_gzip_is_deterministic(self) -> None:
        head = DATA.read_bytes()[:10]
        self.assertEqual(head[:2], b"\x1f\x8b")
        self.assertEqual(head[4:8], b"\x00\x00\x00\x00")      # mtime = 0

    def test_lookups(self) -> None:
        for w in ("merhaba", "bilgisayar", "computer", "println", "kitap"):
            with self.subTest(w=w):
                self.assertTrue(V.contains(w))
        self.assertTrue(V.contains("MERHABA"))
        self.assertIn("tr", V.info("kitap").langs)
        self.assertIn("java", V.code_langs("println"))
        self.assertFalse(V.contains("qwzxblorp"))

    def test_suggestions(self) -> None:
        self.assertIn("bilgisayar", V.suggest("bilgisyar"))
        self.assertIn("çalışma", V.suggest("calisma"))
        self.assertIn("öğrenci", V.suggest("ogrenci"))
        self.assertTrue(all(w.startswith("progr") for w in V.complete("progr", 5)))

    def test_language_of(self) -> None:
        self.assertEqual(V.language_of("merhaba dünya nasılsın"), "tr")
        self.assertEqual(V.language_of("the quick brown fox jumps"), "en")

    def test_correct_query_is_conservative(self) -> None:
        self.assertEqual(V.correct_query("pyhton nedir")[0], "python nedir")
        for text in ("12 elma", "merhaba", "`pyhton`", "\"pyhton\"", "my_var1 nedir", "https://ornek.com/pyhton",
                     "NASA nedir"):
            with self.subTest(text=text):
                fixed, changes = V.correct_query(text)
                self.assertEqual(fixed, text)
                self.assertEqual(changes, [])
        fixed, changes = V.correct_query("pyhton nedir", protected=["pyhton"])
        self.assertEqual(changes, [])

    def test_speed(self) -> None:
        V.contains("a")
        t = time.perf_counter()
        for w in ("bilgisyar", "calisma", "progrm", "kitab"):
            V.suggest(w)
        self.assertLess((time.perf_counter() - t) / 4, 0.25)

    def test_handle(self) -> None:
        for text in ("kaç kelime biliyorsun", "kitap kelimesi sözlükte var mı", "anagram: kitap",
                     "kit ile başlayan kelimeler"):
            with self.subTest(text=text):
                r = V.handle(text, {})
                self.assertIsNotNone(r)
                self.assertEqual(r.source, "vocab")
        for text in ("python'da fibonacci yaz", "12*(3+4)", "3d küp yap", "merhaba", "react nedir",
                     "gün batımı videosu yap", ""):
            with self.subTest(text=text):
                self.assertIsNone(V.handle(text, {}))


if __name__ == "__main__":
    unittest.main()
