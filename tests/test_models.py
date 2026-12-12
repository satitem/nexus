"""Model listesi: 8 model, arama, alanlar."""

from __future__ import annotations

import unittest

from nexus import models as M


class ModelsTest(unittest.TestCase):
    def test_eight_models(self) -> None:
        self.assertEqual(M.all_keys(), ["nexus-mini", "nexus-core", "nexus-code", "nexus-deep",
                                        "nexus-video", "nexus-3d", "nexus-musix", "nexus-foto"])
        self.assertEqual(M.default_model().key, "nexus-core")
        self.assertEqual([m.key for m in M.chat_models()], M.all_keys()[:4])

    def test_lookup(self) -> None:
        for q, key in (("1", "nexus-mini"), ("5", "nexus-video"), ("6", "nexus-3d"), ("3d", "nexus-3d"),
                       ("3b", "nexus-3d"), ("video", "nexus-video"), ("7", "nexus-musix"), ("musix", "nexus-musix"),
                       ("müzik", "nexus-musix"), ("8", "nexus-foto"), ("foto", "nexus-foto"),
                       ("fotoğraf", "nexus-foto"), ("resim", "nexus-foto"), ("core", "nexus-core"),
                       ("NEXUS-CODE", "nexus-code"), ("kod", "nexus-code")):
            with self.subTest(q=q):
                self.assertEqual(M.get_model(q).key, key)
        self.assertIsNone(M.get_model("9"))
        self.assertIsNone(M.get_model(""))
        self.assertIsNone(M.get_model("gpt"))

    def test_fields(self) -> None:
        for m in M.MODELS:
            with self.subTest(m=m.key):
                self.assertIn(m.kind, ("chat", "video", "3d", "music", "photo"))
                self.assertTrue(m.description and m.tagline and m.examples)
                self.assertGreater(m.ram_mb, 0)
                self.assertIn(m.name, M.ram_note(m))
        self.assertEqual(M.get_model("video").forced_skill, "video")
        self.assertEqual(M.get_model("3d").forced_skill, "three_d")
        self.assertEqual(M.get_model("musix").forced_skill, "music")
        self.assertEqual(M.get_model("foto").forced_skill, "photo")
        self.assertEqual(M.get_model("foto").kind_label, "fotoğraf")
        self.assertIsNone(M.get_model("core").forced_skill)
        self.assertTrue(M.get_model("code").web_fallback)

    def test_versions(self) -> None:
        for key in ("nexus-mini", "nexus-core", "nexus-code", "nexus-deep"):
            m = M.get_model(key)
            self.assertEqual(m.version, "0.2")
            self.assertEqual(m.display, key + " 0.2")
            self.assertEqual(M.get_model(key + " 0.2").key, key)
            self.assertEqual(M.get_model(key + "-0.2").key, key)
        self.assertEqual(M.get_model("video").version, "")
        self.assertEqual(M.get_model("3d").display, "nexus-3d")
        self.assertEqual(M.get_model("deep").spell_depth, 2)
        self.assertFalse(M.get_model("core").web_fallback)


if __name__ == "__main__":
    unittest.main()
