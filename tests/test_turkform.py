"""Kurallı Türkçe çekim (nexus/turkform.py) ve 5.000.000 yeni biçim testleri."""

import random
import unittest

from nexus import turkform as T


class SoundRulesTest(unittest.TestCase):
    """Ses kuralları: ünlü uyumu, sert ünsüz benzeşmesi, kaynaştırma, yumuşama."""

    def r(self, base, pat, back=None, rnd=None):
        b, rr = T.harmony_of(base)
        return T.realize(base, pat, b if back is None else back, rr if rnd is None else rnd)

    def test_harmony(self):
        self.assertEqual(self.r("kitap", "lAr"), "kitaplar")
        self.assertEqual(self.r("ev", "lAr"), "evler")
        self.assertEqual(self.r("göz", "lArImIzDAn"), "gözlerimizden")
        self.assertEqual(self.r("okul", "lArImIzDAn"), "okullarımızdan")

    def test_hard_consonant(self):
        self.assertEqual(self.r("kitap", "DA"), "kitapta")
        self.assertEqual(self.r("ağaç", "DAn"), "ağaçtan")
        self.assertEqual(self.r("ev", "DA"), "evde")

    def test_buffers(self):
        self.assertEqual(self.r("araba", "YA"), "arabaya")
        self.assertEqual(self.r("araba", "SINDAn"), "arabasından")
        self.assertEqual(self.r("araba", "NIn"), "arabanın")
        self.assertEqual(self.r("hasta", "YDIm"), "hastaydım")
        self.assertEqual(self.r("çocuk", "YDIm"), "çocuktum")

    def test_soft_future(self):
        self.assertEqual(self.r("gelecek", "~Im"), "geleceğim")
        self.assertEqual(self.r("okuyacak", "~ImIzDAn"), "okuyacağımızdan")

    def test_ki_and_ken_do_not_harmonize(self):
        self.assertEqual(self.r("okul", "DAki"), "okuldaki")
        self.assertEqual(self.r("çocuk", "Yken"), "çocukken")
        self.assertEqual(self.r("araba", "Yken"), "arabayken")


class RecognizerTest(unittest.TestCase):
    GOOD = ["kitaplarımızdan", "geldiğimde", "gelmesinden", "okuyamıyorum", "evdeyken", "gideceğimizi",
            "yaptıklarımızdan", "öğretmenlerimizden", "bilgisayarlarımızda", "söylüyorduk", "geliyorum",
            "gelmedikçe", "gelmeksizin", "arabanızınkiler"]
    BAD = ["kitapı", "gelyorum", "asdfgh", "evlerlerde", "geldiğimdeee", "okuyamıyom", "kitaplarımızdann"]

    def test_good_forms(self):
        for w in self.GOOD:
            self.assertTrue(T.is_form(w), w)

    def test_bad_forms(self):
        for w in self.BAD:
            self.assertFalse(T.is_form(w), w)

    def test_analyze(self):
        self.assertEqual(T.analyze("kitaplarımızdan"), ("kitap", "n", "larımızdan"))
        self.assertEqual(T.analyze("geldiğimde")[0], "gel")
        self.assertEqual(T.analyze("Kitaplarımızdan")[0], "kitap")
        self.assertIsNone(T.analyze("ab"))
        self.assertIsNone(T.analyze("kitap123"))

    def test_generated_forms_are_recognized(self):
        entries = list(T.iter_bases())
        self.assertGreater(len(entries), 20000)
        rng = random.Random(7)
        for _ in range(400):
            base, btype, back, rnd, limit = rng.choice(entries)
            for form in rng.sample(T.forms_of(base, btype, back, rnd, limit), 3) if \
                    len(T.forms_of(base, btype, back, rnd, limit)) >= 3 else T.forms_of(base, btype, back, rnd, limit):
                self.assertTrue(T.is_form(form), (base, btype, form))


class MetadataTest(unittest.TestCase):
    def test_counts(self):
        meta = T.metadata()
        self.assertEqual(meta["sayılar"]["yeni_biçim"], 5000000)
        self.assertEqual(meta["tüm_sözlük_farklı_kelime"], 5705813)
        self.assertGreater(meta["sayılar"]["fiil_kökü"], 1000)
        self.assertGreater(meta["sayılar"]["isim_kökü"], 5000)

    def test_total_words(self):
        from nexus import vocab60k
        t = vocab60k.total_words()
        self.assertEqual(t["çekim"], 5000000)
        self.assertEqual(t["toplam_farklı"], 5705813)


class IntegrationTest(unittest.TestCase):
    def test_vocab_lookup(self):
        from nexus import vocab60k
        self.assertTrue(vocab60k.contains_any("öğretmenlerimizden"))
        r = vocab60k.handle("öğretmenlerimizden kelimesi var mı")
        self.assertIn("öğretmen", r.text)
        self.assertIn("Evet", r.text)

    def test_choice_question_not_spell_corrected(self):
        from nexus.answer import AnswerEngine
        e = AnswerEngine()
        r = e.answer_ex("okuyamıyorum mu okuyamıyom mu doğru")
        self.assertIn("Doğrusu **okuyamıyorum**", r.text)
        self.assertNotIn("Yazım düzeltildi", r.text)

    def test_spell_keeps_valid_forms(self):
        from nexus import spell
        for w in ("öğretmenlerimizden", "gideceğimizi", "okuyamıyorum"):
            fixed, fixes = spell.correct(w + " nedir", depth=2)
            self.assertEqual(fixes, [], w)

    def test_stats_reply(self):
        from nexus import vocab60k
        r = vocab60k.handle("kaç kelime biliyorsun")
        self.assertIn("5.705.813", r.text)
        self.assertIn("5.000.000", r.text)


if __name__ == "__main__":
    unittest.main()
