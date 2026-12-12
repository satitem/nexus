"""webgen testleri: tüm sayfa türleri, HTML yapısı, dış kaynak yok, JS sözdizimi, kaçış, yönlendirme."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from nexus import webgen

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Balance(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.titles, self.scripts, self._in_script = [], [], 0, [], False
        self._buf = []

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.titles += 1
        if tag == "script":
            self._in_script, self._buf = True, []
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag == "script":
            self.scripts.append("".join(self._buf))
            self._in_script = False
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append("beklenmeyen </%s> (yığın: %s)" % (tag, self.stack[-3:]))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()

    def handle_data(self, data):
        if self._in_script:
            self._buf.append(data)


class TempOut(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="nexus-webgen-test-")
        self._old = os.environ.get("NEXUS_OUT")
        os.environ["NEXUS_OUT"] = self.tmp

    def tearDown(self) -> None:
        if self._old is None:
            os.environ.pop("NEXUS_OUT", None)
        else:
            os.environ["NEXUS_OUT"] = self._old
        shutil.rmtree(self.tmp, ignore_errors=True)


class KindsTest(TempOut):
    def test_every_kind_builds_valid_selfcontained_html(self) -> None:
        node = shutil.which("node")
        kinds = webgen.kinds()
        self.assertGreaterEqual(len(kinds), 26)
        for key, desc in kinds:
            with self.subTest(kind=key):
                spec = webgen.PageSpec(kind=key, title="Deneme " + key, subtitle="", accent="#3b82f6",
                                       theme="dark", sections=[], items=[], extra={}, understood=[])
                html = webgen.build(spec)
                self.assertLess(len(html.encode("utf-8")), 80 * 1024 + 1)
                self.assertIn('<html lang="tr"', html)
                self.assertIn('name="viewport"', html)
                self.assertNotRegex(html, r'(?:src|href)\s*=\s*["\']https?://')
                self.assertNotIn("@import", html)
                self.assertNotRegex(html, r"url\(\s*['\"]?https?:")
                self.assertNotIn("eval(", html)
                self.assertNotIn("new Function", html)
                b = Balance()
                b.feed(html)
                b.close()
                self.assertEqual(b.titles, 1)
                self.assertEqual(b.errors, [], b.errors[:3])
                if node:
                    for i, js in enumerate(b.scripts):
                        if not js.strip():
                            continue
                        f = Path(self.tmp) / ("%s_%d.js" % (key, i))
                        f.write_text(js, encoding="utf-8")
                        r = subprocess.run([node, "--check", str(f)], capture_output=True, text=True, timeout=60)
                        self.assertEqual(r.returncode, 0, "%s: %s" % (key, r.stderr[-400:]))

    def test_title_is_escaped(self) -> None:
        spec = webgen.PageSpec(kind="landing", title="<script>alert(1)</script>", subtitle="", accent="#ff0000",
                               theme="dark", sections=[], items=[], extra={}, understood=[])
        html = webgen.build(spec)
        self.assertNotIn("<script>alert(1)</script>", html)


class RoutingTest(TempOut):
    POSITIVE = [
        ("portföy sitesi yap", "portfolio"), ("Gubi Kafe için menü sayfası", "restaurant"),
        ("html ile hesap makinesi", "calculator"), ("javascript ile yılan oyunu", "game_snake"),
        ("tarayıcıda çalışan xox oyunu", "game_tictactoe"), ("yapılacaklar listesi sayfası", "todo"),
        ("yılbaşına geri sayım sayfası", "countdown"), ("özgeçmiş sitesi oluştur", "cv"),
        ("3d web sitesi yap", "scene3d"), ("fiyat tablosu sayfası", "pricing"),
    ]
    NEGATIVE = ["python ile hesap makinesi yaz", "web sitesi nasıl yapılır", "html nedir", "sayfa sayısı",
                "javascript'te for döngüsü", "3d küp yap", "gün batımı videosu", "merhaba", "12*(3+4)", ""]

    def test_positive(self) -> None:
        for text, kind in self.POSITIVE:
            with self.subTest(text=text):
                spec = webgen.parse(text)
                self.assertIsNotNone(spec)
                self.assertEqual(spec.kind, kind)
        st = {}
        r = webgen.handle("portföy sitesi yap", st)
        self.assertIsNotNone(r)
        self.assertEqual(r.artifacts[0].kind, "web")
        self.assertTrue(Path(st["webgen.last"]).exists())

    def test_negative(self) -> None:
        for text in self.NEGATIVE:
            with self.subTest(text=text):
                self.assertIsNone(webgen.handle(text, {}))


if __name__ == "__main__":
    unittest.main()
