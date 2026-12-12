"""nexus-video testleri: istem çözümleme, GIF yapısı, belirlenimcilik, sınırlar, sohbet becerisi."""

from __future__ import annotations

import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from nexus import video
from nexus.video import gif as G
from nexus.video import prompt as P

SMALL = dict(seconds=1.0, fps=8, size=(96, 54))


class TempOut(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="nexus-video-test-")
        self._old = os.environ.get("NEXUS_OUT")
        os.environ["NEXUS_OUT"] = self.tmp

    def tearDown(self) -> None:
        if self._old is None:
            os.environ.pop("NEXUS_OUT", None)
        else:
            os.environ["NEXUS_OUT"] = self._old
        shutil.rmtree(self.tmp, ignore_errors=True)


class ParseTest(unittest.TestCase):
    CASES = [
        # (istem, gök, arazi, efekt, aktör türü, 3B, yazı)
        ("gün batımında denizde yüzen bir tekne", "sunset", "sea", None, "boat", False, False),
        ("gece şehirde yağmur", "night", "city", "rain", None, False, False),
        ("kar yağan orman", None, "forest", "snow", None, False, False),
        ("zıplayan kırmızı top", None, None, None, "ball", False, False),
        ("roket fırlatma", None, None, None, "rocket", False, False),
        ("havai fişek gösterisi", None, None, "fireworks", None, False, False),
        ("kuzey ışıkları", None, None, "aurora", None, False, False),
        ("balık sürüsü", None, None, None, "fish", False, False),
        ("dönen kırmızı küp", None, None, None, None, True, False),
        ("dönen dünya", None, None, None, "planet", False, False),
        ("'Merhaba Dünya' yazısı", None, None, None, None, False, True),
        ("çöl", None, "desert", None, None, False, False),
        ("uzayda yıldızlar", "space", None, None, None, False, False),
        ("su altı", "underwater", None, None, None, False, False),
        ("synthwave", "synthwave", None, None, None, False, False),
        ("fırtına ve şimşek", None, None, "storm", None, False, False),
        ("soldan sağa giden araba", None, None, None, "car", False, False),
        ("uçan kuşlar", None, None, None, "bird", False, False),
        ("gökkuşağı", None, None, "rainbow", None, False, False),
        ("kamp ateşi", None, None, "fire", None, False, False),
    ]

    def test_table(self) -> None:
        for text, sky, terrain, effect, actor, is3d, has_title in self.CASES:
            with self.subTest(text=text):
                spec = video.parse(text)
                shot = spec.shots[0]
                if sky:
                    self.assertEqual(shot.sky, sky)
                if terrain:
                    self.assertEqual(shot.terrain, terrain)
                if effect:
                    self.assertIn(effect, shot.effects)
                if actor:
                    self.assertIn(actor, [a.kind for a in shot.actors])
                self.assertEqual(bool(shot.model3d), is3d)
                if has_title:
                    self.assertTrue(any(g.text for g in shot.graphics))

    def test_multi_shot_and_duration(self) -> None:
        spec = video.parse("önce gün doğuyor, sonra kuşlar uçuyor")
        self.assertEqual(len(spec.shots), 2)
        self.assertAlmostEqual(sum(s.seconds for s in spec.shots), spec.seconds, places=3)
        self.assertEqual(video.parse("5 saniyelik havai fişek").seconds, 5.0)

    def test_formats_and_style(self) -> None:
        self.assertEqual((video.parse("dikey video deniz").width, video.parse("dikey video deniz").height), (180, 320))
        self.assertEqual(video.parse("kare format orman").width, 240)
        self.assertEqual(video.parse("eski film stilinde çöp adam").style, "oldfilm")
        self.assertEqual(video.parse("piksel stilde araba").style, "pixel")
        self.assertTrue(video.parse("mp4 olarak deniz videosu").want_mp4)
        self.assertTrue(video.parse("deniz gifi yap").want_gif)
        self.assertTrue(video.parse("gif olarak havai fişek").want_gif)
        self.assertFalse(video.parse("deniz videosu yap").want_gif)

    def test_limits(self) -> None:
        spec = video.parse("30 saniyelik deniz")
        self.assertLessEqual(spec.seconds, video.MAX_SECONDS)
        spec = video.parse("1920x1080 deniz")
        self.assertLessEqual(spec.width, 640)
        self.assertLessEqual(spec.height, 360)
        self.assertLessEqual(spec.frames, video.MAX_FRAMES)

    def test_fuzz_never_raises(self) -> None:
        rng = random.Random(7)
        alphabet = "abcçdefgğhıijklmnoöprsştuüvyz 0123456789'\".,!?-xX"
        for _ in range(150):
            s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))
            spec = video.parse(s)
            self.assertTrue(spec.shots)

    def test_seed_is_stable(self) -> None:
        self.assertEqual(video.parse("deniz").seed, video.parse("deniz").seed)
        self.assertEqual(P.seed_of("deniz"), video.parse("deniz").seed)


class GenerateTest(TempOut):
    def test_gif_structure_and_roundtrip(self) -> None:
        res = video.generate("zıplayan kırmızı top", formats=("gif", "png"), **SMALL)
        data = res.files["gif"].read_bytes()
        self.assertTrue(data.startswith(b"GIF89a"))
        self.assertIn(b"NETSCAPE2.0", data)
        self.assertTrue(data.endswith(b"\x3b"))
        dec = G.decode(data)
        self.assertEqual((dec.width, dec.height), (96, 54))
        self.assertEqual(dec.loop, 0)
        self.assertEqual(len(dec.rgb(0)), 96 * 54 * 3)
        self.assertEqual(len(dec.frames), res.frames)
        self.assertEqual(res.frames, 8)
        self.assertEqual(sum(dec.delays), 100)          # 1 sn = 100 cs
        png = res.files["png"].read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_pil_decodes_if_available(self) -> None:
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("PIL yok")
        res = video.generate("gece şehirde yağmur", formats=("gif",), **SMALL)
        with Image.open(res.files["gif"]) as im:
            self.assertEqual(im.size, (96, 54))
            self.assertEqual(getattr(im, "n_frames", 1), res.frames)

    def test_deterministic(self) -> None:
        a = video.generate("havai fişek", formats=("gif",), out_stem=Path(self.tmp) / "a", **SMALL)
        b = video.generate("havai fişek", formats=("gif",), out_stem=Path(self.tmp) / "b", **SMALL)
        self.assertEqual(a.files["gif"].read_bytes(), b.files["gif"].read_bytes())

    def test_unknown_prompt_makes_title_card(self) -> None:
        res = video.generate("qwzx blorp", formats=("gif",), **SMALL)
        self.assertTrue(res.files["gif"].exists())
        self.assertTrue(any("başlık kartı" in n for n in res.notes))

    def test_3d_shot(self) -> None:
        res = video.generate("dönen kırmızı küp", formats=("gif",), **SMALL)
        self.assertEqual(res.frames, 8)
        self.assertFalse(any("kullanılamadı" in n for n in res.notes), res.notes)

    def test_option_clamping(self) -> None:
        res = video.generate("deniz", formats=("gif",), seconds=1.0, fps=99, size=(2000, 2000))
        self.assertLessEqual(res.fps, video.MAX_FPS)
        self.assertLessEqual(res.width, 640)
        self.assertLessEqual(res.height, 360)
        self.assertEqual(res.width % 2, 0)

    def test_mp4_with_ffmpeg(self) -> None:
        if not video.ffmpeg_path() or not shutil.which("ffprobe"):
            self.skipTest("ffmpeg/ffprobe yok")
        def probe(mp4):
            return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                   "-show_entries", "stream=width,height,nb_read_frames", "-of", "csv=p=0",
                                   str(mp4)], capture_output=True, text=True, timeout=120).stdout.strip()
        res = video.generate("deniz", formats=("mp4",), uhd=False, **SMALL)
        mp4 = res.files.get("mp4")
        self.assertIsNotNone(mp4, res.notes)
        self.assertEqual(probe(mp4).split(",")[:2], ["96", "54"])
        big = video.generate("deniz", formats=("mp4", "png"), out_stem=Path(self.tmp) / "uhd", **SMALL)
        self.assertIsNotNone(big.files.get("mp4"), big.notes)
        self.assertEqual(probe(big.files["mp4"]).split(","), ["3840", "2160", str(big.frames)])
        self.assertEqual((big.out_width, big.out_height), (3840, 2160))
        from nexus.video.encode import read_png
        self.assertEqual(read_png(big.files["png"].read_bytes())[:2], (3840, 2160))
        self.assertIn("4K", big.size_text)

    def _env(self, value):
        old = os.environ.get("NEXUS_FFMPEG")
        os.environ["NEXUS_FFMPEG"] = value
        self.addCleanup(lambda: os.environ.pop("NEXUS_FFMPEG", None) if old is None
                        else os.environ.__setitem__("NEXUS_FFMPEG", old))

    def test_default_is_mp4_without_gif(self) -> None:
        if not video.ffmpeg_path():
            self.skipTest("ffmpeg yok")
        res = video.generate("zıplayan kırmızı top", out_stem=Path(self.tmp) / "v", **SMALL)
        self.assertEqual(sorted(res.files), ["mp4", "png"], res.notes)
        self.assertTrue(res.files["mp4"].read_bytes()[4:8] == b"ftyp")
        self.assertFalse((Path(self.tmp) / "v.gif").exists())
        both = video.generate("zıplayan kırmızı top gif olarak", out_stem=Path(self.tmp) / "g", **SMALL)
        self.assertEqual(sorted(both.files), ["gif", "mp4", "png"], both.notes)

    def test_no_ffmpeg_falls_back_to_gif(self) -> None:
        self._env(str(Path(self.tmp) / "ffmpeg-yok.exe"))
        res = video.generate("deniz", out_stem=Path(self.tmp) / "v", **SMALL)
        self.assertEqual(sorted(res.files), ["gif", "png"])
        self.assertTrue(res.files["gif"].read_bytes().startswith(b"GIF89a"))
        self.assertTrue(any("ffmpeg bulunamadı" in n for n in res.notes), res.notes)

    def test_failing_ffmpeg_falls_back_to_gif(self) -> None:
        self._env(sys.executable)          # ffmpeg seçeneklerini anlamaz, hata verip çıkar
        res = video.generate("deniz", out_stem=Path(self.tmp) / "v", **SMALL)
        self.assertNotIn("mp4", res.files)
        self.assertFalse((Path(self.tmp) / "v.mp4").exists())
        self.assertTrue(res.files["gif"].read_bytes().startswith(b"GIF89a"))
        self.assertEqual(len(G.decode(res.files["gif"].read_bytes()).frames), res.frames)
        self.assertTrue(any("Yerine GIF" in n for n in res.notes), res.notes)


class HandleTest(TempOut):
    def test_positive(self) -> None:
        state = {}
        r = video.handle("gün batımı videosu yap", state)
        self.assertIsNotNone(r)
        self.assertEqual(r.source, "video")
        self.assertEqual(r.artifacts[0].kind, "video")
        self.assertTrue(Path(state["video.last"]).exists())
        self.assertIn("nexus-video", r.text)

    def test_negative(self) -> None:
        for text in ("video nasıl izlenir", "youtube videosu indir", "video düzenleme programı öner",
                     "film öner", "video kartı nedir", "animasyon nedir", "gif ne demek", "merhaba",
                     "python'da fibonacci yaz", "3d küp yap", "12*(3+4)", ""):
            with self.subTest(text=text):
                self.assertIsNone(video.handle(text, {}))

    def test_forced_model(self) -> None:
        r = video.handle("deniz ve tekne", {"video.force": True})
        self.assertIsNotNone(r)
        self.assertEqual(r.artifacts[0].kind, "video")

    def test_capabilities(self) -> None:
        text = video.capabilities()
        self.assertIn("sinir ağı değildir", text)
        self.assertIn("Kamera", text)
        r = video.handle("nexus-video neler yapabilir", {})
        self.assertIsNotNone(r)
        self.assertNotIn(r.artifacts and r.artifacts[0].kind, ("video",))

    def test_artifacts_disabled(self) -> None:
        r = video.handle("deniz videosu yap", {"artifacts.disabled": True})
        self.assertIsNotNone(r)
        self.assertFalse(r.artifacts)


if __name__ == "__main__":
    unittest.main()
