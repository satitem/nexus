"""Terminal (CLI) testleri: bayraklar, tek seferlik komutlar, borulu sohbet, UTF-8 çıktı."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(args, stdin: str = "", env_extra=None, timeout: int = 240):
    env = dict(os.environ)
    env.pop("PYTHONIOENCODING", None)
    env["PYTHONUTF8"] = "0"                 # Türkçe Windows konsolunu (cp1254) taklit et
    env["NEXUS_OFFLINE"] = "1"
    # kullanıcının kurduğu sinir ağı ağırlıkları (~/.nexus/sinir) testleri etkilemesin: ağsız davranış sınanır
    env["NEXUS_SINIR"] = str(Path(tempfile.gettempdir()) / "nexus-test-sinir-yok")
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-B", "-m", "nexus.main"] + list(args), input=stdin.encode("utf-8"),
                       capture_output=True, cwd=str(ROOT), env=env, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


class CliTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="nexus-cli-test-")
        self.env = {"NEXUS_OUT": self.tmp}

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_version_and_list(self) -> None:
        rc, out, err = run_cli(["--version"])
        self.assertEqual(rc, 0, err)
        self.assertIn("nexus", out)
        rc, out, err = run_cli(["--list"], env_extra=self.env)
        self.assertEqual(rc, 0, err)
        for key in ("nexus-mini", "nexus-core", "nexus-code", "nexus-deep", "nexus-video", "nexus-3d"):
            self.assertIn(key, out)

    def test_one_shot_code(self) -> None:
        rc, out, err = run_cli(["--kod", "python'da fibonacci yaz"], env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertIn("0 1 1 2 3 5 8 13 21 34", out)
        self.assertNotIn("Traceback", err)

    def test_one_shot_3d_and_page(self) -> None:
        rc, out, err = run_cli(["--3d", "kırmızı küp"], env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertTrue(list(Path(self.tmp, "3d").glob("*.stl")))
        rc, out, err = run_cli(["--sayfa", "yapılacaklar listesi sayfası"], env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertTrue(list(Path(self.tmp, "web").glob("*.html")))

    def test_one_shot_video(self) -> None:
        rc, out, err = run_cli(["--video", "havai fişek", "--saniye", "1"], env_extra=self.env)
        self.assertEqual(rc, 0, err)
        made = [p.suffix for p in Path(self.tmp, "video").iterdir()]
        self.assertTrue(".mp4" in made or ".gif" in made, made)    # MP4 (ffmpeg yoksa GIF)
        if shutil.which("ffmpeg"):
            self.assertNotIn(".gif", made)

    def test_piped_chat(self) -> None:
        script = "\n".join(["merhaba", "/web kapat", "python da faktoriyel yaz", "/calistir -y",
                            "/sozluk kitap", "/bilinmeyen", "/exit"]) + "\n"
        rc, out, err = run_cli(["-m", "core"], stdin=script, env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("Traceback", out + err)
        self.assertIn("Merhaba", out)
        self.assertIn("10! = 3628800", out)
        self.assertIn("Bilinmeyen komut", out)
        self.assertIn("Görüşmek üzere", out)

    def test_web_layer_commands_offline(self) -> None:
        # 1.4.2+ web katmanı komutları birleşik sürümde de çalışır; --no-web ile açılamaz.
        rc, out, err = run_cli(["--no-web", "-m", "core"], stdin="/web durum\n/web on\n/web off\n/exit\n",
                               env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertIn("Otomatik web katmanı: kapalı", out)
        self.assertIn("web açılamaz", out)
        self.assertIn("Web katmanı kapalı", out)

    def test_word_count_mentions_wordbank(self) -> None:
        rc, out, err = run_cli(["--kod", "kaç kelime biliyorsun"], env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertIn("60.000", out)
        self.assertIn("150.000", out)

    def test_calistir_without_code(self) -> None:
        rc, out, err = run_cli(["-m", "core"], stdin="/calistir -y\n/exit\n", env_extra=self.env)
        self.assertEqual(rc, 0, err)
        self.assertIn("Çalıştırılacak kod yok", out)


if __name__ == "__main__":
    unittest.main()
