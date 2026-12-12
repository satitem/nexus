"""Yerel Vikipedi testleri: döküm okuma, viki işaretlemesi temizleme, veritabanı kurma, sorgular."""

from __future__ import annotations

import bz2
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_wiki  # noqa: E402

from nexus import wiki  # noqa: E402
from nexus import models as M  # noqa: E402
from nexus.answer import AnswerEngine  # noqa: E402

DUMP = """<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.11/" xml:lang="tr">
  <page><title>Ankara</title><ns>0</ns><id>1</id><revision><text>{{Bilgi kutusu yerleşim|ad=Ankara}}
'''Ankara''', [[Türkiye]]'nin [[başkent|başkenti]] ve en kalabalık ikinci şehridir.&lt;ref&gt;Kaynak 1&lt;/ref&gt; İç Anadolu'da yer alır.

== Tarihçe ==
Şehir eski çağlardan beri yerleşim yeridir. [[Dosya:Ankara.jpg|thumb|Ankara manzarası]]

== Kaynakça ==
* bir kaynak
</text></revision></page>
  <page><title>Mustafa Kemal Atatürk</title><ns>0</ns><id>2</id><revision><text>'''Mustafa Kemal Atatürk''' (1881, [[Selanik]] - 10 Kasım 1938, [[İstanbul]]), Türk mareşal ve devlet adamı, Türkiye Cumhuriyeti'nin kurucusudur. Uzun bir hayat sürdü ve birçok reform yaptı.</text></revision></page>
  <page><title>Atatürk</title><ns>0</ns><id>3</id><redirect title="Mustafa Kemal Atatürk" /><revision><text>#YÖNLENDİRME [[Mustafa Kemal Atatürk]]</text></revision></page>
  <page><title>Ankara (anlam ayrımı)</title><ns>0</ns><id>4</id><revision><text>{{anlam ayrımı}} Ankara şunlardan biri olabilir: şehir, il, kedi.</text></revision></page>
  <page><title>Kullanıcı:Deneme</title><ns>2</ns><id>5</id><revision><text>Kullanıcı sayfası Ankara hakkında uzun uzun yazıyor ve yazıyor.</text></revision></page>
  <page><title>Fotosentez</title><ns>0</ns><id>6</id><revision><text>'''Fotosentez''', bitkilerin ışık enerjisini kullanarak karbondioksit ve sudan şeker ürettiği süreçtir. Klorofil bu süreçte görev alır.</text></revision></page>
</mediawiki>
"""


class WikiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.mkdtemp(prefix="nexus-wiki-test-")
        dump = Path(cls.tmp) / "trwiki-test.xml.bz2"
        dump.write_bytes(bz2.compress(DUMP.encode("utf-8")))
        cls.info = build_wiki.build(str(dump), Path(cls.tmp) / "out", workers=1)
        cls._old = os.environ.get("NEXUS_WIKI_DB")
        os.environ["NEXUS_WIKI_DB"] = str(Path(cls.tmp) / "out" / "vikipedi.db")
        wiki.reset()

    @classmethod
    def tearDownClass(cls) -> None:
        wiki.reset()
        if cls._old is None:
            os.environ.pop("NEXUS_WIKI_DB", None)
        else:
            os.environ["NEXUS_WIKI_DB"] = cls._old
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_build_counts(self) -> None:
        self.assertEqual(self.info["madde"], 3)          # Ankara, Atatürk, Fotosentez
        self.assertEqual(self.info["yönlendirme"], 1)
        self.assertEqual(self.info["atlanan"], 1)        # anlam ayrımı sayfası
        self.assertTrue(Path(self.info["kelime_dosyası"]).exists())

    def test_clean(self) -> None:
        text, heads = build_wiki.clean("{{a|{{b}}}}'''X''' [[Y|Z]] ve [[W]].<ref>r</ref> ()\n== Başlık ==\nmetin\n== Kaynakça ==\nk")
        self.assertIn("X Z ve W.", text)
        self.assertNotIn("{{", text)
        self.assertNotIn("<ref", text)
        self.assertNotIn("()", text)
        self.assertEqual(heads, ["Başlık"])
        self.assertNotIn("Kaynakça", text)

    def test_lookups(self) -> None:
        self.assertTrue(wiki.available())
        r = wiki.lookup("Ankara nedir")
        self.assertIsNotNone(r)
        self.assertIn("başkenti", r.text)
        self.assertNotIn("Kaynak 1", r.text)
        self.assertIn("CC BY-SA", r.text)
        r = wiki.lookup("Atatürk kimdir")                 # yönlendirme
        self.assertIn("Mustafa Kemal Atatürk", r.text)
        r = wiki.lookup("ANKARA'nın tarihi hakkında bilgi ver")
        self.assertIsNone(r)                              # konu kalıbı tutmuyor -> susar
        self.assertIsNone(wiki.lookup("ölçeklenebilirlik nedir"))   # madde yok, alakasız madde de gösterme
        self.assertIsNotNone(wiki.handle("vikipedi fotosentez", {}))
        self.assertIsNone(wiki.handle("fotosentez nedir", {}))      # açık istek değil (fallback'te kullanılır)

    def test_engine_all_models(self) -> None:
        for key in ("nexus-mini", "nexus-core", "nexus-code", "nexus-deep", "nexus-video", "nexus-3d"):
            with self.subTest(model=key):
                r = AnswerEngine(M.get_model(key)).answer_ex("Atatürk kimdir")
                self.assertEqual(r.source, "wiki", r.text[:100])
                self.assertIn("Mustafa Kemal Atatürk", r.text)

    def test_missing_db_is_silent(self) -> None:
        old = os.environ.get("NEXUS_WIKI_DB")
        os.environ["NEXUS_WIKI_DB"] = str(Path(self.tmp) / "yok.db")
        wiki.reset()
        try:
            if wiki.db_path() is None:
                self.assertFalse(wiki.available())
                self.assertIsNone(wiki.lookup("Ankara nedir"))
        finally:
            os.environ["NEXUS_WIKI_DB"] = old or ""
            wiki.reset()


if __name__ == "__main__":
    unittest.main()
