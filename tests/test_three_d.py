"""nexus-3d testleri: şekiller, istem çözümleme, dışa aktarma, render, sohbet becerisi."""

from __future__ import annotations

import json
import os
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path

from nexus import three_d


def signed_volume(mesh) -> float:
    v = mesh.vertices
    vol = 0.0
    for a, b, c in mesh.triangles():
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = v[a], v[b], v[c]
        vol += (x1 * (y2 * z3 - y3 * z2) - x2 * (y1 * z3 - y3 * z1) + x3 * (y1 * z2 - y2 * z1)) / 6.0
    return vol


class TempOut(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="nexus-3d-test-")
        self._old = os.environ.get("NEXUS_OUT")
        os.environ["NEXUS_OUT"] = self.tmp

    def tearDown(self) -> None:
        if self._old is None:
            os.environ.pop("NEXUS_OUT", None)
        else:
            os.environ["NEXUS_OUT"] = self._old
        shutil.rmtree(self.tmp, ignore_errors=True)


class SceneTest(unittest.TestCase):
    PROMPTS = ["küp", "kırmızı küre", "simit", "piramit", "10 basamaklı merdiven", "20 dişli çark",
               "vazo", "ev", "çam ağacı", "bir masa ve dört sandalye", "roket", "kardan adam", "robot",
               "satürn", "8x8 labirent", "şehir", "zar", "3d yazı NEXUS", "su molekülü", "DNA sarmalı"]

    def test_vocabulary_size(self) -> None:
        self.assertGreaterEqual(len(three_d.shapes()), 40)

    def test_prompts_build(self) -> None:
        for p in self.PROMPTS:
            with self.subTest(p=p):
                sc = three_d.build_scene(p)
                self.assertIsNotNone(sc)
                self.assertTrue(sc.parts)
                tris = sum(pt.mesh.tri_count() for pt in sc.parts)
                self.assertGreater(tris, 0)
                self.assertLessEqual(tris, 120000)
                (mn, mx) = sc.parts[0].mesh.bounds()
                self.assertTrue(all(a <= b for a, b in zip(mn, mx)))

    def test_closed_solids_point_outward(self) -> None:
        for p in ("küp", "küre", "silindir", "koni", "simit"):
            with self.subTest(p=p):
                sc = three_d.build_scene(p)
                self.assertGreater(signed_volume(sc.parts[0].mesh), 0.0)

    def test_counts_and_colors(self) -> None:
        sc = three_d.build_scene("bir masa ve dört sandalye")
        self.assertGreaterEqual(len(sc.parts), 5)
        sc = three_d.build_scene("kırmızı küp")
        r, g, b = sc.parts[0].color
        self.assertGreater(r, g)
        self.assertGreater(r, b)

    def test_unknown_returns_none(self) -> None:
        self.assertIsNone(three_d.build_scene("qwzx blorp"))

    def test_deterministic(self) -> None:
        a = three_d.scene_json(three_d.build_scene("şehir"))
        b = three_d.scene_json(three_d.build_scene("şehir"))
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))

    def test_render_rgb(self) -> None:
        sc = three_d.build_scene("ev ve bahçesinde iki ağaç")
        rgb = three_d.render_rgb(sc, 64, 48, yaw_deg=30.0, pitch_deg=20.0)
        self.assertEqual(len(rgb), 64 * 48 * 3)
        self.assertGreater(len(set(rgb[i:i + 3] for i in range(0, len(rgb), 3))), 8)


class ExportTest(TempOut):
    def test_all_formats(self) -> None:
        sc = three_d.build_scene("kırmızı küp")
        files = three_d.export(sc, Path(self.tmp) / "kup")
        for fmt in ("obj", "mtl", "stl", "gltf", "html", "png"):
            self.assertIn(fmt, files)
            self.assertTrue(files[fmt].exists(), fmt)
        tris = sum(pt.mesh.tri_count() for pt in sc.parts)
        # STL: 80 bayt başlık + 4 bayt sayı + üçgen başına 50 bayt
        data = files["stl"].read_bytes()
        self.assertEqual(struct.unpack("<I", data[80:84])[0], tris)
        self.assertEqual(len(data), 84 + 50 * tris)
        # OBJ: yüz indisleri geçerli
        nv, faces = 0, []
        for line in files["obj"].read_text(encoding="utf-8").splitlines():
            if line.startswith("v "):
                nv += 1
            elif line.startswith("f "):
                faces.extend(int(tok.split("/")[0]) for tok in line.split()[1:])
        self.assertTrue(faces)
        self.assertTrue(all(1 <= i <= nv for i in faces))
        # glTF: JSON + gömülü tampon uzunluğu
        g = json.loads(files["gltf"].read_text(encoding="utf-8"))
        self.assertEqual(g["asset"]["version"], "2.0")
        import base64
        uri = g["buffers"][0]["uri"]
        raw = base64.b64decode(uri.split(",", 1)[1])
        self.assertEqual(len(raw), g["buffers"][0]["byteLength"])
        for acc in g["accessors"]:
            if acc.get("type") == "VEC3" and "min" in acc:
                self.assertEqual(len(acc["min"]), 3)
        # PNG imzası + IHDR CRC
        png = files["png"].read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        ln = struct.unpack(">I", png[8:12])[0]
        self.assertEqual(struct.unpack(">I", png[16 + ln:20 + ln])[0], zlib.crc32(png[12:16 + ln]) & 0xFFFFFFFF)
        # HTML: dış kaynak yok
        html = files["html"].read_text(encoding="utf-8")
        self.assertIn("NexusViewer", html)
        self.assertNotIn("src=\"http", html)
        self.assertNotIn("href=\"http", html)

    def test_export_stays_callable_after_handle(self) -> None:
        # Regresyon: alt modül adı fonksiyonu gölgelemesin (eskiden three_d.export modüle dönüşüyordu).
        three_d.handle("3d küp yap", {})
        self.assertTrue(callable(three_d.export))
        files = three_d.export(three_d.build_scene("küp"), Path(self.tmp) / "k2", formats=("stl",))
        self.assertTrue(files["stl"].exists())

    def test_viewer_js_syntax(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node yok")
        p = Path(self.tmp) / "viewer.js"
        p.write_text(three_d.viewer_js(), encoding="utf-8")
        r = subprocess.run([node, "--check", str(p)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)


class HandleTest(TempOut):
    def test_positive(self) -> None:
        for text in ("3d küp yap", "kırmızı küre modelle", "stl olarak 20 dişli çark",
                     "bir masa ve dört sandalye 3d"):
            with self.subTest(text=text):
                st = {}
                r = three_d.handle(text, st)
                self.assertIsNotNone(r)
                self.assertEqual(r.artifacts[0].kind, "3d")
                self.assertTrue(Path(st["3d.last"]).exists())

    def test_negative(self) -> None:
        for text in ("küp nedir", "kürenin hacmi", "dönen küp videosu", "3d web sitesi yap", "merhaba",
                     "python'da fibonacci yaz", "3d yazıcı nasıl çalışır", "12*(3+4)", ""):
            with self.subTest(text=text):
                self.assertIsNone(three_d.handle(text, {}))

    def test_forced(self) -> None:
        r = three_d.handle("kardan adam", {"3d.force": True})
        self.assertIsNotNone(r)
        self.assertEqual(r.artifacts[0].kind, "3d")


if __name__ == "__main__":
    unittest.main()
