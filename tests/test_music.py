"""nexus-musix: makam/usul, heceleme, nota biçimi, besteci, ses, MIDI, beceri ve veri dönüştürücü."""

from __future__ import annotations

import os
import struct
import sys
import tempfile
import unittest
import wave
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from nexus import music as MU  # noqa: E402
from nexus.music import compose as C  # noqa: E402
from nexus.music import lyrics as L  # noqa: E402
from nexus.music import midi as MI  # noqa: E402
from nexus.music import score as S  # noqa: E402
from nexus.music import synth as SY  # noqa: E402
from nexus.music import theory as T  # noqa: E402

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

SYMBTR = ("Sira\tKod\tNota53\tNotaAE\tKoma53\tKomaAE\tPay\tPayda\tMs\tLNS\tBas\tSoz1\tOffset\n"
          "1\t51\t\t\t0\t0\t9\t8\t0\t22\t0\tAksak\t0.0\n"
          "2\t9\tEs\tEs\t-1\t-1\t1\t8\t300\t100\t0\tARANAĞME\t0.1\n"
          "3\t9\tRe5\tD5\t327\t327\t1\t16\t150\t95\t96\t\t0.2\n"
          "4\t9\tDo5#\tC5#\t322\t322\t1\t16\t150\t95\t96\t.\t0.3\n"
          "5\t9\tRe5\tD5\t327\t327\t1\t8\t300\t95\t96\tBir \t0.4\n"
          "6\t9\tMi5\tE5\t336\t336\t1\t8\t300\t95\t96\tha\t0.5\n"
          "7\t9\tRe5\tD5\t327\t327\t1\t8\t300\t95\t96\tber \t0.6\n"
          "8\t9\tDo5#\tC5#\t322\t322\t1\t8\t300\t95\t96\tver\t0.7\n"
          "9\t9\tSi4b\tBb4\t310\t310\t3\t16\t450\t95\t96\tsin \t0.8\n"
          "10\t9\tLa4\tA4\t305\t305\t1\t4\t600\t95\t96\tSAZ\t0.9\n"
          "11\t9\tLa4\tA4\t305\t305\t1\t8\t300\t95\t96\t\t1.0\n")


class TheoryTest(unittest.TestCase):
    def test_scales_are_octaves(self) -> None:
        for m in T.MAKAMS.values():
            with self.subTest(m=m.key):
                self.assertEqual(sum(m.steps), 53)
                sc = m.scale(below=0, above=7)
                self.assertEqual(sc[0], m.karar)
                self.assertEqual(sc[-1] - sc[0], 53)
        self.assertEqual(T.MAKAMS["hicaz"].scale(0, 3), [305, 310, 322, 327])

    def test_usul_groups(self) -> None:
        for u in T.USULS.values():
            with self.subTest(u=u.key):
                self.assertEqual(sum(u.groups()), u.num)
                self.assertEqual(u.strokes[0], (0, "D"))

    def test_find(self) -> None:
        cases = (("hicaz makamında bir şarkı", "hicaz", None), ("rastgele şarkı yap", None, None),
                 ("uşşaktan aksak usulünde", "ussak", "aksak"), ("Kürdilihicazkâr şarkı", "kurdilihicazkar", None),
                 ("ağır aksak hüzzam", "huzzam", "agiraksak"), ("nihavendde düyek", "nihavent", "duyek"),
                 ("aksak semai saba", "saba", "aksaksemai"))
        for text, mk, us in cases:
            with self.subTest(text=text):
                self.assertEqual(T.find_makam(text), mk)
                self.assertEqual(T.find_usul(text), us)
        self.assertEqual(T.makam_for_mood("çok hüzünlü bir şey"), "huzzam")


class LyricsTest(unittest.TestCase):
    def test_syllabify(self) -> None:
        for w, sy in (("gönlümüze", ["gön", "lü", "mü", "ze"]), ("Türkçe", ["Türk", "çe"]), ("şiir", ["şi", "ir"]),
                      ("kitap", ["ki", "tap"]), ("ve", ["ve"]), ("İstanbul", ["İs", "tan", "bul"])):
            self.assertEqual(L.syllabify_word(w), sy)
        self.assertEqual(L.syllables("Bir haber ver"), ["Bir", "ha-", "ber", "ver"])

    def test_split_and_bank(self) -> None:
        self.assertEqual(L.split_lines("Gönlüm sana / düştü yine"), ["Gönlüm sana", "düştü yine"])
        self.assertEqual(len(L.bank_lines("ask", 6, 1)), 6)
        self.assertEqual(L.bank_lines("ask", 6, 1), L.bank_lines("ask", 6, 1))
        self.assertEqual(L.theme_for("denizde gece"), "deniz")
        for lines in L.BANK.values():                     # hepsi sekizli hece ölçüsü
            for ln in lines:
                self.assertEqual(len(L.syllables(ln)), 8, ln)


class ScoreTest(unittest.TestCase):
    def test_roundtrip_and_lenient_parse(self) -> None:
        sc = S.Score("hicaz", "aksak", "sarki", 96, [S.Note(None, Fraction(1, 8), "", "SAZ"),
                                                    S.Note(327, Fraction(3, 16), "Bir"),
                                                    S.Note(322, Fraction(1, 16), "ha-", "ZEMİN"),
                                                    S.Note(318, Fraction(1, 4), "ber")])
        txt = S.encode(sc)
        self.assertEqual(S.encode(S.parse(txt)), txt)
        noisy = txt + "çöp satır\n999 8\n327 0\n327 9/1\n340 8 8\n34 8\n♪ makam:rast\n296 4\n"
        back = S.parse(noisy)
        self.assertEqual(len(back.notes), 4)                   # bozuk satırlar ve ikinci eser atlandı
        self.assertEqual(back.lyrics_lines(), ["Bir", "haber"])          # bölüm etiketi satır böler
        self.assertAlmostEqual(sc.seconds(), 0.625 * 4 * 60 / 96)
        self.assertAlmostEqual(S.koma_to_hz(305), 440.0)
        self.assertAlmostEqual(S.koma_to_hz(358), 880.0)


class ComposeTest(unittest.TestCase):
    def test_structure(self) -> None:
        lines = L.bank_lines("hasret", 6, 2)
        a = C.compose("hicaz", "aksak", tempo=96, seed=5, lyric_lines=lines)
        b = C.compose("hicaz", "aksak", tempo=96, seed=5, lyric_lines=lines)
        self.assertEqual(S.encode(a), S.encode(b))             # aynı tohum, aynı beste
        labels = [n.label for n in a.notes if n.label]
        self.assertEqual(labels, ["SAZ", "ZEMİN", "NAKARAT", "MEYAN", "NAKARAT", "SAZ"])
        bar = T.USULS["aksak"].bar
        self.assertEqual(S.total(a.notes) % bar, 0)            # ölçüler tam
        scale = set(T.MAKAMS["hicaz"].scale(below=4, above=12))
        self.assertTrue(all(n.pitch in scale for n in a.notes if not n.rest))
        self.assertEqual(a.notes[-2].pitch, T.MAKAMS["hicaz"].karar)   # kararda biter (son nota + nefes)
        self.assertEqual(a.lyrics_lines()[:2], lines[:2])
        self.assertNotEqual(S.encode(C.compose("hicaz", "aksak", tempo=96, seed=6, lyric_lines=lines)), S.encode(a))

    def test_fit_lyrics_splits_notes(self) -> None:
        notes = [S.Note(305, Fraction(1, 4)), S.Note(310, Fraction(1, 4))]
        C.fit_lyrics(notes, L.syllables("gönlümüze"))
        self.assertEqual([n.syl for n in notes if n.syl], ["gön-", "lü-", "mü-", "ze"])
        self.assertEqual(S.total(notes), Fraction(1, 2))


class SynthTest(unittest.TestCase):
    @unittest.skipIf(np is None, "numpy yok")
    def test_tuning(self) -> None:
        """Her çalgı 53 komalı perdeyi 3 cent içinde çalar (1 koma = 22,6 cent)."""
        for inst in SY.INSTRUMENTS:
            for k in (274, 305, 322, 349):
                sc = S.Score(tempo=60, notes=[S.Note(k, Fraction(1, 1))])
                pcm = np.array(SY.render(sc, instrument=inst, accompany=False), dtype=float)
                seg = pcm[1500:1500 + 16384] * np.hanning(16384)
                spec = np.abs(np.fft.rfft(seg, 8 * 16384))
                f = np.fft.rfftfreq(8 * 16384, 1 / SY.SR)
                exp = S.koma_to_hz(k)
                band = (f > exp * 0.8) & (f < exp * 1.25)
                cents = 1200 * np.log2(f[band][spec[band].argmax()] / exp)
                self.assertLess(abs(cents), 3.0, (inst, k, cents))

    def test_wav_and_midi(self) -> None:
        sc = C.compose("ussak", "sofyan", tempo=120, seed=1, lyric_lines=["Bir haber ver"], bars_per_line=1)
        usul = T.USULS["sofyan"]
        with tempfile.TemporaryDirectory() as d:
            wav = os.path.join(d, "a.wav")
            SY.write_wav(wav, SY.render(sc, instrument="kanun", usul=usul), SY.SR)
            with wave.open(wav) as w:
                self.assertEqual((w.getnchannels(), w.getsampwidth(), w.getframerate()), (1, 2, SY.SR))
                self.assertAlmostEqual(w.getnframes() / SY.SR, sc.seconds() + 0.6, delta=0.05)
            mid = os.path.join(d, "a.mid")
            MI.write_midi(mid, sc, instrument="ney", usul=usul, title="deneme")
            data = Path(mid).read_bytes()
            self.assertEqual(data[:4], b"MThd")
            fmt, ntrk, ppq = struct.unpack(">HHH", data[8:14])
            self.assertEqual((fmt, ntrk, ppq), (1, 3, MI.PPQ))
            self.assertEqual(data.count(b"MTrk"), 3)
        n, bend = MI.midi_pitch(305)
        self.assertEqual((n, bend), (69, 8192))
        n, bend = MI.midi_pitch(313)                           # segâh: La'dan 8 koma tiz, Si'den biraz pest
        self.assertEqual(n, 71)
        self.assertLess(bend, 8192)


class SkillTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("NEXUS_OUT")
        os.environ["NEXUS_OUT"] = self.tmp.name

    def tearDown(self) -> None:
        if self.old is None:
            os.environ.pop("NEXUS_OUT", None)
        else:
            os.environ["NEXUS_OUT"] = self.old
        self.tmp.cleanup()

    def test_triggers(self) -> None:
        for t in ("hicaz makamında bir şarkı yap", "bana bir beste yapar mısın", "uşşak şarkı besteler misin",
                  "neşeli bir türkü üret"):
            self.assertTrue(MU.wants_music(t), t)
        for t in ("şarkı nedir", "en iyi şarkılar hangileri", "bir video yap", "rastgele sayı üret",
                  "şarkı sözlerini nasıl yazarım", "python ile müzik çalar kodu yaz", "/muzik hicaz"):
            self.assertFalse(MU.wants_music(t), t)

    def test_prompt(self) -> None:
        s = MU.parse_prompt("uşşak aksak hızlı şarkı, ud ile, 40 saniye, sözleri: Gönlüm sana / Düştü yine")
        self.assertEqual((s.makam, s.usul, s.instrument), ("ussak", "aksak", "ud"))
        self.assertEqual(s.lyric_lines, ["Gönlüm sana", "Düştü yine"])
        self.assertTrue(s.user_lyrics)
        self.assertEqual(s.seconds, 40)
        self.assertGreater(s.tempo, MU.BASE_TEMPO["aksak"])
        self.assertFalse(MU.parse_prompt("davulsuz rast").percussion)
        self.assertEqual(MU.parse_prompt("hüzünlü şarkı").makam, "huzzam")
        self.assertEqual(MU.parse_prompt('"Bahar geldi dallar çiçek" diye şarkı yap').lyric_lines,
                         ["Bahar geldi dallar çiçek"])

    def test_handle_rule_based(self) -> None:
        state = {}
        r = MU.handle("hicaz makamında 20 saniyelik hüzünlü bir şarkı yap", state)
        self.assertIsNotNone(r)
        self.assertEqual(r.source, "music")
        art = r.artifacts[0]
        self.assertEqual(art.kind, "audio")
        for k in ("wav", "mid", "lrc", "txt"):
            self.assertTrue(Path(art.files[k]).is_file(), k)
        if MU.ffmpeg_path():
            self.assertTrue(Path(art.files["mp3"]).is_file())
        self.assertEqual(state["music.last"], art.path)
        self.assertIn("Hicaz makamı", r.text)
        self.assertIn("Kural tabanlı", r.text)
        self.assertIsNone(MU.handle("bugün hava nasıl", {}))
        self.assertIsNotNone(MU.handle("bugün hava nasıl", {"music.force": True}))   # nexus-musix modeli

    def test_neural_path_with_fake_net(self) -> None:
        from nexus import neural as NN
        body = "\n".join("%d %s %s" % (p, d, s) for p, d, s in
                         [(305, "8", "Ay"), (310, "8", "dı-"), (322, "8", "nım"), (327, "4", "")] * 8)

        class FakeNet:
            ctx = 512
            calls = []

            def generate(self, prompt, **kw):
                FakeNet.calls.append(prompt)
                return body + "\n♪ makam:rast\n"

        NN.reset()
        NN._cache["nexus-musix"] = FakeNet()
        try:
            res = MU.generate("hicaz aksak şarkı 15 saniye", formats=("txt",),
                              out_stem=Path(self.tmp.name) / "n")
            self.assertTrue(res.neural)
            self.assertTrue(FakeNet.calls[0].startswith("♪ makam:hicaz form:sarki usul:aksak tempo:"))
            self.assertEqual(res.score.notes[0].pitch, 305)
            self.assertLessEqual(res.seconds, 15 + 3)
            res2 = MU.generate("hicaz aksak şarkı, sözleri: Gönlüm sana düştü yine", formats=("txt",),
                               out_stem=Path(self.tmp.name) / "m")
            self.assertEqual(res2.score.lyrics_lines()[0], "Gönlüm sana düştü yine")
        finally:
            NN.reset()


class MusixDataTest(unittest.TestCase):
    def test_convert_and_main(self) -> None:
        import musix_veri as MV
        sc = MV.convert("hicaz--sarki--aksak--deneme--anon.txt", SYMBTR)
        self.assertEqual((sc.makam, sc.form, sc.usul), ("hicaz", "sarki", "aksak"))
        self.assertEqual(sc.tempo, 100)                        # 1/8 = 300 ms -> dörtlük 600 ms
        self.assertEqual([n.syl for n in sc.notes if n.syl], ["Bir", "ha-", "ber", "ver-", "sin"])
        self.assertEqual(sc.notes[0].label, "ARANAĞME")
        self.assertTrue(sc.notes[0].rest)
        self.assertEqual(sc.notes[-2].label, "SAZ")
        self.assertEqual(sc.notes[-3].dur, Fraction(3, 16))
        self.assertTrue(MV.is_label("NAKARAT") and not MV.is_label("Bir "))
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "txt"
            src.mkdir()
            for i in range(40):
                (src / ("hicaz--sarki--aksak--e%02d--anon.txt" % i)).write_text(SYMBTR, encoding="utf-8")
            (src / "bozuk--x--y--z--w.txt").write_text("çöp", encoding="utf-8")
            out = Path(d) / "veri"
            self.assertEqual(MV.main(["--kaynak", str(d), "--cikti", str(out), "--sinama-her", "5"]), 0)
            train = (out / "musix.txt").read_text(encoding="utf-8")
            val = (out / "musix-sinama.txt").read_text(encoding="utf-8")
            self.assertEqual(train.count("♪") + val.count("♪"), 40)
            self.assertGreater(val.count("♪"), 0)
            self.assertEqual(len(S.parse(train).notes), 10)
            import json
            ozet = json.loads((out / "musix-ozet.json").read_text(encoding="utf-8"))
            self.assertEqual((ozet["eser"], ozet["atlanan"]), (40, 1))


class TrainerValTest(unittest.TestCase):
    @unittest.skipIf(np is None, "numpy yok")
    def test_val_windows(self) -> None:
        import sinir_egit as SE
        val = np.arange(1, 2001, dtype=np.int64) % 200
        x, y = SE.val_windows(val, 64, n=16)
        self.assertEqual(x.shape, (16, 64))
        self.assertTrue((x[:, 1:] == y[:, :-1]).all())
        self.assertEqual(SE.val_windows(val[:50], 64)[0].shape[0], 0)


if __name__ == "__main__":
    unittest.main()
