"""500.000 kelimelik ek sözlük testleri (veri dosyası + düşük bellekli yükleyici + sözlük becerisi)."""

from __future__ import annotations

import gzip
import time
import unittest

from nexus import biglex, vocab60k


class BigLexTest(unittest.TestCase):
    def test_exactly_500k_new_words(self) -> None:
        meta = biglex.metadata()
        sayi = meta["sayılar"]
        self.assertEqual(sayi["toplam"], 500000)
        self.assertEqual(sayi["vosk_tr"] + sayi["vosk_en"] + sayi["vikipedi"], 500000)
        self.assertGreater(meta["tüm_sözlük_farklı_kelime"], 700000)

    def test_file_sorted_unique_and_disjoint_from_core(self) -> None:
        raw = gzip.decompress(biglex._FILE.read_bytes())
        words = [line.split(b"\t", 1)[0] for line in raw.split(b"\n") if line]
        self.assertEqual(words, sorted(words))
        self.assertEqual(len(words), len(set(words)))
        srcs = [line.split(b"\t")[1] for line in raw.split(b"\n") if line]
        self.assertEqual(sum(1 for s in srcs if s != b"wb"), 500000)
        sample = [w.decode("utf-8") for w in words[::997]]
        self.assertFalse([w for w in sample if vocab60k.contains(w)])   # temel sözlükle çakışmaz
        head = biglex._FILE.read_bytes()[:10]
        self.assertEqual(head[4:8], b"\x00\x00\x00\x00")      # gzip mtime=0: belirlenimci

    def test_lookups(self) -> None:
        for w in ("bulamamışlardır", "zayıflattığını", "intolerably", "BULAMAMIŞLARDIR"):
            with self.subTest(w=w):
                self.assertIsNotNone(biglex.lookup(w))
        self.assertIsNone(biglex.lookup("qwzxblorp"))
        self.assertIsNone(biglex.lookup(""))
        self.assertTrue(vocab60k.contains_any("bulamamışlardır"))
        self.assertTrue(vocab60k.contains_any("merhaba"))       # temel sözlük
        self.assertTrue(all(w.startswith("kitapl") for w in biglex.complete("kitapl", 5)))

    def test_speed_and_memory_friendly(self) -> None:
        biglex.size()
        t = time.perf_counter()
        for w in ("bulamamışlardır", "zayıflattığını", "kitaplarımızdan", "yokbövlebirşey") * 50:
            biglex.lookup(w)
        self.assertLess((time.perf_counter() - t) / 200, 0.002)
        self.assertLess(len(biglex._DATA), 40 * 1024 * 1024)

    def test_vocab_skill_uses_big_lexicon(self) -> None:
        r = vocab60k.handle("bulamamışlardır kelimesi sözlükte var mı", {})
        self.assertIsNotNone(r)
        self.assertIn("Evet", r.text)
        r = vocab60k.handle("kaç kelime biliyorsun", {})
        self.assertIn("Toplam", r.text)
        self.assertIn("500.000", r.text)


if __name__ == "__main__":
    unittest.main()
