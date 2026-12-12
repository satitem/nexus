"""nexus-foto testleri: konu bulma, tetikleme, kurallı yedek, sinir ağı yolu (küçük sahte ağ),
CIFAR çevirici (sahte ikili arşivlerle) ve eğitim aracının kayıt hizalı sınama pencereleri."""

from __future__ import annotations

import io
import json
import os
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:          # pragma: no cover
    np = None

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nexus import foto as F
from nexus import neural as NN
from nexus.foto import classes as C


class TempOut(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="nexus-foto-test-")
        self._env = {k: os.environ.get(k) for k in ("NEXUS_OUT", "NEXUS_SINIR")}
        os.environ["NEXUS_OUT"] = self.tmp
        os.environ["NEXUS_SINIR"] = str(Path(self.tmp) / "sinir-yok")
        NN.reset()

    def tearDown(self) -> None:
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        NN.reset()
        shutil.rmtree(self.tmp, ignore_errors=True)


class SubjectTest(unittest.TestCase):
    def test_find_subject(self) -> None:
        cases = {"kedi fotoğrafı yap": "kedi", "köpeğin resmini çiz": "köpek", "bir gül fotoğrafı": "gül",
                 "sivri fare fotoğrafı": "sivri fare", "denizde gemi fotoğrafı": "gemi",
                 "ormanda tilki resmi": "tilki", "gün batımında deniz fotoğrafı yap": "deniz",
                 "atlar koşuyor resmi yap": "at", "bir ağacın fotoğrafı": "meşe ağacı",
                 "ateşli bir resim yap": None, "elmas resmi": None}
        for text, want in cases.items():
            with self.subTest(text=text):
                self.assertEqual(F.find_subject(text), want)

    def test_count(self) -> None:
        self.assertEqual(F._count("kedi fotoğrafı"), 4)
        self.assertEqual(F._count("9 tane at fotoğrafı"), 9)
        self.assertEqual(F._count("iki kedi fotoğrafı"), 2)
        self.assertEqual(F._count("bir tane kedi resmi"), 1)
        self.assertEqual(F._count("50 kedi fotoğrafı"), F.MAX_IMAGES)

    def test_triggers(self) -> None:
        for text in ("kedi fotoğrafı yap", "bir gül resmi çiz", "denizde gemi fotoğrafı", "9 tane at fotoğrafı",
                     "uzay görseli oluştur"):
            with self.subTest(text=text):
                self.assertTrue(F.wants_photo(text))
        for text in ("fotoğraf nasıl çekilir", "fotoğraf galerisi sitesi yap", "resmi tatil ne zaman",
                     "gün batımı videosu yap", "fotoğrafı küçült", "elmas resmi", "fotoğraf nedir", "merhaba",
                     "kedi hakkında bilgi ver", "3d kedi yap", ""):
            with self.subTest(text=text):
                self.assertFalse(F.wants_photo(text))

    def test_class_table(self) -> None:
        labels = [x[1] for x in C.ALL]
        self.assertEqual(len(labels), 110)
        self.assertEqual(len(set(labels)), 110)
        self.assertTrue(all(len(x) <= C.CAP for x in labels))
        self.assertEqual(C.tr_name("cifar10", "cat"), "kedi")
        self.assertEqual(C.tr_name("cifar100", "lawn_mower"), "çim biçme makinesi")


class ProceduralTest(TempOut):
    def test_fallback_without_net(self) -> None:
        res = F.generate("gün batımında denizde tekne fotoğrafı", out_stem=Path(self.tmp) / "a")
        self.assertFalse(res.neural)
        png = res.files["png"].read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual((res.width, res.height), (3840, 2160))      # 640×360 sahne 4K'ya büyütülür
        small = F.generate("gün batımında denizde tekne fotoğrafı", out_stem=Path(self.tmp) / "b", uhd=False)
        self.assertEqual((small.width, small.height), (640, 360))

    def test_handle(self) -> None:
        state = {}
        r = F.handle("kedi fotoğrafı yap", state)
        self.assertIsNotNone(r)
        self.assertEqual(r.source, "photo")
        self.assertEqual(r.artifacts[0].kind, "image")
        self.assertTrue(Path(state["photo.last"]).exists())
        self.assertIn("kurallı sahne", r.text)
        self.assertIsNone(F.handle("fotoğraf nasıl çekilir", {}))
        self.assertIsNotNone(F.handle("deniz", {"photo.force": True}))
        caps = F.handle("nexus-foto neler yapabilir", {})
        self.assertIn("110", caps.text)
        self.assertFalse(caps.artifacts)
        self.assertFalse(F.handle("kedi resmi çiz", {"artifacts.disabled": True}).artifacts)


def _fake_net(path: Path, side: int = 4, labels=("kedi", "gül")) -> dict:
    """Rastgele ağırlıklı küçük nexus-foto ağı (yapı gerçeğiyle aynı)."""
    from nexus.neural.net import config_bytes
    rng = np.random.default_rng(0)
    pal = [[0, 0, 0], [255, 0, 0], [0, 255, 0], [0, 0, 255], [255, 255, 255]]
    chars = sorted(set("".join(labels) + " "))
    vocab = [""] + chars + [chr(C.PAL_BASE + i) for i in range(len(pal))] + ["\n"]
    d, L, H = 16, 1, 2
    ctx = C.CAP + side * side
    V = len(vocab)
    P = {"tok_emb": rng.normal(0, 0.5, (V, d)), "pos_emb": rng.normal(0, 0.1, (ctx, d)),
         "lnf_g": np.ones(d), "lnf_b": np.zeros(d)}
    for l in range(L):
        pre = "h%d." % l
        P.update({pre + "ln1_g": np.ones(d), pre + "ln1_b": np.zeros(d), pre + "ln2_g": np.ones(d),
                  pre + "ln2_b": np.zeros(d), pre + "qkv_w": rng.normal(0, 0.2, (d, 3 * d)),
                  pre + "qkv_b": np.zeros(3 * d), pre + "proj_w": rng.normal(0, 0.2, (d, d)),
                  pre + "proj_b": np.zeros(d), pre + "fc_w": rng.normal(0, 0.2, (d, 4 * d)),
                  pre + "fc_b": np.zeros(4 * d), pre + "out_w": rng.normal(0, 0.2, (4 * d, d)),
                  pre + "out_b": np.zeros(d)})
    cfg = {"name": "nexus-foto", "kind": "lm", "d": d, "n_layer": L, "n_head": H, "ctx": ctx, "vocab": vocab,
           "steps": 123, "cap": C.CAP, "side": side, "pal_base": C.PAL_BASE, "palette": pal,
           "classes": list(labels), "rec": ctx + 1}
    np.savez(path, config=config_bytes(cfg), **{k: v.astype(np.float16) for k, v in P.items()})
    return cfg


@unittest.skipIf(np is None, "numpy yok")
class NeuralTest(TempOut):
    def setUp(self) -> None:
        super().setUp()
        folder = Path(self.tmp) / "sinir"
        folder.mkdir()
        self.cfg = _fake_net(folder / "nexus-foto.npz")
        os.environ["NEXUS_SINIR"] = str(folder)
        NN.reset()

    def test_sample_images_shape_and_palette(self) -> None:
        net = NN.get("nexus-foto")
        self.assertIsNotNone(net)
        imgs = F.sample_images(net, "kedi", n=3, seed=5)
        self.assertEqual(imgs.shape, (3, 4, 4, 3))
        pal = {tuple(c) for c in self.cfg["palette"]}
        self.assertTrue(all(tuple(int(v) for v in px) in pal for px in imgs.reshape(-1, 3)))
        again = F.sample_images(net, "kedi", n=3, seed=5)
        self.assertTrue((imgs == again).all())
        seen = []
        many = F.sample_images(net, "gül", n=F.BATCH + 2, seed=1, progress=lambda i, n: seen.append((i, n)))
        self.assertEqual(many.shape[0], F.BATCH + 2)                  # iki parça: 4 + 2
        self.assertEqual(seen[-1][0], seen[-1][1])
        self.assertTrue(all(a <= b for (a, _), (b, _) in zip(seen, seen[1:])))

    def test_kv_cache_matches_full_forward(self) -> None:
        net = NN.get("nexus-foto")
        ids = net.encode("kedi".ljust(C.CAP)) + [net.stoi[chr(C.PAL_BASE + i)] for i in (1, 2, 3)]
        full = net.lm_logits(ids)[-1]
        step = F.stepper(net, 2, len(ids))
        step(np.tile(np.asarray(ids[:C.CAP]), (2, 1)), 0)
        for k, t in enumerate(ids[C.CAP:]):
            last = step(np.array([[t], [t]]), C.CAP + k)
        self.assertTrue(np.allclose(last[0], full, atol=1e-3), np.abs(last[0] - full).max())
        self.assertTrue(np.allclose(last[1], full, atol=1e-3))

    def test_generate_and_handle_with_net(self) -> None:
        res = F.generate("kedi fotoğrafı yap", out_stem=Path(self.tmp) / "k", uhd=False)
        self.assertTrue(res.neural)
        self.assertEqual(res.count, 4)
        self.assertEqual(sorted(res.files), ["png", "png1", "png2", "png3", "png4"])
        self.assertEqual((res.width, res.height), (4 * F.UPSCALE, 4 * F.UPSCALE))
        one = F.generate("kedi fotoğrafı", n=1, out_stem=Path(self.tmp) / "k4")
        self.assertEqual(sorted(one.files), ["png"])
        self.assertEqual((one.width, one.height), (3840, 3840))
        from nexus.video.encode import read_png
        self.assertEqual(read_png(one.files["png"].read_bytes())[:2], (3840, 3840))
        other = F.generate("deniz fotoğrafı", out_stem=Path(self.tmp) / "d")
        self.assertFalse(other.neural)
        self.assertTrue(any("bilmiyor" in n for n in other.notes))
        r = F.handle("bir gül resmi çiz", {})
        self.assertIn("nexus-foto sinir ağı", r.text)
        self.assertIn("123 adım", r.text)

    def test_text_commands_skip_image_net(self) -> None:
        self.assertIsNone(NN.continue_text("nexus-foto", "kedi"))


def _tar(path: Path, files: dict) -> None:
    with tarfile.open(path, "w:gz") as tf:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))


@unittest.skipIf(np is None, "numpy yok")
class FotoVeriTest(unittest.TestCase):
    def test_convert(self) -> None:
        import foto_veri as FV
        tmp = Path(tempfile.mkdtemp(prefix="nexus-fotoveri-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        rng = np.random.default_rng(1)

        def recs(n, head):
            out = bytearray()
            for i in range(n):
                out += bytes(head(i)) + rng.integers(0, 256, 3072, dtype=np.uint8).tobytes()
            return bytes(out)

        n10 = [x[0] for x in C.CIFAR10]
        n100 = [x[0] for x in C.CIFAR100]
        _tar(tmp / "c10.tar.gz", {"cifar-10-batches-bin/batches.meta.txt": ("\n".join(n10) + "\n\n").encode(),
                                  "cifar-10-batches-bin/data_batch_1.bin": recs(20, lambda i: [i % 10]),
                                  "cifar-10-batches-bin/data_batch_2.bin": recs(10, lambda i: [3]),
                                  "cifar-10-batches-bin/test_batch.bin": recs(10, lambda i: [i % 10])})
        _tar(tmp / "c100.tar.gz", {"cifar-100-binary/fine_label_names.txt": "\n".join(n100).encode(),
                                   "cifar-100-binary/train.bin": recs(25, lambda i: [0, i % 100]),
                                   "cifar-100-binary/test.bin": recs(10, lambda i: [0, 99])})
        out = tmp / "veri"
        FV.main(["--kaynak", str(tmp / "c10.tar.gz"), str(tmp / "c100.tar.gz"), "--cikti", str(out),
                 "--renk", "8", "--sinama-her", "2"])
        data = (out / "foto.txt").read_text(encoding="utf-8")
        rows = data.split("\n")[:-1]
        self.assertEqual(len(rows), 2 * (30 + 25))               # aynalılarla iki kat
        self.assertTrue(all(len(r) + 1 == FV.REC for r in rows))
        caps = {r[:C.CAP].strip() for r in rows}
        self.assertIn("kedi", caps)                               # data_batch_2 hep 3 = cat
        self.assertIn("akvaryum balığı", caps)
        self.assertTrue(all(C.PAL_BASE <= ord(ch) < C.PAL_BASE + 8 for r in rows for ch in r[C.CAP:]))
        val = (out / "foto-sinama.txt").read_text(encoding="utf-8").split("\n")[:-1]
        self.assertEqual(len(val), 10)
        ag = json.loads((out / "foto-ag.json").read_text(encoding="utf-8"))
        self.assertEqual((ag["rec"], ag["cap"], ag["side"], len(ag["palette"])), (FV.REC, C.CAP, C.SIDE, 8))
        self.assertIn("kedi", ag["classes"])
        self.assertEqual(NN.NETS["nexus-foto"].ctx + 1, ag["rec"])

    def test_quantize_keeps_palette_colors(self) -> None:
        import foto_veri as FV
        pal = np.array([[0, 0, 0], [250, 10, 10], [10, 250, 10], [255, 255, 255]], np.uint8)
        img = np.zeros((1, 32, 32, 3), np.uint8)
        img[0, :16] = [250, 10, 10]
        img[0, 16:, :8] = [255, 255, 255]
        q = FV.quantize(img, pal)
        self.assertTrue((pal[q[0]].reshape(32, 32, 3) == img[0]).all())


@unittest.skipIf(np is None, "numpy yok")
class TrainerAlignTest(unittest.TestCase):
    def test_val_windows_aligned(self) -> None:
        import sinir_egit as SE
        rec = 10
        val = np.arange(rec * 7, dtype=np.int64)
        x, y = SE.val_windows(val, rec - 1, n=4, rec=rec)
        self.assertTrue(((x[:, 0] % rec) == 0).all())
        self.assertEqual(x.shape[1], rec - 1)
        self.assertTrue((x[:, 1:] == y[:, :-1]).all())


if __name__ == "__main__":
    unittest.main()


class UpscaleTest(unittest.TestCase):
    def test_to_4k_shape_and_flat_color(self) -> None:
        import numpy as np
        from nexus.foto.buyut import to_4k, target_size
        self.assertEqual(target_size(32, 32), (3840, 3840))
        self.assertEqual(target_size(360, 640), (2160, 3840))
        self.assertEqual(target_size(320, 180), (3840, 2160))
        flat = np.full((32, 32, 3), (200, 40, 90), np.uint8)
        big = to_4k(flat)
        self.assertEqual(big.shape, (3840, 3840, 3))
        self.assertEqual(big.dtype, np.uint8)
        self.assertTrue((big == flat[0, 0]).all())            # düz renk düz kalır (ağırlıklar toplamı 1)

    def test_gradient_stays_ordered(self) -> None:
        import numpy as np
        from nexus.foto.buyut import to_4k
        ramp = np.repeat(np.linspace(0, 255, 32).astype(np.uint8)[None, :, None], 18, 0).repeat(3, 2)
        big = to_4k(ramp, long_side=640)
        self.assertEqual(big.shape, (360, 640, 3))
        row = big[180, 40:600, 0].astype(int)
        self.assertGreaterEqual(int(np.diff(row).min()), -2)    # neredeyse tekdüze artış (küçük çınlama payı)
        self.assertLess(int(row[0]), int(row[-1]))

    def test_png_array_roundtrip(self) -> None:
        import numpy as np
        from nexus.video.encode import read_png, write_png_array
        rng = np.random.default_rng(3)
        img = rng.integers(0, 256, (45, 61, 3), dtype=np.uint8)
        with tempfile.TemporaryDirectory() as d:
            p = write_png_array(Path(d) / "x.png", img, strip=7)
            w, h, rgb = read_png(p.read_bytes())
        self.assertEqual((w, h), (61, 45))
        self.assertTrue(np.array_equal(np.frombuffer(rgb, np.uint8).reshape(45, 61, 3), img))
