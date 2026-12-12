"""Motor entegrasyonu: beceri dağıtımı, yönlendirme tablosu, eski davranışlar, zorlanmış modeller."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from unittest import mock

from nexus import models as M
from nexus import skills
from nexus.answer import AnswerEngine
from nexus.artifacts import Reply


class EngineBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="nexus-engine-test-")
        self._env = {k: os.environ.get(k) for k in ("NEXUS_OUT", "NEXUS_OFFLINE")}
        os.environ["NEXUS_OUT"] = self.tmp
        os.environ["NEXUS_OFFLINE"] = "1"

    def tearDown(self) -> None:
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.tmp, ignore_errors=True)

    def engine(self, key: str = "nexus-core") -> AnswerEngine:
        return AnswerEngine(M.get_model(key))


class RoutingTest(EngineBase):
    # (mesaj, beklenen kaynak) — CONTRACT yönlendirme tablosu
    TABLE = [
        ("python'da fibonacci yaz", "codegen"),
        ("asal sayı bulan program yaz", "codegen"),
        ("rust'ta for döngüsü", "codegen"),
        ("python nedir", "codegen"),
        ("go ve rust farkı", "codegen"),
        ("hangi dilleri biliyorsun", "codegen"),
        ("fibonacci 30", "devtools"),
        ("97 asal mı", "devtools"),
        ("ebob 48 18", "devtools"),
        ("404 ne demek", "devtools"),
        ("base64 kodla: x", "devtools"),
        ("5 km kaç mil", "devtools"),
        ("12*(3+4)", "engine"),
        ("200'ün %15'i", "engine"),
        ("html ile hesap makinesi", "webgen"),
        ("hesap makinesi sitesi yap", "webgen"),
        ("3d küp yap", "3d"),
        ("kırmızı küre modelle", "3d"),
        ("dönen küp videosu", "video"),
        ("gün batımı gif'i yap", "video"),
        ("kaç kelime biliyorsun", "vocab"),
        ("anagram: kitap", "vocab"),
        ("react nedir", "kb"),
        ("NullPointerException nedir", "kb"),
        ("dijkstra algoritması nasıl çalışır", "kb"),
        ("merhaba", "engine"),
    ]

    def test_table_core_and_code(self) -> None:
        for key in ("nexus-core", "nexus-code"):
            e = self.engine(key)
            for text, src in self.TABLE:
                with self.subTest(model=key, text=text):
                    r = e.answer_ex(text)
                    self.assertIsInstance(r, Reply)
                    self.assertEqual(r.source, src, r.text[:120])

    def test_old_behaviour(self) -> None:
        e = self.engine()
        self.assertIn("84", e.answer("12*(3+4)"))
        self.assertIn("30", e.answer("200'ün %15'i"))
        self.assertIn("Ankara", e.answer("türkiyenin başkenti neresi"))
        self.assertIn("ev + len + dir + ecek + ler", e.answer("evlendirecekler"))
        self.assertIn("Merhaba", e.answer("merhaba"))
        self.assertTrue(e.answer(""))
        self.assertEqual(len(e.history), 5)

    def test_identity_texts_are_current(self) -> None:
        e = self.engine()
        self.assertIn("35", e.answer("sen kimsin"))
        txt = e.answer("sınırların neler")
        self.assertIn("sinir ağı", txt)
        self.assertNotIn("İnternete çıkmam", txt)

    def test_artifacts_flow(self) -> None:
        e = self.engine()
        r = e.answer_ex("3d kırmızı küp yap")
        self.assertEqual(r.artifacts[0].kind, "3d")
        self.assertTrue(r.artifacts[0].files)
        self.assertIs(e.last_reply, r)

    def test_mini_has_no_file_skills(self) -> None:
        e = self.engine("nexus-mini")
        r = e.answer_ex("3d küp yap")
        self.assertNotEqual(r.source, "3d")
        self.assertFalse(r.artifacts)


class ForcedModelTest(EngineBase):
    def test_video_model(self) -> None:
        e = self.engine("nexus-video")
        self.assertTrue(e.state["video.force"])
        r = e.answer_ex("yardım")
        self.assertIn("nexus-video", r.text)
        self.assertFalse(r.artifacts)
        r = e.answer_ex("deniz ve tekne")
        self.assertEqual(r.artifacts[0].kind, "video")

    def test_3d_model(self) -> None:
        e = self.engine("nexus-3d")
        r = e.answer_ex("bir masa ve dört sandalye")
        self.assertEqual(r.artifacts[0].kind, "3d")
        r = e.answer_ex("türkiyenin başkenti")
        self.assertFalse(r.artifacts)
        self.assertIn("3B", r.text)


class IsolationTest(EngineBase):
    def test_skill_exception_is_isolated(self) -> None:
        mod = skills.load("codegen")

        def boom(text, state=None):
            raise RuntimeError("test")

        with mock.patch.object(mod, "handle", boom):
            e = self.engine()
            r = e.answer_ex("python'da fibonacci yaz")
            self.assertIsInstance(r, Reply)
            self.assertTrue(r.text)
            self.assertTrue(any("codegen" in x for x in e.state.get("skills.errors", [])))

    def test_dispatch_without_text(self) -> None:
        self.assertIsNone(skills.dispatch("", {}, M.default_model()))

    def test_available(self) -> None:
        av = skills.available()
        self.assertTrue(all(av.values()), skills.errors())


class WebFallbackTest(EngineBase):
    def test_fallback_only_when_enabled(self) -> None:
        from nexus import webaccess
        fake = Reply("**Zebra** (Vikipedi)", source="web")
        with mock.patch.object(webaccess, "fallback", return_value=fake) as fb:
            r = self.engine("nexus-code").answer_ex("qqzzx nedir")
            self.assertEqual(r.source, "web")
            self.assertTrue(fb.called)
        with mock.patch.object(webaccess, "fallback", return_value=fake) as fb:
            r = self.engine("nexus-core").answer_ex("qqzzx nedir")    # web_fallback kapalı
            self.assertNotEqual(r.source, "web")
            self.assertFalse(fb.called)

    def test_spell_correction_retry(self) -> None:
        r = self.engine().answer_ex("pyhton nedir")
        self.assertIn("Yazım düzeltildi", r.text)
        self.assertEqual(r.source, "codegen")

    def test_spell_correction_in_every_model(self) -> None:
        cases = [("nexus-core", "rsut ta fibonacci yaz", "codegen", "Rust"),
                 ("nexus-code", "kotiln de for dongusu", "codegen", "Kotlin"),
                 ("nexus-deep", "kubernets nedir", "kb", "Kubernetes"),
                 ("nexus-mini", "merhabaaa", "engine", "Merhaba"),
                 ("nexus-3d", "kırmızı küpp", "3d", "Kırmızı küp"),
                 ("nexus-video", "dennizde tekne", "video", "deniz")]
        for key, text, src, needle in cases:
            with self.subTest(model=key, text=text):
                r = self.engine(key).answer_ex(text)
                self.assertEqual(r.source, src, r.text[:120])
                self.assertIn("Yazım düzeltildi", r.text)
                self.assertIn(needle, r.text)

    def test_vocab_questions_in_forced_models(self) -> None:
        for key in ("nexus-video", "nexus-3d"):
            with self.subTest(model=key):
                r = self.engine(key).answer_ex("kaç kelime biliyorsun")
                self.assertEqual(r.source, "vocab")
                self.assertFalse(r.artifacts)


if __name__ == "__main__":
    unittest.main()
